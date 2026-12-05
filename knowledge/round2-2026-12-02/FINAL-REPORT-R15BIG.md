# Final report, round 2 run 2 (2026-12-04)

One open item from run 1, closed: R15-3b Percy battle sprite as the
large enemy. Everything else (R16, R17, vk crash, R15 overworld,
facing audit, transition) was DONE in run 1 and is not redone here.

## R15-3b Percy big enemy sprite: DONE

- Real new art via ART-JOBS edit job r15-percy-big-a, redrawn from
  the accepted boss stance Percy crop (percy_stance_crop.png).
  Source judged ACCEPT by Meta and Gemini (judge-r15-percy-big-a).
- Converted with tools/make_percy_big_r15.py reusing
  make_r3_art.build_battle_big and PERCY_BOSS_PALETTE, the method
  that wired morgan_navy_big and the boss stance. Sheet is 192x80,
  3 frames of 64x80, nes_check ok, 8 colours, sha256
  c0f026e1e18a6ae72f198696e7b03de7efafc7742178137f55ea3f0b4414d519
  in source, mirror and installed build.
- Wired sheet judged ACCEPT by Meta and Gemini
  (judge-r15-percy-big-wired). Contact: contact-r15-percy2.png
  (source and wired at 4x beside the in-game battle frame).
- Draw path needed no code change: pp_battle_draw_enemy_big draws
  the big sheet first, enemy id percy resolves to percy_big. The
  new test pins this path.
- PLAYED: tools/play_r15_big.py EXIT 0, saves restored identical,
  music 6, hit 9 in the log, no game process left. In the battle
  menu Percy is large and front facing, whole figure inside the
  frame, navy uniform, trident and flintlock visible. Caveat:
  in-game 1x dither washes the ginger beard pale; at 4x on the
  sheet it is clearly ginger.
- Small party sprite percy_battle.png untouched (24x32, strip
  ACCEPT in run 1). Zander and all other accepted art untouched.

## R15-2 facing: in-game proof added

Run 1 left in-game facing NOT PLAYED. tools/play_r15_face2.py
EXIT 0, saves restored identical, vision on r15-face2-2.png and
r15-face2-3.png: Zander and the other character face each other
(north/south, then east/west). The dialogue box itself is not
open in those frames, stated honestly. R15-2 is now DONE.

## Gates (real output)

- Targeted: 51 passed, 4 xfailed (test_r15_percy_big, final
  battle, r15 percy battle, battle room sprites).
- Full suite: 3376 passed, 3 failed, 49 skipped, 61 xfailed,
  9 xpassed in 861s (pytest-r15big.log). The 3 failures are the
  known baselines, each re-verified isolated this run.
- Pine r2-r15big-final: all 3 shards completed, EXIT=0, zip
  38,752,287 bytes, 245 files. Per-shard pass counts are not in
  the log, so no total is claimed.
- Audits: check_data all pass, check_assets_complete 0 missing,
  check_text_fit 2785 strings 0 offenders, audit_gml_calls 1035
  functions 0 problems, audit_xref 0 errors 9 warnings.
- Build: BUILD PASS via tools/integration_build.py, installed into
  output/PrimordialParadox, art hash verified in the build.

## Nodes used

- ART-JOBS driver (spawn.py art thread): 1 edit job, 2 judge jobs,
  all consumed, both judges ACCEPT on source and wired.
- Pine cloud: r2-r15big-final EXIT 0.
- Kaggle: not used, no GPU batch work needed. OpenCode quota
  exhausted, not tried. Gemini answered inside judge jobs.
- Spend: 3 Meta jobs this run, well under the 125 USD budget.

## What Nayil must do

- Push: this commit is local only in this repo. Nayil pushes and
  reads CI. This is the recorded external blocker for R28 CI.
- In game, fight Percy: he should now stand large in the battle
  screen with trident and flintlock, instead of the small 24x32.
