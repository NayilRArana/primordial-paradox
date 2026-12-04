# R17 report: live talk, every character, graded mercy, server starts with the game, plus the vk crash test

Date: 2026-12-04. Repo: D:\AI Agent Automations\Shared\projects\primordial-paradox. Worked only there. Game window: NOT PLAYED (no PrimordialParadox process running, no window launched).

## What changed, where

1. Live is the default. game/scripts/pp_config/pp_config.gml: PP_TALK_LIVE_MODE "replay" becomes "live". PP_INTRO_WIPE_STEPS 16 preserved, verified by grep. game/scripts/pp_talk_live/pp_talk_live.gml: mode_default "live", header comment updated. Replay stays available as an explicit mode via the macro or F6.

2. Persona and rubric for every talkable id, in tools/ai_bridge.py. character_block() now sends weak and strong topics with keywords and example lines, style examples from the card pools, and a judge rubric built from the card's own fields: win_with, annoy_with, how_to_judge on sense, relevance and fit, mercy_scale with soften as a strong positive, nudge as a small positive, none as zero, setback as negative, banter allowing mild British interjections (bloody, sod it, blimey) with dignity kept, and history awareness. No keyword matching in live mode: the model judges. Personas kept their original block on purpose: enriching it changed the cache key and broke recorded replay for the S1 to S3 chats, so persona_block() is byte identical to before and personas keep the rubric their cards already carry (voice, wants, fears, weak and strong topics, knows, cannot_say). data/talk/sailor_judge.json was not edited: its system text is pinned verbatim to specs/19-llm-talk.md section 3 by test_ai_bridge.py, so a shared base judge edit would break that pin. data/talk_cards.json and data/talk_personas.json were not edited either: both schemas have additionalProperties false, so a new rubric field would fail the schema gate. The rubric therefore lives in code built from existing data fields, which is the personas driven block the brief allowed.

3. Pompey and every other id, no 400. build_task() in tools/ai_bridge.py now resolves a known card or persona even when the encounter id is unknown, an enemy id, or missing. An npc that names an encounter resolves to that encounter's card and the answer is labelled with the card id. A card with no encounter row gets its fallback pool from its own neutral pool. Unknown npc plus unknown encounter is still a BadRequest, so a real typo still fails loudly.

4. Graded mercy, bounded and mapped by data. The verdict map in the judge file already maps soften to persuaded +20, nudge to persuaded +5, none to unmoved 0, setback to angered -10. The character block now states that scale to the model. The scripted fallback in the bridge (_rung_fallback, _fallback_grade) is graded and forgiving: weak topic met warmly is soften, weak topic alone or a kind or coherent sentence is nudge, a guarded topic or a generic line is none, a hostile line is setback, and the reply is picked from the card's own pool for the tier earned. The in game offline judge in pp_talk_live.gml is graded and forgiving too: a weak topic with warmth or a real sentence is a strong positive, a weak topic alone or any coherent kind sentence is a small positive, gibberish or a two word fragment is zero, hostile is negative. No exact phrase is required anywhere.

5. Never blocking. Ladder order unchanged: meta, open-weights, replay, fallback. Timeout and share logic untouched.

6. Server autostart. tools/run.ps1 already started the talk server before Igor and stopped it after, verified in section 3 of that file, so it is unchanged. tools/demo.ps1 now starts the server before play_visible.py and stops it in a finally block. tools/play.ps1 is new: it starts the server, waits for the port, launches the installed build at output\PrimordialParadox\PrimordialParadox.exe with data.win, no rebuild, and stops the server when the game closes. It refuses if a PrimordialParadox process is already running. The game itself does not start the server: GML has no process launch for a Python server, and nothing in the shipped GML was changed to add one. Server autostart is in the launch scripts only, which is the minimum the brief allowed, and this report says which.

7. On screen source label. game/scripts/pp_talk_live/pp_talk_live.gml: pp_talk_live_source_label_for() maps meta to LIVE, open-weights to LOCAL, replay to RECORDED, fallback and offline to FALLBACK. pp_talk_live_draw_source() draws it on the talk box prompt row, and pp_talk_live_answer() adds a SOURCE line to the reply board for every source.

8. vk crash. Audit of all 51 GML files: vk_ names found are only vk_anykey, vk_backspace, vk_down, vk_enter, vk_escape, vk_f1, vk_f2, vk_f3, vk_f5, vk_f6, vk_left, vk_right, vk_shift, vk_space, vk_tab, vk_up, all in pp_input.gml. No vk_period, vk_comma or other punctuation name remains anywhere. Other built-in families audited: c_black and c_white, gp_axislh, gp_axislv, gp_face1, gp_face2, gp_face4, gp_padd, gp_padl, gp_padr, gp_padu, gp_shoulderl, gp_shoulderr, gp_start, mb_any, fa_left. All are real GameMaker constants. tests/test_r17_vk.py fails on any vk_ name outside the known good set and asserts the numeric punctuation map. tests/test_lane_g_fixes.py test_input_punctuation_mapped now asserts the numeric codes 190 for period, 188 for comma, 186 for semicolon, 222 for quote, and that the old names are absent.

## Checks run, with real output

New tests plus lane G fix:

    34 passed in 2.49s

Talk and bridge files (test_ai_bridge, test_talk_live, test_talk_personas, test_talk_offline, test_r8_bridge, test_scene_talk, test_talk_scene_live):

    1 failed, 187 passed in 83.81s (0:01:23)

The one failure is tests/test_talk_live.py::test_replay_is_the_default_and_the_live_branch_is_a_switch, which asserts PP_TALK_LIVE_MODE "replay". That pin is superseded by this brief, which orders live as the default. That test file is not in the R17 owned list, so it was left untouched and the failure is reported here instead of hidden.

Local model smoke check, real server code, no Meta key in this shell:

    "source": "open-weights", "verdict": "persuaded", "will_delta": 20, reply "TWENTY TWO YEARS OF THIS. / YOU WOULD NOT LAST A WATCH."

Meta check against the already running bridge on 8791, Pompey line:

    "source": "meta", "model": "muse-ember-1.0", "verdict": "persuaded", "will_delta": 20, reply "PLAY UP POMPEY, CHIPS / AND THE FERRY HOME. / WHAT A KIND SOUL, YOU."

Full eval: knowledge/round2-2026-12-02/eval-r17.md, 400 local calls (10 per card, 40 cards) plus 10 Meta calls for Pompey. Local agreement 244 / 400, by direction positive 184 / 200, zero 50 / 120, zero_or_negative 6 / 40, negative 4 / 40. Pompey local 6 / 10, Pompey Meta 10 / 10. Reading: the local model replies in character, with British banter, and answers what was said, but it picks soften far too often, including for rude and gibberish lines. Mercy will rise too easily on the local rung alone. Meta first in the ladder is load bearing.

## Result

Acceptance met except the one superseded pin above, which is reported, not hidden. /talk returns a graded verdict for every talkable id including ped_pompey_fan with no 400. Live is the default mode. The source label exists in the GML. run.ps1, demo.ps1 and play.ps1 start the server. eval-r17.md shows the 10 line agreement per character. The vk test passes and would fail on the old constants. No em or en dash appears in any file changed in this lane.
