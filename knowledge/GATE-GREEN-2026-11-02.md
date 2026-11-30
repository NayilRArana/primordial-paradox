# GATE-GREEN 2026-11-02 (first feed)

Card `t_cafceecc` (AUTO-GATE-GREEN, testing lane). First gate feed of 2026-11-02, so this is a full
report. There is no earlier gate artifact for today in `knowledge/`; the newest one before this is
`knowledge/GATE-GREEN-2026-11-01.md`, which is the same-suite comparison used below.

Check named before the run started: the `SUMMARY passed=N failed=M` line and every `FAILED` row inside
`results_txt` of `data/results/offload-gate-0.json`, `-1.json` and `-2.json`, a local Windows pytest run
of every affected file on the real tree, and an extracted-zip run of the same files, which is the only
way to separate a zip gap from a platform difference (`knowledge/TEST-TRIAGE-PINE-2026-10-22.md`, method
steps 1 and 2). No SKIP and no errored row is counted as a pass anywhere here.

No key was opened or printed. `PINE_SANDBOX_API_KEY` is read by `pine_client.py` from the environment
only. ART-BIBLE RULE 0 was not needed: nothing in this note judges art.

## 1. Run

- `cd D:\AI Agent Automations\Shared\projects\arananet\pine`, then
  `C:/Users/naran/AppData/Local/Python/bin/python.exe pine_offload.py --shards 3 --name gate`, one
  blocking call, no polling loop.
- Tool line: `zip bytes 36095870 files 170 shards 3`, `audio lift: 25 cue file(s) the ledger names travel
  by name`, `output/: shipping 34 tracked file(s), skipping 4789 by-product(s)`.
- Deselected on the far side: `tests/test_mix_check_v3.py::test_the_script_still_runs_on_a_slice`,
  `tests/test_project.py::test_generated_project_files_are_current`,
  `tests/test_project.py::test_project_graph_matches_disk` (render and stream sources the zip cannot
  carry; each prints its reason).
- Upload: attempt 1 `ConnectionError` on all three shards, all three carried by attempt 2; every shard
  ended `status: completed`.
- Wall time per shard: gate-0 193.6 s, gate-1 253.1 s, gate-2 198.5 s.
- HEAD `ea7a8818` (SYNC-FIX-3), 2026-11-02 16:23.

## 2. Counts and trend

| shard | passed | failed | errors | skipped | deselected | file |
|---|---|---|---|---|---|---|
| gate-0 | 791 | 3 | 0 | 68 | 1 | `data/results/offload-gate-0.json` |
| gate-1 | 928 | 14 | 0 | 39 | 2 | `data/results/offload-gate-1.json` |
| gate-2 | 837 | 1 | 0 | 19 | 0 | `data/results/offload-gate-2.json` |
| total | 2556 | 18 | 0 | 126 | 3 | |

| when | passed | failed | errors | red rows |
|---|---|---|---|---|
| 2026-10-26 07:04 (baseline) | 1561 | 0 | 0 | 0 |
| 2026-10-30 18:27 (gate) | 2272 | 14 | 1 | 15 |
| 2026-11-01 02:25 (nightly) | 2292 | 4 | 0 | 4 |
| 2026-11-01 11:23 (gate) | 2270 | 37 | 0 | 37 |
| 2026-11-02 16:28 (this gate) | 2556 | 18 | 0 | 18 |

Red rows fell 37 -> 18, and none of yesterday's 34 quay and deck rows is in today's list: the
regression card `t_a790d0b1` raised on 2026-11-01 is closed by the data, not by the runner. The passed
count rose 286 as well, but the shard set grew (149 entry files yesterday against 170 today, 2968 zip
members), so read the red-row column as the trend and the passed column as collection growth.

## 3. Classification of all 18 red rows

Local Windows run of the five affected files, real tree, 2026-11-02 16:47:
`python -m pytest tests/test_check_readme.py tests/test_bake_meta.py tests/test_event_audio_map.py
tests/test_formal_battle_constants.py tests/test_no_network_in_build.py -q --tb=line`
-> **2 failed, 119 passed**. Everything that is green here is class (a) or (b); only the two red rows
here are class (c).

### (c) real regression, 2 rows, owner gamedev, fix card `t_9f3a128f` raised this run

| row | evidence |
|---|---|
| `tests/test_bake_meta.py::test_the_committed_file_passes_its_own_check` | `assert 3 == 0` from `bake_meta.check_file('data/meta_bake.json')`; stdout `REFUSED: fight/morgan/1: request_hash does not recompute from the stored request echo` and the same for `morgan/2` and `morgan/3` |
| `tests/test_no_network_in_build.py::test_the_bake_is_served_by_request_hash_with_the_network_off` | `AssertionError: no baked row for: fight/morgan/1 (hash 915df58e26f8); fight/morgan/2 (hash f67d9b56a17c); fight/morgan/3 (hash dc6d7e447ed6)` |

One cause for both rows: the tree carries the three morgan fights and `data/meta_bake.json` carries no
baked row for them. Origin: commit `cb6fcf63` (2026-11-01 21:40, three battles end to end) rewrote
`data/meta_bake.json` (463 lines) together with the encounter, pattern, party and scene data. The data is
gamedev's lane, so this is a card and not an edit here.

### (b) zip gap, 13 rows, fixed in `pine_offload.py` this run

| row(s) | evidence before the fix | fix |
|---|---|---|
| `tests/test_formal_battle_constants.py`, 11 rows | extracted zip, `FileNotFoundError: ...\zipsrc\projects\arananet\manager\formal\BattlePhases.tla`; `FORMAL = ROOT.parent / "arananet" / "manager" / "formal"` (test line 22), and the zip carried no `projects/arananet/manager/formal/*` member at all | `EXTRA` grew a directory entry `projects/arananet/manager/formal`, and the EXTRA walk now accepts a directory, bounded by `EXTRA_KEEP_EXT = (".tla", ".cfg", ".log")` and `EXTRA_SKIP_PARTS = ("/states/",)` because the TLC state dumps beside the specs are 180 MB |
| `test_event_audio_map.py::TestTheTitleTheme::test_the_theme_file_is_on_disk` | the map's `title_theme.file` is `assets/audio/title_theme_v3/title_theme_v3_126.ogg` (800,161 bytes, tracked, on disk); the zip dropped it because `AUDIO_PREFIXES` holds `assets/audio/title_theme/` and the `_v3` folder is a different prefix, and the folder is 20 MB over 18 files | `SAFE_AUDIO` grew that one path by name (`_wanted` then lifts it to the 8 MB audio cap) |
| `test_event_audio_map.py::TestThePlan::test_the_sample_log_plans_without_a_guess` | same cause, measured: `tools/event_audio_map.plan_log` over the sample log yields 382 rows and 4 `theme_stream` rows with `file` None, `files named but not on disk: []`; the row asserts on `entry["file"]` (test line 200) | same fix |

Verification of the fix, no second Pine pass (token rule 4): the zip was rebuilt with the patched
`build_zip()` and the four affected files were run inside the extracted tree.
Before: zip 36,095,889 bytes, `pytest tests/test_event_audio_map.py tests/test_formal_battle_constants.py`
-> 13 failed, 16 passed, 1 skipped (the 13 Pine-only rows reproduced exactly).
After: zip 36,945,065 bytes, 3,012 members, 42 `manager/formal` members and 0 `formal/battle/states`
members, `assets/audio/title_theme_v3/title_theme_v3_126.ogg` present,
`pytest tests/test_formal_battle_constants.py tests/test_event_audio_map.py tests/test_bake_meta.py
tests/test_no_network_in_build.py` -> **2 failed, 83 passed**, and the two reds are the class (c) rows.
The zip grew 849,195 bytes and stays under the ceiling that failed the upload at 66 MB on 2026-10-22.
A first version of the EXTRA rule that walked the whole `formal/` directory built 87,674,826 bytes, which
is why the suffix list is there: that number is in the code comment as the reason.

### (a) windows only, 3 rows, no fix card

| row | evidence |
|---|---|
| `test_check_readme.py::test_the_real_readme_passes_the_real_tree`, `::test_the_real_readme_commands_all_resolve`, `::test_the_exempt_run_output_is_printed_with_its_reason` | green in the Windows run above (119 passed, none of the three in the failed list); the far side prints `1 problem(s)` then `BAD COMMAND python -m pip install -r tools/requirements.txt`. Same three rows as 2026-11-01, same cause: the sandbox has no pip for the README's own install line. Lane fact, not a defect. |

## 4. What is red right now

2 real regression rows, both one cause, card `t_9f3a128f` (gamedev). 3 windows-only rows, unchanged
since 2026-11-01. 13 rows are fixed in the runner and were verified in the extracted zip, but Pine has
not re-measured them: the next gate feed is the run that turns them green on the far side, and until
then they must not be called green.

## 5. Cost of this run

`python guard\usage_ledger.py --day 2026-11-02`, testing profile: fresh 1,829,252 tokens (input plus
output), cache read 33,446,733 tokens, 2,316 calls.
