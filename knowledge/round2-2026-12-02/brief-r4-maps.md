# Lane r4-maps brief. Repo is the cwd. Work only there. No em or en dashes anywhere. Never reset/checkout/stash/clean git. No credentials. Write script files, no inline python -c or heredocs. Python is .venv\Scripts\python.exe. TEMP is D:\Temp\pp-tmp. Report: knowledge\round2-2026-12-02\REPORT-r4-maps.md. Write it early.

Round 4 order for R10: do the frame by frame map judgment for R10 on every map with screenshots. Round 3 left R10 PARTIAL: data fixes and two new battle backgrounds judged, but no frame by frame visual judgment of every map. Also verify R19 and R10 notes in TRACKER and FINAL-REPORT match the code (round 3 claimed drops were added in the commit message; confirm from the code what is actually there and report the truth).

You own ONLY these paths:
- knowledge\round2-2026-12-02\REPORT-r4-maps.md
- knowledge\round2-2026-12-02\contact-r10.png
- knowledge\round2-2026-12-02\r10-frames\ (new directory, screenshots only)
You do NOT own any game, data, test or tool file. If a screenshot shows a real bug, record it with file and line and evidence and leave the fix to the orchestrator; do not edit code.

Context to read first: knowledge\round2-2026-12-02\TRACKER.md rows R10 and R19, knowledge\round2-2026-12-02\FINAL-REPORT-R3.md, data\maps\all.json map ids and sizes, the R10 row in REQUEST.md (knowledge\round2-2026-12-02\REQUEST.md), and tools\play_quay_demo.py plus any other tools\play_*.py driver. Read a play driver before running it.

Tasks:
1. R19 truth check from code: read data\enemies\enemies.schema.json (or where the schema lives, find it), the drops field in the enemies data, and game GML that rolls the drop (search pp_battle for the drop function). Report exactly: which field name, which files, what the GML function is called, what banner shows, and whether TRAKER R19 and the commit message claim match. Quote file and line for each claim.
2. R10 truth check from code: which map and background fixes from round 3 are in the code (quay row 0, halls car park strip, new battle backgrounds bg_battle_deck_night_r3 and bg_battle_quay_dusk_r3, encounter background wiring). Quote file and line or data id for each. Say plainly what round 3 did NOT do.
3. Frame by frame judgment: launch the game with the repo drivers on a COPY of the saves (never destroy Nayil save slots; read PP_LOAD_SLOT handling in the driver first), capture screenshots of every map in data\maps\all.json (all 9 maps) plus the two new battle backgrounds if a driver reaches them. Judge each map screenshot yourself with vision (you can see images you open): ship broken on map fixed or not, houses weird or not, noisy tiles, blocked floor, door clipping, NPC colours. Copy the frames into knowledge\round2-2026-12-02\r10-frames\ and build contact-r10.png with one labelled frame per map. Close the game afterwards, confirm it is closed.
4. If the game cannot be launched from your shell, say so plainly in the report, note what you actually did instead (for example a data level audit), and mark every map NOT PLAYED. Never claim a screenshot you did not see.

Acceptance: REPORT-r4-maps.md exists with the R19 and R10 truth checks quoting file and line, the per map judgment list, and either contact-r10.png with 9 labelled map frames or a plain NOT PLAYED statement. Paste the commands you ran and their output. End report with: what changed per file, exact check, result.