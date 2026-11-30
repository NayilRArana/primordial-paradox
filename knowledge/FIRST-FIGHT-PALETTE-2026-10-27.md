# FIRST-FIGHT palette, 2026-10-27: the deep blue was the recorder, not the art

Card t_f3b7c557 (BATTLE-DEMO-FIX). Every number below was measured on this PC on 2026-10-27 between 15:15 and
15:50, on the frames and art already in the repository, with no capture of the game running (the desktop
automation `codex.exe` was driving the keyboard, so `tools/idle_check.py` refused a window). The probe scripts
are `encode_probe.py`, `cell_probe.py`, `encoder_cost.py` and `where.py`, kept with this card's run.

## What finding 3 said, and what it actually is

`knowledge/FIRST-FIGHT-FINDING-2026-10-26.md` finding 3 reddened `video.game_picture_ok` because the battle
frames carry a deep blue `(6,5,108)` that is further than 12 from every entry in `data/palette.json` and
`data/nes_palette.json`, and concluded "the pixel is in the art drawn behind the command window", i.e. an art
defect for the palette lane.

It is not an art colour at all. It is two legal colours averaged by the video encoder:

    the arena's dim        spr_pp_dither, a ONE PIXEL checker of the ink role (11,11,15) over the field
    the field under it     bg_battle_deck_night.png, 2C02 entries #0000bc (0,0,188) and #0000fc (0,0,252)
    the average            about (6,5,101) and (6,5,133), which is the finding's (6,5,108)

`tools/capture_first_fight.py` wrote its recordings as `-pix_fmt yuv420p`, and 4:2:0 stores chroma at a quarter
of the luma resolution, so each ink/strip pair is averaged into a colour no palette file names. The game never
paints the deep blue. Measured off-palette values in a real dodge frame are `(0,0,86)`, `(0,0,88)`, `(0,0,90)`,
`(0,0,94)`, `(0,0,120)`, `(0,0,125)`: every one of them a point along the ink to blue line, none of them a colour
the draw calls ask for.

## The measurement

Frames built from the game's own art at the game's own colours (every pixel exactly on one of the two palette
files, i.e. 1.0000 on the source), then encoded the way the tool encodes, then read back the way the verifier
reads: a frame extracted from the mp4 with `capture_title.extract_frame`, scored with
`play_demo.palette_share(union, tolerance 12)`.

    frame                                     source   4:2:0 crf20   yuv444p crf20   yuv444p crf0
    deck strip, no dim                         1.0000      0.9478         0.9997         1.0000
    deck strip + the arena's one pixel dim     1.0000      0.8441         0.9997         1.0000
    southampton quay screen (exact 3x copy)    1.0000      0.9428         0.9994         1.0000

The real 2026-10-26 recording agrees with the model, which is why the model is the answer:

    sample at 123.25 s (dodge, dim up)         0.7879   against the model's 0.8441
    sample at  29.00 s (the quay walk)         0.8419   against the quay model's 0.9428, the rest of the gap
                                                         being motion at crf 20 and the missing `hazard` role
                                                         the log names once (`quay_night` does not declare it)
    every sample, encoded yuv444p              >= 0.9994 on all three models

Six exact 3x screen copies already on disk (`output/ship_self_1.png`, `output/ship_run_2.png`,
`output/drive/pp_drive_shot_{06,10}.png`, `output/title_world_scroll.png`,
`output/westminster_sample_frame_3x.png`) measure 0.9547 to 0.9999 under the old 4:2:0 setting and 0.9994 to
1.0000 under 4:4:4, so the encoder's cost is small on flat art and fatal on a one pixel dither.

## What changed (tools only, no GML, no art)

- `tools/capture_first_fight.py`: `FAITHFUL_PIX_FMT = "yuv444p"`, used by `start_recorder` and by the
  `play_demo.cut_and_scale` call, with the measurement above in the comment beside it. The report now carries
  `checks["video"]["pix_fmt"]` and prints it, so a 4:2:0 file can never be mistaken for this one.
- `tools/play_demo.py`: `cut_and_scale` takes `pix_fmt="yuv420p"` as an optional argument; every other caller
  keeps the old format. `video_stream` now also asks ffprobe for `pix_fmt`.
- No threshold moved: `VIDEO_PICTURE_MIN` is 0.90, `PALETTE_SNAP_TOLERANCE` is 12, `PALETTE_SNAP_MIN` is 0.90,
  `FIGHT_SPAN_MIN` 32, `FIGHT_INK_MIN` 20, `VICTORY_*` unchanged. Nothing in `data/`, `specs/` or the art moved.

## What is still open

The card's check is the live capture (`python tools/capture_first_fight.py` writing `ok: true` on all seven
checks). It cannot run while `codex.exe` and `codex-computer-use-swift.exe` are driving the desktop: the idle
gate refuses, correctly, because a window opened under them is covered mid take. The run was started with
`--idle-wait 1500` so it takes the launch the moment that automation exits and the host is quiet for 120 s.

Two things a reader of the finished capture should know:

1. The mp4 is now 4:4:4. VLC and ffmpeg play it; browsers and Windows Media Player will not. A 4:2:0 viewing
   copy for a judge is one command and does not touch the evidence file:
   `ffmpeg -i output/first_fight_capture.mp4 -pix_fmt yuv420p -crf 20 output/first_fight_capture_view.mp4`
2. A frame the game itself blends (the battle's hurt flash at alpha 0.5, the intro flash at 0.7, the app's
   scene fades) is off palette by construction and no encoder setting fixes it. It was off palette before this
   change too; a sample that lands on one of those two or three frames will still read below 0.90, and that is
   the art lane's question, not this card's.

## Second pass, 2026-10-27 16:0x: the same answer on a screen in MOTION, and why the live run still has not happened

The first pass's models were stills. The verifier's seven samples are frames of a moving screen, so the pan was
measured too: `output/southampton_sample_frame_3x.png` (768x720, exact-union 1.0000 on the two palette files)
shifted one pixel a frame into 60 frames, encoded with the capture's own settings (libx264, ultrafast, crf 20, 60
fps), a frame pulled out with `capture_title.extract_frame` at 0.3, 0.5 and 0.8 s, and scored with
`play_demo.palette_share(union, tolerance 12)`:

    southampton quay 3x, panned 1 px a frame    yuv420p 0.9413 / 0.9418 / 0.9408
                                                yuv444p 0.9978 / 0.9978 / 0.9978

So the gate's 0.90 has 0.0978 of headroom at 4:4:4 under motion, and the walk sample that read 0.8419 in the
2026-10-26 file is the same 4:2:0 loss the model names. The probe is `motion_probe.py`, kept with this card's run.

The live run is refused, not failed. `python tools/idle_check.py --json` answers, verbatim:

    {"allowed": false, "automations_running": ["codex-computer-use-swift.exe", "codex.exe"], "idle_seconds": 0.891}

and the gate's own line says a window opened now would be covered mid recording. `codex.exe` and
`codex-computer-use-swift.exe` were taking the keyboard every second of the 16:00 to 16:10 window, so no capture
could open. The tool was started with `--idle-wait 1500` and prints `P: idle gate waits: ... N s of 1500 s waited`;
it launches the take on its own the moment those two processes exit and the host then stays quiet for 180 s. No
`--force` was used, no threshold moved.

