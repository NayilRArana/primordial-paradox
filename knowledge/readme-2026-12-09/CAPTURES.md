# CAPTURES, L3 screenshot session 2026-12-09

Date: 2026-12-09, afternoon Pacific. Build: output/PrimordialParadox/PrimordialParadox.win dated 2026-12-09 12:14, repo commit bab191e (HEAD at start). Drivers: tools/play_visible.py sessions main, dealer, percy; tools/play_r9_battle.py; tools/capture_title.py default and --intro. All launches went through tools/pp_launch.py and the idle gate. No window was opened while input was recent, no game process was left running, Codex and the ChatGPT app were never stopped or paused.

## Save sha256, before and after each run

play_visible.py (all three sessions in one process, saves backed up to D:/Temp/pp-tmp/visible-saves-backup and restored in a finally block):
before: slot 1 33e6647c6833, slot 2 f988f82b6218, slot 3 c7abeb250a1f (12 char prefixes printed by the driver)
after:  slot 1 33e6647c6833, slot 2 f988f82b6218, slot 3 c7abeb250a1f. Match.

play_r9_battle.py (backup dir D:/Temp/pp-tmp/r8-saves-backup):
before: slot 1 896ecbb769ba, slot 2 f988f82b6218, slot 3 c7abeb250a1f
after:  slot 1 896ecbb769ba, slot 2 f988f82b6218, slot 3 c7abeb250a1f. Match.
Note: slot 1 differs between the two runs (33e6647c6833 versus 896ecbb769ba). Neither run changed its own before and after pair, and no run wrote over a live slot without a backup copy in hand. Full sha256 of the live slots at the end of the session: slot 1 896ecbb769ba844656ceb7018094f3f73600d7259413eb2c734573572dc3ae50, slot 2 f988f82b6218d967f495ce9e9fc87ff323381fb6bb1812b33dfd265b84a376c8, slot 3 c7abeb250a1fb20515b1dbee68427fe4f9850d1880b09a8f9db26a8d8bf8e6f0.

capture_title.py default and --intro runs: launched through pp_launch with PP_MUTE=1, both closed cleanly by the tool. They printed no save slot hashes and wrote no slot files; the slot hashes above were measured after them and match the play_r9_battle after pair.

## Gate attempts

The gate allowed each launch after a wait for quiet, with codex.exe resident and not driving (idle 653 s, then 137 s, then 125 s, then 132 s at the four launches; 120 s required). No exit 4 refusal occurred in this session, so no 20 minute retry loop was needed.

## Target shots

Saved shots are 768x720, cropped from the 784x759 window grabs at [8, 31, 768, 720], the crop the title capture's own nes check verified at score 1.000. Each shot was read back visually before its caption was written. Captions are also in shots/CAPTIONS.md, one line per shot.

1. Title screen: SAVED, shots/01-title-screen.png. PRIMORDIAL PARADOX in large pixel letters, PRESS START, controls ARROWS MOVE, Z CONFIRM, X CANCEL, TAB START, road and car along the bottom, (C) 2026 NAYILINIST.
2. Intro crawl: NOT PLAYED. tools/capture_title.py --intro ran through the guarded launch, sent five enter presses, and reported "the intro never started: the title logo stayed on screen through every press", exit 1. The October intro frames in output/ were not reused, per the brief.
3. The drive: NOT PLAYED. No guarded driver run in this session reached the driving segment.
4. Arrival at the quay in the storm: NOT PLAYED as a separate arrival frame. The quay dock overworld was captured (shots/06-quay-dock.png) and the Percy intro carries the storm line (shots/07-percy-boss-intro.png), but no run showed a distinct storm arrival scene, so no shot is claimed for it.
5. Overworld walking: SAVED, shots/02-overworld-walking.png. Town plaza, three characters, shop buildings with closed doors, HEAT MERCY label top right.
6. Regular fight with the full command menu: SAVED, shots/04-fight-command-menu.png. Deck Rat, HP 12/12, MERCY 0, ZANDER HP 20/20 WILL 3/3, menu FIGHT POWER TALK SPARE ITEM EQUIP, HELD: Dad's Good Knife. A second battle frame is saved as shots/05-deck-rat-battle.png (A rat holds up a biscuit, READING prompt).
7. The TALK box with a live verdict label: NOT PLAYED. The command menu shot shows TALK as an option but no TALK panel or verdict label was reached in this session.
8. A SPARE or victory panel: NOT PLAYED. No run resolved the Deck Rat fight.
9. The Percy boss intro: SAVED, shots/07-percy-boss-intro.png. Percy portrait, name tag PERCY, dialogue box, line: I CALLED THE STORM. Log line confirms PP dialogue: scene quay_percy_encounter with percy on southampton_town_quay 23,37.
10. The Percy fight: NOT PLAYED. tools/play_visible.py stops mid intro by design and the log shows no battle phase line.
11. The party strip with Percy recruited: NOT PLAYED. No crafted save with percy_recruited was launched in this session.
12. The calm quay after all kills: NOT PLAYED. No run reached a post kill quay state.
13. Police heat on screen: SAVED, shots/03-police-heat.png. HEAT MERCY label top right over the overworld plaza and bridge.
14. The dealer shop: NOT PLAYED. The dealer session loaded the crafted save at 40,18 and pressed z, but all three dealer shots show the overworld plaza with no dialogue and no shop UI, and the session log shows no dialogue scene line, so the shop was never opened. No shop shot is claimed.
15. The pause menu: NOT PLAYED. The play_visible main session pressed x for pause, but every shot after the bridge walk shows a Deck Rat battle (A rat holds up a biscuit, READING prompt), not a pause menu. The random encounter fired during the walk, and no pause menu frame was captured.
16. The high street: NOT PLAYED. No run reached it this session.
17. The halls car park: NOT PLAYED. No run reached it this session.

## Files written

knowledge/readme-2026-12-09/CAPTURES.md (this file) and knowledge/readme-2026-12-09/shots/01-title-screen.png, 02-overworld-walking.png, 03-police-heat.png, 04-fight-command-menu.png, 05-deck-rat-battle.png, 06-quay-dock.png, 07-percy-boss-intro.png, shots/CAPTIONS.md. Nothing else was written in the repo. The uncropped window grabs remain where the drivers put them (knowledge/round2-2026-12-02/vis-*.png and output/title_run_*.png) and were used only as crop sources.
