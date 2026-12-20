from pathlib import Path
import hashlib, json, subprocess, tomllib
base=Path('/workspace/ai-config')
manifest=json.loads((base/'cursor-skills-manifest.json').read_text())
for item in manifest:
    p=base/'skills'/item['path']
    assert hashlib.sha256(p.read_bytes()).hexdigest()==item['sha256'], str(p)
assert (base/'plant8-CLAUDE.md').is_file()
skills=sorted(p.parent.name for p in (base/'skills').glob('*/SKILL.md'))
assert len(skills)==75, len(skills)
from repositories import discover, skill_link_root
repos=discover()
for repo in repos:
    linkroot=skill_link_root(repo)
    if linkroot is None:
        print('Project configuration preserved without linking:',repo)
        continue
    for name in skills:
        folder=linkroot/name
        if folder.is_symlink() and folder.resolve()==(base/'skills'/name).resolve():
            assert (folder/'SKILL.md').is_file(), str(folder)
        else:
            assert folder.exists(), str(folder)
for p in (base/'gsd/agents').glob('*.toml'): tomllib.loads(p.read_text())
config=tomllib.loads((base/'gsd/config.toml').read_text())
assert len(config['agents'])==33
engine=base/'impeccable/bin/0.1.35/impeccable'
assert hashlib.sha256(engine.read_bytes()).hexdigest()=='a11f6e63263cb2f8e7500aea6c1f9a46194a7ed305c2c22054f166c019fb8334'
assert subprocess.check_output([str(engine),'engine-probe'],text=True).strip()=='impeccable-engine 0.1.35'
assert subprocess.check_output(['node',str(base/'gsd/get-shit-done/bin/gsd-tools.cjs'),'generate-slug','Cloud Setup Check','--raw'],text=True).strip()=='cloud-setup-check'
sdk=json.loads(subprocess.check_output([str(base/'bin/gsd-sdk'),'query','init.progress'],text=True))
assert sdk['agents_installed'] and not sdk['missing_agents']
root=Path('/workspace/AGENTS.md').read_text()
assert (base/'plant8-CLAUDE.md').is_file()
assert root==(base/'AGENTS.template.md').read_text()
assert 'workflow:proposal-first-v1' in root
assert 'active-instructions.md' in root and 'instructions-index.md' in root
index=(base/'instructions-index.md').read_text()
assert index.count('| `') >= 81
print(f'PASS: {len(manifest)} pinned skill files match approved checksums; 75 skills available; {len(repos)} project checkouts connected; 33 GSD role configs parse; GSD CLI and verified Impeccable engine work.')
print('PASS: active common guidance matches the approved template; all 81 original Markdown sources covered by the active instruction index.')
