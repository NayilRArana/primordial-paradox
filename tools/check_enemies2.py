import json

with open('data/enemies/all.json') as f:
    data = json.load(f)

print('Keys:', list(data.keys()))
print('Format:', data.get('format'))
print('Kind:', data.get('kind'))
enemies = data.get('enemies', [])
print('Enemies count:', len(enemies))
print('First 5 keys in enemy:', list(enemies[0].keys()) if enemies else 'none')

# Find deck_hound
for i, e in enumerate(enemies):
    name = e.get('name', '')
    if 'deck_hound' in str(name).lower():
        print(f'--- deck_hound at index {i} ---')
        print(json.dumps(e, indent=2))
