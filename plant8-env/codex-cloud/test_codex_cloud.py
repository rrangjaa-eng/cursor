"""Checks for codex-cloud.py without network: an in-memory GCS and a fake codex
that behaves like the real one (refreshes after 8 days, each refresh token
works once). Run: python3 -m unittest test_codex_cloud.py"""
import datetime as dt
import importlib.util
import json
import os
import tempfile
import threading
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("cc", os.path.join(HERE, "codex-cloud.py"))
cc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cc)
import time as _time
import types
cc.time = types.SimpleNamespace(time=_time.time, sleep=lambda s: _time.sleep(min(s, 0.05)))

FAKE_CODEX = r'''#!/usr/bin/env python3
import datetime as dt, fcntl, json, os, sys
home = os.environ["CODEX_HOME"]; server = os.environ["FAKE_SERVER"]
auth_p = os.path.join(home, "auth.json")
with open(server, "r+") as s:
    fcntl.flock(s, fcntl.LOCK_EX)
    st = json.load(s)
    try:
        a = json.load(open(auth_p))
    except FileNotFoundError:
        if sys.argv[1:3] == ["login", "--device-auth"]:
            st["n"] += 1; tok = f"rt{st['n']}"; st["valid"] = tok
            a = {"auth_mode": "chatgpt", "tokens": {"refresh_token": tok, "access_token": os.environ["FAKE_ACCESS"]},
                 "last_refresh": dt.datetime.now(dt.timezone.utc).isoformat()}
            json.dump(a, open(auth_p, "w")); s.seek(0); s.truncate(); json.dump(st, s); sys.exit(0)
        print("not logged in", file=sys.stderr); sys.exit(1)
    server_mode = sys.argv[1:2] == ["app-server"]
    if server_mode:
        for line in sys.stdin:
            m = json.loads(line)
            if m.get("method") == "account/read":
                break
    down = bool(os.environ.get("FAKE_REFRESH_DOWN"))
    asked = server_mode and m["params"].get("refreshToken") and not down
    relogin = sys.argv[1:3] == ["login", "--device-auth"]
    if relogin:
        a["tokens"]["refresh_token"] = st["valid"]
    # like codex 0.180: last_refresh is ignored, only the access token's end counts
    import base64
    p = a["tokens"]["access_token"].split(".")[1]
    exp = json.loads(base64.urlsafe_b64decode(p + "=" * (-len(p) % 4)))["exp"]
    due = exp < dt.datetime.now(dt.timezone.utc).timestamp()
    if asked or relogin or (due and not down):
        if a["tokens"]["refresh_token"] != st["valid"]:
            st["failures"] += 1; s.seek(0); s.truncate(); json.dump(st, s)
            print("refresh token was already used", file=sys.stderr); sys.exit(1)
        st["n"] += 1; st["refreshes"] += 1; tok = f"rt{st['n']}"; st["valid"] = tok
        a["tokens"]["refresh_token"] = tok
        a["tokens"]["access_token"] = os.environ["FAKE_ACCESS"]
        a["last_refresh"] = dt.datetime.now(dt.timezone.utc).isoformat()
        json.dump(a, open(auth_p, "w"))
    s.seek(0); s.truncate(); json.dump(st, s)
    if server_mode:
        print(json.dumps({"id": 2, "error": {"message": "auth server down"}} if not asked else {"id": 2, "result": {}}), flush=True)
        sys.exit(0)
sys.exit(int(os.environ.get("FAKE_RC", "0")))
'''


def access_token(days_left):
    import base64
    exp = int((dt.datetime.now(dt.timezone.utc) + dt.timedelta(days=days_left)).timestamp())
    p = base64.urlsafe_b64encode(json.dumps({"exp": exp}).encode()).rstrip(b"=").decode()
    return f"h.{p}.s"


class MemStore:
    def __init__(self):
        self.objs = {}  # name -> (bytes, gen, updated)
        self.gen = 0
        self.mu = threading.Lock()
        self.obj = "auth.json"
        self.writes = 0

    def get(self, name=None):
        with self.mu:
            v = self.objs.get(name or self.obj)
            return (v[0], v[1]) if v else (None, 0)

    def meta(self, name):
        with self.mu:
            v = self.objs.get(name)
            return {"generation": str(v[1]), "updated": v[2]} if v else None

    def put(self, data, if_gen, name=None):
        name = name or self.obj
        with self.mu:
            cur = self.objs.get(name)
            if (cur[1] if cur else 0) != if_gen:
                raise cc.Conflict()
            self.gen += 1
            self.objs[name] = (data, self.gen, cc.now().isoformat())
            if name == self.obj:
                self.writes += 1
            return self.gen

    def delete(self, name, if_gen):
        with self.mu:
            cur = self.objs.get(name)
            if cur and cur[1] == if_gen:
                del self.objs[name]


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.codex = os.path.join(self.tmp, "codex")
        with open(self.codex, "w") as f:
            f.write(FAKE_CODEX)
        os.chmod(self.codex, 0o755)
        self.server = os.path.join(self.tmp, "server.json")
        json.dump({"valid": "rt0", "n": 0, "refreshes": 0, "failures": 0}, open(self.server, "w"))
        os.environ["FAKE_SERVER"] = self.server
        os.environ["FAKE_ACCESS"] = access_token(10)
        self.store = MemStore()

    def server_state(self):
        return json.load(open(self.server))

    def seed(self, age_days, access_days=5):
        last = (cc.now() - dt.timedelta(days=age_days)).isoformat()
        a = {"auth_mode": "chatgpt", "last_refresh": last,
             "tokens": {"refresh_token": "rt0", "access_token": access_token(access_days)}}
        self.store.put(json.dumps(a).encode(), 0)

    def session(self, n=0):
        return cc.Session(self.store, self.codex, os.path.join(self.tmp, f"home{n}"))


class Tests(Base):
    def test_fresh_login_is_used_as_is(self):
        self.seed(age_days=1)
        self.assertEqual(self.session().run(["exec", "hi"]), 0)
        self.assertEqual(self.server_state()["refreshes"], 0)
        self.assertEqual(self.store.writes, 1)

    def test_old_login_is_refreshed_once_and_stored(self):
        self.seed(age_days=7)
        self.assertEqual(self.session().run(["exec", "hi"]), 0)
        st = self.server_state()
        self.assertEqual((st["refreshes"], st["failures"]), (1, 0))
        live, _ = self.store.get()
        self.assertEqual(json.loads(live)["tokens"]["refresh_token"], st["valid"])
        self.assertIsNone(self.store.get("auth.json.lock")[0])

    def test_access_token_near_end_triggers_refresh(self):
        self.seed(age_days=1, access_days=1)
        self.session().run(["exec", "hi"])
        self.assertEqual(self.server_state()["refreshes"], 1)

    def test_many_sessions_at_once_never_reuse_a_refresh_token(self):
        self.seed(age_days=9)
        rcs = []
        ts = [threading.Thread(target=lambda i=i: rcs.append(self.session(i).run(["exec", "hi"])))
              for i in range(6)]
        [t.start() for t in ts]
        [t.join() for t in ts]
        st = self.server_state()
        self.assertEqual(rcs, [0] * 6)
        self.assertEqual((st["refreshes"], st["failures"]), (1, 0))
        # a later session still works with what was stored
        self.assertEqual(self.session(99).run(["exec", "hi"]), 0)
        self.assertEqual(self.server_state()["failures"], 0)

    def test_first_login_is_stored(self):
        self.assertEqual(self.session().run(["login", "--device-auth"]), 0)
        live, _ = self.store.get()
        self.assertEqual(json.loads(live)["tokens"]["refresh_token"], self.server_state()["valid"])

    def test_no_shared_login_does_not_use_a_private_copy(self):
        s = self.session()
        os.makedirs(s.home)
        open(s.path, "w").write('{"stale": true}')
        self.assertNotEqual(s.run(["exec", "hi"]), 0)
        self.assertFalse(os.path.exists(s.path) and open(s.path).read() == '{"stale": true}')

    def test_exit_code_is_passed_through(self):
        self.seed(age_days=1)
        os.environ["FAKE_RC"] = "3"
        try:
            self.assertEqual(self.session().run(["exec", "hi"]), 3)
        finally:
            del os.environ["FAKE_RC"]

    def test_stale_lock_from_stopped_session_is_cleared(self):
        self.seed(age_days=9)
        self.store.put(b"{}", 0, "auth.json.lock")
        data, gen, _ = self.store.objs["auth.json.lock"]
        old = (cc.now() - dt.timedelta(minutes=30)).isoformat()
        self.store.objs["auth.json.lock"] = (data, gen, old)
        self.assertEqual(self.session().run(["exec", "hi"]), 0)
        self.assertEqual(self.server_state()["refreshes"], 1)

    def test_older_copy_never_overwrites_newer(self):
        self.seed(age_days=1)
        s = self.session()
        before, _ = s.prepare()
        newer = json.loads(before)
        newer["last_refresh"] = cc.now().isoformat()
        newer["tokens"]["refresh_token"] = "rt-newer"
        live, gen = self.store.get()
        self.store.put(json.dumps(newer).encode(), gen)
        older = json.loads(before)
        older["last_refresh"] = (cc.now() - dt.timedelta(days=3)).isoformat()
        older["tokens"]["refresh_token"] = "rt-older"
        s.write_local(json.dumps(older).encode())
        s.save_back(before)
        live, _ = self.store.get()
        self.assertEqual(json.loads(live)["tokens"]["refresh_token"], "rt-newer")

    def test_failed_refresh_keeps_using_a_login_that_still_works(self):
        self.seed(age_days=7, access_days=3)
        os.environ["FAKE_REFRESH_DOWN"] = "1"
        try:
            self.assertEqual(self.session().run(["exec", "hi"]), 0)
        finally:
            del os.environ["FAKE_REFRESH_DOWN"]
        self.assertEqual(self.store.writes, 1)

    def test_failed_refresh_of_an_ended_login_stops_with_the_reason(self):
        self.seed(age_days=12, access_days=-1)
        os.environ["FAKE_REFRESH_DOWN"] = "1"
        try:
            with self.assertRaisesRegex(SystemExit, "Log in again"):
                self.session().run(["exec", "hi"])
        finally:
            del os.environ["FAKE_REFRESH_DOWN"]

    def test_login_works_when_the_old_login_cannot_refresh(self):
        self.seed(age_days=12, access_days=-1)
        state = self.server_state()
        state["valid"] = "someone-elses"
        json.dump(state, open(self.server, "w"))
        self.assertEqual(self.session().run(["login", "--device-auth"]), 0)
        live, _ = self.store.get()
        self.assertEqual(json.loads(live)["tokens"]["refresh_token"], self.server_state()["valid"])

    def test_parse_codex_time(self):
        t = cc.parse_time("2026-12-05T14:06:30.575383900Z")
        self.assertEqual((t.year, t.second, t.tzinfo is not None), (2026, 30, True))


if __name__ == "__main__":
    unittest.main()
