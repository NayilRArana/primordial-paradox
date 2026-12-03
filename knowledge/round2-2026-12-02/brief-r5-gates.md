# Lane r5-gates brief. Repo is the cwd: D:\AI Agent Automations\Shared\projects\primordial-paradox. Work only there. No em or en dashes anywhere. Never reset, checkout, stash or clean git. No credentials, no commits. Write script files, no inline python -c or heredocs. TEMP is D:\Temp\pp-tmp. Report: knowledge\round2-2026-12-02\REPORT-r5-gates.md. Write it early.

Goal: the R28 gate evidence that does not need the game build (the build and qa_gate run later by the orchestrator, because the maps lane is building and launching the game in parallel). A second lane is launching the game right now; do NOT build, do NOT launch the game, do NOT run tools\run.ps1 or tools\integration_build.py, and do NOT touch data, game, tools or tests files. Read only, plus your two report and log files.

You own ONLY these paths:
- knowledge\round2-2026-12-02\REPORT-r5-gates.md
- knowledge\round2-2026-12-02\pine-r5.log

Context: knowledge\round2-2026-12-02\FINAL-REPORT-R4.md (gates section), knowledge\round2-2026-12-02\TRACKER.md rows R28 and R07, knowledge\round2-2026-12-02\REPORT-r4-pine.md. Pine command from BRIEF.md: C:\Users\naran\AppData\Local\Python\bin\python.exe "D:\AI Agent Automations\Shared\projects\arananet\pine\pine_offload.py" --shards 3 --name r5-final (baseline today: 2989 passed, 0 failed; round 4 pine-r4b had a split test read a 1.1 MB source over the slim cap, fixed to a synthetic image, verify-r4art 6 passed 0 failed). Run the full Pine run (all 3 shards) under the name r5-final and save the whole output to pine-r5.log. This is the first full Pine run after that split test fix landed and after the Percy 24 tall rebuild, so report the real counts per shard, including any failure with the test name and the error line.

Then run these read only checks with .venv\Scripts\python.exe from the repo root and paste the real output into the report:
- tools\check_data.py
- tools\audit_gml_calls.py (or whatever the exact module and invocation is in tools; read FINAL-REPORT-R4 for the names and use what exists)
- tools\audit_xref.py
- tools\check_assets_complete.py
- tools\check_text_fit.py
Find the exact file names in tools\ first; if a named tool does not exist, say so plainly and run the closest real one.

Also confirm with a script file (not inline) that the R5 Percy sidecar and sheets are consistent: percy_ow_r3.json frame_h 24, PNG is 128x24, datafiles mirror is byte identical to game\sprites_src PNG, PP_PERCY_DY -8 is in pp_overworld.gml. Print the facts.

If Pine fails on a shard, do not retry in a loop and do not edit any test or code: record the failure, the shard, the test and the error, and finish the remaining checks.

End the report with: what changed per file, exact checks run with pasted output, result. State plainly that the build, qa_gate and playtest are NOT in this lane and were not run here.

Acceptance: REPORT-r5-gates.md exists with the full Pine r5-final counts per shard and pasted output, the five audit and check outputs, the Percy consistency facts, and no game, data, tool or test file edited (git status --short on those paths must show only the R5 Percy files the orchestrator already changed, nothing new from this lane).
