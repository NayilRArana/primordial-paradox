Team G3 manifest (2026-12-17): offline free type ACT engine.
Integrator: register the two resources below in PrimordialParadox.yyp (never edited by G3), in the same
shape as the neighbouring entries. Data files need no .yyp entry beyond the included-files copy that
sync_data.py already performs for datafiles (verify _nlu_weights.json rides along; both copies exist).

1) Script resource:
{
  "id": {
    "name": "pp_act_freetype",
    "path": "scripts/pp_act_freetype/pp_act_freetype.yy"
  }
}
File: game/scripts/pp_act_freetype/pp_act_freetype.yy (+ pp_act_freetype.gml beside it)

2) Object resource:
{
  "id": {
    "name": "obj_pp_act_freetype",
    "path": "objects/obj_pp_act_freetype/obj_pp_act_freetype.yy"
  }
}
Files: game/objects/obj_pp_act_freetype/obj_pp_act_freetype.yy, Create_0.gml, Step_0.gml, Draw_0.gml

Contract for G2A (battle menu, not edited by G3):
- Entry point: scr_act_freetype_open(enemy_id, actor). Call it when the player picks ACT then "Type...".
  It creates obj_pp_act_freetype, which owns input (keyboard_string, max 60 chars, Enter submits,
  Escape cancels), draws the echo and the enemy reply, then destroys itself.
- Read global.pp_act_freetype_result after submit. Fields: submitted, cancelled, enemy_id, actor,
  raw_text, corrected_text, intent, confidence, kind ("action"|"talk"), sentiment, entities (names),
  matched_act_id, matched_act_label, low_confidence, is_repeat, mercy_delta (already clamped to
  -15..15), mercy_after, mercy_max, echo_line, reply_line, greentext.
- Apply mercy_delta to the battle mercy meter (the bot also tracks its own mercy_after in 0..100).
  Set flags from matched_act_id if the act carries flags.
- Optional at battle start: scr_act_freetype_reset(enemy_id) clears that enemy bot memory.
- Pure headless path (no UI object): scr_act_freetype_submit(enemy_id, actor, raw_text) returns the
  same result struct. pp_act_ft_selftest() runs six sample lines and returns a report string.

Data files created:
- game/datafiles/encounters/act/_nlu_weights.json and data/encounters/act/_nlu_weights.json
  (identical, 1.7 MB; regenerate with: python tools/act_nlu/train.py)
- tools/act_nlu/train.py, tools/act_nlu/test_parity.py, tools/act_nlu/eval_inputs.json,
  tools/act_nlu/eval_report.json, tools/act_nlu/sample_acts/ (gull, deck_rat, navy_sailor, _party)

Notes for the integrator:
- Greentext (lines starting with ">") is both drawn in NES $2A green (#58d854) and classified as
  action kind, per the team brief. The ">" glyph is drawn as two short lines because the font sheet
  has no ">" frame; this is the one tinted text draw in the game, kept inside pp_act_freetype.
- HTML5: input uses keyboard_string only. No network, no LLM call at runtime anywhere in this lane.
- If a checker refuses the tinted font draw or the new data file kind, those two spots are the ones
  to allowlist; everything else goes through pp_font_draw and pp_data_json like the rest of the game.
