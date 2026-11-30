# RECEIPT t_ae8aa4bb, 2026-11-01: Right walk and footsteps past the Town Quay gate

Card: "Restore Right walk and footsteps past Town Quay gate", lane gamedev, priority 93, from the judge panel of
2026-10-31 (card t_40d43220, muse-spark-1.3, weighted 26.5 of 100, demo row 2 of 100).

Reconciled with t_7baa8fb4 (blocked, testing, 90), which asked for the same input fix. Nothing was done twice.

## What was already true before this run

- The input routing fix is in HEAD: commit d2262948. `pp_overworld_step` leaves a field box on a held direction and
  falls through to the walk, so the press that closes the box is the press that walks and plays its footstep.
  `tests/test_walk_input.py` (9 checks) pins it and is green. So this card was not the input bug again.
- The 2026-10-30 pass found the second layer: the map lane's uncommitted `data/maps/all.json` moved morgan from
  (10,9) to (9,10), straight in front of the checkpoint at (8,10), and `pp_world_blocked` blocks on an actor's feet
  box. The committed walk stopped a tile short with nothing underfoot, so the 44.73 s confirm opened no box at all.
  Its repair (a detour over row 9) is in the working tree and is re-measured below.

## What this run changed

1. `data/demo/run_002.json`: `checks.required_footsteps` 1 -> **20**. The take the panel judged recorded
   `"footsteps": 0` and still passed the script's own floor of 1 in spirit, because a floor of one is a floor that a
   three second shuffle meets. The arrival leg alone plays 26, so 20 fails a take where the walk did not run.
2. `tests/test_demo_shots.py`: new `test_the_arrival_walk_moves_every_step_and_scrolls_the_field`, which steps the
   beat 20 legs one held step at a time and holds three things the arrival test never asked for:
   - every step moves the feet (a blocked or eaten step is the frozen frame the panel saw);
   - the leg scrolls the field at least three quarters of a `PP_FRAME_W` frame, mirrored from `pp_overworld`'s own
     camera clamp, so the take cannot show one picture for the whole walk;
   - the walk alone plays at least the script's `required_footsteps`, so that floor cannot be raised past the recipe
     and cannot be lowered under what the walk really plays.

## Measured, on the map as it stands (tools/walker_bot, the shipped free step)

    spawn tile (24,1) px (384,16); actors ((9,10))
    r011  down 69  -> px (384,154)  tile (24,10)   138 px
    r011b up   5   -> px (384,144)  tile (24,9)     10 px
    r012  left 128 -> px (128,144)  tile (8,9)     256 px
    r012b down 8   -> px (128,160)  tile (8,10)     16 px
    end px (128,160) tile (8,10) facing down
    pixels walked 420 over 210 held steps, 210 of 210 steps moved
    footstep cues 26 (one every PP_FOOTSTEP_PX 16 px)
    camera x 264 -> 8, scrolled 256 px = 1.00 frame width (PP_FRAME_W 256)
    gate trigger (8,10) kind scene
    from 0:43 (150 held steps in): x 232 -> 128, 120 px walked, 8 footstep cues, camera scroll 104 px

The walk runs 40.50 s to 44.63 s (69+5+128+8 held steps at 60 a second) and the confirm at 44.73 s fires
`quay_gate_checkpoint` underfoot. 1.63 s of walking, 120 px and 8 footstep cues fall after 0:43, and the field
scrolls 104 px in that window. S4's beat window is 0:39.03 to 1:19.03 (knowledge/DEMO-SCRIPT.md line 125).

## The test has teeth (negative controls, run today)

`control_probe.py` in this workspace calls the new test with the recipe and map swapped:

    A HEAD recipe (down 69, left 128, no detour)   RED: blocked at r012 step 113 on tile (10,10), seven steps short
    B HEAD recipe, actors removed                  GREEN: the actor's feet box is the cause, not the recipe's maths
    C working tree recipe                          GREEN
    D working tree recipe, HEAD map (morgan 10,9)  RED: blocked at r012 step 17 on tile (9,9)

So the recipe is only true beside the map lane's uncommitted map, and the test says so by name.

## Checks run

    python -m pytest -q tests/test_walk_input.py tests/test_demo_shots.py                       24 passed in 1.29s
    python -m pytest -q 9 files (walk_input, demo_shots, arrival_map, move_hold, play_demo,
                                 demo_bed, route_continuity, walk_ship_aboard, check_data)      157 passed in 34.44s
    python tools/check_data.py                                                               all files pass
    python tools/play_demo.py --script data/demo/run_002.json --dry-run   88 events, 180.0 s
        beat 20: 40.50 hold down, 41.83 hold up, 42.17 hold left, 44.50 hold down, 44.73 confirm

## What is NOT measured, and why: there is still no take

    python tools/play_demo.py --script data/demo/run_002.json --out output/demo/nightly-2026-11-01.mp4
      -> P: idle gate REFUSED: a desktop automation is running (codex-computer-use-swift.exe, codex.exe)
         EXIT=4, no file written
    python tools/idle_check.py --json
      -> {"allowed": false, "automations_running": ["codex-computer-use-swift.exe", "codex.exe"],
          "idle_seconds": 2824.8}
    tasklist: codex.exe PID 22132 (Console), codex-computer-use-swift.exe PID 26764 (Console)

The gate refuses on the presence of the automation, not on recency of input, and `--force` is not a worker's
(knowledge/PLAY-DEMO-COVER-2026-10-26.md line 84). Nothing was opened and no video exists for 2026-11-01, so the
frame-level claim of this card is unverified by rendering. Everything above is text and simulation.

## To finish, on a host with no desktop automation running

    cd "D:/AI Agent Automations/Shared/projects/primordial-paradox"
    python tools/play_demo.py --script data/demo/run_002.json --out output/demo/nightly-2026-11-01.mp4
    python tools/play_demo.py --script data/demo/run_002.json --check --video output/demo/nightly-2026-11-01.mp4

`judge_panel.newest_nightly` picks the newest `nightly-*.mp4` by mtime, so that file is what the next panel judges.
Leave `nightly-2026-10-26.mp4` alone: that date's take is what it is.

## Why the recipe is still not committed

HEAD's map carries morgan at (10,9) (verified: `git show HEAD:projects/primordial-paradox/data/maps/all.json`),
the working tree carries (9,10), and control D shows the new recipe reds against the HEAD map. `data/demo/run_002.json`
and `tests/test_demo_shots.py` are only true beside the map lane's uncommitted `data/maps/all.json`,
`data/dialogue/all.json` and `data/slice.json`. Whoever lands that map takes these two paths in the same commit.

hotspot: data/demo/run_002.json, in the index, true only beside three uncommitted data files owned by the map lane.
