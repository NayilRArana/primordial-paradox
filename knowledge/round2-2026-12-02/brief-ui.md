# Lane UI brief. Repo is the cwd. Edit ONLY files you own.

Rules: No em or en dashes anywhere. No git reset/checkout/stash/clean. No credentials. Script files only, no inline python -c/heredocs. Python .venv\Scripts\python.exe. TEMP D:\Temp\pp-tmp. Report: knowledge\round2-2026-12-02\REPORT-ui.md. Write early, update often. Read TRACKER.md rows R03,R04,R06,R13,R26 first.

You own ONLY:
- game\scripts\pp_pause_menu\pp_pause_menu.gml
- game\scripts\pp_shop\pp_shop.gml
- game\scripts\pp_battle_text\pp_battle_text.gml
- game\scripts\pp_text\pp_text.gml
- game\scripts\pp_scene\pp_scene.gml
- game\scripts\pp_app\pp_app.gml
- data\ui_layouts.json
- data\shop.json
- tests\test_r2_ui_*.py (new)
- knowledge\round2-2026-12-02\REPORT-ui.md, and append your AESON findings to ANSWERS.md (read it first if it exists; do not delete other lanes' sections)

Tasks:
R03 Find what "AESON" at top of pause menu is. Read pp_pause_menu and ui_layouts. If it is a bug (wrong label, placeholder, unused variable), fix it. If it is intended, document it. Append plain-words explanation to ANSWERS.md.
R04 Shops need a SELL option. Add sell to pp_shop and data/shop.json pricing. Buying and selling both work. Show tests.
R06 Show mercy AND heat on screen. Find current HUD (battle and overworld/pause). Add both meters where missing. Do not remove existing displays.
R13 Battle transition faster. Find the timing code (scene/app/battle director call). Reduce duration but keep it complete. Add a timing assertion test if the repo has a pattern for that.
R26 Battle text vanishes before crawl finishes and before confirm. Fix so text stays until crawl completes AND player confirms. Read pp_battle_text and pp_text first; the bug may be a timeout or skip flag.
Also R02 text piece only: inventory help text should say actual left and right arrows, not L/R. If that string is in pp_text.gml or pp_app, fix it there and note it. If it is in pp_battle_commands (not yours), note exact file and line in your report instead of editing.

Acceptance: run your new tests plus tests touching your files (.venv python -m pytest). Paste output counts in report. Do not claim a fix you did not run.
