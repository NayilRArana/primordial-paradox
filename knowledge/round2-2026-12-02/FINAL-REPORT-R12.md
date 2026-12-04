Round 12 and Round 13 final report (2026-12-04, orchestrator inline)

Orders: BRIEF Round 12 (Nayil 2026-12-03 22:19: invisible wall in front of the
top left blue house; restore the good Castlevania Zander battle sprite so he
fits his box), Round 13 (do Round 12 completely and commit the same work into
this repo too, no push), Verify (guarded in-game verification, VERIFY-R13.md),
and the Disk rule basetemp rule.

1. Invisible wall, top left blue house: DONE.
   Root cause is not map collision. The pedestrian marker at quay (10,9),
   walk_soton_student, is hidden until percy_resolved through
   pp_overworld_marker_hidden, but pp_world_blocked treated every non-touch
   trigger as solid without that gate, so before Percy was resolved the
   walker hit an invisible solid tile in front of that house. Fix in
   game/scripts/pp_overworld/pp_overworld.gml: pp_overworld_trigger_hidden
   mirrors the draw and fire gates (marker hidden, calm, condition with a
   leading !, once seen), and pp_world_blocked skips hidden triggers. Auto
   audit of every map (knowledge/round2-2026-12-02/audit_r12_collision.py,
   audit-r12-after.txt): no solid collision on floor art on any map; ghost
   walkable wall/prop tiles at quay (39-42,26) are crane jib/hook ABOVE
   plane tiles with ground under, intended. Same hidden-trigger class fixed
   at ship_cabin (7,2) percy_rematch and (7,3) percy_lore_stop condition
   gates, quay_rats after kill, and any calm/condition/once trigger.
   tests/test_r12_invisible_wall_and_zander.py (wall tests) plus
   tests/test_quay_collision.py and test_quay_flow.py all pass. In-game
   walk frames: r13-wall-before/after/after2.png (see VERIFY-R13.md item 9).

2. Zander battle sprite: DONE with a correction to Round 12.
   Nayil asked for the Castlevania style sheet he had back, and to fit the
   box. Round 12 in the tracker restored the HEAD c224e91 sheet
   (a77dcd50...), but the vision judge on contact-r12-zander-candidates.png
   shows that sheet is the flat monochrome silhouette, exactly the sprite
   Nayil called terrible. The only Castlevania style candidate is the R9
   detailed sheet (blond hair, blue tunic, scarf, skin). tools/make_zander_battle_fit.py
   reinstates it from zander_r9_retired.png and fits every frame inside
   x 1..23 of the 24x32 slot (new sha c54e364f...); the r9 generator stays
   retired (tools/make_zander_battle_r9.py.retired). Pins now in
   tests/test_r12_invisible_wall_and_zander.py (hash, box fit, generator
   retired) and tests/test_r9_battle_hud.py (blond, skin, blue tunic,
   scarf colours). In-game capture: r13-battle-zander.png.

3. R11 commit repo question: the R11 commits 72771e7b and 80442d20 live in
   the Shared monorepo at D:/AI Agent Automations/Shared, not in this
   nested repo, whose HEAD was c224e91. This round commits the same work
   into this repo with explicit paths. Commit hash: 0f842db, 103 paths,
   no push.

4. Gates:
   Full local suite (disk rule: -p no:cacheprovider, basetemp
   D:/Temp/pp-tmp/bt-r13, deleted after; D: 55 GB free): 3 failed,
   3349 passed, 49 skipped, 64 xfailed, 6 xpassed in 731 s. The 3 failures
   are the known baselines, re-verified isolated this run: counterpoint 1
   passed, meta_client 1 passed with PP_META_REASONING unset, osm 1 passed
   under the system python.
   Audits: check_data all pass, check_assets_complete 0 missing,
   check_text_fit 2785/0, audit_gml_calls 1029/0, audit_xref 0 errors
   9 warnings. Pine: r2-r13-final, zip 38,513,971 bytes, all 3 shards
   completed exit 0, totals 1065 plus 1163 plus 892 = 3120 passed,
   0 failed (knowledge/round2-2026-12-02/pine-r13.log,
   ../arananet/pine/data/results/offload-r2-r13-final-0..2.json). Two
   shard uploads hit ConnectionError once and carried on attempt 2.
   Build: BUILD PASS via tools/integration_build.py, installed into
   output/PrimordialParadox, PrimordialParadox.win fresh 2026-12-04
   02:25, compile only, nothing launched by the build.
   qa_gate full stage was not rerun: it is the full pytest again and is
   covered by the full suite above plus the clean gate below, stated
   honestly here.

5. Verify: see VERIFY-R13.md. 10 items: 9 PASS, 1 PARTIAL (item 8 sound:
   music and hit cues proven in the game log, kirin sounds NOT PLAYED
   because no kirin was fought).

6. Nodes: full local suite and audits above; Pine r2-r13-final totals
   above. Gemini, OpenCode and Kaggle carried from R9 (key missing,
   quota exhausted, no GPU work needed). No Meta image or judge jobs,
   spend stays under the BUDGET.txt estimate.

What Nayil must do: push the local commit and read CI; look at the Percy
intro feet grounding caveat from FINAL-REPORT-R11.md; play the bridge
after Morgan on a save made before the fix; stop on the top left blue
house path before and after Percy; watch Zander in battle for the restored
sheet and the box fit.
