# Lane r3-playtest brief. Repo is the cwd. Work only there.

Rules: No em or en dashes anywhere in code, data, comments or reports. Never reset/checkout/stash/clean git. No credentials. Write script files, no inline python -c or heredocs. Python is .venv\Scripts\python.exe. TEMP is D:\Temp\pp-tmp. Report: knowledge\round2-2026-12-02\REPORT-r3-playtest.md. Write it early and update it. Read knowledge\round2-2026-12-02\TRACKER.md (all 30 rows) and knowledge\round2-2026-12-02\FINAL-REPORT.md first.

You own ONLY these paths (no other lane touches them):
- tools\play_r2_all.py (new file: a playtest driver built on the existing tools\play_*.py drivers, PP_LOAD_SLOT, warps and scripted input)
- knowledge\round2-2026-12-02\REPORT-r3-playtest.md
- knowledge\round2-2026-12-02\contact-playtest.png
- knowledge\round2-2026-12-02\qa_gate.log (your copy of the qa_gate output)

Tasks:
1. qa_gate full run to completion IN THE BACKGROUND with no 300 s limit: run tools\qa_gate.py (all stages) as a background process, redirect output to knowledge\round2-2026-12-02\qa_gate.log, and poll it. Record the final exit code and the stage results in your report. Do not kill it early.
2. Build a real playtest that exercises EVERY one of the 30 tracker rows (R01 to R30): extend the play drivers so the scripted run talks to NPCs and answers yes and no, opens the pause menu (AESON check), opens a shop and sells, confirms HEAT and MERCY on screen, fights Percy and Morgan, checks Master Bolt grant, checks battle text waits for confirm, triggers police battle, and so on. Use a COPY of saves, never destroy Nayil's save slots (PP_LOAD_SLOT with a copied slot). Launch the game with the repo drivers only, capture screenshots into D:\Temp\pp-tmp\r3-frames\, and close the game afterwards. Anything not actually seen on screen is reported as NOT PLAYED, never as passed.
3. The other lanes (combat, world) are editing code in parallel, so your first run is a baseline on the current tree. After the orchestrator tells you the code lanes are done, run the playtest again on the final build and update the report; the final run is the one that counts.
4. Vision judging of screenshots goes through ART-JOBS.json judge jobs (copy frames into knowledge\round2-2026-12-02\art\ first, with repo relative png paths as sources). Only ONE writer can write ART-JOBS.json at a time: write it only when the file is absent (the art lane uses it too), and coordinate by noting in your report which judge jobs you queued. Judge: HUD present, no clipping through doors, no entity overlap, dealer distinguishable, boss intro readable.

Acceptance: qa_gate.log shows the full run with an exit code, and REPORT-r3-playtest.md has one line per tracker row R01 to R30 with PLAYED or NOT PLAYED plus evidence. A claim without command output counts as not done. End your report with: what changed, per file; the exact check you ran; the result.
