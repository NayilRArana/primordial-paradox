# L6 TESTS brief, README refresh 2026-12-09

Goal: Exact test totals, local and Pine, for the README test status line.

Exact files you own (write only these): knowledge\readme-2026-12-09\TESTS.md. Never write README.md, docs\screenshots\, AUDIT.md, CAPTURES.md, BUILD.md, art_current\, or shots\.

Work:
1. Local: run the full suite once: .venv\Scripts\python.exe -m pytest tests -q with TEMP on D:\Temp\pp-tmp. Record EXACT totals (passed, failed, skipped, xfailed, xpassed, warnings, duration) and the date. A full run took about 13 minutes on 2026-12-08, so allow time. If the suite is still failing from other lanes' uncommitted edits, record the exact totals anyway (that is the current state).
2. Pine: run <home>\AppData\Local\Python\bin\python.exe "<workspace>\Shared\projects\arananet\pine\pine_offload.py" --shards 3 --name readme-tests. Record the totals Pine reports, or the exact error if it fails.
3. After the local run: clear D:\Temp\pp-tmp\pytest-of-naran. Check D: free space; keep it above 15 GB.
4. TESTS.md: date, local command, local exact totals, Pine command, Pine exact totals or error, D: free before and after.

Acceptance check: TESTS.md has exact numbers for both runs (or exact error for Pine) with dates. No rounded or guessed totals.

Report path: knowledge\readme-2026-12-09\TESTS.md

Hard rules (copy from BRIEF.md):
- No em dashes or en dashes anywhere. Commas, colons, periods, parentheses.
- Never read, print or copy credentials, .env, auth.json or any file named *token*, *secret*, *credential*.
- No commits, pushes, posts, messages, purchases or anything that leaves this PC (model API calls through the project tools are allowed).
- Game windows only through the guarded drivers; never stop or pause Codex; never two game processes.
- Never reset, checkout, stash, clean or revert; back up a file to <file>.bak-20261209-readme before editing it, except README.md (readme_meta.py owns it) and new files.
- Keep D: above 15 GB free; clear D:\Temp\pp-tmp\pytest-of-naran after a test run.
- The README voice is the owner's: first person for his decisions, never "I built/wrote/drew" for agent work (the VOICE rules in tools\readme_meta.py).
