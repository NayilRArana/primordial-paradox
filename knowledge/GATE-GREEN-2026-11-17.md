# GATE-GREEN 2026-11-17

Card `t_4ed036e5` (AUTO-GATE-GREEN, testing lane), first feed of 2026-11-17. Started 00:03 local,
HEAD `f6722305`, measured 00:04 to 00:25. Previous feed was `t_262caa4f` on 2026-11-16 06:03 at HEAD
`680f1102` (`knowledge\GATE-GREEN-2026-11-16b.md`); this is the first feed of a new day, so it is a
full read of the tree, not a delta against a same-day run.

Check named before work started: (a) the Pine result JSONs under
`D:\AI Agent Automations\Shared\projects\arananet\pine\data\results\offload-gate1711*`, read for
`status`, the pytest summary line and any failing row name; (b) the six test files the offload refuses,
run here with `py -3.14 -m pytest ... -q --tb=line`; (c) `py -3.14 tools/check_build_inputs.py` in both
its plain and `--staged` modes. Classes are the three from
`knowledge\TEST-TRIAGE-PINE-2026-10-22.md`: a test that fails here and on Pine is (c) a real
regression, a test that passes here and failed on Pine is (b) a zip gap, a test that fails only on a
Windows toolchain or window dependency is (a). No SKIP and no errored row is counted as a pass.

No key or login file was opened. `PINE_SANDBOX_API_KEY` is read by `pine_client.py` from the
environment only and is printed nowhere below.

## 1. Pine, including the two runs that did not cover the suite

Attempt 1, `--shards 3 --name gate1711`: shard 0 completed, `offload-gate1711-0.json` reads `SUMMARY
passed=889 failed=0`, 43 skipped, 1 deselected. Shards 1 and 2 never ran a test: the 45,415,405 byte
zip upload died on `PUT /v1/sessions/main/files`, twice on `TimeoutError` and then on
`ConnectionError: [Errno 10054] An existing connection was forcibly closed by the remote host`, and
`offload-gate1711-1.json` and `-2.json` both carry `status: error`. That is an operator side
environment failure, not a row.

Attempt 2, `--shards 2 --name gate1711b`, because a three shard split cannot be resumed and two thirds
of the suite was still unmeasured. `gate1711b-0` completed with `SUMMARY passed=1555 failed=0`, 130
skipped, 1 deselected. `gate1711b-1` stopped at `status: max_turns` after 60 turns with `summary:
stopped after 60 turns without an answer; the turn was cancelled`, so its 95 files were still
unmeasured; the shard was too big for the far side's turn budget at that size.

Attempt 3, only the uncovered files, rebuilt from `gate1711b-1`'s own file list:
`--files <the 95 files> --shards 3 --name gate1711c`. All three shards completed.

| shard | result |
|---|---|
| `gate1711b-0` | 1555 passed, 0 failed, 130 skipped, 1 deselected |
| `gate1711c-0` | 415 passed, 0 failed, 13 skipped |
| `gate1711c-1` | 333 passed, 0 failed, 16 skipped |
| `gate1711c-2` | 490 passed, 0 failed, 18 skipped, 2 deselected |
| **union, 191 test files** | **2793 passed, 0 failed, 177 skipped, 3 deselected, 2973 rows** |

The union is `gate1711b-0` plus the three `gate1711c` shards; their file sets are disjoint (96 and 95
files, `comm` on the two JSON file lists) and together they are every `tests/test_*.py` except
`conftest.py`, `battle_sim.py` and the four files the offload refuses. `gate1711-0`'s 889 rows are a
subset of that union and are deliberately not added again, which is why the total is 2793 and not
3682. Three rows are still deselected on purpose: `test_project.py::test_generated_project_files_are_current`
and `::test_project_graph_matches_disk` need the 30 stream sources the zip cannot carry, and
`test_mix_check_v3.py::test_the_script_still_runs_on_a_slice` needs 16.7 MB of wav that puts the zip
over the ceiling. Those two `test_project` nodes did run here, on Windows, in section 3.

## 2. What changed since the last feed

| | 11-16 06:03, `680f1102` | 11-17 00:25, `f6722305` |
|---|---|---|
| Pine passed | 2747 | 2793 |
| Pine failed | 4 | 0 |
| Pine skipped | 164 | 177 |
| Pine deselected | 3 | 3 |
| Pine rows | 2918 | 2973 |
| Windows rows, 6 files | 61 passed, 0 failed | 63 passed, 3 failed |

The four reds of the last feed were the four `test_judge_panel.py` commit rows, class (b), closed by
adding `projects/arananet/manager/guard/lane_commit.py` to `EXTRA` in `pine_offload.py`. They are
green today: `test_judge_panel.py` ran inside `gate1711c-2`, which reads 0 failed. The `EXTRA` entry is
still at `pine_offload.py:82` and the fix held.

Rows grew 2918 to 2973 (+55) with five new test files landed since `680f1102`:
`test_check_nes_limits.py`, `test_demo_clip_event_log.py`, `test_demo_music_bed_events.py`,
`test_nightly_export.py`, `test_talk_live_s5.py`, plus a new `tests/fixtures/story_good.events.sample.json`
and modified `test_check_data.py`, `test_demo_overlay.py`, `test_readme_meta.py`, `test_talk_live.py`,
`test_video_builder.py` (`git diff --name-status 680f1102..HEAD -- tests/`). No row that was green on
2026-11-16 went red on Pine.

## 3. The three Windows reds, one cause, classified

    py -3.14 -m pytest tests/test_build_inputs.py tests/test_test_inputs.py tests/test_window_ledger.py \
        tests/test_sync_art.py tests/test_project.py tests/test_mix_check_v3.py -q --tb=line
    3 failed, 63 passed in 18.10s

| row | class | evidence |
|---|---|---|
| `test_build_inputs.py::test_the_committed_project_resolves_every_included_file` | c, commit gap in the working tree | `assert ['MISSING FRO...spare_v5.ogg'] == []`, `Left contains 6 more items` |
| `test_build_inputs.py::test_the_flag_absent_leaves_the_worktree_directions_alone` | c, same | same six lines, at `test_build_inputs.py:213` |
| `test_project.py::test_build_inputs_are_committed` | c, same | same six lines, at `test_project.py:204` |

`py -3.14 tools/check_build_inputs.py` exits 1 and names the six lines that produce the six extra
items: `MISSING FROM COMMIT datafiles/streams/pp_06_percy_possessed_v6.ogg`, `..._v7.ogg`,
`... pp_15b_credits_spare_v5.ogg`, and the matching three `UNCOMMITTED SOURCE` lines under
`assets/audio/`. `--staged` exits 0 with `staged pairing: every staged cue source is named by the
staged project file`, so the index pairs cleanly and the gap is between the working tree and the
commit.

Three audio builds are on disk and in no commit, all three `??` in `git status --porcelain`:
`assets/audio/pp_06_percy_possessed_v6/` (built 2026-11-16 12:45), `pp_06_percy_possessed_v7/`
(2026-11-16 16:54) and `pp_15b_credits_spare_v5/` (before 08:44 on 11-16). The working tree
`game/PrimordialParadox.yyp` is modified, `+27` lines, and the added lines name exactly those three
streams (`git diff -U0 game/PrimordialParadox.yyp | grep '^+'`), so the project file declares Included
Files no commit carries.

This is not a defect in the commit: `git show HEAD:game/PrimordialParadox.yyp | grep -c pp_06_percy_possessed_v6`
reads 0. HEAD is clean of these declarations; the shared working tree is not. So the class is (c) in
the triage sense, the suite is red and a lane must land a commit, but nothing committed regressed.

`knowledge/READINESS-2026-11-16-R3.md:124` measured two of the three sources (v6 and pp_15b) and
proposed a card named STREAM-COMMIT-PP15B-PP06 without creating it. `pp_06_percy_possessed_v7` was
built at 16:54, after that note, which is why the note says two and this run says three.

Card raised for the owner lane, not for the testing lane and with no other lane's code edited:
`t_ba3ae430`, COMMIT-GAP-2026-11-17, assignee `musician`, gated on this card. Its acceptance is
`check_build_inputs.py` exit 0 in both modes plus the two test files at 0 failed, reached either by
committing the sources with their mirrors and declarations in one commit or, if gamedev rules a take
does not ship (t_e8324755 is the open ear call on PP-06 and PP-15b), by un-mirroring it. gamedev's word
on which take ships is not overridden by that card.

## 4. Windows memory

The six refused files ran on this PC in 18.10 s, 63 passed and 3 failed, well under the 4 GB cap the
card sets.

## 5. Trend

| run | Pine passed / failed | Windows offload-refused | note |
|---|---|---|---|
| gate19b, 11-15 16:09 | 2704 / 1 | not run that feed | palette report |
| gate1611a, 11-16 00:04 | 2738 / 2 | 57 passed, 4 failed | three commit-gap causes |
| gate1611c, 11-16 06:08 | 2747 / 4 | 61 passed, 0 failed | three old causes closed, one new zip gap |
| gate1711 + b + c, 11-17 00:25 | 2793 / 0 | 63 passed, 3 failed | Pine fully green, one commit gap on Windows |

Read as a sequence: Pine reds have gone 1, 2, 4, 0 and this is the first feed since 2026-11-14 with
zero Pine failures. The Windows column is the one that moved, from 0 reds to 3, and all three are the
same uncommitted-audio cause that the readiness refresh already carried, not a new defect.

## 6. Classes counted, this feed

| class | rows |
|---|---|
| a, windows only by design | 177 Pine skips and 3 deselections, all unchanged causes |
| b, zip gap fixed in `pine_offload.py` | 0; the 11-16 `EXTRA` fix held |
| c, real regression, fix card raised | 3 Windows rows, one cause, card `t_ba3ae430` |
| environment, operator side | 2 shard uploads (timeouts then a reset) and 1 `max_turns`, all recovered inside this run |

## 7. Open item, stated plainly

The only red on this tree is the commit gap in section 3, owned by `musician` under `t_ba3ae430`, and
it cannot be closed by the testing lane without committing another lane's audio. Two shards of the
first attempt uploaded nothing; the suite was still measured in full by attempts 2 and 3, so the count
in section 1 is complete, but `pine_offload.py` has no resume for a failed upload and no handling for
a shard that exceeds the far side's 60 turn budget, which cost two extra zip builds tonight.
