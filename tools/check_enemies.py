import json

with open('data/enemies/all.json') as f:
    data = json.load(f)

print('Type:', type(data))
if isinstance(data, dict):
    print('Keys count:', len(data))
    for k in list(data.keys())[:20]:
        print('Key:', k)
    # find deck_hound
    for k, v in data.items():
        if 'deck_hound' in str(k).lower():
            print('Found deck_hound under key:', k)
            print(json.dumps(v, indent=2)[:3000])
elif isinstance(data, list):
    print('List length:', len(data))
    for i, item in enumerate(data):
        if i in (105, 130, 134):
            print(f'--- index {i} ---')
            print(json.dumps(item, indent=2)[:3000])
