# R17 lane: live talk, every character, graded mercy, server starts with the game, plus the vk crash test

Repository: D:\AI Agent Automations\Shared\projects\primordial-paradox ; cd there first, work only there. No em or en dashes anywhere. Never read credentials, .env or auth files. No game window launch unless the guarded drivers allow it and no PrimordialParadox process is running; if refused, record NOT PLAYED and carry on.

Nayil verbatim (2026-12-04): "say it yourself with pompey.... the game appears to still want very specific responses to up the mercy meter. Lets get that improved; characters responses to what you are saying should make sense and mercy should go up accordingly to what you say and if it makes sense and is good for the situation." Order: "meta first, then local llm if thats not available; then recorded answer then scripted fallback"

Coordinator findings (verify them yourself, do not trust blindly):
- PP_TALK_LIVE_MODE is "replay" in game/scripts/pp_config/pp_config.gml line 13, so the server got no request from the Pompey fight.
- POST /talk for ped_pompey_fan returns HTTP 400: only the sailor judge exists in tools/ai_bridge.py.
- The bridge ladder in tools/ai_bridge.py already runs meta, open-weights, cache (replay), fallback. Keep that order. Do not add keyword matching in live mode.

Files you own (never edit anything else):
- game/scripts/pp_config/pp_config.gml (change the PP_TALK_LIVE_MODE default to live; PRESERVE the R15 PP_INTRO_WIPE_STEPS macro already in that file)
- game/scripts/pp_talk_live/pp_talk_live.gml (source label on screen: LIVE, LOCAL, RECORDED or FALLBACK, from the bridge answer source field; check what the GML already draws first)
- tools/ai_bridge.py (judge and persona handling for every talkable id)
- data/talk/sailor_judge.json (only if a shared base judge is the right shape; prefer new judge files per character or a personas driven block, your call, recorded in the report)
- data/talk_personas.json, data/talk_cards.json (personas and rubrics)
- data/talk_live_tape.json and data/ai_cache/ (only via the repo sync and cache tools, never by hand)
- tools/run.ps1, tools/demo.ps1 (start the talk server before the game)
- tools/play.ps1 (NEW: starts the talk server and the installed build in output\PrimordialParadox, no rebuild)
- tests/test_r17_talk.py (new), tests/test_r17_vk.py (new), tests/test_lane_g_fixes.py (fix test_input_punctuation_mapped which asserts the buggy vk_period constants)
- knowledge/round2-2026-12-02/REPORT-r17.md, knowledge/round2-2026-12-02/eval-r17.md

Work:
1. Live is the default. PP_TALK_LIVE_MODE default becomes live. Replay stays available as an explicit mode, not the default.
2. Persona and judging rubric for EVERY talkable enemy and NPC, built from data: who they are, mood, what would win or annoy them, banter tone with light British swearing, history aware (the bridge already passes scene and turn context, use it). Pompey fan must work. No keyword matching in live mode: the model judges sense, relevance and fit. The mercy change must be graded (strong positive, positive, zero, negative) on a bounded verdict scale mapped by data, and the reply must respond to what was actually said. Make the offline scripted fallback far more forgiving too (graded, not exact phrase match).
3. Never blocking: keep the existing timeout and rung order meta, local, recorded, scripted fallback.
4. Server autostart: tools/run.ps1 and tools/demo.ps1 start the talk server themselves, plus new tools/play.ps1 that starts the server and the installed build with no rebuild. The game must also be able to start it if missing, or at minimum the launch scripts must, and the report must say which.
5. On screen source label: the talk box shows whether the answer was LIVE, LOCAL, RECORDED or FALLBACK.
6. Evaluation: at least 10 free lines per character against the real server with the expected direction stated in advance, report the agreement count per character. Use Meta (key works in the art driver; check your shell first, if your shell has no key use the server process which already calls Meta, or record that) and the local model. Write eval-r17.md with the lines, the expected direction, the verdict, and the mercy delta.
7. vk crash: the coordinator already replaced vk_period, vk_comma and friends with numeric Windows codes in pp_input.gml (keep that). Add tests/test_r17_vk.py that fails on ANY undefined vk_ constant in all GML (build the known good list from real GameMaker constants used in the repo, or assert no vk_ name outside the known set). Fix tests/test_lane_g_fixes.py test_input_punctuation_mapped to assert the numeric codes and the characters they map to. Audit for other undefined built-in names in GML and list what you checked.
8. Run your new tests plus the talk and bridge test files. Report exact counts. Do not run the full suite (orchestrator does that).

Acceptance: /talk returns a graded verdict for every talkable id including ped_pompey_fan with no 400; live is the default mode; source label exists in the GML; run.ps1, demo.ps1 and play.ps1 start the server; eval-r17.md shows the 10 line agreement per character; vk test passes and would fail on the old constants; report quotes real command output.
