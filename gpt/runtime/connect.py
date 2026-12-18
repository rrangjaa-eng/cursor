"""Connect pinned source skills without changing tracked repository files."""
from pathlib import Path
import subprocess, shutil, json, hashlib
base=Path('/workspace/ai-config')
source=Path('/workspace/cursor')
subprocess.run(['git','diff','--exit-code','--quiet','ad5bbb15e296e1c9b3549269fe677c713c3a2809','--','skills','plant8-env/CLAUDE.md'],cwd=source,check=True)
skills=base/'skills'; skills.mkdir(exist_ok=True)
for src in (source/'skills').iterdir():
    dst=skills/src.name
    if src.is_dir():
        if not dst.exists(): shutil.copytree(src,dst)
    elif not dst.exists(): shutil.copy2(src,dst)
original=base/'plant8-CLAUDE.md'
if not original.exists(): shutil.copy2(source/'plant8-env/CLAUDE.md',original)
for src in (base/'gsd/skills').iterdir():
    if not src.is_dir(): continue
    dst=skills/src.name
    if not dst.exists() and not dst.is_symlink(): dst.symlink_to(src,target_is_directory=True)
    assert dst.resolve()==src.resolve(), f'Conflicting skill: {dst}'
for repo in [Path('/workspace/261128_report'),source]:
    linkroot=repo/'.agents/skills'; linkroot.mkdir(parents=True,exist_ok=True)
    for src in skills.iterdir():
        if not src.is_dir() or not (src/'SKILL.md').exists(): continue
        dst=linkroot/src.name
        if not dst.exists() and not dst.is_symlink(): dst.symlink_to(src,target_is_directory=True)
        assert dst.resolve()==src.resolve(), f'Preserved conflicting skill: {dst}'
    # Local setup artifacts only; keep them out of commits without changing .gitignore.
    exclude=Path(subprocess.check_output(['git','rev-parse','--git-path','info/exclude'],cwd=repo,text=True).strip())
    if not exclude.is_absolute(): exclude=repo/exclude
    text=exclude.read_text() if exclude.exists() else ''
    if '/.agents/' not in text.splitlines(): exclude.write_text(text+'\n/.agents/\n')
root=Path('/workspace/AGENTS.md')
legacy_body='''# 이 클라우드 환경의 AI 작업 지침

먼저 `/workspace/ai-config/plant8-CLAUDE.md`와 `/workspace/ai-config/codex-bridge.md`를 읽고 적용한다. 저장소별 CLAUDE.md와 docs/RULES.md도 읽는다. 상위 지침과 사용자 명시 요청이 우선한다.

로컬 스킬: `/workspace/ai-config/skills/<이름>/SKILL.md`.
GSD: `/workspace/ai-config/gsd/skills/gsd-*/SKILL.md`.
기존 superpowers와 gstack-workflows는 제공된 cloud 스킬을 사용한다.
셸 준비: `source /workspace/ai-config/env.sh`.

각 Cloud 작업은 이미 격리되어 있다. 기존 체크아웃을 사용하고 사용자가 명시적으로 요청하지 않으면 worktree를 만들지 않는다.
'''
body='<!-- managed-by:cursor-gpt -->\n\n'+original.read_text()+'''\n\n# GPT/Codex 적용 연결

위 지침을 이 환경의 공통 규칙으로 적용한다. 상위 지침과 사용자의 현재 요청이 우선하며 이미 받은 허가를 다시 묻지 않는다.
시작 시 `/workspace/ai-config/codex-bridge.md`와 `/workspace/ai-config/active-instructions.md`를 읽는다.
모든 기존 Markdown 및 설정의 적용 위치는 `/workspace/ai-config/instructions-index.md`에 있다. 관련 작업을 시작하기 전에 해당 원문과 참조 문서를 읽고 적용한다.
한국어·짧은 결과 중심 응답, 기존 결정 재질문 금지, 실제 검증 결과만 보고하는 원래 기본값을 적용한다.
원문의 Skill 도구는 이 환경의 skills.read 또는 SKILL.md 파일 읽기에 연결한다. 기존 체크아웃을 사용하고 명시적 요청 없는 worktree 생성은 하지 않는다.
프로젝트의 CLAUDE.md·docs/RULES.md를 함께 적용하며 기존 파일은 유지한다.
셸 설정: `source /workspace/ai-config/env.sh`. 로컬 스킬: `/workspace/ai-config/skills/<이름>/SKILL.md`.
'''
if not root.exists(): root.write_text(body)
else:
    assert root.read_text() in (body,legacy_body), 'Existing AGENTS.md preserved; merge explicitly before continuing'
    if root.read_text()!=body: root.write_text(body)
manifest=[]
for src in sorted((source/'skills').rglob('*')):
    if src.is_file(): manifest.append({'path':str(src.relative_to(source/'skills')),'sha256':hashlib.sha256(src.read_bytes()).hexdigest()})
(base/'cursor-skills-manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
print('Connected 8 cursor skills and',len(list((base/'gsd/skills').glob('*/SKILL.md'))),'GSD skills to both repositories')
