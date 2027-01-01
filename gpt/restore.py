"""Restore the common archive, accepting only exact previously managed bytes on upgrade."""
from pathlib import Path
import hashlib, json, shutil, sys

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def restore(archive, target):
    manifest=json.loads((archive/'archive-manifest.json').read_text())
    for entry in manifest['files']:
        p=archive/entry['path']
        assert p.is_file() and sha(p)==entry['sha256'] and p.stat().st_size==entry['bytes'], f'Archive changed: {p}'
    previous=json.loads((archive/'upgrade-proposal-first.json').read_text())['runtime_previous_sha256']
    source=archive/'runtime'
    files={str(p.relative_to(source)):p for p in source.rglob('*') if p.is_file()}
    files['AGENTS.template.md']=archive/'AGENTS.template.md'
    conflicts=[]
    changes=[]
    for rel,p in sorted(files.items()):
        dst=target/rel
        if any(parent.is_symlink() for parent in (dst,*dst.parents) if parent==target or target in parent.parents):
            conflicts.append(str(dst)); continue
        if dst.exists():
            if not dst.is_file(): conflicts.append(str(dst)); continue
            if dst.read_bytes()==p.read_bytes(): continue
            if previous.get(rel)!=sha(dst): conflicts.append(str(dst)); continue
        changes.append((p,dst))
    if conflicts:
        raise SystemExit('Existing configuration preserved; resolve differences before restoring:\n'+'\n'.join(conflicts))
    for p,dst in changes:
        dst.parent.mkdir(parents=True,exist_ok=True)
        shutil.copy2(p,dst)
    for rel in ('bin/gsd-sdk','install.sh'):
        (target/rel).chmod(0o755)
    print(f'Restored {len(changes)} approved files; preserved unrelated settings.')

if __name__=='__main__':
    restore(Path(sys.argv[1]),Path(sys.argv[2]))
