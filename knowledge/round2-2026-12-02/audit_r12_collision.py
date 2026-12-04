import json, collections
d=json.load(open('data/maps/all.json'))
# also ship_sample
extra=[]
try:
    s=json.load(open('data/maps/ship_sample.json'))
    extra=s.get('maps',[])
except Exception as e:
    print("ship_sample", e)
maps=list(d['maps'])+extra
for m in maps:
    mid=m['id']; w=m['width']; h=m['height']
    legend=m.get('tile_legend',{})
    tiles=m['tiles']; col=m['collision']
    trig={}
    for t in m.get('triggers',[]) or []:
        trig[(t['x'],t['y'])]=t
    actors={}
    for a in m.get('actors',[]) or []:
        actors[(a['x'],a['y'])]=a['id']
    print(f"== {mid} {w}x{h}")
    # 1. collision solid but art floor
    bad=[]
    for y in range(h):
        row=col[y]; trow=tiles[y]
        for x in range(w):
            c=row[x]; ch=trow[x]
            kind=legend.get(ch,'?unknown')
            if c in '12' and kind=='floor':
                bad.append((x,y,ch,c))
    if bad:
        print(" SOLID+FLOOR-ART (invisible wall candidates):", bad[:80], "count", len(bad))
    # 2. collision walkable but art wall/prop (visible wall you can walk through / ghost)
    ghost=[]
    for y in range(h):
        row=col[y]; trow=tiles[y]
        for x in range(w):
            c=row[x]; ch=trow[x]
            kind=legend.get(ch,'?unknown')
            if c=='0' and kind in ('wall','prop','water'):
                # skip if trigger/actor explains? no, walkable wall is ghost
                ghost.append((x,y,ch,kind))
    if ghost:
        print(" WALKABLE+WALL/PROP/WATER-ART (ghost):", ghost[:60], "count", len(ghost))
    # 3. confirm triggers not touch: solid via code
    for (x,y),t in sorted(trig.items()):
        if t.get('touch'): continue
        ch=tiles[y][x] if y<h and x<w else '?'
        kind=legend.get(ch,'?')
        print(f"  confirm-solid trigger ({x},{y}) kind={t['kind']} id={t.get('id')} tile={ch!r} art={kind} col={col[y][x] if y<h else '?'}")
    # 4. actors
    for (x,y),aid in sorted(actors.items()):
        ch=tiles[y][x] if y<h and x<w else '?'
        kind=legend.get(ch,'?')
        print(f"  actor {aid} at ({x},{y}) tile={ch!r} art={kind} col={col[y][x] if y<h else '?'}")
    # 5. pedestrian markers (solid via code)
    for (x,y),t in sorted(trig.items()):
        if t.get('kind')=='marker' and t.get('marker_kind')=='pedestrian':
            ch=tiles[y][x] if y<h and x<w else '?'
            kind=legend.get(ch,'?')
            print(f"  ped marker ({x},{y}) id={t.get('id')} cond={t.get('condition')} tile={ch!r} art={kind} col={col[y][x] if y<h else '?'}")
