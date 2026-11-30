# GATE-GREEN 2026-11-16 (first feed of the day, full run)

Card `t_6c32797a` (AUTO-GATE-GREEN, testing lane), started 00:03 local, HEAD `fcf553ab` in
`D:\AI Agent Automations\Shared\projects\primordial-paradox`. Yesterday's second feed was card
`t_a6840173` and wrote `knowledge\GATE-GREEN-2026-11-15b.md`; this is a new day and ten commits landed
after gate19b's zip was built at 16:03, so the card's twice-a-day rule allows the full suite again
instead of a delta.

Check named before any work started: (a) the three Pine shard records `offload-gate1611a-{0,1,2}.json`
under `arananet\pine\data\results`, `status` and the pytest summary line of each; (b) the Windows rows the
offload refuses, run here with `py -3.14 -m pytest`; (c) one Pine `--cmd` run of `tests/test_check_readme.py`
to carry the traceback the 4,000 character tail loses; (d) each red row classed against
`knowledge\TEST-TRIAGE-PINE-2026-10-22.md` (a windows only, b zip gap, c real regression). No SKIP and no
errored row is counted as a pass.

## 1. Pine, full suite, 3 shards

Command: `py -3.14 pine_offload.py --shards 3 --name gate1611a`, zip 44,961,510 bytes, 186 files,
3 shards started 00:04:11, all three `status: completed`.

| shard | wall | result line (verbatim) |
|---|---|---|
| gate1611a-0 | 185.0 s | `2 failed, 827 passed, 64 skipped, 1 deselected, 349 warnings in 116.90s (0:01:56)` |
| gate1611a-1 | 221.9 s | `981 passed, 39 skipped, 2 deselected, 40 warnings in 151.87s (0:02:31)` |
| gate1611a-2 | 145.5 s | `930 passed, 61 skipped, 127 warnings in 79.60s (0:01:19)` |

Total: 2738 passed, 2 failed, 164 skipped, 3 deselected, 2,907 rows measured on Pine.

The two red rows, both new today:

    FAILED tests/test_check_readme.py::test_the_real_readme_passes_the_real_tree
    FAILED tests/test_check_readme.py::test_the_exempt_run_output_is_printed_with_its_reason

Yesterday's single Pine red is gone: `tests/test_scene_palettes.py` ran in shard 0 today and carries no
FAILED line in any shard, closed by `fd855fc2` (card `t_acd020d0`, done).

## 2. The two new reds are one cause, and it is class c, not a zip gap

`py -3.14 -m pytest tests/test_check_readme.py -q --tb=line` on Windows at the same HEAD:
`36 passed in 2.65s`. Passes here and fails on Pine is class a or b unless the named file set proves
otherwise, so the far side was asked for its own output: `--name gate1611b-readme --cmd "cd
projects/primordial-paradox && python -m pytest tests/test_check_readme.py -q --tb=short"` returned
`2 failed, 34 passed in 0.51s` with this report printed by `tools/check_readme.py`:

    53 path(s): 48 exist, 4 missing, 1 exempt
    MISSING  output/demo/nightly-2026-11-15d.mp4            not on disk
    MISSING  output/demo/nightly-2026-11-15d_verify.json    not on disk
    MISSING  output/demo/nightly-2026-11-15e_verify.json    not on disk
    MISSING  output/demo/nightly-2026-11-15.mp4             not on disk

All four files exist on this Windows working tree and `git ls-files --error-unmatch` says tracked=NO for
every one of them, because `.gitignore:28` carries `output/*`. The Pine zip ships only the tracked output
files (`output/: shipping 35 tracked file(s), skipping 6521 by-product(s)`), so it measures what a clean
checkout actually holds. So this is class c, real: the README names four artifacts no commit carries, and
the Windows green is blind because the byproducts happen to sit on disk here. A fresh clone fails the same
way, so widening the zip to carry untracked output would hide the defect, and no `INCLUDE` change is made
for it. The references came in with `2414f950` (card `t_93a0b8d6`) and rode through the `f12da90e` re-stamp
(card `t_36c939a8`). Fix card: `t_6c8bc626`, builder, because README.md is builder's artifact.

## 3. Windows rows the offload refuses, 61 rows

The same file set as the 11-15b feed, so the numbers compare:

    py -3.14 -m pytest tests/test_build_inputs.py tests/test_test_inputs.py tests/test_window_ledger.py tests/test_sync_art.py -q --tb=line
    -> 2 failed, 36 passed in 32.14s
    py -3.14 -m pytest tests/test_project.py -q --tb=line
    -> 2 failed, 21 passed in 7.84s

Total 4 failed, 57 passed, 0 skipped, 61 rows, the same counts as yesterday and every cause changed under
them. The three takes that reddened these rows yesterday (`pp_boarding_v4.ogg`, `pp_drive_v5_master.ogg`,
`pp_drive_v7.ogg`) are committed by `8171656d` (card `t_7a331927`, done) and those rows moved on; two new
files took their place:

| row | cause measured | class | owner / new card |
|---|---|---|---|
| `tests/test_build_inputs.py::test_the_committed_project_resolves_every_included_file` | `pp_03_harbor_v5.ogg`, 1,477,419 bytes, 11-15 20:36, folder `??`, yyp already names it and is `M` | c | musician, `t_de1a02de` |
| `tests/test_build_inputs.py::test_the_flag_absent_leaves_the_worktree_directions_alone` | same take (the flagless check measures the real tree) | c | musician, `t_de1a02de` |
| `tests/test_project.py::test_build_inputs_are_committed` | same take | c | musician, `t_de1a02de` |
| `tests/test_project.py::test_the_ai_cache_is_kept_out_of_the_bundle` | `data/ai_cache/4f6778da...json`, 8,808 bytes, 11-15 21:05, `??` | c | gamedev, `t_da8f8c8e` |

Verbatim from `py -3.14 tools/check_build_inputs.py`:

    MISSING FROM COMMIT datafiles/streams/pp_03_harbor_v5.ogg
    UNCOMMITTED SOURCE projects/primordial-paradox/assets/audio/pp_03_harbor_v5/pp_03_harbor_v5.ogg

The ai_cache row is the same class one day after `t_b82f8985` (done) committed `ea57fc54...`: the tool writes
a fresh `<sha256>.json` at 21:05 daily and nothing commits it, so the card asks gamedev to close the source,
not only the one file.

## 4. Trend

| run | Pine | Windows offload-refused | note |
|---|---|---|---|
| gate18b, 11-14 06:35 | 2702 / 0 | 59 passed, 3 failed | baroque_v10 commit gap |
| gate19b, 11-15 16:09 | 2704 / 1 | not run that feed | palette report |
| gate21delta-b, 11-15 16:34 | changed rows only 36 / 1 | 57 passed, 4 failed | commit gap class back |
| gate1611a, 11-16 00:04 (this feed) | 2738 / 2 | 57 passed, 4 failed | one red class closed, two new rows in it |

Pine pass count is up 34 rows because ten commits landed new tests. The fail count went 1 to 2 while the
underlying class did not change: the suite is now green on code and red only on artifacts that exist on this
disk and in no commit, 6 rows in total across both machines, 0 zip gaps, 0 windows-only regressions.

## 5. Classes counted, this feed

| class | rows |
|---|---|
| c, real, README names four untracked output/demo artifacts, card `t_6c8bc626` | 2 Pine rows |
| c, real, uncommitted Harbor v5 take, card `t_de1a02de` | 3 Windows rows |
| c, real, untracked ai_cache entry, card `t_da8f8c8e` | 1 Windows row |
| b, zip gap needing an `INCLUDE` change | 0 |
| a, windows only by design, green | 57 Windows rows, plus 164 Pine skips that are unchanged skips |
| environment error, operator side | 0 this feed (the 11-15b interpreter and path errors did not recur) |

## 6. Cost

`py -3.14 manager/guard/usage_ledger.py --day 2026-11-16`, testing row, at 00:16 local: fresh (input plus
output) 84,016 and cache read 1,979,264 over 43 calls, 1 session and 1 turn. This card is the only testing
session recorded on the day so far, so the row is this card's own cost.

No key or login file was opened; `PINE_SANDBOX_API_KEY` is read by `pine_client` through `os.environ` and
never printed. No lane's code was edited by this card: `pine_offload.py`, the README, the audio tree and the
ai_cache are untouched, and each red row went out as a fix card to its owner lane.
