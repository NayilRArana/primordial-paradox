# GATE-GREEN 2026-11-11 (first feed)

Card `t_3a8d43ce` (AUTO-GATE-GREEN, testing lane). First gate feed of 2026-11-11. The newest gate
artifact before this one is `knowledge/GATE-GREEN-2026-11-02.md`; the newest full run of the suite is
the nightly of 2026-11-11 02:24 (`data/results/offload-nightly-{0,1,2}.json`), which is the same-day
baseline used below.

Check named before the run started: the `SUMMARY passed=N failed=M` line and every `FAILED` row inside
`results_txt` of `data/results/offload-gate-0.json`, `-1.json` and `-2.json`; a local Windows pytest run
of every file that carries a red row (`tests/test_check_readme.py`, `tests/test_readme_badges.py`,
`tests/test_event_audio_map.py`), because a test that fails here and on Pine is the only evidence of a
real regression; and an extracted-zip run of the same rows to separate a zip gap from a host-path
dependency (`knowledge/TEST-TRIAGE-PINE-2026-10-22.md`, method steps 1 and 2). No SKIP and no errored
row is counted as a pass here.

No key was opened or printed. `PINE_SANDBOX_API_KEY` was read from the environment by
`pine_client.py` only; the probe printed the boolean and the length, never the value.

## 1. Run

- Attempt 1, 17:19:57, `python pine_offload.py --shards 3 --name gate` with the interpreter the Hermes
  session carries (`C:\Users\naran\AppData\Local\hermes\hermes-agent\venv\Scripts\python.exe`): all three
  shards `error` in 0.3 s, summary `PineConfigError: the pinesandbox SDK is not importable in this
  process (ModuleNotFoundError)`, recorded in `data/results/offload-gate-{0,1,2}.json`. Job
  `proc_62d62a5257f0`.
- Attempt 2, started 17:20:57 (shard times from the JSON), same command under
  `C:\Users\naran\AppData\Local\Python\bin\python.exe` (has `pinesandbox` 0.3.2), job
  `proc_86233d865513`: `zip bytes 39894207 files 177 shards 3`, `audio lift: 29 cue file(s) the ledger
  names travel by name`, `output/: shipping 34 tracked file(s), skipping 5179 by-product(s)`. Upload
  attempt 1 for gate-1 `ConnectionError`, carried by attempt 2. All three shards `status: completed`.
- Deselected on the far side: `tests/test_mix_check_v3.py::test_the_script_still_runs_on_a_slice`,
  `tests/test_project.py::test_generated_project_files_are_current`,
  `tests/test_project.py::test_project_graph_matches_disk` (each prints its reason).
- Tree zipped: HEAD `3aa2c303` 2026-11-11 17:14 (`t_cfc36757 CIT-U1 WARM`), 862 dirty files.
- Wall time per shard: gate-0 89.4 s, gate-1 173.9 s, gate-2 85.7 s.

## 2. Counts and trend

| shard | passed | failed | errors | skipped | deselected | file |
|---|---|---|---|---|---|---|
| gate-0 | 831 | 3 | 0 | 54 | 1 | `data/results/offload-gate-0.json` |
| gate-1 | 838 | 0 | 0 | 79 | 2 | `data/results/offload-gate-1.json` |
| gate-2 | 925 | 3 | 0 | 18 | 0 | `data/results/offload-gate-2.json` |
| total | 2594 | 6 | 0 | 151 | 3 | |

| when | passed | failed | errors | red rows |
|---|---|---|---|---|
| 2026-10-26 07:04 (baseline) | 1561 | 0 | 0 | 0 |
| 2026-10-30 18:27 (gate) | 2272 | 14 | 1 | 15 |
| 2026-11-01 02:25 (nightly) | 2292 | 4 | 0 | 4 |
| 2026-11-01 11:23 (gate) | 2270 | 37 | 0 | 37 |
| 2026-11-02 16:28 (gate) | 2556 | 18 | 0 | 18 |
| 2026-11-11 02:24 (nightly) | 1989 | 3 | 0 | 3 |
| 2026-11-11 17:20 (this gate) | 2594 | 6 | 0 | 6 |

Read the red-row column, not the passed column: the nightly collects a smaller set (1989 passed here
against 2594 in the gate, 177 entry files and 3,150 zip members), so the passed count measures
collection growth. Red rows went 18 (2026-11-02 gate) -> 3 (2026-11-11 nightly) -> 6 (this gate). All
three nightly rows are still red here; three `tests/test_check_readme.py` rows are new since the nightly
and since the 2026-11-02 gate, which was green on that file.

## 3. Classification of all 6 red rows

Local Windows run, real tree, after the gate the same evening:

    python -m pytest tests/test_check_readme.py tests/test_readme_badges.py tests/test_event_audio_map.py -q --tb=line
    -> 5 failed, 34 passed in 1.86 s

Five reds here are class (c); the one row green here and red on Pine is class (a).

### (c) real regression, 5 rows, one root cause, owner gamedev, fix card `t_f3399639`

| row | evidence |
|---|---|
| `tests/test_readme_badges.py::test_the_shipped_readme_carries_the_block_and_the_four_gates` | `assert None is not None` at `tests/test_readme_badges.py:196`; `tools/readme_badges.py:179` raised `AttributeError: 'NoneType' object has no attribute 'splitlines'` because `find_block()` returned None |
| `tests/test_readme_badges.py::test_every_shipped_badge_is_the_picture_the_block_claims` | same cause, same traceback |
| `tests/test_check_readme.py::test_the_real_readme_commands_all_resolve` | `AssertionError: the README tells a reader to run something, so the list cannot be empty`, `assert []` at `tests/test_check_readme.py:112`; the checker printed `check_readme: 7 path(s), 0 command(s), 0 pasted row(s)` |
| `tests/test_check_readme.py::test_the_exempt_run_output_is_printed_with_its_reason` | `assert 'EXEMPT   output/meta_art/title_backdrop/c1' in ...` at line 145, the checker output carried 0 pasted rows |
| `tests/test_check_readme.py::test_the_reference_meta_run_is_tracked_so_a_fresh_clone_shows_it` | `AssertionError: the README does not point a judge at the tracked reference run` at line 169, `'knowledge/meta_art_reference/title_backdrop_c1'` absent from the README body |

One cause for all five: `README.md` was rewritten and no longer carries the `<!-- README-BADGES:START -->`
/ `<!-- README-BADGES:END -->` block, the command table, the exempt example line, or the pointer to the
tracked reference run. Measured: `README.md` is 2,366 bytes over 58 lines and contains neither
`README-BADGES` marker (marker literals from `tools/readme_badges.py`, `START = "<!-- README-BADGES:START -->"`).
Origin: commit `a07d0c7f` 2026-11-03 15:58 "manager: README gate: every README is written by a Meta model
through tools/readme_meta.py and a test fails on a hand edit" - the only commit that touches `README.md`
since `b741089d` (2026-10-27) wrote the badge block. The committed README ends with
`<!-- readme-author: muse-spark-1.3 body-sha256: 6d4bfe4a... -->`, so the new gate replaced the page and
the older badge and check-readme tests now assert against a page that no longer has their sections.
That is a conflict between two gates in gamedev's tree, so it is a card, not an edit here.

#### Resolution, 2026-11-11 18:05, card `t_f3399639` (gamedev lane)

Both gates were kept and each was given the half of the page it can actually measure. The decision
was not "one wins": a badge may not be written by a writer, and a sentence may not be written by a
gate, so the page now has two owners and neither can edit the other's region.

- `tools/readme_meta.py` masks the region between `<!-- README-BADGES:START -->` and
  `<!-- README-BADGES:END -->` out of the body hash (`mask_generated()`, called from `body_hash()`)
  and never sends it to the model (`pull_generated()` / `restore_generated()` in `rewrite()`). So the
  stamp still means "the sentences are the model's and nobody edited them", and a badge is not part
  of that claim. Because the region is deleted and the blank lines collapsed before hashing, the page
  hashes to the same value with the block as without it, which is why the block came back without a
  model call and without inventing a stamp.
- `tools/readme_badges.py` now writes the whole measured section, not just the table: the section
  heading, the four gate rows and their commands, the exempt local run folder
  `output/meta_art/title_backdrop/c1` with its reason, and the tracked reference run
  `knowledge/meta_art_reference/title_backdrop_c1` with the `recorded_at` read out of that run's own
  `cached_response.json`. `--verify` compares the whole region by text, so a sentence inside it
  cannot go stale either, and the block was generated by `--write`, not typed.
- `tests/test_readme_meta.py` gained three rows for the new rule: a page carrying the block validates
  against the prose alone, an edit outside the block still breaks the stamp, and a rewrite hands every
  generated region back untouched.

Proof, real tree, 2026-11-11 18:04:

    .venv/Scripts/python.exe -m pytest tests/test_check_readme.py tests/test_readme_badges.py tests/test_readme_meta.py -q
    -> 61 passed in 1.98 s

    .venv/Scripts/python.exe tools/readme_badges.py --write
    -> PASS check_data, PASS check_cleanroom, PASS nes_audit_all, FAIL play_demo --check (the recorded take is absent on this disk), wrote 4 badge file(s) and the README block
    .venv/Scripts/python.exe tools/readme_badges.py --verify
    -> the README block and every badge match this run, exit 0

    .venv/Scripts/python.exe tools/check_readme.py
    -> 13 path(s): 12 exist, 0 missing, 1 exempt; every command resolves; 0 problem(s), PASS

The four rows in the table above are historical: they were red when this note was written and are
green now. The `play_demo --check` badge stays red, which is a fact about the tree and is left red on
purpose.

### (a) host-path dependency, 1 row, no card, stays on the Windows suite

| row | evidence |
|---|---|
| `tests/test_event_audio_map.py::TestThePlan::test_the_sample_log_plans_without_a_guess` | passes here (34 passed of the local run), red on Pine; reproduced in the extracted zip: `AssertionError: PP-06 resolved to no file: PP audio: music cue PP-06 streaming D:\AI Agent Automations\Shared\projects\primordial-paradox\output\PrimordialParadox\streams/percy_theme.ogg, instance 400010, priority 12, fade 30 steps`, `assert None` at `tests/test_event_audio_map.py:200` |

Cause, measured: the sample log line `knowledge/EVENT-LOG-SAMPLE-2026-11-01.txt` carries an absolute
`D:\...` path, and `knowledge/EVENT-LOG-AUDIO-MAP-2026-11-01.json` holds no `percy_theme` row (grep count
0), so `tools/event_audio_map.plan_log` returns `file: None` for cue PP-06 anywhere the `D:` path is not
the running machine. It resolves here only because that path exists on this disk. The zip cannot fix it:
no zip member can sit at a `D:\` absolute path. `assets/audio/percy_theme/` holds the `.mid` and `.mp3`
sources and `output/PrimordialParadox/streams/percy_theme.ogg` is a 587,914 byte generated copy that git
does not track. Origin: commit `5ecc77c7` 2026-11-02 15:38 "manager: music in every scene ... a three
member battle party", the last commit on `tools/event_audio_map.py`, after the cue map family landed in
`7e853893`. Recorded here as class (a); see the note at the end of section 4 for why no card was raised
for it in this run.

## 4. A zip fix was tried and reverted, with the measurement

The first reading of the row looked like the 2026-11-02 zip gap, so the same fix was tried: add
`output/PrimordialParadox/streams/percy_theme.ogg` to `SAFE_AUDIO` and let a `safe_audio` name past the
`OUTPUT_PREFIX` skip in `build_zip()` (`pine_offload.py` line 356). Verified without a second Pine pass
(token rule 4), holding the zip in memory instead:

- before: `zip bytes 39836584 members 3150`, `skipping 5179 by-product(s)`, no member for the percy theme;
  extracted tree, `pytest tests/test_event_audio_map.py::TestThePlan::test_the_sample_log_plans_without_a_guess`
  -> 1 failed, same `PP-06 resolved to no file` line.
- after: `zip bytes 40418167 members 3151`, `skipping 5178 by-product(s)`, member
  `projects/primordial-paradox/output/PrimordialParadox/streams/percy_theme.ogg` present;
  extracted tree, same node -> **1 failed, identical message**, because the log line names the `D:\`
  absolute path, not the repo relative one.
- Both edits were reverted; `pine/pine_offload.py` is byte-identical to the state it had before this run.

So the lift bought 581,583 bytes of upload and no green row, which is why it does not stay.

Card decision: the five README rows get one fix card. The event-audio row gets none, because it is not a
regression of any lane's code (it passed on 2026-11-02 and nothing has touched that test since
`7e853893` on 2026-11-02 14:38) and the report names the exact defect for whoever owns the sample log.

## 5. What is still red, plainly

Six rows. Five are one README rewrite by the manager lane on 2026-11-03 that conflicts with
`tests/test_check_readme.py` and `tests/test_readme_badges.py`. One is a sample event log that carries an
absolute Windows path and an audio map with no row for cue PP-06, which no zip can carry and which the
Windows suite does not notice.

Those five are fixed and green in the working tree as of 2026-11-11 18:04 (card `t_f3399639`; the
decision and the proof are in the resolution subsection of section 3). The sixth row is untouched.

## 6. Cost of this run

From `python D:\AI Agent Automations\Shared\projects\arananet\manager\guard\usage_ledger.py --day 2026-11-11`,
profile `testing`: fresh tokens 217,156 (input plus output), cache read tokens 3,205,248, 77 calls,
2 sessions. One full gate pass, one errored attempt that cost 0.3 s per shard, one local Windows pytest
pass over three files, one extracted-zip pass over one node, and one rebuilt-zip verification that was
reverted. No second full pass over the same files.
