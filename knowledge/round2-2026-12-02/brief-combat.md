# Lane combat brief. Repo is the cwd. Edit ONLY files you own.

Rules: No em or en dashes anywhere in code, data, comments or reports. Never reset/checkout/stash/clean git. No credentials. Write script files, no inline python -c or heredocs. Python is .venv\Scripts\python.exe. TEMP is D:\Temp\pp-tmp. Report path: knowledge\round2-2026-12-02\REPORT-combat.md. Write report early and update it. Read knowledge\round2-2026-12-02\TRACKER.md rows R01,R02,R08,R09,R14,R15,R16,R17,R18,R19,R20,R23,R24,R25,R30 first.

You own ONLY these paths (no other lane touches them):
- game\scripts\pp_battle_director\pp_battle_director.gml
- game\scripts\pp_battle_commands\ (equip/inventory logic)
- game\scripts\pp_storm\pp_storm.gml
- game\scripts\pp_ledger\pp_ledger.gml
- game\scripts\pp_police\pp_police.gml (coordination with lane-world on pp_overworld: you may read it, do NOT edit pp_overworld.gml; if a police fix needs overworld, put the fix in pp_police or note it in your report for orchestrator)
- game\scripts\pp_dialogue\pp_dialogue.gml
- data\dialogue\all.json, data\scenes\all.json (ONLY the Percy/Konrad/Morgan lines for R15/R23)
- data\items.json, data\enemies\*, data\status_effects.json (read and minimal edits for drops/immunities)
- tests\test_r2_combat_*.py (new tests only)
- knowledge\round2-2026-12-02\REPORT-combat.md and ANSWERS.md draft

Tasks:
R01 Talk to each NPC, yes/no fight chooser, except Morgan and storm enemies. Existing talk system likely exists: extend it. Storm enemies and Morgan must NOT show the chooser.
R02 Percy gun in inventory on recruit, Zander can equip gun; Trident Percy only unless Percy dead; Master Bolt Zander only; Knife shared. Find actual data fields first (items.json, flags, party). Enforce in equip logic. Help text re L/R arrows: if that text lives in pp_battle_commands or pp_text you may edit there; otherwise note it.
R08/R09/R24/R30 Investigate frozen vs afraid from code and data/status_effects.json. If wrong fix it. Police immune to terrified (skip effect). Draft ANSWERS.md with: AESON is NOT yours (another lane checks pause menu; keep your draft to frozen/afraid, status list, dealer is not yours either). Actually write sections for frozen/afraid and full status list only, header noting other sections by other lanes.
R14 Logic only: Percy boss intro. Find the boss intro/battle start hook. Add title PERCY SKYE - Reincarnation of Poseidon (surname Skye, tbd). Zander weapon shown = knife or Master Bolt if owned. Percy has gun attacks in boss moveset (add to data/enemies Percy or battle director).
R15 Dialogue: Zander and Percy are brothers, Zander younger. Konrad sees Percy on the horizon when arriving at town quay, then Percy disappears. Percy and Zander call Konrad "Dad", never first name.
R16 Killing ALL storm enemies grants Master Bolt. Mercying storm enemies except Morgan makes them disappear.
R17 Mercy NPCs: if no damage done, NPC stays. If damaged, NPC disappears with NHS hospital text, heat and mercy penalty scaled by damage, less than killing. Percy map boss exempt: he mysteriously heals instead.
R18 Police collision should start battle promptly. Find delay cause (grace timer, tick).
R19 Item drops: each NPC/enemy has chance to drop relevant item. Decide the item per enemy in data.
R20 Police+NPC simultaneous collision stuck follow bug: fix so it does NOT happen. Cop positions reset after each battle.
R23 Logic only: Morgan battle starts as navy captain sprite/state, transforms to pirate mid battle, Zander questions what he is witnessing, add rum and cutlass attacks.
R25 Clear banner/message when Master Bolt obtained.

Acceptance: Run the tests you touch plus new tests with .venv python -m pytest. Show command output in report. A claim without output counts as not done. If you need a file outside your list, do not edit it; note it in report.
