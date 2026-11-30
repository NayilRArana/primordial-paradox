# LEVEL-DESIGN-PLAYBOOK: JRPG maps that read and flow

Card LD-1 (t_bf88c8d3), the research half. Written 2026-10-27 for Primordial Paradox, a NES-styled JRPG on GameMaker (GML). Frame: 256 by 240 base resolution at 16 by 16 tiles, so one screen is 16 tiles wide and 15 tiles tall, art direction style B, free 8 direction movement with wall sliding, visible enemies that open battle in the same map. Every checklist line carries a source tag; tags resolve with author, year and link in the SOURCES section at the bottom. Lines marked "our decision" are this project's call, not a source. No passage is quoted at length from any game or book.

The goal is one sentence: make every map read at a glance and flow on foot, so the redesign fixes the jank instead of papering over it.

## 1. Classic craft: how the greats build overworlds, towns and interiors

### 1.1 The screen is the unit; one screen, one idea
- [ ] Build each room or screen around a single idea and stop. Undertale and Deltarune are short rooms with one idea each, puzzle rooms treated as jokes, and save points as breathing points [L4] [L5]. At 16 by 15 tiles a screen holds exactly one idea before it scrolls; a screen with two ideas is two screens pretending to be one.
- [ ] Save points are the punctuation. Deltarune leans on save points as the room's resting beat [L5]. Our decision: put one save or rest marker at the entry or the far end of every scene in the demo route, never mid-corridor.
- [ ] Do not let the mood drift. Toby Fox kept Deltarune's optional gags and RPG encounters inside a platforming stretch because "this kept the mood from drifting too far from the main game" [L5]. Every room should still feel like the same game.

### 1.2 Landmarks and sightlines
- [ ] Give every screen a landmark the player can see from where they enter. Kevin Lynch defines a landmark as a point of reference the observer cannot enter: a building, sign, or distinctive feature [L11]. Scott Rogers calls the same thing a "weenie", the visible goal that draws a guest through the park [L15].
- [ ] A wide space needs a landmark visible from arrival. Measured across sixteen Pokemon towns, a town wider than about two screens needs a landmark the player can see the moment they walk in, because the handheld only shows about 7 cells either side of the player [L8]. Our 16 tile wide screen is the same constraint: anything wider than two screens needs a landmark on the entry view.
- [ ] Place the landmark at the end of the sight line, not in the middle of the walk. Rogers: light and a visible destination pull the player forward [L15].

### 1.3 Critical path versus optional space
- [ ] Separate the critical path from optional space with a consistent visual language. Dan Taylor: the player should always know where to go, which is a matter of light, geometry, colour and animation, not written instructions [L14].
- [ ] Keep the critical path short and nearly straight; keep the long way round for a few doors. In Pokemon towns the median walk from entry to a door is exactly the straight line in half the towns measured, and the long way round is saved for a handful of doors in the bigger cities [L8].
- [ ] Optional space must pay. Rogers: if the player spends time exploring, there should be a reward [L15]. Taylor: hidden side paths add depth and replayability, but only when they are clearly called out as optional [L14].
- [ ] A dead end exists to hold a reason to be there, not to punish. Our decision, drawn from the same rule: every dead end on the demo route gets a reward or a story beat or it gets opened up.

### 1.4 Gating and signposting
- [ ] Gate progress with items and doors, not with guesses. A Link to the Past established the lock and key dungeon: the path is cut by locked doors and obstacles and the player untangles the knot one key at a time [L9].
- [ ] Signpost a door on its own row. In all sixteen Pokemon towns every Centre and Mart wall sign stands on the same row as its door, one or two cells to the right [L8].
- [ ] Routes should have one clear direction and a consistent width. The Pokemon fan mapping canon: routes should not be a maze, and the passable width should stay roughly the same instead of dropping from 7 tiles to a 1 tile hole [L10].

### 1.5 NPC density and placement
- [ ] Put movement in towns, not statues. Shigesato Itoi made Mother 2's characters "move around a lot more" because it is the cheapest signal that a town is alive [L1].
- [ ] Density is a city's trick, not a village's. Goldenrod fakes density with about 45 doorless houses against 12 with doors; a village sized town with doorless filler only adds doors that do not open [L8]. Our demo is village scale, so keep every house enterable or cut it.
- [ ] Do not clog the path with NPCs. A moving NPC adds life, but a one tile wide corridor with an NPC in it is a collision snag (section 4, rule 7).

### 1.6 Secrets
- [ ] Reward curiosity with a gift that helps the route. Kanto Route 1 is designed to be backtracked and carries a gift Potion to heal the starter; the ledge teaches one way travel on the way out [L10].
- [ ] A secret reads because it is off the critical path and the path tells you so. Taylor: risk/reward paths are called out by the visual language, like a bright barricade on a shortcut [L14].

### 1.7 Pacing between talk, walk and fight
- [ ] Alternate the three verbs and never let two fights or two walks run together. Chrono Trigger's design goal was smooth area to area flow with no separate battlefield [L2]; the 16 bit Final Fantasy games treat a dungeon as a sequence of set pieces that lead to a scene or a boss [L3].
- [ ] Stage a fight as a scene, not a menu pop. Chrono Trigger's Active Time Event system frames a fight as "a play on stage" [L2]. Our decision: the two demo fights (tutorial and Percy) get a beat before and after, in place on the map.
- [ ] Follow Nintendo's four step for any new mechanic: introduce it safe, develop it with mild stakes, twist it, then test mastery (section 2.3) [L13].

### 1.8 Transitions
- [ ] Choose the overhead view for a sense of place, not a first person box. Itoi chose Mother 2's overhead view to "better capture that feeling of being in a location" [L1].
- [ ] A door transition must land the player facing open space, on a walkable tile, and the pair must be symmetric (section 4, rule 5). Measured towns keep the fast travel point exactly one cell from the door [L8]; the same discipline applies to every warp.

## 2. Theory

### 2.1 Kevin Lynch: paths, edges, districts, nodes, landmarks
Lynch's five elements from The Image of the City (1960) map one to one onto a JRPG map [L11]:
- [ ] Paths are the channels the player moves along: the street, the corridor, the route. They arrange movement between spaces.
- [ ] Edges are the boundaries: the shore, the wall, the treeline. In a tile map an edge is the transition between walkable and blocked, and it should read instantly (section 4, rule 6).
- [ ] Districts are medium to large areas with a common identity: the harbour, the high street, the residential quarter. Give each district a shared palette and tile family so the player feels the change.
- [ ] Nodes are the foci the player enters: the plaza, the junction, the dock. A good node is unique and intensifies the surrounding character. Lynch: "the most successful node seemed both to be unique in some way and at the same time to intensify some surrounding characteristic" [L11].
- [ ] Landmarks are points of reference the player cannot enter: the ship's mast, the town hall, the sign. At least one aspect of a landmark is unique in its context.

### 2.2 Christopher Totten: the architectural approach
Totten's An Architectural Approach to Level Design (2014, second edition 2019, third edition 2025) reads level design through architecture [L12]:
- [ ] Design for the three architectural requirements: functional requirements (the space works), usability (the player can read and use it), and delight (the space is worth being in) [L12].
- [ ] Use sight lines deliberately. Totten traces the architectural history of sight lines as a way to lead the eye and the player [L12].
- [ ] Build the tutorial as a space, not a text box. Totten covers how to build interesting tutorial levels that teach through the space [L12].
- [ ] Keep player focus even when a machine helps generate. Totten's second edition addresses "how to use computer generated level design systems without losing the player focused design of handmade levels" [L12]. That is the exact rule for section 3: use the tool for the busywork, keep the human for the focus.

### 2.3 Nintendo's four step (kishotenketsu)
Koichi Hayashida, director of Super Mario 3D Land and World, describes the four part structure Nintendo uses for levels, borrowed from four panel comics and Chinese poetry [L13]:
- [ ] Step 1, introduce (ki): show the mechanic in a safe context, no risk.
- [ ] Step 2, develop (shou): the same mechanic with mild stakes.
- [ ] Step 3, twist (ten): something unexpected that makes the player rethink the mechanic. Hayashida: "something crazy happens that makes you think about it in a way you weren't expecting" [L13].
- [ ] Step 4, conclude (ketsu): a final test of mastery.
Miyamoto's framing, per Hayashida, is to always ask what the denouement and the twist will be [L13]. Repeat the four steps for every mechanic the demo shows.

### 2.4 Dan Taylor's ten principles
Dan Taylor's Ten Principles for Good Level Design (GDC 2013) is the concise manifesto [L14]:
- [ ] Fun to navigate: observational (surveying), strategic (planning), navigational (traversing) all matter; a consistent visual language guides the critical path.
- [ ] Does not rely on words to tell the story: explicit, implicit and emergent narrative; the environment tells most of it.
- [ ] Always tells the player what to do, never how: clear objectives, multiple approaches.
- [ ] Constantly teaches: each level introduces, showcases or subverts a key mechanic (the Zelda model: each room teaches a new way to use the item, the boss tests it).
- [ ] Surprising: set an expectation, then subvert it, instead of a monotone rollercoaster.
- [ ] Easy, medium and hard: design a basic path plus clearly called out high risk/reward paths, so difficulty is chosen by playing.
- [ ] Efficient: modular, reusable, mechanic driven encounters strung together.
- [ ] Creates emotion: the finale is emotional.
- [ ] Driven by mechanics: the level is a gameplay delivery system; topology and architecture exist to showcase the mechanics.
- [ ] Sells itself in the first five seconds: the first impression of a space must read instantly.

### 2.5 GDC talks on adventure maps
- [ ] Scott Rogers, Everything I Learned About Level Design I Learned From Disneyland (GDC 2009): treat the world map as a park map that gives the player destinations before they arrive; use "weenies" (visible goals), lighting to guide, themed reuse of props, and four player goals (survive, explore, learn, moral choice) [L15].
- [ ] Mark Brown's Boss Keys series does for adventure maps what a GDC talk does for a genre: A Link to the Past's dungeons split into lock and key (untangle a knot of locked doors), puzzle box (manipulate the architecture itself), and simple linear, and the best rooms teach layout and reward forward thinking [L9].

## 3. Latest research: procedural and learned level tools

### 3.1 PCGML: learned generation
Procedural Content Generation via Machine Learning trains a model on existing content and has it emit new content. The survey defines the field and notes it is suited not only to generation but to "repair, critique, and content analysis because of its focus on modeling existing content" [L16].
- [ ] Good for a hackathon: a critique or repair model that flags a map against learned norms. Cheap to run, no new content to clean up.
- [ ] Not good for a hackathon: training a generator from a handful of maps. The survey's first open problem is "learning from small datasets" [L16]; nine days and a few rooms is not enough data.

### 3.2 Wave Function Collapse
Wave Function Collapse (Maxim Gumin, 2016) generates a tilemap from one example by propagating local constraints, producing output that is locally similar to the input [L17].
- [ ] Good for: drafting interior fill and repeating scenery (walls, floors, grass) that must look coherent, given one reference tile sheet.
- [ ] Not good for: hand authored critical paths, landmarks or signposted exits. WFC produces local similarity, not authored intent, and a map's meaning is authored intent (section 4 rules 1 to 3).

### 3.3 Quality diversity: MAP-Elites and friends
MAP-Elites (Mouret and Clune, 2015) illuminates a search space by keeping the highest performing solution in each cell of a user chosen feature space, returning a diverse set of high performers instead of one optimum [L18].
- [ ] Illuminating Mario applies MAP-Elites and CMA-ME to the latent space of a GAN to pull out levels that vary along gameplay measures a designer chooses [L19].
- [ ] Blend-Elites runs MAP-Elites in a VAE latent space to generate and blend levels across games [L24].
- [ ] Good for a hackathon: if you already have a generator and a cheap fitness function (playability, tile count, path length), MAP-Elites turns it into a palette of distinct candidate maps to pick from. The value is the map of options, not the single best.
- [ ] Not good for: greenfield authoring. Quality diversity needs an objective you can compute, and section 4 rules 1 to 3 (landmarks, signposts, pacing) are hard to encode as a fitness function in nine days.

### 3.4 LLM generation: MarioGPT
MarioGPT (Sudhakaran et al., 2023) fine tunes a GPT2 model to emit Super Mario Bros levels as text, promptable by natural language, and reports about 88 percent of generated levels are playable [L20].
- [ ] Good for: promptable prototyping, a fast first pass at a layout from a sentence like "a harbour with a long quay and one market stall".
- [ ] Not good for: shipping the demo. 88 percent playable means 12 percent are not, and playability is not fun; a text to level model does not place landmarks or signpost exits (section 4). Treat its output as a sketch to redraw.

### 3.5 Automated playtesting agents
Procedural personas (Holmgard, Green, Liapis, Togelius, 2019) run Monte Carlo Tree Search with evolved heuristics to act as synthetic playtesters, one archetype each (runner, monster killer, treasure collector, completionist), to evaluate levels without humans [L21].
- [ ] Good for: the LD-3 walker bot. A runner persona that walks the demo route and reports stuck frames and unreachable tiles is exactly the collision check in section 4 rule 4. Personas are cheap and give a repeatable regression check.
- [ ] Not good for: judging whether a map feels good. Personas measure reachability and behaviour, not delight; the survey's own scope is playability, not fun [L21].

### 3.6 Heatmaps and path metrics
Heatmaps are density maps of a variable (movement, deaths, pickups) over the level, used across the industry to spot problem areas [L22]. Dendrogram visualization (Feltwell et al., CHI PLAY 2015) clusters heatmaps so a designer can find outliers, like a group of players blocked by an obstacle [L22].
- [ ] Good for a hackathon: record the walker's path and render a heatmap to confirm the critical path is what you designed. An empty corner on the heatmap is wasted space; a hot spot that is not a point of interest is a snag or a confusing dead end.
- [ ] Not good for: judging pacing from a single session. Heatmaps need many traces to be meaningful; one walker gives you a line, not a distribution [L22].

### 3.7 The 9 day verdict
- [ ] Worth it: Wave Function Collapse for interior fill, a walker persona for collision and route checks, and a heatmap over the walker's path to confirm flow. All three run from files we already have.
- [ ] Skip: training a PCGML generator, running MAP-Elites, or fine tuning an LLM. Each needs data or a fitness function the demo cannot supply in nine days, and each produces content that still needs a human to place the landmarks and signposts the rules below require. The leanest version wins [L23].

## 4. Rules a tool can check

Frame: one screen is 256 by 240 pixels, which is 16 by 15 tiles at 16 by 16 pixels a tile. Movement is about four steps per tile (the project's own tile measure). Distances below are in tiles, walkable cells on the 16 by 16 grid. Each rule names a threshold and a test idea; a checker (tools/map_audit.py or a new tools/level_rules.py) should implement the test and report a count, never a vibe.

### Rule 1. Longest walk without a point of interest
- Threshold: on the critical path, every walkable tile is within 8 tiles (half a screen) of a point of interest (door, NPC, sign, item, save point, transition, encounter trigger), and no two adjacent points of interest are more than 15 tiles (one full screen) apart.
- Why: Pokemon towns put the first door 5 to 17 cells in, median 12, and never make the player drone across empty space [L8]; a weenie should be visible within one screen [L15].
- Test: flag every POI tile in the tile class data, run a breadth first search from each POI, and assert the maximum distance from any critical path tile to its nearest POI is at most 8. Report the single longest walk and its location.

### Rule 2. Landmarks per screen
- Threshold: at least one landmark tile is visible from the entry of every screen the critical path crosses, where a landmark is a tile marked with a unique structure or colour and not occluded from the entry tile.
- Why: Lynch's landmarks are points of reference [L11]; a town wider than about two screens needs a landmark visible from arrival [L8]; the weenie pulls the player forward [L15].
- Test: for each 16 by 15 viewport along the critical path, count tiles flagged landmark in the map data that have a clear line of sight from the viewport's entry tile; assert the count is at least 1.

### Rule 3. Exits visible or signposted
- Threshold: every door or transition either lies within the 16 by 15 view from the tile where the path last turns toward it, or has a sign tile within 2 tiles of it on the same row.
- Why: Pokemon wall signs stand on the door's own row [L8]; signposting replaces guessing [L10]; the player is always told what to do [L14].
- Test: for each door in the warp events, check for a sign tile within 2 tiles on the same row, else check the door is inside the viewport of the nearest preceding path node; assert every door passes one of the two.

### Rule 4. No collision snags
Three sub rules, each with its own threshold and test.
- 4a. Reachability. Threshold: zero unreachable walkable tiles. Test: flood fill from every entry tile; assert the reachable set equals the full walkable set.
- 4b. No single tile gaps. Threshold: zero pinch tiles on the critical path, where a pinch tile is a walkable tile that has fewer than 2 walkable neighbours or sits in a corridor exactly 1 tile wide. Why: the measured floor is 2 cells wide at the narrowest, for legibility and to let two figures pass [L8]; route width should stay consistent [L10]. Test: for each critical path tile count walkable orthogonal neighbours and corridor width; assert no tile triggers the pinch definition.
- 4c. Corners slide. Threshold: zero stuck frames on any concave corner. Why: the game ships free movement with wall sliding, and breaking it is a must-not (LD-3). Test: a walker bot presses a diagonal input into every concave corner and asserts the player's tile changes on every frame; report any stuck frame.

### Rule 5. Doors and transitions consistent
- Threshold: zero mismatched door pairs. A door pair passes when the warp out lands on a walkable tile, the tile in front of that landing is walkable, and the pair is symmetric (A to B lands where B to A departs, and vice versa).
- Why: measured towns keep the fast travel point exactly one cell from the door [L8]; a transition that lands facing a wall reads as a bug.
- Test: enumerate every door pair from the map data, run the three checks, and report the count of mismatches; assert it is zero.

### Rule 6. Tile meaning readable at a glance
- Threshold: zero blocked tiles that a player could mistake for walkable, meaning every blocked tile adjacent to a walkable tile differs from it in silhouette (an outline or shape change) or in palette role (a different 2C02 subpalette), not just a subtle colour shift.
- Why: Taylor's visual language separates walkable from blocked without words [L14]; Totten's usability means the space reads before it is tried [L12]; the project's own RULE 0 makes contrast measurable.
- Test: for each blocked tile adjacent to a walkable tile, compare its collision class and palette role to the neighbour; assert at least one differs; report the count of ambiguous pairs.

### Rule 7. NPC and encounter spacing
- Threshold: no two interactive NPC or visible enemy trigger cells within 2 tiles of each other on the same screen, no trigger cell in a 1 tile wide corridor, and every visible enemy is visible for at least 4 tiles of clear line of sight before its trigger.
- Why: Chrono Trigger's visible enemies exist so a fight never ambushes the player unseen [L2]; moving NPCs add life but must not clog a path [L1].
- Test: compute pairwise distances between all trigger cells, assert at least 2 tiles; assert no trigger cell overlaps a rule 4b pinch tile; trace the approach to each enemy trigger and assert 4 tiles of clear line of sight.

### Our decisions in this section
The exact numbers in rules 1, 2, 3, 4b, 6 and 7 are this project's thresholds, set from the measured values the sources give (8 and 15 tiles from the Pokemon first door range and one screen, 2 tiles from the town width floor, 4 tiles from a 16 tile wide view), not quoted from any source. They are meant to be tuned by the LD-2 audit against the real maps.

## 5. The skill

The same rules, compressed, live as a short skill in both the gamedev and testing profiles, each pointing back to this playbook:
- C:\Users\naran\AppData\Local\hermes\profiles\gamedev\skills\level-design\SKILL.md
- C:\Users\naran\AppData\Local\hermes\profiles\testing\skills\level-design\SKILL.md

## SOURCES

Read date 2026-10-27 unless stated. Tags L1 to L24 are the ones this playbook cites.

Classic craft

| Tag | Source | Author or studio | Year | Link |
| --- | --- | --- | --- | --- |
| L1 | Earthbound 1994 Developer Interview | Shigesato Itoi (translated by shmuplations) | 1994 | https://shmuplations.com/earthbound/ |
| L2 | Chrono Trigger 1994/95 Developer Interviews | Sakaguchi, Horii, Kato, Higuchi (shmuplations) | 1994-1995 | https://shmuplations.com/chronotrigger/ |
| L3 | Final Fantasy VI 1994 Developer Interview | Oota, Takahashi et al. (shmuplations) | 1994 | https://shmuplations.com/ff6/ |
| L4 | Toby Fox Undertale DEV 2 DEV interview | Toby Fox, interviewed by Nathan Grayson | 2013 | https://meloshantani.wordpress.com/2013/05/25/toby-foxs-undertale-dev-2-dev-interview-1/ |
| L5 | Deltarune Chapter 5 thoughts | Toby Fox (fangamer) | 2025 | https://toby.fangamer.com/interviews/chapter5/ |
| L6 | Sea of Stars press kit | Sabotage Studio | 2023 | https://sabotagestudio.com/presskits/sea-of-stars/ |
| L7 | Chained Echoes solo dev interview | Matthias Linda (Game Developer) | 2023 | https://www.gamedeveloper.com/production/matthias-linda-s-seven-year-quest-to-make-retro-jrpg-chained-echoes |
| L8 | Pixel-Art Town Layout: Pallet to Pelican Town, Measured | Blake Crosley | 2026 | https://blakecrosley.com/blog/pixel-art-towns-on-iphone |
| L9 | Boss Keys: A Link to the Past's dungeon design | Mark Brown (Game Maker's Toolkit) | 2016 | https://youtube.com/watch?v=ouO1R6vFDBo |
| L10 | Pokemon fangame mapping tutorials: routes and cities | PokeCommunity Daily | 2016-2017 | https://daily.pokecommunity.com/2017/09/14/fangame-tutorials-mapping-routes/ |

Theory

| Tag | Source | Author or studio | Year | Link |
| --- | --- | --- | --- | --- |
| L11 | The Image of the City | Kevin Lynch | 1960 | https://en.wikipedia.org/wiki/The_Image_of_the_City |
| L12 | An Architectural Approach to Level Design | Christopher W. Totten | 2014 (2nd 2019, 3rd 2025) | https://www.routledge.com/An-Architectural-Approach-to-Level-Design/Totten/p/book/9781003863205 |
| L13 | Nintendo's kishotenketsu level design | Koichi Hayashida (via Eurogamer) | 2015 | https://www.eurogamer.net/how-nintendos-best-mario-levels-were-structured-using-chinese-poetry |
| L14 | Ten Principles for Good Level Design | Dan Taylor (Square Enix Montreal, GDC) | 2013 | https://www.gamedeveloper.com/design/video-the-ten-principles-for-better-level-design |
| L15 | Everything I Learned About Level Design I Learned From Disneyland | Scott Rogers (GDC) | 2009 | https://www.gamedeveloper.com/design/video-everything-i-learned-about-level-design-i-learned-from-disneyland |

Latest research

| Tag | Source | Author or studio | Year | Link |
| --- | --- | --- | --- | --- |
| L16 | Procedural Content Generation via Machine Learning (PCGML) | Summerville, Snodgrass, Guzdial, Holmgard, Hoover, Isaksen, Nealen, Togelius | 2018 | https://arxiv.org/abs/1702.00539 |
| L17 | Wave Function Collapse algorithm | Maxim Gumin | 2016 | https://github.com/mxgmn/WaveFunctionCollapse |
| L18 | Illuminating search spaces by mapping elites (MAP-Elites) | Jean-Baptiste Mouret and Jeff Clune | 2015 | https://arxiv.org/abs/1504.04909 |
| L19 | Illuminating Mario Scenes in the Latent Space of a Generative Adversarial Network | Fontaine, Liu, Khalifa, Modi, Togelius, Hoover, Nikolaidis | 2020 | https://arxiv.org/abs/2007.05674 |
| L20 | MarioGPT: Open-Ended Text2Level Generation through Large Language Models | Sudhakaran et al. | 2023 | https://arxiv.org/abs/2302.05981 |
| L21 | Automated Playtesting with Procedural Personas through MCTS with Evolved Heuristics | Holmgard, Cerny Green, Liapis, Togelius | 2019 | https://arxiv.org/abs/1802.06881 |
| L22 | Dendrogram Visualization as a Game Design Tool | Feltwell, Cielniak, Dickinson, Kirman, Lawson | 2015 | https://dl.acm.org/doi/10.1145/2793107.2810284 |
| L23 | Sea of Stars creative director interview | Thierry Boulanger (God is a Geek) | 2024 | https://godisageek.com/2023/10/interview-with-sea-of-stars-creative-director-thierry-boulanger/ |
| L24 | Generating and Blending Game Levels via Quality-Diversity in the Latent Space of a Variational Autoencoder | Anurag Sarkar and Seth Cooper | 2021 | https://arxiv.org/abs/2102.12463 |

Counts
- 24 distinct sources (L1 to L24).
- 9 dated 2020 or later: L5 (2025), L6 (2023), L7 (2023), L8 (2026), L12 (3rd edition 2025), L19 (2020), L20 (2023), L23 (2024), L24 (2021).
- Requirement was at least 20 sources with at least 6 dated 2020 or later. Both met.

LOOKS (Nayil 2026-10-27): this playbook says how a map must WALK; knowledge\MAP-STYLE-GUIDE.md says how it must LOOK and which parts it is built from (rectangular buildings with roof, wall and door, fixed street widths, designed shores, one landmark per screen). Read both before touching a map.
