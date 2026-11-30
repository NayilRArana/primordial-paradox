# Story rewrite canon, 2026-11-29 (playable path only)

Why: the text read as machine output (telegraphic fragments, non sequiturs, a smirking narrator, drill-shouting NPCs, two clashing Wessex openings). This page is the single source the rewrite was drafted from. Log of every Ember and Gemini call: knowledge/story_ember_log.md.

## The playable path, in order
1. Wessex Lane, Montefiore Hall (scenes s1_approach, s1_courtyard_play, s1_room_play). Move-in day. Konrad Skye (47, AI research scientist, Zander's father figure) drops Zander (19, first year) at the hall. Konrad is controlling, quiet-voiced, never shouts. Zander is tired, polite, has had enough. Ends with Zander alone: "Right."
2. Halls car park (s0_carpark: c_carpark_engine to c_konrad_keys). Konrad wants the bags up three floors; Zander says the door is two minutes away; the wind picks up. Urien, an elderly neighbour whose lift is broken, asks for help with one bag. Zander helps. Konrad, restless, says they are driving south now (he feels pulled to the coast and will not say why).
3. Drive (drive_*). Road signs, radio news of a hurricane. Radio is plain news; no jokes except one dry remark at most.
4. Southampton quay (s0_quay, c_quay_*, quay_arrival, say_door_*). Ten past four, hurricane. Konrad is there, then he is not: Zander is alone from here. Konrad and Hadrian are NOT in the party. Zander is the hero.
5. Town Quay (quay_morgan_*, quay_bridge_wind). Captain Morgan: a Royal Navy captain (not a pirate), 50s, possessed by the storm at the barrier. Wants: to stop the people on the quay getting hurt, but the storm speaks through him in short official commands. Spare: the cloud leaves his eyes, he is embarrassed and kind ("Was I shouting?"). Kill: he sits down, silence.
6. Dock office (quay_dock_office*): the clerk, Nye, hands Zander a boarding pass for the ship.
7. Ship (ship_*, battle_intro_* side enemies, navy_*, talk_*): deck of a small Navy ship, sailors, deck pests. Side fights are small and mostly funny in situation, not in narration.
8. Percy (percy_*, quay_percy_*, battle bridge): Lt. Percy Skye, 23, Royal Navy, possessed by Poseidon's storm, on the bridge with a trident. Wants: to stop and cannot; the hurricane is his and the storm talks through him in caps ("drill" voice only while possessed). Flickers: Percy breaks through for one line ("Wait. Who says my name?"). Spare: Percy remembers everything, apologises, JOINS THE PARTY. Kill: the wind drops, flat sea, Zander did this.
9. Prometheus (prometheus_veil_line) speaks once in the Percy fight: calm, old, formal, explains the veil.
10. Credits.

## Who knows what
- Zander does not know he is Zeus. He learns the word "veil" from Prometheus and Percy.
- Percy knows the storm is his only after the fight (spare). Before, he says it is calling him.
- Morgan does not know Percy is on the bridge until after the spare; then he does ("Percy is worse").
- Nobody explains gods early. Plain world first: rain, cars, forms, kettle.

## How each speaks
- Zander: young, tired, dry. Short sentences, contractions, "mate" sparingly. Polite to old people.
- Konrad: clipped, calm, exact. Never raises his voice. Dry British menace. Checks his watch.
- Urien: elderly, apologetic, plain. Asks, does not demand.
- Morgan: normal state, mild and tidy, apologises; possessed state, short storm commands, no more than one shouted phrase.
- Percy: normal state, a nervous decent 23 year old naval officer, quick, apologetic. Possessed: formal drill speech, in CAPS. That is the only shouting in the game and it is caused by possession.
- Sailor, petty officer, clerk: tired, practical British workers. Light dry humour.
- Prometheus: slow, grave, kind. No jokes.
- Side enemies (rat, gull, slime, knot, wave): their talk lines are the creature's mood told in plain sentences. No puns about forms or complaints.

## The narrator
Plain, concrete, present tense, second person where natural. Describe what the player can see, hear or smell. At most one wry touch per scene. No whimsy filler ("a wet sock", "files a complaint", "goes on strike"). No recurring joke formulas.

## Text rules
No em or en dashes. British English. Max 28 columns a line, 3 lines a page, entry keeps its page count. Short real sentences, contractions allowed ("don't", "I'll"). Caps only for Percy and Morgan while possessed.

## Decision on the two Wessex openings
Two versions existed: s1_* (speakers Kronos and Zeus) and intro_wessex_* (Konrad and Zander). CHARACTER-BIBLE says Konrad and Zander, so the Konrad and Zander version is canon. The new game scene is s1_approach (tests pin the ids), so the s1_* ids stay and carry the canon text, speakers repointed to konrad and zander. The intro_wessex_* ids (scenes wessex_*) are an unused duplicate: same text as s1_*, kept only because data and tests reference the ids. Do not wire them.

## Credits and intro
data/credits.json (copyright and licences) and data/intro_text.json are reviewed for sense only; licence text is legal and unchanged.

## Result (2026-11-29)
- data/dialogue/all.json: 123 of 133 boxes rewritten (ids, page counts, flags, portraits unchanged; s1_* speakers kronos and zeus repointed to konrad and zander); data/talk_offline.json: all 12 enemy reaction sets (48 pairs) and 6 waiting strings rewritten. Backups: all.json.bak-20261129-story, talk_offline.json.bak-20261129-story.
- tools/wire_s1_approach.py still holds the OLD s1_* text and maps konrad to kronos; running it without --check would overwrite this rewrite (its --check was already STALE before this work). Update its constants or retire it before anyone runs it.
- talk_cards.json and talk_personas.json were spot checked only: voices are plausible and were left unchanged.
