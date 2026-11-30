# DEMO-SCRIPT-v2: 3 minute demo video, built only from what exists

Replaces the Ember sweep draft in `demo_and_talk.json`, which invented a Minotaur, an Oracle and an Icarus shop. None of
those exist in any data file (grep proof at the end). Every beat below names a real map or scene id, real item names and
real dialogue lines, plus the file that proves it. Hackathon scope: only features built from Nov 23 onward (Wessex Lane
cutscene, items, status effects, shop with gold, shopkeeper, pause menu, Ember TALK bridge, Konrad and Zander portraits).
Nothing here was run; this is a read-only audit of the data files.

Total 180 s. Narration is about 2.5 words a second, so each block fits its time.

## Beat 1, 0:00 to 0:35: Wessex Lane, the gate and the courtyard

- On screen: scene `wessex_approach` (name "Wessex Lane: the gate, Konrad and the second box") on map
  `wessex_lane_montefiore_court`. Konrad spawns at the gate, Zander (hero) faces up. Text boxes with the Konrad and
  Zander portraits. Lines shown: `Montefiore. Fourth block.` / `You are in the small room.`, then Zander `The letter said small room.`,
  then Konrad `I wrote the letter. I asked` / `for the small one.`. Cut to scene `wessex_courtyard`: narrator
  `* A square of lawn between` / `two blocks. Bins. A door` / `marked LAUNDRY.`, Konrad `Eight hours a day. I will` /
  `be checking that watch.`, Zander `I have a timetable.`, Konrad `You have a timetable.` / `I have seen it.`
- Narration: "A freshman arrives at Wessex Lane Halls with his father. Konrad never raises his voice. That is the part
  that lands. This opening cutscene, with real portraits for Konrad and Zander, was built during the hackathon."
- Proof: `data/scenes/all.json` ids `wessex_approach`, `wessex_courtyard`; `data/dialogue/all.json` ids
  `intro_wessex_approach_2`, `intro_wessex_courtyard_1`, `intro_wessex_courtyard_2`; `data/maps/all.json` map
  `wessex_lane_montefiore_court`; portraits `game/datafiles/art/spr_pp_portrait_konrad.png`, `spr_pp_portrait_zander.png`.

## Beat 2, 0:35 to 1:00: Room 4.12 and the card

- On screen: scene `wessex_room` (name "Wessex Lane: Room 4.12 and the card"). Narrator `* Room 4.12. A bed, a desk`
  / `under the window, a chair,` / `a wardrobe with a` / `swollen door.` Konrad `The desk faces the wall.` / `It will not tempt you.`
  Zander `I can turn it.` Konrad `You can. You will not.` / `Not in my hall.` Konrad `Every door in this place` / `opens to my key.`
  Narrator `* The radiator ticks. It` / `stops while he is speaking.` Final card `MONTE FIORE, 4.12.` and Zander `Right.`
  Flag `wessex_intro_done` is set.
- Narration: "Every door in this place opens to his key. Zander says one word: Right. That is where the game starts,
  and the story is told with pixels, a radiator and four lines of dialogue."
- Proof: `data/scenes/all.json` id `wessex_room` and flag `wessex_intro_done`; `data/dialogue/all.json` ids
  `intro_wessex_room_1` to `intro_wessex_room_4`; design doc `knowledge/INTRO-WESSEX-LANE-DESIGN.md` section 7.

## Beat 3, 1:00 to 1:40: the Deck Watch fight and the Ember TALK bridge

- On screen: encounter `tutorial_sailors` ("Deck Watch", enemy `navy_sailor`) after scene `ship_boarding` on map
  `ship_small`. Intro text `* A sailor holds the hatch.` / `* "Deck is closed. Orders."` / `* Talk him down, or fight.`
  Open TALK and pick the fifth entry `SAY IT YOURSELF` (box hint `TYPE  ENTER SEND  ESC BACK`). Type the demo line
  `You have been on watch all night. Get some sleep.` The sailor answers `TWENTY TWO YEARS` / `OF THIS. GO ON,` /
  `BEFORE I CHANGE MY MIND.` with verdict `persuaded`, WILL +20. Second line `Want a smoke? The sea can wait.`
  (reply `A SMOKE. AFTER THE` / `WATCH ENDS. NOT` / `BEFORE.`). Third line
  `Is the bridge going to report you for this?` is `unmoved`, WILL +0 (reply `THE LIST DOES NOT` / `CARE HOW POLITE` /
  `YOU ARE.`), which shows the answer is judged, not a menu. Then the sailor line `* "Go. My watch ends soon."`
- Narration: "In battle you can also type your own words. A local bridge on port 8791 sends the line to Meta Muse
  Ember, which judges it and moves the sailor's WILL bar. The model decides; the game keeps the numbers. Polite earns
  trust, an empty line earns nothing. Three tries, then the fight can always end."
- Honesty note: the demo build runs in `replay` mode (answers come from `data/talk_live_tape.json`, nothing sent). Say
  "live" in narration only over footage actually recorded with the bridge up (F6 flips mode per `data/talk_live.json`).
  The tape metadata calls these rows shaped from the card and meant to be replaced by a real capture; if the take is
  replay, the narration must say "recorded answers from the same bridge shape", not "live".
- Proof: `data/encounters/all.json` id `tutorial_sailors`; `data/dialogue/all.json` ids `battle_intro_sailors`,
  `talk_navy_sailor`; `data/talk_live.json` (port 8791, `"prompt": "SAY IT YOURSELF"`, `tries_max` 3);
  `data/talk_live_tape.json` rows; `specs/19-llm-talk.md`; `tools/ai_bridge.py`; `data/talk/sailor_judge.json`.

## Beat 4, 1:40 to 2:10: items and status effects in battle

- On screen: the ITEM menu in a fight. Show `Cold Kebab` ("The polystyrene has seen days. So has the lamb."): `* You throw the cold kebab.`
  / `* {enemy} is Hungover.` then the tick line `* {target} feels dreadful.` (Hungover, 2 HP at end of turn). Then
  `Bear Spray` ("For bears. There are no bears in Southampton."): `* You spray. It hits.` / `* {enemy} cannot see.` (Blind,
  enemy misses its next attack). Then `Lynx Africa`: `* You spray the whole can.` / `* {enemy} is overwhelmed.` (Charm,
  enemy skips its attack). Close on `Builders Tea` ("Two sugars. No discussion.") curing Hungover: `* The hangover lifts.`
- Narration: "Six status effects, from Tipsy to Charm, each with its own rule: Hungover drains HP, Blind and Charm
  make the enemy miss, High swaps your commands. Items are British, cheap and slightly alarming."
- Proof: `data/items.json` ids `cold_kebab`, `bear_spray`, `lynx_africa`, `builders_tea`; `data/status_effects.json`
  ids `tipsy`, `high`, `hungover`, `snow`, `charm`, `blind`.

## Beat 5, 2:10 to 2:40: the Town Quay shopkeeper and gold

- On screen: map `southampton_town_quay` ("Southampton, Town Quay, arrival"), NPC `shopkeeper` at tile 27, 9 facing
  left. Confirm on him opens the shop "Bargain Booze and Sundries" with the greeting `Cash or card. No returns. No judgment.`
  and a GOLD counter. List: Pot Noodle 2, Chip Butty 4, Cold Kebab 5, Irn-Bru 5, Cornish Pasty 8, Lynx Africa 10, Bear Spray 12,
  Full English 15. Buy a Cornish Pasty (heals 10, `* You eat the pasty. Warm.`). Gold comes from fights: Navy Sailor 3, Deck Hound 5,
  Morgan 15, Percy 20.
- Narration: "Win fights, earn gold, spend it at Bargain Booze on the quay. Cash or card. No returns. No judgment."
- Proof: `data/shop.json` (shop `bargain_booze`, `gold_drops`); `data/maps/all.json` actor `shopkeeper` on
  `southampton_town_quay`; `game/scripts/pp_shop/pp_shop.gml` (opens on confirm, shows `npc_line` and `GOLD`).
- Caveat: the map's own idle dialogue `quay_shopkeeper_idle` says `* "Cash or card. No fuss."`; the shop.json line is
  what the shop box shows, so film the shop screen, not the idle text.

## Beat 6, 2:40 to 3:00: the pause menu and close

- On screen: press TAB on the overworld. The full screen pause menu shows the party HP and `WILL`, `GOLD`, `STATUS`
  (`none` outside battle) and the `ITEMS` list with counts, hint `ESC to close`. Cut to Captain Morgan on the quay
  (`quay_morgan_thanks`: `* "Thank you. Truly."` / `* "The clipboard says go."`) as the last gameplay frame, then end card
  `* END OF THE DEMO.` / `* The veil thins tonight.` / `* Thank you for playing.`
- Narration: "A pause menu for the party, gold, status and bag. Primordial Paradox: an NES style RPG where you can talk
  your way through, powered by Meta Muse Ember."
- Proof: `game/scripts/pp_pause_menu/pp_pause_menu.gml` (TAB opens; draws WILL, GOLD, STATUS, ITEMS, "ESC to close");
  `data/dialogue/all.json` ids `quay_morgan_thanks`, `demo_end_card`.

## Not in the build (do not film or narrate)

Minotaur, Oracle, Icarus shop. The `brick` item exists in `data/items.json` and `shop.json` says it is "found in
Wessex Lane", but no map or scene places it, so do not show it being picked up.

## Scope caveat

`HACKATHON.md` states a different hackathon window (2026-10-26 to 2026-11-04). The Ember features here carry
`.bak-20261125-ember`, `.bak-20261125-portraits` and `.bak-20261126-ember2` backups, which is the evidence they date
from Nov 25 to 26. No git history was available to confirm the Nov 23 start.

## Grep proof

Run over data/dialogue/all.json, shop.json, items.json, status_effects.json, maps/all.json, scenes/all.json, encounters/all.json, talk_live.json, talk_live_tape.json (substring match, JSON escaped). 88 of 88 quoted ids and lines found, 0 missing. Format: OK, string, first files that contain it.

```
OK  'wessex_approach'  ->  all.json, all.json
OK  'wessex_courtyard'  ->  all.json, all.json
OK  'wessex_room'  ->  all.json, all.json
OK  'wessex_lane_montefiore_court'  ->  all.json, all.json
OK  'southampton_town_quay'  ->  all.json, all.json
OK  'ship_small'  ->  all.json, all.json
OK  'ship_boarding'  ->  all.json
OK  'tutorial_sailors'  ->  all.json, all.json
OK  'quay_morgan_encounter'  ->  all.json, all.json
OK  'wessex_intro_done'  ->  all.json
OK  'shopkeeper'  ->  all.json, all.json
OK  'bargain_booze'  ->  shop.json
OK  'cold_kebab'  ->  shop.json, items.json, status_effects.json
OK  'bear_spray'  ->  shop.json, items.json, status_effects.json
OK  'lynx_africa'  ->  shop.json, items.json, status_effects.json
OK  'builders_tea'  ->  items.json, status_effects.json
OK  'cornish_pasty'  ->  shop.json, items.json
OK  'hungover'  ->  items.json, status_effects.json
OK  'blind'  ->  items.json, status_effects.json
OK  'charm'  ->  items.json, status_effects.json
OK  'tipsy'  ->  items.json, status_effects.json
OK  'high'  ->  items.json, status_effects.json, all.json
OK  'snow'  ->  items.json, status_effects.json
OK  'navy_sailor'  ->  all.json, shop.json, all.json
OK  'quay_morgan_thanks'  ->  all.json, all.json
OK  'demo_end_card'  ->  all.json, all.json
OK  'battle_intro_sailors'  ->  all.json, all.json
OK  'talk_navy_sailor'  ->  all.json, all.json, all.json
OK  'intro_wessex_approach_2'  ->  all.json, all.json
OK  'intro_wessex_room_4'  ->  all.json, all.json
OK  'SAY IT YOURSELF'  ->  talk_live.json
OK  '8791'  ->  all.json, talk_live.json
OK  'TYPE  ENTER SEND  ESC BACK'  ->  talk_live.json
OK  'Montefiore. Fourth block.'  ->  all.json
OK  'You are in the small room.'  ->  all.json
OK  'The letter said small room.'  ->  all.json
OK  'I wrote the letter. I asked'  ->  all.json
OK  'for the small one.'  ->  all.json
OK  'two blocks. Bins. A door'  ->  all.json
OK  'marked LAUNDRY.'  ->  all.json
OK  'Eight hours a day. I will'  ->  all.json
OK  'be checking that watch.'  ->  all.json
OK  'I have a timetable.'  ->  all.json
OK  'I have seen it.'  ->  all.json
OK  'under the window, a chair,'  ->  all.json
OK  'swollen door.'  ->  all.json
OK  'The desk faces the wall.'  ->  all.json
OK  'It will not tempt you.'  ->  all.json
OK  'I can turn it.'  ->  all.json
OK  'You can. You will not.'  ->  all.json
OK  'Not in my hall.'  ->  all.json
OK  'Every door in this place'  ->  all.json
OK  'opens to my key.'  ->  all.json
OK  'stops while he is speaking.'  ->  all.json
OK  'MONTE FIORE, 4.12.'  ->  all.json
OK  'Right.'  ->  all.json
OK  '* A sailor holds the hatch.'  ->  all.json
OK  'Deck is closed. Orders.'  ->  all.json
OK  'Talk him down, or fight.'  ->  all.json
OK  'Go. My watch ends soon.'  ->  all.json
OK  'You have been on watch all night. Get some sleep.'  ->  talk_live_tape.json
OK  'TWENTY TWO YEARS'  ->  talk_live_tape.json
OK  'BEFORE I CHANGE MY MIND.'  ->  talk_live_tape.json
OK  'Want a smoke? The sea can wait.'  ->  talk_live_tape.json
OK  'A SMOKE. AFTER THE'  ->  talk_live_tape.json
OK  'Is the bridge going to report you for this?'  ->  talk_live_tape.json
OK  'THE LIST DOES NOT'  ->  talk_live_tape.json
OK  'CARE HOW POLITE'  ->  talk_live_tape.json
OK  'YOU ARE.'  ->  talk_live_tape.json
OK  'You throw the cold kebab.'  ->  items.json
OK  'feels dreadful.'  ->  status_effects.json
OK  'You spray. It hits.'  ->  items.json
OK  'cannot see.'  ->  items.json, status_effects.json
OK  'You spray the whole can.'  ->  items.json
OK  'is overwhelmed.'  ->  items.json, status_effects.json
OK  'Two sugars. No discussion.'  ->  items.json
OK  'The hangover lifts.'  ->  items.json, status_effects.json
OK  'The polystyrene has seen days. So has the lamb.'  ->  items.json
OK  'For bears. There are no bears in Southampton.'  ->  items.json
OK  'Cash or card. No returns. No judgment.'  ->  shop.json
OK  'Bargain Booze and Sundries'  ->  shop.json
OK  'You eat the pasty. Warm.'  ->  items.json
OK  'Thank you. Truly.'  ->  all.json
OK  'The clipboard says go.'  ->  all.json
OK  'END OF THE DEMO.'  ->  all.json
OK  'The veil thins tonight.'  ->  all.json
OK  'Thank you for playing.'  ->  all.json
OK  'Cash or card. No fuss.'  ->  all.json

grep -ci Minotaur across the 9 data files = 0
grep -ci Oracle across the 9 data files = 0
grep -ci Icarus across the 9 data files = 0
```

File existence: game/datafiles/art/spr_pp_portrait_konrad.png, spr_pp_portrait_zander.png, game/scripts/pp_pause_menu/pp_pause_menu.gml (contains "ESC to close"), game/scripts/pp_talk_live/pp_talk_live.gml (port 8791), tools/ai_bridge.py, data/talk/sailor_judge.json, specs/19-llm-talk.md all present.
