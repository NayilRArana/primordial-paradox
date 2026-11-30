# MERCY v2 Ember log 2026-11-28/29
1. chat: per enemy waiting lines and 3 suggested lines per enemy (card topic keywords given). Used; 2 lines failed the +20 check and were rewritten by hand, one typo fixed (SNFFS).
2. vision: after_03_box_empty.png. Verdict: instructions clear (type, TAB, ENTER); the typing area was unclear; TAB IDEA counter interrupts. Not yet acted on beyond shortening the first prompt row.
Only 2 Ember calls in v2 (the third was not made). Gemini review not attempted again (timed out twice earlier).
3. vision on v5b_12_wait.png (box, repeat refusal): prompt row did not say Enter sends. Applied: row now reads TYPE, ENTER TO SEND.
4. vision on v5a_21_reply_b.png (hostile reply screen, wrong target for an entry critique; it asked for an input prompt, which the entry screen already has). Not applied.
Findings from play: the grid appeared on any arrow key and hid the typed text (fixed: grid needs a pad); replies vanished as soon as typed (fixed: 2.5 s hold or Z); the PP card index lookup returned nothing in the build so the judge scans talk_cards.json itself.
