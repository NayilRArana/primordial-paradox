# GATE-GREEN 2026-11-15 (first feed of the day)

Card `t_c40c111d` (AUTO-GATE-GREEN, testing lane). First run of 2026-11-15: no gate result existed for today
before this one (`ls -lt` on `D:\AI Agent Automations\Shared\projects\arananet\pine\data\results` showed
`offload-gate18b-{0,1,2}.json` at 2026-11-14 06:30 as the newest gate files). So this is a full note, and the
comparison base is `knowledge\GATE-GREEN-2026-11-14b.md` (second feed of 11-14, gate18b). Class rules come from
`knowledge\TEST-TRIAGE-PINE-2026-10-22.md`.

Check named before any work started: the `status`, `summary` and passed/failed counts of
`offload-gate19b-{0,1,2}.json`, plus one local Windows run of any row that came back red, because local failure
is the only evidence that a row is a real regression rather than a Windows-only or zip-gap row. No SKIP and no
errored row is counted as a pass; the `gate19` attempt below is reported as a transport error and not as a result.

## 1. The numbers

| run | shard 0 | shard 1 | shard 2 | Pine total | note |
|---|---|---|---|---|---|
| gate18b, 11-14 06:35 (previous feed) | 860/0 | 941/0 | 901/0 | 2702 / 0 | flat for the third gate |
| gate19, 11-15 16:12 | error | error | error | not measured | upload died, zero tests ran |
| gate19b, 11-15 16:20 | 859/1 | 943/0 | 902/0 | 2704 / 1 | one new red row, named below |

Verbatim from the shard files:

    offload-gate19b-0.json  "status": "completed"  "SUMMARY passed=859 failed=1 ... 42 skipped, 1 deselected"
    offload-gate19b-1.json  "status": "completed"  "SUMMARY passed=943 failed=0 ... Failing tests: none. (53 skipped, 2 deselected.)"
    offload-gate19b-2.json  "status": "completed"  "SUMMARY passed=902 failed=0 ... Failing tests: none. Skipped: 69."

Trend: Pine went from 2702 passed 0 failed (gate18b) to 2704 passed 1 failed. Collected rows rose by 2
(shard 1 941 to 943, shard 2 901 to 902), and shard 0 kept its 860 but split them 859 plus 1 red. So the suite is
not flat any more: two rows were added and one existing row turned red. The red row is not a flake, not a Pine
artefact and not a zip gap, it is a stale committed report, class (c) real regression with a fix card raised.

Zip this run (from the tool's own stdout): `zip bytes 43591490 files 185 shards 3`, same three nodes deselected
on the far side as gate17b and gate18b (`tests/test_mix_check_v3.py::test_the_script_still_runs_on_a_slice`,
`tests/test_project.py::test_generated_project_files_are_current`,
`tests/test_project.py::test_project_graph_matches_disk`).

## 2. The one red row: real regression (class c)

    tests/test_scene_palettes.py::test_the_check_reports_its_numbers_so_a_reviewer_can_read_them

Pine evidence (`offload-gate19b-0.json`, `results_txt`): `FAILED
tests/test_scene_palettes.py::test_the_check_reports_its_numbers_so_a_reviewer_can_read_them` and
`1 failed, 859 passed, 42 skipped, 1 deselected, 269 warnings in 141.80s (0:02:21)`.

Windows evidence, the class test, run in the real tree `D:\AI Agent Automations\Shared\projects\primordial-paradox`:

    py -3.14 -m pytest tests/test_scene_palettes.py -q --tb=line
    .....F....                                                               [100%]
    1 failed, 9 passed in 3.26s

It fails here as well, so it is class (c) real regression. The failure text, verbatim:

    E   AssertionError: output/scene_palettes.json is stale: it is not what the checker writes today. Regenerate it with `python tools/check_scene_palettes.py --json output/scene_palettes.json` and commit the result (card t_8690e219).

The differing block is `title_sprites` (`spr_pp_title_logo`, `spr_title_cloud`), not the `scenes.ship` block
that card `t_8690e219` regenerated on 2026-10-25. `git log -3 --output/scene_palettes.json` reads
`c38f41e2 2026-10-27 ART-B-OPENING`, so the committed report has not been regenerated in 19 days, while the
newest commit in the repo is `ca84bd68 2026-11-15 t_379273cc: the title card holds five seconds and names the
game, the Meta talk judge and the NES limits; S1 keeps its 16.00 s`. That commit is the candidate cause and is
named as a candidate, not as proved: the fix card requires the checker to be run against each commit's own
subtree before the culprit is written into a commit message.

Owner lane: gamedev (it owns the title sprites and `output/`). Fix card raised: `t_acd020d0`
(`PALETTE-REPORT-STALE-2`). This lane did not edit another lane's code: the only writes from this card are this
note and the fix card.

## 3. gate19 is a transport error, not a suite result

The first attempt of this feed (`--name gate19`, 16:12) wrote all three shard files and ran zero tests. Every
shard failed to upload the zip, three attempts each, on a fresh connection:

    upload attempt 1 for gate19-0 failed (ConnectionError); retrying on a fresh connection
    upload attempt 3 for gate19-1 failed (TimeoutError); retrying on a fresh connection
    done gate19-0 error

and the shard records read

    offload-gate19-0.json  "status": "error"
    "PineCallError: pine write_file failed: TimeoutError: pinesandbox: request timed out: deadline exceeded (op=PUT /v1/sessions/main/files)"
    offload-gate19-2.json  "status": "error"
    "PineCallError: pine write_file failed: ConnectionError: pinesandbox: connection failed: [Errno 10054] An existing connection was forcibly closed by the remote host"

One retry was made, as the card allows, and `gate19b` carried all three shards (shard 2 on its second upload
attempt: `upload for gate19b-2: 1 failed attempt(s), carried by attempt 2`). A 43,591,490 byte zip is at the size
where the tool's own comments record `[Errno 10054]` on all four shards before, so the evidence points at the
upload path and not at the suite.

## 4. What is still red, and what was not run

- Red on Pine and on Windows: `tests/test_scene_palettes.py::test_the_check_reports_its_numbers_so_a_reviewer_can_read_them`, fix card `t_acd020d0`, owner gamedev.
- The Windows-only set (the four files the offload refuses: `test_build_inputs.py`, `test_test_inputs.py`, `test_window_ledger.py`, `test_sync_art.py`) was not run in this feed. The card makes it conditional on memory and this run spent its window on the two Pine passes. Last measured 11-14 by card `t_f7d3d294`: 59 passed 3 failed, and those 3 are recorded in `knowledge\GATE-GREEN-2026-11-14b.md`.
- Q: for gamedev, no answer needed before the fix card moves: `t_acd020d0` asks gamedev to confirm the culprit commit by measurement rather than take `ca84bd68` on this note's word.

No key or login file was opened. `PINE_SANDBOX_API_KEY` was read by `pine_client.py` from the environment only
and never printed.

Token cost of this feed, from `py -3.14 D:\AI Agent Automations\Shared\projects\arananet\manager\guard\usage_ledger.py --day 2026-11-15`:
testing lane fresh 67,861 (67.9K), cache read 687,104 (687.1K), 17 calls. Two Pine passes: `gate19` (transport
failure) and `gate19b` (the result above), no third pass over the same files.
