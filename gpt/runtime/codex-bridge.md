# 이 클라우드 환경의 AI 지침 연결

지속적으로 사용할 메모리·설정·작업 기록은 STORAGE.md에 따라 연결된 저장소에 보관한다. 선택한 프로젝트의 기존 진행 기록을 시작 시 읽고, 종료 시 필요한 맥락과 결과를 관련 변경과 함께 저장한다. 공통 자료는 cursor/gpt, 프로젝트 자료는 해당 저장소에 둔다.

사용자 요청에 따라 cursor/plant8의 공통 지침 기반 개정본과 스킬을 이 환경에 연결한다. 보관용 plant8-CLAUDE.md보다 적용용 AGENTS.md의 개정 질문·시안 흐름을 우선한다. 원문은 `/workspace/ai-config/plant8-CLAUDE.md`, 스킬은 `/workspace/ai-config/skills/<이름>/SKILL.md`에 있다. 실제 작업 전에 프로젝트의 CLAUDE.md와 docs/RULES.md도 읽는다. 상위 시스템·개발자 지침 및 사용자의 명시적 요청이 우선하며, 이미 받은 권한을 다시 묻지 않는다.

## 공통 지침 적용

- 코드: code-flow. 시각 결과물: design-flow. 문서·메일·계획: prompt-clarify. 쉬운 설명: 저장소판 eli5. 해당 SKILL.md를 실제로 읽고 관련 참조만 추가로 읽는다. 단순 사실 확인에 불필요한 스킬을 붙이지 않는다.
- 원문의 `Skill` 호출은 파일이면 exec_command로 SKILL.md를 읽는 것으로, 제공 플러그인이면 skills.read로 읽는 것으로 연결한다. 로컬 스킬을 플랫폼 플러그인으로 등록했다고 주장하지 않는다.
- 질문 도구는 현재 제공되는 request_user_input_async를 사용한다. 이미 명시된 요구와 허가를 다시 확인하지 않는다. 외부 전송·게시·머지 권한은 사용자 요청 범위에 따른다.
- 모델은 현재 세션 기본 모델을 사용한다. 원문의 '가벼운 모델' 권고로 모델을 임의 변경하지 않는다.
- 각 클라우드 작업은 이미 격리되어 있다. 기존 체크아웃을 사용하며 사용자가 명시적으로 요청하지 않으면 Git worktree를 만들지 않는다.

## 스킬·플러그인 연결

| 요청/원문 이름 | 사용 방법 |
| --- | --- |
| code-flow, design-flow, prompt-clarify | `/workspace/ai-config/skills/<이름>/SKILL.md` |
| eli5, frontend-design, canvas-design, impeccable, ui-ux-pro-max | 같은 로컬 경로. eli5:eli5 플러그인과 저장소판 eli5는 별개이므로 요구에 맞는 판을 명시한다. |
| superpowers | 이미 제공되는 superpowers:<이름>을 skills.read로 읽는다. |
| gstack | 이미 제공되는 gstack-workflows:<이름>을 skills.read로 읽는다. 네이티브 gstack CLI가 설치됐다고 가정하지 않는다. |
| gstack ship | 현재 제공 목록에는 ship이 없다. 전달 준비는 code-flow의 저장/검증 절차를 따르고 gstack-workflows:landing-report로 상태를 정리한다. 둘을 ship 플러그인과 동일하다고 표현하지 않는다. |
| gsd-* | `/workspace/ai-config/gsd/skills/<이름>/SKILL.md`. 공식 Codex용으로 생성한 67개 스킬. 사용자가 `$gsd-help`, `$gsd-progress`, `$gsd-plan-phase` 등의 이름을 쓰거나 GSD 사용을 요청하면 실제 파일을 읽는다. |
| pptx/docx/pdf, Adobe, design:* 등 | 이름만으로 설치돼 있다고 가정하지 않는다. 현재 제공 도구/스킬을 먼저 조회하고, 없으면 design-flow의 명시된 대체 경로를 사용한다. |

## GSD의 현재 세션 도구 대응

공식 설치기는 Codex CLI용 설정·역할·훅도 `/workspace/ai-config/gsd` 안에 생성했다. 이 디렉터리는 자료 저장 위치이며, 현재 플랫폼의 CODEX_HOME이나 로그인 경로를 변경하지 않는다. 자동 훅 및 네이티브 역할 라우팅이 이 세션에서 활성화됐다는 뜻은 아니다.

- 원문 Task/spawn_agent의 `agent_type`은 현재 collaboration.spawn_agent 스키마에 없다. 허용되는 위임이면 해당 `/workspace/ai-config/gsd/agents/gsd-*.md` 역할 지침을 프롬프트에서 읽게 하고 `task_name`과 `message`로 전달한다. 실제 제공 스키마만 사용한다. 자동 위임 권한이 없으면 같은 절차를 현재 에이전트가 순차 실행한다.
- wait/close_agent도 실제 제공 collaboration 도구로 대응한다. 없는 API를 호출하지 않는다. 모델·추론 설정은 상위 지침을 따른다.
- GSD 워크플로의 `@/workspace/...` 참조는 실제 파일을 읽어 해석한다. 셸 확장이나 자동 include를 가정하지 않는다.
- 현재 작업의 `.planning`은 사용자가 GSD 작업을 시작할 때 생성한다. 설치만으로 기존 프로젝트를 new-project로 초기화하거나 커밋·PR·배포를 실행하지 않는다.
- GSD 도구는 `gsd-sdk query ...`와 `node /workspace/ai-config/gsd/get-shit-done/bin/gsd-tools.cjs ...`로 실행할 수 있다. 공식 SDK의 고정 lockfile로 실행 의존성을 설치했다. `gsd-sdk run`은 별도 에이전트 실행·인증을 요구하므로 이 환경의 기본 경로는 query와 현재 세션의 워크플로 실행이다. 별도 Claude 로그인은 하지 않았다.
- 전역 `~/.gsd/defaults.json`은 이 환경에서 쓸 수 없다. 기본값과 프로젝트 `.planning/config.json`을 사용하며 HOME/CODEX_HOME을 바꿔 우회하지 않는다.
- GSD ship/new-project 등의 명령이 머지·게시·삭제를 요구하면 현재 사용자 권한 범위를 먼저 적용한다. 자동 승인·검사 무력화·권한 우회 옵션은 사용하지 않는다.

## 실행 환경

셸 명령 전에 `source /workspace/ai-config/env.sh`를 사용한다. Node 22, npm 캐시, Playwright 다운로드 위치, Impeccable 캐시를 쓰기 가능한 workspace로 연결한다. PATH에 기존 Codex 실행기보다 앞서는 Codex 래퍼를 설치하지 않는다.

Impeccable: `/workspace/ai-config/skills/impeccable/scripts/impeccable` 사용. 바이너리는 원본 체크섬으로 검증했다. .claude용 훅 자동 등록은 하지 않는다. 편집 후 필요할 때 해당 스킬의 점검 절차를 수동 실행한다. 프로젝트에서 브라우저 사용을 금지하면 그 규칙을 따른다.

설치 검증: `python3 /workspace/ai-config/verify.py`.
프로젝트 스킬 링크: `<체크아웃>/.agents/skills/`. 새 세션 자동 탐지는 새 작업에서 확인해야 하며, 현재 세션에서는 위의 절대 경로를 읽어 바로 사용할 수 있다.

## 여러 저장소의 기본 환경

공통 설치는 특정 프로젝트의 npm install·빌드·서버 실행을 하지 않는다. `python3 /workspace/ai-config/connect.py`로 현재 프로젝트를 자동 탐지해 연결하고, 새 저장소의 의존성과 검증은 해당 저장소의 지침·manifest·lockfile·CI에 맞춰 작업할 때 준비한다. 상세 절차는 BASE-ENVIRONMENT.md를 읽는다. 예전 보고 앱 절차는 projects/report-261128/README.md의 선택적 예제다.

시각 제작에서 prompt-clarify → design-flow는 두 스킬을 실제로 읽는 내부 호출 순서이며 사용자에게 각각 질문을 보내는 순서가 아니다. 첫 실질 응답은 개선 프롬프트·매체별 시안·추천·필수 질문을 하나로 전달한다. 선택 답변은 일반 제작의 통합 승인이다. 분야별 확인 목록은 내부 점검 후보이며, 필수 질문의 판단과 개수는 개정된 prompt-clarify 규칙을 따른다. 명시적 바로 제작·작은 수정·프롬프트만 요청은 해당 예외 분기를 적용한다. 실제 사용 가능한 질문 도구와 시안 도구를 선택하고 지원되지 않는 경우 텍스트 대체임을 명시한다. 사용자 응답에서 별도 승인 요구를 이미 허가된 범위에 반복하지 않는다.
