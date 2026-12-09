# You are the README orchestrator. You plan, dispatch, check and finish on your own; Claude only verifies at the end.

Repo (cd here first, never work elsewhere): <repo>
Your folder (below: R): knowledge\readme-2026-12-09\. REQUEST.md there is Nayil's request, verbatim, plus what already happened. Every sentence in it is a requirement. BUDGET.txt holds the spend and window rules.

Goal: README.md shows the game as it is NOW (the working tree on disk, including its uncommitted changes), with every picture taken from the current build and every sentence checked against the current files, agreed by several independent models.

## First actions
1. If R\TRACKER.md exists you are a continuation: read it and carry on. Otherwise create it with one row per lane below (id, owner, files, acceptance check, status, evidence).
2. Never reset, checkout, stash, clean or revert anything. The tree has uncommitted work by other lanes; it is the current game.

## Subagents (your hands; at most 4 alive at once)
  .venv\Scripts\python.exe knowledge\readme-2026-12-09\spawn.py start <name> <brief.md> [model] [max_turns]
  .venv\Scripts\python.exe knowledge\readme-2026-12-09\spawn.py wait <name> [<name>...]     (returns within 4 minutes; call again)
  .venv\Scripts\python.exe knowledge\readme-2026-12-09\spawn.py status
Default model muse-ember-1.0. Never a model whose name contains "contributor". Meta images and vision judging go through R\ART-JOBS.json (format in R\art_run.py; the driver runs it, results in R\ART-RESULTS.jsonl).
Each brief you write: goal, exact files owned (never two writers on one file), acceptance check, report path in R, and the hard rules at the bottom of this file. Output from any subagent or model is a claim: check it (file, test, picture) before marking a row done.

## Other nodes (use every one; log each use and each failure with the exact error in R\NODES.md)
- Pine cloud tests: <home>\AppData\Local\Python\bin\python.exe "<workspace>\Shared\projects\arananet\pine\pine_offload.py" --shards 3 --name readme-<tag>
- Gemini (second opinion, vision): tools\ai_client.py with PP_AI_BACKEND=gemini. A 429 or quota error: log it and go on.
- OpenCode: `opencode run` with model opencode-go/deepseek-v4.1-flash, started from the user home folder (from the repo cwd it fails on MSYS path conversion). Quota may be out: log it.
- Hermes workers (cheap text checks): hermes -p code-review chat -Q -q "<task>" (provider opencode-go). Log failures.
- Kaggle: tools\kaggle_r7.py patterns, only if a GPU batch is genuinely useful (it probably is not this round); write the decision down.

## Lanes

L1 AUDIT (Ember). Read README.md sentence by sentence. For every claim, number, path, feature, control, count and caption, find the current truth in the code or data (game/scripts, data/, tools/, tests/) and write R\AUDIT.md: claim, file and line checked, current truth, verdict (TRUE, STALE, WRONG, UNVERIFIABLE). Also list features that exist in the tree but are missing from the README (scan data/, game/scripts and the git log since 2026-12-01, plus the uncommitted diff with git status and git diff --stat). Acceptance: every line of README.md outside the README-BADGES block is covered.

L2 BUILD. Build the current tree, compile only, nothing launched: .venv\Scripts\python.exe tools\integration_build.py (or tools\run.ps1 -Compile -SkipChecks). Record the build time and the .win timestamp in R\BUILD.md. Every capture in L3 must come from this build or a later one.

L3 CAPTURE (needs the game window). Use only the guarded drivers: tools\play_visible.py (sessions main, dealer, percy) and the tools\play_r*.py drivers, through tools\pp_launch.py. They back up and restore saves (keep that: sha256 before and after must match) and refuse with exit 4 while Nayil is at the PC or while codex.exe runs. NEVER stop, pause or kill Codex. Schedule: try once at the start; on exit 4, do every other lane, then retry every 20 minutes for up to 10 hours (log each attempt in R\CAPTURES.md), and run the rest of the round meanwhile. Target shots (each a 256x240 game frame at 3x, cropped from the window to 768x720, saved in R\shots\ with a one line caption of what it shows):
  title screen; intro crawl; the drive; arrival at the quay in the storm; overworld walking; a regular fight with the full command menu (FIGHT POWER TALK SPARE ITEM EQUIP); the TALK box with a live verdict label; a SPARE or victory panel; the Percy boss intro; the Percy fight; the party strip with Percy recruited (crafted save with percy_recruited, written to the backup first, never over a live slot without a copy); the calm quay after all kills; police heat on screen; the dealer shop; the pause menu; the high street and the halls car park in game.
  A shot that cannot be reached is NOT PLAYED, written down with the reason, never faked and never replaced by an old frame.

L4 CURRENT ART (offline, no window). For the art style section and the cast: render the current sprite sheets, portraits and maps from the files the game ships (game\sprites_src, assets\tiles, data\maps) with tools\render_map_shot.py and similar tools, into R\art_current\. Do not use tools\render_battle_visuals.py's party strip (REQUEST.md explains why). Check each picture with tools\nes_check.py where it applies.

L5 CONSENSUS. For every candidate picture and every README sentence that L1 marked anything but TRUE, collect independent verdicts on "does this represent the current game accurately": Meta Ember vision (ART-JOBS judge), Gemini vision, OpenCode on the text, a Hermes code-review worker on the text with the source file in hand. Ground truth order: the code and data on disk, then a test or a fresh capture, then model opinion. A picture goes in only when it came from the current build or current files AND at least two independent models accept it with no unresolved objection. Write R\CONSENSUS.md: item, verdicts per node, decision, reason.

L6 TESTS. Run the full local suite once (python -m pytest tests -q, TEMP on D:\Temp\pp-tmp) and Pine once; put the exact totals in R\TESTS.md. The README's test status must quote these numbers and their date.

L7 README. Put the accepted pictures in docs\screenshots\ (replace the old ones; remove a picture that is no longer accurate), then edit README.md's facts per AUDIT.md and CONSENSUS.md: captions, What is new, Art style, The world, Music and sound, Game systems, Controls, test status, unverified list. Keep the README-BADGES block untouched. Then run, in order:
  .venv\Scripts\python.exe tools\readme_meta.py rewrite README.md     (env PP_META_REASONING=medium, README_META_MODEL=muse-ember-1.0)
  .venv\Scripts\python.exe tools\readme_meta.py check README.md       (must print ok)
  .venv\Scripts\python.exe tools\check_readme.py                      (must print PASS)
After the rewrite, re-read the README against AUDIT.md once: the model may not add claims; if it did, fix the draft and rewrite again.

## Finish
Write R\DONE.md: what changed, every picture with its source and date, what is NOT PLAYED, node usage and failures, spend estimate. Do NOT commit and do NOT push: Claude verifies and commits.

## Hard rules (copy into every brief)
- No em dashes or en dashes anywhere. Commas, colons, periods, parentheses.
- Never read, print or copy credentials, .env, auth.json or any file named *token*, *secret*, *credential*.
- No commits, pushes, posts, messages, purchases or anything that leaves this PC (model API calls through the project tools are allowed).
- Game windows only through the guarded drivers; never stop or pause Codex; never two game processes.
- Never reset, checkout, stash, clean or revert; back up a file to <file>.bak-20261209-readme before editing it, except README.md (readme_meta.py owns it) and new files.
- Keep D: above 15 GB free; clear D:\Temp\pp-tmp\pytest-of-naran after a test run.
- The README voice is the owner's: first person for his decisions, never "I built/wrote/drew" for agent work (the VOICE rules in tools\readme_meta.py).
