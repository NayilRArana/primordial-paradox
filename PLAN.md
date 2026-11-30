# Primordial Paradox: game dev plan and the gamedev bot (manager, 2026-10-19)

Nayil's goal: "Make game dev SMOOTH as butter for me." Game: Primordial Paradox (PP), a Greek myth 8-bit JRPG (notebook 2026-10-19, pages 1 to 5; transcript at Shared\notes\notebook-2026-10-19\TRANSCRIPT.md). Round-1 research: Shared\notes\notebook-2026-10-19\round1\research-assistant.md (feasibility, NES clause, decomp legal status). Synthesis: SYNTHESIS-1.md decisions 14 to 16.

## 1. The copyright line (read first, applies to every bot)
- Toby Fox owns Undertale and Deltarune: code, art, music, text. Copyright protects that expression, not the idea of a turn-based battle with a dodge phase. Nayil's order of 2026-10-19 is explicit: the gamedev lane is to have as much GameMaker and Undertale/Deltarune decompilation knowledge and ability as can be had, and to be able to read the decompiled code. That order supersedes the earlier no-study rule in this file.
- What is allowed: READING the decompilations as reference to understand architecture (room and object structure, event flow, save layout, text systems, battle state machines, menu and audio routing) with the tooling below. Study copies stay outside the game repo, under knowledge\study\, gitignored, never shipped.
- What is forbidden, and this is the part that keeps a takedown notice away: our repo never contains their code text or a lightly reworded copy of it, their sprites, fonts, sounds or music, their character names, dialogue or item names, or a module whose structure traces one to one onto one of their objects. Paraphrasing their code is still copying, and renaming variables does not launder it.
- THE PROVENANCE LOG IS THE PROOF. Every subsystem studied gets an entry in knowledge\PROVENANCE.md: what was read, the mechanics learned in plain language, and specifically how our implementation differs in architecture, naming, data model and state handling. A subsystem with no entry cannot be committed. This is the record that answers a complaint with design history rather than a promise.
- Study library (verified on GitHub 2026-10-19): UnderminersTeam/UndertaleModTool (the reference decompiler and the best description of how a GameMaker game is assembled), deltamodders/deltamodkit (full GMS2 Deltarune decomp and port), TeamBlossomDevs/DeltaruneDecomp, kittibyte/UndertaleDecomp, utdrwiki/code-viewer, puggsoy/GMExtract. The GameMaker manual remains the authority on behaviour.
- Every mechanic is still written first as a plain-language SPEC in specs\ (what the player sees and does, numbers, timings) and the code is written from that spec in our own architecture, which is also just better engineering.
- Assets: 100 percent original art, music (Musikage engine plus Nayil), text. No ripped sprites, fonts, sounds or dialogue.
- Names: original or public-domain myth names (Kronos, Prometheus, Atlas, Ouranos are public domain). Nothing that echoes Undertale or Deltarune names, characters or lines.
- Result: the code does similar things because the genre does (a turn-based battle with a dodge phase is a genre, not his property), and it looks different because it was written fresh, from specs, in our own architecture, with a provenance record for each subsystem.

## 2. What the game needs (from the notebook)
- GameMaker Studio (GML), 8-bit look (NES palette and resolution feel, 256x240 base, integer scaling), a tiny on-rails JRPG.
- Overworld: FF3-style tile maps, scripted paths: intro cutscene (Faux Wessex Lane Halls move-in), Map 1 Soton High Street and Harbor, Map 2 small ship, Map 3 AI data center dungeon (hack puzzles), London prison, One North Quay research facility (time puzzles), the final AI OS room.
- Battles: FF-style battle field layout, Castlevania-style battle sprites, detailed boss backgrounds, a bullet-dodge phase, no EXP; spare or kill choices that feed a route flag (genocide or not) which changes the prison cutscene (Prometheus or Atlas) and the Kronos ending (forced kill or spare); bosses Percy (Poseidon), Hector (Hades), Kronos; tutorial fight Navy Sailors; god powers or weapons gained from defeated enemies.
- Story systems: dialogue boxes with portraits, cutscene scripting, the "veil" lore, a post-credits Ouranos scene, save and load.
- Music: intro A minor waltz with scrolling text, Percy theme (E minor to G minor, 3/4, "Tyrant"), Kronos family leitmotif; delivered by the musician lane as OGG from FamiTracker renders.
- NES ROM: a separate later artifact, not this engine (research verdict).

## 3. Engine architecture (original, ours)
Folder: D:\AI Agent Automations\Shared\projects\primordial-paradox\ (GameMaker project in game\, specs in specs\, data in data\, tests in tests\, tools in tools\).
- Data-driven: maps, encounters, enemies, bullet patterns, dialogue and cutscenes live in JSON or simple text in data\, so Nayil edits content, not code. A tools\ checker validates every data file (schema, missing references) and runs in the CI gate.
- Core systems (each a GML module with its own spec): state machine (title, overworld, cutscene, battle, menu), input map (keyboard and gamepad), camera and pixel-perfect scaling, tilemap overworld with rails and triggers, dialogue engine (typewriter text, portraits, choices), cutscene runner (a small command list: move, say, wait, fade, music), battle director (turn order, menus FIGHT, POWER, TALK, SPARE, ITEM as our own names), dodge arena (player marker, hitboxes, pattern scripts), route ledger (kills and spares, flags), save system (versioned JSON), audio bus (music, SFX), palette and shader for the 8-bit look.
- Pattern scripting: bullet patterns as small data recipes (spawn, path, speed, timing) so new attacks need no new code.
- Debug tools: room warp, flag editor, pattern previewer, frame stepper; all behind a debug build flag.

## 4. The gamedev bot (Hermes profile `gamedev`)
- Model: deepseek-v4.1-flash on opencode-go like every lane (fallback deepseek-v4-flash).
- Skills it gets (written as Hermes skills plus shared knowledge files under Shared\projects\primordial-paradox\knowledge\): GML language and the GameMaker project format (.yyp, .yy, .gml are text it can edit), GameMaker build from the command line (Igor) once Nayil has GameMaker installed, JRPG and dodge-battle design patterns (genre level), the clean-room rule above, the data checker, how to write a spec.
- Workflow per feature: spec (plain words, numbers) -> data and code -> tests (data checker, GML unit tests via an open-source GML test framework with a permissive licence if one fits, a headless run if the build tool allows) -> a short clip or screenshot list for Nayil's manual check -> commit through the VC1 gates (unit, integration, manual).
- Nayil's smoothness: one command to build and run (tools\run.ps1, hidden console), a dev log of what changed in plain words, and every content edit possible from data files.

## 5. Phases, each a derivative of the one before

Every phase names the subsystem it produces and the FOX-STYLE section it derives from. A phase with no section
citation is a planning bug. `knowledge\FOX-STYLE.md` is the doctrine; `knowledge\FOX-STYLE-AUDIT.md` records what
already conforms.

**P0, foundation (done).** Repository, generators, checkers, schemas, spec set. Derives from FOX-STYLE section 12
(project organisation) and section 11 (data pipeline). Produces: the tree, `tools/`, `schemas/`, `specs/`.

**P1, the frame and the flow (done).** App state machine, input, camera and scaling, the 8-bit look, the title
screen. Derives from FOX-STYLE section 8 (menus, for the title menu) and law 7 (input). Produces: `pp_app`,
`pp_input`, `pp_camera`, `pp_art`, `pp_font`, `pp_title`.

**P2, the world.** Overworld rails and triggers, maps, room transitions, one intro scene. Derives from FOX-STYLE
section 5 (rooms, doors, transitions) and section 12 (tiles as resources). Produces: `pp_overworld`, `pp_map`,
`pp_flow`, and the transition half of `pp_scene`.

**P3, the word.** Dialogue with the reveal machine and the portrait, then the scene command list in full. Derives
from FOX-STYLE section 7 (text) and section 10 (cutscenes). Produces: `pp_dialogue`, `pp_scene`, `data/dialogue`,
`data/scenes`.

**P4, the fight.** Battle director, battlefield layout and turn flow, the command set, the dodge arena and pattern
recipes, the route ledger, the save. Derives from FOX-STYLE section 1 (battle state machine), section 4 (layout and
turn flow), section 3 (patterns), section 2 (route ledger) and section 6 (save). Produces: `pp_battle_director`,
`pp_battle_commands`, `pp_dodge_arena`, `pp_dodge_recipe`, `pp_ledger`, `pp_save`.

**P5, the vertical slice.** Map 2 small ship plus the Percy boss, end to end: overworld, one scene, the tutorial
fight, the full battle, spare and kill, the route flag, save, music hooks. Derives from every section above and
adds nothing new; if the slice needs a mechanism P1 to P4 did not produce, that mechanism was missing from the
doctrine and FOX-STYLE is extended first. Produces: content, not code.

**P6, the demo.** The rest of the maps and bosses, the routes and the endings. Derives from section 2 (the route
ledger drives the prison branch and the Kronos ending) and section 10 (the scenes). Produces: content plus the
audio and art the musician and art lanes supply.

**P7, later.** The NES-flavoured ROM as a separate promo artifact. Not an engine phase; it derives from section 12
only in that its assets come from the same sources.

Two standing work items cut across phases and are ordered by trigger, not by phase:

- unifying the two typewriter reveal implementations (FOX-STYLE-AUDIT section 3a) comes before any new screen that
  needs text
- extracting a shared menu renderer (FOX-STYLE-AUDIT section 3c) is the first task of whichever card adds the
  second menu

## 6. Decisions for Nayil
1. GameMaker installed on this PC (and which version)? Free tier now, commercial licence before selling.
2. Scope: vertical slice first (recommended) or full demo.
3. Names still open (notebook page 4): Kronos family name, Titans and the rest.
4. Confirm the copying rule, which is the one that actually protects you: no decompiled Toby Fox code text, sprites,
   fonts, sounds, music, data tables, names or dialogue anywhere in the project, and every subsystem studied gets a
   provenance line. Reading for architecture is allowed and is what section 1 of this file describes.
