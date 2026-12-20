#!/bin/bash
set -euo pipefail
gpt_archive_root=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
python3 "$gpt_archive_root/restore.py" "$gpt_archive_root" /workspace/ai-config
bash /workspace/ai-config/install.sh
