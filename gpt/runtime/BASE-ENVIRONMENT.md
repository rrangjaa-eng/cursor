# 여러 프로젝트에서 사용하는 기본 환경

장기 기록의 기준은 연결된 원격 저장소다. 공통 지침·설정·검증 기록은 cursor/gpt, 각 프로젝트의 요구·결정·진행 상태·산출물은 해당 저장소에 보관한다. STORAGE.md를 따른다. 캐시와 실행용 사본은 작업 재개를 위한 유일한 기록으로 사용하지 않는다.

## 공통으로 준비되는 것

기존 사용자 Markdown 지침과 기본값, cursor 스킬 8개, GSD 스킬 67개·역할 자료, Node 22, Impeccable 검증 실행기, workspace 캐시를 공통으로 준비한다. 특정 앱이 없어도 공통 도구 설치·검증이 가능하다.

`install.sh`는 공통 도구만 설치한다. 프로젝트 의존성 설치·빌드·서버 실행·데이터베이스 변경·.planning 생성은 자동으로 하지 않는다. 기존 프로젝트 체크아웃·파일은 유지한다.

## 저장소 추가 후

환경 설정에서 저장소를 추가하고 작업을 시작한다. 에이전트는 공통 지침과 해당 프로젝트의 AGENTS.md·CLAUDE.md·README·버전 고정·lockfile·CI 명령을 먼저 읽는다. 필요한 도구·서비스·비밀 변수의 이름과 유무를 확인하고 프로젝트에 맞는 설치와 검증을 수행한다.

기본 연결은 `/workspace` 아래의 실제 Git 체크아웃을 자동 탐지한다. 중첩 경로와 .git 파일로 된 체크아웃도 처리하고, submodule 및 환경 소유 캐시는 일반 프로젝트로 선언하지 않는다. 사용자별 지침·기존 동명 스킬은 덮어쓰지 않는다.

```bash
source /workspace/ai-config/env.sh
python3 /workspace/ai-config/connect.py
# 저장소 하나만 연결하려면:
python3 /workspace/ai-config/connect.py --repo /workspace/실제/저장소경로
python3 /workspace/ai-config/verify.py
```

Git 체크아웃이 없는 작업도 공통 환경에서 진행할 수 있다. 공통 지침은 `/workspace/AGENTS.md`, 전체 원문은 instructions-index.md를 따른다. 저장소별 요구사항·진행 기록·의존성은 해당 프로젝트에 둔다.

`cursor`는 이 공통 구성의 원본 보관 저장소다. 실행 중의 연결·검증은 그 체크아웃이나 기존 보고 앱의 존재를 요구하지 않고 이미 복원된 ai-config 자료를 사용한다. 재복원할 때는 cursor/gpt/restore.sh를 사용한다.

기존 보고 앱은 선택적 예제로 projects/report-261128/README.md에 분리했다. 기본 설정 변경은 기존 저장소를 삭제하거나 계정의 기본 환경 선택을 자동 변경하는 작업이 아니다. 환경 게시 후 새 작업에서 이 환경을 선택해야 한다.
