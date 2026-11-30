# GATE-GREEN 2026-11-15b (second feed of the day, delta only)

Card `t_a6840173` (AUTO-GATE-GREEN, testing lane). The first feed of 2026-11-15 was card `t_c40c111d` at
16:10 and wrote `knowledge\GATE-GREEN-2026-11-15.md`; its Pine result is `offload-gate19b-{0,1,2}.json`
under `arananet\pine\data\results` (started 16:03:32, one shard finished 16:09). The card says a second run in
the same day must read that JSON and report only the rows that changed since it, and token rule 4 says a second
full pass over the same files is a spec failure. So this feed does not re-run all 2704 rows.

Check named before any work started: (a) the gate19b shard JSON `status` and `SUMMARY` lines, read once each;
(b) which commits landed after the gate19b zip was built at 16:03 and therefore were never measured;
(c) a Pine run of only those changed rows plus the known red row; (d) the Windows offload-refused set, which
gate19b cannot measure because those rows need git history. No SKIP and no errored row is counted as a pass, and
the two failed transport attempts below are reported as attempts, not results.

## 1. What changed since gate19b

`git log --since="2026-11-15 15:45"` in `primordial-paradox` reads, newest first:

    7540e885 11-15 16:20 t_2c64890e: the idle gate asks whether codex.exe is DRIVING ...
    1eebb06d 11-15 16:08 t_04749694 musician: the demo cut gets the game's own cue under every shot ...
    ca84bd68 11-15 16:07 t_379273cc: the title card holds five seconds and names the game ...

HEAD at this run is `7540e885`. The gate19b zip was built at 16:03, so 1eebb06d and 7540e885 were not in it.
The rows those commits can move are `tests/test_demo_bed.py` (new `tools/demo_music_bed.py`, 422 lines) and
`tests/test_idle_gate_automation.py`, `tests/test_play_demo.py`, `tests/test_play_demo_audio.py`,
`tests/test_play_demo_cover.py` (`tools/idle_check.py` 62 lines changed, `tools/play_demo.py` 16 lines changed,
both in 7540e885).

## 2. Pine, changed rows only

Three attempts, all in the record:

| attempt | result | what it was |
|---|---|---|
| gate20delta | error, 0 tests ran | `PineConfigError: the pinesandbox SDK is not importable in this process`; PATH `python` is not the 3.14 interpreter that carries the wheel |
| gate21delta | exit 4, 0 tests ran | `--cmd` runs from the zip root, so `tests/test_scene_palettes.py` was not found; the archive holds it at `projects/primordial-paradox/tests` |
| gate21delta-b | completed | `1 failed, 36 passed, 41 skipped in 2.52s`, run after `cd projects/primordial-paradox` |

Verbatim from `offload-gate21delta-b-0.json` (84.6 s wall, one upload retry after a ConnectionError, carried by
attempt 2):

    tests/test_scene_palettes.py::test_the_check_reports_its_numbers_so_a_reviewer_can_read_them
    1 failed, 36 passed, 41 skipped in 2.52s
    EXIT=1

So every row the two new commits can move is green, and the only red row is the one the first feed already
found. The 41 skips are unchanged skips in the play_demo rows, not new ones. The failure text is the same stale
report assertion, `Differing items: {'title_sprites': ...}`.

## 3. The one Pine red row is still open, not new

`tests/test_scene_palettes.py::test_the_check_reports_its_numbers_so_a_reviewer_can_read_them` is still the only
red Pine row. Measured today: `output/scene_palettes.json` still has no working-tree diff
(`git diff --stat -- output/scene_palettes.json` is empty) and its last commit is
`c38f41e2 10-27 07:08 ART-B-OPENING (t_3a2d0514)`. Fix card `t_acd020d0` (gamedev) is in flight and was still
`running` at 16:44 with the heartbeat "clean HEAD worktree check out in progress; then regenerate report and
bisect culprit commit by measurement". No new card is raised for it, and no other lane's code was edited here.

## 4. Windows offload-refused set (not measured by gate19b at all)

Run locally, 4 files plus `tests/test_project.py` to match the 11-14b file set (38 collected in the first four,
23 in `test_project.py`, 61 rows total):

    py -3.14 -m pytest tests/test_build_inputs.py tests/test_test_inputs.py tests/test_window_ledger.py tests/test_sync_art.py -q --tb=line
    -> 2 failed, 36 passed in 14.42s
    py -3.14 -m pytest tests/test_project.py -q --tb=line
    -> 2 failed, 21 passed in 11.20s

Total this feed: 4 failed, 57 passed, 0 skipped, 61 rows. The 11-14b baseline for the same set was
`3 failed, 59 passed` over 62 rows (that feed's flake on line 10 of `GATE-GREEN-2026-11-14b.md`); the one-row
collection difference is not explained by anything measured here.

The 4 red rows, with the class each falls in:

| row | cause measured | owner / card |
|---|---|---|
| `tests/test_build_inputs.py::test_the_committed_project_resolves_every_included_file` | three takes on disk in no commit: `pp_boarding_v4.ogg`, `pp_drive_v5_master.ogg`, `pp_drive_v7.ogg` | class c, musician, `t_7a331927` |
| `tests/test_build_inputs.py::test_the_flag_absent_leaves_the_worktree_directions_alone` | same three takes (flagless check measures the real tree) | class c, musician, `t_7a331927` |
| `tests/test_project.py::test_build_inputs_are_committed` | same three takes | class c, musician, `t_7a331927` |
| `tests/test_project.py::test_the_ai_cache_is_kept_out_of_the_bundle` | `data/ai_cache/ea57fc54....json`, 9,200 bytes, 2026-11-14 21:05, `??` in git | class c, gamedev, `t_b82f8985` |

Evidence, verbatim from the first row's captured stdout:

    MISSING FROM COMMIT datafiles/streams/pp_boarding_v4.ogg
    MISSING FROM COMMIT datafiles/streams/pp_drive_v5_master.ogg
    MISSING FROM COMMIT datafiles/streams/pp_drive_v7.ogg
    UNCOMMITTED SOURCE projects/primordial-paradox/assets/audio/pp_boarding_v4/pp_boarding_v4.ogg

All three asset folders read `??` in `git status --porcelain` and none is ignored (`.gitignore:88` carries
`!projects/primordial-paradox/assets/audio/*/*.ogg`). Their `NOTES.md` name the producing cards: v4 boarding by
`t_ec3c4d32` (2026-11-15 16:27), `pp_drive_v5_master` by `t_71c5dea2` (2026-11-14 11:09), `pp_drive_v7` by
`t_16784440` (2026-11-14 19:20). `game/PrimordialParadox.yyp` is also modified, 27 insertions, uncommitted.

## 5. Trend

| run | Pine | Windows offload-refused | note |
|---|---|---|---|
| gate18b, 11-14 06:35 | 2702 / 0 | 59 passed, 3 failed | baroque_v10 commit gap |
| gate19b, 11-15 16:09 (first feed) | 2704 / 1 | not run that feed | palette report stale |
| gate21delta-b, 11-15 16:34 (this feed) | changed rows only: 36 / 1 | 57 passed, 4 failed | commit gap class back with three new takes, plus one ai_cache entry |

Pine is unchanged at one red row and it is the same row; the movement today is on the Windows side, where the
commit-gap class went from 3 red (fixed by 29c2a4dc) to 4 red with a new cause. That class is now the dominant
red source in the suite: every one of the 4 Windows rows and 0 of the Pine rows.

## 6. Classes counted, this feed

| class | rows |
|---|---|
| real, uncommitted source or data (class c), cards `t_7a331927` and `t_b82f8985` | 4 Windows rows |
| real, stale committed report (class c), card `t_acd020d0`, open | 1 Pine row, unchanged |
| zip gap needing a `pine_offload.py` INCLUDE change | 0 |
| windows only by design, all green | the rest of the 61 rows, 57 passed |
| environment error, operator side (gate20delta interpreter, gate21delta paths) | 2 attempts, 0 tests, not counted |

## 7. Not run, by design

The full 3 shard suite was not re-run: token rule 4 and the twice-a-day rule in this card forbid a second full
pass in the same day. The current full-suite number for 2026-11-15 therefore remains gate19b's
`859/1 + 943/0 + 902/0 = 2704 passed, 1 failed`, with the delta above showing no new Pine reds since.

## 8. Cost

`py -3.14 manager/guard/usage_ledger.py --day 2026-11-15`, testing row, at 16:45: fresh (input plus output)
352,048 and cache read 4,961,024 over 104 calls and 4 sessions. That is the lane's day total, which also carries
the AUTO-PINE-CHECKS session `t_fc86a503` at 16:22, so the share of this card alone is smaller: day total minus
the first feed's reported 67,861 fresh and 687,104 cache read.

No key or login file was opened; `PINE_SANDBOX_API_KEY` is read by `pine_client` through `os.environ` and never
printed. No lane's code was edited by this card.
