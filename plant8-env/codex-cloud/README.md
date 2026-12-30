# 클라우드 세션 공용 Codex 로그인 (codex-cloud)

plant8 환경의 모든 클라우드 세션이 Codex(ChatGPT 로그인) 하나를 같이 쓰게 하는 도구다.

## 왜 필요한가

- Codex는 접속 토큰(10일)이 끝날 때가 되면 로그인을 새로 고친다. 마지막 갱신 날짜(`last_refresh`)는 보지 않는다(0.178~0.180에서 확인). 이때 갱신용 토큰이 새것으로 바뀌고 옛것은 다시 못 쓴다.
- 예전에는 로그인 파일(auth.json) 사본을 환경 변수 `CODEX_AUTH_JSON_B64`에 넣어 두고 세션마다 복사했다. 첫 세션이 갱신하면 새 값은 그 세션 안에만 남고, 그 뒤 세션은 모두 「refresh token was already used」로 실패했다.
- OpenAI 안내(https://developers.openai.com/codex/auth/ci-cd-auth)도 같은 방식이다: 실행 전에 최신 auth.json을 받고, 실행 뒤 바뀐 것을 저장소에 되쓴다.

## 어떻게 동작하나

`codex` 명령 자체가 이 도구(`codex-cloud.py`)다. 진짜 Codex는 PATH 뒤쪽에 있는 것을 찾아 부른다.

1. 실행 전: GCS 버킷에서 최신 auth.json을 받는다.
2. 갱신한 지 6일이 넘었거나 접속 토큰이 2일 안에 끝나면, 잠금 파일(`auth.json.lock`)을 잡고 그 안에서 한 번만 갱신해 되쓴다. 갱신은 Codex에게 직접 요청한다(`codex app-server`의 `account/read`, `refreshToken: true`). 갱신에 실패해도 접속 토큰이 2시간 넘게 남아 있으면 까닭을 알리고 그 로그인을 계속 쓴다. `codex login`은 갱신을 거치지 않는다. 그래서 실행 중에는 Codex가 스스로 갱신할 일이 없다.
3. 진짜 codex를 실행한다.
4. 실행 뒤: auth.json이 바뀌었으면(새로 로그인했거나 Codex가 스스로 갱신) 잠금 안에서 되쓴다. 버킷에 더 새것이 있으면 덮어쓰지 않는다.

- 버킷 쓰기는 「내가 읽은 판이 그대로일 때만 저장」(GCS `ifGenerationMatch`)으로 해서 동시에 써도 늦은 쪽이 덮어쓰지 못한다.
- 잠금을 잡은 세션이 멈추면 10분 뒤 다른 세션이 잠금을 치운다.
- 버킷에 로그인이 없으면 세션 안의 사본도 쓰지 않는다(옛 사본으로 갱신하다 공용 로그인을 망가뜨리지 않게).
- 설정이 없으면(아래 두 변수) 진짜 codex를 그대로 실행한다.

## 설정

| 무엇 | 값 |
|---|---|
| 환경 변수 `CODEX_STORE_URI` | `gs://<버킷>/auth.json` (비밀 아님) |
| 환경 변수 `CODEX_STORE_KEY` | 버킷 하나만 쓸 수 있는 서비스 계정 키(JSON 또는 base64). 비밀값이라 사람이 설정 화면에 직접 넣는다 |
| 설치 | 환경 설치 스크립트에 아래 3줄 |

```bash
# Codex with the shared cloud login (rrangjaa-eng/cursor plant8-env/codex-cloud, pinned)
npm i -g @openai/codex >/dev/null 2>&1
mkdir -p /root/.local/bin && curl -fsSL https://raw.githubusercontent.com/rrangjaa-eng/cursor/<커밋>/plant8-env/codex-cloud/codex-cloud.py -o /root/.local/bin/codex && chmod 755 /root/.local/bin/codex
```

`/root/.local/bin`이 npm 전역 폴더(`/opt/node22/bin`)보다 PATH 앞에 있어서 `codex`를 부르면 이 도구가 먼저 불린다.

### 처음 한 번 (Cloud Shell)

1. `bash setup-gcs.sh <GCP 프로젝트 ID>` — 프로젝트가 없으면 만들고, 비공개 버킷(옛 판 30일 보관), 그 버킷만 쓰는 서비스 계정, 키 파일을 만든다.
2. 나온 `codex-store-key.txt`를 내려받아 환경 변수 `CODEX_STORE_KEY`에 넣고, Cloud Shell의 파일은 지운다.
3. 새 세션에서 `codex login --device-auth` 한 번. 로그인 결과가 버킷에 올라간다.

## 다시 로그인해야 할 때

로그인이 끊겼다는 안내가 나오면 아무 세션에서 `codex login --device-auth`를 하고 휴대폰으로 승인한다. 결과는 자동으로 버킷에 올라가 모든 세션이 쓴다.

## 시험

`python3 -m unittest test_codex_cloud.py` — 네트워크 없이 가짜 버킷과 가짜 codex(접속 토큰이 끝나거나 직접 요청받을 때만 갱신, 갱신 토큰 한 번만 사용)로 확인한다. 여섯 세션이 동시에 시작해도 갱신이 한 번만 일어나고 실패가 없는지, 더 오래된 사본이 새것을 덮지 않는지, 멈춘 세션의 잠금이 치워지는지 등 13가지.
