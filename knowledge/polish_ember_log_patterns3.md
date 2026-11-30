# Ember log, patterns round 3 (2026-11-30, godly pass)

Model muse-ember-1.0, tools/meta_client.py chat, plain text numbered lists with tone examples (TIDE BREAKER, THE DEEP CALLS, LEVIATHAN WRATH, ABYSSAL CROWN). Final choices are mine; built by tools/gen_percy_patterns.py.

## Call 1

1. TIDE BREAKER: Player SEES a 16px teal wave crest sprite raising at the arena edge with a flashing horizontal telegraph lane for 30 steps; it then rolls across one fixed row at steady speed with no vertical drift, so the 30-step flash shows exactly which row is safe to leave.
2. TRIDENT PLANT: Player SEES the boss sprite planting its trident and a thin flashing vertical column at a fixed x for 30 steps; a 32px lightning column strikes only that column under the telegraph, so the player can step clear before the white flash and shake.
3. PEARL SPIRAL TWIN: Player SEES two 8px pale pearls spawning and a short 30-step telegraph ring shrinking around the boss; they spiral outward slowly from the center, shrinking range, so their expanding path is visible before contact every rotation.
4. THE DEEP CALLS: Player SEES two 16px jellyfish-like hazards on fixed aimed lanes with flashing telegraph lanes for 30 steps; they drift in straight lines toward the player's position at telegraph end, then continue straight, so dodging is a simple perpendicular move.
5. REEF EDGE: Player SEES a 32px coral-colored wall row forming at the top with a flashing horizontal telegraph for 30 steps; it pushes downward one row at a time with a pause per step, so the player can see which side remains open before it advances.
6. ABYSSAL CROWN: Player SEES a delayed burst telegraph: a flashing 16px crown sprite appears for 30 steps, then splits into three 8px sparks firing in fixed lanes; all three follow the initial telegraphed directions with no mid-flight turning.

## Call 2

1. PHASE 2 - TIDE BREAKER: Player SEES: white telegraph column flashing down a fixed lane for 30 steps, Poseidon raising his trident; motion: 32px water pillar erupts downward, then vanishes, up to 3 columns in sequence; telegraph: flashing column + white flash + shake.
2. PHASE 2 - THE DEEP CALLS: Player SEES: trident planted, circular rain streaks tinting the box teal; motion: 16px droplet hazards fall in aimed lanes toward the marker then drip straight, max 4 alive; telegraph: aimed dashed lane flashes for 30 steps before each drop.
3. PHASE 2 - STORM LANES: Player SEES: horizontal wall rows scrolling from the top and bottom edges; motion: 8px wave sprites drift left-right in staggered rows, leaving a gap to slip through; telegraph: wall row flashes white for 30 steps at the edge.
4. PHASE 2 - MAELSTROM: Player SEES: Poseidon circling above the box, background stormy; motion: 8px spiral hazards shrink inward toward center then burst outward, max 4 alive; telegraph: small flashing spiral preview for 30 steps before it launches.
5. PHASE 2 - DELAYED BURST: Player SEES: trident slams down, white bubbles appear under the marker; motion: bubbles pause, then 16px burst hazards pop upward in a delayed column; telegraph: flashing bubble outline for 30 steps + screen shake.
6. PHASE 2 - TRIDENT SWEEP: Player SEES: Poseidon planting trident and sweeping it across the box, teal tint; motion: 32px sweeping wall moves horizontally across the arena once, player must ride the gap; telegraph: flashing horizontal lane for 30 steps before sweep.
7. PHASE 3 - LEVIATHAN'S WRATH: Player SEES: near-black background, Poseidon raising trident skyward, lightning telegraph columns; motion: 16px lightning columns strike in fixed lanes in rapid sequence, max 4 alive; telegraph: flashing white column for 30 steps + white screen flash.
8. PHASE 3 - ABYSSAL CROWN: Player SEES: Poseidon planting trident, dark crown-like ring of hazards shrinking; motion: 8px spiral hazards converge inward then expand, trapping the marker at center; telegraph: flashing shrinking ring for 30 steps.
9. PHASE 3 - SEA WALLS: Player SEES: near-black arena, overlapping wall rows from all four sides; motion: 16px wave walls advance inward in alternating lanes, forcing zig-zag movement; telegraph: each wall edge flashes for 30 steps before advancing.
10. PHASE 3 - THE DEEP CALLS II: Player SEES: rain streaks over black, Poseidon sweeping trident overhead; motion: aimed 8px droplets rain down tracking the marker's last position, max 4 alive; telegraph: flashing aimed lane for 30 steps before each fall.
11. PHASE 3 - TIDE BREAKER II: Player SEES: multiple flashing columns, Poseidon raising then planting trident repeatedly; motion: 32px pillars erupt in shrinking spiral pattern, then delayed bursts in the center; telegraph: flashing columns + shake for 30 steps, white flash between eruptions.
12. PHASE 3 - MERCY WINDOW: Player SEES: Poseidon faltering, trident lowered, background still near-black but tinted faint teal, no hazards alive for 3 seconds; motion: none, marker free to reach Percy for TALK; telegraph: attack name fades, screen clears, calm flash signaling the mercy opportunity.

## Call 3

1. 0-33 TEAL CALM: slow trident raise, teal background, white flash only on plant, 1 hazard at 1x speed, name flash "GENTLE SURGE" - teaches lanes on 160x100 box.
2. 0-33: fixed wall row with 1 gap, 30-step telegraph lane lit teal, no shake, 8px marker, mercy text "HE DROWNS" - slow, readable, dodgeable while talking.
3. 34-66 STORMY RAIN: rain streaks background, camera shake 2px on trident slam, 2 hazards at 1.25x, brighter flash, name flash "THE VEIL TIGHTENS" - added aimed lane, still 30-step telegraph.
4. 34-66: spiral shrinks to box edge, 16px hazards, delayed burst after telegraph, tint pulses dark teal, boss thrashes side-to-side - more pressure but same telegraph warning.
5. 34-66: lightning column telegraph for 30 steps then 1-frame bolt, max 3 hazards alive, shake 4px, name flash "STORM ANSWERS" - fairness kept by no overlap on telegraph frame.
6. 67-100 NEAR BLACK: background near black, white screen flash full, shake 6px, 4 hazards at 1.5x, name flash "THE DEEP CALLS" - desperation peak, all lanes signaled before damage.
7. 67-100: trident planted center, rotating spiral + fixed outer walls, 32px hazards capped at 4 total, telegraph ring before each shrink - fast but box remains escapable.
8. 67-100: delayed double bursts in sequence, 30-step flashing telegraph per burst, boss sprite flickers 3 NES colours, name flash "LEVIATHAN'S WRATH" - intensity rises, fairness via staggered timing.
9. All bands fairness rule: never >4 hazards alive, never overlap player spawn, telegraph always precedes damage, speed increase only +0.25x per band, shake scales 0/2/6px.
10. 67-100 mercy climax: shake and flash peak, then 1-second calm teal before final TALK window, name flash "ABYSSAL CROWN" - boss desperate fighting veil, player rewarded with safe mercy chance.

## Verdict (Claude)
Adopted: attack names and tone (TIDE BREAKER, THE TIDE TURNS, THE WHOLE SEA; band names STORM ANSWERS, THE DEEP CALLS, ABYSSAL CROWN, LEVIATHAN WRATH without the apostrophe the font lacks); the 30 step flashing lane or column telegraph plus white flash and shake on the strike (call 1 item 2, call 2 items 1, 7, 11); 32 px water walls with a gap that moves (call 2 items 6, 9); a flashing shrinking ring before spirals (call 2 item 8); rain streaks and a darker field per phase and boss raise then plant (call 2 and 3); band rules from call 3: speed steps up per band (1.0, 1.15, 1.3; Ember suggested 1.5 which I refused as unfair at this box size), shake and flash scale with the band, a different name per band, never more than 4 alive.
Rejected: aimed lanes and aimed droplets (aim is per pattern and would be drops again), jellyfish, crown sprites and 8 px sparks (not distinct enough or too small), hazards from all four sides, a calm second before TALK (no engine hook).
