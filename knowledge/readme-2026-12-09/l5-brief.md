# L5 CONSENSUS brief, README refresh 2026-12-09

Goal: Independent verdicts on every candidate picture and every README sentence L1 marked anything but TRUE, then a go or no-go decision per item.

Exact files you own (write only these): knowledge\readme-2026-12-09\CONSENSUS.md. Never write README.md, docs\screenshots\, AUDIT.md, CAPTURES.md, TESTS.md, BUILD.md, art_current\, or shots\.

Work:
1. Inputs: AUDIT.md (L1), shots\CAPTIONS.md (L3), art_current\ plus ART-LIST.md (L4). Wait for those lanes before starting.
2. For every candidate picture and every non-TRUE sentence, collect independent verdicts on "does this represent the current game accurately" from: Meta Ember vision (ART-JOBS judge, format in art_run.py; driver runs it, results in ART-RESULTS.jsonl), Gemini vision (tools\ai_client.py with PP_AI_BACKEND=gemini; a 429 or quota error: log it in CONSENSUS.md and go on), OpenCode on the text (`opencode run` with model opencode-go/deepseek-v4.1-flash, started from the user home folder; quota may be out: log it), Hermes code-review worker on the text (`hermes -p code-review chat -Q -q "<task>"`, provider opencode-go; log failures).
3. Ground truth order: the code and data on disk, then a test or a fresh capture, then model opinion.
4. A picture goes in only when it came from the current build or current files AND at least two independent models accept it with no unresolved objection.
5. CONSENSUS.md columns: item, verdicts per node, decision, reason. Also log node failures with exact errors.

Acceptance check: every candidate picture and every non-TRUE sentence has a CONSENSUS.md row with at least two independent verdicts and a decision. Any picture with only one acceptance is decided NOT IN.

Report path: knowledge\readme-2026-12-09\CONSENSUS.md

Hard rules (copy from BRIEF.md):
- No em dashes or en dashes anywhere. Commas, colons, periods, parentheses.
- Never read, print or copy credentials, .env, auth.json or any file named *token*, *secret*, *credential*.
- No commits, pushes, posts, messages, purchases or anything that leaves this PC (model API calls through the project tools are allowed).
- Game windows only through the guarded drivers; never stop or pause Codex; never two game processes.
- Never reset, checkout, stash, clean or revert; back up a file to <file>.bak-20261209-readme before editing it, except README.md (readme_meta.py owns it) and new files.
- Keep D: above 15 GB free; clear D:\Temp\pp-tmp\pytest-of-naran after a test run.
- The README voice is the owner's: first person for his decisions, never "I built/wrote/drew" for agent work (the VOICE rules in tools\readme_meta.py).
