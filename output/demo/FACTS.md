# Demo facts (Phase S, 2026-12-13; 90 s redo same day, HEAD 4dfe29c)

Only numbers marked VERIFIED go on screen. Repo: `D:\AI Agent Automations\Shared\projects\primordial-paradox`, HEAD 9ec94ec when measured.

## 1. Workers and models (old claim: "15 DeepSeek Flash workers")

Command: `for d in C:/Users/naran/AppData/Local/hermes/profiles/*/; do grep -m2 -E "^\s*(default|model|provider):" $d/config.yaml; done` (model lines only; no .env, auth.json or token file opened).

- 17 profile folders. 15 config.yaml files name `deepseek-v4.1-flash` (14 task profiles plus `manager-uncut`); `astra-6-2` names `astra-6.2`; `default` names no model.
- `manager-uncut` is Demiurge, the overseer, not a worker. `CLAUDE.md` says 13 workers. So "15 workers" is wrong; the config count is 15 profiles on that model, 14 of them workers.
- Nothing in the PP git history credits a Hermes DeepSeek profile. VERDICT: DROP the "15 workers" number. Superseded in part by section 8: Nayil says the DeepSeek workers did work on PP (a manager may have committed their output), and the board proves a card count.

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
- The diagram timing (reveals end at about 14.3 s, readable by 18 s) was checked in a browser by eye only, 2026-12-13.
- Whether Morgan's fight shows a live MERCY bar on the laptop build is still unconfirmed; TALK there uses the offline fallback (no bridge).

## 7. The 90 s redo: story and where each spoken claim comes from

Arc (from the sources, not invented): the bet is hypothesis 1 in Nayil's notebook (learn game making the way the industry did, with "my company of AI game devs"; `knowledge/talk-aitinkerers/notebook-2026-12-11/NOTEBOOK.md` p10, p08); the team works like a studio with cards and checks (`knowledge/talk-aitinkerers/round-2026-12-11/SLIDES.md` slide 7a); the game (FORM-ANSWERS.md "What did you build"); gates and NES limits (FORM-ANSWERS.md "What will another builder learn"); misses that became gates (`knowledge/talk-aitinkerers/PROPOSAL.md` "What will another builder learn"; SLIDES.md 7b). The playtest, fix, gate loop is shown in `knowledge/PLAYTEST-BATCH-2026-12-13.md` (Phase F and H playtests, provenance gate at line 115).

| Spoken claim | Source |
|---|---|
| NES style role playing game | FORM-ANSWERS.md line 17 |
| I wrote no code; I directed a team of AI agents | FORM-ANSWERS.md line 17; section 4 above (commit trailers) |
| learn the way the industry did; started where modern games started | NOTEBOOK.md p08 and p10 hypothesis 1 |
| Famicom, Japan, 1983; NES in the US 1985 | section 5 above (`knowledge/pp-source-of-truth/09-nes-era-and-constraints.md` line 8) |
| programs with one job each: manager plans, builders code, musician arranges, testers and reviewers check | `knowledge/pp-source-of-truth/01-fleet-and-nodes.md` profile table (builder, gamedev, musician, testing, audit, code-review, research-assistant) |
| every task is a card with a check | `D:\AI Agent Automations\CLAUDE.md` "How to run a cycle" step 3; SLIDES.md 7a |
| Town Quay in Southampton, where I studied | `data/encounters/all.json` (morgan_gate, "Captain Morgan, Town Quay"); NOTEBOOK.md p11 (MSCS Southampton) |
| Captain Morgan blocks the way; hit or talk; mercy meter; spare | encounter id `morgan_gate`; FORM-ANSWERS.md line 25 (MERCY meter, spare). Exact spare rule (trust 3 or more, health at or under 25 percent) is simplified to "raise it enough" |
| Claude agents wrote most of the code | section 4: 67 of 95 commits carry Claude trailers (52 Sonnet 5.5, 15 Opus 5.5) |
| DeepSeek worker bots, cheap models, finished about 500 task cards | section 8 |
| a gate is a small program that passes or fails the work | FORM-ANSWERS.md line 33 |
| each 8 by 8 tile gets three colours; a fourth colour fails | `tools/nes_check.py` header lines 13 and 17 |
| five channels, only a few notes at once | section 9 |
| a battle tune that is too plain fails | section 9 (`tools/complexity_check.py`) |
| a vision check passed sprites that looked like mud; each miss became a new gate | PROPOSAL.md line 21 ("judges accepted sprites a human read as mud"; "Each failure became a gate"); SLIDES.md 7b. I did not confirm the human was Nayil, so the line says "looked like mud", not "I saw" |
| I play the builds and find what the checks miss | PLAYTEST-BATCH-2026-12-13.md Phase F ("playtest of 21c3c36 (four issues)") and Phase H; HANDOVER-LAPTOP.md bug list "from his laptop playtests" |
| muse-image-1.0 drafted concept art | section 5 |
| the music is still in progress | `knowledge/pp-source-of-truth/04-music.md` (10 of 19 cue rows have audio; revamp cues not wired) |

Left out on purpose: 15 workers, 23k lines, test totals, live typed TALK (no bridge on the laptop), the Flintlock, "clean room".

Word count: `python output/demo/check_script.py` gives 230 spoken words (25, 65, 38, 63, 39), PASS (limits 195 to 235). Pace about 2.55 words per second, so the slide timestamps are 0:00, 0:10, 0:36, 0:51, 1:15, end about 1:30.

## 8. DeepSeek workers on PP (Nayil, 2026-12-13: they were among the workers)

Command (read only; board through the CLI, no credential file opened):
`hermes kanban --board nayil-ops list --json > kanban.json`, then
`python -c "import json,re,collections;d=json.load(open('kanban.json',encoding='utf-8'));W={'builder','gamedev','testing','audit','code-review','musician','research-assistant'};c=collections.Counter((t['assignee'],t.get('model_override')) for t in d if t['status']=='done' and t['assignee'] in W and re.search('primordial',(t.get('title') or '')+' '+(t.get('body') or '')+' '+str(t.get('workspace_path') or ''),re.I));print(sum(c.values()),c)"`

Result 2026-12-13: 1,644 cards on the board. 502 cards are status done, assigned to the 7 PP worker profiles, and name "primordial" in title, body or workspace path: testing 110, gamedev 92, musician 92, builder 74, research-assistant 58, audit 45, code-review 31. Model override: none on 487 (the profile default, `deepseek-v4.1-flash` on opencode-go per section 1), deepseek-v4.1-flash on 8, deepseek-v4-pro on 6, kimi-k3.1-pro on 1. So 495 ran on DeepSeek Flash by config. Completed between 2026-10-19 and 2026-12-13 (UTC, field completed_at).
Caveats: "done" is the board status, not an audit of each card; the profile default model was read from today's config, so an older card may have run on an older default; README line 351 says Claude subagents did worker jobs while Hermes was out of credits. The script says "about 500", the diagram says "DeepSeek bots take cards" with no number.

## 9. NES sound limits and the music check that exists

- The NES sound chip (2A03 APU) has five channels: Pulse 1, Pulse 2, Triangle, Noise, DMC (a 1 bit sample channel): `knowledge/pp-source-of-truth/09-nes-era-and-constraints.md` lines 33 to 40 (source nesdev.org/wiki/APU). PP also uses the Konami VRC6 cartridge chip for three more voices (same file line 42; `tools/arrange_tonal.py` lines 10 to 21). The script says "the sound chip has five channels", which is true of the NES chip; it does not claim PP uses only five.
- The music check named on screen is `tools/complexity_check.py`: battle profile gates syncopation_rate 0.10, distinct_durations 6, max_same_dur_run 4, melody_range 24, chromatic_step_rate 0.10, contour_complexity 0.45, leap_rate 0.20, pitch_classes_used 9 (lines 19 to 29); exit 1 when any gate fails. No repo check counts channels; the arranger assigns one role per channel by construction, so the page does not claim a channel gate.
- The soundtrack is not finished (section 7, last table row).
