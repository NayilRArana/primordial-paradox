# Ember log, lane CHARACTER OVERWORLD SPRITES (2026-12-01), via tools/meta_client.py vision
Call 1 (heroes contact sheet, before): scores percy 3, konrad 4, zeus 5, sailor 5, zander 6, uriel 6, police 6. Common asks: side walk frames barely differ, faces weak. Applied: side step stride (tools/polish_ow_stride_20261201.py). Not applied: face and palette redraws (3 colour NES sheet limit, generative redraw would lose the frame grid).
Call 2 (pedestrian sheet, before): ghost ped sheets 3, others 5 to 9. No stray pixels found by the local audit; peds left as is.
Call 3 (before and after crop, Konrad and Uriel): before 4, after 7, stride reads, no break.
Spend: 3 vision calls, well under 0.05 USD estimated (tracked in ember_usage.jsonl, purpose charart).

## Second pass (2026-12-01), coordinator brief
Call 4 (face candidates, 9 rows x A original, B mouth, C brows+mouth, D nose+mouth): B won or tied on zander 8, sailor 6, hadrian 5, uriel 7, zeus 8, pedestrian 6, police 7; original won percy (6 vs 5) and konrad (7 vs 6), so those faces were left as drawn. Applied variant B via tools/polish_ow_faces_20261201.py (also wired into the generators, mouth only, inside each sheet's own 3 colours).
Call 5 (heroes before/after): 6 -> 7, "side stride feet detached/clipped". Call 6 (peds before/after): 4 -> 4, mouths not visible at that zoom.
Pedestrian sheet: nes_check failed on 7 off-palette colours (pre-existing); snapped to nearest 2C02 colours (tools/polish_ped_palette_20261201.py), now PASS.
Gemini second opinion: 429 quota error on all 3 retries (both prompts), no verdict obtained.
Not used: Muse Image, Kaggle (a generated 16x16 redraw quantised to 3 colours would lose the existing frame grid and style; the pixel level pass was cheaper and verifiable).
Spend: 6 Ember vision calls this lane, estimated under 0.1 USD.
