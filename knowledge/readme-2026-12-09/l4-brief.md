# L4 CURRENT ART brief, README refresh 2026-12-09

Goal: Offline renders of the current sprite sheets, portraits and maps from the files the game ships, for the README art style section and the cast.

Exact files you own (write only these): knowledge\readme-2026-12-09\art_current\* and knowledge\readme-2026-12-09\ART-LIST.md. Never write README.md, docs\screenshots\, AUDIT.md, CAPTURES.md, TESTS.md, BUILD.md, or shots\.

Work:
1. Render from game\sprites_src, assets\tiles, data\maps using tools\render_map_shot.py and similar tools. Cover: sprite sheets, portraits, and maps (high street, halls car park, quay, wessex lane and court if present).
2. Do NOT use tools\render_battle_visuals.py's party strip (REQUEST.md explains why: it draws all 4 rows and PERCY overlaps HP and WILL text; the game gates rows by the roster).
3. Check each picture with tools\nes_check.py where it applies. Record pass/fail per picture in ART-LIST.md.
4. ART-LIST.md: filename, source files rendered, tool and command, nes_check result, date.

Acceptance check: every file in art_current\ has a row in ART-LIST.md with source, command, and check result. No party strip render from render_battle_visuals.py.

Report path: knowledge\readme-2026-12-09\ART-LIST.md

Hard rules (copy from BRIEF.md):
- No em dashes or en dashes anywhere. Commas, colons, periods, parentheses.
- Never read, print or copy credentials, .env, auth.json or any file named *token*, *secret*, *credential*.
- No commits, pushes, posts, messages, purchases or anything that leaves this PC (model API calls through the project tools are allowed).
- Game windows only through the guarded drivers; never stop or pause Codex; never two game processes. This lane is offline: do not launch the game.
- Never reset, checkout, stash, clean or revert; back up a file to <file>.bak-20261209-readme before editing it, except README.md (readme_meta.py owns it) and new files.
- Keep D: above 15 GB free; clear D:\Temp\pp-tmp\pytest-of-naran after a test run.
- The README voice is the owner's: first person for his decisions, never "I built/wrote/drew" for agent work (the VOICE rules in tools\readme_meta.py).
