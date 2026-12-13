# Meta coding lane (built 2026-12-13)

A Meta orchestrator plans, Meta workers write the change, build and tests gate it. Claude only passes the request down and checks the patch.
Code: `tools\meta_code_lane.py`. Tests (offline, scripted chat, temp git repo): `tests\test_meta_code_lane.py`. Model access is `tools\meta_client.py` only.

## Use

    python tools\meta_code_lane.py D:\Remote-Inbox\meta-lane\request.json

Request JSON: `name`, `goal`, `files` (the ONLY paths that may change, relative to the repo, new files allowed), `checks` (shell commands that must pass; `{tmp}` is a scratch dir under the out folder for `--basetemp`), optional `baseline_checks` (run before any change when the checks cannot pass yet), `context_files` (read only), `max_calls` (default 12), `gate_timeout` (seconds, default 900). A markdown request with `goal:`, `files:` and `checks:` lists also loads.
Output under `D:\Remote-Inbox\meta-lane\<name>\`: `<name>.patch`, `report.md`, `report.json`, `cache\` (the lane redirects PP_AI_CACHE here so `data\ai_cache` is untouched). The scratch worktree `D:\Remote-Inbox\meta-lane-wt` is removed afterwards (`--keep-worktree` to inspect). The live tree is never written; the caller checks the patch and applies it with `git apply --3way <patch>`. Exit 0 means PASS.

## Flow and guards

1. Scratch worktree of HEAD (uncommitted work in the main tree is NOT in it; patches are against HEAD). Baseline checks run first; a red baseline stops the run with zero model calls.
2. Orchestrator (one call, JSON plan: subtasks with file, change, role, anchor). A plan naming a file outside `files` is refused.
3. One worker call per subtask. The answer is a unified diff (checked with `git apply --recount --check`, then applied) or a full file block. Refused: any path outside the list, a diff naming a second file, added em or en dashes. CRLF or LF is kept as the file already has it (a CRLF file gets a CRLF retry; a full file is written with the file's own endings).
4. Gates run the checks with PP_AI_MODE=replay (no model call can leak out of a test). On failure the error goes to the repair role, at most 2 rounds, then FAIL with the patch left for review.
5. Budget: every model call counts; at `max_calls` the run stops with FAIL and the patch so far.

## Models per role (as configured 2026-12-13)

Only one Meta chat model is configured in `meta_client`: `muse-ember-1.1`. Roles therefore differ by reasoning effort, and each can be pointed at another model with `PP_META_MODEL_<ROLE>` (ORCHESTRATOR, WORKER_CODE, WORKER_GML, WORKER_TEXT, REPAIR) without touching code.

| role | model | reasoning |
|---|---|---|
| orchestrator | muse-ember-1.1 | high |
| worker code (python, tests) | muse-ember-1.1 | medium |
| worker gml | muse-ember-1.1 | medium |
| worker text (data, docs) | muse-ember-1.1 | low |
| repair | muse-ember-1.1 | high |

Not used: `muse-spark-open` (hosted elsewhere, needs another base URL and key) and Muse Code. If a stronger or code tuned model is offered, set the env override; no code change.

## Proof run (2026-12-13)

Request: add `tools\text_fit.py` (`fit_columns`, `wrap_columns`, 28 column default) and tests, gated by `tests\test_text_fit.py` plus `tests\test_tripping_visual.py`. Result: PASS first time, 3 calls (1 plan, 2 workers), 0 repairs, about 60 s wall, 6,412 prompt and 8,662 completion tokens, estimated 0.005 USD (Ember 1.0 list prices used as the proxy; `muse-ember-1.1` has no price in the ledger code, so the real figure is unknown). Patch: `D:\Remote-Inbox\meta-lane\proof-text-fit\proof-text-fit.patch` (98 lines). Not applied to the repo; it is a demonstration, not a wanted feature.
Quality verdict: correct and minimal for what it was asked; the helper has no docstrings (repo style uses them) and one test is redundant. A finding about my request, not the lane: `tests\test_text_fit.py` already existed at HEAD (a different test), the orchestrator saw it and the worker appended to it with a diff, so the diff path was exercised for real. Verdict: good enough for small isolated edits; one proof run is thin evidence for GML or multi file changes.

## Gates for GML

For GML changes use `python tools\integration_build.py` (needs GameMaker and Igor on this machine; exit 3 means UNMEASURED, which the lane treats as failure) plus the targeted pytest files. Each build run takes minutes; keep `gate_timeout` high and `max_calls` low.

## Pine and Kaggle

Pine: `arananet\pine\pine_offload.py --files ... --cmd ...` runs tests or a command on Pine, but it zips the MAIN repo tree (`REPO` is hard wired), not a scratch worktree, so it cannot gate an unapplied patch. The lane therefore runs every gate locally. Wiring Pine would need pine_offload to accept a repo path (or the patch applied to the live tree first, which the lane never does). Pine has no GameMaker, so it cannot run `integration_build.py` either. Kaggle: only image and bake jobs (`kaggle_r7.py`, `kaggle_bake_open.py`); nothing runs repo tests. Nothing needed from Nayil unless he wants a `--repo` flag added to pine_offload.

## Limits

- One proof only; no GML run yet. Worker diffs for big files rely on an anchor window (24,000 chars shown whole, else 300 lines around the anchor); a wrong anchor gives a worker a blind window, so the repair loop is the safety net.
- Patches are against HEAD; the main tree has uncommitted work, so apply with `--3way` and review conflicts.
- Cost is read from `knowledge\ember_usage.jsonl` (the existing ledger, appended by meta_client per live call, label `meta_code_lane:<name>`); that file is in the live tree and the lane appends to it by design.
- The checks run as shell commands from the request; only put commands you trust in a request.

## Second proof run (2026-12-13, Phase L item 2): data text
Request: add line_actor and line_enemy (28 column sentences, You or It, no dashes) to all 22 statuses in data\status_effects.json; check was a script for shape only. Result: PASS first time, 2 calls, 0 repairs, about 42 s, 202 line patch, applied cleanly with `git apply --3way`, estimated cost 0.007 USD.
Quality verdict: mechanically correct and minimal (only the one file, key order and CRLF kept, every line in the limits), but the wording was only partly true to the game: 14 of 22 pairs said something wrong or vague (for example charm told the player "You will skip 2 attacks", drunk and seasick gave the enemy a SOUL speed it does not have, frightened said the player's hits deal 70 percent). I rewrote those 14 by hand. Lesson: a shape check passes a wrong sentence; for text that states game mechanics, give the worker the mechanic per row in the request or review every line. Good for bulk shape work, not trusted for meaning.
