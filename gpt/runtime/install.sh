#!/bin/bash
set -euo pipefail
cd /workspace
mkdir -p /workspace/.setup/tools /workspace/.setup/npm-cache /workspace/ai-config/vendor
python3 - <<'PY'
from pathlib import Path
import subprocess, hashlib, base64, tarfile
node_root=Path('/workspace/.setup/tools/node-v22.24.0-linux-x64')
if not (node_root/'bin/node').is_file():
    archive=Path('/workspace/.setup/tools/node-v22.24.0-linux-x64.tar.xz')
    subprocess.run(['curl','-fsS','https://nodejs.org/dist/v22.24.0/node-v22.24.0-linux-x64.tar.xz','-o',str(archive)],check=True)
    assert hashlib.sha256(archive.read_bytes()).hexdigest()=='d97f6cf3dcda8aac8401ffc168b0e6b6debb387a10816752e40e4bc88de33fa2'
    with tarfile.open(archive) as t: t.extractall(node_root.parent,filter='data')
package=Path('/workspace/ai-config/vendor/gsd-1.42.3/package')
if not (package/'bin/install.js').is_file():
    archive=Path('/workspace/.setup/gsd-1.42.3.tgz')
    subprocess.run(['curl','-fsS','https://registry.npmjs.org/get-shit-done-cc/-/get-shit-done-cc-1.42.3.tgz','-o',str(archive)],check=True)
    integrity='sha512-'+base64.b64encode(hashlib.sha512(archive.read_bytes()).digest()).decode()
    assert integrity=='sha512-3sQoRYFl7v7dju3LXq7sE3pnufGHF7R6xfDU1DaH2+YYe4V6+dhoaUo4KoBHvjtLQ8UATUX3hWofHg+tAUUALQ=='
    with tarfile.open(archive) as t: t.extractall(package.parent,filter='data')
PY
source /workspace/ai-config/env.sh
if [ ! -f /workspace/ai-config/gsd/get-shit-done/VERSION ]; then
  node /workspace/ai-config/vendor/gsd-1.42.3/package/bin/install.js --codex --global --config-dir /workspace/ai-config/gsd --no-sdk
fi
cd /workspace/ai-config/vendor/gsd-1.42.3/package/sdk
npm ci --omit=dev --ignore-scripts --no-audit --no-fund
cd /workspace
python3 /workspace/ai-config/connect.py
if [ ! -f /workspace/ai-config/impeccable/bin/0.1.35/impeccable ]; then
  mkdir -p /workspace/ai-config/impeccable/bin/0.1.35
  curl -fsSL https://github.com/pbakaus/impeccable/releases/download/engine-v0.1.35/impeccable-linux-x64 -o /workspace/ai-config/impeccable/bin/0.1.35/impeccable
fi
python3 - <<'PY'
from pathlib import Path
import hashlib
p=Path('/workspace/ai-config/impeccable/bin/0.1.35/impeccable')
assert hashlib.sha256(p.read_bytes()).hexdigest()=='a11f6e63263cb2f8e7500aea6c1f9a46194a7ed305c2c22054f166c019fb8334'
p.chmod(0o755)
PY
cd /workspace/261128_report
npm ci --no-audit --no-fund
python3 /workspace/ai-config/verify.py
