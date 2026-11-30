# GATE-GREEN 2026-11-13b (second feed of the day, delta only)

Card `t_f7074303` (AUTO-GATE-GREEN, testing lane). Second feed of 2026-11-13, so this note carries the delta
against the first feed's artifact, not a fresh full report; the first feed's numbers stand as written in
`D:\AI Agent Automations\Shared\projects\primordial-paradox\knowledge\GATE-GREEN-2026-11-13.md`.

Check named before any work: the `SUMMARY` field of every shard JSON in
`D:\AI Agent Automations\Shared\projects\arananet\pine\data\results\offload-gate16b-{0,1,2}.json` against the
same field in `offload-gate15-{0,1,2}.json`, and the pass/fail line of the Windows offload-refused set run
locally. No SKIP and no errored row is counted as a pass.

## 1. The numbers

| feed | shard 0 | shard 1 | shard 2 | Pine total | desktop | day total |
|---|---|---|---|---|---|---|
| gate14, 11-13 00:09 | 930/0 | 890/0 | 819/12 | 2639 / 12 | 58 / 4 | 2697 / 16 |
| gate15, 11-13 00:26 | 930/0 | 890/0 | 831/0 | 2651 / 0 | 58 / 4 | 2709 / 4 |
| gate16, 11-13 06:19 | error | error | error | not measured | 59 / 3 | not measured |
| gate16b, 11-13 06:22 | 930/0 | 890/0 | 831/0 | 2651 / 0 | 59 / 3 | 2710 / 3 |

Delta against gate15: the Pine suite moved 0 rows (2651 to 2651, 0 red either side), and the desktop set went
from 58 passed 4 failed to 59 passed 3 failed. One red closed, zero new reds opened, and the 3 that remain are a
different pair of files than the 4 that were red at 00:30.

Pine gate16b, the shard JSON files carry the field verbatim:

    offload-gate16b-0.json  SUMMARY passed=930 failed=0   (930 passed, 73 skipped, in 101.61s)
    offload-gate16b-1.json  SUMMARY passed=890 failed=0   (890 passed, 54 skipped, 1 deselected, in 131.43s)
    offload-gate16b-2.json  SUMMARY passed=831 failed=0   (831 passed, 37 skipped, 2 deselected, in 88.56s)

Desktop, 06:16 local, the offload-refused set that Pine deselects by name:

    .venv/Scripts/python.exe -m pytest tests/test_build_inputs.py tests/test_test_inputs.py
    tests/test_window_ledger.py tests/test_sync_art.py tests/test_project.py
    "tests/test_mix_check_v3.py::test_the_script_still_runs_on_a_slice" -q --tb=line
    -> 3 failed, 59 passed in 30.02 s

## 2. gate16 is an environment error, not a suite result

The first attempt of this feed (`--name gate16`, 06:19) wrote `status: error` to all three shard files and ran
zero tests:

    PineConfigError: the pinesandbox SDK is not importable in this process (ModuleNotFoundError)
    (`offload-gate16-0.json`, same text in `-1` and `-2`)

Cause: `python` on this shell's PATH resolves to
`C:\Users\naran\AppData\Local\hermes\hermes-agent\venv\Scripts\python`, which has no `pinesandbox`. The SDK is
installed in `C:\Users\naran\AppData\Local\Python\pythoncore-3.14-64\Lib\site-packages\pinesandbox` (0.3.2), reached
through `C:\Users\naran\AppData\Local\Python\bin\python`. gate16b is the same command under that interpreter:
`/c/Users/naran/AppData/Local/Python/bin/python pine_offload.py --shards 3 --name gate16b`, zip 42,800,277 bytes
over 180 files, 3 shards, all three `status: completed`. Only gate16b counts. Anyone reading an `error` status as
a pass would have read 0 red rows off a run that never started.

## 3. The 3 desktop reds: one commit gap, 0 real regressions

Class: commit gap. Not windows only, not a zip gap, not a code regression. Same class as `t_13923b3f` (landed
00:35), one round later, with different files.

- `./.venv/Scripts/python.exe tools/check_build_inputs.py` exits 1 and names exactly 4 rows:
  `MISSING FROM COMMIT datafiles/streams/pp_04_fight_baroque_v8.ogg`, `MISSING FROM COMMIT
  datafiles/streams/pp_drive_v5.ogg`, and the two matching `UNCOMMITTED SOURCE` rows under
  `assets/audio/pp_04_fight_baroque_v8/` and `assets/audio/pp_drive_v5/`.
- `git log --oneline -3 -- <either path>` returns nothing, so no commit carries either source.
- Both directories belong to musician cards that are already done, so neither is still writing:
  `pp_04_fight_baroque_v8/` was built 06:11 to 06:12 local by `t_50cbadb5` (completed 06:14, named on line 3 of its
  `NOTES.md`); `pp_drive_v5/` was built 02:19 local by `t_99ceaecb` (completed 02:20, named in the head of its
  `NOTES.md`). The second one is four hours old because the previous feed's desktop run was at 00:12.
- The 3 rows this reddens: `tests/test_build_inputs.py::test_the_committed_project_resolves_every_included_file`,
  `tests/test_build_inputs.py::test_the_flag_absent_leaves_the_worktree_directions_alone`,
  `tests/test_project.py::test_build_inputs_are_committed`.
- Fix card raised for the owner lane, not edited here: **`t_b5449a7a`** (gamedev), with the two source paths, both
  musician card ids, and the three acceptance commands.

The red that closed: `tests/test_project.py::test_the_ai_cache_is_kept_out_of_the_bundle` passed in this run,
because `da59b0b8` committed the `3e79cb88...json` cache entry at 00:35.

## 4. Classes counted, this feed

| class | rows |
|---|---|
| zip gap (fix INCLUDE in pine_offload.py) | 0 |
| windows only | 0 |
| real regression (commit or card named) | 0 |
| commit gap (fix card for the owner lane) | 3 |
| not measured (gate16 environment error) | 3 shards |

## 5. Trend

    gate13b 11-12 11:21   2620 / 0 pine, 59 / 3 desktop
    gate14  11-13 00:09   2639 / 12 pine, 58 / 4 desktop
    gate15  11-13 00:26   2651 / 0 pine, 58 / 4 desktop
    gate16b 11-13 06:22   2651 / 0 pine, 59 / 3 desktop

Pine has been clean for two consecutive feeds. The desktop reds are not test failures in the ordinary sense: they
are the tree's commit discipline, and they clear the moment the owner lane lands the two takes. Until they land,
this gate is 3 rows red and no claim on suite health should quote the 2651 alone.

## 6. What this feed did not do

No full second pass over the same files after gate15's clean run was re-run for its own sake: the tree changed
underneath it (8 audio paths and a `.yyp` at 00:35, then two new take directories at 02:19 and 06:11), which is a
new input set, so one confirming pass was the minimum evidence. Nothing was read back after writing. No key file
was opened; `PINE_SANDBOX_API_KEY` is read from the environment by `pine_client.py` and is not printed anywhere.
