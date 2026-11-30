# GATE-GREEN 2026-11-12b (second feed of the day, delta only)

Card `t_b5065f1e` (AUTO-GATE-GREEN, testing lane). Second feed of 2026-11-12, so per the token rule this
note prints only the rows that changed against the first feed's artifact, not a second full writeup
(`D:\AI Agent Automations\Shared\projects\primordial-paradox\knowledge\GATE-GREEN-2026-11-12.md`).

Check named before any work: the `SUMMARY` line and every `FAILED` row in
`arananet\pine\data\results\offload-gate13b-{0,1,2}.json`, the same two fields in the first feed's
`offload-gate12-{0,1,2}.json` for the comparison, and a local Windows run of the offload-refused set.
No SKIP and no errored row counted as a pass; the errored rows below are reported as errors, not passes.

## 1. The run, and one environment fault on the way

- First attempt `--shards 3 --name gate13` on 11:17 local, all three shards `status: error`, no test ran:
  `PineConfigError: the pinesandbox SDK is not importable in this process (ModuleNotFoundError)` from
  `data/results/offload-gate13-0.json`. Cause, measured: this shell's `python` is the Hermes venv
  (`...\hermes-agent\venv\Scripts\python`, 3.11) and that interpreter has no `pinesandbox`.
- Correct interpreter, measured: `C:/Users/naran/AppData/Local/Python/bin/python` (3.14) imports it,
  `C:\Users\naran\AppData\Local\Python\pythoncore-3.14-64\Lib\site-packages\pinesandbox\__init__.py`.
  Rerun under it as `--shards 3 --name gate13b`, finished 11:21, zip 42,417,547 bytes, 177 files.
- Desktop, offload-refused set:
  `.venv/Scripts/python.exe -m pytest tests/test_build_inputs.py tests/test_test_inputs.py
  tests/test_window_ledger.py tests/test_sync_art.py tests/test_project.py
  "tests/test_mix_check_v3.py::test_the_script_still_runs_on_a_slice" -q --tb=line`
  -> 3 failed, 59 passed in 16.65 s.

| feed | shard 0 | shard 1 | shard 2 | Pine total | desktop | day total |
|---|---|---|---|---|---|---|
| gate12, 05:21 | 837/0 | 837/1 | 945/0 | 2619 / 1 | 58 / 4 | 2677 / 5 |
| gate13b, 11:21 | 837/0 | 838/0 | 945/0 | 2620 / 0 | 59 / 3 | 2679 / 3 |

## 2. Rows that changed since the first feed

| row | was | now | evidence |
|---|---|---|---|
| Pine `tests/test_receipts.py::test_the_committed_ledger_holds_at_least_three_real_receipts` | red | green | shard 1 reads `passed=838 failed=0`, `offload-gate13b-1.json`; the `SOURCE_NODES = {}` retire plus the `SAFE_SOURCES` mp4 lift in commit `e8120fe2` holds on the far side |
| desktop `tests/test_project.py::test_the_ai_cache_is_kept_out_of_the_bundle` | red | green | commit `de118d6b` carried the 2 `data/ai_cache` entries, card `t_6cb8f419` |
| desktop `tests/test_build_inputs.py::test_the_committed_project_resolves_every_included_file` | red, 13 MISSING rows | still red, 1 MISSING row | `tools/check_build_inputs.py` exits 1 with `MISSING FROM COMMIT datafiles/streams/pp_01_title_v12.ogg` only |
| desktop `tests/test_build_inputs.py::test_the_flag_absent_leaves_the_worktree_directions_alone` | red, same 13 rows | still red, 1 row | assertion `the flagless check still measures the real tree`, `tests/test_build_inputs.py:213` |
| desktop `tests/test_project.py::test_build_inputs_are_committed` | red, same 13 rows | still red, 1 row | assertion list reads 2 items, first extra `MISSING FROM COMMIT datafiles/streams/pp_01_title_v12.ogg`, `tests/test_project.py:204` |

Unchanged and green since the first feed: the other 2619 Pine rows and the other 56 desktop rows,
`offload-gate12-2.json` and `offload-gate13b-2.json` reading `passed=945 failed=0` on both.

## 3. The one new red, classified

Class: commit gap, not windows only, not a zip gap, not a code regression.

- The file exists in the working tree and is in no commit:
  `UNCOMMITTED SOURCE projects/primordial-paradox/assets/audio/pp_01_title_v12/pp_01_title_v12.ogg`
  from `tools/check_build_inputs.py`, 543,770 bytes, mtime 2026-11-12 09:45
  (`assets/audio/pp_01_title_v12/pp_01_title_v12.ogg`).
- It arrived after both the 05:48:14 checkpoint commit `de118d6b` and the 07:54:00 runner commit `13553a3e`:
  `git log --oneline --since` shows no commit after them names it, so the landing of 9 sources did not
  cover it.
- Owner lane, from the delivery's own note: `assets/audio/pp_01_title_v12/TAKE-C-2026-11-12.md` line 1
  reads `# PP-01 Title Theme: take C (card t_7cb53d71, 2026-11-12)`, and that card is `done` on the board
  with the render landed and nothing committed.
- Real regressions this feed: 0. No file of another lane was edited; `pine_offload.py` was not touched.

## 4. Margin worth recording

The zip went 40,219,896 bytes at 05:21 to 42,417,547 bytes at 11:21, both above the 40,000,000 ceiling
the file's own comments name (`arananet\pine\pine_offload.py`), and it still uploaded and ran. The lift
now carries the 2,263,901 byte proof mp4 plus 29 cue files by name (stdout of the gate13b run), so the
ceiling in that comment no longer matches what the SDK accepts.

## 5. Card raised

`COMMIT-GAP-2026-11-12B`, assignee gamedev, carries the one source, the `.yyp` row it feeds, and the
three acceptance commands, as a child of this card.

## P: lines

- P: second feed, so the suite ran once for the delta; gate13 errored on the wrong interpreter, gate13b ran.
- P: Pine 2620 passed 0 failed, desktop 59 passed 3 failed, day 2679 passed 3 failed.
- P: the 3 remaining reds are one commit gap with one file; 0 real regressions, 0 zip gaps this feed.
- P: tokens, testing lane, 2026-11-12 to 11:24, fresh 619,163 and cache read 14,261,248
  (`arananet\manager\guard\usage_ledger.py --day 2026-11-12`).
