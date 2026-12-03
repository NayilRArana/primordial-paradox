with open('D:/Temp/pp-tmp/r2_paths_prefixed.txt', encoding='utf-8') as fh:
    paths = [l.strip() for l in fh if l.strip()]
local = []
for p in paths:
    if p.startswith('projects/primordial-paradox/'):
        local.append(p[len('projects/primordial-paradox/'):])
with open('D:/Temp/pp-tmp/r2_nested.txt', 'w', encoding='utf-8', newline='\n') as fh:
    for p in local:
        fh.write(p + '\n')
print(len(local), 'nested paths')
# also add data/encounters/all.json if modified vs nested HEAD
import subprocess
r = subprocess.run(['git', 'diff', '--name-only'], capture_output=True, text=True, cwd='D:/AI Agent Automations/Shared/projects/primordial-paradox')
print('nested diff files:', len(r.stdout.splitlines()))
