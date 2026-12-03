import json, re

with open('knowledge/submit-2026-12-02/SWARM-TRIAGE-INPUT.md') as f:
    lines = f.readlines()

print(f'Total lines: {len(lines)}')
h_items = []
m_items = []
for i, line in enumerate(lines, 1):
    line = line.rstrip()
    if line.startswith('- [H] '):
        h_items.append((i, line[5:]))
    elif line.startswith('- [M] '):
        m_items.append((i, line[5:]))

print(f'\nH items: {len(h_items)}')
for l, item in h_items:
    print(f'  L{l}: {item[:80]}')

print(f'\nM items: {len(m_items)}')
for l, item in m_items:
    print(f'  L{l}: {item[:80]}')
