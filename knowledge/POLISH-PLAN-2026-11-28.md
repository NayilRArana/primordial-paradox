# Gameplay loop polish plan (2026-11-28)

Goal: polish the current loop (explore, fight, dodge, talk for mercy, items, shop) for the competition. Claude coordinates, critiques and checks; executors do the work; Meta Muse Ember (tools\meta_client.py) and Gemini (tools\ai_client.py, PP_AI_BACKEND=gemini) are used for design, critique and second opinions so the plan does not depend on Claude credits.

## Lanes (one owner per file set, never two writers on the same lines)
1. PATTERNS: missing enemy attack patterns. Owns data/patterns/all.json, pp_dodge_recipe, pp_dodge_arena, enemy bullet sprites (art\make_bullets_soul.py). Enemies with no pattern: rat, gull, wave, knot, slime, whistle ring, rum bottle, cutlass (design in knowledge\BULLETS-AND-SOUL-2026-11-28.md).
2. MERCY: typing with the keyboard in the TALK command does not raise the mercy meter. Owns pp_talk_live, the talk and mercy code in pp_battle_commands, and its tests.
3. ITEMS: more funny alcohol and drug items for sale (tone: comic, safe for the competition, no real instructions). Owns data/items*, shop data, item art.
4. STATUS: status effects are not working in battle. Owns the status effect GML (pp_battle_director status parts), data/status*.

## Rules for every executor
- Back up any edited file as <name>.bak-20261128-<lane> first.
- Small localized edits (another lane may be editing the same file elsewhere); re-read before each edit.
- Compile lock: mkdir D:\Temp\pp-build.lock before any Igor build, remove after. Build command that works: Igor --of=<zip> -- Windows PackageZip (icon step error is harmless; data.win and exe are produced).
- Use muse-ember (chat for design and copy, vision for critique) at least 3 times per lane and log calls to knowledge\polish_ember_log_<lane>.md. Use Gemini for one independent review per lane.
- No em dashes or en dashes; never read credentials.
- Report: what changed, how it was verified, what is left.
