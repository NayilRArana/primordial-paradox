# MERCY lane Ember log 2026-11-28

Calls via meta_client.chat (muse-ember-1.0):
1. Offline tone keyword rules (kind, hostile, calm phrases). Used, extended by hand with game words.
2. Per enemy reaction lines (warm, nudge, flat, angry) for 10 enemy ids. Used after cleaning 5 typos and the 28 column cap.
3. Critique of the scoring rules. See below.

**Top 5 Exploits / Unfair Zeroes**

**1. Negation gaming:** "not" 2 words before *any* hostile word negates it. `not murder, kill, hate everyone` = safe. 
*Fix:* Require negation to be syntactically linked to that hostile word, or blacklist negated hostile phrases, max 1 negation effect.

**2. Kindness stacking:** 1 kind word = +5, repeated endlessly. `kind kind kind please` spams mercy.
*Fix:* Cap per-line score, count each category once, require varied content, diminishing returns.

**3. Keyword stuffing:** 2+ weak keywords = +20. List topics: `tired sad tired sad` triggers without empathy.
*Fix:* Require a kind/calm phrase *plus* keyword in same clause, penalize repetition, limit unique keyword credit.

**4. Hostile false positives:** "kill time", "hate the rain", "dead tired" = -10 angered, unfair zero. No context.
*Fix:* Whitelist idioms, use phrase-level hostile detection, add appeal/retry with explanation instead of instant fail.

**5. Order/hostile veto:** One hostile word anywhere overrides all kindness, even "I don't hate you, I used to think..." after apology. 
*Fix:* Score net sentiment, allow negated/apologetic hostile words to be offset, weight recency/final stance, not absolute veto.

## Gemini review
Two ai_client calls (PP_AI_BACKEND=gemini) timed out after 100s and 90s on this machine; no independent review text was obtained. Re-run: python toolsi_client.py with a review prompt. Ember critique (call 3) was applied: unique words only, negation window 2.
