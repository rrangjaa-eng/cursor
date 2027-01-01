"""Find project checkouts while excluding environment-owned dependency caches."""
from pathlib import Path
import os
import subprocess

WORKSPACE = Path('/workspace')

def repository_root(path):
    path = Path(path).resolve()
    if not path.is_relative_to(WORKSPACE) or path == WORKSPACE:
        raise ValueError('Project must be below /workspace: '+str(path))
    root = Path(subprocess.check_output(
        ['git', 'rev-parse', '--show-toplevel'], cwd=path, text=True).strip()).resolve()
    if root != path:
        raise ValueError('Pass the checkout root: '+str(root))
    return root

def discover():
    result = []
    def fail(error):
        raise error
    for location, dirs, files in os.walk(WORKSPACE, onerror=fail, followlinks=False):
        path = Path(location)
        dirs[:] = [d for d in dirs if d not in {'.git', 'node_modules', '__pycache__'}
                   and path / d not in {WORKSPACE / '.setup', WORKSPACE / 'ai-config'}]
        if path == WORKSPACE or not (path / '.git').exists():
            continue
        root = repository_root(path)
        parent = subprocess.check_output(['git', 'rev-parse', '--show-superproject-working-tree'],
                                         cwd=root, text=True).strip()
        if not parent:
            result.append(root)
    return sorted(set(result))

def skill_link_root(repo):
    for path in [repo / '.agents', repo / '.agents/skills']:
        if path.is_symlink() or (path.exists() and not path.is_dir()):
            return None
    return repo / '.agents/skills'
