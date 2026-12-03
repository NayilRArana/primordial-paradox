import subprocess, sys

def run(args):
    return subprocess.run(args, capture_output=True, text=True)

# list changed files
out = run(['git', 'diff', '--name-only']).stdout.splitlines()
print(f"changed files: {len(out)}", flush=True)
fixed = []
skipped = []
for f in out:
    # check HEAD version line endings
    head = run(['git', 'show', f'HEAD:{f}'])
    if head.returncode != 0:
        skipped.append((f, 'no HEAD'))
        continue
    head_bytes = head.stdout.encode('utf-8', 'surrogateescape')
    if b'\r\n' in head_bytes:
        skipped.append((f, 'HEAD is CRLF'))
        continue
    # HEAD is LF: ensure worktree is LF
    try:
        with open(f, 'rb') as fh:
            data = fh.read()
    except Exception as e:
        skipped.append((f, str(e)))
        continue
    if b'\r\n' in data:
        data = data.replace(b'\r\n', b'\n')
        with open(f, 'wb') as fh:
            fh.write(data)
        fixed.append(f)
    else:
        skipped.append((f, 'already LF'))
print(f"fixed CRLF->LF: {len(fixed)}")
for f in fixed:
    print(" fixed:", f)
print(f"skipped: {len(skipped)}")
for f, r in skipped:
    print(f" skip ({r}):", f)
