# GATE-GREEN 2026-11-14b (second feed of the day, delta note)

Card `t_f7d3d294` (AUTO-GATE-GREEN, testing lane). Second feed of 2026-11-14, so this note prints only the rows
that changed since the first feed's artifact, as the card's token rule 6 requires. Previous artifact:
`knowledge\GATE-GREEN-2026-11-14.md` (card `t_127c9a74`, gate17b) plus its shard JSONs
`D:\AI Agent Automations\Shared\projects\arananet\pine\data\results\offload-gate17b-{0,1,2}.json`. Class rules come
from `knowledge\TEST-TRIAGE-PINE-2026-10-22.md`.

Check named before any work: the `status`, `summary` and passed/failed counts of
`offload-gate18b-{0,1,2}.json`, plus the `3 failed, 59 passed` line of the Windows offload-refused set run locally.
No SKIP and no errored row counted as a pass; gate18 is reported below as an environment error and not as a result.

## 1. The numbers

| run | shard 0 | shard 1 | shard 2 | Pine total | desktop |
|---|---|---|---|---|---|
| gate17b, 11-14 00:14 (first feed) | 860/0 | 941/0 | 901/0 | 2702 / 0 | 58 / 4 |
| gate18, 11-14 06:25 (wrong interpreter) | error | error | error | not measured | not run |
| gate18b, 11-14 06:35 (Python 3.14) | 860/0 | 941/0 | 901/0 | 2702 / 0 | 59 / 3 |

Trend: Pine is flat at 2702 passed 0 failed for the third consecutive gate (gate16b 2651/0, gate17b 2702/0,
gate18b 2702/0), which is the +51 collected rows gate17b brought in, held with nothing lost. Desktop moved from
4 red to 3 red, and the 3 are one new cause, not three old ones.

Verbatim from the shard files:

    offload-gate18b-0.json  "status": "completed"  "SUMMARY passed=860 failed=0 ... 42 skipped."
    offload-gate18b-1.json  "status": "completed"  "SUMMARY passed=941 failed=0 ... 53 skipped; 2 deselected."
    offload-gate18b-2.json  "status": "completed"  "SUMMARY passed=901 failed=0 ... 69 skipped."

Zip this run: 43,302,913 bytes over 185 files, 3 shards, 29 cue files lifted by name, 35 tracked `output/` files
shipped and 5,937 by-products skipped. The same three nodes were deselected on the far side as gate17b:
`tests/test_mix_check_v3.py::test_the_script_still_runs_on_a_slice`,
`tests/test_project.py::test_generated_project_files_are_current`,
`tests/test_project.py::test_project_graph_matches_disk`.

## 2. gate18 is an environment error, not a suite result

The first attempt of this feed (`--name gate18`, 06:25:11) wrote all three shard files and ran zero tests:

    "status": "error"
    "summary": "PineConfigError: the pinesandbox SDK is not importable in this process (ModuleNotFoundError)"

Cause, measured: `python` on PATH in this shell is `C:\Users\naran\AppData\Local\hermes\hermes-agent\venv\Scripts\python`,
which has no pinesandbox. The interpreter that carries the 0.3.2 wheel is `py -3.14`
(`C:\Users\naran\AppData\Local\Python\pythoncore-3.14-64\python.exe`); `py -3.14 pine_offload.py` ran the suite to
completion. This is operator side only, no lane's code and no zip change; it is recorded so the next feed does not
spend a run discovering it.

## 3. Rows that changed on the Windows set

Desktop, 06:29 local, the set Pine cannot carry:

    ./.venv/Scripts/python.exe -m pytest tests/test_build_inputs.py tests/test_test_inputs.py
    tests/test_window_ledger.py tests/test_sync_art.py tests/test_project.py
    "tests/test_mix_check_v3.py::test_the_script_still_runs_on_a_slice" -q --tb=line
    -> 3 failed, 59 passed in 36.48 s

Cleared, 1 row: `tests/test_project.py::test_the_ai_cache_is_kept_out_of_the_bundle` is green now. Cause of the
clear: commit `e3185928` (fix card `t_68f556a3`, gamedev) carried the three earlier stream takes, the two demo
JSONs and the ai_cache entry, so the other 3 of the 4 old red rows also stopped naming their old paths.

Red, 3 rows, one new cause: every one of them now names only `pp_04_fight_baroque_v10`:

    tests/test_build_inputs.py::test_the_committed_project_resolves_every_included_file
    tests/test_build_inputs.py::test_the_flag_absent_leaves_the_worktree_directions_alone
    tests/test_project.py::test_build_inputs_are_committed

From `./.venv/Scripts/python.exe tools/check_build_inputs.py`, exit 1, at 06:30 local:

    MISSING FROM COMMIT datafiles/streams/pp_04_fight_baroque_v10.ogg
    UNCOMMITTED SOURCE projects/primordial-paradox/assets/audio/pp_04_fight_baroque_v10/pp_04_fight_baroque_v10.ogg

Measured shape of the gap: the source folder `projects/primordial-paradox/assets/audio/pp_04_fight_baroque_v10/` is
untracked (7 files, 02:35 to 02:38 today, stream 365,424 bytes); the mirror
`projects/primordial-paradox/game/datafiles/streams/pp_04_fight_baroque_v10.ogg` exists at the same 365,424 bytes
but is ignored by `projects/primordial-paradox/.gitignore:5` (`game/datafiles/`), so the mirror is correctly not
committed; `projects/primordial-paradox/game/PrimordialParadox.yyp` is modified with `9 insertions(+)` carrying the
two references and is uncommitted; `git log --oneline -1 -- assets/audio/pp_04_fight_baroque_v10` returns nothing.

Provenance: musician card `t_9c3806a0` (AUTO-MUSIC-NEXT), named on line 2 of that folder's `NOTES.md`.

Class per `knowledge\TEST-TRIAGE-PINE-2026-10-22.md`: class c, uncommitted source, owner musician (lines 59 and 79
name the owner column as musician for this row family). Not windows only (it is git history, which the Pine zip
cannot answer, so it is refused by design rather than skipped) and not a zip gap (no `pine_offload.py INCLUDE`
change fixes it; the file it needs is a commit).

Fix card raised for the owner lane, nothing edited here: **`t_9ab08b4e`** (musician), carrying the two verbatim
check rows, the yyp and gitignore evidence, the producing card `t_9c3806a0`, the recipe precedent `e3185928`, and
four acceptance commands.

## 4. Classes counted, this feed

| class | rows |
|---|---|
| real, uncommitted source (class c), owner musician, card `t_9ab08b4e` | 3 |
| windows only (by design, runs locally, all green this feed) | 59 passed, 0 failed |
| zip gap needing a `pine_offload.py` INCLUDE change | 0 |
| environment error, operator side (wrong interpreter, gate18) | 1 run, not counted as a suite result |
| cleared since gate17b by `e3185928` | 1 |

No lane's code was edited by this card. No key file was opened; `PINE_SANDBOX_API_KEY` was read through
`os.environ` only and never printed.

## 5. Next feed

Read `offload-gate18b-{0,1,2}.json` and this note, run the suite once with `py -3.14 pine_offload.py --shards 3
--name gate19`, and print only the rows that moved. The expected move is `t_9ab08b4e` landing, which should take
the desktop set to 0 failed; if it is still red, the card is the row to chase and not the suite.
