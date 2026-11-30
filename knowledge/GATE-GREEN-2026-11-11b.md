# GATE-GREEN 2026-11-11b (second feed of the day, delta only)

Card `t_2e3f36e1` (AUTO-GATE-GREEN, testing lane). Second feed of 2026-11-11. Per BURN-AUDIT-2026-10-25
section 6 rule 4 and this card's own text, a second feed does NOT run the suite again: it reads the first
feed's JSON artifact and prints only the rows that changed since it. The first feed is card `t_3a8d43ce`
and its note is `knowledge/GATE-GREEN-2026-11-11.md` (13,186 bytes, written 17:45).

Check named before any work: every `FAILED` line inside `results_txt` of the first feed's
`arananet/pine/data/results/offload-gate-{0,1,2}.json`, then a re-measure of exactly those rows, on Pine
and on Windows, and a row by row diff against that list. A row that is not in the first feed's list and not
in a later full-suite artifact is not reported here at all. No SKIP and no errored row is counted as a pass.

No key was opened or printed. `PINE_SANDBOX_API_KEY` stayed in the environment, read by `pine_client.py`.

## 1. The first feed's six red rows, read from its artifact

`offload-gate-0.json` 7,310 b 17:24, `offload-gate-1.json` 7,424 b 17:25, `offload-gate-2.json` 7,221 b
17:24, all `status: completed`, `SUMMARY passed=831 failed=3`, `passed=838 failed=0`, `passed=925 failed=3`.

| row | first feed |
|---|---|
| `tests/test_check_readme.py::test_the_real_readme_commands_all_resolve` | red |
| `tests/test_check_readme.py::test_the_exempt_run_output_is_printed_with_its_reason` | red |
| `tests/test_check_readme.py::test_the_reference_meta_run_is_tracked_so_a_fresh_clone_shows_it` | red |
| `tests/test_readme_badges.py::test_the_shipped_readme_carries_the_block_and_the_four_gates` | red |
| `tests/test_readme_badges.py::test_every_shipped_badge_is_the_picture_the_block_claims` | red |
| `tests/test_event_audio_map.py::TestThePlan::test_the_sample_log_plans_without_a_guess` | red |

What happened to those five between the feeds, from the tree itself, not from a claim: the fix landed at
18:04 under card `t_f3399639` (gamedev, status `done`), and then `README.md` was rewritten again at 21:58
and `tests/test_readme_badges.py` at 22:00 (commits `0f3d0f46` and `d907446a`, card `t_d3ea56ce`), so the
freshness of that fix had to be re-measured and not assumed.

## 2. The re-measure, on both hosts

- Windows, real tree, HEAD `961f2618`, 23:09: `.venv/Scripts/python.exe -m pytest
  tests/test_check_readme.py tests/test_readme_badges.py tests/test_event_audio_map.py -q --tb=line`
  -> `77 passed in 3.60s`. Zero red rows here.
- Pine, same three files, same tree: `python pine_offload.py --shards 1 --files
  "tests/test_check_readme.py,tests/test_readme_badges.py,tests/test_event_audio_map.py" --name gate2c`,
  `zip bytes 40169005 files 3 shards 1`, job name `gate2c-0`, wall 82.1 s, `SUMMARY passed=76 failed=1`,
  artifact `arananet/pine/data/results/offload-gate2c-0.json` (1,901 bytes, sha256 starts
  `17aba532addee603`). The single `FAILED` line in that artifact is the `event_audio_map` row; therefore all
  five README rows passed on Pine, and the 76 count is 77 collected minus that one row. 0 skipped, 0 errors.
- Two earlier Pine attempts for the same delta, both recorded rather than hidden:
  `offload-gate2-0.json` (23:10, `status: completed`, exit 4) ran `--cmd` and the archive root made
  `tests/test_check_readme.py` unreachable, `ERROR: file or directory not found`, `no tests ran`;
  `offload-gate2b-0.json` (23:13, `status: error`) died on infra, `RuntimeGoneError: pinesandbox: the
  attached runtime is gone`. Neither is counted as a pass or as a suite result.

## 3. Delta, row by row

| row | first feed 17:24 | now 23:15 on Pine | verdict |
|---|---|---|---|
| `test_check_readme.py::test_the_real_readme_commands_all_resolve` | red | pass | changed, resolved by `t_f3399639`, holds through the 21:58 rewrite |
| `test_check_readme.py::test_the_exempt_run_output_is_printed_with_its_reason` | red | pass | changed, same |
| `test_check_readme.py::test_the_reference_meta_run_is_tracked_so_a_fresh_clone_shows_it` | red | pass | changed, same |
| `test_readme_badges.py::test_the_shipped_readme_carries_the_block_and_the_four_gates` | red | pass | changed, same |
| `test_readme_badges.py::test_every_shipped_badge_is_the_picture_the_block_claims` | red | pass | changed, same |
| `test_event_audio_map.py::TestThePlan::test_the_sample_log_plans_without_a_guess` | red | red | UNCHANGED |

New failures since the first feed: zero. Nothing was classified windows only or as a zip gap this feed,
because nothing new is red.

The one unchanged row, restated with its measured cause: the sample log
`knowledge/EVENT-LOG-SAMPLE-2026-11-01.txt` carries an absolute `D:\...` path and
`knowledge/EVENT-LOG-AUDIO-MAP-2026-11-01.json` has no `percy_theme` row, so cue PP-06 resolves to `None`
on any machine that is not this disk, from origin commit `5ecc77c7` 2026-11-02. The zip route was already
measured and closed in the first feed (the member shipped, the message did not change) and must not be
retried. It now has its own card, `t_c20e0a17`, assignee gamedev, opened by this feed; the testing lane
does not edit another lane's code.

## 4. Counts and trend

The full suite was NOT run a second time. Its newest state comes from an artifact that already exists,
the 20:23 nightly of the AUTO-DEMO-NIGHTLY card: `offload-nightly-20261111b-{0,1,2,3}.json`, `SUMMARY
passed=666 failed=1`, `passed=719 failed=0`, `passed=609 failed=0`, `passed=608 failed=0`, and its only
red row is the `event_audio_map` row above.

| when | passed | failed | errors | red rows | source |
|---|---|---|---|---|---|
| 2026-11-02 16:28 (gate) | 2556 | 18 | 0 | 18 | first feed, section 2 |
| 2026-11-11 02:24 (nightly) | 1989 | 3 | 0 | 3 | first feed, section 2 |
| 2026-11-11 17:20 (gate, feed 1) | 2594 | 6 | 0 | 6 | `offload-gate-{0,1,2}.json` |
| 2026-11-11 20:23 (nightly, 4 shards) | 2602 | 1 | 0 | 1 | `offload-nightly-20261111b-{0..3}.json` |
| 2026-11-11 23:15 (this feed, 3 files) | 76 | 1 | 0 | 1 | `offload-gate2c-0.json` |

Red rows over the day: 18 (2026-11-02) -> 3 (02:24) -> 6 (17:20) -> 1 (20:23) -> 1 (23:15). The day is
down five red rows and one open defect, and that defect is now owned.

## 5. What is still red, plainly

One row, unchanged, on the gamedev lane, card `t_c20e0a17`. It cannot be fixed from this lane, and it
cannot be fixed by a zip member: it needs the sample log to stop naming a `D:\` path, or `plan_log` to
name a reason instead of returning `None`. Until one of those lands, a gate run on Pine shows 1 red.

## 6. Cost of this feed

`python D:\AI Agent Automations\Shared\projects\arananet\manager\guard\usage_ledger.py --day 2026-11-11`
reports per profile for the whole day, so it cannot isolate this run: profile `testing` now stands at
fresh tokens 1,023,925 and cache read tokens 28,943,104 over 387 calls and 8 sessions, against 217,156
fresh and 3,205,248 cache read reported in the first feed at 17:45. The difference, 806,769 fresh and
25,737,856 cache read, is this card's two feeds plus every other testing-lane session in between.

Work done this feed: one read of the first feed's three JSON artifacts, one 45 line read of its note, three
targeted Pine jobs over three files (82.1 s, plus one 55.2 s path mistake and one 142.1 s runtime death,
together 0.19 USD of Pine LLM), one local Windows pytest over the same three files, one board query, one
fix card. No second full pass over the suite.
