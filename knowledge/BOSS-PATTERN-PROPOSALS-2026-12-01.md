# Boss pattern proposals, 2026-12-01 (Muse Ember, proposals only, no GML wired)

Drafted by muse-ember-1.0 from the game's own pattern format; numbers are starting points to be tuned with `tools/check_data.py`'s bullet simulation. Contents are unreviewed model output unless marked.

## MORGAN: merged design

PRIMORDIAL PARADOX CAPTAIN MORGAN FIGHT DESIGN

1. Phase 1 STAMP RAIN shape rain pattern officer_stamp_grid with 5 columns at x 72 100 128 156 184 speed 2.4 damage 2 to 3 and ink blots lasting 40 frames that halve heart speed from 2.0 to 1.0 and gaps of 28 pixels with x 128 clear every third wave
2. Phase 1 telegraph HE UNCAPS HIS PEN with pen tip flashing white for 30 frames a 1 pixel white line above each column pen ticking 4 times first stamp landing 45 frames after flash and a sound cue at frame 15
3. Phase 1 TALK trust answer 1 gives plus 25 MERCY and softens officer_stamp speed from 2.4 to 1.6 removing columns at x 72 and x 184
4. Phase 1 speech SIGN HERE. AND HERE. 18 characters
5. Phase 2 CUTLASS LANES shape lanes pattern cutlass_sweep with 3 cutlasses starting at x 0 46 92 and y 20 50 80 moving right at speed 3.0 plus rum_bottle_lob arcs at 45 degrees speed 3.0 wobble 2 pixels shattering into 6 shards with middle lane reversing every 90 frames
6. Phase 2 telegraph cutlass flashes silver for 20 frames red arrow points along each lane rum bottle glows amber for 20 frames cutlass whoosh on beat 3 at 128 BPM
7. Phase 2 TALK trust answer 2 gives plus 25 MERCY total 50 MERCY and softens officer_clipboard count from 8 to 4 and wobble from 3 pixels to 1 pixel at 33 MERCY he drops rum_bottle_lob and his alien speech gains 1 plain English word per line
8. Phase 2 speech YOUR RUM IS EVIDENCE. 21 characters
9. Phase 3 RUM RING shape ring pattern rum_bottle_lob ring with 12 bottles in a circle at center x 70 y 45 radius 35 speed 1.8 every second bottle fake vanishing after 45 frames without damage plus final officer_stamp_grid at speed 2.8 and 3.2 in later waves
10. Phase 3 telegraph rum bottle glows amber for 20 frames ring of white dots marks circle pen telegraphs shorten to 10 frames at 66 MERCY and stamp_grid columns shrink from 5 to 3 at x 100 128 156
11. Phase 3 TALK at 100 MERCY plus final TALK answer unlocks SPARE with SIGN RELEASE healing him to full 28 HP with 0 kills at 0 HP he disintegrates officer_stamp_grid stays at 5 columns speed 2.4 and adds 1 kill and 2 police witnesses and locks Kronos ending path
12. Phase 3 speech STAMPED. FILED. DROWNED. 23 characters

1. Ranked most impressive ideas ink blots that halve heart speed forcing choice of 28 pixel gaps
2. Ranked most impressive ideas pen telegraph with ticks and white lines making bureaucracy horror readable to judges in 3 minutes
3. Ranked most impressive ideas MERCY softening that visibly removes stamp columns and shortens telegraphs so talking changes the bullet fight not just a meter
4. Risk 1 mercy thresholds 33 50 66 and 100 MERCY plus 2 trust answers may confuse players if TALK box answers feel random and need clear hints in 3 line menu text
5. Risk 2 phase 2 lane reversals plus rum arcs plus wobble may exceed NES clarity at 256 by 240 and fairness caps speed 2.0 maximum and slow mode to 1.0 must be enforced
6. Risk 3 fake bottles vanishing after 45 frames and blots lasting 40 frames may read as unfair damage if sound cues at 128 BPM and safe spot at x 128 are not taught before the boss

### morgan: raw brainstorm lists

#### a three phase bullet pattern plan: for each phase give the pattern nam

1. Phase 1 STAMP RAIN: shape rain, five stamps start at x 10, 38, 70, 102, 130 and y 0, speed 2.4, twist is each stamp leaves an ink blot for 60 frames that slows the heart by half.
2. Telegraph: the petty officer lifts his clipboard for 20 frames and a thin white line appears above each column.
3. Phase 2 CUTLASS LANES: shape lanes, three cutlasses start at x 0, 46, 92 and y 20, 50, 80 moving right, speed 3.0, twist is the middle lane reverses direction every 90 frames.
4. Telegraph: the cutlass flashes silver for 20 frames and a red arrow points along each lane.
5. Phase 3 RUM RING: shape ring, twelve bottles start in a circle at center x 70 y 45 radius 35, speed 1.8, twist is every second bottle is fake and vanishes after 45 frames without damage.
6. Telegraph: the rum bottle glows amber for 20 frames and a ring of white dots marks the circle before release.

#### how the TALK and MERCY system should change the fight: which answers s

1. TALK gives +25 MERCY per good answer and +0 per bad or blank answer, with 2 good trust answers reaching 50 MERCY before any ACT is used.
2. Answer 1 softens officer_stamp by cutting stamp speed from 2.4 to 1.6 and removing 2 of 5 columns at x 72 and x 184.
3. Answer 2 softens officer_clipboard by reducing clipboard count from 8 to 4 and cutting wobble from 3 pixels to 1 pixel.
4. At 33 MERCY the boss drops rum_bottle_lob and cutlass_sweep, speed falls from 2.4 to 1.8, and his alien speech gains 1 plain English word per line.
5. At 66 MERCY officer_stamp_grid stops raining, stamp_grid columns shrink from 5 to 3 at x 100, 128 and 156, and pen telegraphs shorten from 20 frames to 10 frames.
6. SPARE unlocks only after 100 MERCY and a final TALK answer, then grants SIGN RELEASE which sets his HP to 28, heals him to full, and ends the fight with 0 kills.
7. Killing him at 0 HP keeps officer_stamp_grid at 5 columns, speed 2.4, and adds 1 kill, 2 police witnesses, and locks the Kronos ending path.

#### five memorable signature attacks that a judge watching a 3 minute vide

1. Phase 1 STAMP RAIN: five columns at x 72, 100, 128, 156, 184, speed 2.4 plus 2.8 plus 3.2, each stamp lands as a blot lasting 60 frames, bullet sprite is a 8 by 8 red stamp with black handle and white paper and blue ink dot.
2. Telegraph: a 1 pixel white line flashes for 20 frames above the target column while the pen ticks 4 times, bullet sprite is a 4 by 12 white pen nib with black shaft and red tip and blue cap.
3. Twist: standing in a blot cuts soul speed from 2.0 to 1.0 per frame, so you must choose the 28 pixel gaps, bullet sprite is a 10 by 10 blue ink blot with black centre and white highlight and red edge.
4. Phase 2 RUM LOB: three bottles arc at 45 degrees with speed 3.0 and wobble 2 pixels, shattering into 6 shards each, bullet sprite is a 8 by 12 green bottle but in NES colours use blue body with black neck and white label and red cork.
5. Finale CUTLASS SWEEP: a horizontal wave crosses at y 120 and y 168 at speed 2.6 with a 30 frame gap, bullet sprite is a 16 by 4 silver cutlass but in NES colours use white blade with black hilt and red guard and blue glint.

#### an accessibility and fairness pass: how to keep the fight beatable for

1. Phase 1 at 28 HP, stamp rain uses columns at x 72, 100, 128, 156 and 184, speed 2.4, gaps are 28 pixels wide so a new player can stand between columns safely.
2. Telegraph: pen tip flashes white for 30 frames, first stamp lands 45 frames after flash, sound cue plays at frame 15 for audio timing.
3. Safe spots: ink blots last 40 frames only, middle gap at x 128 stays clear every third wave, heart moves 2 pixels per frame on keyboard and 3 pixels per frame on gamepad.
4. Mercy path: talk box accepts two trust answers, each good answer adds 25 mercy, spare unlocks at 50 mercy, no timer pressure while typing, wrong answer pauses 60 frames only.
5. Genocide scaling: at 1 kill rum bottle speed plus 0.3, at 3 kills clipboard wobble plus 1, at 5 kills stamps spawn 10 frames faster, damage stays at 2 to 3 always.
6. Fairness caps: player starts each attempt at full HP, retry skips tutorial text in 1 press, boss box is 160 pixels wide with speed 2.0 maximum, slow mode halves speed to 1.0 when toggled.

#### the music and sound cue plan: how bullet events sync to the chiptune, 

1. Music runs at 128 BPM with a 32 bar loop, square lead arpeggio on every eighth note, triangle bass on beats 1 and 3, noise hat on beats 2 and 4.
2. Sync is fixed: pen click at 20 frames before spawn, stamp thud on beat 1, cutlass whoosh on beat 3, spare chime on bar 9.
3. "FORM 27B IN TRIPLICATE."
4. "SIGN HERE. AND HERE."
5. "YOUR RUM IS EVIDENCE."
6. "I AM THE CLIPBOARD."
7. "STAMPED. FILED. DROWNED."
8. "PERCY WILL PAY TAX."

## KONRAD: merged design

KRONOS FIGHT DESIGN 180 HP

Phase 1
1. Pattern name SICKLE RAIN plus STAMP RAIN
2. Shape rain in 5 columns at x 12, 40, 68, 96, 124 and mirrored columns at x 72, 100, 128, 156, 184 with safe gaps at x 58, 114, 142, 170, 198
3. Numbers speed 2.4 plus 0.2 every 30 HP lost from 180, drops leave harvest marks and ink blots for 45 to 60 frames, standing in a blot halves heart speed from 2.0 per frame, heart hitbox shrinks from 12 to 8 pixels on kind TALK answers
4. Telegraph white sickle outline and pen cap flash for 20 frames above each column, box edge ticks, first 90 frames of phase have no attack
5. TALK interaction ask about Southampton rain and Town Quay, kind answer cuts fall speed 2.4 to 1.6 for 3 turns, at 33 percent MERCY columns drop from 5 to 3 every 120 frames
6. Boss speech Harvest time Konrad

Phase 2
1. Pattern name GENERATION WALL plus HOURGLASS SPILL
2. Shape wall with two mirrored markers at x 28 and x 112 and twin walls at y 30 and y 60, second wave drops sand bullets from x 88 and x 168 splitting into 4 grains at y 120, plus golden apples homing at speed 1.6 for 90 frames
3. Numbers speed 3.0 rising to 3.8, sand speed 3.1, markers start at 2.0 in fair mode rising 0.3 every 10 seconds, gap width 28 centered at x 70, on blooded route both markers must survive and a marker hitting a wall takes 1 damage and speeds up, patterns stay mirrored and never overlap, centre x 128 stays clear for 45 frames each cycle
4. Telegraph both markers glow gold and amber flash 30 frames before speed rise, mirrored line shows exact gap, spawn on beat 1 and beat 3 at 140 BPM with one beat 26 frames and one bar 103 frames
5. TALK interaction ask who taught him to hold the sickle, naming his dad adds 25 MERCY and drops mirror speed 2.8 to 2.0, ask for a harvest year, correct memory of grandmother or seed sowing lowers sweep speed 3.0 to 2.0 for 3 turns
6. Boss speech I am your yesterday

Phase 3
1. Pattern name ANCESTRY SPIRAL plus SICKLE STORM plus CUT THE TIDE
2. Shape spiral one sickle bullet from x 70 y 45, 12 sickles spiralling outward, final wave 20 bullets in a full circle repeated mirrored
3. Numbers speed 3.2 angle increases 4 degrees per frame with wobble 6, reversal every 120 frames with acceleration plus 0.02 per reversal, storm speed 2.8 for 180 frames respawning at centre every 60 frames, final wave speed 3.8 then 4.2 leaving 30 frame black trail, reap sweep speed 2.0 stepping down 40 pixels every 45 frames in phase 1 style finale
4. Telegraph Kronos ancestor silhouette flashes behind box for 20 frames, rotating arrow marks next reversal direction, white flash and yellow spark trail 8 frames, square click 28 and noise hat 12 on spawn with squeak up 2 semitones per phase
5. TALK interaction at 66 percent MERCY Kronos lowers sickle, patterns stop accelerating and wobble falls 3 to 0, spare only action GENEALOGY HUG for 120 frames heart cannot move, MERCY fills to 100 and Kronos walks away alive, kill path disintegrates Kronos counting as kill changing route to prison cutscene and Kronos ending
6. Boss speech End me. Become me.

Scaling and fairness
1. 0 kills speed stays 2.4 telegraph 20 frames HP 180
2. 1 to 4 kills speed rises to 3.0 telegraph drops to 14 frames
3. 5 or more kills speed rises to 3.8 telegraph drops to 10 frames matching police bolt speed 3.8
4. All prompts lock to 28 columns by 3 lines

Most impressive ideas ranked
1. Both mirrored markers must survive on blooded route turning escort into bullet hell
2. GENEALOGY HUG spare only action where heart stops and Konrad is embraced
3. Harvest marks and ink blots blocking movement forcing route planning under rain

Risks ranked
1. Spiral reversal plus acceleration plus wobble may become unreadable at speed 3.8 for new players
2. TALK answers via muse spark 1.3 may be slow or obscure causing MERCY stalls mid phase
3. Phase 2 wall plus splitting sand plus homing apples together may overlap telegraphs and hide safe gaps

### konrad: raw brainstorm lists

#### a three phase bullet pattern plan: for each phase give the pattern nam

1. Phase 1 SICKLE RAIN: shape rain, five drops at x 12, 40, 68, 96, 124 y 4, speed 2.4 plus 0.2 every 30 HP lost from 180, twist each drop leaves a harvest mark for 45 frames that blocks movement.
2. Telegraph: a white sickle outline flashes at each column for 20 frames before each drop falls and the box edge ticks.
3. Phase 2 GENERATION WALL: shape wall, two mirrored markers at x 28 and x 112 y 10 with twin walls at y 30 and y 60, speed 3.0 rising to 3.8, twist on the blooded route both markers must survive and if one hits a wall it takes 1 damage and speeds up.
4. Telegraph: both markers glow gold 20 frames early and a mirrored line shows the exact gap of width 28 centered at x 70.
5. Phase 3 ANCESTRY SPIRAL: shape spiral, one sickle bullet starts at x 70 y 45, speed 3.2, angle increases 4 degrees per frame with wobble 6, twist the spiral reverses direction every 120 frames and acceleration adds 0.02 per reversal.
6. Telegraph: a Kronos ancestor silhouette flashes behind the box for 20 frames and a rotating arrow marks the next reversal direction.

#### how the TALK and MERCY system should change the fight: which answers s

1. TALK prompt asks Konrad for a harvest year, a correct memory of grandmother or seed sowing lowers SICKLE SWEEP speed from 3.0 to 2.0 for 3 turns.
2. TALK prompt asks about Southampton rain and Town Quay, a kind answer cuts TIME MARKER fall speed from 2.4 to 1.6 and shrinks marker hitbox from 12 to 8 pixels.
3. TALK prompt asks who taught him to hold the sickle, naming his dad adds 25 MERCY and turns PHASE 2 mirror markers from 2.8 speed to 2.0 speed.
4. At 33 percent MERCY Kronos pauses 90 frames, red eyes dim, and STAMP RAIN drops from 5 columns to 3 columns every 120 frames.
5. At 66 percent MERCY Kronos lowers sickle, marks time only above Konrad, and bullet patterns stop accelerating and wobble falls from 3 to 0.
6. Spare only action: GENEALOGY HUG, Konrad steps forward for 120 frames, heart cannot move, Kronos embraces him, MERCY fills to 100 and Kronos walks away alive.

#### five memorable signature attacks that a judge watching a 3 minute vide

1. Phase 1 HARVEST REAP: three sickle bullets sweep left to right at speed 2.0 stepping down 40 pixels every 45 frames, sprites are white sickle with black outline and red cutting edge plus yellow spark trail of 8 frames.
2. Phase 2 HOURGLASS SPILL: two mirrored markers drop sand bullets at speed 3.1 from x 88 and x 168 that split into four grains at y 120, sprites are black grains with white highlight and yellow sand core on red glass.
3. Phase 2 GENERATIONS EAT: golden apple bullets home at speed 1.6 for 90 frames then stop above the heart, sprites are yellow apples with black stem and red shine and white bite at pixel 3.
4. Phase 3 SICKLE STORM: twelve sickles spiral outward at speed 2.8 with wobble 6 and accel 0.02 for 180 frames, sprites are red sickles with white flash on black disc and yellow tip that respawns at center every 60 frames.
5. Phase 3 CUT THE TIDE: final wave fires 20 scythe bullets at speed 3.8 in a full circle then repeats mirrored at speed 4.2, sprites are white scythes with red blades and black handles and yellow sparks that leave a 30 frame black trail.

#### an accessibility and fairness pass: how to keep the fight beatable for

1. Phase 1 STAMP RAIN: five columns at x 72, 100, 128, 156, 184, speed 2.4, stamps leave an ink blot that stays 60 frames.
2. Telegraph: the pen cap flashes white for 20 frames above each column, then presses for 6 frames before the stamp drops.
3. Safe spots: the gaps at x 58, 114, 142, 170 and 198 are 14 pixels wide, so a new player can park between columns without moving.
4. Twist: a blot you stand in slows you by half, so fill the gaps early and let one column land on empty ground.
5. Phase 2 HOURGLASS: two mirrored markers start at speed 2.0 and rise by 0.3 every 10 seconds, with a 30 frame amber flash before each speed rise.
6. Phase 3 SICKLE: on the blooded route both markers must survive, so their patterns stay mirrored and never overlap, and the centre x 128 stays clear for 45 frames each cycle.
7. Scale with kill count: at 0 kills speed stays at 2.4 and HP stays at 180, at 1 to 4 kills speed rises to 3.0 and telegraph drops to 14 frames, at 5 or more kills speed rises to 3.8 and telegraph drops to 10 frames.
8. Fairness: the fight box locks to 28 columns by 3 lines for all prompts, the heart moves at 2.0 pixels per frame on a controller held at D pad, and the first 90 frames of each phase have no attack so a new player can read the room.

#### the music and sound cue plan: how bullet events sync to the chiptune, 

1. Music runs at 140 BPM with a 60 frames per second clock, so one beat is 26 frames, one bar is 103 frames, and the bass kicks on frames 1 and 53 of every bar.
2. Bullet spawns land on beat 1 and beat 3, marker speed rises from 2.0 in phase 1 to 2.8 in phase 2 to 3.6 in phase 3, and each spawn plays square click 28, noise hat 12, and a marker squeak pitched up 2 semitones per phase.
3. "You reap what I sowed."
4. "Your father eats you."
5. "Harvest time, Konrad."
6. "I am your yesterday."
7. "Time cuts every throat."
8. "End me. Become me."
