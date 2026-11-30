# DEMO-INTEGRATION, 2026-11-01: the 180 s take plays both wins, the save and the defeat again

Card t_866814e6 (child of t_785b61f0), the one that integrates the demo lanes' work into a single take.
Everything below was run in this checkout; nothing here is a claim about a recorded video, because no video was
recorded (the idle gate, below).

## What was wrong at the start of this card

Two lanes had built the S6 beats and a third had recut the take, and the three did not fit one table:

1. `data/demo/shot_table.json`'s `full` table played a 253.5 s take (Morgan at the gate, the deck watch, Percy in his
   office) with no defeat in it. DEMO-SCRIPT section 1 and section 3 write 180.00 s, and the card, the pitch and the
   band (170 to 190 s) all want that one.
2. The 180 s take on disk before the 253.5 s recut (`knowledge/SHOT-TABLE-2026-11-01.md`) ended in the game over, but
   `data/maps/all.json` no longer carried the fight trigger it was written against, because the three fight lane had
   removed the deck's second trigger and made the hound data only.
3. **No fight in the slice can be lost.** Percy's own scene walks him off at 20 hp (a flag, not a loss), and the
   sailor and the hound hit for 2 against a 20 hp party, which is ten turns. DEMO-SCRIPT N1 says exactly this and
   says the take needs a forced defeat; it also says the script does not invent a key for it.

## What changed

### The data (two map triggers, one encounter row)

- `data/maps/all.json`, `ship_small`: the hound's fight trigger is back at (6,7), east of the deck watch at (4,7).
  A second trigger, not a replacement: the talk fight is still the first thing east of the door.
- `data/maps/all.json`, `ship_cabin`: a battle trigger at (7,4) naming the new encounter. (1,7) is still the way back
  to the deck, (7,3) is still the lore stop and (7,2) is still the rematch.
- `data/encounters/all.json`: a new row, `deck_collapse`, "The Officer's Cabin", enemy `percy`, background
  `ship_office`, music PP-06, all three win dialogues and the lose dialogue pointed at `battle_lose` (which has no
  pages, so nothing is ever drawn from it), `flags_on_kill` and `flags_on_spare` empty, `pacing.turns` 0, and
  `forced_defeat: true`.

### The engine (six lines, one place)

`game/scripts/pp_battle_director/pp_battle_director.gml`, `pp_battle_step_intro`, before the intro flash:

```
if (_battle.phase_steps == 1 && variable_struct_exists(_battle.encounter, "forced_defeat")
    && _battle.encounter.forced_defeat) {
    _battle.actor.hp = 0;
    _battle.defeated = true;
    pp_battle_enter_result(_battle);
    return;
}
```

Why this shape and not a key: DEMO-SCRIPT N1 asks for "the defeat key or the defeat hook R27 lands", and R27's
defeat path already exists (`pp_battle_enter_result` to `PPBattlePhase.result`, the 12 step fade, the static card,
`pp_battle_continue`, `pp_save_apply`). A key would need a VK, a binding and a player who can press it by accident;
this adds no second defeat path at all, and every encounter row without the field reaches the step it always did
(the read is behind `variable_struct_exists`, so no other row can throw). The row names Percy because that is where
the take presses it and because the card's own line is the enemy's name plus "stands over you".

### The take (`data/demo/run_002.json`, 106 events, 180.0 s)

The front (title, crawl, drive, gate, dock office, boarding, deck watch) is the file's own, unchanged except that
Morgan's gate fight is not in it: everything from the office on moves up by that block's length, 2,600 steps. The
tail is rebuilt and every hold in it was measured with `tools/walker_bot.py` on the shipped collision, printed by
the probe below:

| Beat | Clock | What happens |
| --- | --- | --- |
| S6.1 the deck watch | 77.00 to 122.92 | TALK, TALK, TALK to mercy 60, SPARE, the peaceful end |
| S6.2 the hound | 122.92 to 135.75 | right 19 to (6,7), one FIGHT on a 2 hp enemy, the kill |
| S6.3 the ship's log | 135.75 to 148.83 | left 21 and up 7 to the doorway, four pages, the hero walked to (3,2), the save |
| S6.4 the office, the defeat, the card, CONTINUE | 148.83 to 180.00 | down 49, right 112, up 7 and right 7 to the cabin door, up 49 and right 42 and down 21 to (7,4), the forced defeat, the 12 step fade, the card held 4.5 s, CONTINUE, and the loaded deck moving one tile |

Measured on the plan:

- `python tools/play_demo.py --shot-table full --dry-run` -> exit 0, `12 rows, 179.99 s (tolerance 1.00 s, take band
  170.0 to 190.0 s)`, `run_002: 106 events, 180.0 s, 60 fps`, last beat `d08` at 176.00 s.
- The longest gap between two beats that is not a designed shot is 5.50 s (the game over card, held between the
  frame's own line and the CONTINUE press). No ten second window of the plan carries zero beats.

## The measurement that made the walk numbers real

`probe_tail_walks.py` (in this card's workspace) steps `tools/walker_bot.py` over the shipped collision rows and
mirrors `pp_overworld_confirm_target` (far edge, then the tile ahead, then underfoot):

```
right 19 from (4,7)                  -> (6,7)   confirm reaches deck_hound
left 21 + up 7 from (6,7)            -> (3,6)   confirm reaches ship_log
up 49 + right 42 + down 21 from (2,7) -> (7,4)   confirm reaches deck_collapse
   down 14 lands on (7,3) (the lore stop) and down 7 on (7,2) (the rematch), which is why the hold is 21
down 49 + right 112 + up 7 + right 7 from (3,2) -> (17,7) facing east, confirm reaches the cabin map trigger
```

## The table split, and why the 253.5 s take was not thrown away

`shot_table.json` now carries four tables: `full` (180.0 s, `data/demo/run_002.json`, the twelve rows above),
`full-three` (253.5 s, `data/demo/run_three.json`, Morgan and Percy included), and the two single path takes
(`talk-win`, `command-win`) unchanged. The 253.5 s take is a real, validated take with work behind it; it is just not
the submission, because the pitch has 180 s.

## The one editorial deviation, stated plainly

DEMO-SCRIPT section 1 budgets S4 at 40.00 s and S6 at 66.97 s. The shipped build spends **16.53 s in S4 and 103.00 s
in S6**, and the total is still 180.00 s. Two measured facts cause it:

- the arrival spawn is now the checkpoint itself (card t_7baa8fb4), so the town walk S4 was budgeted for is not in the
  route any more;
- the TALK fight is 46.33 s on screen (three replies, three enemy turns, the hint lines), not the 30 s S6.1 is
  budgeted, and S6 also has to carry the hound, the log and the whole defeat beat.

The table's rows are the times the beats actually take, and the beats are the script's own; padding S4 back to 40 s
would put 23 seconds of a standing hero on screen, which is the still frame the panel already marked down.

## Tests

`tests/test_demo_shots.py` (43 pins with `test_demo_paths.py`, all passing):

- the deck carries exactly the watch and the hound, once each, in that order west to east;
- the cabin carries exactly one forced-defeat door, at (7,4), not once, so a replay can reach the card again;
- the forced-defeat row and the six director lines are pinned together, both directions;
- `full` is 180.0 s, 10,800 steps, band 170.0 to 190.0, twelve rows, and its markers are all `BEAT_CUES` rows;
- the script's tail is `d01` press, `PP: fight result defeat`, `PP: game over frame`, a held CONTINUE press,
  `PP: game over, CONTINUE restored the last save`, a hold and the last beat inside 5 s of the end;
- `full-three` still plays `data/demo/run_three.json` at 253.5 s and still asks for Morgan and Percy.

## NOT measured, and it must be said

- **No video.** `python tools/play_demo.py --shot-table full` was not run: this session opens no window and the idle
  gate refuses while a desktop automation runs. So the beats above are the plan and the log lines are the game's own
  code paths, not a recording.
- **The forced-defeat hook has not been executed by the game.** It is source checked (the pin reads the six lines),
  and it calls the same function the defeat path already calls, but no run has put the card on screen through it.
  The first recorded take is its test.
- The cabin door's transition is planned at 5 s of margin; if the load is faster the hero stands still for the
  difference, and if it is slower the marker-driven presses after it absorb it.
