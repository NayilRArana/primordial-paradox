#!/usr/bin/env python3
"""Install tools/hooks/pre-commit as .git/hooks/pre-commit (copy, LF endings, executable)."""
import os
import stat
import subprocess
import sys

root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
git_dir = subprocess.run(["git", "-C", root, "rev-parse", "--git-path", "hooks"], capture_output=True, text=True).stdout.strip()
hooks = git_dir if os.path.isabs(git_dir) else os.path.join(root, git_dir)
os.makedirs(hooks, exist_ok=True)
with open(os.path.join(root, "tools", "hooks", "pre-commit"), "rb") as fh:
    body = fh.read().replace(b"\r\n", b"\n")
dest = os.path.join(hooks, "pre-commit")
with open(dest, "wb") as fh:
    fh.write(body)
os.chmod(dest, os.stat(dest).st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
print("installed", dest)
