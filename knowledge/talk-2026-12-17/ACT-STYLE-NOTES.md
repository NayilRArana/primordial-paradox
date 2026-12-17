# ACT style notes, G2B, 2026-12-17

## What was opened

Repo sources, read before writing:
- C:\Users\naran\AppData\Local\Temp\claude\2bead3b50937fcb9\9475be60-6c28-4baf-860f-ed7f9420cd8f\scratchpad\pp_common.md (team brief and ACT DATA CONTRACT)
- PP\README.md (battle commands, TALK to mercy then SPARE, party built so far)
- PP\knowledge\pp-source-of-truth\README.md (built vs planned, Percy recruitment)
- PP\data\encounters\all.json (43 encounters, talk blocks, mercy_per_option 20, mercy_to_spare 60)
- PP\data\enemies\all.json (43 enemy rows, id, name, patterns, spare hints)
- PP\data\characters\party.json (Zander hero, Percy member; Konrad and Hadrian roster hooks)
- PP\data\talk_cards.json (45 cards: voice, wants, fears, weak_topics, strong_topics, pools)
- PP\data\dialogue\all.json (talk_* entries, the old authored TALK lines)
- PP\knowledge\CHARACTER-BIBLE.md (ages, gods, looks: Zander 19 student and Zeus, Percy 23 Royal Navy and Poseidon, Hadrian 27 data centre CEO and Hades, Konrad 47 AI research scientist and Kronos)
- PP\game\scripts\pp_config\pp_config.gml (PP_TEXT_CHARS 28, PP_BOX_W 240)
- PP\game\scripts\pp_dialogue\pp_dialogue.gml (word wrap at PP_TEXT_CHARS)
- PP\game\scripts\pp_battle_text\pp_battle_text.gml (lines over 28 are cut; soften reads mercy_per_option)
- PP\game\scripts\pp_battle_director\pp_battle_director.gml lines 2025 to 2039 (supported act flags: pattern_pool, attack_delta, skip_turn)

Web sources opened in full:
- https://teemo.dev/game-design/undertale/systems/overview-act-details (ACT kinds: spare condition, stat change, pure dialogue, stopping attacks; per enemy state, not generic niceness)
- https://deltarune.com/cheatsheet (ACT to 100 percent mercy then SPARE; party member actions and tired and pacify variants)
- https://shmuplations.com/mother/ (Itoi interview: almost no NPC repeats the same line, enemy battle messages vary by kind and count, modern ordinary setting over fantasy)

Web search results skimmed for the same points:
- Polygon interview with Toby Fox on sparing and personality (search result, not opened in full)
- Deltarune wiki Acting page (search result, paraphrased only for the mercy percent shape)

Pine: no pine_client.py exists under PP\tools, so the Pine research node was not used. This is recorded, not assumed.
Meta muse-ember-1.1: not called. Drafting from the talk cards was faster and free, and every line could be checked against card data. Recorded calls: 0, spend USD 0.

## Ten rules followed in every act file

1. One enemy, one want. Each act touches that enemy's stated want or weak topic from its talk card, never a generic compliment that could fit anyone.
2. The actor speaks like themselves. Zander blurts sincerely, Percy is clipped and naval, Hadrian is dry and exact, Konrad is patient and time aware. The same act text is never reused across party members.
3. Mix doing and saying. At least half the acts per enemy are action kind shown in asterisks, the rest are quoted talk lines, mirroring ACT as behaviour plus conversation.
4. Kindness is specific. Food, rest, names, tea, chips and quiet are offered because the card says that enemy wants them, not as universal tokens.
5. Wrong acts stay wrong out loud. Threats and mockery earn 0 or negative mercy and an enemy reply from the card strong pool. The game never rewards bullying as a shortcut.
6. Mercy scale matches the old numbers. Migrated acts keep the scaled value round(20 / 60 * 100) = 33 where the encounter carries mercy_per_option and mercy_to_spare; Percy migrated acts use his encounter talk_mercy soften 50 on a 100 scale, giving 50. New ordinary acts sit at 10 to 35, one key act per enemy sits above that, wrong acts sit at 0 or below.
7. Enemy replies stay in card voice. Replies are drawn or adapted from the card pools (weak, neutral, strong, rude, cheat) so a sailor stays flat, a gull stays loud, and Percy stays clipped in capitals in his base lines.
8. Absurd, never mean, never a meme. British understatement and polite absurdity, Itoi style sincerity about small things (a biscuit, a watch, a queue) rather than jokes at modern references.
9. Every line fits the box. Box width is 28 characters per row (PP_TEXT_CHARS). Enemy reply lines are 28 characters or fewer; longer player text wraps by word at 28 and contains no word longer than 28.
10. No dashes of the long kind, consistent names. No em dash or en dash anywhere in generated text. Party names are exactly Zander, Percy, Hadrian, Konrad. Skills talked about use each enemy's own nouns (chips, forms, mop, level, scarf) drawn from its card and spare hint.

## Paraphrase note

Study findings above are paraphrased in my own words. No Undertale, Deltarune or Mother script text is copied. Migrated lines come only from PP's own dialogue and talk card files.
