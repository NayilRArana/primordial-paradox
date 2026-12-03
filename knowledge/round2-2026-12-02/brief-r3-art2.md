# Lane r3-art2 brief. Repo is the cwd. Work only there. Previous art lane is DONE and ended.

Rules: No em or en dashes anywhere. Never reset/checkout/stash/clean git. No credentials. Write script files, no inline python -c or heredocs. Python is .venv\Scripts\python.exe. TEMP is D:\Temp\pp-tmp. Report: knowledge\round2-2026-12-02\REPORT-r3-art2.md. Write it early. Read knowledge\round2-2026-12-02\WARDROBE.md and knowledge\CHARACTER-BIBLE.md lines 1 to 40 FIRST. This is a binding Nayil order.

CRITICAL: your terminal has no model sign-in. Do NOT call image or vision functions yourself and do NOT use tools\meta_client.py or tools\ai_client.py directly. Art and judging go through knowledge\round2-2026-12-02\ART-JOBS.json, which the driver runs and appends to ART-RESULTS.jsonl, images in knowledge\round2-2026-12-02\art\. Only ONE writer can write ART-JOBS.json at a time: write it only when the file is absent (the driver deletes it when taken), check with a script file first, and poll ART-RESULTS.jsonl for your job ids. The playtest lane also uses ART-JOBS.json for judge jobs, so if ART-JOBS.json is absent but ART-RESULTS.jsonl shows recent playtest judge jobs, wait and retry.

You own ONLY these paths:
- knowledge\round2-2026-12-02\ART-JOBS.json (when absent, see rule above)
- knowledge\round2-2026-12-02\REPORT-r3-art2.md
- knowledge\round2-2026-12-02\contact-art2.png
- tools\make_r3_art.py (reuse and extend as needed to rewire redone images)
- game\sprites_src\chars\percy_ow_r3.png and .json (replace if redone)
- game\sprites_src\boss\boss_stance_r3.png and .json (replace if redone)
- game\sprites_src\enemies\morgan_navy_big.png/.json, morgan_pirate_big.png/.json (replace only if the wardrobe audit fails them)
You may RUN tools\sync_art.py and tools\nes_check.py (not edit them).

Tasks:
1. Wardrobe audit: judge the four wired images (r07_percy_ow, r07_morgan_navy, r07_morgan_pirate, r14_boss_stance outputs in knowledge\round2-2026-12-02\art\) with judge jobs whose prompt asks exactly: "is anyone in armour or fantasy costume, and do clothes match: <the WARDROBE.md line for that character>" (quote the relevant line). Record both verdicts (meta and gemini, log gemini failures).
2. Redo non compliant images as EDIT jobs with the matching ref in knowledge\round2-2026-12-02\art\refs\ as the FIRST source: Percy overworld from percy_ow_1, Percy battle stance from percy_battle_1, Zander in the stance from zander_battle_1 or zander_ow_1, Morgan navy from the modern navy captain uniform line. At minimum redo r07_percy_ow and r14_boss_stance (WARDROBE.md names them). Keep the measured sizes and palette rules from REPORT-r3-art.md (Percy overworld 128x16 8 frames of 16x16, stance 256x112, Morgan sheets 192x80 3 frames of 64x80).
3. Judge every redone image with the wardrobe question before wiring it. Only ACCEPT verdicts get wired. Rewire through tools\make_r3_art.py, run tools\sync_art.py --no-project, and confirm boss_stance_r3 and percy_ow_r3 are still in game\datafiles\art\ and the art index, and that the stance file is under game\sprites_src\boss\ NOT game\sprites_src\title\ (tests\test_title_rebuild.py must stay green). Put before/after on knowledge\round2-2026-12-02\contact-art2.png.

Acceptance: every redone image has a judge ACCEPT verdict with the wardrobe question in ART-RESULTS.jsonl, tests\test_r3_fix.py and tests\test_r3_wire.py pass, tools\sync_art.py --check --no-project passes. Paste output. End report with: what changed per file, exact check, result.
