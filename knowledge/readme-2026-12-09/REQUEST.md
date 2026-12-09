# Nayil's request, verbatim (2026-12-09)

> Make sure the readme is up to date inclding screenshots, new features, art style,etc. make it a comprehensive representation of the game in its current state

> and make sure the writing prose is written by the best model for that job possible; make sure to use the rules for writing in my voice too

> take new gameplay screenshots once codex is stopped
>
> Some of those screenshots and art are old. MAKE SURE EVERYTHING on that page represents the CURRENT state of the game as ACCURATELY as possible, use all bots and nodes possible and come to a consensus with all your knowledge.
>
> You plan and delegate to Hermes, Meta, Gemini, Pine, Kaggle, Opencode, etc

## What already happened (Claude manager, 2026-12-09)

- README.md was refreshed and published (Shared commit 45f3ae64, public 81c8f75d). Its 14 pictures are in docs/screenshots/. They are real window captures from the 2026-12-02 to 2026-12-04 builds plus offline map renders, so some are OLDER than the current tree. That is the problem this round fixes.
- Prose is written only through tools/readme_meta.py (muse-ember-1.0, reasoning medium); its prompt now carries the owner voice rules (VOICE constant). A hand edit breaks the stamp; tools/readme_meta.py check README.md must print ok.
- Known defect: tools/render_battle_visuals.py draws all 4 party rows and the 4th name (PERCY) overlaps the HP and WILL text. The game itself gates rows by the roster. Do not use that renderer's party strip as a picture of the game.
