# Story rewrite call log, 2026-11-29

Driver: scratchpad draft.py (PP_AI_BACKEND=meta, muse-ember-1.0, meta_client.chat). Each call got the canon (knowledge/STORY-REWRITE-2026-11-29.md), a bible extract, hard limits (28 columns, pages, ids) and the current text, and asked for variants A and B.

## Ember calls (10 total: 5 first pass, 2 retries, 1 critique, 2 empty/unparsed counted in the 7 drafting calls)
- Call A (opening c_*, drive_*, say_door_*, ship_*): returned. Adopted: structure of the radio and sign lines; rejected: its de-contracted stiff English ("I cannot", "Do not go") and 19 over-length lines in A, 66 in B. Merged by hand with contractions.
- Call B (quay and Morgan), retry with escape instruction: unparsable JSON both times (inner quotes). Not adopted; text written by hand from canon.
- Call C (Percy and bridge): returned the current text almost unchanged. Rejected; rewritten by hand.
- Call D (six side enemies, sailor, hound): returned. Adopted: "You offer a few words" style plain action lines, "fears a closed lid", rope and wave plain endings. Rejected: filler such as "freely", "quite happy".
- Call E (Wessex): unparsable JSON both times. Rewritten by hand.
- Call F (talk lines): not sent to Ember (budget); reactions rewritten by hand from the same canon.
- Critique call (muse-ember, whole merged set, ~6k chars). Adopted: unify "Who said my name" (Zander never says it) to "Who are you?"; one gag only in the dock office (dropped the dry pen); Morgan no longer says STATE YOUR NAME (that is Percy's); veil ask no longer repeated in phase 2; hatch repeats reduced; desk under window versus facing wall reconciled; "her things" made "my wife's things"; Tuesday gag replaced. Rejected: its note that freed Percy is all caps (he is not; the text is lower case), the clipboard repeat (kept one).

## Gemini calls
2 attempts (tools/ai_client.py, PP_AI_BACKEND=gemini, 55 to 75 s limit): both timed out. Skipped per instructions; Ember did the independent critique instead.
