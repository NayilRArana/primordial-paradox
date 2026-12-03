import json

with open('data/patterns/all.json') as f:
    patterns_data = json.load(f)

print('Keys:', list(patterns_data.keys()))
print('Kind:', patterns_data.get('kind'))
patterns = patterns_data.get('patterns', [])
print(f'Patterns count: {len(patterns)}')

# Find morgan_cutlass_lanes
for i, p in enumerate(patterns):
    pid = p.get('id', '')
    if 'morgan' in str(pid).lower() or 'cutlass' in str(pid).lower():
        print(f'\n=== morgan_cutlass_lanes at index {i} ===')
        print(json.dumps(p, indent=2))

# Check all patterns that contain 'cutlass'
print('\n=== All patterns with cutlass ===')
for i, p in enumerate(patterns):
    pid = p.get('id', '')
    if 'cutlass' in str(pid).lower():
        print(f'  {i}: {pid}')

# Check morgan in enemies
with open('data/enemies/all.json') as f:
    enemies_data = json.load(f)
enemies = enemies_data['enemies']
for e in enemies:
    if e.get('id') == 'morgan':
        print(f'\nMorgan in enemies:')
        print(json.dumps(e, indent=2))
