import json

with open('data/enemies/all.json') as f:
    data = json.load(f)
enemies = data['enemies']
for i, e in enumerate(enemies):
    name = e.get('name', '')
    if 'deck' in str(name).lower():
        print(f'index {i}, name={name}')
        print(json.dumps(e, indent=2))
