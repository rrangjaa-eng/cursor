#!/bin/bash
set -euo pipefail
gpt_archive_root=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
python3 - "$gpt_archive_root" <<'PY'
from pathlib import Path
import sys, shutil, hashlib, json
archive=Path(sys.argv[1]); source=archive/'runtime'; target=Path('/workspace/ai-config')
manifest=archive/'archive-manifest.json'
if manifest.exists():
    for entry in json.loads(manifest.read_text())['files']:
        p=archive/entry['path']
        assert hashlib.sha256(p.read_bytes()).hexdigest()==entry['sha256'], f'Archive changed: {p}'
files=[p for p in source.rglob('*') if p.is_file()]
conflicts=[]
for p in files:
    dst=target/p.relative_to(source)
    if dst.exists() and (not dst.is_file() or dst.read_bytes()!=p.read_bytes()): conflicts.append(str(dst))
if conflicts: raise SystemExit('Existing configuration preserved; resolve differences before restoring:\n'+'\n'.join(conflicts))
for p in files:
    dst=target/p.relative_to(source); dst.parent.mkdir(parents=True,exist_ok=True)
    if not dst.exists(): shutil.copy2(p,dst)
(target/'bin/gsd-sdk').chmod(0o755)
(target/'install.sh').chmod(0o755)
PY
bash /workspace/ai-config/install.sh
