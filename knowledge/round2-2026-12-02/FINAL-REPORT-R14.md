Round 14 final report (2026-12-04, orchestrator inline)

Orders: BRIEF Round 14 (coordinator, 2026-12-04): R12 restored the WRONG
Zander. Nayil complained while playing build 22:19, which already
contained the R9 blond sheet. So the R9 sheet is the old terrible non
Castlevania version. His accepted Castlevania sheet is the
art/make_cv_sprites_v9.py sheet as committed at c224e91. Do not let a
vision judge override this.

1. Restore CVv9 Zander battle sheet: DONE.
   git show c224e91:game/sprites_src/chars/zander_battle.png into
   game/sprites_src/chars/zander_battle.png, sha256 a77dcd50b0004983b5fcc416d7de2bddd5dbae9dbc93dd19c91a8c2e91994d3c.
   Build copies updated through tools/sync_data.py, tools/sync_art.py
   and tools/integration_build.py: game/datafiles/art/zander_battle.png
   and output/PrimordialParadox/art/zander_battle.png both carry the
   same hash.
   Retired generators: tools/make_zander_battle_r9.py.retired (R12) and
   tools/make_zander_battle_fit.py.retired (R14, header RETIRED R14).
   No generator can overwrite the sheet again.
   Test pins updated: tests/test_r12_invisible_wall_and_zander.py
   (hash a77dcd50...), tests/test_r9_battle_hud.py (CVv9 3 blues:
   (0,64,88), (60,188,252), (164,228,252)).

2. Fit: Zander must sit wholly inside his party box in every frame,
   phase and party size; test the drawn rectangle, not just the sheet.
   DONE.
   Root cause: the party panel in data/ui_layouts.json battle_b was
   y 136 h 4 (136 to 168), while sprites draw at party_y 120, 32 tall
   (120 to 152), so they stood on top of the panel with heads above
   it. First move to y 120 h 6 still drew heads over the panel top
   border tile. Final geometry: panel y 112 h 7 (112 to 168,
   interior 120 to 160), sprite at 120 to 152 inside the interior,
   name at 152 to 160 inside, HP/WILL text and bars inside.
   New test: test_party_drawn_rect_sits_wholly_inside_the_panel_box_r14
   in tests/test_r12_invisible_wall_and_zander.py, which checks the
   drawn rect (party_x + i * party_step, party_y, 24, 32) for every
   slot against the panel interior, plus name, HP and WILL bounds.
   In game: r14-panel-crop.png vision PASS, Zander wholly inside the
   black panel, head below the top border, name ZANDER readable.
   HP and WILL: r14-battle-zander2.png vision: top box HP 20/20 and
   WILL 3/3 perfectly clear, panel HP 20/20 and WILL 3/3 decipherable
   with green and blue bars. Dodge phase: HP/WILL are drawn by
   pp_battle_draw_hud_field on its own ink-backed strip (y 8 to 35)
   after the arena, pinned by tests/test_battle_hud.py; no separate
   dodge frame was captured this run, stated honestly.

3. Percy intro feet: DONE.
   Boss stance (boss_stance_r3, 256x112) was drawn at y 88, ending
   exactly on the ground band at y 200, where black shoes on a black
   band read as floating. Now drawn at y 92 (shadow at 94), so feet
   overlap the ground band top edge. Test pin updated in
   tests/test_r9_boss_intro.py.
   In game: r14-zander.png (boss stance frame) vision PASS: feet
   resting on the top edge of the black ground band, both figures
   whole.

4. Other changes: none. The invisible wall fix, dealer, bridge and
   sound work from R12/R13 are untouched.

Gates:
   Targeted: tests/test_r12_invisible_wall_and_zander.py,
   test_r9_battle_hud.py, test_r9_boss_intro.py, test_battle_draw.py,
   test_battle_hud.py: 75 passed, 1 xfailed.
   Audits: check_data all pass, check_assets_complete 0 missing,
   check_text_fit 2785 strings 0 offenders, audit_gml_calls 1029
   functions 0 problems, audit_xref 0 errors 9 warnings.
   Full local suite: 4 failed, 3350 passed, 49 skipped, 61 xfailed,
   9 xpassed in 800.62 s (disk rule: -p no:cacheprovider, basetemp
   D:/Temp/pp-tmp/bt-r14, deleted after; D: 56 GB free after cleanup).
   The 4 failures: the 3 known baselines, re-verified isolated this
   run (counterpoint 1 passed, meta_client 1 passed with
   PP_META_REASONING unset, osm 1 passed under the system python),
   plus tests/test_r3_wire.py::test_stance_image_drawn_in_intro_file,
   which pinned the old stance y 88. That pin is updated to y 92 in
   this round and passes isolated (2 passed with the counterpoint).
   Pine: r2-r14-final, zip 38,527,466 bytes, all 3 shards completed
   exit 0, totals 1065 plus 1163 plus 894 = 3122 passed, 0 failed
   (knowledge/round2-2026-12-02/pine-r14.log).
   Build: BUILD PASS via tools/integration_build.py, installed into
   output/PrimordialParadox, art and ui_layouts hashes verified.
   Guided playtest: tools/play_r14_verify.py, guarded launch
   (Policy show=False, sound=True, wait_s=600), saves backed up and
   restored, sha256 identical before and after
   (43af6e5464ec, f988f82b6218, c7abeb250a1f), no game process left,
   game log: music 6, hit 3, battle 1, quay_percy_encounter 3, muted 0.

Nodes: Pine r2-r14-final 3122 passed 0 failed. Gemini key missing carried from R9, OpenCode
quota exhausted carried, Kaggle no GPU work. No Meta image or judge
jobs, vision by orchestrator in session. Spend stays under
BUDGET.txt.

What Nayil must do: push the local commit and read CI; look at
r14-zander.png (boss stance feet), r14-panel-crop.png and
r14-battle-zander2.png (Zander in his box, HP/WILL); a kirin sound
is still NOT PLAYED (no kirin fought, carried from VERIFY-R13).
