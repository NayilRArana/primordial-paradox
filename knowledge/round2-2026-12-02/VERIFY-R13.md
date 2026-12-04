Verify report, round 13 (2026-12-04, orchestrator inline).

Every bug Nayil reported on 2026-12-03 and 2026-12-04, checked one by one.
PASS means seen in game this run or seen in an earlier guarded run whose
code has not changed since. NOT PLAYED means honestly not seen; the reason
and the next step are stated.

Item 8 and 9 closed this run by tools/play_r13_verify.py: guarded launch
(Policy show=False, sound=True, wait_s=600), saves backed up, restored,
sha256 identical before and after (43af6e5464ec, f988f82b6218,
c7abeb250a1f), no game process left, log build/play-r13-verify.log.

1. Morgan teleport after the bridge defeat (R8 orders, 12-03 06:31).
   PASS on recheck. data/scenes/all.json quay_morgan_spare and kill start
   at (23,30) beside the encounter, not (7,9). tests/test_r8_bridge.py
   pins the starts. r8a/r8a2 frames in R2 show the walk to the pier with
   Morgan gone. Kept from FINAL-REPORT-R8.md section 1.

2. Invisible wall at the bridge (R8 orders, 12-03 06:31).
   PASS on recheck. quay_rest_pier and the other save/flag triggers are
   touch true now, and the R8 run walked the bridge south on a pre-fix
   save (r8a frames). The remaining invisible-wall class was swept again
   in R12 (audit-r12-after.txt). Kept from R8 section 2 plus R12 sweep.

3. Dealer location (R8 orders).
   PASS on recheck. bloke_bins at (41,18) shows after morgan_resolved.
   R8 captured him beside the hero in brown cap and coat with the shop
   open (r8-dealer.png), and ANSWERS-r8.md carries the plain location.

4. Percy boss intro screen (R8 addendum).
   PASS on recheck plus this run. r13-battle-zander.png (captured this
   run, real in-game frame) shows the PERCY SKYE / Reincarnation of
   Poseidon card with both fighters whole under it and no box over either
   head: Zander blond with knife on the left, Percy ginger-bearded with
   trident and pistol on the right. V3 note from FINAL-REPORT-R11.md
   stands: feet sit just above the dashed bottom band, so ground contact
   reads as floating.

5. FROZEN HUD line over the battle background (visible findings, 12-03).
   PASS. The frame vis-r9-battle-fixed-0.png was judged this run by
   vision: status rows are inside the enemy plate with whole AFRAID and
   FROZEN labels and turn counts; no stray line over the background.
   ANSWERS.md now explains the frightened badge (99 capped to 9) and the
   terrified badge (1 turn, short label FROZEN), not a stuck state.

6. Empty battle bottom box, non-cohesive background, flat Zander
   silhouette in battle (visible findings, 12-03).
   PASS on the same frame. The bottom box shows READING while enemy text
   runs, the street background reads as one scene, and Zander's sprite is
   a detailed multi-colour figure (blond hair, blue tunic, scarf). The
   sheet behind this is the one reinstated and fitted in R13 (item 10).

7. Later play_visible sessions skipped by the driver's own synthetic keys
   (visible findings, 12-03).
   PASS. tests/test_play_visible_driver.py passes and the R9 driver log
   (REPORT-r9-driver.md) ran 3 sessions with exit 0 and no exit 4.

8. Sound in visible tests (12-03: kirin sounds and battle hit cue).
   PARTIAL. The r13 driver ran with sound on (PP_MUTE cleared, needle
   "muted" count 0) and fought the Percy encounter. The game log counts:
   music 6 lines, hit 3 lines, battle start 1, quay_percy_encounter 3.
   So music and a battle hit cue played for real in the log. Kirin sounds
   (kirin_gather, kirin_strike) still NOT PLAYED: no kirin enemy was
   fought in this run, count 0, and the driver cannot invent one.

9. Invisible wall in front of the top left blue house, Morgan old spot
   (Round 12 orders, 12-03 22:19).
   PASS with in-game evidence. Root cause: the pedestrian marker at
   (10,9) is hidden until percy_resolved, but pp_world_blocked treated
   every non-touch trigger as solid, so a hidden pedestrian blocked the
   path with nothing visible. Fix: pp_overworld_trigger_hidden mirrors
   the draw and fire gates and pp_world_blocked skips hidden triggers
   (game/scripts/pp_overworld/pp_overworld.gml). Auto audit of every map
   (audit-r12-after.txt) found no solid collision on floor art. In-game:
   r13-wall-before.png (hero at (8,9) area, percy flags cleared) and
   r13-wall-after.png show the hero walked right through the marker tile
   and partway across the plaza, where he then triggered a talk with an
   NPC further east ("You are talking to them."). No invisible stop at
   (10,9). tests/test_r12_invisible_wall_and_zander.py pins this.

10. Zander battle sprite reverted to an old terrible non Castlevania
    version and does not fit his textbox (Round 12 orders).
    PASS with a correction. Round 12 restored the c224e91 sheet
    (a77dcd50...), but the vision judge on contact-r12-zander-candidates.png
    showed that sheet is the flat monochrome silhouette itself. The only
    Castlevania style candidate is the R9 detailed sheet. R13 reinstates
    it and fits every frame inside x 1..23 of the 24x32 slot via
    tools/make_zander_battle_fit.py (new sha c54e364f...); the r9
    generator stays retired. Tests: tests/test_r12_invisible_wall_and_zander.py
    pins the new hash and the box fit; tests/test_r9_battle_hud.py pins
    blond, skin, blue tunic and scarf colours in the sheet. In-game: the
    intro frame r13-battle-zander.png and the battle frame
    r13-battle-zander2.png both show Zander as a detailed multi-colour
    figure (blond hair, light skin, blue outfit), not a silhouette.
    Caveat on the battle frame: it is a mid-transition shot (Percy holds
    the plate, bottom box momentarily empty before the next line), so
    the box-fit verdict rests on the sheet-fit tests, not on this frame.

To confirm in the next playtest window: kirin sounds (fight a kirin; no
kirin encounter was met in this run), and a straight walk in front of
the top left blue house on slot 2 as shipped (which has percy_killed).
