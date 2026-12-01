# QA gates

One command runs the gates: `python tools/qa_gate.py` (CI runs `python tools/qa_gate.py --ci`).
Install the commit hook once with `python tools/hooks/install.py`; it runs the audit stage on every commit
(`PP_SKIP_HOOK=1` skips it for one commit, and CI still runs the same stage).

## Gate order

| # | Gate | Command | Runs in CI | What it proves | What it cannot prove |
|---|------|---------|-----------|----------------|----------------------|
| 1 | Audit | `python tools/qa_gate.py --stage audit` | yes | no em or en dash in tracked text, every tracked JSON parses, `tools/check_data.py` (schema, ranges, references, bullet pattern simulation), `tools/check_project.py` (the .yyp graph matches disk) | that the game compiles or plays |
| 2 | Unit | `python -m pytest tests` (subset by file) | yes | one module, one data file or one tool behaves as its test states | that two modules work together on a real save |
| 3 | Integration | the same pytest run; files named `test_*_flow`, `test_three_battles`, `test_quay_flow`, `test_project`, `test_cleanroom`, `test_build_inputs` cross modules | yes (those that need no Windows) | data, generators and GML text agree with each other | runtime behaviour: tests read GML as text, they do not execute it |
| 4 | Scripted playtest | `python tools/play_demo.py` on a built game | no (Windows, window, ffmpeg) | the built game starts and a recorded key script reaches its sync lines | anything the script does not press |
| 5 | Manual playtest | a person, from `knowledge/PLAYTEST-<date>.md` | no | feel, reachability, a real save, anything novel | nothing automatic |

Unit and integration are one pytest run today; there are no `unit` or `integration` markers, so the split is by
file name only. Adding the markers is a listed gap.

## The baseline (how a red suite stays honest)

`tests/known_failures.json` lists every test that fails today with a category and the reason. `tests/conftest.py`
marks each as a non strict xfail (`-rx` prints it). Consequences:

* a failure that is not in the file is a new regression and fails the gate;
* a listed test that passes shows as XPASS; delete its row;
* `PP_NO_BASELINE=1` turns the baseline off and shows the raw suite;
* never add a row for a new failure without the owner's decision. The file is a debt list, not a way to go green.

Markers that skip with a printed reason (they are not failures): `windows_only`, `host_png_bytes`,
`needs_git_checkout`, `monorepo` (see `tests/pytest.ini`).

## Known gaps (Ember review, knowledge/polish_ember_log_qa.md)

* The gate order puts text tests before any build or boot of the game. A build and smoke launch stage and a real
  save walk are not automated; a crash like `map.width` still needs the scripted or manual playtest.
* The baseline is a ratchet by count (`max_rows`), not by date; rows have no expiry or owner field yet.
* CI runs Linux only. A Windows job that builds and boots the game is not set up.
* `tools/check_test_inputs.py` is advisory until the 4 missing inputs are committed.
* Python dependencies are not pinned.

## Pine and Gemini offload (monorepo only)

`python tools/qa_gate.py --offload` runs the tests stage on Pine through `arananet/pine/pine_offload.py`
under `guard/bg_run.py`; results land in `arananet/pine/data/results/offload-qa-*.json`. Pine's zip is slim, so
the category `pine_gap` (passes on Windows, fails on Pine) is expected there and only there. Gemini and Ember
review (`PP_AI_BACKEND=gemini`, `tools/meta_client.py`) are advisory reads of a diff or an audit, never a gate.

## Release checklist (before any tag, upload or submission)

1. `python tools/qa_gate.py` is green on a clean checkout of the commit (not the working tree).
2. `tests/known_failures.json` has no row newer than the last release, or each such row has an owner and a date.
3. `python tools/check_release_checklist.py knowledge/RELEASE-CHECKLIST-2026-11-02.md` passes, and no route row is
   NO EVIDENCE without a stated reason.
4. A scripted run (`tools/play_demo.py`) from the built game, with its verify file read, not just present.
5. A manual playtest on a real save, covering every progression gate the change touched, written to
   `knowledge/PLAYTEST-<date>.md`. A gate (a lock, a flag, a calm or unlock rule) is never called working from unit
   tests: list the unreachable content first, then walk the real route (lesson 2026-11-30, calm gate).
6. `python tools/check_test_inputs.py` reports no MISSING FROM COMMIT, and `git status` shows no stray `.bak-` files.
7. Backups made as `<name>.bak-<date>-<tag>` before an edit are listed in the commit message and never committed.

## Manual playtest list (minimum)

New game, walk the whole quay route; open the pause menu, the shop and the item menu; fight each battle type once;
reach each of the four endings or state which are unreachable; save, quit, load, and confirm progression flags
survive; run with the AI bridge off and confirm the fallback text; read every changed dialogue box for clipping.

## Walking cast sprite palettes (2026-12-01)
The party's walking sheets (zander, sailor, percy, konrad, hadrian, uriel, zeus 8 direction) are drawn as 8x8 hardware sprites: head tiles use the shared head row, body tiles the hero's own row. Gates read them per 8x8 tile: tools/check_scene_palettes.py (WALK_SPRITE_HEIGHT), tools/palette_synergy.py (WALKING_CAST), tools/art/scene_palette.py (cast_profiles). Full rule and file list: knowledge/CHAR-ART-4COLOUR-2026-12-01.md.

## Text must fit its box (card NPCSPR, 2026-12-01; enforced)
The font is 8 px per glyph, so every text box is a column count. `data/ui_text_limits.json` is the single source of
truth: each box (enemy name plate 13 columns, dialogue 28 columns by 3 rows, crawl and credits 32, pause and shop item
names 20 and 19, shop title 17, wrapped message boxes 28 by 3) plus the list of data fields drawn into it.
`python tools/check_text_fit.py` checks every string against its box (word wrap as `pp_font_wrap`, placeholders expanded
to a worst case, and glyphs the font sheet lacks) and runs in the `audit` stage of `tools/qa_gate.py` and so in CI;
`tests/test_text_fit.py` and `tests/test_enemy_name_fit.py` pin it.
Rules: (1) a new screen or label adds its box and its source fields to the JSON in the same change; (2) a string that
overflows is shortened in data, keeping the comic tone, never by shrinking the check; (3) any one-row box that shows a
runtime string draws it through `pp_text_fit(_str, _cols)` in `game/scripts/pp_font/pp_font.gml` (clips with a visible
full stop); `test_pp_text_fit_exists_and_dynamic_draws_use_it` reads the GML and fails when the name plate, the pause
item rows or the shop rows stop using it. A new dynamic one-row draw adds a line to that test.
