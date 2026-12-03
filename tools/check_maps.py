import json

# === data/maps/all.json (f0190) ===
with open('data/maps/all.json') as f:
    maps_data = json.load(f)

print('Maps type:', type(maps_data))
if isinstance(maps_data, dict):
    print('Keys:', list(maps_data.keys())[:10])
elif isinstance(maps_data, list):
    print('List length:', len(maps_data))

# Find quay_dock_office
def find_quay_dock_office(obj, path=''):
    if isinstance(obj, dict):
        for k, v in obj.items():
            if 'quay_dock_office' in str(k).lower():
                print(f'Found at {path + "." + str(k)}: {json.dumps(v)[:500]}')
            else:
                find_quay_dock_office(v, path + '.' + str(k))
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            find_quay_dock_office(v, path + f'[{i}]')

find_quay_dock_office(maps_data)
