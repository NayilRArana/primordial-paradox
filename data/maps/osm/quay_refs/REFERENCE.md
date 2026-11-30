# Town Quay references: the extract the quay is drawn from, and what the car park in front of it is

Card PP-CUTSCENE-REAL (t_83c3840b). The intro needs two rooms: the car park outside Montefiore Halls, where B1 to
B4 happen, and the arrival at the Town Quay, where B6 and B7 do. This page records the basis of both, in the same
shape as `data/maps/osm/wessex_refs/REFERENCE.md`: what was downloaded, from where, and what each file was used
for. Every claim below was read back out of the file it is about, and nothing here adds a second copy of a record
that already exists: where this page and a `.json`, or `data/maps/LEVEL-PROVENANCE.json`, disagree, those win.

## The quay's extract

`data/maps/osm/southampton_town_quay_base.json` (8,981 bytes) is the OSM traced room: 53 by 56 tiles at 8 m a
tile, with the street order, the quay edge and the landmark order of Southampton's Town Quay.

* Source: OpenStreetMap contributors, ODbL 1.0, https://www.openstreetmap.org/copyright
* Record: `data/maps/LEVEL-PROVENANCE.json`, the `southampton_town_quay` room entry. That entry names this file as
  the source of street order and landmark order, names the licence, and carries the `not_used` line. It is also
  the only record of when and how the extract was fetched: the `.json` itself carries no header, so this page does
  not invent a date or a query for it.
* Used for: the order of the room, not its pixel coordinates. `southampton_town_quay.json` is the v2 redraw
  (recorded in the same entry, 2026-10-27) that keeps the street graph and the landmark names and redraws every
  building as a clean archetype. The arrival street the intro uses, spawn `start` at tile 24,1, is that redraw's
  own north edge.
* Used for the intro specifically: B6 and B7 are staged on the arrival street at tiles 23,1 to 25,1, which is the
  first walkable row of the redraw. The hurricane over it is the map's own storm system, and the water under it is
  the new `water_quay` bed (see `data/audio.json`).
* Not used: no Google Maps data, no tiles, no imagery, no screenshot of any map service.

## The car park

The car park is **not** an OSM rasterisation, and it does not pretend to be one.

* Site order: `data/maps/osm/wessex_lane_montefiore_area.json` (OpenStreetMap contributors, ODbL 1.0), the 600 m
  extract of the halls site recorded in `data/maps/osm/wessex_refs/REFERENCE.md`. That extract carries Montefiore
  Hall as OSM way 165071026 (`landuse=residential`), a strip of blocks along Wessex Lane with the Wessex Lane
  Reception at the front of it and a private service road. The drawing takes that order and nothing else: a
  reception at the front of the block, an apron in front of it, the bays in front of that, one exit lane at the
  west end, and no through traffic.
* Drawn by: `tools/make_car_park.py`, which paints the same 22 glyphs with the same painters as the courtyard
  (`tools/make_wessex_court.py`), at the same 16 px tile, in a room set of its own, `halls_carpark_day`. Every cell is
  matched by pixels against the 35 tiles `game/sprites_src/env/halls/wessex_court_tiles.png` already holds, so the
  room carries no new art and no second cut of the sheet. The layout is `tools/halls_car_park_layout.txt`.
* Colour: the room's entries are the courtyard's, and the courtyard's colour basis is the Montefiore photograph
  measured in `wessex_refs/REFERENCE.md` (brick against grey concrete and grey sky, nothing saturated). Nothing new was
  measured for this room. Its set is its own because the courtyard's set was spent on the sheet's colours: this room's
  cells paint fourteen of them, so `halls_carpark_day` is fourteen sheet roles plus `text` for the dialogue box and
  `dim` for the door edges, sixteen names, inside the sixteen colour cap (card t_16be17dc). It spends no `sea_4`, and
  the sheet no longer spends it either.
* Not used: no pixel is copied, cropped, traced or resampled from any photograph or map image. The extract is read
  for order, the room is drawn from rectangles in a Python tool, and `tests/test_car_park.py` refuses a map row
  whose cells are not the shipped sheet's own tiles.

## What is in this folder

| file | bytes | what it is |
|---|---|---|
| `REFERENCE.md` | 4,389 | this page |
| `../southampton_town_quay_base.json` | 8,981 | the OSM traced room, OpenStreetMap contributors, ODbL 1.0 (in `data/maps/osm/`, not in this folder, as the Wessex extract is) |
| `../southampton_town_quay.json` | 22,523 | the v2 redraw the game loads |
| `../wessex_lane_montefiore_area.json` | 658,973 | the halls site extract the car park's order comes from, OpenStreetMap contributors, ODbL 1.0 |

The car park's own row is `halls_car_park` in `data/maps/all.json`; its generator, layout and preview live beside
the courtyard's in `tools/` and `output/`.
