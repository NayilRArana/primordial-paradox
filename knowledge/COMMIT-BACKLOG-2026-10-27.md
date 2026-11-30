# COMMIT-BACKLOG 2026-10-27

Classification of the 727 dirty paths under projects/primordial-paradox, measured
2026-10-27 with `git -C "D:/AI Agent Automations/Shared" status --porcelain -- projects/primordial-paradox`.

Class key:
- (a) generated or scratch output: do not commit; propose a .gitignore line.
- (b) finished work belonging to a named card: commit in gated groups (unless consequential, then review lane).
- (c) unknown, or work whose card is blocked/todo: do not commit; investigate.

Consequential rule: every path under `data/` is classed "real user data" by guard/review_reference.py
and the commit gate refuses it without a Reviewed-Artifact + Reviewed-Commit trailer or an attributable
override. This worker does not override. `tools/sync_*` matches the "external state or production script"
class and is treated the same. All consequential groups are listed for the review lane, not committed here.

## Path groups

| Path group | Count | Class | Card | Status |
|---|---|---|---|---|
| `*.bak-*` everywhere (README, DEVLOG, HACKATHON, data, game, knowledge, specs, tests, tools) | ~85 | a | many (t_ee178652, t_fffc168b, t_135be998, t_771e78ef, t_43904993, t_120dc9f2, t_7616a5ac, t_f96847c9, t_26dbea7d, t_29578bd8, t_70840bce, t_4321ea51, t_a6fb94f8, t_81178392, t_8e880980, t_c784d239, t_58c05f03, METALIVE1) | backup files left by lanes; ignore |
| `data/ai_cache/*.json` | 85 | a | bake/record mode (t_0cc52618, t_354f4e8a, t_acae7c0a) | AI reply cache; ignore |
| `data/ai_bake_open/replies.json` | 1 | a | KAGGLE-BAKE-OPEN t_354f4e8a | bake-open output; ignore |
| `assets/audio/ear_reviews/*.md` | ~105 | a | ear loop cards (t_154766b8, t_54ecd177) | generated review reports; ignore |
| audio render/log artifacts (`*.wav` non-sfx, `*.mp3`, `*.ogg.f32`, `build_report*.json`, `hook_report*.json`, `arrange_report*.json`, `render_log.txt`, `ogg_log.txt`, `score_table_*.txt`, `check_output*.txt`, `build_log.txt`, `arrange.log`, `theme_report.json`, `*_base.json`) | ~90 | a | musician cards | intermediate renders and reports; ignore |
| `formal/states/` (timestamped state dirs) | 1 dir | a | FV-DOC (t_b6d678d0) | TLA+/formal run state dumps; ignore |
| `knowledge/readiness-2026-10-24/build.out` | 1 | a | readiness runs | build log; ignore |
| `tools/idle_check.log.old` | 1 | a | t_84fe6ab8 | rotated log; ignore |
| `assets/audio/baroque_demo/` | 1 dir | c | M2 baroque research t_0ed3bd3f | demo scratch; investigate |
| `assets/retired_art/` (README + 2 png) | 1 dir | c | card t_4e54cc9e | retired art kept out of tree; investigate |
| `tools/ai_bridge.py`, `tests/test_ai_bridge.py` (uncommitted edits) | 2 | b | KAGGLE-BAKE-OPEN t_354f4e8a | done; COMMIT |
| `tools/bench_open_weights.py`, `tests/test_bench_open_weights.py` | 2 | b | W3 OPEN-WEIGHTS t_29578bd8 | done; commit |
| `tools/sam_mask.py`, `tests/test_sam_mask.py`, `knowledge/SAM-SEGMENT-LIVE-2026-10-26.md` | 3 | b | SAM-SEGMENT-LIVE t_fe2734d2 | done; commit |
| `tools/demo_bed.py`, `tests/test_demo_bed.py`, `knowledge/DEMO-BED-2026-10-26.md` | 3 | b | DEMO-BED t_81178392 | done; commit |
| `tools/check_cues.py`, `knowledge/MUSIC-CUE-LEDGER-2026-10-26.md` | 2 | b | MUSIC-CUE-LEDGER t_10cad8d9 | done; commit |
| `tools/kaggle_bake_open.py`, `tools/kaggle_r7_gpu.py`, `tools/make_bake_open_kernel.py`, `tools/kaggle/` | 4+ | b | KAGGLE-BAKE-OPEN t_354f4e8a / KAGGLE-GPU-R18 t_f96847c9 | done; commit |
| `tools/counterpoint/`, `tests/test_counterpoint_rules.py`, `tests/test_counterpoint_smt.py`, `tests/test_counterpoint_targets.py`, `tests/test_clash.py` | ~10 | c | M1a counterpoint checker t_836dbb1a | blocked; not ready |
| `tools/map_audit.py`, `tests/test_map_audit.py`, `knowledge/MAP-AUDIT.md` | 3 | c | LD-2 t_16872be8 | blocked; not ready |
| `tools/check_web.py`, `tools/build_web.ps1`, `knowledge/WEB-BUILD.md` | 3 | c | WEB-1 t_8efa889d | blocked; not ready |
| `tools/final_mix.py`, `tests/test_final_mix.py`, `knowledge/FINAL-MIX-2026-10-26.md` | 3 | c | W5 SCORE-FINAL t_120dc9f2 | todo; not ready |
| `tools/walker_bot.py`, `tools/theme_v5.py`, `tools/capture_hold_walk.py`, `tools/capture_save.py`, `tools/_save_capture_diag.py` | 5 | c | QA-PLAYTHROUGH t_84fe6ab8 (running) / musician | running or unknown; skip |
| `tools/bake_personas.py`, `tools/bake_open_filter.py`, `data/talk_personas.json`, `data/talk_personas_bake.json`, `data/schemas/talk_personas.schema.json`, `tests/test_talk_personas.py` | 6 | b* | META-NPC-TALK t_acae7c0a | data/ consequential; review lane (review card t_41da481b ready) |
| `data/` all other modified/untracked JSON (audio.json, maps/all.json, palettes, scenes, slice.json, sprite_redraw_queue.json, ui_layouts.json, ear/eye ledgers, meta_bake.json, counterpoint_targets.json, hod_dissonance_devices.json, sfx_blips.json, demo/run_002.json, talk/*.json) | ~110 | b* | many | data/ consequential; review lane |
| `game/` all modified/untracked (yyp, gml, sprites_src bg/chars/enemies/env/ui, pp_scene) | ~75 | b* | art and gamedev cards | game/ manual-accept + consequential; review lane |
| `assets/audio/sfx/*.ogg` + `*.wav` (footstep_a/b, knife_slash, text_blip_*) | 16 | b | SFX-WIRE / SFX-1 t_efdf181b, t_f9a87b4f | done; commit (non-consequential) |
| `assets/audio/<track>/*.ogg`, `*_loop.json`, `build_*.py`, `check_*.py`, `NOTES.md`, `*.mid` (theme tracks) | ~60 | b | MUS-* / AUTO-MUSIC-NEXT cards | done; commit |
| `assets/audio/<track>/master1/*` (huge .wav/.ogg masters) | ~20 | c | W5 SCORE-FINAL t_120dc9f2 | todo; review |
| `tools/art/make_*.py` (new art generators: make_portrait_prometheus_v2, make_style_b_places, make_title_bust/cone/sign/wheel_v2, make_ui_frames/party_v2, art_b_characters_before_after) | ~9 | b* | ART-B cards | game/ output; review lane |
| `game/sprites_src/chars/*_ow24.*`, `zeus_ow_walk8.*`, `game/sprites_src/env/{halls,quay_storm,street}` | ~15 | b* | ART-B-OPENING t_3a2d0514 / KAGGLE-GPU-R18 t_f96847c9 | game/ consequential; review lane |
| `knowledge/*.md` (new dated writeups: READINESS, GATE-GREEN, REVIEW-*, BEAT-SHEET, BUG-TRIAGE, CLEANROOM, COUNTERPOINT-*, DEMO-*, EAR-*, FINAL-MIX, FONT-CONTRACT, GEMINI-*, JRPG-LESSONS, KEY-*, LEVEL-DESIGN, MAP-AUDIT, MUSIC-CUE, NES-AUDIT-SLICE, PALETTE-RULINGS, PINE-*, QUEUE-SOURCE, R7-GPU, ROADMAP-EVIDENCE, SCENES-S1-S3, SFX-BLIPS, SPRITE-*, SUBMISSION-*, TEST-*, THIRD-PARTY, TITLE-DISSONANCE, VIDEO-PLAN, VIRAL-*, WEB-BUILD, WINNERS-STUDY, ANDROID-BUILD, ARRIVAL-CONTENT, CHANGES-NEXT-BUILD, DEMO-NIGHTLY) | ~90 | b | various done cards | knowledge/ is non-consequential; commit in dated batches |
| `knowledge/maps/` (REAL-PLACES.md, SCENE-FACT-SHEETS.md) | 2 | b | PINE-PLACES-DIGEST t_753fb388 | done; commit |
| `specs/17-action-movement.md`, `specs/20-demo-route.md`, `formal/`, `nes-port/`, `authoring/` | ~10 | c | FV-DOC / NES-PORT / authoring cards | investigate (20-demo-route also staged D by another lane) |
| `output/*` modified tracked previews and nes reports (bg_battle_*_frame.png, sfx_preview_3x.png, ts2_*_preview.png, ui_*_preview.png, ui_*_nes_report.json) | 11 | a/b | art and audit cards | generated previews; mostly gitignored already, the modified ones are tracked fixtures |
| `lessons-inbox.md` (staged A), `data/scenes/all.json`, `data/schemas/cutscenes.schema.json`, `game/scripts/pp_scene/pp_scene.gml`, `knowledge/FIRST-FIGHT-FINDING-2026-10-26.md`, `tools/art/make_drive_map.py`, `tools/capture_first_fight.py` (staged MM), `specs/20-demo-route.md` + `tests/test_route_continuity.py` (staged D) | ~8 | - | another lane's staging | DO NOT TOUCH: already staged in the shared index by another lane |

## Proposed .gitignore lines (do not edit .gitignore here; the manager applies these)

    *.bak-*
    data/ai_cache/
    data/ai_bake_open/
    assets/audio/ear_reviews/
    assets/audio/**/*.mp3
    assets/audio/**/*.f32
    assets/audio/**/build_report*.json
    assets/audio/**/hook_report*.json
    assets/audio/**/arrange_report*.json
    assets/audio/**/render_log.txt
    assets/audio/**/ogg_log.txt
    assets/audio/**/score_table_*.txt
    assets/audio/**/check_output*.txt
    assets/audio/**/build_log.txt
    assets/audio/**/arrange.log
    assets/audio/**/theme_report.json
    formal/states/
    knowledge/readiness-2026-10-24/build.out
    tools/idle_check.log.old

Note on .wav: sfx .wav files are tracked and shipped beside their .ogg, so a blanket `*.wav` is wrong.
The theme-track .wav files are intermediates; if the musician lane wants them ignored, that is their call.

## Consequential groups for the review lane (do not override)

- All `data/` paths (real user data class): the modified tracked data files plus the untracked new data
  files, roughly 110 paths. Review artifacts already exist for two prior data commits
  (manager/reviews/2026-10-27-head-red-items-review.json, 2026-10-27-pp-scenes-s1-s3-review.json).
- All `game/` paths (manual-accept prefix for primordial-paradox): roughly 75 paths.
- `tools/sync_data.py`, `tools/sync_art.py` (external state / production script class).
- `tools/art/make_*.py` generators whose outputs land under `game/` and `data/`.
