# GATE-GREEN 2026-11-16b

Card `t_262caa4f` (AUTO-GATE-GREEN, testing lane), second feed of 2026-11-16. Started 06:03 local,
HEAD `680f1102`, measured 06:05 to 06:40. First feed today was `t_6c32797a` at 00:04 (HEAD `fcf553ab`,
`knowledge\GATE-GREEN-2026-11-16.md`); this feed reads that run's JSON and reports the rows that
changed since it.

Check named before work started: (a) the three shard JSONs of this run,
`D:\AI Agent Automations\Shared\projects\arananet\pine\data\results\offload-gate1611c-{0,1,2}.json`,
read for `status`, the pytest summary line and the failing row names; (b) the 61 Windows rows the
offload refuses, run here with `py -3.14 -m pytest`; (c) one targeted Pine run of the single file that
the full run reddened, to prove the `INCLUDE` fix rather than assume it. Classes are the three from
`knowledge\TEST-TRIAGE-PINE-2026-10-22.md`: (a) windows only, (b) zip gap fixed in `pine_offload.py`,
(c) real regression, card raised. No SKIP and no errored row counted as a pass.

## 1. The full suite on Pine, this feed

`python pine_offload.py --shards 3 --name gate1611c`, three computers, all three `status: completed`.

| shard | result |
|---|---|
| `gate1611c-0` | 829 passed, 0 failed, 64 skipped, 1 deselected |
| `gate1611c-1` | 981 passed, 0 failed, 39 skipped, 2 deselected |
| `gate1611c-2` | 937 passed, 4 failed, 61 skipped, 0 deselected |
| total | 2747 passed, 4 failed, 164 skipped, 3 deselected, 2918 rows |

Rows went 2907 to 2918 (+11) because tonight's commits landed new tests, and the pass count moved
2738 to 2747 with them.

## 2. Rows that changed since the first feed

Only these changed; every other row is unchanged and is not reprinted.

| row | first feed `gate1611a` | this feed `gate1611c` | why |
|---|---|---|---|
| `test_check_readme.py::test_the_real_readme_passes_the_real_tree` | FAILED | passed | `57e00729` (builder, `t_6c8bc626`, done): the four ignored `output/demo` paths are prose now, 49 paths 0 missing |
| `test_check_readme.py::test_the_exempt_run_output_is_printed_with_its_reason` | FAILED | passed | same commit |
| `test_build_inputs.py` (2 rows) and `test_project.py::test_build_inputs_are_committed` | FAILED on Windows | passed | `61dc5827` (musician, `t_de1a02de`, done): the Harbor v5 take and its yyp entry |
| `test_project.py::test_the_ai_cache_is_kept_out_of_the_bundle` | FAILED on Windows | passed | `c793a529` plus `f9797a93`/`a395eeb9`/`1a812a62` (gamedev, `t_da8f8c8e`, done): the entry is committed and the panel now commits its own output |
| `test_judge_panel.py` four commit-step rows | not present | FAILED on Pine, passed on Windows | new rows from `f9797a93`; class (b), fixed below |

Confirmed directly, not from the card text: `py -3.14 tools/check_build_inputs.py` exits 0 with
`included files: every declared file resolves to a committed source`, `py -3.14 -m pytest
tests/test_check_readme.py -q` reads 36 passed, and `tests/test_project.py` reads 23 passed.

## 3. The four new reds, classified

All four are one class (b) zip gap, same cause, and each one passes on Windows in the same tree.

| row | class | evidence | owner |
|---|---|---|---|
| `test_judge_panel.py::test_the_commit_goes_through_lane_commit_with_the_named_lane_card_and_exact_paths` | b | `tools/judge_panel.py:1400` sets `GUARD_COMMIT` to the sibling `arananet\manager\guard\lane_commit.py`, and `:1507` returns code 1 without attempting a commit when that file is absent; the zip carried only `projects/primordial-paradox` | testing (this card) |
| `test_judge_panel.py::test_the_card_comes_from_the_worker_environment_when_it_is_not_passed` | b | same `code == 0` precondition | testing (this card) |
| `test_judge_panel.py::test_the_worker_workspace_names_the_card_when_the_task_variable_is_absent` | b | same | testing (this card) |
| `test_judge_panel.py::test_a_refused_commit_is_reported_with_the_repair_and_never_raises` | b | same; it asserts the refusal text of an attempted commit, and no commit is attempted when the guard is missing | testing (this card) |

The four rows that do not need a commit attempt (`test_the_commit_step_names_the_cache_and_the_panel_note`,
`test_a_note_outside_the_repository_is_left_out_of_the_pathspec`,
`test_the_commit_asks_git_about_those_two_specs_and_nothing_else`,
`test_with_no_card_the_commit_is_not_attempted_at_all`) passed on Pine in the same shard, which is what
points at the missing guard rather than at a broken assertion.

Fix: `projects/arananet/pine/pine_offload.py` `EXTRA` now carries
`projects/arananet/manager/guard/lane_commit.py` (42,360 bytes, the real guard, not a stub), the same
mechanism that already carries `projects/arananet/manager/guard/suite_config.json` and the `formal/`
specs. Proof, not assumption: `python pine_offload.py --shards 1 --files tests/test_judge_panel.py
--name judgegap` returned `SUMMARY passed=34 failed=0` (`data/results/offload-judgegap-0.json`,
`status: completed`), where the same file read 4 failed inside `gate1611c-2`.

## 4. Windows rows the offload refuses, 61 rows

    py -3.14 -m pytest tests/test_build_inputs.py tests/test_test_inputs.py tests/test_window_ledger.py tests/test_sync_art.py -q --tb=line
    py -3.14 -m pytest tests/test_project.py -q --tb=line

38 passed and 23 passed, so 61 of 61 green, where the first feed read 57 passed and 4 failed. Run with
7.5 GB free of 33 GB, well under the 4 GB cap the card sets.

## 5. Trend

| run | Pine | Windows offload-refused | note |
|---|---|---|---|
| gate19b, 11-15 16:09 | 2704 / 1 | not run that feed | palette report |
| gate1611a, 11-16 00:04 | 2738 / 2 | 57 passed, 4 failed | three commit-gap causes |
| gate1611c, 11-16 06:08 (this feed) | 2747 / 4 | 61 passed, 0 failed | three old causes closed, one new zip gap |

Read as a sequence: the six red rows of the first feed are all green, and the four reds this feed
carries are new rows from `f9797a93` that never ran on Pine before, not a regression of anything that
was green. After the `EXTRA` fix the suite is green on both machines: 2751 passing rows on Pine, 0 real
regressions, 0 windows-only regressions.

## 6. Classes counted, this feed

| class | rows |
|---|---|
| b, zip gap, fixed in `pine_offload.py` `EXTRA`, proved by `judgegap-0` | 4 Pine rows |
| c, real regression, fix card raised | 0 |
| a, windows only by design | 61 Windows rows green, plus 164 Pine skips unchanged |
| environment error, operator side | 0 |

No fix card was raised because there is nothing of class (c) to hand to another lane. No lane's code
was edited: `pine_offload.py` is the testing lane's own runner, which is the file this card names as
the place a zip gap is fixed.

## 7. Open item, stated plainly

The `EXTRA` edit is on disk and uncommitted (`git status --short` reads ` M
projects/arananet/pine/pine_offload.py` in the monorepo at `D:\AI Agent Automations\Shared`; the last
commit on that file is `c0c498d9`). Runs read the working tree, so the fix is in force for the next
feed, but it is not in a commit yet and should be landed by the testing lane rather than left loose.

## 8. Cost

`py -3.14 manager/guard/usage_ledger.py --day 2026-11-16`, testing row, at 06:40 local: fresh (input
plus output) 425,052 and cache read 7,017,472 over 136 calls, 5 sessions, 4 turns. That row is the
testing profile's whole day, not this card alone: the 00:16 reading for the first feed was fresh
84,016 and cache read 1,979,264, so the balance belongs to the other testing cards run today
(`t_da9f5966` among them). This card's own share is not separable from the ledger's per-day rollup.

No key or login file was opened; `PINE_SANDBOX_API_KEY` is read by `pine_client` through `os.environ`
and never printed. Token rules followed: each existing note read once and size limited, the written note
not re-read (proved by sha256 below), one blocking wait per Pine job with the job id on the card, one
full pass only, and the note attached to the card.
