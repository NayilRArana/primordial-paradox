# Writing attacks with warn and moves

`warn` and `moves` are this engine's own frame fields. Every other frame field keeps the meaning it already had in the
game's pattern format. A frame that uses neither field compiles and plays exactly as it did before.

## warn

`warn` is a whole number of ticks, 0 to 90, at the start of a hazard's life during which it cannot hit. It still
moves, ages and can be seen. A hazard whose age is no older than its `warn` does not hit; the first tick it can hit is
the one where its age passes `warn`. Use it for a bullet that must be seen standing where it appeared before it can
hurt anyone, for example a trident that hangs in the air while it takes aim.

The window and the GameMaker wire draw a warning outline around such a hazard, closing as the warning runs out.

## moves

`moves` is a list of 1 to 12 steps: the hazard's to-do list. Each step has `after`, and any of `aim`, `turn`, `speed`,
`accel`, `curve` and `burst`. Steps are taken in order. A step with none of those fields does nothing but mark time,
which is sometimes what you want.

`after` is either a whole number of ticks from the last step (from the spawn, for the first step), or the word
`"edge"`. A timed step is due on the tick where that many ticks have passed. Several steps due on one tick are all
taken that tick, in order, unless a burst without `keep` ends the hazard first.

`"edge"` is due when the hazard's centre is outside the box after having been inside it. When an edge step is taken
the centre is put back on the edge of the box, so a burst or a stop happens on the wall itself, not past it. Steps are
never skipped: while an edge step waits, later steps wait behind it.

The changes a step can make:

- `aim: true` starts the hazard again from its present centre toward the player's centre, the same centre to centre
  aim as a frame with `aim: "at_marker"`, worked out on that tick. `"at_marker"` is accepted as a spelling of it.
  Any curving so far is forgotten.
- `turn`, minus 360 to 360 degrees, turns the starting direction by that much and forgets any curving so far. If a
  step has both `aim` and `turn`, it aims first and then turns.
- `speed`, 0 to 4 px a tick, replaces the speed. It is scaled by the pattern's speed multiplier and capped at 4, like
  a frame's speed.
- `accel`, minus 0.05 to 0.05, replaces the acceleration.
- `curve`, minus 6 to 6 degrees a tick, replaces the curve. Setting `curve: 0` flies straight from then on.

A step is taken before the hazard moves that tick, so a new speed or a new direction applies on the tick the step
falls due.

## burst

A step may carry `burst`, which makes new hazards around the parent's centre on that tick. The pieces first move on
the next tick. A burst has:

- `count` 1 to 12, `spread` 0 to 360, `speed` 0 to 4, `life` 4 to 900 and `size` 8, 16 or 32, all compiled like the
  same fields on a frame. `speed` is scaled and capped like a frame's speed.
- Optionally `aim` or `angle`, never both. With `aim` the middle piece heads at the player from the parent's centre
  on that tick. With `angle` (0 to 359) the middle piece heads that way. With neither, the middle piece heads along
  the parent's heading. The spread fans around that middle direction, centred, as a frame's spread does.
- Optionally `accel` and `curve`, compiled like a frame's, for the pieces.
- Optionally `keep: true`. Without it the parent ends on the tick it bursts. With it the parent flies on.
- Optionally `sprite`, a drawing name only. It is checked as a name and then left out of the compiled numbers, so
  renaming art never changes a pattern's fingerprint. In the GameMaker wire the pieces are drawn with the parent
  frame's sprite, turned by the eight way sheets below.

Pieces of a burst have no warning and no moves of their own.

## Worked example from patterns/m2.json

The first trident of `m2_hanging_tridents` ("The Sea Takes Aim") appears above the player, cannot hit for 20 ticks,
takes aim, shows its line for 42 ticks, dives at 3.2 px a tick and splashes into five drops when it reaches the floor:

```json
{"at": 10, "count": 1, "spread": 0, "origin": {"x": 128, "y": 62}, "speed": 0, "angle": 90, "accel": 0, "curve": 0,
 "life": 240, "size": 16, "delay": 0, "jitter_angle": 0, "wobble": {"amp": 0, "period": 60}, "warn": 20,
 "sprite": "spr_pp_bul_trident",
 "moves": [
   {"after": 20, "aim": true},
   {"after": 42, "speed": 3.2},
   {"after": "edge", "burst": {"count": 5, "spread": 90, "speed": 1.2, "life": 110, "size": 8}}
 ]}
```

Reading it in ticks from the spawn: it stands harmless for 20, on tick 20 it aims at the player wherever the player
then is, it stands 42 more ticks showing that line, then it dives. The dotted line in the window and in
`pp_bhe_wire_mark` is drawn for that whole standing time after the warning, not only just before the dive. When its
centre passes the edge of the box it is put back on the edge and breaks into five drops fanned 90 degrees around its
heading, and the trident itself ends.

The straight rows later in the same attack have no aim step. They stand for 62 ticks and then fall straight down:

```json
"moves": [{"after": 62, "speed": 2.4}]
```

In `m2_rum_shatter` a bottle lobbed on a curve stops on the far wall and breaks 14 ticks later:

```json
"moves": [
  {"after": "edge", "speed": 0},
  {"after": 14, "burst": {"count": 6, "spread": 360, "speed": 1.3, "life": 100, "size": 8}}
]
```

In `m2_turning_whirl` the frame's curve does the first curl, and steps stop it, slow the ring, curl it back the other
way and then let it fly straight:

```json
"moves": [
  {"after": 34, "curve": 0, "speed": 0.6},
  {"after": 22, "curve": -2, "speed": 1.5},
  {"after": 60, "curve": 0}
]
```

## Telegraphs and turning sheets

The engine publishes what a drawing side needs (`Arena.telegraphs()` in Python, `arena.bhe_telegraphs` in the wire):
a spawn from a known point or the centre within 40 ticks, each hazard's warning left, and the ticks until its next
burst. The wire draws a closing box before a spawn, a warning outline while a hazard cannot hit, and an opening box
before a burst (`pp_bhe_wire_telegraphs_draw`), plus the dotted line of a standing bullet (`pp_bhe_wire_mark`).

A frame whose sprite has a sheet named with a `_dir` suffix, eight frames clockwise from the right, is drawn from
that sheet at the frame for the hazard's heading. The wire publishes it as `sprite_dir` and `dir_index`.

## Refusals

Anything unknown, missing or out of range is refused with the field's full path, for example
`pattern m2_test.frames[0].moves[1].burst.count`. That covers an unknown step or burst field, a step with no `after`,
an `after` that is neither a whole number of ticks nor `"edge"`, both `aim` and `angle` in one burst, and a pattern
whose `max_concurrent` is above 24.

Wobble is not a moves field. It sways a hazard sideways to its heading by `amp * sin(age * 360 / period degrees)`, so
a period of 60 swings once every 60 ticks. `amp` is 0 to 8 px and `period` 10 to 120 ticks.
