# Reviewer brief for lane r3-combat. Repo is the cwd. READ ONLY except your report.

Rules: No em or en dashes anywhere. Never edit any game, data or test file. Write script files, no inline python -c or heredocs. Python is .venv\Scripts\python.exe. Report: knowledge\round2-2026-12-02\REPORT-r3-review-combat.md.

Job: adversarially review the r3-combat lane changes for R19 (chance drops) and R02 (trident pass on death). Read knowledge\round2-2026-12-02\REPORT-r3-combat.md, then the actual diff (git diff on data\enemies\all.json, data\schemas\enemies.schema.json, game\scripts\pp_battle_director\pp_battle_director.gml, tests\test_r3_combat.py). Check by running: tests\test_r3_combat.py, tools\check_data.py, tools\audit_gml_calls.py. Try to break it: does the drop roll use a seeded RNG that can crash when _battle.rng is missing? Is percy_dead set on any path other than the Percy kill (spare, other enemies)? Can Zander equip the trident before the flag through any other equip path (search pp_equip_set and the shop)? Does every drop id exist in data\items.json? Report each finding as CONFIRMED BUG, SUSPECT, or CLEAN with file and line and the command output that proves it. Do not fix anything.

End your report with: verdict per task (R19, R02), the exact checks you ran, the results.
