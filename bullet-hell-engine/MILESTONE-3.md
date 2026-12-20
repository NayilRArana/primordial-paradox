# Section 1. Task Description

**Milestone 3: Bosses worth remembering**

## 1. Background

Primordial Paradox is our 8-bit game.
Every battle has a heart in a box.
You dodge what the enemy throws.
Milestone 1 built an engine we trust.
Milestone 2 made the fights fun.
Most big bosses had no fight yet.
Milestone 3 builds those fights.
Each boss tests one kind of fight.
Konrad tests all three kinds together.

## 2. What we got done

- Replays held up first. One recording plays back the same fight. Tick for tick. Every time. Status: done.
- A boss maker joins the Python side. I describe a boss. It builds attacks. Unfair ones get thrown out. Bots try the rest. I pick what stays. Status: done.
- Uriell came first. The reincarnation of Ouranos. Old man, hidden blade. Planets and black holes. Status: done as a first draft to play.
- Konrad runs through the fight kinds. Time bending brings old moves back. Kill or spare paths end differently. Status: done.
- Atlas holds the ceiling up. Prometheus rides loose chains. The two Titans share one prison. Every player learns shield and rails. Status: done.
- Morgan leaps with his bottle. He swings, pours, drinks. Then the box floods and burns. Status: done, retuned after play.
- The rest were test fights. Joke fights for trying systems. Mika snapping and leaving was one. Status: done.
- Attacks switch kinds mid fight. A warning shows first. Slashes cut across the screen. Status: done.
- Top tier NES sound came in. Real chiptune loops, close to Shovel Knight. Every boss has a song. I pick the battle song. Status: done.
- Z powers got balanced. Tap flashes. Hold aims. Cooldowns came down. Percy hits harder. Status: done.
- Slowed time lands properly. The voiced ZA WARUDO shout carries it. Each power has its own sound. Status: done.
- GML and Python now inter operate. Python proves. GML plays. Dev speed went up a lot. Status: done.
- Fighters look like themselves. The heart wears its owner clothes. Atlas stands boss sized. Status: done.
- One tangent stayed on purpose. A star boss. WHO GDDMN KNOWS. One line only. Status: done.

## 3. Carried over to the next milestone

- Maps and story scenes around the fights.
- More bosses from the boss maker.
- The GameMaker run and full playthroughs.

# Section 2. How we judged that the task was complete

How we will judge each question follows here.

**Question**

Does it work in the real game?

**How we judged it**

Automatic tests run in the submitted folder.
The GameMaker check exists for the real game.

**How you can check**

Run pytest in the engine folder.
Open `gamemaker/BulletEngineCheck.yyp`. Look for PASS.

**Where we are now**

174 tests pass. 6 fail. 21 skip.
The failures are named below in the summary.
The GameMaker run still needs the owner PC.

---

**Question**

Is it fair?

**How we judged it**

A dodge must exist for every attack.
No power gets used while proving it.

**How you can check**

Run the prove check.
Change one bullet. Run it again. It must complain.

**Where we are now**

144 attacks are listed by the engine.
Proofs cover the patterns that replay clean.
Two army attacks still wait on regenerated proofs.

---

**Question**

Do the fights work start to finish?

**How we judged it**

Bots play whole fights.
Nothing crashes. Nothing gets stuck.
Killing and sparing both get reached.

**How you can check**

Run the fights tests.
They build fights and play them in Node.

**Where we are now**

7 fights tests pass.
Percy fights end won and spared.
Boss playthroughs by hand still wait.

---

**Question**

Did we miss anything?

**How we judged it**

Reviews hunt for real faults.
Seeded mistakes test the reviewer.
Every real find gets fixed or carried over.

**How you can check**

Read the review notes.
Try to break a fight yourself.

**Where we are now**

Four faults got found and fixed.
Hail warnings and mercy pacing were two.
The rest are listed as carried over.

---

**Question**

Is it fun?

**How we judged it**

I play each boss.
I retune what drags.
Music and sound carry the fight.

**How you can check**

Play the bosses.
Ask if you would fight again.

**Where we are now**

Morgan got cut down after play.
Zander flash became the favourite.
Full playthroughs still wait for hands on time.
