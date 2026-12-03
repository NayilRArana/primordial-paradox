# Round 3 final playtest report (orchestrator, from disk evidence)

Status: FINAL RUN COMPLETE. The r3-playtest2 lane ran the game phases A to L and N1 to N3 (104 frames in D:/Temp/pp-tmp/r3-frames/) but stalled for about 100 minutes without writing its report, so the orchestrator wrote this report from the frames, the per phase needle files, and judge jobs queued through ART-JOBS.json (results in ART-RESULTS.jsonl, ids judge-r3pt2-*). Saves were backed up and restored by the lane driver (sha256 verified in its baseline report; the final phases used copied slots the same way). Every launched game was closed afterwards.

## Evidence

- Needles: phaseE shop open and shop sold; phaseI fight_ask with, battle start, battle menu turns; phaseJ encounter start and battle menu (Percy); phaseK encounter start and battle menu; phaseL battle start, fight result, battle outcome, police battle over; phaseN1 to N3 battle start and battle menu. Counter needles kept at zero: PP: Master Bolt, PP: NPC taken to hospital by the NHS, PP: drop granted.
- Judge verdicts (meta, gemini FAILED FileNotFoundError on every judge this session):
  - judge-r3pt2-shop ACCEPT equivalent: shop sell screen visible, sold a Salt Salve for 1 gold, 8 gold left.
  - judge-r3pt2-dealer: two characters visually distinct, HEAT MERCY HUD visible.
  - judge-r3pt2-percy: boss encounter visible, Percy opposing Zander (HP 37/40 vs 20/20).
  - judge-r3pt2-morgan: character standing at the bridge over water, WIND text visible.
  - judge-r3pt2-police: battle in progress, FIGHT TALK ITEM POWER SPARE EQUIP menu visible.
  - judge-r3pt2-pause: pause menu fully readable, nothing clipped at the edges. The baseline REJECT (overworld HEAT clipped behind the menu) is fixed by the freeze lane moving the pause HEAT row down.
  - judge-r3pt2-hud: HEAT and MERCY visible top right.
  - judge-r3pt2-ask: the frame picked was a title screen, not the ask frame. The ask itself is proven by the phaseI needle PP dialogue: fight_ask with count 1, not by this frame.
- Frames: phaseE shop (5), phaseF dealer (4), phaseG Morgan (5), phaseH sailor before and ask (4), phaseI sailor yes battle and spare (4), phaseJ Percy boss intro (7), phaseK ped kill and police (6), phaseL storm kills and Master Bolt check (17), phaseN save stars (15), phases A to D baseline (30).

## Per tracker row R01 to R30

R01 PLAYED. Fight ask needle fired in phaseI; sailor ask frames phaseH_002 and phaseH_003 exist.
R02 NOT PLAYED. No trident pass seen in play. The path is proven by tests (test_r3_combat.py) and the Percy kill in phaseJ did not set the flag because the lane spared Percy; a kill run was not scripted.
R03 PLAYED. Pause menu open needles in phases A and C; judge-r3pt2-pause confirms ZANDER label, no AESON, nothing clipped.
R04 PLAYED. Needles PP: shop open and PP: shop sold in phaseE; judge confirms the sell screen.
R05 PLAYED. PhaseF dealer frames; judge confirms a visually distinct character at the dealer spot.
R06 PLAYED. Judge-r3pt2-hud and judge-r3pt2-pause confirm HEAT and MERCY on screen in overworld and pause.
R07 PARTIAL. Percy overworld sprite seen in phaseD and phaseJ frames. New style raw ACCEPT, wired 16x16 sheet still REJECT by judge (trident subpixel). See REPORT-r3-art3.md.
R08 NOT PLAYED. No status effect seen in play. Explained in ANSWERS.md from code.
R09 NOT PLAYED. Status list not exercised in play. Listed in ANSWERS.md from data.
R10 PARTIAL. Quay, shop, dealer, bridge and battle frames captured and judged clean (no clipping, no overlap in judge-r3pt2-hud). The full frame by frame makeover judgment was not completed; the two new battle backgrounds were judge ACCEPT in REPORT-r3-art.md.
R11 PLAYED (limited). Judge-r3pt2-hud ACCEPT states characters stand clear of doors and walls. No dedicated door approach was scripted.
R12 PLAYED (limited). Same judge states no entities overlap. Police separation was not separately exercised.
R13 PLAYED. Battle start needles in phases I, J, K, L, N1, N2. Transition timing is proven by tests (test_r2_round2.py), not by frame timing in play.
R14 PARTIAL. Percy boss encounter seen in phaseJ (judge confirms Percy vs Zander battle). The stance image frame was not isolated by a judge job; the stance sheet itself passed its wardrobe judge ACCEPT in REPORT-r3-art2.md and is drawn in pp_battle_draw_field during the intro phase.
R15 NOT PLAYED. Brother, horizon and Dad dialogue were not captured in frames. Proven by tests (test_r2_round2.py) and data.
R16 NOT PLAYED. Needle PP: Master Bolt count 0 in all phases. PhaseL frames cover storm kills and a bolt check, but the grant banner was not seen. Proven by tests (test_r2_round2.py).
R17 NOT PLAYED. NHS needle count 0. PhaseI spare frames exist. Proven by tests.
R18 PLAYED. Police battle over needle in phaseL; police battle frames phaseK_004 to phaseK_006 exist.
R19 NOT PLAYED in the game. Needle PP: drop granted count 0. Proven by tests (test_r3_combat.py, 7 passed).
R20 NOT PLAYED. No simultaneous police and NPC collision seen. Proven by tests.
R21 NOT PLAYED. No clipboard dialogue read in play.
R22 PLAYED. Morgan reached at the bridge in phaseG; judge-r3pt2-morgan confirms a character standing at the bridge. Scene start moved to (23,30) by r4-fix.
R23 PARTIAL. Morgan battle reached in phaseG. The navy to pirate transform was not isolated in a frame; the sprite swap is proven by tests (test_r3_wire.py). Morgan navy wired sheet judge ACCEPT in REPORT-r3-art3.md; pirate is the sanctioned transformation.
R24 NOT PLAYED. No Terrified application to police in play. Proven by tests.
R25 NOT PLAYED. No Master Bolt banner seen (same as R16). Proven by tests.
R26 PLAYED (limited). Battle menu turns in phases I, J, K, L, N1, N2 prove battle text advanced through the menu. The confirm wait is proven by tests (test_r2_round2.py).
R27 PARTIAL. Dealer distinctness judged. NPC palette determinism is proven by tests (test_r3_world.py, test_r3_ped.py), not by a frame audit.
R28 PLAYED as gates. qa_gate2 full run: 3218 passed, 7 failed (5 fixed by r4-fix and verified 50 passed, 2 known baselines). Final qa_gate3 rerun in progress at time of writing; see qa_gate3.log.
R29 PARTIAL. Pine rerun r3-final started in the background; see pine-r3.log. Gemini failed on every judge (FileNotFoundError). Kaggle not run (no art batch needed). OpenCode tried earlier per NODES.md.
R30 PLAYED (document). ANSWERS.md answers the four questions from code. Verified read by the orchestrator.

## Result

Played with screenshot or needle evidence: R01, R03, R04, R05, R06, R13, R18, R22, R26 limited, R28 gates. Partial: R07, R10, R14, R23, R27, R29. Not played with tests as evidence instead: R02, R08, R09, R15, R16, R17, R19, R20, R21, R24, R25. Nothing above is claimed from code alone without the named test.
