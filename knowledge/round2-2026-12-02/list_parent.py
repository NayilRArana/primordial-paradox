import subprocess

SHARED = 'D:/AI Agent Automations/Shared'
r = subprocess.run(['git', 'status', '--short', 'projects/primordial-paradox/'], capture_output=True, text=True, cwd=SHARED)
lines = r.stdout.splitlines()
print(f"parent status lines: {len(lines)}")
exclude = [
    'knowledge/swarm_audit/', 'knowledge/submit-2026-12-02/', 'knowledge/swarm_audit_20261201/',
    'knowledge/swarm_audit_r1_20261202/', 'tools/idle_check.log.old', 'knowledge/ember_usage.jsonl',
    'knowledge/PROVENANCE.md', 'knowledge/round2-2026-12-02/debug_cache', '.log', '__pycache__',
]
paths = []
for line in lines:
    p = line[3:].strip()
    if ' -> ' in p:
        p = p.split(' -> ')[1]
    if any(x in p for x in exclude):
        print('exclude:', p)
        continue
    if p.endswith('/'):
        # expand directory
        import os
        base = os.path.join(SHARED, p.replace('/', os.sep))
        for root, dirs, files in os.walk(base):
            dirs[:] = [d for d in dirs if d != '__pycache__']
            for fn in files:
                rel = os.path.relpath(os.path.join(root, fn), SHARED).replace(os.sep, '/')
                if any(x in rel for x in exclude):
                    continue
                paths.append(rel)
        continue
    paths.append(p)
paths = sorted(set(paths))
print(f"paths: {len(paths)}")
with open('D:/Temp/pp-tmp/r2_paths_parent.txt', 'w', encoding='utf-8', newline='\n') as fh:
    for p in paths:
        fh.write(p + '\n')
