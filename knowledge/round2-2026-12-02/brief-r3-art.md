# Lane r3-art brief. Repo is the cwd. Work only there.

Rules: No em or en dashes anywhere in code, data, comments or reports. Never reset/checkout/stash/clean git. No credentials. Write script files, no inline python -c or heredocs. Python is .venv\Scripts\python.exe. TEMP is D:\Temp\pp-tmp. Report: knowledge\round2-2026-12-02\REPORT-r3-art.md. Write it early and update it.

CRITICAL: your terminal has no model sign-in. Do NOT call image or vision functions yourself and do NOT use tools\meta_client.py or tools\ai_client.py directly. Art and judging go through knowledge\round2-2026-12-02\ART-JOBS.json, which the driver runs and appends to ART-RESULTS.jsonl, images in knowledge\round2-2026-12-02\art\. Only ONE writer can write ART-JOBS.json at a time: write it only when the file is absent (the driver deletes it when taken), check with a script file first, and poll ART-RESULTS.jsonl for your job ids. Budget: keep the first wave to at most 6 image jobs plus judge jobs. Record your spend estimate in the report.

You own ONLY these paths (no other lane touches them):
- knowledge\round2-2026-12-02\ART-JOBS.json (when absent, see rule above)
- knowledge\round2-2026-12-02\REPORT-r3-art.md
- knowledge\round2-2026-12-02\contact-*.png (your contact sheets)
- tools\make_r3_art.py (new file: quantize and wire accepted images with the repo pipeline, follow how tools\sync_data.py and sprite recipes consume game\datafiles\art\)
- data\sprite_recipes.json (only if the pipeline needs it to wire a new sprite; otherwise leave it and say so)

Tasks (read knowledge\round2-2026-12-02\art_run.py for the job format first):
R07 Percy and Morgan sprites in the new art style. First measure the accepted battle sprites (game\datafiles\art\percy_battle.png, morgan_big.png, zander_battle.png) with a script file: pixel size, palette count. Then write edit jobs whose SOURCES are those accepted battle sprites, asking for overworld counterparts in the same style at the same scale: Percy overworld, Morgan navy captain, Morgan pirate. Keep sizes and palette rules from the repo.
R14 Boss intro stance art. Edit job using percy_battle.png and zander_battle.png as sources: two brothers in opposing fighting stances, Zander with knife, Percy with trident and gun, 8-bit style matching the battle sprites.
R23 Morgan navy captain and pirate sprites are part of R07 above; judge jobs next to the accepted battle sprite at the same scale decide acceptance.
R10 Battle backgrounds. Edit jobs using existing bg_battle_*.png files in game\datafiles\art\ as sources: cohesive, same scale, no noisy artefacts. At most 2 backgrounds in wave 1.
After each wave: write judge jobs (kind judge, prompt asking for accept or reject with one line of reason, sources = the new image) and record both verdicts (meta and gemini, when gemini answers; log it if it fails). Only wire ACCEPTED images via tools\make_r3_art.py. Put before/after contact sheets at knowledge\round2-2026-12-02\contact-art.png.

Acceptance: every wired image has a judge accept verdict in ART-RESULTS.jsonl. A claim without the ART-RESULTS lines counts as not done. End your report with: what changed, per file; the exact check you ran; the result.
