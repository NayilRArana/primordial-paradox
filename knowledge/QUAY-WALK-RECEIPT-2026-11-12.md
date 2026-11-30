# Quay walk and footstep receipt, 2026-11-12 (card t_a92c1007)

What was asked: fix the quay player controller so Right input leaves the idle gate and triggers the walk animation
and the footstep sample, and verify in the verify file that footstep cues occur during the quay and morgan route
steps. The judged night is `output/demo/nightly-2026-10-26.mp4` (2026-10-26), so the panel is stale; tonight's
`output/demo/nightly-2026-11-12.mp4` is byte identical to `output/demo/cut-180-2026-11-12.mp4`
(sha256 `cc890a75d0b391efb9782582135335bbeb673fc6f1be281ffb2e3fb1c38ad647`, 18,936,812 bytes), a recut of captures
and not a recorded play.

## 1. The controller was already right, and here is the path it takes

- `game/scripts/pp_input/pp_input.gml:276`: `pp_action("right")` adds to `walk_x`; `:187` publishes it as `pp_walk_x()`.
- `game/scripts/pp_overworld/pp_overworld.gml:230`: `pp_world_free_step` turns the pair into a unit vector at
  `PP_WALK_STEP_PX`, resolves it one axis at a time, and never asks for a fresh press. A held Right walks.
- `:310`: `step_px` accumulates the pixels actually walked and plays `footstep` every `PP_FOOTSTEP_PX` 16
  (`pp_config.gml:210`). `pp_audio.gml:690` writes `PP audio: footstep played, instance N`, which is the line
  `tools/play_demo.py` counts.

Measured: `python -m pytest -q tests/test_walk_input.py tests/test_move_hold.py tests/test_demo_shots.py` ->
66 passed before this card's edits, 69 after (the three new pins in section 4).

## 2. The freeze was a dead end, not a dead key

`data/demo/run_002.json` walked the arrival leg to tile (8,10) and confirmed there, on `quay_gate_checkpoint`. The
quay only story (commit `28d407a2`) deleted that trigger: `data/maps/all.json` carries tile (8,10) as floor and no
gate trigger at all, and `quay_gate_checkpoint` has zero hits in `data/scenes`, `data/dialogue` and `game/scripts`.
So the walk ran, the press found nothing, and the take stood still. That is the panel's three identical frames.

The build's route is title, crawl, quay, morgan, percy (`data/slice.json`), and Morgan stands on (6,9)
(`data/maps/all.json`, actor `morgan`, scene `quay_morgan_encounter`, the route's `morgan` step, `player` true).

Fix: the leg now walks to (7,9) and confirms facing him.

```
r011   down 69    69 of 69 steps moved,  8 cues
r011b  up 5        5 of 5 steps moved,   1 cue
r012   left 136  136 of 136 steps moved, 17 cues   end px (112.0, 144.0) tile (7,9)
       210 held steps, 210 moved, 0 blocked, 420 px walked, 26 footstep cues
r013b  confirm, facing left
```

The press reaches him on the build's own rule: feet box 115..124, `pp_world_reach_box` extends `PP_REACH` 14 px west
to 101..114, and Morgan's feet box on (6,9) is 99..108, so `pp_overworld_actor_ahead` finds him and
`pp_overworld.gml:1612` writes `PP dialogue: scene quay_morgan_encounter with morgan on southampton_town_quay 6,9`.

Negative control, so the new pins measure the fix and not themselves: with the old `left 128` restored, both pins fail
(`the leg ends at px (128.0, 144.0), not (112.0, 144.0)`, and the tile assertion), and they pass again at 136.

## 3. Footstep cues during the quay and morgan route steps

Two independent sources, both measured today.

Simulated on the shipped map with the shipped constants (`tools/walker_bot.py`, actors passed in): the quay leg is
26 cues over 420 px, as in section 2.

Recorded on the quay only build: `output/demo_2026-11-04/story_good.events.json` is the game's own log from the
2026-11-04 session, and it carries **70 footstep cues**, 3.64 s to 63.29 s.

| window | cues | what the log says |
| --- | --- | --- |
| 3.64 s to 8.85 s, the walk to Morgan | 27 | last line of the window is `PP dialogue: scene quay_morgan_encounter with morgan on southampton_town_quay 6,9` |
| 8.85 s to 54.42 s, Morgan's scene | 0 | `PP scene: branch to quay_morgan_spare on flag morgan_spared`, `PP scene: quay_morgan_spare end at tile 7,9` |
| 54.42 s on, the route's next step | 43 | `PP route: step percy (Percy at the bridge: talk or fight, then the credits) waits for the player on the map` |

That is the shape the card asked for: feet moving on the quay, silence while the scene owns the screen, feet moving
again on the next route step.

`tools/play_demo.py`'s S4 gate row named `PP scene: quay_gate_authority end at tile`, a scene with zero emitters, so
the beat could never be satisfied by any take. It now names `quay_bridge_wind`'s end line (`pp_scene.gml:632`), the
rewritten S4's own opening, and a new `S4 morgan talk` row names the walk's arrival line above.

Verify file: `output/demo/quay-walk-t_a92c1007_verify.json`.

## 4. Not proved, and why

No take exists to render, and this is a gate refusal and not a skip:

```
python tools/play_demo.py --script data/demo/run_002.json --out output/demo/quay-walk-2026-11-12.mp4
  -> no file written
python tools/idle_check.py --json
  -> {"allowed": false, "automations_running": ["codex.exe"], "idle_seconds": 7053.5}
```

`--force` is a human's (`knowledge/PLAY-DEMO-COVER-2026-10-26.md`). After the attempt `tasklist` showed no
`PrimordialParadox.exe` and no `ffmpeg`, so no window was left running.

The rows after `r013b` in `run_002.json` were authored for the retired gate pages and were not re-authored here. A
recorded take needs the recorder re-cut to the five step route, which the DEMO-SCRIPT rewrite already lists as an
open follow-up. Nothing in this receipt claims a judge saw a fresh walk; it claims the walk's rule, its distance, its
cues, and the press that now reaches Morgan.

## 5. Files

- `data/demo/run_002.json` and its mirror `game/datafiles/demo/run_002.json`: rows r012 and r012b, plus the notes on
  r013 and r013b.
- `tools/play_demo.py`: `BEAT_CUES` S4 gate row, and the new S4 morgan talk row.
- `tests/test_demo_shots.py`: section 4, three pins (leg end and the press, steps and cues, needles have emitters).
- `output/demo/quay-walk-t_a92c1007_verify.json`: the verify file.

Checks run: `python -m pytest -q` over the nine demo and walk modules -> 203 passed; `python tools/check_data.py` ->
all files pass; `python tools/play_demo.py --script data/demo/run_002.json --dry-run` -> exit 0, beats 1, 2, 3, 4, 5,
7, 18, 20, 22, 25, 26, 27, 28, 29; U+2012 to U+2015 scan on the five touched files -> 0 hits.
