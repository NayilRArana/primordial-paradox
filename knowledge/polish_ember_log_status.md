
## Call balance (chat, 2026-11-28)

Prompt:  (first three letters plus turns left). Apply, tick and wear-off each print a line.   Critique these status rules for balance. For each id say too strong, too weak or fine, and give ONE number to change. Under 250 words.

Reply:

| ID | Verdict | One change |
|---|---|---|
| **tipsy** | Too strong on enemy | 50% ,†’ **75% hit damage** |
| **drunk** | Too strong on enemy; too weak distinction from tipsy | duration 3 ,†’ **2 turns** |
| **high** | Too strong on enemy; party effect is unplayable | party swap 50% ,†’ **25%** |
| **hungover** | Too strong on party, too weak on enemy; duplicates poison | 2 HP ,†’ **1 HP** |
| **poison** | Too weak vs 20-60 HP enemies: 4 total damage | 1 HP ,†’ **2 HP** |
| **regen** | Too strong | 2 HP ,†’ **1 HP** or duration 3 ,†’ 2 |
| **snow** | Far too strong: free second round doubles party DPS | duration 2 ,†’ **1 turn** |
| **charm** | Too strong, strictly outclasses blind | duration 2 ,†’ **1 turn** |
| **blind** | Fine | duration 1 ,†’ **1 turn** (no change, use as charm baseline) |

Notes: 2-8 enemy damage means 50-60% reduction / 25-50% whiffs for 3 turns removes most threat from a 20-60 HP fight, making mercy trivial. Conversely 1-2 HP/round ticks are <10% of enemy HP but 8-11% of party HP per round. Snow and charm are fight-ending tempo effects and should be single-use, not multi-turn.

## Call clarity (chat, 2026-11-28)

Prompt: ns (TIP3, HIG2) and one log line? Suggest a better one line log text for apply and for wear-off for tipsy, high, snow and charm in a funny British tone, no real drug instructions, safe for a competition. Under 250 words.

Reply:

**Critique: No.**

`TIP3 HIG1` tells you *something* is counting down, not what it does, who it hits, or when it ends. Tipsy/drunk/high blur together, Snow looks like a weather debuff, and Charm could be a buff. One apply line helps, but if you miss the log scroll, you're back to guessing abbreviations under pressure in the bullet box.

Better: keep the tag for space, but make the log self-contained: **[Who] [What happens] [How long]** on apply, and **[Name] wore off - back to normal** on wear-off.

### New lines

**Tipsy (3 turns)**
Apply (party): `You're TIPSY (3): your SOUL wobbles at half speed!`
Apply (enemy): `The foe is TIPSY (3): its hits hurt half as much!`
Wear-off: `Tipsy wore off. Steady on, now.`

**High (3 turns)**
Apply (party): `You're HIGH (3): commands may swap for another!`
Apply (enemy): `The foe is HIGH (3): it may whiff its attack!`
Wear-off: `High wore off. Back to choosing your own moves.`

**Snow (2 turns, party only)**
Apply: `SNOW (2): you get a second turn before the enemy acts!`
Wear-off: `Snow melted. One turn each again.`

**Charm (2 turns, enemy only)**
Apply: `The foe is CHARMED (2): it will swoon and skip its attack!`
Wear-off: `Charm wore off. The foe's back to being cross.`

All effects in plain English, no drug how-to, just silly British states of wobble and swoon.

## Call edge_cases (chat, 2026-11-28)

Prompt: int a line.   List the 5 most likely edge cases or exploits in these rules (stacking, refresh, snow double round with items, charm plus blind, healing at 1 HP, boss immunity) and a one line fix for each. Under 250 words.

Reply:

5 edge cases in these rules, with one-line fixes:

**1. Stacking / re-application**
Re-applying `poison`, `hungover`, `tipsy`, or `drunk` before expiry could stack damage or refresh duration indefinitely, stacking to absurd values.
*Fix:* Re-applying the same id refreshes to its full `duration_turns` but never stacks.

**2. Snow double-round exploit**
`haven`/`snow` gives a second full command round before the enemy acts ,,, chain-reapplying it, plus items/cures, creates infinite free turns and infinite TALK/SPARE/ITEM loops.
*Fix:* Snow cannot be re-applied while active, and does not extend; a maximum of one extra round per 2 turns.

**3. Charm + Blind overlap**
`charm` (2 turns) and `blind` (1 turn) both skip the enemy attack ,,, applying both wastes one, and desynced expiry lets a second skip stack unexpectedly.
*Fix:* Charm and blind are mutually exclusive: applying one replaces the other, both only ever cause one skip per round.

**4. Poison/Hungover at 1 HP**
Both tick ,,œnever below 1 HP,,, so a poisoned party member at 1 HP can never die from it, enabling safe infinite grinding with regen/healing turns ordered after the tick ,,, net healing loop.
*Fix:* Tick order is fixed: poison/hungover first, then regen; poison/hungover can kill if applied while at 1 HP below a threshold, or cap at 1 HP only once.

**5. Boss immunity / ignored statuses**
`snow` and `regen` are silently ignored on enemies, and there is no boss flag ,,, charm/blind/drunk may permanently stun bosses, or high/drunk command-swapping on the party can soft-lock a scripted fight.
*Fix:* Add an optional `immune_to` list per enemy/boss in `status_effects.json`; immune statuses fail with a resist line instead of silently doing nothing.We ignore use_lines duration on item ignore

## Call code_review (chat, 2026-11-28)

Prompt: code review of commit_action, high_swap, end_round, tick_effects.

Reply:

**Findings**

1. **Caller array is mutated:** `var _lines = _prefix;` aliases the GML array, so every `array_push` alters the caller,,™s array and repeated calls duplicate dialogue.  
   **Fix:** `var _lines = []; array_copy(_lines, 0, _prefix, 0, array_length(_prefix));`

2. **Status ticks can never kill:** Both HP clamps use a minimum of `1`, so lethal poison/burn never finishes the battle and `pp_battle_end_round` never reaches a defeat condition.  
   **Fix:** Clamp HP to `0` during `hp_loss` ticks and check for actor/enemy defeat immediately after ticking.

3. **Ticks inflicted during ticking are delayed:** `_battle.effect_log` is cleared before `pp_battle_tick_effects`; anything logged during tick processing remains for the *next* round instead of appearing now.  
   **Fix:** Drain `_battle.effect_log` again after both tick calls and append those lines to `_lines`.

4. **Swap path may consume the turn without executing it:** After rewriting `_battle.action`, `pp_battle_commit_action` returns without calling `pp_battle_begin_action`; unless the queued `"do_action"` dialogue unconditionally re-enters execution, the swapped action, enemy phase, and `pp_battle_end_round` are skipped.  
   **Fix:** Set `_battle.action = _swap.to;` and fall through to `pp_battle_begin_action(_battle);` after queuing the swap line.

5. **Undefined status definitions leave residual state:** An unknown effect is removed from the list, but no expiry cleanup runs, so any derived modifiers/flags associated with that status can remain active indefinitely.  
   **Fix:** Before `array_delete(_list, i, 1);` for undefined definitions, invoke the same effect-removal/cleanup routine used for normal expiry.

### Verdict (Claude, lane STATUS)
Calls 1 to 3 applied: tipsy enemy 50 to 75 percent, drunk enemy 70, high swap 35, poison 2 HP for 3 turns, regen 2 turns, snow 1 turn, immune_to and hint lines added, wear-off kept. Rejected: charm to 1 turn (kept at 2, the item is rare and carries 2), charm and blind exclusivity (both skip once per round, no stacking harm), poison tick that can kill (design keeps the never below 1 rule). Gemini via toolsi_client.py timed out three times (read timeout, up to 240 s); no Gemini review was obtained.
