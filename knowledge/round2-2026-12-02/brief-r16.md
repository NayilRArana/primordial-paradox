# R16 lane: Nayil 2026-12-04 full list

Repository: D:\AI Agent Automations\Shared\projects\primordial-paradox ; cd there first, work only there. No em or en dashes anywhere. Never read credentials, .env or auth files. No game window launch unless the guarded drivers allow it and no PrimordialParadox process is running; if refused, record NOT PLAYED and carry on.

Verbatim items (treat every sentence as a requirement):
- "Foes shouldn't be that afraid, we want them to still pose a challenge even if you kill... basically I want turns under fear to increase starting from level heat 3 and up, not no fear before heat level 2. Heat should go back down after you stop killing NPCs for a but whether you stop engaging or mercy them"
- "and why is the gull frozen"
- "police dont always start battle when coliding with you, seems YOU need to colide into THEM for it to work..."
- "bullets for the Dog Unit's bark bark have no art... issues with some bulets having no art in general, Make sure bullet art is appropriate to the character"
- "sometimes intro text in a battle goes by before you can read it (you dont even press z and it skips)"
- "equip menu needs to be more intouitive. its not clear which weapon is being selected when looking..."
- "looking at an item in battle menu should tell you what it does. also need an option to reequip weapon mid battle?"
- "NPCs should disappear once you've killed them, seems like sometimes theyre staying around....."
- "also wheres the solent student npc (direction wise on the map) (find solent uni jokes from students online, it's the redbrick university in the same city of Souhtampton butperceived as inferior to the university of southampton)"
- "sometimes Percy clips into parts of buildings; let's do a comprehensive clipping check."

Coordinator interpretations (record these in your report):
- Fear: no fear effect below heat level 3, from heat 3 up the number of fear turns grows with the level but stays short (no 99 turn fear). Foes keep fighting. Heat decays after a quiet period with no kills, whether he avoids fights or spares.
- Re-equip mid battle: an EQUIP command was built earlier; check it is visible and works, make it obvious.
- Intro text: must never advance without a Z press after the full crawl (check held keys and carry-over presses).
- Police: contact must start the battle whichever side moved.
- Solent student: Solent University is a post-1992 university, NOT redbrick; the University of Southampton is the redbrick one. Nayil's sentence mixes these up. Write the jokes with the correct facts, affectionate student rivalry only, original wording (no copied posts), no slurs, no real people. Say the NPC's tile and compass direction from the quay start in ANSWERS-r16.md, and make the NPC findable. If web search is unavailable, write original jokes and say so.
- Every bullet pattern: automated check that each bullet has art that exists and fits its character; draw missing ones via ART-JOBS (only when ART-JOBS.json is absent, one writer at a time).
- Clipping: automated all-maps collision versus art sweep for Zander, Percy, NPCs, police.
- Explain in ANSWERS-r16.md why the gull is frozen (find the actual code path, do not guess).

Files you own (never edit anything else):
- game/scripts/pp_battle_director/pp_battle_director.gml (fear and heat, intro text advance, battle item description, equip clarity, bullet drawing if it lives here)
- game/scripts/pp_police/pp_police.gml and game/scripts/pp_overworld/pp_overworld.gml (police contact either side, killed NPC removal, clipping fixes, Solent NPC placement, gull freeze cause)
- game/scripts/pp_ledger/pp_ledger.gml (heat decay)
- data/status_effects.json, data/enemies/all.json, data/patterns.json (or the patterns file you find), data/characters.json, data/maps/all.json (only the rows you change), data/dialogue/all.json (only Solent lines)
- tests/test_r16_*.py (one or more files, a test per bug)
- knowledge/round2-2026-12-02/ANSWERS-r16.md (gull frozen explanation, Solent tile and direction, item and equip notes, fear rule)
- knowledge/round2-2026-12-02/REPORT-r16.md
- knowledge/round2-2026-12-02/ART-JOBS.json (only while absent, only for missing bullet art)
- knowledge/round2-2026-12-02/diag_r16_*.py

Work each item, test each fix, and report DONE, PARTIAL or NOT DONE per item with evidence. Do not touch Zander's sprite or other accepted art. Do not run the full suite (orchestrator does that); run your new tests plus the battle, police and overworld related files and report exact counts.

Acceptance: fear turns 0 below heat 3 and short and scaling from heat 3 up with a test; heat decays after a quiet period with a test; police battle starts on contact from either side with a test; every bullet pattern has existing art that fits its character with an automated check; intro text waits for a Z press after the full crawl with a test; equip selection is unambiguous with a test; battle item shows its description; mid battle reequip is visible and works; killed NPCs disappear with a test; Solent NPC placed, findable, with original jokes and ANSWERS-r16.md giving tile and compass direction; clipping sweep clean or every hit fixed; gull freeze explained from code.
