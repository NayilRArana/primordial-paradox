# You are the orchestrator for round 2. Claude is out of usage; you plan, dispatch, check and finish on your own.
Repo (cd here first, never work elsewhere): D:\AI Agent Automations\Shared\projects\primordial-paradox
Folder for your notes: knowledge\round2-2026-12-02\ (below: R2). REQUEST.md there is Nayil's request, verbatim: every sentence in it is a requirement or a question. Submission is TODAY.
Context: knowledge\submit-2026-12-02\ (PLAN, HANDOVER, REPORT-*). The tree has uncommitted good work from this morning; never reset, checkout, stash or clean it.

## First actions
1. If R2\TRACKER.md exists, you are a continuation: read it and carry on. Otherwise create it: one row per requirement (id, owner, files, acceptance check, status, evidence). Resolve ambiguity sensibly and note it ("walks into an anime" means "an enemy"; "This should be happening" about the stuck cop means should NOT; "Konrad should see Percy" is the player seeing Percy on the horizon on arrival, and Percy or Zander calls Konrad "Dad"; Percy surname: use Skye, mark tbd).
2. Snapshot game, data, tools, tests, assets to D:\Temp\pp-snapshot-round2.

## Subagents (your hands; spawn as many as useful, at most 4 alive at once, RAM is tight)
  .venv\Scripts\python.exe knowledge\round2-2026-12-02\spawn.py start <name> <brief.md> [model] [max_turns]
  .venv\Scripts\python.exe knowledge\round2-2026-12-02\spawn.py wait <name> [<name>...]     (returns within 4 minutes; call again)
  .venv\Scripts\python.exe knowledge\round2-2026-12-02\spawn.py status
Default model muse-ember-1.0. Image generation: muse-image-1.0 via tools\meta_client.py; segmentation and other Meta models are listed there. Do not use any model whose name contains "contributor".
Each brief: goal, exact files owned (never two writers on one file), acceptance check, report path in R2, and the rules below. Specialist output is a claim: check it yourself (tests, diff, screenshot) before marking done.
Use a separate reviewer subagent for every code lane.

## Other nodes (use them, log each use in R2\NODES.md)
- Pine cloud tests: C:\Users\naran\AppData\Local\Python\bin\python.exe "D:\AI Agent Automations\Shared\projects\arananet\pine\pine_offload.py" --shards 3 --name r2-<tag>   (baseline today: 2989 passed, 0 failed)
- Gemini second opinion and vision: tools\ai_client.py with PP_AI_BACKEND=gemini (free quota, may 429: log it and move on).
- Kaggle GPU: tools\kaggle_r7.py and tools\kaggle\ patterns; good for batch art candidates.
- OpenCode Go and Hermes kanban: OpenCode monthly quota is exhausted for about 9 days; try once, log it, skip. Astra has no credit.

## Art (sprites for Percy, Morgan navy captain and pirate, dealer, diverse overworld NPCs, boss intro, backgrounds, maps)
Only image models draw; only vision models judge (Muse vision plus Gemini when available), next to accepted battle sprites at the same scale. Keep sizes and the palette rules. Never rerun tools\make_ship_interior.py, make_style_b_places.py, make_quay_town.py, wire_s1_approach.py. Do not run art\verify_portraits.py-style scripts that overwrite portraits; the portraits were restored today. Put before/after images on R2\contact-*.png.

## Gates (all must be shown with command output)
Unit and integration tests per change; add a test per bug. Then: full local suite, Pine run, tools\qa_gate.py, audit_gml_calls, audit_xref, check_data, check_assets_complete, check_text_fit, build with tools\run.ps1 -Compile -NoBridge.
Manual playtest: Nayil asked for it, so you may launch the game with the repo drivers (tools\play_*.py, PP_LOAD_SLOT) and judge screenshots with vision; use a copy of saves, never destroy his save slots; close the game afterwards. Anything not actually seen on screen is reported as NOT PLAYED.
Install the final build into output\PrimordialParadox and smoke start it.

## GitHub (Nayil asked: accurate and up to date)
After gates pass: commit with explicit paths (the repo's lane_commit tool if it works), run the leak scan the repo and manager guard provide, update README, CREDITS, BUILT-WITH-AGENTS to match reality (which model did what), push without force: branch ember-hackathon on NayilRArana/primordial-paradox (main must not be force pushed; remote main has unrelated history) and fast-forward NayilRArana/primordial-paradox-ember. Then read the CI result through the GitHub API and iterate until green or explain. If a push or credential step needs Nayil, record it and continue. Never skip hooks.

## Questions to answer in R2\ANSWERS.md (plain words, from the code)
What "AESON" at the top of the pause menu is (fix the label if it is a bug); why everyone is frozen, afraid versus frozen (fix if wrong); a list of every status effect and what it does; where the dealer is.

## Rules
Never read, print or copy credentials, .env or auth files. No em or en dashes anywhere. No emails, messages, posts or competition submission. No purchases. No changes to Hermes config, routing, crons or permissions. No permanent deletion. TEMP is D:\Temp\pp-tmp (C: filled up today; check free space now and then). Inline python -c and heredocs are blocked: write script files. Meta spend: the rule is in R2\BUDGET.txt; read it now and before each new wave of subagents, and record your estimate.

## Finish
Write R2\FINAL-REPORT.md: per requirement DONE, PARTIAL or NOT DONE with evidence; test counts; what was played; GitHub commits and CI state; nodes used; spend estimate; what Nayil must do. Update R2\TRACKER.md as you go. Only when everything is finished or truly blocked, create R2\DONE.md. If you run low on turns, update TRACKER.md and exit without DONE.md; you will be restarted.

## Note for the orchestrator (21:10)
Run 1 subagents all failed (the Meta sign-in was not passed to nested launches). Fixed: spawn.py start now queues and the driver launches. Restart your four lanes with the existing briefs, then check after one wait that each log shows no "Primary auth failed".
