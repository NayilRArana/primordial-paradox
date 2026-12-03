# Lane r3-freeze brief. Repo is the cwd. Work only there. World lane is DONE and ended; you own its files now.

Rules: No em or en dashes anywhere. Never reset/checkout/stash/clean git. No credentials. Write script files, no inline python -c or heredocs. Python is .venv\Scripts\python.exe. TEMP is D:\Temp\pp-tmp. Report: knowledge\round2-2026-12-02\REPORT-r3-freeze.md. Write it early.

You own ONLY these paths:
- tests\test_r2_round2.py
- tests\test_demo_shots.py
- game\scripts\pp_pause_menu\ (whatever files exist there)
- data\maps\all.json
- tests\test_r3_freeze.py (new)
- knowledge\round2-2026-12-02\REPORT-r3-freeze.md

Tasks:
1. tests\test_r2_round2.py line about 134: test_every_enemy_has_a_reward asserts no enemy row has a drops field. R19 now ships drops on all 38 enemies. Flip the assertion to require drops present on every enemy (item exists, chance 1 to 100) while keeping the rewards assertion. Read the test first; change only that assertion.
2. tests\test_demo_shots.py: the arrival leg test pins Morgan at (6,9). Morgan moved to (23,31) facing down (see REPORT-r3-world.md). Update the pin to (23,31). Read the test first; change only the pin and any comment.
3. Pause menu HEAT clipped at the top edge: a vision judge rejected a pause menu frame because the HEAT text at the top edge is cut off. Find the HEAT/MERCY draw in pp_pause_menu, move it down so the full text fits inside the frame, and keep it readable at the same size. Add a check in tests\test_r3_freeze.py that the draw y is at least the font height (>= 8 pixels from the top). Confirm the pause menu file name and function in your report.
4. Halls car park unreachable floor strip at (0,10) to (0,13) in data\maps\all.json: tiles 5,5,5,6 with collision 0, separated by a wall at x1. REPORT-r3-world.md says a class change would create a phantom_wall finding. Decide: either change the chars to the wall class used at x1 (same class, so no phantom wall, and the strip becomes wall) or leave it and document why with the repo audit output. Prefer making them wall class if the audit then reports no unreachable floor and no phantom wall. Run tools\map_audit.py on the map before and after and paste both outputs. Map sizes must stay identical.

Acceptance: tests\test_r3_freeze.py passes; tests\test_r2_round2.py, tests\test_demo_shots.py -k morgan, and tests\test_map_style.py pass. Paste output. End report with: what changed per file, exact check, result.
