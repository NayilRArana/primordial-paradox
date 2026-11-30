# FOX-STYLE: the engine doctrine for Primordial Paradox

Purpose: this is the single style guide every future system in this project derives from. If a system cannot be
derived from a section of this file, the file is incomplete and must be extended first, then the system built.

Rule for any worker holding this file: you do not need the study material to build the next system. You need this
file, the spec for your subsystem, and the GameMaker manual. If you find yourself wanting the decompiled source,
the answer is already missing from this file, so add it here in plain prose and build from that.

Authority order: the GameMaker manual for engine behaviour, this file for our architecture, the spec for the
numbers and the player experience, the data schemas for content shape.

---

## 0. The ten laws

These are cross cutting and they apply to every subsystem below. A system that breaks one of them is wrong even
if it works.

1. One owner per domain. A battle is one module that owns a mode value, not a graph of objects talking to each
   other. A scene is one runner. A save is one module. Ambiguous ownership is the root cause of most of the bugs
   this project has already paid for.

2. Mode is data, not control flow. A state is a named value in a struct that a function switches on. No module
   advances by setting a global from another module.

3. Content is validated data. If a designer changes it, it is a row in a JSON file with a schema, and a broken
   row stops the build. Code is for mechanisms, never for content.

4. Every reference resolves at check time. A name in content must be a name that exists. The checker proves it. No
   loader in this project returns nothing and hopes.

5. Teardown is guaranteed. Anything spawned for a phase is destroyed when the phase ends, and the phase cannot
   end without the teardown. Prefer an owned list or an owned parent over scattered instance handles.

6. Timing is expressed in frames at the design level and converted once. Fades, delays and audio ramps are
   authored in frames. Exactly one function per domain converts to milliseconds or seconds.

7. Input is edge triggered with a release gate. A held direction is one press. A menu is driven by presses, never
   by a level check on a key.

8. One renderer per thing. One text writer for the whole game. One menu renderer for the whole game. A second
   implementation of the same presentation is a defect even when both look right.

9. Durability is explicit. What survives a room change lives in the save payload by name. What does not survive
   is local. There is no third category and nothing durable lives in a shared flag index.

10. Nothing of theirs comes near us. No code text, no identifier, no sprite, no font, no sound, no line of prose.
    We take shapes and ideas, we write our own words, and the provenance log records it.

---

## 1. Battle state machine

Derived from dossier 1. Spec: `specs/07-battle-director.md`.

Pattern adopted: one battle director owning one named mode value and a small closed set of phase values. The
modes are: intro, command, resolve, dodge, victory, ending. Exactly one mode is active and only the director
changes it. The command phase iterates a turn queue built at round start, not a fixed three slot index, so "who is
still to act" is a value.

Our names: `pp_battle` module, a battle struct with `phase`, `turn_queue`, `turn_index`, `round`, `enemies`,
`party_view`, `arena`, `pattern_runner`, `timers`. Phases as named constants, never bare numbers. The implemented
phase set is: intro, menu, resolve, message, telegraph, dodge, result, ending. Each phase has one step function and
`pp_battle_phase_set` is the only door that changes the phase.

Data shape: an encounter row names its enemy rows, the arena id, the party layout case and the music. Enemy rows
carry name, health, attack, defence, the resolve threshold and the act list. Nothing about a fight is a switch in
code.

The rule: **the battle is one owner with one mode value, the turn order is a queue, and no other module writes the
mode.**

Along-track law: the command set is ours, and every command costs a turn, including the gentle ones. There are no
free actions, because a peaceful run must cost the same as a violent one.

---

## 2. Morality and the no-experience premise

Derived from dossier 2. Spec: `specs/10-route-ledger.md`.

Pattern adopted: a route ledger recording each enemy's exit as one of three states, rolled up into a fight verdict
that is generous, while the per-enemy ledger keeps the exact truth. Durable counters feed the story. No experience,
anywhere, ever.

Our names: exit states `down`, `spared`, `turned`. Fight verdict `verdict` with values `quiet`, `mixed`,
`violent`. Durable counters `count_down`, `count_spared`, `count_turned`. Per-enemy progress toward sparing is
`resolve`, threshold `resolve_max`.

Data shape: ledger row per enemy with id, exit state and the round it exited. Counters live in the save payload
under `route`. Nothing the story reads is computed at read time; it is recorded at the moment it happens.

The rule: **every enemy exit is recorded as one of three states, the fight verdict flatters the player while the
ledger stays exact, and no fight ever grants experience because the field does not exist.**

Never introduce an experience field, not even a zeroed one. A field that is always zero invites a future
contributor to make it non-zero and destroy the premise.

---

## 3. Bullet patterns

Derived from dossier 3. Spec: `specs/08-dodge-arena.md` and `specs/09-bullet-pattern-recipes.md`.

Pattern adopted: a pattern is a data recipe, not an object. One runner interprets timed spawn instructions. Every
live projectile is owned by that runner, so clearing is one operation and cannot be forgotten. Collision lives on
the player marker, not on bullets, because there is one player and many bullets.

Our names: `pp_pattern` runner with `live`, `recipe`, `cursor`, `frame`. Projectiles are typed entries in `live`.
The marker is the player's `hitbox` with `invuln` frames and `damage` applied by the marker.

Data shape: a recipe is a list of steps, each step a spawn with a count, an interval in frames, a shape (single,
ring, fan, aimed), a speed, a bullet skin id and an optional aim at the player. A pattern file names its steps in
order. The checker verifies every bullet skin and every referenced step.

The rule: **a pattern is a validated recipe, the runner owns every projectile it spawns, collision is on the
player marker, and clearing the arena is one call that cannot be skipped.**

---

## 4. Battlefield layout and turn flow

Derived from dossier 4. Specs: `specs/07-battle-director.md`, `specs/13-8bit-look.md`.

Pattern adopted: party on the left, enemies on the right, the arena band in the middle, one text system with a
battle origin, and party placement as three explicit cases by party size rather than one formula. Every position
in one layout module so the composition retunes in one place.

Our names: `pp_battle_layout` with `arena_top`, `arena_bottom`, `party_x`, `enemy_x`, `party_rows` (one row per
party size), `text_origin`, `face_offset`.

Data shape: layout constants in one module, overridable per encounter by an optional `layout` field in the
encounter row, which exists for boss arenas only.

The rule: **party left, enemies right, arena between, one text origin, and every command costs a turn.**

Turn flow, fixed: intro, command (queue order), resolve party actions, dodge, apply damage and record exits, then
either the next round or victory. There is no "enemies simply deal numbers" fallback; the dodge phase always runs.

---

## 5. Rooms, doors and transitions

Derived from dossier 5. Specs: `specs/01-state-machine.md`, `specs/04-overworld-rails-and-triggers.md`.

Pattern adopted: a door requests a transition; one transition module owns the fade out, the room change and the
fade in, plus the entrance value that tells the new room which door was used. The request is idempotent: a door
that overlaps the player for several frames starts one transition, not many.

Our names: `pp_flow` module with `request(room, entrance)`, `is_busy()`. Doors call `pp_flow.request`. Rooms
declare their entrances by name.

Data shape: doors are trigger rows in the map data with a target room and a target entrance. A trigger row with a
target room that does not exist is a build failure.

The rule: **a door asks, one module moves the player, and the same transition cannot be requested twice.**

---

## 6. Save layout

Derived from dossier 6. Spec: `specs/11-save.md`.

Pattern adopted: a versioned payload plus a small summary, written backup first, gated on no operation being live,
and verified before the summary claims the slot exists.

Our names: `pp_save` with `write(slot)`, `read(slot)`, `summary(slot)`, `exists(slot)`. Operation gate value
`op_id`, negative when idle. `BACKUP_SLOT` is a named constant.

Data shape: the payload is one JSON object with `version`, `story`, `route`, `party`, `money`, `room`, `entrance`,
`audio`, `started_at`. The summary is JSON with only what a slot list needs: name, progress, the route counters,
play time, the room name and the version. Input bindings are saved globally once, not per slot.

The rule: **backup first, gate on no live operation, verify the payload length, and only then let the summary
claim the slot.**

Hard-won detail, keep it: an async operation id is valid at zero, so idle is negative. Deleting a buffer that an
invalid async load still holds is what crashed our first frame.

---

## 7. Text, dialogue and the typewriter

Derived from dossier 7. Spec: `specs/05-dialogue.md`.

Pattern adopted: one writer renders every message in the game. It is advanced by a per-character tick. It carries
the spoken-line marker as writer state rather than as part of the prose. The portrait is a sibling of the text,
not a property of it. Typing sound is paced by its own timer, not by the character tick.

Our names: `pp_text` module with `begin(message)`, `tick()`, `is_waiting()`, `dismiss()`, `draw()`. The spoken
marker is `marker`. The portrait is a separate draw by `pp_portrait`.

Our codes, which are ours and are validated by the checker, and which are braces rather than punctuation so that a
code can never be confused with prose:

- `{pause:N}` holds the reveal for N steps with no visible character
- `{speed:N}` changes the reveal rate from that point on
- punctuation carries its own automatic pauses, owned by the writer and not written by the author: a stop or a
  question mark holds for `PP_TEXT_PAUSE_STOP` steps, a comma holds for `PP_TEXT_PAUSE_COMMA`

An unknown brace code is reported rather than ignored, so a typo in content is visible.

Data shape: a dialogue file is rows with `id`, `speaker`, `portrait`, `text` and an optional `next`. A row whose
speaker or portrait does not exist is a build failure. Text width is computed from our own font metrics at our
own resolution, never a hard-coded character count.

The rule: **one writer for the whole game, our codes with our delays, the spoken marker is writer state, and not
one line of their prose ever enters the project.**

---

## 8. Menus

Derived from dossier 8. Spec: `specs/01-state-machine.md`, and every screen spec that shows a list.

Pattern adopted: one menu renderer for the whole game, including the battle command menu. Rows are structs in an
array, not a flat tripled list, because a struct can be validated. Recursion over a selection array indexed by
depth, which is the trick that makes nesting cost one integer per level.

Our names: `pp_menu` with `define(rows)`, `move(axis)`, `confirm()`, `back()`, `draw()`, and a `selection` array
indexed by depth. Row kinds: `action`, `group`, `value`, `disabled`.

Data shape: a row is a struct with `label`, `kind`, an optional `rows` for a group, an optional `action` name, and
an optional `enabled` predicate. A row naming an action that does not exist fails a unit test.

The rule: **one menu renderer, rows are validated structs, and the cursor is data rather than control flow.**

---

## 9. Audio

Derived from dossier 9. Spec: `specs/12-audio.md`.

Pattern adopted: every sound requested by name through one module. Music on a priority above effects. Volume
scaled once at the entry point from the saved user setting. Pitch and gain reuse before committing to a second
rendered track. Anything streamed is destroyed by the thing that owns it. Fade lengths authored in frames and
converted once.

Our names: `pp_audio` with `pp_audio_load_manifest()`, `pp_audio_play(cue)`, `pp_audio_play_theme(state)`,
`pp_audio_duck_db(db)`, `pp_audio_unduck()`, `pp_audio_blip_cue(speaker)`. A cue resolves through the manifest, so
no call site names a file.

Data shape: `data/audio.json` binds a name to a file and a kind (`effect` or `music`) plus a default gain. The
build generates the binding so a name that does not exist is a check failure, not silence.

The rule: **sounds are named, music outranks effects, volume scales once at the entry point, and streamed audio
dies with its owner.**

Frame to millisecond conversion is one function, not a division at each call site.

---

## 10. Cutscenes

Derived from dossier 10. Spec: `specs/06-cutscene-runner.md`.

Pattern adopted: a scene is a validated command list interpreted by one runner. The runner holds a cursor and a
wait value. Waiting for dialogue is a first class command. Branching reads one named story value. Actors are staged
by marker rather than pre-placed.

Our names: `pp_scene` runner with `start(id)`, `step()`, `is_done()`. Commands, as implemented and checked by name:
`say`, `move`, `face`, `wait`, `fade`, `music`, `sfx`, `camera`, `shake`, `spawn`, `destroy`, `battle`, `setflag`,
`branch`, `end`.

Data shape: a scene file is an array of command objects, each with a `cmd` and its own fields. The checker
verifies the command name, every speaker, every sprite and every flag named by a branch or a set.

The rule: **a scene is a validated command list, one runner interprets it, waiting for dialogue is a command, and
no scene is ever an object.**

If a scene seems to need bespoke logic, the answer is a new command, and that is a deliberate cost. It is the
price of the story being editable.

---

## 11. Data pipeline

Derived from dossier 11. Spec: every spec, plus `schemas/`.

Pattern adopted: every content file has a schema, every reference resolves at check time, and a missing or
malformed file stops the build. Load-use-delete buffer discipline with no handle surviving a call. Per-language
flat maps so translation is adding a file.

Our names: `data/` for content, `schemas/` for shape, `tools/check_data.py` as the enforcer. A load is
`pp_data.load(name)` and a missing name raises, never returns nothing.

Data shape: JSON per domain, one row per thing, ids that are stable and meaningful, and no generated keys derived
from source locations because our content is not transcribed from anyone's code.

The rule: **everything a designer changes is a validated row, every reference resolves before the build, and a
missing file is an error rather than a silence.**

---

## 12. Project organisation

Derived from dossier 12. Specs: not a player-facing subsystem; this governs the repository.

Pattern adopted: the resource list is generated and verified in both directions, event bodies are hand-written and
never overwritten by the generator, and the surrounding layer of specs, schemas, checks, tests and provenance is
what makes the tree trustworthy.

Our names: `game/` for the GameMaker project, `tools/` for generators and checkers, `tests/` for pytest,
`specs/` for intent, `data/` for content, `schemas/` for shape, `knowledge/` for format notes and provenance.

The rule: **every resource is a listed text resource, the project file is generated and checked both ways, and
the review layer is not optional.**

---

## 13. Derivation map

Every card cites one of these. This table is the index that makes an orphan card impossible.

| Section | Subsystem | Owns these specs |
| --- | --- | --- |
| 0 | laws | all |
| 1 | battle state machine | 07-battle-director |
| 2 | morality and route | 10-route-ledger |
| 3 | bullet patterns | 08-dodge-arena, 09-bullet-pattern-recipes |
| 4 | layout and turn flow | 07-battle-director, 13-8bit-look |
| 5 | rooms and doors | 01-state-machine, 04-overworld-rails-and-triggers |
| 6 | save | 11-save |
| 7 | text | 05-dialogue |
| 8 | menus | 01-state-machine, 14-title-screen-drive |
| 9 | audio | 12-audio |
| 10 | cutscenes | 06-cutscene-runner |
| 11 | data pipeline | all, plus schemas |
| 12 | project organisation | repository |

Specs with no section yet: 02-input, 03-camera-and-scaling, 15-env-tiles-ship, 16-talk-command. Their section is
law 7 for input, law 8 for camera presentation, section 12 for tiles as resources, and section 1 for the talk
command as a battle command. If any of them grows beyond that, extend this file first.

---

## 14. What is explicitly not ours to take

Recorded here so no future worker has to rediscover it:

- no code text from any decompiled project, including a reworded copy with renamed variables
- no sprite, tileset, font, sound, music or data table of theirs
- no character name, dialogue line, item name or story text of theirs
- no module whose structure traces one to one onto one of their objects

What we do take: architecture, state machine shapes, data layout, event flow, timing relationships and system
design. Those are ideas. Ideas are not protected. Expression is. So the shape comes here, in our words, and the
words and the numbers are ours.
