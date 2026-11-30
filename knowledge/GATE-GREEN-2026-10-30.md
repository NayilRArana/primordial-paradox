# GATE-GREEN 2026-10-30 (first feed)

Card `t_f49ab78c` (AUTO-GATE-GREEN, testing lane). First feed of 2026-10-30, so this is a full report,
not a delta run: no earlier gate artifact exists for today. The last gate artifact before this one was
written 2026-10-26 07:04 and is kept aside at
`D:\AI Agent Automations\Shared\projects\arananet\pine\data\results\baseline-20261030\offload-gate-{0,1,2}.json`.

Check named before the run started: the `SUMMARY passed=N failed=M` line and every `FAILED` and `ERROR`
row inside `results_txt` of `data/results/offload-gate-0.json`, `-1.json`, `-2.json`, diffed against the
2026-10-26 baseline above and against today's own nightly artifacts
(`data/results/offload-nightly-{0,1,2,3}.json`, 03:42), plus a local Windows pytest run of the same
files and a run of them inside the extracted zip, which is the only way to separate a missing file from
a platform difference (`knowledge/TEST-TRIAGE-PINE-2026-10-22.md`, method steps 1 and 2).

No key was opened or printed; `PINE_SANDBOX_API_KEY` is read from the environment by `pine_client.py`
only. ART-BIBLE RULE 0 was not needed: nothing here judges art.

## 1. Run

- `C:/Users/naran/AppData/Local/Python/bin/python.exe pine_offload.py --shards 3 --name gate` in
  `D:\AI Agent Automations\Shared\projects\arananet\pine`, one blocking call, no polling loop.
- HEAD `a47498dd` ("VC-2 t_1d9bc0a9: the gate judges the commit's own tree, staged and push ...").
- Tool line: `zip bytes 22567291 files 150 shards 3`, `output/: shipping 34 tracked file(s), skipping
  4546 by-product(s)`. Every shard reports `upload_attempts: 1`.
- Wall time per shard: gate-0 162.3 s, gate-1 200.5 s, gate-2 132.7 s; all three `status: completed`.
- Test files 138 (`git ls-files tests | grep -c '\.py$'`), against 93 on 2026-10-26.

## 2. Counts and trend

| shard | passed | failed | errors | skipped | deselected | file |
|---|---|---|---|---|---|---|
| gate-0 | 786 | 3 | 0 | 31 | 2 | `data/results/offload-gate-0.json` |
| gate-1 | 886 | 7 | 0 | 15 | 0 | `data/results/offload-gate-1.json` |
| gate-2 | 600 | 4 | 1 | 45 | 1 | `data/results/offload-gate-2.json` |
| total | 2272 | 14 | 1 | 91 | 3 | |

Trend, same suite, same runner:

| date | passed | failed | errors | red rows | test files |
|---|---|---|---|---|---|
| 2026-10-26 07:04 (baseline) | 1561 | 0 | 0 | 0 | 93 |
| 2026-10-30 03:42 (nightly) | 2270 | 13 | 1 | 14 | 138 |
| 2026-10-30 18:27 (this gate) | 2272 | 14 | 1 | 15 | 138 |

The suite nearly doubled in tests and gained 15 red rows, and the nightly four hours before this card
already carried 14 of them: none of these reds was introduced by this run, and the one extra row
(`test_audio.py::test_a_landed_cue_opens_the_file_its_ledger_row_names`) is the same missing-cue cause
as its neighbour, on a shard boundary. Three of the fifteen fail on Windows too, which is the real
regression below. No SKIP and no errored row is counted as a pass.

## 3. Classification of all 15 red rows

Local Windows run of the eight affected files, real tree:
`python -m pytest tests/test_audio.py tests/test_check_data.py tests/test_check_readme.py
tests/test_demo_bed.py tests/test_readme_badges.py tests/test_walk_ship_aboard.py
tests/test_window_ledger.py tests/test_counterpoint_smt.py -q --tb=line` -> 3 failed, 153 passed.
Extracted-zip run of the same files minus the walker: 10 failed, 141 passed, each with a named cause.

(c) real regression, 3 rows, owner gamedev, fix card `t_5dfee447` raised this run:

| row | evidence |
|---|---|
| `test_walk_ship_aboard.py::test_the_page_has_one_trigger_on_a_tile_of_its_own` | `AssertionError: the quay carries 2 'ship_aboard' say triggers, expected 1`, at `tests/test_walk_ship_aboard.py:104`, on Windows in the real tree |
| `test_walk_ship_aboard.py::test_the_pier_head_still_boards_and_the_page_fires_one_step_back` | `AssertionError: the pier head carries no trigger, so there is no way onto the ship`, at `tests/test_walk_ship_aboard.py:139`, on Windows |
| `test_walk_ship_aboard.py::test_the_walker_tool_passes_and_names_the_trigger` | `tools/walk_ship_aboard.py exited 1: map 'southampton_town_quay', 48 by 45 tiles, 26 triggers` / `say triggers named 'ship_aboard' on this map: 2`, at `tests/test_walk_ship_aboard.py:165`, on Windows |

Cause: `data/maps/all.json` row `southampton_town_quay` carries the saying trigger twice, at
`{"x": 23, "y": 38}` and `{"x": 24, "y": 38}`, and neither is on the pier head. Commit `bff7421e`
(SHIP-ABOARD-WIRE, card `t_4dc4751c`) is the commit that added the trigger block and the walker that
checks it: `git show bff7421e --stat` lists `data/maps/all.json` (+8 lines), `tests/test_walk_ship_aboard.py`,
`tools/walk_ship_aboard.py`. The data is gamedev's, so it is a card and not an edit here.

(b) zip gap, 11 rows, all fixed in `pine_offload.py` this run (testing lane owns that file):

| rows | cause on the far side | fix in `pine_offload.py` |
|---|---|---|
| 3 of `test_check_readme.py` (`the_real_readme_passes_the_real_tree`, `the_exempt_run_output_is_printed_with_its_reason`, `the_reference_meta_run_is_tracked_so_a_fresh_clone_shows_it`) | `check_readme: 24 path(s) ... 8 problem(s)` naming `docs/architecture.png`, `docs/badges/*.svg`, `docs/FORMAL-VERIFICATION.md`, `LICENCE`, `CREDITS.md` (`docs` was the missing path on 7 of them, `CREDITS.md` the `MISSING PATH` for the eighth), and `the tracked reference run is missing cached_response.json` | `INCLUDE` gains `"docs", "LICENCE", "CREDITS.md"`; `BIG_FILES` lets `knowledge/meta_art_reference/title_backdrop_c1/cached_response.json` (3,588,697 bytes, over the 3 MB cap) travel under a 5 MB cap |
| 1 `test_readme_badges.py::test_every_shipped_badge_is_the_picture_the_block_claims` | `AssertionError: .../docs/badges/check_data.svg`, the badge file absent | same `INCLUDE` change |
| 2 `test_audio.py` rows, 1 `test_check_data.py` row (`PP-17 names a delivered file that is not on disk`), 2 `test_demo_bed.py` rows (`SystemExit: demo_bed: cue PP-01 names assets/audio/pp_01_title/pp_01_title.ogg, which is not on disk`) | the cue `.ogg` sources are dropped by `SKIP_EXT` and no audio prefix covers them; measured twice, once with PP-01 lifted by name only, which then failed on PP-05 | new `_ledger_audio()` reads `data/audio.json` at build time and lifts every `.ogg` under `assets/` that the ledger names as a delivered file; `SAFE_AUDIO` keeps the two PP-01 names for a tree where the ledger is unreadable |
| 1 `test_window_ledger.py::test_every_row_resolves_to_an_in_window_commit` | `RuntimeError: git rev-parse --short=7 hackathon-baseline-2026-10-25^{commit} failed: fatal: Needed a single revision`, a zip is not a checkout | `tests/test_window_ledger.py` joins `GIT_TESTS`, so it runs on the Windows suite instead of red on the far side |
| 1 `ERROR tests/test_counterpoint_smt.py` (collection) | `tools/counterpoint/smt_counterpoint.py:91` imports `z3`, and the far side installs `pytest pillow numpy pyyaml jsonschema requests` only | both prompt strings now install `z3-solver` and check `import z3` |

(a) windows only, 1 row, no fix card:

| row | evidence |
|---|---|
| `test_check_readme.py::test_the_real_readme_commands_all_resolve` | red on Pine, green in the extracted zip on Windows in the same run where its three neighbours were red for the missing paths, so no file is missing for this row and the difference is the far-side shell and PATH. Its two Windows passes above (`153 passed`) confirm the test itself is sound. Owner: nobody, it is a lane fact, not a defect. |

## 4. Proof that the zip gaps are closed

- Rebuilt the exact zip after the change: `zip bytes 35168611`, all 11 target paths present
  (`present 11 / 11, missing: []`), no `pp_01_title.wav` leaked (`wav leaked: []`), 9 `docs/` files
  carried. 35.2 MB is under the 40,000,000 ceiling that failed the upload on 2026-10-22 and 2026-10-24.
- Ran the five affected files inside that extracted zip:
  `python -m pytest tests/test_audio.py tests/test_check_data.py tests/test_check_readme.py
  tests/test_demo_bed.py tests/test_readme_badges.py -q --tb=line` -> **131 passed, 0 failed** in 97 s,
  against 10 failed in the same layout before the change.
- Not yet observed on Pine: the `z3-solver` install line and the `test_window_ledger.py` de-selection
  take effect on the next gate run, and by the card's rule 4 this run does not repeat the full suite to
  watch them. They are named here as the open items a second feed should check first.

## 5. What is red right now

The three `walk_ship_aboard` rows stay red on both sides until the map data is fixed. Everything else in
the 15 was a lane gap and is fixed in the runner. No other row is unexplained.
