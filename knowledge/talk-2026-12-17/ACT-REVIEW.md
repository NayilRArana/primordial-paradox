# ACT review, G2B, 2026-12-17

Method: every act file read back through tools/validate_act.py (schema, mercy range, party coverage, 28 char box width, no long dashes, flags limited to pattern_pool, attack_delta, skip_turn). Player texts and replies were also skimmed per enemy for speaker sense. Width source: PP_TEXT_CHARS 28 in game/scripts/pp_config/pp_config.gml, word wrap in pp_dialogue.gml.

Migration: old TALK options are the lines of dialogue talk_<enemy> (pp_talk_options in pp_battle_text.gml, label is the line with marker and quotes stripped, delta is soften = mercy_per_option 20, three options reach mercy_to_spare 60). Scaled: round(20 / 60 * 100) = 33. Percy has no talk block; his encounter talk_mercy soften is 50 on the 100 scale, migrated mercy 50. Morgan migrated acts also carry his existing act_responses flags (attack_delta, skip_turn, pattern_pool) from data/enemies/all.json.

Lines cut, globally (applied by the generator and checked here):
- Legacy phase variants talk_<enemy>__k1 to __k3 and phase2/phase3 dialogue sets were NOT migrated as separate acts. Why: the contract allows 4 to 8 acts per enemy and the base set already plus party acts fills that; the k variants are kill tier fear rewrites of the same three beats, which stay in data/dialogue/all.json untouched for the morality system. No base line was dropped: every base talk_ line appears as a player action or, where the legacy line was enemy speech, as the migrated enemy_reply.

- Pool lines longer than 28 chars were word wrapped into two reply rows, never cut mid word. Example: the sailor line about telling the bridge again now reads as two rows.

- No enemy, party act, or NLU intent from the brief was cut. Intents per enemy: 9 (compliment, joke, offer_food, apologise, sing, flirt, threaten, plus ask_<first weak topic> and ask_<second weak topic> from that enemy card).

- Concurrent file note: data/encounters/act/_nlu_weights.json appeared from another lane during this run (G3 free type work). It was not written, edited, or validated by G2B. The validator ignores underscore prefixed shared files.


## Per enemy

- navy_sailor (Navy Sailor): 8 acts, migrated mercy 33, 9 nlu intents. Voice: Lower deck watch keeper, tired, clipped, short flat sentences, no poetry, nothing warmer than dry.
- percy (PERCY): 8 acts, migrated mercy 50, 9 nlu intents. Voice: Royal Navy lieutenant carrying a god: flat, clipped, superior, classical cadence, drops articles, two short clauses at most, never chatty.
- deck_hound (Deck Hound): 8 acts, migrated mercy 33, 9 nlu intents. Voice: Thin rope yard dog, wary and terse: a reply is a movement, not speech, three or four flat words of narration, never warm, never a plea.
- morgan (CAPT. MORGAN): 8 acts, migrated mercy 33, 9 nlu intents. Voice: Brisk, clipped, faintly bored authority; short sentences.
- deck_rat (Woolhouse Rat): 6 acts, migrated mercy 33, 9 nlu intents. Voice: Fast, greedy, unbothered; talks about food and escape routes.
- gull (Quay Gull): 6 acts, migrated mercy 33, 9 nlu intents. Voice: Loud, rude, gleeful; short bursts, food obsessed.
- bilge_slime (Bilge Slime): 6 acts, migrated mercy 33, 9 nlu intents. Voice: Slow, bubbling, friendly, slightly sad; asks small questions.
- rope_knot (Pier Knot): 7 acts, migrated mercy 33, 9 nlu intents. Voice: Tight, tangled, grumbling; repeats itself, corrects itself.
- petty_officer (Petty Officer): 6 acts, migrated mercy 33, 9 nlu intents. Voice: Brisk, clipped, faintly bored authority; short sentences.
- rogue_wave (Double Tide): 6 acts, migrated mercy 33, 9 nlu intents. Voice: Slow, swelling, ancient; speaks in tide and weather, never in names.
- ped_soton_student (Soton Student): 6 acts, migrated mercy 33, 9 nlu intents. Voice: Posh, breezy, proud, tote swinging, tea sipping, unbothered
- ped_solent_student (Meal Deal Kid): 8 acts, migrated mercy 33, 9 nlu intents. Voice: Cheerful practical teasing about food weather and rivalry
- ped_chip_shop (Chippy Owner): 6 acts, migrated mercy 33, 9 nlu intents. Voice: Warm fast upsell chatty cheerful salt vinegar always
- ped_landlord (Pub Landlord): 6 acts, migrated mercy 33, 9 nlu intents. Voice: Polite firm warm teasing calm chats quizzes rain
- ped_foreman (Crew Foreman): 6 acts, migrated mercy 33, 9 nlu intents. Voice: Deadpan calm precise dry witty tea loving foreman
- ped_ladder (Man on Ladder): 6 acts, migrated mercy 33, 9 nlu intents. Voice: Calm precise counting while balanced high above ground
- ped_saints_fan (Saints Gaffer): 8 acts, migrated mercy 33, 9 nlu intents. Voice: warm flask sighs hopeful scarfed pensioner ever optimistic
- ped_pompey_fan (Lost Pompey): 6 acts, migrated mercy 33, 9 nlu intents. Voice: I am so up glad and kind too
- ped_cruise_tourist (Day Tripper): 6 acts, migrated mercy 33, 9 nlu intents. Voice: Cheerful tourist speaks in short excited bursts always
- ped_greggs (Greggs Fiend): 6 acts, migrated mercy 33, 9 nlu intents. Voice: Warm jokes, pastry chat, queue tales daily always
- ped_warden (Ticket Warden): 6 acts, migrated mercy 33, 9 nlu intents. Voice: Calm, exact, wry, fair, notes small quay habits
- ped_gull_thief (Chip Thief): 6 acts, migrated mercy 33, 9 nlu intents. Voice: bold squawky smug bragging about stolen crispy chips
- ped_spoons (Spoons Local): 8 acts, migrated mercy 33, 9 nlu intents. Voice: Calm cheerful loyal regular with warm morning chat
- ped_hen_do (Hen Do): 6 acts, migrated mercy 33, 9 nlu intents. Voice: One very loud glittery sash wearing kind host
- ped_ferry (Ferry Regular): 6 acts, migrated mercy 33, 9 nlu intents. Voice: Resigned sigh sip coffee wait watch waves daily
- ped_wi_lady (WI Lady): 7 acts, migrated mercy 33, 9 nlu intents. Voice: Gracious firm tones about cake and weather always
- ped_mudlark (Mudlarker): 6 acts, migrated mercy 33, 9 nlu intents. Voice: Patient muddy jokes about small beeps each day
- ped_busker (Bargate Bard): 6 acts, migrated mercy 33, 9 nlu intents. Voice: Theatrical, hopeful, warm, silly, breezy, chatty, proud, friendly
- ped_dog_walker (Dog Walker): 6 acts, migrated mercy 33, 9 nlu intents. Voice: Warm, funny, gentle, chatty, treat obsessed and kind
- ped_sotonian (Sotonian): 8 acts, migrated mercy 33, 9 nlu intents. Voice: Relaxed local voice, warm and cheeky always mush
- ped_cyclist (Itchen Biker): 6 acts, migrated mercy 33, 9 nlu intents. Voice: Polite quick bell ringing bridge loving cake cyclist
- ped_crane_op (Crane Driver): 6 acts, migrated mercy 33, 9 nlu intents. Voice: Calm warm amused slightly sleepy tea loving operator
- police_pcso (PCSO): 6 acts, migrated mercy 33, 9 nlu intents. Voice: Dry polite procedural British understated nervous hi vis
- police_constable (Constable): 6 acts, migrated mercy 33, 9 nlu intents. Voice: Deadpan polite procedural voice, dry and understated always
- police_dog_unit (Dog Unit): 6 acts, migrated mercy 33, 9 nlu intents. Voice: Dry, polite, procedural, calm, understated, quietly amused, patient
- police_armed (Armed Officer): 6 acts, migrated mercy 33, 9 nlu intents. Voice: Friendly, local, short sentences
- police_riot (Riot Squad): 8 acts, migrated mercy 33, 9 nlu intents. Voice: Dry polite procedural very calm very grim understatement
- police_inspector (Det Inspector): 6 acts, migrated mercy 33, 9 nlu intents. Voice: Dry polite procedural understated tired brilliant tea loving
- mollie_dunn (Mollie Solent): 7 acts, migrated mercy 33, 9 nlu intents. Voice: Sheepish, ashamed or furious about not getting into the University of Southampton, the BTEC and the graduate job hunt
- police_army_squad (Soldier Squad): 8 acts, migrated mercy 33, 9 nlu intents. Voice: Dry polite procedural calm grim understatement, army
- police_army_sniper (Sniper): 8 acts, migrated mercy 33, 9 nlu intents. Voice: Dry polite procedural calm grim understatement, army
- police_army_car (Armoured Car): 8 acts, migrated mercy 33, 9 nlu intents. Voice: Dry polite procedural calm grim understatement, army
- police_army_tank (Tank): 8 acts, migrated mercy 33, 9 nlu intents. Voice: Dry polite procedural calm grim understatement, army

## Known limits, stated plainly
- Party acts are templated by actor with enemy card slots (weak topics). They are actor true and enemy specific in topic and reply pool, but the sentence frames repeat across enemies by design so the validator and later G2A wiring stay simple. A human pass could vary frames further. The second weak topic is "a good cuppa" in most pedestrian cards in the source data, so cuppa appears often in asks after lines; that repetition comes from the cards, not from a shortcut here.
- police_armed replies repeat one line because its source card pools contain that single line three times. Preserved as is; flagged here for a later copy pass.

- Migrated quoted legacy lines (sailor, Percy, Morgan and similar) are preserved as enemy replies rather than player speech, because in the old panel those lines were labels with odd speaker sense. Text is preserved; speaker sense is fixed.

- Mercy values for new acts are data for G2A to consume. Battle code was not edited (G2B must not), so in game effect is unverified until G2A wires act files.

