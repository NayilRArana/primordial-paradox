# Lane art brief. Repo is the cwd. image models only draw, vision models only judge.

Rules: No em or en dashes anywhere. No git reset/checkout/stash/clean. Never run tools\make_ship_interior.py, make_style_b_places.py, make_quay_town.py, wire_s1_approach.py. Never run art\verify_portraits.py or any portrait overwrite script, portraits were restored today. Keep all sprite sizes and palette rules from data\palette.json and tools\meta_client.py. Check tools\meta_client.py for models: image generation is muse-image-1.0. Do NOT use any model whose name contains "contributor". Script files only, no inline python -c/heredocs. Python .venv\Scripts\python.exe. TEMP D:\Temp\pp-tmp (C: is full). Report: knowledge\round2-2026-12-02\REPORT-art.md. Write early.

You own ONLY:
- NEW image files under assets\sprites\ (Percy, Morgan navy, Morgan pirate, boss intro stance) and the tools\ scripts you write to generate them
- data\sprite_recipes.json, data\sprite_redraw_queue.json (sprite entries only)
- knowledge\round2-2026-12-02\REPORT-art.md and contact sheets contact-art-*.png

You do NOT own game code or data/maps. If a sprite needs wiring into the game, describe it in your report for the orchestrator; do not edit game scripts.

Tasks:
R07 Percy and Morgan sprites in the new good art style, matching the accepted battle sprites scale and palette. Look at existing accepted battle sprites first (find them via data\ui_layouts.json and assets). Generate candidates with muse-image-1.0 via tools\meta_client.py. Judge with vision (Muse vision, plus Gemini via tools\ai_client.py with PP_AI_BACKEND=gemini if quota allows; log a 429 and move on) next to accepted sprites at same scale. Keep the winners, list the losers.
R23 Sprites only: Morgan navy captain AND Morgan pirate, both new style. Lane combat does the transform logic; you supply both sprites.
R14 Image only: Percy boss intro image, 8-bit style translations of Zander and Percy facing each other in fighting stance, Zander with knife (or Master Bolt) and Percy with trident in one hand and gun in the other. Use the concept art in the repo if present (search for it) as reference, do not copy decompiled or copyrighted assets.
Also add diverse overworld NPC sprites if R27 needs them (distinct colors, close to battle counterparts). Keep count small and note it.

Spend: Nayil has 137.69 USD free credit, use it, stop at 120 USD estimated. Record every image call and your spend estimate in your report.

Acceptance: contact sheet PNG in R2 showing before/after at same scale, vision verdict in report, file sizes and dimensions listed. No wiring claims you did not verify.
