# JRPG-LESSONS: what the greats teach Primordial Paradox

Card GD-3 (t_a5b60190). Written 2026-10-27 for the Nov 4 hackathon. One row per lesson. Five sources,
one shared frame: Primordial Paradox is a NES styled JRPG on GameMaker (GML), 256 by 240 base, 16 by 16
tiles, free 8 direction movement with wall sliding, visible enemies that open battle in the same map,
a TALK and FIGHT command, a dodge arena, and the deadpan supernatural comic voice (PP-VOICE-1).

Every "where" and "change" below names real files or systems in this tree. Nothing here quotes game
text or copies game assets. Rows are numbered; the ten rows with a Draft reference are the ten highest
impact lessons chosen for the 9 day hackathon, each written as a card draft in
Shared\projects\arananet\manager\inbox\director.md under the GD-3 section.

Column key: Source, the lesson in one line, where it applies here, the exact change, and the check
that proves it landed.

| # | Source | Lesson in one line | Where in Primordial Paradox | The exact change | The check that proves it landed |
| --- | --- | --- | --- | --- | --- |
| 1 | Undertale / Deltarune | ACT and mercy choices are jokes, each with its own consequence, not one generic spare button. | The TALK command already gives three options per encounter in data/encounters/all.json and data/talk_cards.json. | Rewrite the three options so each is a specific joke with a distinct mercy delta and mood, and a distinct reply. | A test reads every encounter, asserts the three option labels differ and map to three distinct moods. |
| 2 | Undertale / Deltarune | The bullet pattern is the enemy's personality, not geometry. | The dodge arena (game/scripts/pp_dodge_arena) reads hazards as data recipes per pattern. | Give each enemy one signature hazard that reads as its character (the hound lunges, the gull swoops, the wave rolls). | Each enemy id has a pattern whose recipe names the enemy behaviour; a test asserts one pattern per enemy. |
| 3 | Undertale / Deltarune | A puzzle whose answer is a joke lands harder than a real puzzle. | The quay gate and its "consult page twelve" voice already leans this way. | Make one route obstacle resolve with a joke answer (a form that accepts a punchline) instead of an item. | The demo route has at least one obstacle whose unlock line is a punchline, not an item or key. |
| 4 | Undertale / Deltarune | The save point talks. | The save trigger already prints a ship log line naming the point (pp_overworld, spec 11 rule 4). | Give every save point one joke in its log line, in comic voice, funny word last. | Every save log line passes the 12 voice rules (one idea, funny word last). |
| 5 | Undertale / Deltarune | NPCs react to what you did, so the world remembers spare against kill. | Encounters already set spare and kill flags and epilogue scenes. | Add one overworld NPC line for each branch of the first fight, gated on the spare or kill flag. | A test asserts a flag gated line exists for both branches. |
| 6 | Undertale / Deltarune | A leitmotif returns every time its character matters. | The hook meter (tools/hook_score.py) and Percy and title themes already track motif returns. | Give Zander, Konrad, Urien and Percy one motif each and reuse it in their scene and battle cues. | hook_score.py finds each motif's return count at or above its threshold in its own cue. |
| 7 | Undertale / Deltarune | A fourth wall wink, once, reads as charm; more than one reads as a tic. | The intro text and title defaults already flirt with the frame. | Add exactly one fourth wall wink on the demo route, in comic voice. | A grep count finds exactly one wink on the route, no more. |
| 8 | Undertale / Deltarune | A room holds one idea and stops; a screen with two ideas is two screens pretending to be one. | The map audit found 230 unreachable tiles and a 51 tile point of interest gap in the Town Quay. | Split Town Quay into one idea screens, cut unreachable floor, one idea per view. | tools/map_audit.py reports zero unreachable tiles and longest walk under 8 tiles. |
| 9 | Undertale / Deltarune | Mercy is a first class route, not an extra credit option. | Spare flags already exist but the demo route is not proven complete on spare only. | Make the spare only path a complete route to the demo's end. | A route test plays spare only and reaches the demo's end without a kill flag. |
| 10 | Undertale / Deltarune | Write the way a JRPG reads in translation, not the way a wiki reads. | The comic voice (knowledge/VOICE.md) already sets this. | Audit new lines for the translated JRPG cadence and cut wiki sounding lines. | A style audit flags zero lines that read like a wiki entry. |
| 11 | EarthBound / Mother | The fantastic happens inside an everyday place, so the storm reads as an intrusion. | Southampton is home (voice rule 11): laundry cards, bus timetables, the Itchen. | Keep S1 towns mundane so the hurricane and the cloud are the only strange things. | Every S1 object check is a mundane joke; zero fantasy items in S1. |
| 12 | EarthBound / Mother | Absurd NPCs are specific and strange, never filler. | Sailor, gull, deck rat and rogue wave already have personality lines in data/enemies/roster.json. | Give every route NPC one specific want, written in comic voice. | Each NPC has a personality line and one distinct want; a test reads them all. |
| 13 | EarthBound / Mother | HP ticks down over frames, so the player can act before the damage lands. | Battle damage applies instantly today (pp_battle_director). | Animate HP loss over a fixed number of frames so a heal or spare can race the count. | A test simulates a hit and asserts HP reaches its final value over at least N frames, not in one step. |
| 14 | EarthBound / Mother | Weak enemies flee once you outgrow them, so trivial fights end themselves. | The tutorial sailors and deck rat are the early weak enemies. | When Zander's level clears an enemy's threshold, the enemy flees before battle opens. | A test asserts the flee flag triggers exactly at the level threshold. |
| 15 | EarthBound / Mother | Charm comes from specificity and restraint, not cuteness. | The comic voice already forbids stacking jokes. | Keep jokes deadpan; cut any wink and nudge phrasing. | Voice rules 1 and 5 hold on every new line. |
| 16 | Pokemon | A route is a designed level with one clear direction and a consistent width, not a maze. | The drive corridor (drive_m4_corridor) has a 168 tile point of interest gap and 16 pinch tiles. | Set one direction and a roughly constant width for the drive, remove pinch tiles. | tools/map_audit.py reports zero pinch tiles and longest walk under 8 tiles on the drive. |
| 17 | Pokemon | The player sees the enemy before the enemy sees them, so a fight never ambushes unseen. | Visible enemies already ship; the clear line of sight rule is LD-1 rule 7. | Enforce 4 tiles of clear line of sight before every visible enemy trigger. | tools/walker_bot.py traces each approach and asserts 4 tiles of clear sight. |
| 18 | Pokemon | A town is a rest beat between fights: save, restock, breathe. | Save points already exist as map triggers. | Put a save or rest marker at the entry or far end of every demo scene, never mid corridor. | Every scene on the demo route has a save point on its path. |
| 19 | Pokemon | The player always knows the next goal without a text box. | LD-1 signposting and landmark rules already name this. | Show a landmark or sign pointing to the next door on every route screen. | tools/map_audit.py rules 2 and 3 pass for every route screen. |
| 20 | Pokemon | At village scale every building is enterable or it gets cut; no doorless filler. | The demo town is village scale. | Enterable or remove every house on the route; no doorless filler. | map audit flags zero doorless houses on the route. |
| 21 | Final Fantasy IV to VI | A dungeon beat is a staged set piece scene, not a menu pop. | The tutorial fight and the Percy fight are the two demo fights. | Give each demo fight a beat before and after, in place on the map, no transition. | A capture shows an intro and outro beat around each fight in the same room. |
| 22 | Final Fantasy IV to VI | Characters talk between fights, so a fight is punctuation, not the whole sentence. | The scene outline S1 to S3 already has sincere beats between set pieces. | Insert one character beat (a sincere line) between the tutorial fight and the next fight. | The scene route has a character line placed between two fights. |
| 23 | Final Fantasy IV to VI | A real timer in battle makes a turn a decision, not a wait. | Encounters already carry pacing seconds_per_turn data. | Add an ATB style turn timer to the Percy fight so waiting advances the enemy turn. | A test asserts a turn timeout advances the enemy turn. |
| 24 | Final Fantasy IV to VI | One showpiece sequence sells the whole game. | The hurricane at Town Quay (S3) is the natural showpiece. | Build one scripted showpiece (wind takes the cap, the rogue wave) in place on the map. | A capture shows the showpiece resolving with no transition screen. |
| 25 | Final Fantasy IV to VI | Battle reads at a glance: party down one edge, enemies opposite. | The battle screen already draws a side view. | Fix placement so the party stacks down one edge and enemies hold the opposite edge. | A layout test asserts party and enemy positions, one edge each. |
| 26 | Chrono Trigger | Visible enemies on the map and battles in place, no random encounters and no battlefield transition. | The game already ships visible enemies and same map battles. | Keep it, and extend it to the drive, which has no enemies yet. | A test asserts a battle opens in the same room id with no scene switch. |
| 27 | Chrono Trigger | Two characters combine for a move bigger than the sum of its parts. | Zander is solo with a cloud companion. | Add a cloud assist: the cloud joins one attack per fight for bonus damage. | A test asserts the combo deals more than the sum of the two parts alone. |
| 28 | Chrono Trigger | Choices accumulate into different endings, so the game is worth replaying. | Spare and kill flags already accumulate across encounters. | Surface a first branch ending line at the demo's close chosen by the spare or kill count. | A test maps a flag set to a distinct ending line. |
| 29 | Chrono Trigger | Pace with no filler: every beat advances the story, no grinding, no padding. | The demo route spans S1 to S3. | Cut any beat that does not advance the S1 to S3 story. | A route test asserts every beat maps to a scene step, zero orphan beats. |
| 30 | Chrono Trigger | Stage a fight as a scene, the player is the director of a play on stage. | The two demo fights already carry beat ids and pacing. | Confirm each fight has an authored beat before and after, never a bare encounter. | A route test asserts a beat exists on both sides of each fight. |
| 31 | Undertale / Deltarune | Every attack is telegraphed, so the player dies of their own mistake, never the game's. | The dodge arena already carries warn_steps and fairness rules. | Ensure every hazard has a readable telegraph before it spawns. | A data check asserts every hazard recipe has a non zero warn step. |
| 32 | Undertale / Deltarune | Keep the mood from drifting: optional gags still feel like the same game. | The comic voice and level playbook already name this. | Make every optional check a mundane joke that fits the scene's stakes. | A voice pass asserts optional checks do not break the scene's mood. |

Counts: 32 rows across five sources (Undertale and Deltarune 11, EarthBound and Mother 5, Pokemon 5,
Final Fantasy IV to VI 5, Chrono Trigger 5). Requirement was at least 30 rows across the five sources; met.

## The ten highest impact lessons for the 9 day hackathon

Chosen for what a judge sees in a 3 minute demo, for how cheaply each builds on a system that already
exists, and for how concrete the proof is. Draft 1 through Draft 10 in the GD-3 section of
Shared\projects\arananet\manager\inbox\director.md are these rows in priority order:

1. Row 5, NPCs react to what you did (spare against kill), because choice only matters if the world
   shows it.
2. Row 2, the bullet pattern is the enemy's personality, because the dodge arena is already the
   centrepiece and expression is cheap.
3. Row 1, ACT and mercy choices are jokes, because TALK is the differentiator and it is one prose pass.
4. Row 13, the rolling HP meter, because it reads EarthBound DNA in one animation.
5. Row 21 and 22, a set piece scene and a character moment between the two fights, because it sells the
   showpiece the demo lacks.
6. Row 8, the Town Quay reads one idea per screen with a landmark and a clear next goal, because the
   map audit is red and the fix is the jank fix.
7. Row 4, the save point talks, because it is one line each and it is visible at every rest.
8. Row 14, weak enemies flee once outgrown, because it removes tedium in one flag.
9. Row 6, a leitmotif per character, because it ties the audio to the cast for a musician pass.
10. Row 28, choices accumulate into a first branch ending, because it gives the demo a reason to replay.
