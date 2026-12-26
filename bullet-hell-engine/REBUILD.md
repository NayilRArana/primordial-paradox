=== REBUILD: THE WHOLE PROJECT IN WORDS ===

# How to rebuild this project from words

Every change made in this folder is written down here, in enough detail that the folder could be made again from this
text, the game it belongs to (Primordial Paradox, a GameMaker RPG) and nothing else. Part 1 says what there is. Part 2 is
the history, one entry for each commit. `tests/test_rebuild.py`, the commit hook and `share.py` all refuse a change that is
not written down here, and `share.py` copies this whole file into the top of `engine-update.py`.

A rebuild is right when it gives these state hashes at the end of the four recordings in `golden/`:

| Recording | Pattern | Seed | Inputs | Last hash |
| --- | --- | --- | --- | --- |
| `aimed_clean` | `m1_aimed` | 8 | wandering | `55c122b3c18a5332` |
| `aimed_still` | `m1_aimed` | 1 | standing still | `5a21f1a6eebfd45d` |
| `spread_clean` | `m1_spread` | 1 | wandering | `8797380ef51012ec` |
| `spread_still` | `m1_spread` | 1 | standing still | `a912466f6cbb6bde` |

## Part 1: what there is

### 1.1 Rules everything follows

- Whole numbers only in the simulation. Positions are 1/256 px, velocities 1/65536 px per tick, speeds and accelerations
  1/4194304 px (2^22), angles 1/65536 degree, cosines 1/16777216 (2^24). No value may reach 2^53, so GML doubles are exact.
- Angles are read off the screen: 0 right, 90 down, clockwise positive.
- `round_div(n, d)` rounds to nearest, halves away from zero: `(2n+d) // (2d)` for n >= 0 and the negated mirror below 0.
- Python `a // b` is GML `floor(a / b)`, never `div`.
- The pattern and the player's inputs decide everything. The clock, the drawing and the platform decide nothing.
- Work happens only in this folder. The game beside it is reference and is never written.

### 1.2 `bhe/fixed.py`: the maths

- `length(dx, dy)` = isqrt((dx² + dy²) * 65536), which is the length times 256.
- `cos_sin(a)`: reduce to 0..360, split into quarters, use 90-a above 45, then a Taylor series with k = 2, 4, 6, 8:
  x = round_div(a * 52707179, 180 * 65536), xx = round_div(x * x, 2^24); tc = -round_div(tc * xx, 2^24 * k * (k-1)),
  ts = -round_div(ts * xx, 2^24 * k * (k+1)); add each to c (from 2^24) and s (from x).
- `rotate(x, y, a)` turns a direction clockwise with those, dividing by 2^24 with `round_div`. An angle of 0 changes nothing.
- Random numbers are the game's: state = (state * 1664525 + 1013904223) mod 2^32. A range is lo + floor(width * state / 2^32),
  worked out in two 16 bit halves so it stays exact in GML. The seed is taken mod 2^32.

### 1.3 `bhe/recipe.py`: patterns

Reads the game's format (`data/patterns/all.json`: format 1, kind patterns) with decimals as exact fractions. A number
becomes an engine unit with floor(value * unit + 1/2). Every field is range checked, and an unknown, missing or bad one is
refused with its full path. Ranges are the game's schema: speed 0..4, accel -0.05..0.05, curve -6..6, life 4..900, size 8, 16
or 32, count 1..24, delay 0..12, jitter 0..180, wobble amp 0..8 and period 10..120, spread 0..360; `max_concurrent` 1..24.

`compile_pattern(data, band, speed_mult)` drops frames whose `min_band` is above the band, multiplies every speed and caps it
at 4, and makes one event per member: at + member * delay; fan = round_div((2m - (count-1)) * spread, 2(count-1)); angle plus
fan; origin; jitter; speed; accel; curve; wobble and its turn per tick (360 / period degrees, 0 without wobble); size; life;
warn; program. Events are sorted by time, then member, then file order. The fingerprint is SHA-1 over the compiled numbers,
so renaming or resizing art does not change it.

Three fields are this engine's own. `warn` (0..90): ticks at the start of a life when a hazard cannot hit. `moves`: 1 to 12
steps, each with `after` (ticks since the last step, or "edge") and any of aim, turn, speed, accel, curve, burst. A burst has
count 1..12, spread, speed, life, size, and optionally aim or angle, accel, curve, keep, sprite. `MOVES.md` is the guide.
`fade`: solid and faint, 12..240 ticks each, and optionally from, 0 to solid + faint - 1, by default 0. It compiles to [solid, faint, from]
and is not scaled by the speed multiplier. An event's values gain that list at their end only when there is one, so older patterns keep
their fingerprints.

A pattern may have an `actor`: at, face, pose, poses (each with hand, from the feet when facing right, and frames), length of the
weapon, acts (1 to 120), and for drawing only sprite, foot and weapon ("trident", the default, or "boathook"). Poses are numbered in alphabetical order. An act has `after` and any
of pose, face, to (x -100..356, y -100..340, or "player") with over 1..180 and arc 0..160, aim or angle, turn -360..360, reach 0..320,
strike 1..180, live, body (true while touching the enemy itself hurts), fire (a burst) with from tip or hand, shake. A coordinate of
"player" or "here" compiles to 2^30 or 2^29, which the arena resolves when the act is taken. `strike` is divided by the speed multiplier, nearest, at least 1. The
fingerprint gains the actor's numbers only when there is one, and an act's body only when it says one, so older patterns keep theirs.

A pattern may have a `mode`: "free" (0, the default), "guard" (1) or "lines" (2). With lines it may have `lines`, three heights from
74 to 166, top first, by default 95, 120 and 145. The fingerprint gains [mode, lines or None] only when the mode is not free.

A pattern may have `shifts`, 1 to 6 of {at, mode, lines}: from that tick of its clock it is played another way. The first is at 60 or later, the next at
least 90 after, and each has to change the mode. The fingerprint gains their [at, mode, lines or None] before the mode.

Two fields decide only what is drawn, and are checked because they decide what is fair. `unseen` of a frame, {seen, hidden}: it is drawn for `seen` ticks (8 or
more), then not for `hidden` (45 or fewer), over and over; no step of its moves may come while it is hidden, or wait for the edge. `unseen` of an act, true or
false: from then on the enemy is not, or is, drawn. An actor may name a sheet `vanish` and a weapon trident, boathook or bident.

### 1.4 `bhe/arena.py`: one dodge

The box is 160 by 100 px centred on (128, 120) in a 256 by 240 frame. The player is 8 px, starts centred every time, moves 2
px a tick (131072 units; 92682 on a diagonal, so all eight directions are equally fast) times an optional rate in 1/65536.
Movers start with a remainder of 128, so positions are the nearest unit, and carry the remainder between ticks. At a wall the
position is the wall and the remainder 128 again (at the left and top walls only when it would have gone past).

One tick, in this order:

1. Count the tick. During the first 12 (the warning) stop here: no input, no spawns.
2. Start the player's power if its key went down. Then move the player, or turn the shield, or hop (all below).
3. Spawn every event whose time has come. The pattern's clock starts after the warning. When it passes the pattern's length
   and every event is out, spawning is over.
4. Move every hazard, drop the ones that are done, then add the pieces of any burst. Pieces first move next tick. Then the
   enemy acts, if the pattern has one. In slowed time steps 3 and 4 are skipped on every other tick.
   Then a tide washes away what it touches, and then the shield stops what it faces.
5. Test for a hit, unless the player is still safe from the last one. A hit counts, and gives 30 ticks of safety, of which
   this tick uses the first. In guard a bullet touching the heart is then removed. Last, count the power down or its charge up.
6. End at tick 900 (capped), or when spawning is over, no hazard is left and the enemy has nothing more to do. Cleared means no hits and not capped.

Spawning: find the origin (a point; the centre; top, bottom, left or right, which draw one random number along the edge
and stand one size outside; or a corner, which draws 0..3). If the hazard's centre is within 24 px of the player's, push it
out along the line between them to 24 px, rounding away from the player; straight up when they coincide. Then the direction: for
an aimed pattern from the hazard's centre to the player's, turned by its fan; otherwise its angle. Jitter draws one more
random number and turns it the other way, because GameMaker's directions run anticlockwise.

Moving one hazard: first its to-do list (below). If it has accel or curve, speed = max(0, speed + accel), the turn so far
grows by curve, and the heading is the starting direction rotated by that turn. Velocity = speed * heading / 2^30. Move, age by
one. It goes when its age reaches its life, or after more than 12 ticks fully outside the box.

Its to-do list: take each step that is due, in order. "edge" is due when its centre is outside the box after having been
inside; the centre is put back on the edge. Then aim and turn set a new starting direction, speed, accel and curve are
replaced where given, and a burst makes its pieces around the heading, the player or an angle. Without `keep` the hazard ends.

Hits: both boxes are inset 2 px a side. Hit when the centres are closer than (size/2 - 2) + 2 px on both axes, strictly.
Wobble shifts where a hazard is drawn and hits, sideways to its heading, by amp * sin(age * 360 / period degrees). A hazard no
older than its warn cannot hit. Nor can one with a fade while (age + from) mod (solid + faint) is solid or more. Pieces of a burst never fade.

The enemy, one tick: take every act whose `after` has passed since the last one was taken, in order; count its clock; then one tick
of its walk and one of its strike. An act sets pose and face first. `to` walks from here to there: position = from + round_div((to -
from) * went, over), and the height loses round_div(4 * arc * went * (over - went), over * over). "player" is the coordinate that brings
the fist, in the new pose and facing, to the player's centre. aim and angle set the weapon's direction and clear its turn. turn and
reach start a strike from the present turn and reach to the new ones, in a straight line over `strike` ticks. Then live, then fire.

The weapon starts upright with its middle in the fist (reach is half its length). It is a row of squares 4 px apart from its head,
`reach` from the fist, back towards its butt, `length` behind, where there is none. A square of the first 14 px touches the player within 7 px on both axes, the
rest within 3. It hits only while live, and counts like a hazard. The body hits only while an act has set `body`: within 9 + 2 px each
side of the feet, and from 2 px under them to 44 + 2 px above. "here" is the coordinate the enemy is already at.

Powers. `Arena(pattern, seed, power)` takes "flash", "tide", "helm" or "slow" (kinds 1 to 4), or none. The key is bit 16 of the mask. It
starts as held, since the key that chose FIGHT may still be down. A power starts charged, at 180, needs all 180, and drops to 0 on use; once
its own ticks are over it gets back 4 a tick (flash), 3 (tide) or 2 (helm, slow), so it is back in 45, 60, 90 and 90 ticks. What each does depends on how the fight is played:

- flash, Zander. Free: while the key is held it is only aimed and the player walks on; when it is let go, charged, it goes. 16 ticks in which
  nothing hits; in the first 4 it travels 10 px a tick (463410 units on each axis of a diagonal) in the direction held, or else the last one
  pressed (right at first). Let go too early it costs nothing. `flash_target()` gives where it would land with the keys of the last tick: the
  same four moves and walls. Lines: the same, but while it is held up and down choose one of the three lines, from the player's own, in place of
  hopping; it goes to that line, 5 ticks as a hop, and 40 px along if left or right is held or if the line is the same. Guard: when the key goes
  down, a parry: for 14 ticks the shield is on every side and nothing hits, and if it stops a shot the charge is full again.
- tide, Percy. Free: 40 ticks. Starts at 3.5 px a tick (229376) in the direction held, or at rest. Each tick a direction is held the velocity
  moves a tenth of the way (round_div by 10) to 2.75 px a tick (180224; a diagonal is scaled) that way; with none it keeps going. Nothing hits.
  Every bullet past its warn whose hit box comes within 14 px of the player's centre is destroyed. Guard: 180 ticks with a second shield on
  the far side. Lines: 40 ticks of a wave that starts where the player is, on their line, and reaches 14 px and 4 px more each tick both ways;
  bullets within 8 px of the line's height and that far along are destroyed. The player can hop off and can be hit.
- helm, Hadrian, 75 ticks: nothing hits. In guard the shield is gone, and there and on lines a shot that touches the heart vanishes and gives
  back 40 of the charge.
- slow, Konrad, 120 ticks: everything but the player moves every other tick: a tick is left out when the count before it is odd. In guard
  each shot stopped adds 16 ticks, up to 120.
- flash, Zander, 10 ticks: needs a direction. For the first 4 the player goes 10 px a tick that way (463410 units on each axis of a
  diagonal). Nothing hits for all 10. In guard it needs no direction, lasts 20, and the shield is on every side. On lines it goes along the
  line, or with up or down hops to the far line.
- tide, Percy, 40 ticks: starts at 3.5 px a tick (229376) in the direction held, or at rest. Each tick a direction is held the velocity
  moves a tenth of the way (round_div by 10) to 2.75 px a tick (180224) that way; with none it keeps going. Every bullet that is not harmless (past its warn, not faint) whose
  hit box comes within 14 px of the player's centre is destroyed. In guard the shield is on every side. On lines it drifts along the line.
- helm, Hadrian, 75 ticks: nothing hits and nothing else changes.
- slow, Konrad, 120 ticks: everything but the player moves every other tick.

Guard. The player stays at the centre. The shield faces 0 up, 1 right, 2 down or 3 left and turns to the direction key that went down last, or
to the only one held; two that go down together do nothing. A bullet that is not harmless is stopped when its centre is closer than 15 + size/2 - 2 px on
the larger axis and the shield is on its side: left or right when |dx| > |dy|, otherwise above or below. The enemy's weapon cannot hit
while the fist is on the shield's side.

Shifts. When the pattern's clock reaches one, before it spawns, the mode and lines become the shift's, the shield faces up and a hop ends. A power at
work stops and is fully charged again; an aimed flash is let go of. Into guard or lines the heart then glides for 16 ticks, evenly, from where it was to the
centre or, straight up or down, to the nearest line (the upper of two as near): nothing can hit it on the way, and it cannot be steered. Into free it is
simply let go. `mode`, `lines`, `shift`, `glide`, `from_x` and `from_y` are the arena's own.

Lines. The player starts on the middle one. Left and right move along it. Up or down going down hops one line in 5 ticks, evenly, and
another hop has to wait for this one to end.

State hash: the first 16 hex digits of SHA-1 over little endian integers: the random state as u32, then as s32 tick, warning
left, x, y, rx, ry, safety, hits, clock, cursor, spawning over, ended, cleared, capped, number of hazards; then for each hazard x, y,
rx, ry, vx, vy, ux, uy, dx, dy, turn, curve, speed, accel, wobble, wobble turn, size in px, life, age, ticks outside, warn, program,
next step, mark, inside, and solid, faint, from when it has a fade; and with an enemy, after all hazards, x, y, pose, face (right is 1), next act, mark, clock, x0, y0, x1, y1, arc,
over, went, ux, uy, turn, turn0, turn1, reach, reach0, reach1, strike, struck, live.
next step, mark, inside; and with an enemy, after all hazards, x, y, pose, face (right is 1), next act, mark, clock, x0, y0, x1, y1, arc,
over, went, ux, uy, turn, turn0, turn1, reach, reach0, reach1, strike, struck, live, body. In guard and on lines, then: mode, facing, line,
hop ticks left, height it began at, direction keys of the tick before, number stopped; also in a pattern with shifts, and there followed by next shift,
glide ticks left, x and y it began at. With a power, then: kind, charge, ticks left, key
held, vx, vy, aiming, last direction, chosen line.

### 1.5 Recording, bots, window, command line, cost

- `bhe/replay.py`: a recording is JSON, format 3, with pattern, band, speed_mult, fingerprint, seed, inputs as [mask, ticks] or
  [mask, ticks, rate] runs, the result, and one hash a tick. Mask bits: 1 left, 2 right, 4 up, 8 down; opposites cancel. Playing
  one back compares every tick and names the first that differs. A changed pattern is refused by its fingerprint; an empty
  fingerprint means a running game wrote it. Numbers may arrive as 12.0. `power` names the power when there was one; mask bit 16 is its key.
- `bhe/bots.py`: still, wander (a new direction every 8 ticks from its own random stream, seed xor 0x5EED), slowed, and scripts
  such as "N12 R30 DL15"; a Z in front of a direction, or alone, is the power key. With a power, wander presses it for 2 ticks of every 37.
- `bhe/window.py`: a tkinter window, three times size, to play or watch. It only draws and never decides.
- `bhe/__main__.py`: list, play, watch, record, replay, prove, logs, vectors, bench. `bhe/bench.py` times a tick.
- `bhe/__init__.py` only names the package.

### 1.6 Proof that attacks can be dodged

- `bhe/attacks.py` works out every (pattern, band, speed) the game can play: enemies' patterns, phase rows, TALK answers'
  pools, mercy bands, and police heat, where each heat over an officer's tier adds one band (at most 2) and 5 percent speed, all
  capped at 1.3.
- `bhe/dodge.py` searches depth first on the real arena: nine directions, each held 12 ticks, hit boxes at least 4 px apart,
  furthest from danger first, never visiting the same tick, 2 px cell and shield side twice (on lines, also the same held keys, because a
  held key does not hop). In guard and on lines only the four directions and none are tried. No plan ever uses a power. In guard there is
  no distance to keep, so a shot or a weapon counts as a hit when the shield was turned less than 6 ticks before it stopped it (READY).
- `bhe/prove.py` keeps `proofs/dodges.json`. Without random spawns one clean plan is a proof, and a half speed plan is kept too.
  It falls back to weaker standards in a fixed order and records which one held. New patterns in `patterns/m2.json` are proven at
  bands 0, 1 and 2 with speeds 1, 1.15 and 1.3. It also covers what the enemies of `patterns/fights.json` can play with their new lists and with
  those `before`, so the list is the same in a game that has the engine; this folder's patterns win over the game's copy.
  A stored plan that no longer holds, although its pattern is the same, or that turns faster than it says, is searched again;
  books for random attacks are tried on 50 seeds for that.
- `bhe/all_seeds.py` with `bhe/all_seeds.c`: for straight flying, unaimed, random patterns, a book of plans such that every one
  of 2^32 seeds has a clean one. The C program repeats the arithmetic; a table over 160 places by 96 angles, with the margin
  widened by all a cell can differ, settles most seeds, and the rest are played out. Plans are learned from failing seeds, 24
  candidates at a time, keeping the one that saves the most.

### 1.7 The GML side, `gamemaker/`

- `scripts/pp_bhe/pp_bhe.gml`: 1.2 to 1.4 again, function for function, as `pp_bhe_*`.
- `scripts/pp_bhe_check/pp_bhe_check.gml`, `objects/obj_bhe_check/`, `rooms/`, `options/` and `BulletEngineCheck.yyp`: a small
  GameMaker project that plays `datafiles/bhe_vectors.json` (written by `python -m bhe vectors` from `patterns/m1.json` and
  `patterns/check.json`: 6 runs of each of the 12 recipes and one more with each power, 120 in all) and prints "BHE RESULT: PASS" or the first wrong step, then lets you play. BHE_AUTOCLOSE=1 closes it.
- `wire/pp_bhe_wire.gml`: stands in for the game's `pp_arena_new`, `pp_arena_step` and `pp_arena_draw`. It runs the engine beside the
  arena struct and copies the result back, so the game draws and fights as before. A stick held between the eight directions
  hands the phase to the shipped code, except for patterns with warn or moves, where it snaps to the nearest. It draws the
  telegraphs (a closing box before something appears, a dotted line before a waiting bullet flies, an opening box before a
  burst) and turns sheets named `_dir`. It also stands in for `pp_battle_draw_enemy_big`, so that an enemy that is an actor is
  drawn beside the box and nowhere else: the pose, the weapon out of 2 px squares at any angle, and the lane or sweep of its next
  strike, found by looking down its acts to the one that makes the weapon live; and a shadow that grows on the floor under an enemy about
  to come down on the player. It gives the power on the first step, by whose dodge it is: hero or zander flash, percy tide, hadrian helm,
  konrad slow; `global.pp_bhe_power` overrides it. The key is the game's "confirm". With a power, a stick between two directions goes to the
  nearest and stays on the engine. Keys held during the warning are passed on; in guard and on lines two opposite keys are too. Order of drawing: the game's field and box, the three lines
  (the player's bright, dark edges), the enemy, bullets, warnings, the shield and the effects, the attack's name again if the enemy may cover
  it, and the heart last, in front of everything. The effects: the shield (brighter for 6 steps after it stops something), the sparks
  with a trail of hearts where the flash has been, the water, the wave along a line, the clock, the ghost heart while invisible. While a flash
  is aimed `spr_pp_fx_aim` stands exactly where it would land: white and running when charged, grey when not. A ring of eight dots opens from the
  heart when the power is charged again. It also stands in for `pp_battle_draw_band_frame`, the empty command window under the box, and writes
  in it during a dodge: "Z: " and the power's name in this way of fighting, at the right READY, LET GO!, NOT YET, ACTIVE or WAIT, a bar 224 px
  wide that fills while it charges and empties while it works, and two lines that say what to do (`pp_bhe_wire_words`). For 45 steps before a shift its name stands over the box, SHIELD!, RAILS! or BREAK FREE!,
  with the plates, the dashed lines or four arrows blinking where they will be and dots from the heart to its new place. What is unseen is left out of
  `arena.hazards`; for 6 steps of every 12 a `spr_pp_fx_glint` shows where it is, and so for an unseen enemy's feet for 9 of every 16. His weapon shows
  while it can hit, and his lane as always. For 45 steps before a shift its name stands over the box, SHIELD!, RAILS! or BREAK FREE!, with the plates, the dashed
  lines or four arrows blinking where they will be, and dots from the heart to its new place. What is unseen is left out of `arena.hazards`; for 6 steps of
  every 12 a `spr_pp_fx_glint` shows where it is, and for 9 of every 16 where an unseen enemy's feet are. His weapon shows while it can hit, his lane as
  always. A flash or a parry
  plays `pp_audio_sfx("sfx", "sfx_pp_flash_step")`. With PP_BHE_LOG=1 it writes each dodge as `bhe_dodge_N.json` for `python -m bhe logs`.
- `fix_game.py` makes three repairs, each an exact replacement that must match once. Talk: `pp_battle_act_apply` gives the fight
  `variable_clone(_r.pattern_pool)`, because an hp phase adds to that list and Morgan's grew in the data with every fight. Aim: `pp_recipe_event` gains
  `fan: (_frame.count > 1) ? (_member / (_frame.count - 1) - 0.5) * _frame.spread : 0`, and `pp_recipe_spawn` aims with
  `point_direction(_pt.x + _ev.size * 0.5, _pt.y + _ev.size * 0.5, _m.x, _m.y) - _ev.fan`; `tools/check_data.py` and
  `tools/sim_attack_fairness.py` change the same way and push a spawn out before aiming. Wobble: in `pp_arena_hazard_pos`, `sin` becomes
  `dsin`, because the angle is in degrees.
- `install.py` makes those repairs, adds the two scripts and the art, renames the three arena functions,
  `pp_battle_draw_enemy_big` and `pp_battle_draw_band_frame` to `..._float`, and adds rows to `knowledge/PROVENANCE.md` and, as pending, to `knowledge/CLEANROOM-REVIEW.md`. `--remove` undoes all but the repairs and
- Fading in `pp_bhe_wire.gml`: a faint hazard is published with the sheet `<name>_faint` when the game has one, and for its last 14 faint steps
  (PP_BHE_WIRE_SOON) gets the same closing box as a warning. A pattern with a fade needs the engine, as one with moves does.
- The boathook there: a pole, a 10 px spike and a hook bent back 5 px to the side, every dot drawn while live and one in two to four
  when not; and from the fist to the butt, when it has left the hand, a chain of dots 5 px apart that never hits.
- `install.py` makes those repairs, adds the two scripts and the art, renames the three arena functions and
  `pp_battle_draw_enemy_big` to `..._float`, and adds rows to `knowledge/PROVENANCE.md` and, as pending, to `knowledge/CLEANROOM-REVIEW.md`. `--remove` undoes all but the repairs and
  the hearts of Percy, Hadrian and Konrad, which replace the game's own of the same name.
- `art/`: `spr_pp_bul_trident_dir`, eight 16 px frames made by `make_trident_dir.py` from the game's own trident: quarter turns
  of its first frame, and diagonals turned at 32 times the size and brought back by majority (at least 42 percent covered).
  `spr_pp_percy_edge`, five 64 by 80 frames made by `make_percy_edge.py` from the game's `percy_big`: both idle frames with the trident
  taken out, a crouch with ten rows of leg removed, a leap with the legs cut and spread, and a strike with the arm straight out from
  the shoulder, a gold cuff and the fist at (49..53, 20..25).
  `make_soul_powers.py` draws the rest from letter grids and circles, in the game's NES colours: `spr_pp_soul_percy` (dark blue with a
  bright rim and a white trident), `spr_pp_soul_hadrian` (purple, a helm), `spr_pp_soul_konrad` (gold, a scythe), four 8 px frames each: two idle, a
  pulse, a dark one; `spr_pp_soul_ghost`, a broken purple outline, two frames; `spr_pp_fx_sparks`, six 24 px frames of white and blue zigzags;
  `spr_pp_fx_aura`, four 32 px frames of four curling arms of water; `spr_pp_fx_clock`, eight 32 px frames of a gold ring with a hand an eighth
  further each; `spr_pp_fx_aim`, three 12 px frames, the outline two pixels round a heart in ten dashes, two frames half a dash apart and a grey one; `spr_pp_guard`, 32 px, a steel plate facing up, right, down, left, then the same four bright.
- `sound/make_flash_step.py` makes `sound/sfx_pp_flash_step.wav`: 0.32 s, mono, 44100 Hz, 16 bit, peak -3 dBFS, seed 2. A thump falling from
  190 to 45 Hz, noise through two band filters climbing from 500 to 7000 Hz in 75 ms, and crackles at 4200 Hz that thin out. The installer
  puts it in `assets/audio/sfx` and a line marked `# from the bullet engine` at the top of `SFX_CUES` in `tools/sync_art.py`.
- `game_data.py`, called by the installer: our ten patterns at the end of `data/patterns/all.json`, the `fights` of `patterns/fights.json` in the enemy
  rows, which must hold exactly its `before`, no `attack_names` for them, an `engine_pattern` definition in the schema for patterns with our
  fields, four edits in `tools/check_data.py`, and a copy of `fixed.py`, `recipe.py`, `arena.py` and `bhe/checks.py` in `tools/bhe`, which compile
  each and play it at three speeds. It writes a file only if it can write it back byte for byte, and `--remove` restores them. A root without `data/`
  skips this. `bhe/checks.py` has `needs_engine` and `problems`.
- `__init__.py` makes the Python files importable.

### 1.8 The game in a browser, `web/`

- `web/gml.py` compiles the GML this game uses to JavaScript with a real tokenizer and parser. Comparisons go through helpers
  that treat numbers within 0.00001 as equal, truth is above 0.5, `div` truncates, bitwise operators bind tighter than comparisons,
  macros and enums are resolved, and a name that is neither local, script, enum nor instance variable becomes a built-in, `$.name`.
- `web/page/runtime.js` supplies those built-ins on a 768 by 720 canvas: files in memory, buffers, SHA-1, drawing with lines one
  screen pixel wide, keys, rooms and objects. Sounds made from buffers play through WebAudio from the first key or click on, with gain,
  pause, stop and a mute box on the page; music stays silent, and without an AudioContext so does everything.
- `web/build.py` copies the game into `out/work`, puts back words an upload scrubber misspelled (def4ult, k3y, s33d and so on), adds
  our art and patterns, gives the enemies of `patterns/fights.json` their new lists and drops those enemies' attack_names so that each
  pattern shows its own name, runs the game's own sync tools, installs the engine, compiles, and writes `out/web/game.html`. `prepare_game()` does all
  of it but the compiling, for `fights/prepare.py` too: copy and repair, fix faults, install, add the m1 patterns, mirror.
- `web/page/page.html` and `web/page/main.js`: choose fight, pattern, intensity, hero (the power) and engine, or name them in the address as
  `?fight=percy&pattern=m2_percy_boards&band=1&power=tide`; repeat the dodge; autopilot from the
  proofs; hit boxes; save a recording. "Game as it was" swaps in the two faulty functions. `web/__main__.py` runs the build and
  `web/__init__.py` names the package.

### 1.9 Patterns

- `patterns/m1.json`: `m1_aimed` (five aimed groups from corners and the top) and `m1_spread` (four fans of 3, 4, 3 and 4).
- `patterns/check.json`: recipes that use every origin, every motion, every move and every way to fade, fixed and aimed. For tests only.
- `patterns/check.json`: recipes that use every origin, every motion and every move, fixed and aimed. For tests only.
- `patterns/fights.json`: which patterns the enemies of the three finished fights use. percy: edges, above, boards and hanging tridents;
  police_riot: drill and kettle; rope_knot: haul and rain.
- `patterns/m3.json`, made by `patterns/make_m3.py`: `m3_all_three` ("All At Once", 740 ticks), which goes free, shield at 150, rails at 390, free at 620.
- `patterns/hadrian.json`, made by `patterns/make_hadrian.py`, Hadrian's attacks made by hand. Everything of his comes in twos with room between. `m3_hadrian_packets`
  ("Packet Loss"): combs with a tooth every 28 px cross the box from each side in turn, the open places moving by half; from the third on they go out of
  sight on the way in; the last two cross. `m3_hadrian_helm` ("The Helm", an actor with `spr_pp_hadrian_edge` and a bident of 76 px): he puts the helm on and is gone,
  thrusts unseen from the left, the right, above and the left after lines of 52 to 42 ticks, is seen again and throws three pairs of shades. `m3_hadrian_witnesses`
  ("No Witnesses"): pairs of shades, 38 px apart, stand at the edge, show their line and cross at 1.9 out of sight.
- `patterns/m2.json`, the new attacks:
  - `m2_percy_edges` (Percy, "Broadside", 804 ticks). He leaps from his place at (75, 113) to the left edge (feet at x 20; 235 on the
    right), thrusts once with 48 ticks of warning, throws the trident across (reach 162 in 26 ticks, held 10, back in 26), leaps over
    and throws from the right with five drops off the far wall, leaps back, throws again, and ends on two quick thrusts.
  - `m2_percy_above` (Percy, "From Above", 705 ticks). He leaps out of sight; the trident comes down where the player is, three times,
    each sending a 16 px wave both ways along the floor; he lands on the left and sweeps 120 degrees down and back up, reach 76, throwing
    four drops each way; then down twice more, and he lands on the right.
  - `m2_percy_boards` (Percy, "All Aboard", 764 ticks). Four times he leaps out of sight, hangs over the player at y -30, stays over where they
    were for 52, 44, 40 and 38 ticks under a growing shadow, and comes down there in 9 ticks with his body dangerous. Landing throws eight
    drops round him from his middle (still in the drop pose, whose fist is over his feet), starting at 0.3 and gaining 0.035 a tick. After the first he swings the trident, reach 62, half a turn from below in 26 ticks after a 40 tick line; after
    the second, two half turns; after the fourth a whole turn in 40. He leaves and lands at the right edge.
  - `m2_riot_drill` (Riot Squad, "Crowd Control", guard, 822 ticks). 26 batons, one at a time: rrll 42 ticks apart at 1.8, tbtrbl 32 at 2.0,
    rlrltbtb 25 at 2.3, rtlbrtlb 21 at 2.5, with 16 ticks more between groups. Those from above and below go at 0.55 of it, because they
    have that much less far to come.
  - `m2_riot_kettle` (Riot Squad, "Kettled", guard, 640 ticks). Cuffs come in at 2.0, stop after 16 ticks (6 from above), run a quarter round the
    player in 32 ticks, look, wait 14 and come at 2.6, so the side they end on is the one to guard. From right, left, above and right at 10,
    120, 224 and 322, the last two with a baton. Then twice a slow 16 px thermos at 1.0 with two quick batons at 2.2 before it: thermos left
    at 450 with right at 428 and above at 465; thermos right at 560 with left at 538 and below at 575. At every intensity shots from
    different sides land at least 18 ticks apart.
  - `m2_knot_haul` (Pier Knot, "Heave, Ho", lines, 566 ticks). Hooks along one line, then along two, the free one changing every 34 ticks at
    2.4; then three 16 px luggage stop on a line, shake, and burst into two hooks, up and down, across the other lines.
  - `m2_knot_rain` (Pier Knot, "All Tangled Up", lines, 520 ticks). Knots fall across the lines in rows of five or six with one gap, while
    hooks run along one or two of the lines.
  - `m2_hanging_tridents` (Percy, "The Sea Takes Aim", 760 ticks). A trident appears with a 20 tick warning, looks at the player,
    shows its line for 42 ticks, dives at 3.2 and splashes into five drops from the floor. One at 10; three from 130, leaving 22
    ticks apart; a row of four falling straight, appearing at 278 on the left and at 344 on the right, after 62 ticks; four from the corners from 440; five from
    600 that leave out of order.
  - `m2_rum_shatter` (Morgan, "Last Orders", 500 ticks). Bottles lobbed on curves from both walls stop on the edge, break after 14
    ticks into six sparks; the last hangs at the top, shakes, and breaks into twelve.
  - `m2_turning_whirl` (Double Tide, "Undertow", 480 ticks). Rings of 7, 7, 7, 9 and 9 drops curl one way for 34 ticks, slow for 22,
    then curl back the other way for 60 and fly straight.

- `patterns/ferryman.json`, written by `patterns/make_ferryman.py`: the Last Ferryman's four. A wall is 7 bullets of 16 px from the left or
  right (tops at y 67, 82 ... 157) or 11 from above or below (lefts at x 45, 60 ... 195), starting just outside the box. Written
  at / side / speed / solid, faint, from:
  - `m2_ferry_lights` ("Marsh Lights", 740 ticks). Three 8 px lights from the left at 1.5 (26, 26), then walls of lamps: 100 left 1.1 (36, 46, 32);
    246 right 1.2 (the same); four lights from the right from 384 at 1.8 (26, 22); 452 top 0.9 (36, 46, 42); 596 left and right together
    at 1.0 (40, 40, 20), solid when they meet.
  - `m2_ferry_fares` ("Exact Change", 690 ticks). Rows of coins, neighbouring pairs half a turn apart: four from above from 10, 70 ticks apart,
    at 1.0 (32, 28); three coins at (64, 80), (176, 80) and (120, 74) from 330, 24 apart, that warn 20, look after 30, show their line for 42 and go
    at 3; three rows from below from 470, 66 apart, at 1.1.
  - `m2_ferry_step` ("Mind the Step", actor, 744 ticks). He drifts faint to a wall (feet at x 16 or 240, y 150), turns solid with his fist level with the
    player, waits 44 ticks and throws the boathook across: reach 176 in 12, held 8. Left, right; then from the left a sweep from 300 degrees
    through 120 in 34 ticks, reach 100, after a 48 tick warning, and five lights at 1.6 from his hand; the same from the right; one more
    throw with 40 ticks of warning; and home. The boathook is 100 long and stops being live the moment it starts back.
  - `m2_ferry_crossing` ("The Last Crossing", 760 ticks). Twelve lamps light round the box like the hours, 8 ticks apart from 10, warn 20. Number i looks
    after 72 + 12i ticks, shows its line for 42 and goes at 2.8. Then rows in pairs 33 apart, from above at 392 and below at 484, at 1.0
    (34, 32), and left and right walls together at 612 as in the first attack.

### 1.9b Enemies of our own, `enemies/`

- `enemies/__init__.py`: `read()` gives each file by enemy id; `add(root)` puts them into a copy of the game: rows into
  `data/enemies/all.json`, `encounters/all.json`, `dialogue/all.json` and `talk_cards.json` (replacing a row of the same id), the three parts of
  `talk_offline.json`, pictures into `game/sprites_src/bullets` when named `spr_pp_bul_` and `enemies` otherwise. `web/build.py` calls it
  after adding the patterns.
- `enemies/last_ferryman.json`: the Last Ferryman. 36 hp, attack 2 to 3, three patterns and the fourth from 70 percent hp, immune to fear, gives
  a salve and at times the Red Funnel ticket. Encounter `quay_ferryman`, on the quay at dusk, `unlock_exempt` so that no route
  has to count him. Charon, made redundant by the bridge of 1977 and still waiting. He warms to ferry, fare, ticket, home, rest; he
  hardens at bridge, closed, dead. Fear tiers k1 to k3 turn round: the more the player has killed, the happier he is, for the passengers.
- `enemies/make_ferryman_art.py` draws `enemies/art/` with Pillow in nine NES colours: `last_ferryman_big` (64 by 80, breathing twice and hit: conductor's
  cap, pale face with a light in each socket, white beard, teal oilskin ending in rags, ticket machine, hurricane lamp, boathook),
  `last_ferryman_haunt` (the same without the boathook: twice solid, twice faint, striking with the arm straight out), and the
  bullets `spr_pp_bul_corpse_lamp` (16 px, a lamp with a face), `spr_pp_bul_marsh_light` (8 px flame) and `spr_pp_bul_obol` (16 px, a boat and an
  owl), two frames each, with `spr_pp_bul_corpse_lamp_faint`, `spr_pp_bul_marsh_light_faint` and `spr_pp_bul_obol_faint`: every other
  pixel gone.
- `enemies/hadrian.json`: Hadrian. 44 hp, attack 3 to 5, the mercy bands of Percy, `m3_hadrian_packets` and `m3_hadrian_helm`, and `m3_hadrian_witnesses` from 70 percent.
  Encounter `hadrian_hall`, in the ship's corridor until a server hall is drawn. He warms to family and rest, and hardens at his father, money and titles.
- `enemies/make_hadrian_art.py` draws Hadrian with Pillow, in colours checked against `data/nes_palette.json`. Heads, hands, shoes, helms and bullets are
  letter grids. The suit is tapered tubes through shoulder, elbow, wrist, hip, knee and ankle, drawn 8 times larger and brought down by majority: black,
  navy towards the light, violet on the edge, because black cloth vanishes on black. `hadrian_big` (64 by 80: two breaths, hit; bident in hand, helm under the
  arm). `spr_pp_hadrian_edge` (no bident: stand twice, ready, leap, strike, cast with the helm on; its json holds `foot` and each pose's `hand`).
  `spr_pp_hadrian_vanish` (three frames by a 4 by 4 ordered pattern, fewer pixels and colder each time). `spr_pp_bul_bident_dir` (16 px, eight frames
  clockwise from right), `spr_pp_bul_packet` and `spr_pp_bul_cable` (8 px), `spr_pp_bul_shade` (16 px), `spr_pp_fx_glint` (8 px, three thin frames).

### 1.10 Tests

`pytest.ini` sets the paths; `tests/helpers.py` builds recipes. `test_fixed`, `test_recipe`, `test_arena`, `test_moves`, `test_fade`, `test_actor`, `test_replay`:
`pytest.ini` sets the paths; `tests/helpers.py` builds recipes. `test_fixed`, `test_recipe`, `test_arena`, `test_moves`, `test_actor`, `test_powers`,
`test_modes`, `test_shifts`, `test_replay`:
each rule above, and each refusal. `gml_reference.py`: a float transcription of the shipped GML, before and after the repairs.
`test_gml_parity`: the engine against it and against the game's `tools/check_data.py`; positions within 0.05 px, and a different
call only when the GML's own was closer than the two had drifted. `run_gml.js` runs the real `.gml` files in Node. `test_gml_port`:
the port against Python on every pattern, the transcription against the game's own arena file, the repairs and the installer.
`test_portability`: no floats, nothing over 2^53, the hash layout. `test_proofs`: every stored proof, and the C checker against the
engine on random patterns. `test_web`: the compiler's meaning of GML, and every pattern played in real fights in Chromium and
replayed in Python. `test_enemies`: each new enemy is whole, its lines fit, its makers give the committed files, nobody
beats it by standing still, and adding it changes nothing else. `test_share` and `test_rebuild`: this file and the carrier.
engine on random patterns. `test_web`: the compiler's meaning of GML, and every pattern, and every power in every mode, played in real fights in Chromium and
replayed in Python. `test_share` and `test_rebuild`: this file and the carrier.

`test_fights` (1.12), `test_teamwork` and `test_report` (1.11). `test_hadrian_art`: the script gives the files again, sizes, colours, full hit boxes, and the fist where the json says. `test_game_data`: the installer and the game's own data check, which finds the same errors before
and after. `test_sound`: the file byte for byte, and that the browser plays it. `test_finished_fights`: percy, police_riot and quay_knot with each of
the four powers in Chromium, by key events alone, from the Start button to the fight's own end and back to walking on the map, played by the
expert of `fights/bots.js`; no errors, the power used and no WILL spent, every dodge replayed in Python, one win a fight, only the patterns of
`patterns/fights.json` and of the enemy's hp phases, all eight met. An encounter's seed is fixed, so two cases (percy and quay_knot with helm)
talk once, keep the menu's POWER and let 5 and 2 strikes go by, to make the fight long enough. A player who never moves loses and goes on.

### 1.11 Sharing and these rules

- `teamwork.py` with `teamwork.json` scores each round of helper agents, at the owner's word: score = (elapsed - lost - overheads + sum of
  minutes * passed / checks) / elapsed, so one agent alone is 1. It predicts every choice among the waiting jobs as total work / (max(lead's
  minutes, longest helper) * max(1, cores / 16)), where the lead redoes the share of a helper's work not expected to be right, (passed + 1) /
  (checks + 2) over all rounds, and picks the highest score with the fewest helpers. `--check` fails on a round with a score of 1 or less, or
  with more faults made than found. Rule 6 of `CLAUDE.md` uses it.

- `share.py` writes `engine-update.py`: notes for Claude on the owner's PC, this file, the git history as a bundle, and a copy of
  every file that needs only Python to unpack (`--extract FOLDER`). It checks its own output before it says it is done.
- `hooks/pre-commit` refuses a commit without a change to this file. `hooks/post-commit` rewrites `out/engine-update.py`. Turn them on
  with `git config core.hooksPath hooks`. `CLAUDE.md` states the working rules.
- `MILESTONE-1.md`, `MILESTONE-2.md` and so on: the reports the owner asks for, in the owner's format. `# Section 1. Task Description` with the title
  in bold, `## 1. Background`, `## 2. What we got done`, `## 3. Carried over to the next milestone`; then `# Section 2. How we judged that the task was
  complete`, 3 to 6 questions with `---` between them, each of three bold labels: Question, How we judged it, How you can check. `report.py` prints
  the newest, and with `--check` refuses another layout, long dashes, stiff words, over 750 words, a sentence over 32 words or 14 on average, files
  that are not there, and a number of tests or attacks that is not the present one. `hooks/pre-commit` runs it. The report of a milestone still being worked on
  looks ahead: "What we will get done", each task ending in how it stands, "Left for a later milestone", "How we will judge", and a fourth line for
  each question, Where we are now; up to 1100 words. `MILESTONE-2-DETAILS.md`: the finish
  line with a command for each line, the numbers, and what is left.
- `README.md`, `PORTING.md`, `SHARING.md` and `MOVES.md` explain use, the game side, sharing, and writing attacks.
- `.gitattributes` keeps line endings as LF everywhere and merges this file by keeping the lines of both sides (merge=union),
  since both computers add to it with every commit; `.gitignore` leaves out caches and `out/`, and `.gitkeep` is from the upload.

### 1.12 Whole fights without a browser, `fights/`

- `fights/prepare.py` builds `out/fights/game.js` with the steps of `web/build.py` in its own work folder, with pictures cut to the 24
  bytes that hold their size, and without the proven dodges. It builds again when web, gamemaker, patterns or bhe changed, or the game's own
  `data/` or `game/scripts/`.
- `fights/harness.js` runs that in Node with a canvas that ignores everything: one JSON job a line in, one result a line out. It copies the
  whole state of the game standing on the ship, and puts a copy back before each fight. A job has encounter, seed, skill, policy (kill or
  spare), patterns, power, extra, watch. mulberry32 from the seed gives the fight's numbers and, apart from them, the player's. A result is won,
  spared, defeat, interrupted, stuck (no number changed for 7200 ticks, or 120000 ticks) or crashed, with hits for each pattern.
- `fights/bots.js` is the player. `look()` reads only what is drawn; decisions use it as it was 21, 15 or 12 ticks ago (beginner, average,
  expert), carried forward in straight lines, every 18, 12 or 9 ticks, for the 3, 4 or 6 nearest things, with a chance of a worse choice of
  0.25, 0.1 or 0.03, and 14, 26 or 42 ticks ahead. Speed is judged from two sightings 6 ticks apart. It turns a shield, hops lines and uses
  a power when its own path is about to be hit: 3 ticks down and up again for a flash, with the keys for the way or the line to go to, and a
  parry also when a shot is 1 to 9 ticks away, half the time. It plays the menus but never heals.
  An audit found no way in which it sees the future or reacts too fast, and these limits: shield results hang on the guessed `error`; it reaches for
  powers by no good rule, so it cannot say what a power is worth; it does not read the game's own column, lane and ring warnings (`arena.tells`)
  or know that slowed time halves speeds. Use it to compare two versions of an attack, about 1500 fights each to see 5 points, not to forecast.
  a power when its own path is about to be hit. It plays the menus but never heals. Of a bullet that fades it sees whether it is drawn faint now
  (its sheet ends in `_faint`); how long each side lasts it learns by seeing one through, and until then takes it to stay as it is.
- `fights/run.py` is the command line: `python3 -m fights.run --encounter percy --skill average --policy kill --count 1000`, with --pattern,
  --power, --first, --workers and --json. `fights/__init__.py` names the package.

## Part 2: every commit

Newest last. A new entry goes at the end, and says what changed and why in words someone could rebuild it from.

### Milestone 1

- **bc153af, integer maths and seeded random numbers.** `fixed.py` as in 1.2, and its tests.
- **3a97aa6, recipe loader.** `recipe.py` for fixed and aimed groups with spread, delay, all origins and sizes; everything else refused
  by name. `patterns/m1.json`.
- **2d1dcff, the arena.** `arena.py` as in 1.4 without curve, accel, wobble, jitter, bands or moves. Remainders start at half a unit,
  because truncation made hits land a tick early. The float transcription of the GML and the parity test.
- **b63acff, recording, window, command line, portability tests.**
- **b6b8e00, README and porting guide.**
- **4e00f35, parity test** allows one call decided by less than 1/256 px when the game is not beside this folder.
- **0ab7ae5, the GML port**, its check project and vectors; the shipped arena GML run in Node as the reference.
- **8eb5e5c, the browser build**, and `pp_bhe_wire`. Dodges played in the real game replay in Python.
- **937af82, page:** solid hit boxes, and the side panel fits a 1125 px window.
- **68215bc and ed694ac, wording** of the parity limits.
- **950739b, aimed shots fixed.** The game aimed from a bullet's corner and ignored spread; now centre to centre with the fan. Owner's
  choice. In the engine, the port, the browser build, and a script for the real game.
- **ace6506, everything the game has.** Curve, accel, wobble, jitter, mercy bands, speed multipliers and player speed, in Python and GML;
  recordings of format 2; `attacks.py`, `dodge.py`, `prove.py`, `all_seeds.*`; the installer; `share.py`; the page's intensity and
  autopilot.
- **0964440, for the PC.** Notes for Claude at the top of `share.py`; PP_BHE_LOG and `bhe logs`; `long long` in the C, `.exe`, at most 61
  worker processes and a kept environment in two tests, all for Windows.

### Milestone 2

- **Step 1: smarter bullets.** `warn` and `moves` (1.3, 1.4) in Python and GML. Recordings of format 3, because every hazard's state
  now holds its to-do list. Wobble fixed at the owner's word: it sways at its stated period, where the game shook. `fix_aim.py`
  became `fix_game.py`, with each repair made on its own. Telegraphs and eight way sheets in `pp_bhe_wire`. Three attacks in
  `patterns/m2.json`, proven at all three intensities. `MOVES.md`. The page lists new attacks first. Up to 24 bullets allowed.
- **The rebuild rule.** This file, `CLAUDE.md`, the hooks, `tests/test_rebuild.py`, and the file copy inside `engine-update.py`. Asked
  for by the owner, so the work can be made again if git or this computer is lost.
- **Test count in the PC notes.** `share.py` tells Claude on the PC how many tests pass here: 152 since Step 1, where it said 124.
- **A longer line on the tridents.** The owner played them, wants them kept at final boss level, and found the dotted line too short.
  In `m2_hanging_tridents` the step between aiming and diving is 42 ticks instead of 24 to 30. The step before it is shorter by the
  same amount, so each dives when it did, but never less than its 20 tick warning. The straight rows appear 12 ticks sooner and stand
  62 ticks. `pp_bhe_wire_mark` draws the line the whole time a bullet stands with its direction chosen, once its warning is over,
  where it stopped at the last 40 ticks.
- **Step 2: the enemy joins in.** A pattern's `actor` (1.3, 1.4) in Python and GML, with its proofs, its drawing, its warnings and its
  part of the state hash. The owner chose that Percy attacks from the edges of the box, not from inside it. Five new poses cut from the
  game's own Percy, two attacks, `check_actor` in the check recipes, and the installer renaming `pp_battle_draw_enemy_big`. GameMaker lists
  a struct's names in no fixed order, so poses are numbered alphabetically on both sides. Author's guide extended.
- **Steps 3 and 4: powers and modes, and Percy boards.** Four powers on Z, one for each party member, and two more ways to play a fight,
  guard and lines (1.3, 1.4), in Python and GML, with their art, gauge, shadow and drawing (1.7). The owner's design: powers belong to the
  character, modes belong to the battle. The owner's numbers: a power comes back after 4 seconds and costs no WILL. Every attack is proven
  without a power. Percy also leaps into the box at the owner's word (`m2_percy_boards`), with an act's `body` and the coordinate
  "here". Four attacks for the Riot Squad and the Pier Knot, and `patterns/fights.json`. `check_guard` and `check_lines` in the check recipes, and a run
  with each power in the vectors. Found by the tests and put right: in guard a shot that had hit flew on and was stopped from behind, so it
  is now spent; and a plan that turned the shield 3 ticks before a shot was called playable, so 6 are now needed, and the second Riot Squad
  attack was timed again to leave a hand enough room. `prove` searches again when a stored plan stops holding.
- **Step 5: whole fights, and a measure for helpers.** `fights/` (1.12): a player held to human reactions plays whole fights of the real compiled
  game, about 25 a second on eight processes. `teamwork.py` (1.11): the owner asked whether helper agents make the work faster and more
  correct, and for a measure that decides how many to use.
- **A fair landing, and four gaps in the tests.** Simulated experts were hit about 20 ticks after Percy landed, having got clear of his
  shadow: the drops came out of his fist, 17 px to one side and so on top of them, at 1.6 at once. In `m2_percy_boards` they now come from his middle and start slow.
  Of 60 fights with only this attack and no power, average players won 73 percent where it was 20, and experts 95 where it was 42.
  Faults planted in a copy for a review showed that the tests missed a power ending a tick early, a tide faster on the diagonal, and a
  search blind to the enemy's weapon in guard; each has a test now.
- **The owner's play test, 16 December, and two reviews.** At the owner's word: the heart in front of the enemy; powers back in 0.75 to 1.5 seconds
  in place of 4 (2.5 was tried first and was still too long); the flash aimed while Z is held, with a dashed heart where it lands, and untouchable for the whole of its animation; a
  sound for it; the window that names the power, says what it does and shows when it is back; a move of their own behind the shield and on the lines for each
  power (1.4); and the repair of Morgan's list (1.7). A review by a helper with fresh eyes found, and this puts right: a key held through the warning was a
  hop; an uneven stick took the power away and left the ghost heart; slowed time ran a pattern's drawing effects twice and ended a guard
  dodge a tick late; `prove` trusted stored books for random attacks and the hold a proof claims; a weapon was let off the 6 tick shield rule; a wobble
  under 1/512 px hashed differently in GML; `lines` with a word in it and a size of 16.0 crashed the loader; `watch` forgot the power. Helpers also made
  the installer put the fights in the game (1.7), the sound, and the test of the three whole fights. `variable_clone` did not work in the browser build.
- **A ghost: the Last Ferryman.** The owner asked for new fights and a ghost, and to be creative. A new enemy and not new attacks for an old
  one, so `enemies/` (1.9b), four attacks (1.9) and `web/build.py` adding both to its copy of the game. Being a ghost is a rule of play:
  `fade` (1.3, 1.4, 1.7) in Python and GML, with `check_fade` in the check recipes, so the vectors hold 120 runs. The boathook is a second way to draw
  an actor's weapon. `prove.py` reads its own patterns from both `m2.json` and `ferryman.json`. Found on the way: bullets 16 px wide and
  16 apart leave a seam that the player starts on, so walls stand 15 apart. Played in whole fights by bots, both endings are reached. Joined with steps 3 and 4:
  faint works both ways, so a tide does not wash a faint bullet away and a shield does not stop it; `harmless` decides all three.
- **One record for every session.** The owner has two sessions at work here and asked for both to keep the milestone and these
  instructions as the source of truth. `README.md` has the table "Where things stand" at the head of Milestone 2, rule 7 of `CLAUDE.md` says
  when to read it and when to write it, and `SHARING.md` says how a second session works in its own clone and lands its commits.
- **The bots see what is faint.** Joined with step 5. `fights/bots.js` is told which bullets are drawn faint and whether the boathook is, learns how
  long each side lasts by watching, and plans by it. 120 fights against five other enemies have the same prints before and after. Against the
  ferryman, 150 fights a skill: killed by 41, 97 and 99 percent of beginners, average players and experts, and spared by 45, 100 and 97.
- **The two sessions joined, and the milestone written down.** `ghost-fight` came into `main`. Where both had changed the same lines: the tide's ring
  and wave, and the shield, leave what is faint alone (`harmless`); `bhe/checks.py` counts `fade` among the engine's fields; the page adds
  `ferryman.json` and `enemies/` after the installer has run, in `add_what_only_the_page_has`, and the installer leaves them out of the game; `fights/`
  builds again when `enemies/` changes; 186 attacks to prove and 120 recordings. `MILESTONE-2.md` is new. 10,080 simulated fights were played for it.
- **The Last Ferryman in the milestone report, and a better seed.** `MILESTONE-2.md` has a section "The extra fight" with what he does, what done means
  and what is open, as the owner asked. An encounter always brings the same attacks, because its seed is fixed. His was 19770611, which gave
  Lights, Step, Lights to anyone who spared him. It is 19770633 now: killing him brings Lights, Step, Crossing, and sparing him Lights, Change,
  Step, so the lesson comes first and the two ways show all four. With the newer powers bots of the three skills win 37, 97 and 99 percent of 150 fights.
- **The milestone report.** The owner wrote how the report should look and sound, and wants it at once at the end of a session. So `MILESTONE-2.md` became that
  report, in the owner's words with small corrections; what it held before is `MILESTONE-2-DETAILS.md`; `MILESTONE-1.md` is new, from the history. `report.py`,
  `tests/test_report.py`, the hook and rule 8 of `CLAUDE.md` keep them so. The owner carried the rest of Milestone 2 over to the next.
- **Room between the lines of a question** in the two milestone reports: a blank line before each label, or GitHub runs the three together.
- **Milestone 3 begins.** `MILESTONE-3.md`, agreed with the owner: a boss maker, Hadrian, Atlas, Prometheus, switching mid-attack, Konrad. The owner saw that a kind
  of fight behind a moral choice leaves a player unready for Konrad, who uses all three. So the two Titans share one prison, and the one you do not fight joins
  in halfway with his own kind of fight. `report.py` can read a report that looks ahead.
- **3.6: switching mid-attack, and things out of sight.** `shifts` and `unseen` (1.3, 1.4) in Python and GML, with the search, the bots, the announcement on screen and
  `check_shifts` in the check recipes: 130 recordings. `bots.js` follows what is out of sight from glint to glint.
- **3.3: Hadrian begins.** His art by a helper (`make_hadrian_art.py`), three attacks made by hand, and his row, words and encounter `hadrian_hall` in `enemies/hadrian.json`.
- **A test that copied too little.** The test that makes the pictures and attacks again now copies `patterns/` and `enemies/` both, since `make_hadrian.py` reads his art. The commit
  before this one went in with that test failing, which rule 2 forbids; this puts it right.

### Milestone 3 replication on this computer (wave 2)

- **Actor, powers, modes, shifts, unseen and echo in Python.** `bhe/recipe.py` gains the 1.3 fields in full: pattern `actor`, `mode`, `lines`, `shifts`, and frame `fade`, `unseen`, `echo`, each range checked and refused by name. Fingerprints gain a field only when present, so the golden recordings keep their hashes. `bhe/arena.py` gains the enemy tick (walk, strike, body, fire), the four powers, guard and lines, shifts with glide, unseen hit rules and the echo trail. Power numbers reconcile the two 1.4 blocks by the owner's playtest: charge back at flash 8, tide 6, helm 4, slow 4 a tick (0.75 to 1.5 seconds), durations and mode variants from the detailed block. `echo` is new for Konrad: a frame field {delay, every, size, warn, life}; the arena records the player centre once a post-warning tick, and spawns a stationary hazard at the centre from `delay` ticks earlier. The trail enters the hash only for echo patterns, and `dodge.py` carries a trail digest in its visited key for them. `bhe/checks.py` reports the engine fields; `vectors.py` adds runs for `check_actor`, `check_guard`, `check_lines`, `check_fade`, `check_shifts`, `check_echo` and `check_unseen`, with one run per power on guard and lines.
- **The same in GML, aligned tick for tick.** `pp_bhe.gml` mirrors the above function for function. Reconciliation found and fixed: shifts apply at step start before movement (glide tick one moves the shift tick), echo spawns after ordinary events, echo specs stay per event, the trail appends on slowed ticks instead of overwriting, a landed glide resets remainders, the shield still stops shots while gliding into guard, the tide wash bounds match, line aiming needs the held sign, and flash travel on lines freezes x. The wire draws the actor, weapon, strike lane and landing shadow, the shield and rails, power effects and charge words, shift announcements 45 steps ahead, faint sheets, unseen glints and the flash aim marker. `fix_game.py` makes the three exact repairs. `game_data.py` puts our patterns (m1, m2, m3, hadrian, star, ferryman) at the end of the game's pattern file, writes the fights lists into enemy rows, adds the `engine_pattern` schema and the `tools/bhe` copies; the installer calls both and adds the flash sound. Node parity: 954 runs, no wrong step.
- **Milestone 3 patterns and enemies.** `patterns/make_m3.py` writes `m3.json`: `m3_all_three` (free, shield at 150, rails at 390, free at 620), Atlas in guard, Prometheus on lines, Konrad through all three kinds with echo, Morgan's rum with a bident actor, and Mika fading out. `patterns/make_hadrian.py` writes his three: packets, the helm with unseen thrusts, and witnesses. `patterns/star.json` is the one-line tangent. The ferryman, check and m2 attacks carried their intended fields in an `fx` stash while the loader refused them; the stash values are now real fields (per-frame fade, real actors with hands from the art files, unseen on the shade frames). `patterns/fights.json` lists the patterns of percy, police_riot and rope_knot. `enemies/` gains konrad, atlas, prometheus and mika rows beside hadrian and the ferryman; `add()` adds all six by default.
- **A boss maker and the flash sound.** `bhe/bossmaker.py`: describe a boss as JSON, and it jitters seed recipes from m1, m2 and check within loader ranges, throws out any attack with no dodge at the strictest standard, throws out any a standing player is never hit by, and ranks the rest by wander-bot hits. `sound/make_flash_step.py` writes `sfx_pp_flash_step.wav`: 0.32 s, mono, 44100 Hz, 16 bit, peak -3 dBFS, seed 2.
- **Browser and whole fights.** `web/build.py` adds our enemies and fights lists after the installer, and the page offers the new fights and patterns. The harness publishes mode, facing, lines, glide, shift countdown, power state and unseen feet for the bots; `fights/bots.js` turns shields, hops lines, spends powers, learns faint timing and tracks glints, all inside the human reaction limits. The browser runtime gained the missing `array_sort` builtin the pose ordering needs. Sanity fights in Node after the rebuild: percy won 4 of 12 at average, hadrian_hall won 7 of 12, quay_ferryman won 3 of 6, mika_deck spared 4 of 4, prometheus_prison won 1 of 6; average and expert bots lose to atlas_prison (proven fair in Python) and konrad_hall (not yet proven, see below). The browser build writes `out/web/game.html` with the new patterns in it.
- **Verification at this entry.** Full suite: 448 passed, 24 skipped (Chromium sections skip here: no playwright; three shipped-GML skips pre-date this work). Vectors hold 86 runs and the file is current. Game proofs regenerated: 144 attacks, every proof holds. Engine patterns (m2, m3, hadrian, ferryman, star) were dodge-checked at bands 0, 1 and 2: 65 of 72 combos proven at the strictest standard (hold 12, spare 4); m3_all_three and m3_konrad_return at every band and m2_riot_kettle at band 2 have no dodge even at the weakest standard (hold 1, spare 0) with a 400000-try budget, so those three need a retune pass before they can be called fair. Not done here: a GameMaker IDE run (no Igor on this machine) and Chromium fight tests (no playwright).
- **Art, wire and music fixed (25 December 2026).** `gamemaker/wire/pp_bhe_wire.gml` finds sheets with `pp_art_has` and draws with `pp_art_draw_plain`; it used `asset_get_index`, which knows none of the game's art, so hearts, shields, actors and many bullets were blocks. Bullets take a sheet as wide as themselves (`_s8`, `_s16`, `_s32`), a `_spin` sheet or one per heading (`_d0` to `_d7`), echoes use `spr_pp_bul_echo`, an actor with feet below y 115 is drawn over the party windows, and the power words use the game font. `enemies/make_boss_art.py` draws Konrad, Atlas, Prometheus, Mika, Hadrian and Percy, their bullets, the power effects and `bg_battle_prison`, and makes the sized copies. `enemies/__init__.py` adds the prison backdrop and cues PP-19 to PP-22; the Ferryman plays PP-03, Mika PP-05 on `ship_deck`.

=== END OF REBUILD ===
