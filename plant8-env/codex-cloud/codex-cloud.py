#!/usr/bin/env python3
"""Run the real Codex CLI with a ChatGPT login shared by every cloud session.

Why: Codex refreshes its ChatGPT login when the access token (10 days) is about
to end, and the old refresh token stops working at that moment. A fixed copy in an environment variable is
therefore dead after the first session refreshes it. This wrapper keeps the
one live auth.json in a GCS object instead:

  1. before the run: download it; if it is close to its refresh time, refresh it
     once under a lock (so two sessions never spend the same refresh token) and
     write it back;
  2. run the real codex;
  3. after the run: if codex changed auth.json (login, or a refresh of its own),
     write it back, but only over the version it started from or an older one.

Settings (environment variables):
  CODEX_STORE_KEY  service account key JSON, raw or base64 (secret)
  CODEX_STORE_URI  gs://bucket/object
Without both, the real codex runs unchanged.
"""
import base64
import datetime as dt
import json
import os
import re
import socket
import subprocess
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.parse
import urllib.request

REFRESH_AFTER = dt.timedelta(days=6)    # well before the access token ends (10 days)
ACCESS_MIN_LEFT = dt.timedelta(days=2)  # refresh if the access token ends sooner
ACCESS_USABLE = dt.timedelta(hours=2)   # after a failed refresh, keep using a login this fresh
REFRESH_TIMEOUT = 90                    # seconds, must stay below LOCK_STALE
LOCK_STALE = dt.timedelta(minutes=10)
LOCK_WAIT = dt.timedelta(minutes=12)
PASS_THROUGH = {"--version", "-V", "--help", "-h", "help", "completion", "logout"}


def log(msg):
    print(f"[codex-cloud] {msg}", file=sys.stderr, flush=True)


class Conflict(Exception):
    pass


# ---------------------------------------------------------------- GCS store
class GcsStore:
    def __init__(self, key, uri):
        if not uri.startswith("gs://") or "/" not in uri[5:]:
            raise SystemExit(f"[codex-cloud] bad CODEX_STORE_URI: {uri}")
        self.bucket, self.obj = uri[5:].split("/", 1)
        self.key = key
        self._tok = None
        self._exp = 0

    def _token(self):
        if self._tok and time.time() < self._exp - 60:
            return self._tok
        now = int(time.time())
        b64 = lambda b: base64.urlsafe_b64encode(b).rstrip(b"=")
        head = b64(json.dumps({"alg": "RS256", "typ": "JWT"}).encode())
        body = b64(json.dumps({
            "iss": self.key["client_email"],
            "scope": "https://www.googleapis.com/auth/devstorage.read_write",
            "aud": self.key["token_uri"], "iat": now, "exp": now + 3600,
        }).encode())
        with tempfile.NamedTemporaryFile("w", delete=False) as f:
            os.chmod(f.name, 0o600)
            f.write(self.key["private_key"])
        try:
            sig = subprocess.run(
                ["openssl", "dgst", "-sha256", "-sign", f.name],
                input=head + b"." + body, capture_output=True, check=True).stdout
        finally:
            os.unlink(f.name)
        jwt = head + b"." + body + b"." + b64(sig)
        data = urllib.parse.urlencode({
            "grant_type": "urn:ietf:params:oauth:grant-type:jwt-bearer",
            "assertion": jwt.decode()}).encode()
        res = json.load(urllib.request.urlopen(self.key["token_uri"], data, timeout=30))
        self._tok, self._exp = res["access_token"], now + int(res["expires_in"])
        return self._tok

    def _req(self, method, url, data=None, ctype=None):
        req = urllib.request.Request(url, data=data, method=method)
        req.add_header("Authorization", "Bearer " + self._token())
        if ctype:
            req.add_header("Content-Type", ctype)
        for attempt in range(4):
            try:
                with urllib.request.urlopen(req, timeout=60) as r:
                    return r.read(), dict(r.headers)
            except urllib.error.HTTPError as e:
                if e.code in (404, 412):
                    raise
                if e.code < 500 and e.code != 429 or attempt == 3:
                    raise
            except urllib.error.URLError:
                if attempt == 3:
                    raise
            time.sleep(2 ** attempt)

    def _url(self, name, upload=False):
        q = urllib.parse.quote(name, safe="")
        if upload:
            return (f"https://storage.googleapis.com/upload/storage/v1/b/{self.bucket}"
                    f"/o?uploadType=media&name={q}")
        return f"https://storage.googleapis.com/storage/v1/b/{self.bucket}/o/{q}"

    def get(self, name=None):
        """Return (bytes, generation) or (None, 0) when the object is missing."""
        name = name or self.obj
        try:
            body, hdr = self._req("GET", self._url(name) + "?alt=media")
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None, 0
            raise
        gen = {k.lower(): v for k, v in hdr.items()}.get("x-goog-generation")
        return body, int(gen)

    def meta(self, name):
        try:
            body, _ = self._req("GET", self._url(name))
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            raise
        return json.loads(body)

    def put(self, data, if_gen, name=None):
        """Write only if the live generation is if_gen (0 = must not exist)."""
        url = self._url(name or self.obj, upload=True) + f"&ifGenerationMatch={if_gen}"
        try:
            body, _ = self._req("POST", url, data, "application/octet-stream")
        except urllib.error.HTTPError as e:
            if e.code == 412:
                raise Conflict()
            raise
        return int(json.loads(body)["generation"])

    def delete(self, name, if_gen):
        try:
            self._req("DELETE", self._url(name) + f"?ifGenerationMatch={if_gen}")
        except urllib.error.HTTPError as e:
            if e.code not in (404, 412):
                raise


# ---------------------------------------------------------------- lock
class Lock:
    def __init__(self, store):
        self.store = store
        self.name = store.obj + ".lock"
        self.gen = 0

    def __enter__(self):
        me = json.dumps({"host": socket.gethostname(), "pid": os.getpid(),
                         "at": now().isoformat()}).encode()
        deadline = time.time() + LOCK_WAIT.total_seconds()
        while True:
            try:
                self.gen = self.store.put(me, 0, self.name)
                return self
            except Conflict:
                m = self.store.meta(self.name)
                if m:
                    made = parse_time(m["updated"])
                    if now() - made > LOCK_STALE:
                        log("removing a lock left behind by a stopped session")
                        self.store.delete(self.name, int(m["generation"]))
                        continue
            if time.time() > deadline:
                raise SystemExit("[codex-cloud] another session holds the login lock too long")
            time.sleep(3)

    def __exit__(self, *exc):
        self.store.delete(self.name, self.gen)


# ---------------------------------------------------------------- auth.json
def now():
    return dt.datetime.now(dt.timezone.utc)


def parse_time(s):
    # Codex writes 9 fractional digits and "Z"; older Pythons take 6 and "+00:00"
    s = re.sub(r"(\.\d{6})\d+", r"\1", s.replace("Z", "+00:00"))
    return dt.datetime.fromisoformat(s)


def jwt_exp(token):
    p = token.split(".")[1]
    p += "=" * (-len(p) % 4)
    return dt.datetime.fromtimestamp(json.loads(base64.urlsafe_b64decode(p))["exp"], dt.timezone.utc)


def last_refresh(data):
    try:
        return parse_time(json.loads(data)["last_refresh"])
    except Exception:
        return dt.datetime.min.replace(tzinfo=dt.timezone.utc)


def needs_refresh(data):
    try:
        d = json.loads(data)
        if not d.get("tokens"):
            return False  # API-key login: nothing to refresh
        if now() - parse_time(d["last_refresh"]) > REFRESH_AFTER:
            return True
        return jwt_exp(d["tokens"]["access_token"]) - now() < ACCESS_MIN_LEFT
    except Exception:
        return True


def access_left(data):
    try:
        return jwt_exp(json.loads(data)["tokens"]["access_token"]) - now()
    except Exception:
        return dt.timedelta(0)


def refresh_token_of(data):
    try:
        return json.loads(data)["tokens"]["refresh_token"]
    except Exception:
        return None


# ---------------------------------------------------------------- main flow
def real_codex():
    me = os.path.realpath(__file__)
    explicit = os.environ.get("CODEX_REAL_BIN")
    if explicit:
        return explicit
    for d in os.environ.get("PATH", "").split(os.pathsep):
        p = os.path.join(d, "codex")
        if os.access(p, os.X_OK) and os.path.realpath(p) != me:
            return p
    raise SystemExit("[codex-cloud] the real codex is not installed (npm i -g @openai/codex)")


def load_key(raw):
    raw = raw.strip()
    if not raw.startswith("{"):
        raw = base64.b64decode(raw).decode()
    return json.loads(raw)


class Session:
    def __init__(self, store, codex_bin, home):
        self.store, self.codex, self.home = store, codex_bin, home
        self.path = os.path.join(home, "auth.json")

    def env(self):
        return {**os.environ, "CODEX_HOME": self.home}

    def write_local(self, data):
        os.makedirs(self.home, mode=0o700, exist_ok=True)
        tmp = self.path + ".tmp"
        with open(os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), "wb") as f:
            f.write(data)
        os.replace(tmp, self.path)

    def read_local(self):
        try:
            with open(self.path, "rb") as f:
                return f.read()
        except FileNotFoundError:
            return None

    def ask_refresh(self):
        """Ask codex itself for a refresh (app-server account/read) and return
        its error text, or "" when it answered without one."""
        p = subprocess.Popen([self.codex, "app-server"], stdin=subprocess.PIPE,
                             stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                             text=True, env=self.env())
        timer = threading.Timer(REFRESH_TIMEOUT, p.kill)
        timer.start()
        try:
            for m in ({"id": 1, "method": "initialize", "params": {
                          "clientInfo": {"name": "codex-cloud", "version": "1"}}},
                      {"method": "initialized"},
                      {"id": 2, "method": "account/read", "params": {"refreshToken": True}}):
                p.stdin.write(json.dumps(m) + "\n")
                p.stdin.flush()
            for line in p.stdout:
                try:
                    r = json.loads(line)
                except ValueError:
                    continue
                if r.get("id") == 2:
                    return str((r.get("error") or {}).get("message", ""))[:300]
            return "codex app-server stopped without an answer"
        except OSError as e:
            return f"codex app-server: {e}"
        finally:
            timer.cancel()
            # let it end by itself: killing it mid-refresh could lose a new token
            try:
                p.stdin.close()
            except OSError:
                pass
            try:
                p.wait(timeout=30)
            except subprocess.TimeoutExpired:
                log("codex app-server did not stop by itself; stopping it")
                p.kill()
                p.wait()

    def force_refresh(self, data, gen):
        """Under the lock: have codex refresh once and store the result."""
        self.write_local(data)
        log("refreshing the shared Codex login")
        why = self.ask_refresh()
        new = self.read_local()
        if new and refresh_token_of(new) not in (None, refresh_token_of(data)):
            return new, self.store.put(new, gen)
        self.write_local(data)
        why = why or "codex kept the old login"
        left = access_left(data)
        if left > ACCESS_USABLE:
            log(f"refresh failed ({why}); the current login still works for "
                f"{left.total_seconds() / 3600:.0f} more hours, using it")
            return data, gen
        raise SystemExit(f"[codex-cloud] refresh failed ({why}) and the shared login has run out. "
                         "Log in again: codex login --device-auth")

    def prepare(self, refresh=True):
        os.makedirs(self.home, mode=0o700, exist_ok=True)
        data, gen = self.store.get()
        if refresh and data is not None and needs_refresh(data):
            with Lock(self.store):
                data, gen = self.store.get()  # another session may have refreshed
                if data is not None and needs_refresh(data):
                    data, gen = self.force_refresh(data, gen)
        if data is None:
            log("no shared Codex login yet; run: codex login --device-auth")
            if os.path.exists(self.path):
                os.unlink(self.path)  # never run on an unshared private copy
        else:
            self.write_local(data)
        return data, gen

    def save_back(self, before):
        after = self.read_local()
        if after is None or after == before:
            return
        try:
            json.loads(after)
        except ValueError:
            return
        with Lock(self.store):
            live, gen = self.store.get()
            if live is not None and live != before and last_refresh(live) >= last_refresh(after):
                log("kept the newer login another session already stored")
                self.write_local(live)
                return
            self.store.put(after, gen)
            log("stored the updated Codex login for other sessions")

    def run(self, args):
        before, _ = self.prepare(refresh=args[:1] != ["login"])  # a new login must not need the old one
        try:
            rc = subprocess.call([self.codex] + args, env=self.env())
        finally:
            self.save_back(before)
        return rc


def main(argv):
    codex_bin = real_codex()
    raw = os.environ.get("CODEX_STORE_KEY")
    uri = os.environ.get("CODEX_STORE_URI")
    if not (raw and uri) or (argv and argv[0] in PASS_THROUGH):
        if not (raw and uri):
            log("CODEX_STORE_KEY/CODEX_STORE_URI not set: running codex without the shared login")
        os.execv(codex_bin, [codex_bin] + argv)
    store = GcsStore(load_key(raw), uri)
    home = os.environ.get("CODEX_HOME") or os.path.expanduser("~/.codex")
    return Session(store, codex_bin, home).run(argv)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
