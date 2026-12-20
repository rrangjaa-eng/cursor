# 보고 앱의 선택적 개발 절차

이 폴더는 기존 보고 앱 전용 참고이며 공통 환경 설치·시작 때 실행하지 않는다.
해당 저장소 작업을 요청받은 경우에만 실제 체크아웃 위치와 자체 지침을 확인하고 적용한다.

현재 위치가 `/workspace/261128_report`인 경우:

```bash
source /workspace/ai-config/env.sh
cd /workspace/261128_report
npm ci --no-audit --no-fund
npm run typecheck
npm test
npm run build
node --import /workspace/ai-config/system-chromium.mjs e2e/run.mjs
```

내부 fixture 서버가 필요하면 `node /workspace/ai-config/projects/report-261128/start-dev.mjs`로 실행한다. 이 도우미는 위의 기존 체크아웃 위치를 사용하므로 저장소를 다른 경로에 뒀다면 원래 e2e/server.mjs의 startServer를 해당 위치에서 사용한다. 실제 GCP/IAP 로그인이나 회사 자료는 공통 환경의 필수 항목이 아니다.
