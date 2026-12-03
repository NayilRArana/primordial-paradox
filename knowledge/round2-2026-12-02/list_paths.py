import subprocess

def run(args):
    return subprocess.run(args, capture_output=True, text=True)

out = run(['git', 'status', '--short']).stdout.splitlines()
exclude_prefixes = [
    'knowledge/swarm_audit',
    'knowledge/submit-2026-12-02',
    'knowledge/swarm_audit_20261201',
    'knowledge/swarm_audit_r1_20261202',
    'tools/idle_check.log.old',
    'knowledge/ember_usage.jsonl',
    'knowledge/PROVENANCE.md',
    'knowledge/round2-2026-12-02/debug_cache',
    'knowledge/round2-2026-12-02/__pycache__',
]
paths = []
for line in out:
    if len(line) < 4:
        continue
    p = line[3:].strip()
    if ' -> ' in p:
        p = p.split(' -> ')[1]
    if any(p.startswith(x) for x in exclude_prefixes):
        print("exclude:", p)
        continue
    paths.append(p)
print(f"paths: {len(paths)}")
with open('D:/Temp/pp-tmp/r2_paths.txt', 'w', encoding='utf-8', newline='\n') as fh:
    for p in paths:
        fh.write(p + '\n')
