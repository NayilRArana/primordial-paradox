# Lane r3-art3 brief. Repo is the cwd. Work only there. Art2 lane is DONE and ended.

Rules: No em or en dashes anywhere. Never reset/checkout/stash/clean git. No credentials. Write script files, no inline python -c or heredocs. Python is .venv\Scripts\python.exe. TEMP is D:\Temp\pp-tmp. Report: knowledge\round2-2026-12-02\REPORT-r3-art3.md. Write it early. Read knowledge\round2-2026-12-02\WARDROBE.md, REPORT-r3-art2.md, and the orchestrator judge results in ART-RESULTS.jsonl (search orch-) FIRST.

CRITICAL: your terminal has no model sign-in. Do NOT call image or vision functions yourself and do NOT use tools\meta_client.py or tools\ai_client.py directly. All image and judge work goes through knowledge\round2-2026-12-02\ART-JOBS.json (the driver runs it, results in ART-RESULTS.jsonl, images in knowledge\round2-2026-12-02\art\). Write ART-JOBS.json only when it is absent (check with a script file); the playtest lane also writes judge jobs there, so if a playtest judge job just landed, wait and retry. Poll ART-RESULTS.jsonl for your job ids.

You own ONLY these paths:
- knowledge\round2-2026-12-02\ART-JOBS.json (when absent)
- knowledge\round2-2026-12-02\REPORT-r3-art3.md
- knowledge\round2-2026-12-02\contact-art3.png
- tools\make_r3_art.py
- game\sprites_src\chars\percy_ow_r3.png and .json
- game\sprites_src\enemies\morgan_navy_big.png and .json
- game\sprites_src\enemies\morgan_pirate_big.png and .json (only if a rewire changes it again; the pirate transform look is sanctioned, do not redo its design)
You may RUN tools\sync_art.py, tools\nes_check.py (not edit them). Do NOT touch game\sprites_src\boss\.

Problem (orchestrator judge results, wired sheets in game\datafiles\art\):
- orch-morgan-navy-wired: REJECT. The rewired Morgan navy sheet reads as stylized fantasy captain costume with oversized caps, not a modern navy uniform. The art2 rewire changed Morgan pixels through the shared make_frame path after the earlier ACCEPT audit, so the current wired sheet is not the audited one.
- orch-percy-ow-wired: REJECT. The wired Percy overworld sheet reads as yellow top and blue trousers, no navy uniform, white shirt, rank stripes, ginger beard or trident. The raw image judged ACCEPT but the wired 16x16 sheet does not carry those colours.

Tasks:
1. Measure the wired sheets with a script file (PIL over game\sprites_src\chars\percy_ow_r3.png and game\sprites_src\enemies\morgan_navy_big.png): dominant colours per frame, compare with the raw outputs in knowledge\round2-2026-12-02\art\. Find why navy and white are lost in wiring (quantize, matte, tile limit). Fix tools\make_r3_art.py so the wired Percy sheet is actually navy with a white shirt area and the wired Morgan navy sheet is a modern navy uniform with a white cap, at the kept sizes (Percy 128x16 8 frames of 16x16, Morgan 192x80 3 frames of 64x80).
2. If the raw images themselves are the problem, redo them as EDIT jobs with refs from knowledge\round2-2026-12-02\art\refs\ as first source (percy_ow_1, and for Morgan use the modern navy captain line; there is no Morgan ref file, so use the previous r07_morgan_navy output as source and say so in the report). Judge with the exact wardrobe question from WARDROBE.md. Only ACCEPT wired sheets count: judge the WIRED sheet in game\datafiles\art\ after sync, not only the raw.
3. Rewire, run tools\sync_art.py --no-project, confirm both sheets in game\datafiles\art\ and the index, stance still in game\sprites_src\boss\. Contact sheet before/after at knowledge\round2-2026-12-02\contact-art3.png.

Acceptance: judge ACCEPT on both wired sheets (orch style job ids in ART-RESULTS.jsonl), tests\test_r3_fix.py and tests\test_r3_wire.py pass, tools\sync_art.py --check --no-project passes. If the wired 16x16 Percy cannot be judged ACCEPT at that size after two honest attempts, say so with the verdicts pasted and do not fake it. End report with: what changed per file, exact check, result.
