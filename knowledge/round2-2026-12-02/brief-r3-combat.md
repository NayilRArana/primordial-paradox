# Lane r3-combat brief. Repo is the cwd. Work only there.

Rules: No em or en dashes anywhere in code, data, comments or reports. Never reset/checkout/stash/clean git. No credentials. Write script files, no inline python -c or heredocs. Python is .venv\Scripts\python.exe (plain python lacks deps). TEMP is D:\Temp\pp-tmp. Report: knowledge\round2-2026-12-02\REPORT-r3-combat.md. Write it early and update it. Read knowledge\round2-2026-12-02\TRACKER.md rows R02 and R19, and tests\test_r2_round2.py around R19/R02 first. Check free space on D: before heavy runs.

You own ONLY these paths (no other lane touches them):
- game\scripts\pp_battle_director\pp_battle_director.gml
- game\scripts\pp_battle_commands\ (equip/inventory logic, whatever files exist there)
- game\scripts\pp_ledger\pp_ledger.gml
- data\enemies\all.json
- data\schemas\enemies.schema.json
- tests\test_r3_combat.py (new file)
- knowledge\round2-2026-12-02\REPORT-r3-combat.md
If a fix needs a file outside this list, do NOT edit it. Note it in your report for the orchestrator.

Tasks:
R19 REAL chance based relevant drop. Add a drops field to data\schemas\enemies.schema.json (additionalProperties is false, so the schema change is mandatory) and to data\enemies\all.json for every enemy: each entry is an item id relevant to that enemy plus a chance percent (use about 25 to 40, vary by enemy). Then make pp_battle_director.gml read that field on kill/victory and grant the item at that chance (deterministic roll is fine if the engine has no RNG hook, but document what you used). Keep the existing rewards entry working. Add tests in tests\test_r3_combat.py that validate the schema accepts the new field, every enemy has a drop whose item exists in data\items.json, and the GML contains the drop read. Run the tests and paste output in the report.
R02 Trident passes to Zander when Percy is dead. Current state: pp_battle_director.gml has a pass_on_death_to plus pass_flag hook that nothing sets. Build the tracking it needs: find where party member HP/death is tracked (search pp_ledger and pp_battle_director for Percy, hp, dead, alive), set that pass_flag (or a new flag you define in the weapon row in data\items.json if needed, but data\items.json is NOT in your owned list, so prefer using the existing flag name) when Percy dies in battle, and make the equip check pass for Zander only after that. Add tests covering: trident not equippable by Zander before the flag, equippable after, and the flag is set on Percy's death path in GML. Run tests, paste output.

Acceptance: tests\test_r3_combat.py passes, plus the existing tests you touched still pass (run tests\test_r2_round2.py too). A claim without command output counts as not done. End your report with: what changed, per file; the exact check you ran; the result.
