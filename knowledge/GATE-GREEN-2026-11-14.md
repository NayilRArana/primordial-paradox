# GATE-GREEN 2026-11-14 (first feed of the day, full pass)

Card `t_127c9a74` (AUTO-GATE-GREEN, testing lane). First feed of 2026-11-14, so this is a full pass and not a
delta note. Baseline compared against: `knowledge\GATE-GREEN-2026-11-13b.md` (gate16b, 2651 Pine passed 0 failed,
desktop 59 passed 3 failed) and `knowledge\TEST-TRIAGE-PINE-2026-10-22.md` for the class rules.

Check named before any work: the `status` and `summary` fields of every shard JSON in
`D:\AI Agent Automations\Shared\projects\arananet\pine\data\results\offload-gate17b-{0,1,2}.json`, plus the
pass/fail line of the Windows offload-refused set run locally. No SKIP and no errored row is counted as a pass.

## 1. The numbers

| run | shard 0 | shard 1 | shard 2 | Pine total | desktop | day total |
|---|---|---|---|---|---|---|
| gate17, 11-14 00:13 (`python`) | error | error | error | not measured | not run | not measured |
| gate17b, 11-14 00:14 (Python 3.14) | 860/0 | 941/0 | 901/0 | 2702 / 0 | 58 / 4 | 2760 / 4 |

Pine gate17b, the shard JSON files carry the field verbatim:

    offload-gate17b-0.json  "status": "completed"  SUMMARY passed=860 failed=0  (42 skipped, 1 deselected, 00:14:20 to 00:17:40)
    offload-gate17b-1.json  "status": "completed"  SUMMARY passed=941 failed=0  (no skip count in the summary text, 00:14:20 to 00:18:53)
    offload-gate17b-2.json  "status": "completed"  SUMMARY passed=901 failed=0  (69 skipped, 00:14:20 to 00:17:38)

Zip this run: 43,107,259 bytes over 185 files, 3 shards, 29 cue files lifted by name, 35 tracked `output/` files
shipped and 5,932 by-products skipped. Three nodes deselected on the far side by name, same three as gate16b:
`tests/test_mix_check_v3.py::test_the_script_still_runs_on_a_slice`,
`tests/test_project.py::test_generated_project_files_are_current`,
`tests/test_project.py::test_project_graph_matches_disk`.

Desktop, 00:20 local, the offload-refused set that Pine cannot carry:

    ./.venv/Scripts/python.exe -m pytest tests/test_build_inputs.py tests/test_test_inputs.py
    tests/test_window_ledger.py tests/test_sync_art.py tests/test_project.py
    "tests/test_mix_check_v3.py::test_the_script_still_runs_on_a_slice" -q --tb=line
    -> 4 failed, 58 passed in 16.25 s

## 2. gate17 is an environment error, not a suite result

The first attempt of this feed (`--name gate17`, 00:13:51) wrote to all three shard files, ran zero tests:

    "status": "error"
    "summary": "PineConfigError: the pinesandbox SDK is not importable in this process (ModuleNotFoundError); install the 0.3.2 wheel from ...\pine\vendor\pinesandbox-python-sdk-0.3.2\ into the interpreter that runs Hermes"
    (`offload-gate17-0.json`, same text in `-1` and `-2`)

Cause is the one already recorded in section 2 of `GATE-GREEN-2026-11-13b.md`: `python` on this shell's PATH
resolves to `C:\Users\naran\AppData\Local\hermes\hermes-agent\venv\Scripts\python`, which reports Python 3.11.16 and
`pip show pinesandbox` -> "Package(s) not found". The SDK 0.3.2 lives under
`C:\Users\naran\AppData\Local\Python\pythoncore-3.14-64\Lib\site-packages\pinesandbox`, reached through
`/c/Users/naran/AppData/Local/Python/bin/python`. gate17b is the same command under that interpreter and all three
shards read `completed`. Only gate17b counts; gate17 contributes 0 rows and must never be read as a pass.

## 3. The 4 desktop reds: one commit gap, 0 real regressions

Class: commit gap. Not windows only, not a zip gap, not a code regression. Fourth recurrence of the class in three
days (`t_13923b3f`, `t_b2326a50`, `t_b5449a7a` which closed at 06:29 yesterday, now this one).

`./.venv/Scripts/python.exe tools/check_build_inputs.py` exits 1 and names exactly 8 rows, six sources:

    MISSING FROM COMMIT datafiles/demo/narration.json
    MISSING FROM COMMIT datafiles/demo/run_s1_cold.json
    MISSING FROM COMMIT datafiles/streams/pp_03_quay_storm_v4.ogg
    MISSING FROM COMMIT datafiles/streams/pp_06_percy_possessed_v5.ogg
    MISSING FROM COMMIT datafiles/streams/pp_15a_credits_kill_v3.ogg
    UNCOMMITTED SOURCE projects/primordial-paradox/assets/audio/pp_03_quay_storm_v4/pp_03_quay_storm_v4.ogg
    UNCOMMITTED SOURCE projects/primordial-paradox/assets/audio/pp_06_percy_possessed_v5/pp_06_percy_possessed_v5.ogg
    UNCOMMITTED SOURCE projects/primordial-paradox/assets/audio/pp_15a_credits_kill_v3/pp_15a_credits_kill_v3.ogg

Provenance, each named from the file that records it, none of them still writing:

- `assets/audio/pp_03_quay_storm_v4/` (ogg 604,122 bytes, folder 11-13 10:25): card `t_160851e2` (AUTO-MUSIC-NEXT),
  named on line 1 of `TAKE-D-2026-11-13.md` in that folder.
- `assets/audio/pp_06_percy_possessed_v5/` (ogg 443,468 bytes, folder 11-13 14:22): card `t_1f112e10`, named in
  the head of `NOTES.md` in that folder.
- `assets/audio/pp_15a_credits_kill_v3/` (ogg 1,408,922 bytes, folder 11-13 18:35): card `t_6f6882cd`, named on
  line 1 of `TAKE-C-2026-11-13.md` in that folder.
- `data/demo/narration.json` (3,529 bytes, written 11-13 21:32): judge panel fix 1, card `t_5876de50`, per the
  file's own `why` field.
- `data/demo/run_s1_cold.json` (7,381 bytes, written 11-13 21:43): judge panel fix 4, card `t_c0bd0757`, per the
  file's own `why` field.
- `data/ai_cache/b7ab86a560685b6f276e4caa4283ce427b9aa5d5d39a9434d2363918689c1ad1.json` (8,608 bytes, 11-13 21:16):
  untracked, `git status --porcelain` shows `??` for the same path.

`git log --oneline -2` on `data/demo/narration.json`, `data/demo/run_s1_cold.json` and on the three source folders
all return nothing, so no commit carries any of the six.

The 4 rows this reddens:

- `tests/test_build_inputs.py::test_the_committed_project_resolves_every_included_file`
- `tests/test_build_inputs.py::test_the_flag_absent_leaves_the_worktree_directions_alone`
- `tests/test_project.py::test_build_inputs_are_committed` (the 8-row list above)
- `tests/test_project.py::test_the_ai_cache_is_kept_out_of_the_bundle` (the 21:16 cache entry)

Fix card raised for the owner lane, not edited here: **`t_68f556a3`** (gamedev), carrying all six paths, the five
producing card ids and the four acceptance commands.

## 4. Classes counted, this feed

| class | rows |
|---|---|
| zip gap (fix INCLUDE in `pine_offload.py`) | 0 |
| windows only | 0 |
| real regression (commit or card named) | 0 |
| commit gap (fix card `t_68f556a3` for gamedev) | 4 |
| not measured (gate17 environment error) | 3 shards |

## 5. One finding for the Pine runner, not a failure

`offload-gate17b-1.json` carries a line the other two do not: "The test run changed 3 project files and created 219
files despite the no-modification requirement; I left them in place." The remote agent wrote inside the extracted
tree. It changed nothing on this machine (the zip is a copy), but it means a far-side shard is not read-only, so a
suite that measures the tree it writes can self-report green. Nothing in this feed depends on that: the three
mutation-sensitive nodes are deselected on Pine and run here.

## 6. Trend

    gate13b 11-12 11:21   2620 / 0 pine, 59 / 3 desktop
    gate14  11-13 00:09   2639 / 12 pine, 58 / 4 desktop
    gate15  11-13 00:26   2651 / 0 pine, 58 / 4 desktop
    gate16b 11-13 06:22   2651 / 0 pine, 59 / 3 desktop
    gate17b 11-14 00:14   2702 / 0 pine, 58 / 4 desktop

Pine is clean for the third feed running and grew 51 collected tests (2651 to 2702, 0 red either side). The desktop
red count went 3 to 4, but the row set is different: yesterday's two take files (`pp_04_fight_baroque_v8`,
`pp_drive_v5`) are committed and green, and four different rows are red today for three new takes plus two demo
JSONs plus one cache entry. Until they land, this gate is 4 rows red and no claim on suite health should quote the
2702 alone.

## 7. What this feed did not do

No second full pass: gate17b is the first clean Pine run of the day and re-running the same files would be a spec
failure. gate17 is reported as the environment error it is rather than retried a third time. Nothing was read back
after writing. No key file was opened; `PINE_SANDBOX_API_KEY` is read from the environment by `pine_client.py` and
is not printed anywhere. Card work window 00:13 to 00:31, 18 minutes.
