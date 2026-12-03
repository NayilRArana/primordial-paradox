import json

# === data/enemies/all.json (f0118, f0115) ===
with open('data/enemies/all.json') as f:
    enemies_data = json.load(f)
enemies = enemies_data['enemies']
print(f'ENEMIES: {len(enemies)} total')

# Find deck_hound
for i, e in enumerate(enemies):
    name = e.get('name', '')
    if 'deck' in str(name).lower():
        print(f'\n=== f0118: deck_hound at index {i} ===')
        print(f'name: {name}')
        print(f'max_hp: {e.get("max_hp")}')
        print(f'spare_hp_percent: {e.get("spare_hp_percent")}')
        print(f'trust_to_spare: {e.get("trust_to_spare")}')
        # Check spare logic
        max_hp = e.get('max_hp', 0)
        spare_pct = e.get('spare_hp_percent', 0)
        threshold = max_hp * spare_pct / 100.0
        print(f'spare threshold (max_hp * spare_hp_percent/100): {max_hp} * {spare_pct} / 100 = {threshold}')
        # Integer HP above 0
        for hp in range(0, max_hp + 1):
            if hp > 0 and hp < threshold:
                print(f'  hp={hp}: would spare (below threshold {threshold})')
        break

# Find morgan
for i, e in enumerate(enemies):
    name = e.get('name', '')
    if 'morgan' in str(name).lower():
        print(f'\n=== f0115: morgan at index {i} ===')
        print(f'name: {name}')
        print(f'max_hp: {e.get("max_hp")}')
        print(f'patterns: {e.get("patterns")}')
        print(f'route_kind: {e.get("route_kind")}')
        break

# List all enemy names and ids
print('\n=== All enemy ids/names ===')
for i, e in enumerate(enemies):
    print(f'  {i}: id={e.get("id")}, name={e.get("name")}, max_hp={e.get("max_hp")}, patterns={e.get("patterns")}')
