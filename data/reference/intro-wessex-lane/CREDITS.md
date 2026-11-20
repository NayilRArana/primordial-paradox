# CREDITS: Wessex Lane reference material

These photographs are reference for the Primordial Paradox intro map (`t_def3d8fc`). They are not shipped in the game
and no pixel of them is copied into the tileset. They were used to measure colours and to confirm what the site looks
like, because a brick colour should come from the place rather than from taste.

Both licences require attribution, so the authors are named here.

## Photographs

**photo-03.jpg**: "Montefiore halls of residence" (geograph.org.uk 1974863) by **Hugh Venables**.
Licensed CC BY-SA 2.0. Source: https://commons.wikimedia.org/wiki/File:Montefiore_halls_of_residence_-_geograph.org.uk_-_1974863.jpg

**photo-05.jpg**: "Montefiore House 3" by **Supposed** (English Wikipedia).
Licensed CC BY-SA 3.0. Source: https://commons.wikimedia.org/wiki/File:Montefiore_House_3.jpg

**photo-07.jpg**: "Wessex Lane Halls from Skybus" by **Severecci**.
Licensed CC BY-SA 3.0. Source: https://commons.wikimedia.org/wiki/File:Wessex_Lane_Halls_from_Skybus.jpg

Licence texts: https://creativecommons.org/licenses/by-sa/2.0/ and https://creativecommons.org/licenses/by-sa/3.0/

## Map data

`osm-wessex-lane.json` and `osm-wessex-buildings.json` are derived from OpenStreetMap, (c) OpenStreetMap contributors,
available under the Open Database License: https://www.openstreetmap.org/copyright

## Sampling

`palette-from-photos.json` holds the measured colours: 12 colour median cut plus a 3 by 3 region mean per photograph.
Reproduce with the sampler recorded in the card comment. Anyone re-running it should get the same numbers, because
the input files are beside it.
