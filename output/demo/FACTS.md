# Demo facts (Phase S, 2026-12-13)

Only numbers marked VERIFIED go on screen. Repo: `D:\AI Agent Automations\Shared\projects\primordial-paradox`, HEAD 9ec94ec when measured.

## 1. Workers and models (old claim: "15 DeepSeek Flash workers")

Command: `for d in C:/Users/naran/AppData/Local/hermes/profiles/*/; do grep -m2 -E "^\s*(default|model|provider):" $d/config.yaml; done` (model lines only; no .env, auth.json or token file opened).

- 17 profile folders. 15 config.yaml files name `deepseek-v4.1-flash` (14 task profiles plus `manager-uncut`); `astra-6-2` names `astra-6.2`; `default` names no model.
- `manager-uncut` is Demiurge, the overseer, not a worker. `CLAUDE.md` says 13 workers. So "15 workers" is wrong; the config count is 15 profiles on that model, 14 of them workers.
- Nothing in the PP git history credits a Hermes DeepSeek profile. VERDICT: DROP the claim. The video says "Claude agents wrote the code".

## 2. GML line count (old claim: "23k lines")

Command: `git ls-files -z "game/*.gml" | xargs -0 cat | wc -l` gives 25,842 lines in 52 files; non blank: `... | grep -c -v '^\s*$'` gives 24,027.
VERDICT: "23k" is stale. Correct is about 25,800 lines (24,000 non blank). Not on screen in the final cut; use only if asked.

## 3. "Tests check every step"

Command: `python -m pytest --co -q` gives 3,851 tests collected (17.8 s). VERIFIED.
- Reproduced failing this session: `tests/test_spawn_handles.py::test_every_spawn_in_the_suite_passes_stdin_explicitly`, `tests/test_project.py::test_cleanroom_passes`, `tests/test_project.py::test_no_em_or_en_dashes_anywhere` (3 known failures; the full suite was not rerun for this page).
- No test runs the real game. Tests are source pins and Python mirrors of the GML logic; the build only compiles (`tools/integration_build.py`, expect BUILD PASS).
- VERDICT: claim is FALSE as worded. Say only "a computer can check that rule" (the NES colour check). Do not say tests check everything. Do not use the word clean room.

## 4. Who wrote the code

Commands: `git log --format="%an|%ae" | sort | uniq -c`; `git log --format=%B | grep -i "co-authored-by" | sort | uniq -c`.
- 95 commits. Git author is a shared dev identity on 94 (`primordial-paradox dev`) and `gamedev` on 1, so authorship by name says nothing about the model.
- Trailers: 52 say `Claude Sonnet 5.5`, 15 say `Claude Opus 5.5`; 28 commits have no trailer (older work, tool unknown from git).
- Meta chat and image drafted art and text when the service was up (Meta returns 500 and 503 often). Nayil directs and plays.
- VERDICT: "Claude agents wrote the code, Nayil directs, Meta drafted art" is what the history supports. Older commits are unattributed.

## 5. Platform and model facts

- Famicom launched in Japan 15 July 1983; NES US test market 18 October 1985, nationwide 27 September 1986: `knowledge/pp-source-of-truth/09-nes-era-and-constraints.md` lines 7 and 8 (sources Wikipedia, read 2026-12-11). VERIFIED against that file only; I did not reopen the web pages. The video says "reached the US in 1985" (test market).
- Captain Morgan: encounter `morgan_gate`, "Captain Morgan, Town Quay", `data/encounters/all.json` around line 175; a pirate captain mini boss (brief in `assets/audio/pp_morgan_miniboss/tonal/SUMMARY.json`). VERIFIED.
- muse-image-1.0 usage: `knowledge/EMBER-USAGE-TRACE.md` line 38: 41 calls, 0.31 USD at list price; `knowledge/META-SPEND.md` line 20 (0.01 USD per image); 40 cached responses name it under `data/ai_cache`. `data/ai_ledger.csv` has 0 rows for it (that ledger only holds gemini rows). Not shown as a number on screen.
- NES limits enforced in code: 3 opaque colours plus clear per 8x8 tile (`tools/nes_check.py` header lines 13 and 17; `tile_quantise` in `tools/make_army.py`); provenance gate `tools/check_battle_provenance.py` with `data/battle_sprite_provenance.json` and `tests/test_battle_provenance.py`, run before compile in `integration_build.py`; music complexity gates in `tools/complexity_check.py` (syncopation_rate, distinct_durations, max_same_dur_run, melody_range, chromatic_step_rate, contour_complexity, leap_rate, pitch_classes_used). The soundtrack is NOT finished; the video says so.
- Battle sheets: 46 (`find game/sprites_src -name "*_big.png" | wc -l`). VERIFIED.
- Patterns: 73 in `data/patterns/all.json` (`len(json["patterns"])`). The 72 in older tool output is stale. VERIFIED 73.
- Sprites on the diagram: `chars/percy_battle.png`, `chars/zander_battle.png` (frame 0), `enemies/police_constable_big.png`, `enemies/mollie_dunn_big.png` (frame 0). The tile shown is a real 8x8 tile of Percy with 3 opaque colours (#000000, #0058f8, #f8b800), picked and checked by `build_demo.py`.

## 6. JackLabs.ai colours

Source: the live site, fetched 2026-12-13: `https://jacklabs.ai/assets/tw.css` and `https://jacklabs.ai/assets/site.css`. Tokens used:
- gold-primary `#b19053` (rgb 177 144 83), gold-secondary `#d2b545` (rgb 210 181 69), nav and panel zinc-900 `#18181b`, zinc-800 `#27272a`, page stone-50 `#fafaf9`.
- Fonts on the site: Faustina and EB Garamond; pages here name them first and fall back to Georgia (no web font is bundled, no network).
- The failure red `#e5484d` is my own functional colour, NOT a JackLabs brand colour. No other brand file exists in the repo or Shared (search found only text mentions of JackLabs). Nayil may want to confirm these tokens are the intended theme.

## Unproven

- The gameplay path on the laptop (CONTINUE, then walking to Morgan) was not run; the laptop save is unknown. Whether NEW GAME starts at Town Quay is unverified.
- The on screen label is "MERCY" in the pause menu (`pp_pause_menu.gml` line 454); a live mercy bar during the fight was not confirmed.
- The diagram timing (about 18 s of reveals) was checked in a browser by eye only.
