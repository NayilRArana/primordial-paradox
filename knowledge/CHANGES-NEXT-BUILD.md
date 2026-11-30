# Next build: what Nayil will see (manager, 2026-10-26 15:55)

Status words: LANDED (in a build Nayil already played), IN PROGRESS (a worker is on it now), QUEUED (card exists, lane at cap or waiting), BLOCKED (named reason).

## Feel
- Hold a direction to walk, tap for one tile: LANDED in the 13:34 build; NOT COMMITTED (GATE-HEAD-GREEN fixes this first).
- Free 8 direction movement with diagonals, wall sliding and corner nudging (PP-FREE-MOVE t_1741b1bf): IN PROGRESS.
- Per speaker text blips and walk, menu, knife and hit sounds (PP-BLIPS): QUEUED.
## Writing
- The comic voice written down and every existing line punched up (PP-VOICE-1 t_df00acbe, Kimi K3.1 Pro): IN PROGRESS.
- Your three scenes, move-in with Kronos, the high street with the old man, the hurricane at Town Quay (PP-SCENES-1 t_31079972, Kimi): IN PROGRESS; making them playable (PP-SCENES-WIRE t_a192fcc8) follows.
- Zeus fights with a knife, "Dad's Good Knife" (PP-KNIFE t_503707c8): QUEUED behind the gamedev lane cap.
## Art
- Three art directions on one frame, you pick A, B or C (PP-ART-TARGET t_0e56c7c7): IN PROGRESS. Nothing is redrawn until you pick.
- Candidates from the Kaggle GPU: Zeus walking in 8 directions, the cast, knife slashes, three scene backgrounds (KAGGLE-GPU-R18 t_f96847c9): IN PROGRESS.
- A ranked list of the ugliest art by screen time (ART-AUDIT): QUEUED.
## Talk and sound
- Speak or type your way past the sailor, answered by a local Meta open weight model (W1 bridge, W2 live talk, W3 open weights): bridge and model LANDED, the TALK box IN PROGRESS.
- Final music mixes, demo music bed and Kaggle music jobs (W5, DEMO-BED, MUSIC-KAGGLE-INPUT): IN PROGRESS.
## Direction
- A game director skill that writes the production plan and new cards (GD-1 research, GD-2 install): IN PROGRESS.
## What stops it all
- HEAD of the game repo fails 8 tests, so no commit passes the gate. GATE-HEAD-GREEN (builder, top priority) repairs it and lands walking.
- A played route and bug list from the newest build (QA-PLAYTHROUGH): QUEUED.
