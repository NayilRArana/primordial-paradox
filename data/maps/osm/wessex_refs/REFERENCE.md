# Wessex Lane references: what was downloaded, from where, and what each one was used for

Card PP-INTRO (t_def3d8fc), the S1 approach map. Kept beside the files so a later reader can check the drawing
against its basis without repeating the crawl. Every claim below was read back out of the file it is about.

## Footprints and order

`data/maps/osm/wessex_lane_montefiore_area.json`

* Source: OpenStreetMap contributors, ODbL 1.0, https://www.openstreetmap.org/copyright
* Fetched: 2026-11-20 through the `overpass.kumi.systems` mirror, after `overpass-api.de` answered 406 on
  `/api/status` and 502 on the interpreter. The mirror answered 200 with 658,973 bytes.
* Query: every way within 600 m of latitude 50.9380, longitude -1.3775.
* Used for: the order of the site, not its pixel coordinates. Montefiore Hall is OSM way 165071026
  (`landuse=residential`, University of Southampton site 64): a long strip of blocks along Wessex Lane with named
  blocks A to X, a laundrette, a boiler house and the Wessex Lane Reception, split by paved courtyards and the
  private service road Wessex Crescent. The room redraws that order at 4 m a tile, which is the rule
  `data/maps/LEVEL-PROVENANCE.json` records for the quay: a 4 m rasterisation of a 213 by 398 m site is a staircase.
* Not used: no Google, no Bing, no map tiles, no imagery, no screenshot of any map service.

## Photographs and colour

Both are Geograph photographs served by Wikimedia Commons, both CC BY-SA 2.0, both recorded here with the metadata
their Commons response carries. Attribution, as the licence asks:

* `montefiore_geograph_1974863.jpg`: *Montefiore halls of residence* by Hugh Venables, CC BY-SA 2.0, Geograph,
  https://www.geograph.org.uk/photo/1974863
* `wessex_halls_geograph_4771489.jpg`: *University of Southampton Halls of Residence, Swaythling, Southampton* by
  Robin Stott, CC BY-SA 2.0, Geograph, https://www.geograph.org.uk/photo/4771489 (this one is the Swaythling halls,
  kept as a second reading of the same brick and grey, not as the Wessex Lane block)

Used for colour only, and measured rather than eyeballed with PIL on the 1600 x 1200 Montefiore frame:

| band | brick family (about `#503000`) | grey family (about `#787878`) | other |
|---|---|---|---|
| building band, y 0.15 to 0.55 | 17.3 % | 57.6 % | 25.1 % |
| ground band, y 0.55 to 0.95 | 2.7 % | 93.3 % | 4.0 % |

That is where the sheet's brick, concrete and tarmac roles come from: the ground is one grey, the block is brick
against a large grey sky and grey concrete, and nothing on the site is saturated.

Not used: no pixel is copied, cropped, traced or resampled into any shipped image. The sheet is drawn from
rectangles in `tools/make_wessex_court.py`, and `tests/test_wessex_court.py` refuses a pixel that is not a Ricoh
2C02 output.

## What is in this folder

| file | what it is |
|---|---|
| `wessex_lane_montefiore_area.json` | the Overpass extract, ODbL 1.0 |
| `montefiore_geograph_1974863.jpg` | the Montefiore Hall photograph, CC BY-SA 2.0, Hugh Venables |
| `montefiore_geograph_1974863.json` | the Commons API response that fetched it, licence fields included |
| `wessex_halls_geograph_4771489.jpg` | the Swaythling halls photograph, CC BY-SA 2.0, Robin Stott |
| `wessex_halls_geograph_4771489.json` | the Commons API response that fetched it, licence fields included |

The two Commons responses are downloads, and a download's bytes are not ours to reword. Each one sits under a
`response` key, unchanged, beside a `source` and a `licence` key that say where it came from and whose URLs it
carries. That block is not decoration: `tests/test_no_network_in_build.py` refuses a shipped file that quotes a
third party URL without declaring itself a citation, and these two files ship as Included Files (card t_d7ed6d3e).

If this page and a `.json` ever disagree, the `.json` wins: its `response` is the record the download wrote.

A first, narrower extract (`wessex_lane_montefiore_base.json`, 18 KB, the way 165071026 and its neighbours) was fetched
before the 600 m query and then dropped: it carried nothing the area extract does not, and a second copy of the same
geometry is a second thing to keep in step.
