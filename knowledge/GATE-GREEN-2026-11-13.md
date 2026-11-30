# GATE-GREEN 2026-11-13 (first feed of the day)

Card `t_c53ec528` (AUTO-GATE-GREEN, testing lane). First feed of 2026-11-13, so a full pass and not a delta.

Check named before any work: the `SUMMARY` line of every shard JSON in
`arananet\pine\data\results\offload-gate14-{0,1,2}.json` and `offload-gate15-{0,1,2}.json`, the same field in
the previous feed's `offload-gate13b-{0,1,2}.json` for the trend
(`D:\AI Agent Automations\Shared\projects\primordial-paradox\knowledge\GATE-GREEN-2026-11-12b.md`), and a local
Windows run of the offload-refused set. No SKIP and no errored row counted as a pass.

## 1. The numbers

| feed | shard 0 | shard 1 | shard 2 | Pine total | desktop | day total |
|---|---|---|---|---|---|---|
| gate13b, 11-12 11:21 | 837/0 | 838/0 | 945/0 | 2620 / 0 | 59 / 3 | 2679 / 3 |
| gate14, 11-13 00:09 | 930/0 | 890/0 | 819/12 | 2639 / 12 | 62 total, 58 / 4 | 2697 / 16 |
| gate15, 11-13 00:26, after the fix | 930/0 | 890/0 | 831/0 | 2651 / 0 | 58 / 4 | 2709 / 4 |

The suite grew by 31 rows since gate13b (2620 to 2651): `tests/test_receipts.py` was edited in the working tree
at 21:25 on 11-12 (`M projects/primordial-paradox/tests/test_receipts.py`, `git status --porcelain`) and its
committed version under `de111b69` is older, so the working tree carries rows the 11-12 feeds never ran.

Desktop, at 00:12, the offload-refused set:

    .venv/Scripts/python.exe -m pytest tests/test_build_inputs.py tests/test_test_inputs.py
    tests/test_window_ledger.py tests/test_sync_art.py tests/test_project.py
    "tests/test_mix_check_v3.py::test_the_script_still_runs_on_a_slice" -q --tb=line
    -> 4 failed, 58 passed in 24.66 s

## 2. The 12 Pine reds: one zip gap, fixed and proved

Class: zip gap. Not windows only, not a code regression, not a commit gap.

- All 12 are `tests/test_receipts.py` rows (`offload-gate14-2.json`, `SUMMARY passed=819 failed=12`), and the
  first thing every one of them calls is `receipts.meta_numbers()`.
- `tools/receipts.py` takes `meta.talk_turns_onscreen` by counting the `TALK_SHOWN` lines of
  `build/first_fight_talk_game.log` (`tests/test_receipts.py:81` opens that path directly, and
  `test_the_talk_turn_count_refuses_a_missing_capture_log` proves `meta_numbers()` raises `ReceiptError` when
  the capture log is absent).
- `build/` is in `.gitignore` (line 13) and was in no `INCLUDE` entry in `arananet\pine\pine_offload.py`, so the
  far side had no such path. Asked Pine directly, `--cmd "cd projects/primordial-paradox && python -m pytest
  tests/test_receipts.py -q --tb=short"`: `12 failures and 5 passes`, `Failures report a missing
  build/first_fight_talk_game.log, which is absent from the archive` (`offload-rcpt15b-0.json`).
- Fix, in this lane's own file: one entry added to `INCLUDE` in `pine_offload.py`, the single 5,255 byte log
  rather than the 63 MB directory (the `is_file()` branch adds it with no size or suffix filter). Committed as
  `c0c498d9` through `manager\guard\lane_commit.py --lane testing`, parent `a078532d`.
- Proved twice. The built zip now carries it: `projects/primordial-paradox/build/first_fight_talk_game.log`,
  5,255 bytes, exactly 1 `build/` entry, zip 42,731,235 bytes. And on the far side
  `--cmd "cd projects/primordial-paradox && python -m pytest tests/test_receipts.py -q --tb=line"` reads
  `17 passed in 0.68s` (`offload-rcpt16b-0.json`).
- The confirming full pass gate15 reads `2651 passed, 0 failed` across 930/0, 890/0, 831/0, which is gate14's
  total with the 12 moved to green and no row lost.

## 3. The 4 desktop reds: one commit gap, owner gamedev

Class: commit gap (files in the working tree, in no commit). Not windows only, not a zip gap, not a code
regression. `tools/check_build_inputs.py` (exit 1) names all of them:

- 3 MISSING FROM COMMIT streams: `datafiles/streams/pp_05_small_ship_v7.ogg`,
  `datafiles/streams/pp_06_percy_possessed_v4.ogg`, `datafiles/streams/pp_15b_credits_spare_v3.ogg`.
- Their 8 UNCOMMITTED SOURCE paths: `assets/audio/pp_05_small_ship_v7/pp_05_small_ship_v7.ogg`,
  `assets/audio/pp_06_percy_possessed_v4/pp_06_percy_possessed_v4.ogg`,
  `assets/audio/pp_15b_credits_spare_v3/pp_15b_credits_spare_v3.ogg`, plus 5 under
  `assets/audio/_rejected_pp_05_v7_r1/`, `_rejected_pp_06_v4_bkey/`, `_rejected_pp_06_v4_gate1/`,
  `_rejected_pp_06_v4_hook91/`, `_rejected_pp_15b_v3_gate1/`.
- The 4 rows they redden: `test_build_inputs.py::test_the_committed_project_resolves_every_included_file` (11
  rows, was 1 at gate13b), `test_build_inputs.py::test_the_flag_absent_leaves_the_worktree_directions_alone`
  (11 rows), `test_project.py::test_build_inputs_are_committed` (11 rows), and the new red
  `test_project.py::test_the_ai_cache_is_kept_out_of_the_bundle`, which reads
  `data/ai_cache/3e79cb88c7007aa5d0aa5ebd998f4f641c62630a39ab31db2ea5c650847a64a3.json` as untracked
  (`??`, 8,379 bytes, mtime 11-12 21:09, arrived after commit `de118d6b` carried the previous 2 entries).

Rows that moved since gate13b: `pp_01_title_v12.ogg` is committed now (card `t_b2326a50`, `done`), so that row is
gone; 3 streams and 1 cache entry landed in its place.

Real regressions this feed: 0. No lane's code was edited; `pine_offload.py` carries the one `INCLUDE` entry.

## 4. Card raised

`COMMIT-GAP-2026-11-13`, assignee gamedev, child of this card: the 3 streams, the 8 source paths, the 1 cache
entry, and the three commands that prove the fix.

## P: lines

- P: first feed of 11-13, full pass; Pine gate14 2639/12, desktop 58/4, gate15 after the fix 2651/0.
- P: all 12 Pine reds were one zip gap, build/first_fight_talk_game.log missing from INCLUDE, fixed and proved 17/17.
- P: all 4 desktop reds are one commit gap (3 streams, 8 sources, 1 ai_cache entry), card raised for gamedev.
- P: 0 real regressions, 0 windows only, 0 rows of another lane edited.
