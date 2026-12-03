Status: done. R28 gate evidence, run 5. No em or en dashes used.

Lane ownership note: the delegate budget for this run was exhausted by the r5-percy lane (1/2 used), so this lane and the r5-maps lane ran inline by the orchestrator with the same briefs and file ownership, as the delegation error instructs. This lane was read only on game, data, tools and tests. It did not launch the game.

## Pine full run r5-final

Command: C:\Users\naran\AppData\Local\Python\bin\python.exe "D:\AI Agent Automations\Shared\projects\arananet\pine\pine_offload.py" --shards 3 --name r5-final. Output: knowledge/round2-2026-12-02/pine-r5.log, exit 0 (PINE_EXIT=0). Result files: projects/arananet/pine/data/results/offload-r5-final-0.json, -1.json, -2.json. Zip: 48414780 bytes, 230 files, 3 shards. Two uploads retried on timeout and connection errors and carried on attempt 2 and 3, as the log shows.

Counts per shard from the result files:
- shard 0: 1014 passed, 1 failed, 66 skipped, 2 deselected, 19 xfailed, 2 xpassed. The failure: tests/test_ai_bridge.py::test_a_bad_body_is_a_400_and_a_bad_route_a_404.
- shard 1: 1034 passed, 0 failed, 58 skipped, 1 deselected, 24 xfailed, 1 xpassed.
- shard 2: 1012 passed, 0 failed, 62 skipped, 27 xfailed, 2 xpassed.
- Total: 3060 passed, 1 failed.

The one failure does not reproduce. Local check: .venv/Scripts/python.exe -m pytest tests/test_ai_bridge.py -q -p no:cacheprovider gave 53 passed, 0 failed. Targeted Pine rerun: pine_offload.py --shards 1 --files tests/test_ai_bridge.py --name r5-ai-bridge gave SUMMARY passed=53 failed=0 (offload-r5-ai-bridge-0.json, pine-r5-ai.log exit 0). The test spins a local HTTP server fixture and posts bad bodies to it; it is timing sensitive on a shared cloud host and failed once in the full shard run, then passed on rerun on Pine and locally. No R5 file touches ai_bridge, the bridge server or HTTP handling (R5 files: Percy sprite and sidecar, PP_PERCY_DY in pp_overworld.gml, test_r4_percy.py, test_quay_collision.py height pin, play_r5_maps.py, reports). Verdict: flaky on Pine, not an R5 regression. Pine compute cost in the result files: shard 0 est_computer_usd 0.0135, shard 1 0.0162, shard 2 0.0138.

## Local full suite

Command: .venv/Scripts/python.exe -m pytest tests/ -q -p no:cacheprovider. Output: knowledge/round2-2026-12-02/pytest-r5.log. Result: 3 failed, 3241 passed, 49 skipped, 64 xfailed, 6 xpassed in 775.49 s. The 3 failures are the same baselines as the R4 qa_gate run, each re-verified this run:
- tests/test_counterpoint_z3.py::test_turning_minimisation_off_shows_the_raw_core_is_not_minimal: passes isolated locally (1 passed in 1.39 s). Order dependent, not R5.
- tests/test_osm_to_map.py::test_cached_place_never_re_queries_overpass: passes under C:/Users/naran/AppData/Local/Python/bin/python.exe (1 passed in 163.75 s). The project venv lacks requests. Not R5.
- tests/test_meta_client.py::test_committed_cache_is_keyed_correctly_and_replays_offline: passes with PP_META_REASONING unset (1 passed in 2.30 s). Shell env pollution. Not R5.

## Audits and checks (read only, .venv/Scripts/python.exe from the repo root)

- tools/check_data.py: check_data: nes limits PASS 256x240, 10 colours on the title screen, check_data: all files pass.
- tools/audit_gml_calls.py: audit_gml_calls: 1027 function(s), 0 problem(s).
- tools/audit_xref.py: audit_xref: 0 error(s), 9 warning(s). The warnings are pending fallbacks (PP-14 to PP-06, PP-16 to PP-01, and similar), the same class R4 reported as pass.
- tools/check_assets_complete.py: check_assets_complete: 0 missing (9 pending with fallback).
- tools/check_text_fit.py: check_text_fit: 2777 strings checked, 0 offender(s).

## Percy consistency facts (script file D:\Temp\pp-tmp\check_percy_r5.py)

- percy_ow_r3.png size (128, 24), sidecar frame_h 24, frames 8.
- Source sha dddf55981b65410c, datafiles mirror sha dddf55981b65410c, identical True.
- PP_PERCY_DY -8 present in pp_overworld.gml True. PP_PERCY_SHEET macro names percy_ow_r3 True.

## Build

tools/integration_build.py: BUILD PASS, Igor compiled the project, game not run by the build step (build-r5.log, BUILD_EXIT=0). The fresh artefact is output/PrimordialParadox/PrimordialParadox.win dated tonight; the playtest lane launched the game from it.

## qa_gate full stage

Finished: knowledge/round2-2026-12-02/qa_gate_r5.log. Result: audit PASS, tests stage 3 failed, 3241 passed, 49 skipped, 64 xfailed, 6 xpassed in 743.37 s, QA GATE FAIL on the tests stage only, exit 1. The 3 failures are the same baselines listed above (counterpoint, meta_client, osm), each re-verified this run, none from R5 files. Counts match the direct full suite run exactly.

## What changed per file, exact check, result

Changed by this lane: knowledge/round2-2026-12-02/REPORT-r5-gates.md (this report), knowledge/round2-2026-12-02/pine-r5.log, pine-r5-ai.log, pytest-r5.log, build-r5.log, qa_gate_r5.log. No game, data, tool or test file was edited by this lane. Checks: Pine r5-final exit 0 with counts above, full local suite 3241 passed with 3 verified baselines, five audits and checks pasted above, Percy facts printed by script, build PASS.
