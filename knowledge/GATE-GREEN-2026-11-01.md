# GATE-GREEN 2026-11-01 (first feed)

Card `t_584640fb` (AUTO-GATE-GREEN, testing lane). First gate feed of 2026-11-01, so this is a full
report. There is no earlier gate artifact for today; the 02:25 nightly artifact
(`data/results/offload-nightly-{0,1,2,3}.json`) is the same-day comparison and is used as such.

Check named before the run started: the `SUMMARY passed=N failed=M` line and every `FAILED` / `ERROR`
row inside `results_txt` of `data/results/offload-gate-0.json`, `-1.json`, `-2.json`, diffed against
today's 02:25 nightly and against the 2026-10-30 gate note
(`knowledge/GATE-GREEN-2026-10-30.md`), plus a local Windows pytest run of every affected file, which is
the only way to separate a platform difference from a data regression
(`knowledge/TEST-TRIAGE-PINE-2026-10-22.md`, method steps 1 and 2).

No key was opened or printed; `PINE_SANDBOX_API_KEY` is read from the environment by `pine_client.py`
only. ART-BIBLE RULE 0 was not needed: nothing here judges art.

## 1. Run

- `cd D:\AI Agent Automations\Shared\projects\arananet\pine` then
  `C:/Users/naran/AppData/Local/Python/bin/python.exe pine_offload.py --shards 3 --name gate`, one
  blocking call, no polling loop.
- The first attempt with the bare `python` on PATH errored all three shards without running a test:
  `PineConfigError: the pinesandbox SDK is not importable in this process (ModuleNotFoundError)`.
  The SDK is installed only in `C:/Users/naran/AppData/Local/Python/bin/python.exe` (import check:
  `sdk ok C:\Users\naran\AppData\Local\Python\pythoncore-3.14-64\python.exe`). The run above is the
  re-run with that interpreter; it is the first run that executed tests, not a repeat pass.
- Tool line: `zip bytes 35322612 files 149 shards 3`, `audio lift: 25 cue file(s) the ledger names
  travel by name`, `output/: shipping 34 tracked file(s), skipping 4594 by-product(s)`.
- Upload: `upload attempt 1 for gate-0/gate-1/gate-2 failed (ConnectionError)`; gate-0 and gate-2 were
  carried by attempt 2, gate-1 by attempt 3. All three ended `status: completed`.
- Wall time per shard: gate-0 174.7 s, gate-1 221.4 s, gate-2 210.7 s.
- HEAD `1d4fab04` (META-NPC-TALK-WIRE, card `t_0fda85b8`).

## 2. Counts and trend

| shard | passed | failed | errors | skipped | deselected | file |
|---|---|---|---|---|---|---|
| gate-0 | 786 | 4 | 0 | 34 | 2 | `data/results/offload-gate-0.json` |
| gate-1 | 881 | 19 | 0 | 15 | 0 | `data/results/offload-gate-1.json` |
| gate-2 | 603 | 14 | 0 | 45 | 1 | `data/results/offload-gate-2.json` |
| total | 2270 | 37 | 0 | 94 | 3 | |

Trend, same suite, same runner:

| when | passed | failed | errors | red rows |
|---|---|---|---|---|
| 2026-10-26 07:04 (baseline) | 1561 | 0 | 0 | 0 |
| 2026-10-30 18:27 (gate) | 2272 | 14 | 1 | 15 |
| 2026-11-01 02:25 (nightly) | 2292 | 4 | 0 | 4 |
| 2026-11-01 11:23 (this gate) | 2270 | 37 | 0 | 37 |

The collection error is gone: `z3-solver` now installs on the far side and
`tests/test_counterpoint_smt.py` collects. The 2026-10-30 runner gaps (INCLUDE of `docs`, `LICENCE`,
`CREDITS.md`, the 5 MB `cached_response.json` cap, the ledger-driven audio lift, the
`test_window_ledger.py` de-selection) all held: the readme walk now reports
`check_readme: 24 path(s), 11 command(s), 0 pasted row(s), 1 problem(s)` down from 8 problems, and no
missing-path row is red. The regression is data, not the runner.

## 3. Classification of all 37 red rows

Local Windows run of the ten affected files, real tree:
`python -m pytest tests/test_arrival_map.py tests/test_level_pass.py tests/test_map_style.py
tests/test_quay_v2_wire.py tests/test_walk_ship_aboard.py tests/test_map_audit.py tests/test_demo_shots.py
tests/test_ship_deck.py tests/test_look.py tests/test_check_readme.py -q --tb=line`
-> **34 failed, 161 passed** in 12.58 s. The same 34 row ids fail on both sides, so they are one class.

(c) real regression, 34 rows, owner gamedev, fix card `t_a790d0b1` raised this run. Root cause: the tree
carries the v1 quay while the committed proof and the committed art pins carry v2.

| evidence | text |
|---|---|
| `tests/test_walk_ship_aboard.py:200` | `AssertionError: tools/walk_ship_aboard.py exited 1: map 'southampton_town_quay', 53 by 56 tiles, 14 triggers` (the v2 quay measured 48 by 45 tiles, 26 triggers on 2026-10-30) |
| `tests/test_walk_ship_aboard.py:161` | `AssertionError: the pier head carries 1 'ship_small' map triggers; the 2 wide gangway needs one per tile` |
| `tests/test_map_style.py::test_the_room_is_3_by_3_screens` | `assert (53, ...)` where the brief pins `48 x 45` |
| `tests/test_ship_deck.py:647` | `AssertionError: the deck carries 7 triggers, the S5 measurement is 9` |

Rows by file: `test_level_pass.py` 9, `test_map_style.py` 9, `test_arrival_map.py` 4,
`test_demo_shots.py` 4, `test_quay_v2_wire.py` 2, `test_walk_ship_aboard.py` 2, `test_map_audit.py` 1,
`test_ship_deck.py` 1, `test_look.py` 1, plus 1 `test_level_pass.py` parametrisation over `ship_cabin`.

This is the ordering trap card `t_5dfee447` (gamedev, done 2026-10-30) named in its own handoff: the
retargeted ship-aboard proof "is only green together with the uncommitted v2 quay regeneration", and
that regeneration is not in the tree now. `git status` at this run shows `data/maps/all.json`
unmodified, `tests/test_walk_ship_aboard.py` and `tools/walk_ship_aboard.py` modified, and
`tools/make_quay_town.py` plus `tools/quay_town_layout.txt` still untracked, so the generator and its
layout input are present but the stamped map is the v1 one. The data is gamedev's lane, so it is a card
and not an edit here.

(a) windows only, 3 rows, no fix card:

| row | evidence |
|---|---|
| `test_check_readme.py::test_the_real_readme_passes_the_real_tree`, `::test_the_exempt_run_output_is_printed_with_its_reason`, `::test_the_real_readme_commands_all_resolve` | Far side prints `1 problem(s)` and then `BAD COMMAND python -m pip install -r tools/requirements.txt`; all three are green on Windows in the run above (161 passed, and none of the three is in the failed list). Every one of the 24 paths resolves now, so this is the shell and package manager the Pine sandbox does not have, not a missing file. |

(b) zip gap: none this run. No new missing-path, missing-cue or missing-module row appeared; the
2026-10-30 runner fixes are holding.

## 4. What is red right now

34 of 37 rows are one data regression on the quay and deck maps (fix card `t_a790d0b1`, gamedev). The
remaining 3 are the far-side `pip install` command in the README check and are a lane fact, not a
defect. No SKIP and no errored row is counted as a pass anywhere above.

## 5. Cost of this run

`python guard\usage_ledger.py --day 2026-11-01`, testing profile: fresh 358,178 tokens (input plus
output), cache read 11,127,936 tokens, 114 calls.
