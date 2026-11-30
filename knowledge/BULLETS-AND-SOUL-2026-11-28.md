# Bullets and SOUL (2026-11-28)

Request: the dodge bullets should look like the attacks they stand for (Undertale, Deltarune), and the SOUL should mean something in the story.

## 1. How it was drawn before

- Bullets: one `draw_rectangle` per hazard in the room's `dim` role, no sprite, no kind. A hazard struct has x, y, dir, speed, size, age, wobble; it does not know which attack made it.
- SOUL (the "marker"): an 8x8 filled square in the `text` role; trail is three squares in `paper`; blink while invulnerable; the arena frame flashes on hit. Hit box is 8x8 with a 2 pixel inset per side (PP_MARKER_SIZE, PP_HITBOX_INSET); none of that changed.
- Sprites load through `pp_art_info` from `game\datafiles\art\title_manifest.json` (name, file, fps, frame_w, frame_h, frames); `pp_art_draw` blits a frame untinted.

## 2. Every enemy and attack (from data\enemies\all.json, roster.json, patterns\all.json)

Patterns in play (all size 8): `tutorial_slow_rain` (Navy Sailor, Deck Hound), `percy_rain`, `percy_wall`, `percy_fan` (Percy phases), `officer_stamp`, `officer_clipboard`, `officer_paperwork` (Morgan, on the petty officer sprite).
Roster enemies with no pattern yet: deck_rat, gull, rogue_wave, rope_knot, bilge_slime, petty_officer.

## 3. Bullet design (8x8, 2 frames, 3 colours plus transparent, NES 2C02, bright on black)

Implemented (sprite per pattern id, `pp_arena_bullet_sprite`):

| Pattern | Sprite | Depicts |
|---|---|---|
| tutorial_slow_rain | spr_pp_bul_mop | wet mop head shedding drips (the sailor raises the mop) |
| percy_rain | spr_pp_bul_tide | falling seawater drop |
| percy_wall | spr_pp_bul_crest | breakwater: wave crest with foam, runs left |
| percy_fan | spr_pp_bul_prong | trident head, points left |
| officer_stamp | spr_pp_bul_stamp | rubber stamp, red pad |
| officer_clipboard | spr_pp_bul_clipboard | flying clipboard |
| officer_paperwork | spr_pp_bul_paper | fluttering sheet |

Designed, not built (no pattern exists yet; add a case in `pp_arena_bullet_sprite` when the pattern lands): bilge_slime glob that splats into a puddle hazard; deck_rat rat scurrying along the floor; gull feather and diving gull; rogue_wave foam wall; rope_knot rope loop and knot; petty_officer whistle blast as an expanding ring; Morgan rum bottle and cutlass slash; sailor bucket and anchor chain link.

## 4. The SOUL

Reading: the cycle of the four gods shares the surname Skye; the shared mark of the cycle is a heart that carries one god's sigil. So the SOUL is a heart with the owner's weapon cut into it, colour per member:

| Member | Heart | Sigil | Why |
|---|---|---|---|
| Hero (party id `hero`, Aeson, no god assigned) | light blue | diagonal knife | his weapon is Dad's Good Knife; the heart is blank of any god, which is the story gap |
| Konrad (Kronos) | amber | hourglass, sand moves | titan of time |
| Zander (Zeus) | light blue | thunderbolt, crackles | storm and sky |
| Percy (Poseidon) | sea teal | trident, spray over the notch | the tide leitmotif is three notes like three prongs |
| Hadrian (Hades) | cold violet | bident (two prongs) | the bident, cold and exact |

Frames: 0 idle, 1 pulse (slow, 20 step), 2 hit flash (all white), 3 trail ghost (dark shade). Per mode (god form) is a proposal only: a god form could swap to the member's sheet; today only the party id selects the sheet, and an unknown id gets the hero's.

## 5. Implementation

- `art\make_bullets_soul.py`: hand drawn grids, palette read from data\nes_palette.json, asserts at most 3 colours per frame and on palette; writes `game\sprites_src\bullets\` (png plus json sidecar), mirrors to `game\datafiles\art`, upserts title_manifest.json (order kept, 12 entries added), renders the 4x sheet (`--sheet PATH`).
- `pp_dodge_arena.gml`: `pp_arena_bullet_sprite`, `pp_arena_soul_sprite`, `soul_id` on the arena, draw changes only. Old rectangles remain the fallback when a sheet or pattern row is missing or a hazard is not 8 wide. Hit boxes, speeds and patterns untouched.
- `pp_battle_director.gml`: one line sets `arena.soul_id` from `actor.id`.
- `tools\sync_art.py`: BULLET_SRC added so a re-sync keeps the entries. Note `sync_art.py --check` already reported other stale files before this card.
- Backups: `.bak-20261128-bullets` beside each edited file.
- Not verified by build (Igor not run): GML checked by reading.

## 6. Lane PATTERNS addendum (2026-11-28): the eight missing attacks

Data: `tools\gen_attack_patterns.py` upserts eight recipes into data\patterns\all.json (mirror with tools\sync_data.py). Engine limits shaped them: at most 4 hazards alive, size 8 or 16, delay at most 12, so a "ring" is a four bullet X that expands, and the wave wall is four 16 px crests with a 36 px gap.

| Pattern id | Enemy | Feel |
|---|---|---|
| deck_rat_scurry | Deck Rat | pairs of rats run floor lanes from both sides, quick bob (wobble) |
| gull_dive | Gull | wide arc dives (curve) from alternate sides, fluttering feathers |
| wave_crest | Rogue Wave | 16 px crest wall from the right, the gap moves top, bottom, middle |
| rope_knot_tighten | Rope Knot | ropes curl into loops that close in as they slow |
| slime_splat | Bilge Slime | globs lob in, stop and linger as puddles |
| whistle_rings | Petty Officer | four bullet ring bursts, expands and turns |
| rum_bottle_lob | Morgan | bottle arcs, shatters into three shards at its landing point |
| cutlass_sweep | Morgan | four crescent trail sweeps a quarter circle |

Wiring: Morgan's pool gained rum_bottle_lob and cutlass_sweep. The other six patterns are in the data and the art but their enemies (rat, gull, wave, knot, slime, petty_officer) exist only in roster.json, with no enemy row in enemies\all.json, so no fight picks them yet.
Sprites: 8 new sheets (rat, gull, knot, slime, whistle, rum, cutlass at 8x8; wave 16x16). A 4 frame sheet's frames 2 and 3 draw while a hazard is still or fluttering (feather, puddle, shards). Rats are mirrored when they run right. Arena code: `pp_arena_bullet_sprite`, `pp_arena_bullet_flip`, draw uses the sheet's frame width.
Verification: `python tools\check_data.py` passes (schema, exclusion radius, peak at most 4, ends inside the cap). `python tools\sim_attack_fairness.py` proves a zero hit marker path exists for every pattern over 8 seeds and reports how much of the box each threatens (new 0.22 to 0.91, existing 0.21 to 0.41; the wave wall is the deliberate outlier). Ember and Gemini reviews: knowledge\polish_ember_log_patterns.md.

## 7. Lane PATTERNS 2 addendum (2026-11-30): Percy rebuilt, Morgan stamp grid

Data: `tools\gen_percy_patterns.py` rewrites `percy_rain`, `percy_wall`, `percy_fan` (ids unchanged, because tests pin the phase rows and the pool order) and adds `officer_stamp_grid` to Morgan's pool; mirror with `tools\sync_data.py`. Each Percy pattern is 3 to 4 stages that mix two primitives. Telegraph: a GLINT, a slow 8 px hazard parked on the lane edge or top rim for the 30 step minimum life, then the fast hazard leaves the same lane or column. The pool is cumulative, so phase 3 draws from all three. Fairness: `tools\sim_percy_robust.py` runs the reachability sim with hit boxes grown by 0 and 2 px extra on 12 seeds; peak at most 4 (check_data). Art: no new sprites (ids keep their sprite; `officer_stamp_grid` reuses the stamp). Ember log: knowledge\polish_ember_log_patterns2.md. Backups: `.bak-20261130-patterns`.

| Pattern | Phase | Stages |
|---|---|---|
| percy_rain "Calm Tide" | 1 | tide rain pair; three glint-marked trident thrusts (top, bottom lane, then from the left); two wobbling wave snakes, the last under rain |
| percy_wall "Turning Tide" | 2 | rising crest pass (gap low), receding pass (gap high); crossing currents that swap lanes; two whirlpools (arms shrink inward, second turns the other way) |
| percy_fan "Whole Sea" | 3 | four glint-marked lightning columns; two rotating spoke bursts (opposite curl); closing circle of four 16 px bullets that close in sequence so the gap rotates; tsunami of three crests with two 26 px gaps, then shifted |
| officer_stamp_grid | Morgan | stamps thump down and stop, lingering as pressed marks; the 40 px lane shifts left then right |

Not built: a per-frame aim (aim is per pattern), so Percy's phase 3 no longer aims; box_scale phase 2 is not implemented in the arena.
