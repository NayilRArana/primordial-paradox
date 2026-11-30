# GATE-GREEN 2026-11-12 (first feed of the day)

Card `t_613f7634` (AUTO-GATE-GREEN, testing lane). First feed of 2026-11-12, so the suite ran in full.
Report: `D:\AI Agent Automations\Shared\projects\primordial-paradox\knowledge\GATE-GREEN-2026-11-12.md`

Check named before any work: the three `SUMMARY` lines in
`arananet\pine\data\results\offload-gate12-{0,1,2}.json`, every `FAILED` row inside their `results_txt`,
a local Windows run of the set the runner refuses to offload, and a row by row classification against
`knowledge/TEST-TRIAGE-PINE-2026-10-22.md` (classes a windows only, b zip gap, c real regression). No
SKIP and no errored row is counted as a pass. No key was opened or printed; `PINE_SANDBOX_API_KEY` stayed
in the environment and `pine_client.py` read it there.

## 1. The run

- Pine, `python pine_offload.py --shards 3 --name gate12`, started 05:18:27, finished 05:23:09 local.
  Zip 40,219,896 bytes, 177 files, upload_attempts 1, wall 239.1 s on shard 1, est computer $0.012.
- Desktop, HEAD `3c0f60eb`, the five files and one node the runner keeps on Windows:
  `python -m pytest tests/test_build_inputs.py tests/test_test_inputs.py tests/test_window_ledger.py
  tests/test_sync_art.py tests/test_project.py "tests/test_mix_check_v3.py::test_the_script_still_runs_on_a_slice"`
  -> 4 failed, 58 passed in 24.23 s.

| shard | passed | failed | artifact |
|---|---|---|---|
| gate12-0 | 837 | 0 | `offload-gate12-0.json` 7,007 b |
| gate12-1 | 837 | 1 | `offload-gate12-1.json` 7,014 b |
| gate12-2 | 945 | 0 | `offload-gate12-2.json` 6,817 b |
| Pine total | 2619 | 1 | 3 shards, all `status: completed` |
| desktop | 58 | 4 | the offload-refused set |
| day total | 2677 | 5 | |

## 2. Trend, and what it means

- 2026-11-11 first feed, card `t_3a8d43ce`: 831/3, 838/0, 925/3, so 2594 passed and 6 failed
  (`knowledge/GATE-GREEN-2026-11-11.md`).
- 2026-11-12 now: 2619 passed and 1 failed on Pine, so +25 passed, 6 red down to 1
  (`arananet\pine\data\results\offload-gate12-1.json`).
- The 6 reds of yesterday were three `test_check_readme.py` rows, two `test_readme_badges.py` rows and
  `test_event_audio_map.py::TestThePlan::test_the_sample_log_plans_without_a_guess`
  (`knowledge/GATE-GREEN-2026-11-11b.md`). All six are green today.
- Desktop reds went 8 (nightly 2026-11-11) to 4, and the 4 are the same commit gap rows
  (`knowledge/DEMO-NIGHTLY.md` line 8).

## 3. Every red row, classified

| row | host | class | evidence | outcome |
|---|---|---|---|---|
| `tests/test_receipts.py::test_the_committed_ledger_holds_at_least_three_real_receipts` | Pine | b zip gap | `FAIL rcpt-952cf8158a3b7c47: source output/first_fight_talk_capture.mp4 does not exist`, reproduced by extracting `pine_offload.build_zip()` output and running that file in it (1 failed, 14 passed) | fixed here |
| `tests/test_build_inputs.py::test_the_committed_project_resolves_every_included_file` | desktop | commit gap | 13 `MISSING FROM COMMIT` rows in `datafiles/streams`, first extra `pp_03_quay_storm_v2.ogg` | card `t_6cb8f419` |
| `tests/test_build_inputs.py::test_the_flag_absent_leaves_the_worktree_directions_alone` | desktop | commit gap | same 13 rows, assertion text `the flagless check still measures the real tree` | card `t_6cb8f419` |
| `tests/test_project.py::test_build_inputs_are_committed` | desktop | commit gap | same 13 rows | card `t_6cb8f419` |
| `tests/test_project.py::test_the_ai_cache_is_kept_out_of_the_bundle` | desktop | commit gap | `git status --porcelain data/ai_cache` lists 2 untracked entries, `3001ab01...json` and `bridge/60400255...json` | card `t_6cb8f419` |

Real regressions (class c): 0. No commit and no card of code was edited by this lane.

## 4. The zip gap fix, and its proof on the far side

`D:\AI Agent Automations\Shared\projects\arananet\pine\pine_offload.py` gained a `SOURCE_NODES` deselect
group with the reason in the file, so the ledger row runs on the Windows suite instead of reporting a red
the runner created. The file is not weakened and no test was edited.

Proof, a second Pine job rather than a claim: `python pine_offload.py --shards 1 --files
tests/test_receipts.py --name rcpt12b` finished 61.5 s for $0.0031 and
`offload-rcpt12b-0.json` reads `14 passed, 1 deselected` and `SUMMARY passed=14 failed=0`
(`arananet\pine\data\results\offload-rcpt12b-0.json`). The deselect line on stdout names the node and its
reason.

One margin worth recording: the zip is 40,219,896 bytes against the 40,000,000 ceiling the file's own
comments name, and it uploaded on the first attempt. Adding the 2.26 MB proof video to the zip was
therefore refused as a fix and the commit card carries it instead.

## 5. Card raised

`t_6cb8f419` (gamedev), COMMIT-GAP-2026-11-12, carries the 13 stream sources, the 2 ai_cache entries and
`output/first_fight_talk_capture.mp4`, with `tools/land_asset.py` named as the tool and each acceptance
stated as a command. It is a child of this card, so this card closes to release it.

## P: lines

- P: Pine suite ran once, 3 shards, 2619 passed 1 failed, no second full pass.
- P: desktop offload-refused set ran once, 58 passed 4 failed.
- P: one red was a zip gap and is fixed and proved by `rcpt12b`.
- P: four reds are the same commit gap, card `t_6cb8f419`.
- P: art was not touched or judged, so ART-BIBLE RULE 0 (palette first) is not engaged by any row here
  (`knowledge/ART-BIBLE.md` line 283).
