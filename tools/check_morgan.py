import json

# Check morgan_cutlass_lanes in patterns
with open('data/patterns/all.json') as f:
    patterns_data = json.load(f)

print('Patterns type:', type(patterns_data))
if isinstance(patterns_data, dict):
    print('Keys:', list(patterns_data.keys())[:10])
    print('Has PATTERNS:', 'PATTERNS' in patterns_data)
    # Check for morgan_cutlass_lanes
    if 'PATTERNS' in patterns_data:
        patterns = patterns_data['PATTERNS']
        if isinstance(patterns, dict):
            print(f'PATTERNS count: {len(patterns)}')
            for k in list(patterns.keys()):
                if 'morgan' in str(k).lower() or 'cutlass' in str(k).lower():
                    print(f'  Found: {k}')
                    print(f'  Value: {json.dumps(patterns[k])[:500]}')

# Also check morgan in enemies
with open('data/enemies/all.json') as f:
    enemies_data = json.load(f)
enemies = enemies_data['enemies']
for e in enemies:
    if e.get('id') == 'morgan':
        print(f'\nMorgan patterns: {e.get("patterns")}')

# Check if morgan_cutlass_lanes is referenced anywhere
import subprocess
result = subprocess.run(['grep', '-r', 'morgan_cutlass_lanes', 'data/'], capture_output=True, text=True)
print('\ngrep morgan_cutlass_lanes in data/:')
print(result.stdout[:2000])
