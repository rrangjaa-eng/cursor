# GPT / Codex 클라우드 환경 보관본

장기 메모리·작업 기록은 연결된 저장소를 기준으로 관리한다. 공통 정책은 runtime/STORAGE.md, 실제 공유 세션 검토는 verification/shared-session-review.md에 있다. 프로젝트별 맥락·결정·결과물은 해당 프로젝트 저장소에 남긴다.

기존 plant8 자료는 유지하고, GPT/Codex에서 사용할 지침·설정·스킬과 재사용 절차를 이 폴더에 별도로 저장했다.

## 저장한 것

| 위치 | 내용 |
| --- | --- |
| `AGENTS.template.md` | 원래 공통 지침 기반의 개정 적용 지침 (proposal-first-v1) |
| `runtime/active-instructions.md` | 기존 Markdown·기본값·설정을 현재 환경에 적용한 방법 |
| `runtime/instructions-index.md` | 기존 Markdown 81개와 설정·자료의 원문 경로, 적용 시점, SHA256 |
| `runtime/codex-bridge.md` | 도구 호출·플러그인·GSD의 Codex 대응과 실제 제약 |
| `runtime/skills/` | cursor 스킬 8개(3개 개정), 참조 문서, 글꼴, 라이선스 |
| `runtime/gsd/` | 공식 GSD 1.42.3의 Codex용 스킬 67개, 워크플로, 참조, 역할 33개, 생성 설정과 훅 |
| `runtime/vendor/` | 무결성을 확인한 GSD npm 배포판의 원본 코드·SDK·lockfile·라이선스. node_modules 제외 |
| `plugins/` | 이 세션에 제공된 플러그인 스킬 63개와 읽을 수 있었던 참조 문서의 스냅샷. 총 89개 문서 |
| `plugins/catalog.json` | 원본 skill URI, 로컬 경로, 도구에서 읽을 수 없었던 참조 목록 |
| `runtime/env.sh` | Node·캐시·GSD 자료 위치 등 실행 설정. 인증 값 없음 |
| `runtime/install.sh`, `restore.sh` | 고정 버전·체크섬으로 설치하고 지침과 프로젝트 스킬을 연결하는 절차 |
| `environment-config.json` | 환경 설정에 저장할 설치·시작 지침과 선택된 작업 흐름 |
| `VALIDATION.md` | 실제 실행 결과와 미검증 범위 |
| `archive-manifest.json` | 이 폴더 보관 파일 전체의 크기·SHA256 |

기존 공유 Codex 로그인 도구는 원래 `../plant8-env/codex-cloud/`에 그대로 있다. 현재 플랫폼의 로그인·실행기를 이 래퍼로 덮어쓰지 않는다.

## 공통 기본 환경

특정 앱의 자동 의존성 설치·빌드·실행을 제거했다. 현재 Git 체크아웃을 자동 탐지하고, 추가 저장소도 `connect.py --repo`로 연결한다. 기존 프로젝트 파일·동명 스킬·링크된 설정은 유지한다. 사용자 설정에 영향을 주지 않도록 생성한 스킬 링크만 Git 로컬 제외에 추가한다. 원본 cursor 또는 보고 앱의 체크아웃이 없어도 이미 복원된 공통 자료로 연결·검증할 수 있다. 자세한 절차는 `runtime/BASE-ENVIRONMENT.md`에 있다.

## 현재 환경 적용

`/workspace/AGENTS.md`는 승인된 AGENTS.template.md에서 생성한다. 원래 공통 지침은 plant8-CLAUDE.md에 보존한다. 원문의 규칙과 기본값을 연결했으며 현재 사용자 요청과 플랫폼 상위 지침이 우선한다. 작업에 따라 코딩 원칙·보고 양식·질문 기본값·디자인 규격·점검표와 참조 문서를 실제로 읽고 적용한다. 원래 예시·미정인 값은 확정된 사용자 설정으로 바꾸지 않았다.

탐지한 체크아웃의 `.agents/skills/`에 공통 스킬을 연결한다. 프로젝트 고유 설정은 보존한다. 현재 세션의 플랫폼 스킬 목록에 자동 재등록됐다는 뜻은 아니다. 현재는 AGENTS의 절대 경로로 읽어 사용할 수 있고, 새 세션의 자동 탐지는 별도 확인이 필요하다.

## 복원

원본 보관 저장소가 `/workspace/cursor`에 있다면 아래처럼 복원한다. 특정 앱 체크아웃은 필요하지 않다. 개정본 갱신은 반드시 개정된 보관 저장소에서 `bash /workspace/cursor/gpt/restore.sh`를 실행한다. 이미 복원한 개정 환경은 `bash /workspace/ai-config/install.sh`로 연결 및 검증할 수 있다.

```bash
bash /workspace/cursor/gpt/restore.sh
source /workspace/ai-config/env.sh
python3 /workspace/ai-config/verify.py
gsd-sdk query init.progress
```

복원기는 새 파일을 복사하고 이전 관리본과 SHA256이 정확히 일치하는 파일만 개정한다. 그 밖의 변경 파일·심볼릭 링크는 덮어쓰지 않고 충돌 경로를 보고한다. 기존 작업물·인증·플랫폼 HOME/CODEX_HOME은 유지한다. 스킬·공통 지침은 승인된 적용본 체크섬으로 대조하며 기존 원문 해시는 별도로 보존한다. 각 Cloud 작업은 이미 격리되어 있으므로 사용자 요청 없이 worktree를 만들지 않는다.

## 사용하는 방법

- `code-flow`, `design-flow`, `prompt-clarify` 등은 해당 이름으로 요청하면 원문의 절차를 읽고 따른다.
- GSD는 `$gsd-help`, `$gsd-new-project`, `$gsd-plan-phase 1`, `$gsd-progress`처럼 요청할 수 있다. 현재 세션에서는 해당 SKILL.md와 실행 컨텍스트를 파일로 읽어 진행한다. 설치만으로 기존 앱에 .planning을 생성하지 않았다.
- superpowers와 gstack-workflows는 현재 제공된 클라우드 스킬을 우선 사용한다. `plugins/`는 지침 보관본이며 계정 플러그인 설치본·서버·인증을 대체하지 않는다.
- GSD query는 검증했다. `gsd-sdk run`의 별도 모델 실행·인증, 현재 세션의 자동 훅·네이티브 역할 등록은 적용 완료로 주장하지 않는다. 역할 지침은 현재 도구와 권한에 맞춰 읽고 실행한다.

## 저장소에 담지 않은 것

로그인·토큰·비밀값·계정 연결·실제 회사 자료·node_modules·브라우저·Node 실행파일·Impeccable 바이너리는 담지 않았다. 실행파일과 의존성은 버전·무결성·lockfile이 고정된 설치 절차로 재현한다. 파일로 제공되지 않은 플러그인 참조 8개는 catalog의 unavailableReferences에 남겼다. 이 스냅샷을 다른 계정에 복원해도 원래 플러그인의 연결 권한이나 서비스가 자동 생기지는 않는다.

환경 초안 저장, 환경 게시, 새 작업에서의 검증은 별도 단계다. 실제 게시 여부는 VALIDATION.md의 상태를 확인한다.

## 첫 응답 개선 규칙

신규 시각 작업은 개선 프롬프트·시안 3개·추천·필수 질문을 통합한다. 일반 문서는 바로 실제 초안을 제시하고 작은 수정 및 명시적 바로 제작은 중복 승인을 생략한다. 자세한 시험 명세는 PROPOSAL-FIRST-TESTS.md에 있다. 자동 탐지와 새 Cloud 작업 행동 검증은 별도로 수행한다.
