# 외부 자료 출처

- cursor 스킬 8개: 원래 `skills/THIRD_PARTY.md`의 출처·커밋·라이선스를 유지했다. 각 폴더의 LICENSE/NOTICE/글꼴 라이선스를 함께 보존했다.
- GSD 1.42.3: https://github.com/gsd-build/get-shit-done , npm `get-shit-done-cc@1.42.3`. MIT. npm 배포 파일 무결성을 검증했고 원본 라이선스와 SDK lockfile을 vendor에 포함했다.
- Impeccable 엔진: cursor에 포함된 VERSION(0.1.35)과 engine-checksums.txt를 기준으로 공식 릴리스 바이너리를 검증한다. 실행파일 자체는 이 보관본에 넣지 않는다.
- `plugins/`: 현재 사용자 세션에 제공된 플러그인 지침의 개인 환경 보관 스냅샷. 원본 plugin 이름과 skill URI는 catalog.json에 있다. 플러그인 본체·계정 권한이나 재배포 라이선스를 이 스냅샷이 부여하지 않는다. 다른 서비스에 공개 재배포하기 전에 해당 제공자의 조건을 확인한다.
