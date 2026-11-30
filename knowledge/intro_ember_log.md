# Intro polish Ember log, 2026-11-29

Driver: scratchpad ask.py (PP_AI_BACKEND=meta, muse-ember-1.0, meta_client.chat). Method: plain text numbered list, no JSON, tone examples from the crawl and the best c_* lines, contractions asked for, 26 to 30 column limits stated. Four calls, all returned usable text (no JSON failures this time).

- Call 1 (crawl, 3 full versions): adopted "NOBODY CAME BACK FOR THEM" (from "NO ONE CAME TO COLLECT THEM"), "THE BOY HE RAISED" for the father figure beat, and the idea of a missing report ("NOBODY HAS FILED A REPORT", from "NO ONE LOGGED THE DAMAGE"). Rejected: "PAPERWORK IS ALSO SPEEDING UP", "STORAGE WAS CHEAPER", named Konrad and Zander in the crawl (the crawl names no one), "HE SAYS HE KNOWS THE WAY" (not in canon).
- Call 2 (car park: engine, bags, door, Urien call, Konrad refuses): adopted "Konrad, it's a car park" shape and "Door's right there"; kept "Two minutes, in this wind?" (ours was better). Rejected: Urien calling "Konrad! Zander!" (he does not know their names), "Sorry, lads!", Konrad "No." / "I won't help" (too blunt; we use the calm "We have our own bags.").
- Call 3 (Urien's bag, Zander offers, Konrad says get in, quay arrival): adopted "I'll explain on the road" and "We're driving south" for Konrad's keys line; "Two minutes" for Zander. Rejected: "You didn't listen" (adds a past quarrel not in canon), "Look. There's the quay" (redundant).
- Call 4 (quay lines, Konrad vanishing, skip hint wording): adopted "Stay close" (shorter than "Stay close to me"). Rejected: "August, apparently" (it is October), "Marvellous" (Konrad is dry, not chirpy), "Press B to skip" (there is no B key; the hint is START (TAB) OR ESC: SKIP).

Column and glyph limits were checked by script (tests/test_intro_skip.py), not trusted from Ember. Edits applied by tools/apply_intro_polish_20261129.py, which touches only the listed ids.
