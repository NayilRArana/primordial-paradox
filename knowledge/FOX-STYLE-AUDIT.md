# Audit: existing progress against FOX-STYLE

Date: 2026-10-22. Method: read every module under `game/scripts/`, the checkers under `tools/`, and the data
schemas, then classify each against a section of `knowledge/FOX-STYLE.md`. Nothing here is inferred from a plan or
a commit message; each line names a file that was opened.

The headline finding, stated first because it changes what the rest of this file means: **the code was written
before FOX-STYLE existed, and in almost every case the code is more specific and better than the doctrine drafted
from the study.** So the correct reconciliation runs doctrine to code, not code to doctrine. Where they disagree
and the code is right, `FOX-STYLE.md` is amended. Where they disagree and the code is genuinely missing something,
that is listed as a rewrite or a gap below.

Refactoring working, tested modules to match a document written later would be churn with a real chance of
breaking a game that currently runs. It is not being done.

---

## 1. Conforms

These already derive from a FOX-STYLE section. No change.

| File | Section | Evidence |
| --- | --- | --- |
| `game/scripts/pp_dodge_recipe/pp_dodge_recipe.gml` | 3 bullet patterns | A recipe is compiled once into a stable sorted spawn list, aimed at spawn time, seeded through one rng stream. Exactly the pattern adopted, and better documented than the doctrine. |
| `game/scripts/pp_dodge_arena/pp_dodge_arena.gml` | 3 bullet patterns | Owns the live hazard list; collision on the player marker; one clear. |
| `game/scripts/pp_scene/pp_scene.gml` | 10 cutscenes | Command list with one case per command, unknown command reported, `end` terminates. No scene is an object. |
| `game/scripts/pp_battle_director/pp_battle_director.gml` | 1 battle state machine | One struct, one phase value, one step function per phase, phase setter is the only door. |
| `game/scripts/pp_ledger/pp_ledger.gml` | 2 morality | Counters are the only record and the route is derived on read, which is stronger than the doctrine's wording. No stored duplicate. |
| `game/scripts/pp_save/pp_save.gml` | 6 save | Versioned payload, backup path, live-operation gate with idle negative. |
| `game/scripts/pp_data/pp_data.gml` | 11 data pipeline | Validated load path. |
| `game/scripts/pp_audio/pp_audio.gml` | 9 audio | Cues resolved through a manifest, one entry point, duck and unduck. |
| `game/scripts/pp_input/pp_input.gml` | 0 law 7 | Edge triggered with a release gate. |
| `tools/check_data.py` | 11 data pipeline | Enforces schema, then references, then per-command fields. Scene command names are checked against a known set, so law 4 is satisfied at build time. |
| `tools/gen_project.py` | 12 organisation | Generates the resource list and never overwrites a hand-written event body. |
| `game/scripts/pp_config/pp_config.gml` | 0 laws 6 and 9 | Timing constants in one place, including the pause values. |

---

## 2. Needs a rename (doctrine amended, code untouched)

These are vocabulary disagreements where the code won. The doctrine has been amended in place; this list records
what changed so nobody re-litigates it.

| Doctrine said | Code says | Files affected | Decision |
| --- | --- | --- | --- |
| battle `mode`, named modes | battle `phase`, per phase step functions | `pp_battle_director`, `FOX-STYLE.md` s1 | Phase wins. A battle has phases and the code is already consistent. Amended. |
| dialogue codes: backslash escapes, slash halt, caret delays | dialogue codes: `{pause:N}`, `{speed:N}`, plus punctuation pauses at 8 and 3 frames | `pp_dialogue`, `pp_config`, `FOX-STYLE.md` s7 | Braces win. They are implemented, tested and cannot be confused with prose characters. The caret family was the studied shape and is not being adopted. Amended. |
| scene commands: place, move, say, wait, fade, music, branch, set, call | scene commands: say, move, face, wait, fade, music, sfx, camera, shake, spawn, destroy, battle, setflag, branch, end | `pp_scene`, `tools/check_data.py`, `FOX-STYLE.md` s10 | The implemented set wins, it is checked by name. Amended. |
| audio API: prepare, play, music, music_volume, stop_music | audio API: cues, manifest, play, play_theme, duck, unduck, blip | `pp_audio`, `FOX-STYLE.md` s9 | The implemented API wins. Amended. |

---

## 3. Needs a rewrite, or is a declared gap

Two real items and one honest gap. Each is named by file and each gets an ordered card.

### 3a. Two typewriter implementations (law 8, real violation)

Files: `game/scripts/pp_dialogue/pp_dialogue.gml` and `game/scripts/pp_battle_text/pp_battle_text.gml`.

`pp_dialogue` has its own reveal loop: items, wait accumulation, punctuation pauses, advance and closed. It also
has its own draw. `pp_battle_text` has a separate reveal loop: `pp_text_board_step`, `pp_text_board_skip_line`,
`pp_text_board_done`, and its own draw with `draw_text_ext`.

So the project has two implementations of the same reveal state machine, which is precisely what law 8 forbids and
precisely what the studied game does not do (dossier 4 records that battle narration reuses the same writer at a
different origin).

The correct fix, in order:

1. one reveal implementation that owns items, wait, speed, pause and dismiss
2. two layouts, not two revealers: the dialogue box layout with a portrait, and the battle board layout with
   several lines
3. `pp_battle_text` reduced to a layout over the shared reveal

This is deliberately not being done in the same pass as the doctrine work. It touches two tested modules and the
one screen that currently runs, and it deserves its own spec and its own verification. It is carded, ordered and
named, which is the honest place for it.

### 3b. The route ledger records outcomes but not per-enemy exits (section 2 gap)

File: `game/scripts/pp_ledger/pp_ledger.gml`.

The ledger records counters by kind (boss, regular) and derives the route on read. That satisfies the doctrine's
requirement that the story reads counters. What it does not yet have is the per-enemy exit record: three states per
enemy (down, spared, turned) and a fight verdict that flatters the player while the ledger stays exact.

Consequence today: the game can tell you how many spares you have, and cannot tell you how any particular enemy in
a particular fight left. For the prison branch and the Kronos ending, the counters are sufficient. For a fight
summary, a post-battle screen, or any future per-enemy dialogue, they are not.

This is an addition to a conforming module, not a rewrite of it. Carded.

### 3c. No shared menu renderer (section 8, gap, not yet a violation)

Files: `game/scripts/pp_title/pp_title.gml` has `pp_title_select` and `pp_title_draw_menu_window`. There is no
`pp_menu` module anywhere in the tree.

With exactly one menu in the game this is not yet a duplicate implementation, so it is not a violation today. It
becomes one the moment a second menu (pause, battle commands, item list) is written inline in its own module.

Decision: do not extract speculatively now. The trigger is explicit: **the second menu must use a shared renderer,
so extracting `pp_menu` is the first task of whichever card adds the second menu.** Recorded here so the trigger
cannot be missed.

---

## 4. Not audited, and why

- `game/objects/*` beyond structure: the objects are thin event shims that call modules, which is correct, and
  auditing their event bodies adds nothing the module audit does not already cover.
- `game/scripts/pp_art`, `pp_font`, `pp_camera`, `pp_map`, `pp_overworld`, `pp_app`, `pp_rng`: these are presentation
  and driving code with no FOX-STYLE section of their own. They fall under law 8 (one renderer per thing) and law 1
  (one owner), both of which they satisfy by inspection, with `pp_app` correctly being the one singleton that drives
  the app.

---

## 5. Summary

- conforms: 12 files, no change
- rename: 4 vocabulary disagreements, doctrine amended so the code and the guide now agree
- rewrite: 1 real violation (`pp_text_board` reveal duplication), carded with a three step plan
- gaps: 2 (per-enemy exit ledger, shared menu renderer with an explicit extraction trigger)

Nothing in this audit is blocked. Nothing was rewritten to satisfy a document.
