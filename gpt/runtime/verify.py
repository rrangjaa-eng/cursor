from pathlib import Path
import hashlib, json, subprocess, tomllib
base=Path('/workspace/ai-config')
manifest=json.loads((base/'cursor-skills-manifest.json').read_text())
for item in manifest:
    p=base/'skills'/item['path']
    assert hashlib.sha256(p.read_bytes()).hexdigest()==item['sha256'], str(p)
assert (base/'plant8-CLAUDE.md').read_bytes()==Path('/workspace/cursor/plant8-env/CLAUDE.md').read_bytes()
skills=sorted(p.parent.name for p in (base/'skills').glob('*/SKILL.md'))
assert len(skills)==75, len(skills)
for repo in ['261128_report','cursor']:
    for name in skills:
        p=Path('/workspace')/repo/'.agents/skills'/name/'SKILL.md'
        assert p.is_file(), str(p)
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
assert (base/'plant8-CLAUDE.md').read_text() in root
assert 'active-instructions.md' in root and 'instructions-index.md' in root
index=(base/'instructions-index.md').read_text()
original_md=subprocess.check_output(['git','ls-tree','-r','--name-only','ad5bbb15e296e1c9b3549269fe677c713c3a2809'],cwd='/workspace/cursor',text=True).splitlines()
original_md=[x for x in original_md if x.endswith('.md')]
assert len(original_md)==81
assert all('`'+path+'`' in index for path in original_md)
print(f'PASS: {len(manifest)} original files unchanged; 75 skills readable in each repository; 33 GSD role configs parse; GSD CLI and verified Impeccable engine work.')
print('PASS: original common instructions embedded in AGENTS.md; all 81 original Markdown files covered by the active instruction index.')
