# Primordial Paradox: vertical slice progress

Owner of this file: gamedev (the orchestrator card t_38a5fbf4). Updated after each child card completes. Statuses are
honest. Corrected 2026-10-20: GameMaker IS installed on this PC (the earlier "not installed" line came from a search
under the old product name), the project now compiles and launches, and the first real run exits at boot on a
save-backup buffer error. So nothing in this slice has yet drawn a frame, but the reason is our code, not a missing
toolchain. Card t_b72efa81 carries the verified build recipe, that crash, and a run-based acceptance bar.

Scope decision taken on Nayil's absence, 2026-10-19: the vertical slice is Map 2 (small ship) plus the Percy boss, with
the Prometheus interruption in the middle. Undecided names are written as TODO_NAME_ in data. Nothing waits for him.

## The gate (manager's clean-room order)

| Gate | Card | State |
| --- | --- | --- |
| A clean-room verdict on specs 01 to 13 | t_e78500a3 (code-review) | queued |
| B re-derive SPEC-DELTAS and the project format notes from public sources | t_bfaff47b (code-review) | queued |
| C clean-room review of the 23 existing GML modules | t_ec0fb8be (code-review) | queued, created by P1-B |

The gate is mechanical now: `python tools/check_spec_review.py --strict` exits 1 until every spec row in
`knowledge/SPEC-REVIEW.md` carries a reviewer and a date. No implementation card writes code while that fails.

## Slice checklist

| Item | State | Proof or card |
| --- | --- | --- |
| Overworld rails, triggers, two maps | done, text valid | pp_map, pp_overworld, 2 maps in data, check_data |
| Dialogue engine (typewriter, wrap, choices) | done, text valid | pp_dialogue, 10 dialogues, check_data |
| Cutscene runner | done, text valid | pp_scene, scene ship_boarding |
| Prometheus interruption scene | in progress | t_2eb874af (implement), t_4518ed8d (tests), t_4b499d4a (review) |
| Battle director: FIGHT, POWER, TALK, SPARE, ITEM | done, text valid | pp_battle_director, pp_battle_commands |
| Dodge arena and bullet recipes | done, text valid | pp_dodge_arena, pp_dodge_recipe, 4 recipes simulated by check_data |
| Navy Sailor tutorial fight, both endings | done, reachability tested | data enemies and dialogues, t_4518ed8d |
| Percy: three patterns, spare and kill outcomes | done, text valid | data patterns percy_rain, percy_wall, percy_fan |
| Percy phases and interrupt threshold | in progress | t_2eb874af |
| Route ledger (mercy, blooded, genocide, derived) | done, text valid | pp_ledger |
| Save, load, resume | implemented, crashes at boot | t_a311bdff built it; the first real run dies in `pp_save_read_backup` line 237 (`Cannot delete buffer, it's in use by 1 others`) before the title screen, so the fix card is t_b72efa81 |
| Audio bus and musician cue ids | in progress | t_5d7f91ef (implement), t_0c5dc024 (tests), t_8de1aca9 (review) |
| 8-bit look: integer scaling, point sampling, 16 colour rooms | in progress | t_a4456248 (implement), t_5665c7d8 (tests), t_047bb3a7 (review) |
| Font asset (8x8, our own glyphs) | blocked on an art pass | the glyphs do not exist yet; importing them needs the IDE, which is installed as of 2026-10-20 |
| Sprites (player, sailors, Percy, battle backgrounds) | blocked on art pass | no art exists yet; spec 13 rules are in place |

## Pipeline rules the child cards carry

1. At most four of this card's children open at once. Impl work is one lane (gamedev), tests one lane (testing), review
   one lane (code-review), so at most three worker profiles run simultaneously on a machine Nayil also uses.
2. Each implementation card is parented to the two gate cards, so no GML is written from an unconfirmed spec.
3. Each testing card is parented to its implementation card, and each review card is parented to both, so review never
   sees an untested change.
4. A branch that fails twice stops: the failure goes under Blocked here and into DEVLOG.md. No third attempt.
5. Every card commits through the repo gates, and since 2026-10-20 every card ends with a real build and a real run;
   a pass that only reads files is not a pass on this project any more.

## Build and run on this machine (added 2026-10-20, real output)

GameMaker LTS 2026 is installed and the build path works. The recipe, verified 2026-10-20:

```
IDE       C:\Program Files\GameMaker-LTS2026\GameMaker-LTS2026.exe
Runtime   C:\ProgramData\GameMakerStudio2-LTS2026\Cache\runtimes\runtime-2026.0.0.23
Igor      <runtime>\bin\igor\windows\x64\Igor.exe

Igor.exe --project="D:/AI Agent Automations/Shared/projects/primordial-paradox/game/PrimordialParadox.yyp" \
  --rp="C:/ProgramData/GameMakerStudio2-LTS2026/Cache/runtimes/runtime-2026.0.0.23" \
  --runtime=VM --config=Debug --uf="C:/Users/naran/AppData/Roaming/GameMakerStudio2-LTS2026" \
  -- Windows Compile
```

Two traps. The worker argument must be the platform name `Windows`, never `Local`, which answers `unknown platform
local` and a permission error that looks like a licence fault. The project path must be a native Windows path. Do not
package by copying `Runner.exe` over the `.win`; Runner opens a file dialog for its data instead of running the game.

Evidence: `output\PrimordialParadox\PrimordialParadox.win`, 200,396 bytes at 18:39,
`Stats : GMA : sp=0,au=0,bk=0,pt=0,sc=335,sh=0,fo=0,tl=0,ob=2,ro=1,da=14,ex=0,ma=6`, `Igor complete.`
Windows runner `PrimordialParadox.exe`, 7.9 MB at 18:28. Tests: `python -m pytest tests -q` gives 66 passed in 7.12 s.

First run result: the game launches, reaches the room, and exits at once with
`Cannot delete buffer, it's in use by 1 others` at `pp_save_read_backup` line 237. Log:
`C:\Users\naran\AppData\Local\PrimordialParadox\pp_crash.log`. That is our code, card t_b72efa81.

## Still needs the IDE or a human (in the order that unblocks the most)

1. ~~Install GameMaker and open the project~~ done 2026-10-20; the .yy field shapes are proven by the IDE loading the
   project and by Igor compiling it (`Found Project Format 2`, `SUCCESSFUL LOAD AND LINK`).
2. Import the font asset and the first sprites, then run the palette and point sampling checks for real.
3. First frame on screen, which is the first proof that the camera, the application surface and the integer scale
   behave. Blocked behind the t_b72efa81 crash.
4. Save: the async Save/Load event and buffer traffic can only be observed in a running game.
5. Audio: loop points and crossfade can only be judged by ear with the musician's OGG files in place.

## Manual acceptance for Nayil (sign when he is back)

The signed checklist lives at MANUAL-ACCEPT\primordial-paradox\CHECKLIST.md and is unsigned on purpose. Items to add
when the gate and the four implementation cards are done:

- Title line shows the save slot's map and play time.
- Three TALKs then SPARE ends the sailor fight with different text from FIGHT.
- Percy stops at 60 hp, Prometheus speaks, the fight returns to the overworld with Percy standing.
- Spare and kill of Percy are both reachable and visibly different next time.
- 17 colours in a room is refused by the checker with the room named.
- Music crossfades over half a second and pauses when the window loses focus.

## Blocked

Nothing on the toolchain any more. The one hard blocker is the boot crash in the save module (t_b72efa81, ready and
unclaimed): until the title screen stays up, nothing downstream can be observed at all, including the integer scale,
the palette and the save round trip. The four gate cards are queued on code-review, which is also running
t_ec0fb8be; that lane is the bottleneck and it is serial by design.

## Stop conditions for the orchestrator card

The slice checklist is done, or about four hours have passed, or a lane has been rate limited for more than 30 minutes.
At that point the orchestrator writes SUMMARY-FOR-NAYIL.md and completes.
