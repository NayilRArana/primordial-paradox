# Lane r3-playtest2 brief. Repo is the cwd. Work only there. Playtest baseline lane is DONE and ended; all code lanes are DONE.

Rules: No em or en dashes anywhere. Never reset/checkout/stash/clean git. No credentials. Write script files, no inline python -c or heredocs. Python is .venv\Scripts\python.exe. TEMP is D:\Temp\pp-tmp. Report: knowledge\round2-2026-12-02\REPORT-r3-playtest2.md. Write it early. Read knowledge\round2-2026-12-02\REPORT-r3-playtest.md (baseline: most rows NOT PLAYED) and knowledge\round2-2026-12-02\TRACKER.md first.

You own ONLY these paths:
- tools\play_r2_all.py (extend it)
- knowledge\round2-2026-12-02\REPORT-r3-playtest2.md
- knowledge\round2-2026-12-02\contact-playtest2.png
- knowledge\round2-2026-12-02\qa_gate2.log (your copy of the final qa_gate run)
- knowledge\round2-2026-12-02\art\r3pt2-*.png (frame copies for judging)
You may write knowledge\round2-2026-12-02\ART-JOBS.json judge jobs ONLY when the file is absent (the art lane uses it too; check with a script file, wait and retry if a job just landed). Copy frames into knowledge\round2-2026-12-02\art\ first, with repo relative png paths as sources.

Tasks:
1. Final qa_gate run IN THE BACKGROUND with no 300 s limit: env -u PP_META_REASONING .venv/Scripts/python.exe tools/qa_gate.py with output to knowledge\round2-2026-12-02\qa_gate2.log, poll to completion, record exit code and failure list. The baseline run had 7 failures; the fixes since then (freeze, wire, fix, ped, art2, sync_art boss source) should have cleared all of them except possibly the known baselines (counterpoint order, osm venv requests). Verify each baseline failure in isolation and say so.
2. Final playtest on the finished build: extend tools\play_r2_all.py beyond the baseline 4 phases so it actually reaches the rows the baseline missed. Baseline gaps to close: Morgan at (23,31) facing down (walk the bridge corridor, talk, fight YES and NO), shopkeeper at quay (27,9) (open shop, SELL an item), dealer at quay (41,18) (see on screen, distinguishable), Percy at the pier north end (talk, horizon dialogue, boss intro with stance image, gun attacks), police battle (heat wait or warp), an NPC fight with mercy after damage, Master Bolt grant path. Use a COPY of saves and restore afterwards (the baseline verified sha256 restore; do the same). PP_LOAD_SLOT with copied slots, repo drivers only (tools\play_*.py, pp_launch idle gate, no --force). Close the game after every phase.
3. Judge the new frames through ART-JOBS.json judge jobs (wardrobe not needed here; ask about HUD present, no clipping, no overlap, dealer distinguishable, boss intro readable, Morgan at the gate). Judge the pause menu frame again: the baseline REJECT said the overworld HEAT text at the top edge is clipped behind the menu. The freeze lane moved the pause menu HEAT row down; check whether the overworld HUD text behind the menu is still clipped and report exactly what you see.
4. One line per tracker row R01 to R30 in your report: PLAYED with evidence, or NOT PLAYED with the concrete reason (what you tried, what blocked it). Contact sheet at knowledge\round2-2026-12-02\contact-playtest2.png.

Acceptance: qa_gate2.log shows a full run with exit code; REPORT-r3-playtest2.md has 30 lines, one per row, each PLAYED or NOT PLAYED with evidence. Anything not seen on screen is NOT PLAYED, never passed. End report with: what changed per file, exact check, result.
