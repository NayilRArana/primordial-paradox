# L2 BUILD brief, README refresh 2026-12-09

Goal: Build the current tree, compile only, nothing launched. Record build time and .win timestamp so L3 captures can be sourced to this build or later.

Exact files you own (write only these): knowledge\readme-2026-12-09\BUILD.md. Never write README.md, docs\screenshots\, AUDIT.md, CAPTURES.md, TESTS.md, or art outputs.

Work:
1. Run .venv\Scripts\python.exe tools\integration_build.py (or tools\run.ps1 -Compile -SkipChecks if the first fails; log which command and why).
2. Record in BUILD.md: command run, exit code, start and end time (with timezone), the .win file path and its timestamp, and full output tail (last 40 lines).
3. Check D: free space before and after. If D: drops near 15 GB, stop and log it in BUILD.md.

Acceptance check: BUILD.md contains build command, exit code, timestamps, and .win timestamp. A failed build is still recorded with exact error.

Report path: knowledge\readme-2026-12-09\BUILD.md

Hard rules (copy from BRIEF.md):
- No em dashes or en dashes anywhere. Commas, colons, periods, parentheses.
- Never read, print or copy credentials, .env, auth.json or any file named *token*, *secret*, *credential*.
- No commits, pushes, posts, messages, purchases or anything that leaves this PC (model API calls through the project tools are allowed).
- Game windows only through the guarded drivers; never stop or pause Codex; never two game processes. Compile only: do not launch the game.
- Never reset, checkout, stash, clean or revert; back up a file to <file>.bak-20261209-readme before editing it, except README.md (readme_meta.py owns it) and new files.
- Keep D: above 15 GB free; clear D:\Temp\pp-tmp\pytest-of-naran after a test run.
- The README voice is the owner's: first person for his decisions, never "I built/wrote/drew" for agent work (the VOICE rules in tools\readme_meta.py).
