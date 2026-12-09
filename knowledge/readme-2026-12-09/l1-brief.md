# L1 AUDIT brief, README refresh 2026-12-09

Goal: Read README.md sentence by sentence and check every claim against the current tree on disk (uncommitted changes included; that tree IS the current game).

Exact files you own (write only these): knowledge\readme-2026-12-09\AUDIT.md and your brief file if needed. Never write README.md, docs\screenshots\, or any other lane's file.

Work:
1. Read README.md fully (529 lines). For every claim, number, path, feature, control, count and caption, find the current truth in game/scripts, data/, tools/, tests/, and git log since 2026-12-01 plus git status and git diff --stat. The README-BADGES block is exempt (skip it) but note anything else.
2. Write AUDIT.md table: claim (short quote), file and line checked, current truth, verdict (TRUE, STALE, WRONG, UNVERIFIABLE).
3. Also list features that exist in the tree but are missing from README.md: scan data/, game/scripts, git log since 2026-12-01, and the uncommitted diff.
4. List every picture in docs\screenshots\ and what README caption says about each; flag pictures older than the current tree where visible from headers, git log, or file dates.

Acceptance check: every line of README.md outside the README-BADGES block is covered by at least one AUDIT.md row. If a line is a heading or blank, mark it covered with no claim.

Report path: knowledge\readme-2026-12-09\AUDIT.md (the file itself is the report).

Hard rules (copy from BRIEF.md):
- No em dashes or en dashes anywhere. Commas, colons, periods, parentheses.
- Never read, print or copy credentials, .env, auth.json or any file named *token*, *secret*, *credential*.
- No commits, pushes, posts, messages, purchases or anything that leaves this PC (model API calls through the project tools are allowed).
- Game windows only through the guarded drivers; never stop or pause Codex; never two game processes.
- Never reset, checkout, stash, clean or revert; back up a file to <file>.bak-20261209-readme before editing it, except README.md (readme_meta.py owns it) and new files.
- Keep D: above 15 GB free; clear D:\Temp\pp-tmp\pytest-of-naran after a test run.
- The README voice is the owner's: first person for his decisions, never "I built/wrote/drew" for agent work (the VOICE rules in tools\readme_meta.py).
