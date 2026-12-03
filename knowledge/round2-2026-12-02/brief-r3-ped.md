# Lane r3-ped brief. Repo is the cwd. Work only there. World lane and reviewer are DONE and ended.

Rules: No em or en dashes anywhere. Never reset/checkout/stash/clean git. No credentials. Write script files, no inline python -c or heredocs. Python is .venv\Scripts\python.exe. TEMP is D:\Temp\pp-tmp. Report: knowledge\round2-2026-12-02\REPORT-r3-ped.md. Write it early. Read knowledge\round2-2026-12-02\REPORT-r3-review-world.md findings Bug 1 and Bug 2 first.

You own ONLY these paths:
- game\scripts\pp_overworld\pp_overworld.gml
- tests\test_r3_ped.py (new)
- knowledge\round2-2026-12-02\REPORT-r3-ped.md

Tasks:
1. Bug 1 (unclamped explicit look): in pp_overworld_ped_look, an explicit look field is returned unchecked. Clamp it: if the explicit look is outside 8 to 29, fall through to the deterministic hash branch instead of returning it, so a bad data edit can never draw the dealer frame, frame 0 to 6, or past the last frame of the 30 frame sheet. Keep the header comment promise true.
2. Bug 2 (dead pp_pedestrian_pick fallback): pp_overworld_ped_encounter never returns empty, so the fallback in pp_overworld_fire can never fire, and the comment claiming it can is false. Fix it properly: make pp_overworld_ped_encounter return empty string when the frame is outside 8 to 29, and add the same pp_pedestrian_pick fallback at the other two call sites (touch fight ask and confirm fight ask) so no call site can start a fight with an empty encounter id. Keep pp_pedestrian_pick referenced in pp_overworld_fire (tests\test_calm_world.py pins that string).
3. Tests in tests\test_r3_ped.py mirroring the GML logic line for line: explicit look 8 to 15 returns unchanged; explicit look 0, 7, 30, 99, negative all fall through to the hash branch and land in 8 to 29; ped_encounter returns empty for an out of range frame and the authored encounter for in range frames; all three call sites contain the pp_pedestrian_pick fallback.

Acceptance: tests\test_r3_ped.py, tests\test_r3_world.py, tests\test_calm_world.py all pass. Paste output. End report with: what changed per file, exact check, result.
