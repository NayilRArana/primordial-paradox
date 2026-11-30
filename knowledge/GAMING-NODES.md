# Gaming nodes: which bot owns which part of Primordial Paradox

Written 2026-10-23 06:24 PDT by the gamedev lane, on Nayil's instruction to divide the bots into
nodes across the game and to use the OpenCode Go credits.

Every row is measured, not assumed. Three sources, all read this session:
- bot activity: each profile's own `state.db` (last activity, sessions in the last 24 hours)
- work held: `hermes kanban --board nayil-ops list --json`, 820 cards
- doctrine: `knowledge/FOX-STYLE.md`, which every node derives from

A node is a part of the game with one owner bot. A card with no node is unowned work. A node with no
FOX-STYLE parent is a bug, because then it is not derived from the doctrine.

## The nodes

| node | subsystem | FOX-STYLE parent | owner bot | support | state |
|---|---|---|---|---|---|
| NODE-01 | battle state machine, turn flow, dodge arena | 1, 3, 4 | builder | code-review | 3 cards running |
| NODE-02 | world: rooms, event flow, cutscenes, overworld | 5, 10 | builder | gamedev | 7 todo |
| NODE-03 | text: reveal machine, dialogue, menus | 7, 8 | gamedev | code-review | 2 ready, 1 review |
| NODE-04 | save, load, resume, route ledger | 6 | builder | testing | 3 blocked |
| NODE-05 | audio: cue table, streams, ducking, sfx | 9 | musician | testing | 1 blocked |
| NODE-06 | art: sprites, palettes, tiles, title | 12 | builder | code-review | open |
| NODE-07 | QA: tests, acceptance evidence, suites | 11 | testing | code-review | 1 running, 5 blocked |
| NODE-08 | audit: independent verification, nightly | none, measures all | audit | none | 1 running, 3 blocked |
| NODE-09 | release: Igor build, run, delivery | 11 | gamedev | audit | 3 running |

NODE-08 and NODE-09 deliberately have no FOX-STYLE parent. They do not build game content, they
measure it and ship it, so deriving them from the engine doctrine would be a category error. That is
the one exception and it is written here so it is not mistaken for an oversight.

## Measured bot status, 2026-10-23 06:24 PDT

Last activity in minutes, sessions in the last 24 hours, and cards held by status.

| bot | node | last seen | sessions 24h | cards done | running | todo/ready | blocked |
|---|---|---|---|---|---|---|---|
| builder | 01, 02, 04, 06 | 2 min | 86 | 177 | 3 | 7 | 3 |
| gamedev | 03, 09 | 7 min | 119 | 45 | 3 | 3 | 1 |
| testing | 07 | 7 min | 57 | 51 | 1 | 0 | 5 |
| audit | 08 | 7 min | 26 | 20 | 1 | 1 | 3 |
| code-review | 01, 03, 06, 07 | 7 min | 24 | 24 | 1 | 3 | 1 |
| musician | 05 | 102 min | 23 | 109 | 0 | 0 | 1 |
| assistant | support | 149 min | 22 | 35 | 0 | 1 | 2 |
| research-assistant | off node | 187 min | 17 | 141 | 0 | 0 | 5 |
| security-organization-audit | off node, host | 204 min | 29 | 20 | 0 | 0 | 0 |
| job-discovery | off node | 24 min | 11 | 26 | 0 | 1 | 5 |
| social-media-monitoring | off node, reach | 1791 min | 0 | 15 | 0 | 0 | 0 |
| healthcare | off node | 5251 min | 0 | 6 | 0 | 0 | 0 |
| uncut-confidant | off node | 2 min | 1 | 0 | 0 | 0 | 0 |

Builder is the busiest engine on the machine: 825 sessions total, 132.2 million input tokens, $8.89
modelled spend. Musician has the highest spend at $11.54 on 340 sessions, which is what a music lane
rendering and re-rendering audio costs.

Four bots are off node on purpose: research-assistant (PhD work), job-discovery (careers),
healthcare (care and stability), social-media-monitoring (reach). They are not idle, they are on a
different mission, and pulling them onto the game would be scope theft.

Two assignees exist on the board with no live profile: `dating` (4 cards) and `fileorganizer` (2
cards). Those cards cannot be claimed by anyone. They need re-assignment or deletion, and that is a
decision for Nayil, not a cleanup I should make silently.

## The capacity problem this exposes

NODE-01, 02, 04 and 06 all belong to builder. That is four of the six content nodes behind one
profile, and builder already has 3 cards running and 3 blocked. No amount of credits fixes a queue
that one bot has to walk.

So the credits go to the nodes where a second pair of hands is genuinely additive, and those are
being dispatched to profiles other than builder wherever the work is reading and writing documents.
A spawned agent never claims a card and never commits, so it cannot collide with builder's queue or
with the shared git index.

## How a node is considered green

A node is green when all four hold, and not before:
1. its FOX-STYLE section exists and names the pattern, our names, and the data shape
2. a spec under specs/ states what the player sees and does, with numbers and timings
3. the module is in the cleanroom ledger and check_provenance passes for it
4. its tests pass in a detached worktree at HEAD, not merely in the live tree

Point 4 is why the build input checker exists. A node that is green in the live tree and red at HEAD
is not green, it is a worktree that happens to have the files.
