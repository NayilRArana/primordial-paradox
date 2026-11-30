# Pine full run, 2026-11-30

Command: `python pine_offload.py --shards 3 --name full` (via guard\bg_run.py). The first attempt (89 MB zip) timed out on every upload.
Fix: pine_offload.py now skips *.bak*, *.log, *_out folders, data/ai_cache blobs over 250 KB, caps ordinary files at 1 MB and audio at 1.1 MB.
Zip is now 34,026,864 bytes (208 files); all three shards uploaded and completed (results in arananet/pine/data/results/offload-full-0..2.json).

| shard | passed | failed |
|---|---|---|
| 0 | 908 | 16 |
| 1 | 1021 | 38 |
| 2 | 943 | 24 |
| total | 2872 | 78 |

Failed lists are in the three json files (results_txt). Most are Pine gaps from the slim zip (audio, ai_cache, decompiled assets, generated mirrors,
rooms and layout freshness, cleanroom, project dashes in bak/notes). Not independently triaged: confirm on the Windows suite before acting.
Relevant to the calm gate and fixed locally: tests/test_slice_story.py (kill_quay_rats gate), tests/test_calm_world.py, test_kirin_calm_equip.py,
test_morality.py, test_result_fit.py (113 passed locally across the gate files).
Known pre-existing local failures seen on the far side too: test_map_style (calm edits not in the layout), test_ledger ("counters" in the director),
test_project dashes/cleanroom.
