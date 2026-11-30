# The TALK turn count, and the S6 voice turn (card t_770c838e)

Judge card: `output/judge_cards/2026-11-13/fix-05.md`. Related cards: `t_785b61f0` (the capture), `t_ee178652` (W2
LIVE-TALK, the tape). Written 2026-11-12.

## The Percy scene itself, and where the shot comes from

The card asks for the turn in the Percy scene, so that half is checked against `data/encounters/all.json`:

* `percy` carries `talk_mercy` of soften 50, nudge 35, setback 20, none 35, `trust_per_talk` 2, and the spare flags
  `percy_spared` plus `demo_complete`. Two soften talks fill the meter, so talking can end that fight.
* The tape now holds `percy_storm` (`Percy. Why did you call the storm?`) and the authored exchange for it, so the
  panel's SAY IT YOURSELF entry answers a spoken question in that fight with a written reply, verdict `persuaded`.

What the capture records is still the deck TALK fight against `navy_sailors`, not the quay fight: that is the take the
S6 shot has always been cut from (`knowledge/S6-OFFLINE-STAGE-2026-11-11.md`), and there is no percy capture tool in
`tools/`. So the spoken turn appears in S6 through the fight the video already shows, with the Percy rows waiting for
the fight the script names. A take of the quay fight is a separate piece of work and belongs to `t_785b61f0`, the recut
card, not here.

## What the card asked

The panel said the S6 talk shows too few turns on screen. The number the judge quotes, `talk_turns_onscreen`, read 3
and was labelled `inferred`, because it was read off the shot table's plan and no file recorded what a finished
capture actually showed.

## What this build now does

**One line per reply board.** `pp_talk_turn_shown(state, kind, speaker_id)` lives in
`game/scripts/pp_battle_text/pp_battle_text.gml` and writes

```
PP: talk shown, turn <n>, via <kind>, npc <speaker>
```

It is called at the moment a reply board is handed to the screen, from all four doors a TALK turn can come through:

| door | file | call |
| --- | --- | --- |
| authored pick | `pp_battle_text.gml` | `pp_talk_turn_shown(_battle, "pick", pp_talk_enemy_id(_battle))` |
| live box answer | `pp_talk_live.gml` | `pp_talk_turn_shown(_battle, "live", pp_talk_enemy_id(_battle))` |
| scene answer | `pp_talk_persona.gml` | `pp_talk_turn_shown(_state, "scene", _state.scene_npc)` |
| persona answer | `pp_talk_persona.gml` | `pp_talk_turn_shown(_state, "persona", _state.persona)` |

The counter is per fight (`_state.talk_shown`), so the turn number in the line is the fight's own count, not a global.

**The capture holds the voice key.** `tools/capture_talk_fight.py` now plans four talk turns, not three: after the three
authored picks it moves to the panel's last entry (SAY IT YOURSELF), confirms it, holds `f5` for
`MIC_VOICE_HOLD_S` = 1.2 s, and sends. The hold is 72 steps at 60, over the box's own `voice.hold_steps_min` of 15, and
the boot's voice is 24000 Hz, so a hold that is too short is refused with the low blip and the turn never happens. If
the engine hands no recording buffer back, the capture types the same line the tape's first transcript carries, so the
two legs of one turn reach the same recorded answer.

Measured in the project's own Python mirror (`tools/talk_live.py`), not in the game: the Percy voice turn fills the box
with `Percy. Why did you call the storm?`, then answers through the tape's authored row with verdict `persuaded`,
`source: replay`, `delta 20`, will 60 to 80, no socket opened.

**The count is measured, and the plan is kept as its own number.** `tools/receipts.py` now issues two rows:

* `meta.talk_turns_onscreen`, measured from `build/first_fight_talk_game.log`, the take's own log. The needle is named:
  `PP: talk shown` when the log has it, `PP: talk pick` for a recording made before the line existed.
* `meta.talk_turns_planned`, inferred from the S6 rows of `knowledge/DEMO-SCRIPT.md` that show a talk reply.

Two numbers, because a plan and a measurement disagreeing is information. The old single row relabelled the plan as
measured, which is the thing the judge card complains about underneath the count itself.

## What is measured right now, and what is owed

`python tools/capture_talk_fight.py --check` on the evidence already on disk (recording of 2026-10-24, 73.80 s):

* `talk_turns_in_log`: onscreen 3, expected 4, needle `PP: talk pick`. **Not met.**
* `talk_commands_in_log`: 3 talk, 0 fight, expects 4. **Not met.**
* `talk_picks_in_log`: 3 authored picks, 0 live picks, mercy ladder 20, 40, 60 as the encounter declares. Mercy half met.
* `spare_result_in_sample` and `spare_at_full_health_in_log`: **not met, and not because of this card.** The recording's
  enemy carries 15 hp; `data/enemies` now declares 24, so a spare at the recorded moment sits under today's threshold.

The report of that check is written to `output/first_fight_talk_verify_failed.json`. The passing evidence file
`output/first_fight_talk_verify.json` is **unchanged** (sha256 f00651e339a70c8a...) because a failed check now writes
beside the evidence instead of over it. That guard exists because running `--check` against a recording made before a
new requirement used to replace the only record of what the take showed.

So the growth the card asks for is not in the evidence yet: it is in the build and in the plan, and the next capture is
the thing that turns 3 into 4. That run needs a quiet desktop (the recorder and the window are real) and about 80
seconds of fight.

## Two defects found on the way, and fixed

1. `tools/capture_talk_fight.py` read `play_demo.FFMPEG`, which is a lazy module global that stays `None` until
   `ffmpeg_path()` fills it. Every `--check` therefore died with `TypeError: expected str, bytes or os.PathLike, not
   NoneType` before scoring a single number. The picture checks now call `play_demo.ffmpeg_path()`.
2. `print_report` ended with `P: wrote <VERIFY_PATH>` whatever had actually been written, which made a failed check look
   like it had rewritten the evidence. It now prints the file the report names.

## Tests

`tests/test_talk_turns.py`, 13 tests, all window free: the shown line parses; a recording without it is counted by its
pick lines and names that needle; a recording with it counts four turns and names the spoken one; an empty log counts
zero; the hold clears both the box's step floor and its buffer wait; the typed fallback spells the tape's first
transcript; the key names exist in `capture_title.KEY_CODES`; the emitter is defined once and called from all four
doors; the Percy hear row and exchange are one line; the Percy data can be won by talking inside four turns; the answer
obeys the judge's own verdict to delta map and the font's alphabet; a failed check writes beside the evidence; the
picture checks ask for ffmpeg through the getter.

Full run on this machine: `tests/test_talk_turns.py tests/test_talk_live.py tests/test_receipts.py` = 68 passed. The
talk and receipt neighbourhood together, `247 passed` in 62 s. The whole suite, `2800 passed` with 8 failures that are
all older than this card and none of them in the talk lane: `test_build_inputs` and `test_project` fail because the
commit lacks build inputs (the voice ogg files are uncommitted in a tree of 1034 staged files), `test_models_used` on an
uncommitted receipt, `test_counterpoint_z3` on a raw core it expected minimal, and two `test_silhouette_cut` tests on a
temp path. `check_data` all files pass, `sync_data --check` mirror current at 89 files, `check_font_coverage` PASS.

## Not done, stated because it is visible

* No capture was recorded in this run. The count in the evidence stays 3 until one is.
* The GML was not compiled here; no GameMaker build ran. The emitter and its four call sites were checked for balanced
  braces and unique definitions (160 functions across the three talk scripts, no duplicate name), which is a shape
  check, not a compile.
* `data/receipts/meta_receipts.jsonl` grew by the two new rows. The older single-row receipt is left in the ledger as
  history; `check_receipts` notes that two receipts name sources that changed after they were written.
* Nothing was committed.
