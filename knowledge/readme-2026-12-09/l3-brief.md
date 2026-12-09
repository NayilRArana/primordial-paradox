# L3 CAPTURE brief, README refresh 2026-12-09

Goal: Fresh gameplay screenshots from the current build into knowledge\readme-2026-12-09\shots\ with captions, or honest NOT PLAYED entries.

Exact files you own (write only these): knowledge\readme-2026-12-09\CAPTURES.md and knowledge\readme-2026-12-09\shots\*.png plus shots\CAPTIONS.md (one line per shot: filename, what it shows). Never write README.md, docs\screenshots\, AUDIT.md, TESTS.md, BUILD.md, or art outputs.

Work:
1. Use ONLY the guarded drivers: tools\play_visible.py (sessions main, dealer, percy) and tools\play_r*.py through tools\pp_launch.py. They back up and restore saves: record sha256 of save files before and after each run in CAPTURES.md; they must match.
2. They refuse with exit 4 while Nayil is at the PC or while codex.exe runs. On exit 4, log the attempt (time, exact exit, reason) in CAPTURES.md and retry every 20 minutes up to 10 hours. NEVER stop, pause or kill Codex or the ChatGPT app. Never open a window while a PrimordialParadox process exists.
3. Target shots (each a 256x240 game frame at 3x, cropped from the window to 768x720, saved in shots\ with a one line caption): title screen; intro crawl; the drive; arrival at the quay in the storm; overworld walking; a regular fight with the full command menu (FIGHT POWER TALK SPARE ITEM EQUIP); the TALK box with a live verdict label; a SPARE or victory panel; the Percy boss intro; the Percy fight; the party strip with Percy recruited (crafted save with percy_recruited, written to the backup first, never over a live slot without a copy); the calm quay after all kills; police heat on screen; the dealer shop; the pause menu; the high street and the halls car park in game.
4. A shot that cannot be reached is NOT PLAYED, written down with the reason, never faked and never replaced by an old frame.

Acceptance check: CAPTURES.md lists every target shot as saved (with build source and date) or NOT PLAYED with reason. Save sha256 before/after recorded and matching.

Report path: knowledge\readme-2026-12-09\CAPTURES.md

Hard rules (copy from BRIEF.md):
- No em dashes or en dashes anywhere. Commas, colons, periods, parentheses.
- Never read, print or copy credentials, .env, auth.json or any file named *token*, *secret*, *credential*.
- No commits, pushes, posts, messages, purchases or anything that leaves this PC (model API calls through the project tools are allowed).
- Game windows only through the guarded drivers; never stop or pause Codex; never two game processes.
- Never reset, checkout, stash, clean or revert; back up a file to <file>.bak-20261209-readme before editing it, except README.md (readme_meta.py owns it) and new files.
- Keep D: above 15 GB free; clear D:\Temp\pp-tmp\pytest-of-naran after a test run.
- The README voice is the owner's: first person for his decisions, never "I built/wrote/drew" for agent work (the VOICE rules in tools\readme_meta.py).
