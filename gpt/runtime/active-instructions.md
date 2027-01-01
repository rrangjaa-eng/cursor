# 기존 Markdown·설정의 현재 적용

작업 기록과 공통 선호의 보관에는 STORAGE.md의 저장소 중심 원칙을 적용한다. 공통 설정·검증 기록은 cursor/gpt, 프로젝트 맥락과 산출물은 해당 프로젝트 저장소가 기준이다. 실행 사본이나 임시 캐시만 갱신한 것을 원격 저장 완료로 보고하지 않는다.

원문 `plant8-env/CLAUDE.md`의 4절을 기반으로 개정한 공통 지침을 `/workspace/AGENTS.md`에 적용한다. 원문 사본은 변경 없이 유지하며, 질문·시안 흐름은 개정 지침이 우선한다. `/workspace/ai-config/plant8-CLAUDE.md`는 원문 사본이다. 현재 요청과 상위 지침이 우선하고, 원문에서 특정 작업에만 적용하는 규칙은 원래 범위를 유지한다.

## 항상 적용하는 사용자 기본값

- 한국어로 짧게, 결과와 다음 행동부터 말한다.
- 이미 정한 기준과 이미 허가된 작업은 다시 묻지 않는다.
- 가정과 미확인 사항을 구분하고 실제 확인한 것만 완료했다고 말한다.
- 범위 밖 변경·불필요한 복잡성을 더하지 않는다. 기존 파일과 변경을 보존한다.
- 비밀값을 저장소·문서·대화에 쓰지 않는다. 메일 등 외부 전송은 사용자 요청 범위를 따른다.
- 원문의 에이전트 절차는 현재 플랫폼의 도구 스키마·위임 권한에 맞춰 실행한다. 기본 모델을 임의 변경하지 않는다.

## 작업 전에 반드시 읽는 원문

| 작업 | 적용할 Markdown 원문 |
| --- | --- |
| 코드·오류·설정 구현 | skills/code-flow/SKILL.md, principles.md, report.md |
| 문서·메일·계획 작성 | skills/prompt-clarify/SKILL.md, defaults.md, references/의 해당 분야 문서. 사무 문서는 document-forms.md의 형식 사용 |
| 시각 결과물·디자인 | skills/design-flow/SKILL.md, taste.md, slop-check.md, specs/의 해당 규격표 |
| 외부 디자인·설명 스킬 | skills/의 해당 SKILL.md와 그 문서가 지정하는 reference/references 문서 |
| 프로젝트 개발 | 각 저장소의 CLAUDE.md·AGENTS.md·docs/RULES.md 등 로컬 지침. 보고 앱의 docs/design/STANDARD.md는 화면 작업 때 적용 |
| GSD 사용 | gsd/skills/의 해당 SKILL.md, 실행 컨텍스트에 적힌 workflows·references, 역할 agents 문서 |

표의 skills/·gsd/ 경로는 `/workspace/ai-config/` 아래다. 모든 기존 Markdown 81개의 목록과 체크섬은 instructions-index.md에 있으며, 변경된 두 스킬의 적용 버전과 원본 해시를 구분하며 나머지 내용과 참조는 보존한다.

## 설정값의 처리

prompt-clarify/defaults.md의 한국어·응답 길이·재질문 규칙을 위에 반영했다. 예시로 표시된 항목은 확정된 사용자 선호로 바꾸지 않는다. design-flow/taste.md의 미정/빈칸도 임의로 채우지 않는다.

Impeccable의 VERSION·engine-checksums.txt는 실행기 버전과 무결성 검사에 사용한다. UI/UX CSV·JSON·글꼴은 해당 스킬의 참조 자료로 사용한다. GSD의 config.toml·agents·hooks는 별도 보존하며, 파일이 존재한다는 이유로 플랫폼 자동 훅이나 역할 라우터가 켜졌다고 주장하지 않는다. GSD_RUNTIME·GSD_AGENTS_DIR은 env.sh에 설정했다.

기존 Codex 로그인 래퍼는 별도 인증 저장소를 요구하는 도구이므로 현재 플랫폼 실행기·로그인에 덮어쓰지 않는다. 원문과 복원 조건은 cursor/plant8-env/codex-cloud 및 보관 문서에서 확인할 수 있다.

## 권한·플랫폼에 맞춘 해석

원문의 승인 절차는 이미 허가된 작업에 중복 확인을 요구하지 않는다. 코드 변경의 커밋·검토 규칙은 사용자 요청 범위에 적용하고, 배포·머지 등 별도 권한이 필요한 작업을 자동 실행하지 않는다. 현재 Cloud 작업은 이미 격리되어 있으므로 사용자가 요청하지 않은 worktree는 만들지 않는다. 이 차이와 도구 이름의 대응은 codex-bridge.md에 기록했다.

시각 제작에서 prompt-clarify → design-flow는 두 스킬을 실제로 읽는 내부 호출 순서이며 사용자에게 각각 질문을 보내는 순서가 아니다. 첫 실질 응답은 개선 프롬프트·매체별 시안·추천·필수 질문을 하나로 전달한다. 선택 답변은 일반 제작의 통합 승인이다. 분야별 확인 목록은 내부 점검 후보이며, 필수 질문의 판단과 개수는 개정된 prompt-clarify 규칙을 따른다. 명시적 바로 제작·작은 수정·프롬프트만 요청은 해당 예외 분기를 적용한다. 실제 사용 가능한 질문 도구와 시안 도구를 선택하고 지원되지 않는 경우 텍스트 대체임을 명시한다. 사용자 응답에서 별도 승인 요구를 이미 허가된 범위에 반복하지 않는다.
