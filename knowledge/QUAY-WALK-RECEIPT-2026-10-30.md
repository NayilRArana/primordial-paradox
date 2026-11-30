# RECEIPT t_ae8aa4bb: the Town Quay walk and the man the map moved into it (2026-10-30)

Card: "Restore Right walk and footsteps past Town Quay gate", lane gamedev, priority 93, from the
judge panel of 2026-10-31 (card t_40d43220, model muse-spark-1.3, weighted 26.5 of 100).

## What was already true before this run

- The input routing fix is in HEAD: commit d2262948 (ancestor of HEAD, checked with
  `git merge-base --is-ancestor d2262948 HEAD` -> YES). `pp_overworld_step` leaves a field box on a held
  direction and falls through to the walk, so the press that closes the box is the press that walks and
  plays its footstep. `pp_dialogue_leave` applies the entry's `sets` (spec 05).
- `tests/test_walk_input.py` (9 checks) pins it. Measured green every run below.

So this card was not the input bug again. It duplicated t_7baa8fb4 (blocked, testing) on that half.

## What was actually broken, measured from the data and the shipped step

`data/maps/all.json` in the working tree (map lane, uncommitted, 1021 changed lines) moved morgan from
(10,9) to (9,10), straight in front of the checkpoint at (8,10). The shipped walk blocks on an actor:
`pp_world_blocked` asks `pp_overworld_actor_at` for every tile the 10x6 feet box touches.

Simulated with `tools/walker_bot.py` (the shipped free step: 2 px a step, one axis at a time, actors
passed in), from the spawn (24,1), the committed recipe's holds (down 69, left 128):

    end px (158.0, 154.0), footprint tile (10, 10), facing left, 364 px walked, 22 footstep cues
    reach box (147,164)-(160,169): far (9,10) is morgan's own tile, ahead (9,10) same, underfoot (10,10)
    confirm target: none

The 44.73 s confirm therefore opens NOTHING: the gate scene never starts, `pp_route_scene_finished` is
never called for the gate step, and the route never hands to the office. Thirteen presses into a box
that never opens is the "field freezes" the panel saw, one layer below the input bug.

The judged artifact agrees. `output/demo/nightly-2026-10-26.mp4` (the take the panel saw) decoded to
4409 frames with `ffmpeg -map 0:v -f framemd5`: seconds 46 to 66 carry only 4 distinct pictures each
(a static field plus its blink), and 24.5 s between 42.9 and 67.4 holds 143 distinct pictures out of
1471 frames. Its verify file records `"footsteps": 0` and the failure "the game played no footstep cue,
so the Right presses did not reach the walk". It is a 73.5 s run_001 take, so the panel read the ship
room, not the quay; the freeze is real either way.

## The repair (working tree, not committed: see the commit gate below)

`data/demo/run_002.json`, beat 20:

- r011b 41.83 s, up 5 steps: py 154 -> 144, the whole feet box in row 9, one row above morgan.
- r012 42.17 s, left 128: along row 9 from px 384 to px 128; row 9 carries no trigger.
- r012b 44.50 s, down 8: py 144 -> 160, feet on the checkpoint tile (8,10), facing south.
- r013/r013b 44.73 s: unchanged press, now with the far tile (8,11) empty and quay_gate_checkpoint
  underfoot.

Measured with the same simulation:

    end px (128.0, 160.0), tile (8, 10), facing down, 420 px walked, 26 footstep cues
    reach box (131,176)-(140,189): far (8,11) none, ahead (8,11) none, underfoot (8,10)
    confirm target: ('scene', 'quay_gate_checkpoint')
    no actor's feet box touches the reach box

`play_demo --dry-run` prints `88 events, 180.0 s`, holds at 40.50, 41.83, 42.17, 44.50 s and the firing
confirm at 44.73 s (S4's window is 0:39.03 to 1:19.03).

## The test gap that hid it

`tests/test_demo_shots.py::test_the_arrival_walk_stops_on_the_gate_trigger...` called
`walker_bot.free_step` WITHOUT `actors`, so it "arrived" on a map where the shipped game stops a tile
short. Now it:

- passes the map's actors, so an actor in the path is simulated;
- asserts no actor's feet box touches the confirm's reach box, because `pp_overworld_step` asks
  `pp_overworld_actor_ahead` BEFORE any trigger;
- counts only `marker` triggers as entry-fired, because `pp_overworld_step` fires nothing else on a
  step (a `say` or `persona` trigger waits for a confirm).

Negative control: with the old recipe and the new test, red with
"the held walk from (24, 1) ends on (10, 10) and the checkpoint tile is (8, 10)".

## Checks run, and their results

    C:/Users/naran/AppData/Local/Python/bin/python.exe -m pytest -q tests/test_demo_shots.py tests/test_walk_input.py
      -> 23 passed in 1.41s        (the interpreter the commit gate uses)
    project .venv pytest, 10 demo/route/walk/map files -> 170 passed, 1 failed
      -> the one red is tests/test_play_demo.py importing PIL, and PIL is not installed in that venv;
         the same file is untouched by this card. No recipe or GML test red.
    tools/check_data.py -> "check_data: all files pass"
    tools/play_demo.py --script data/demo/run_002.json --dry-run -> "88 events, 180.0 s"

## What is NOT measured, and why

No take. Twice:

    tools/play_demo.py --script data/demo/run_002.json --out output/demo/nightly-2026-10-31.mp4
      -> exit 4, "idle gate REFUSED: a desktop automation is running
         (codex-computer-use-swift.exe, codex.exe) ... Stop it ... then run this again"
    tools/idle_check.py --json -> {"allowed": false, "idle_seconds": 9763.1,
         "automations_running": ["codex-computer-use-swift.exe", "codex.exe"]}

The idle tick says 9763 s (2 h 42 m) of no user input, so those processes are not typing right now,
but the gate refuses on presence by design and `--force` is not a worker's to use. Nothing was opened,
nothing was recorded, no video file exists for 2026-10-31.

## Why the recipe is not committed

`lane_commit.py --lane gamedev` ran the gate against a tree of HEAD plus the three paths. HEAD's map
still carries morgan at (10,9), so the new recipe and test are wrong there by construction: the gate
measured `4 failed, 10 passed` in tests/test_demo_shots.py and refused. The recipe is only true beside
the map lane's uncommitted `data/maps/all.json` (and `data/dialogue/all.json`, `data/slice.json`), so it
must land in the same commit as that map. The changes stay in the working tree, which is what a take
recorded from this checkout would play.

## To finish, on a host with no desktop automation running

    cd "D:/AI Agent Automations/Shared/projects/primordial-paradox"
    python tools/play_demo.py --script data/demo/run_002.json --out output/demo/nightly-2026-10-31.mp4
    python tools/play_demo.py --script data/demo/run_002.json --check --video output/demo/nightly-2026-10-31.mp4

Then land `data/demo/run_002.json` and `tests/test_demo_shots.py` in the same commit as the map lane's
`data/maps/all.json`, `data/dialogue/all.json` and `data/slice.json`.

If the map moves morgan again, the test reds on the stop tile or on the reach box, which is the point:
keep him off row 10 between column 9 and the gate, or teach the walk the new detour.
