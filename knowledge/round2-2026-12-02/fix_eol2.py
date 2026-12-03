import subprocess

def runb(args):
    return subprocess.run(args, capture_output=True)

out = runb(['git', 'diff', '--name-only']).stdout.decode('utf-8', 'replace').splitlines()
print(f"changed files: {len(out)}", flush=True)
fixed, skipped = [], []
for f in out:
    head = runb(['git', 'show', f'HEAD:{f}'])
    if head.returncode != 0:
        skipped.append((f, 'no HEAD'))
        continue
    if b'\x00' in head.stdout:
        skipped.append((f, 'binary HEAD'))
        continue
    if b'\r\n' in head.stdout:
        skipped.append((f, 'HEAD is CRLF'))
        continue
    try:
        with open(f, 'rb') as fh:
            data = fh.read()
    except Exception as e:
        skipped.append((f, str(e)))
        continue
    if b'\x00' in data:
        skipped.append((f, 'binary worktree'))
        continue
    if b'\r\n' in data:
        data = data.replace(b'\r\n', b'\n')
        with open(f, 'wb') as fh:
            fh.write(data)
        fixed.append(f)
    else:
        skipped.append((f, 'already LF'))
print(f"fixed: {len(fixed)}")
for f in fixed:
    print(" fixed:", f)
print(f"skipped: {len(skipped)}")
for f, r in skipped:
    print(f" skip ({r}):", f)
