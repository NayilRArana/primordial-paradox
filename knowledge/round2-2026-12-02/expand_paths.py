import os

base = 'D:/AI Agent Automations/Shared/projects/primordial-paradox'
out = []
for root, dirs, files in os.walk(os.path.join(base, 'knowledge', 'round2-2026-12-02')):
    dirs[:] = [d for d in dirs if d != '__pycache__']
    for fn in files:
        if fn.startswith('debug_cache'):
            continue
        full = os.path.join(root, fn)
        rel = os.path.relpath(full, base).replace(os.sep, '/')
        out.append(rel)

with open('D:/Temp/pp-tmp/r2_paths.txt', encoding='utf-8') as fh:
    old = [l.strip() for l in fh if l.strip()]
old = [p for p in old if not p.startswith('knowledge/round2-2026-12-02')]
all_paths = sorted(set(old + out))
print(len(all_paths), "paths total")
with open('D:/Temp/pp-tmp/r2_paths_prefixed.txt', 'w', encoding='utf-8', newline='\n') as fh:
    for p in all_paths:
        fh.write('projects/primordial-paradox/' + p + '\n')
