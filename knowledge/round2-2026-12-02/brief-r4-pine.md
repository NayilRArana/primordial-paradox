# Lane r4-pine brief. Repo is the cwd. Work only there. No em or en dashes anywhere. Never reset/checkout/stash/clean git. No credentials. Write script files, no inline python -c or heredocs. Python is .venv\Scripts\python.exe. TEMP is D:\Temp\pp-tmp. Report: knowledge\round2-2026-12-02\REPORT-r4-pine.md. Write it early.

You own ONLY these paths:
- tests\test_r3_world.py
- tests\test_r4_pine.py (new)
- knowledge\round2-2026-12-02\REPORT-r4-pine.md

Task: Pine run verify-r3 had 1 FAILED: tests/test_r3_world.py::test_look_to_encounter_mapping_matches_the_authored_frame_order. It passes locally. Find the real cause and fix it in the repo. Do not weaken the test.

Known lead to verify or refute: the test reads art/make_pedestrians.py (LOOKS block). The Pine zip builder (projects/arananet/pine/pine_offload.py INCLUDE list, read it) ships tests, tools, data, specs, knowledge, assets, output, game, docs, authoring and root docs, but NOT art/. Confirm with a script file that lists what INCLUDE covers vs what the test reads, and confirm that art/make_pedestrians.py is absent from the zip set while every other file the test reads is present. Also check the other reads in the test (pp_overworld.gml under game/, data/encounters/all.json under data/, game/datafiles/art/*_big.png under game/) and confirm they are in the zip set.

Fix: make the test derive the authored frame order from a source that IS shipped and is authoritative for the game, namely the GML table in game/scripts/pp_overworld/pp_overworld.gml (function pp_overworld_ped_encounter_for_look). Read that function first and confirm its order is exactly 8 + roster index for the same 22 ids. The fixed test must still assert, for all 22: encounter id exists, its first enemy equals the ped id, the battle sprite file exists, and the GML table names the encounter at frame 8 + i. Keep the ROSTER list identical. Do not change the GML, the data, or any other test. If the GML table order does not match, stop and report that in REPORT-r4-pine.md instead of editing data or GML.

Acceptance: .venv\Scripts\python.exe -m pytest tests/test_r3_world.py tests/test_r4_pine.py -q -p no:cacheprovider passes. tests/test_r4_pine.py is a new regression test that proves the fixed test reads only files inside the Pine INCLUDE set (list the INCLUDE dirs from pine_offload.py by reading that file, assert every path the test opens is under one of those dirs, and assert art/make_pedestrians.py is not one of them). Paste full output. End report with: what changed per file, exact check, result, and whether the lead above was confirmed.