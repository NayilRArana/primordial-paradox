# R15 art lane 2: Percy battle sprite must be REAL new art, not a recolour

Repository: D:\AI Agent Automations\Shared\projects\primordial-paradox ; cd there first, work only there. No em or en dashes anywhere. Never read credentials, .env or auth files. No game window launch (orchestrator plays afterwards).

Context: the first R15 art lane (REPORT-r15-art.md) wired a deterministic recolour and its judge jobs failed with MetaKeyMissing. That route is NOT acceptable for this lane. Nayil ordered: "Percy needs a much better battle sprite... Also Trident + Flintlock". The Meta key works in the art driver now (smoke-r17 passed 2026-12-04 13:32). The Gemini judge bug is fixed by the orchestrator (art_run.py arg order), so both Meta and Gemini verdicts should now return.

Wardrobe (binding, knowledge/round2-2026-12-02/WARDROBE.md): Percy, modern Royal Navy lieutenant uniform, navy, rank stripes, white shirt, stocky, ginger brown beard, trident in one hand, flintlock pistol in the other. No armour, capes, togas or fantasy costume.

Art rules:
- Only image models draw and only vision models judge. You cannot call image or vision functions from your shell. Write knowledge/round2-2026-12-02/ART-JOBS.json (format in art_run.py: list of {"id", "kind": "generate"|"edit"|"judge", "prompt", "sources": [repo relative png], "out": "name.png", "size"}). The driver runs it and appends to ART-RESULTS.jsonl, images land in knowledge/round2-2026-12-02/art/. Poll ART-RESULTS.jsonl. ONLY ONE WRITER AT A TIME: write ART-JOBS.json only when it is absent, never while the driver is running it. If it is present, wait and poll, do not overwrite.
- Use edit jobs with accepted battle sprites as sources for the style. Refs: knowledge/round2-2026-12-02/art/refs/percy_battle_1.png (Percy), knowledge/round2-2026-12-02/art/refs/zander_battle_1.png (style and scale family). Avoid the departed collaborator path with the two digit year if it appears in older briefs; use the refs above.
- Judge jobs must ask: is anyone in armour or fantasy costume, do the clothes match the wardrobe, are trident and flintlock both visible, does the style match the accepted battle sprites. Reject if any fails. Judge the wired sheet frames at 4x beside the refs.
- The battle sheet format is fixed: 168x32, seven frames of 24x32, same palette and conversion rules as the accepted sheets. Convert with the repo pipeline tools, keep the colours, every frame fits inside its 24x32 slot with margin (the R14 box fit rule). Guns in hand in every pose including gun attacks.
- If an edit job fails, read the error in ART-RESULTS.jsonl and retry with a fixed prompt or source, do not fall back to a recolour.

Files you own (never edit anything else):
- knowledge/round2-2026-12-02/ART-JOBS.json (only while absent, one writer)
- game/sprites_src/chars/percy_battle.png and game/sprites_src/chars/percy_battle.json
- game/datafiles/art/percy_battle.png (only via repo sync/build tools, never by hand)
- tools/make_percy_battle_r15.py (the conversion and wiring script, extend it for the new art; keep nes_check gating)
- tests/test_r15_percy_battle.py (update the hash pin to the new sheet, keep weapon and box fit checks)
- knowledge/round2-2026-12-02/contact-r15-percy.png (before and after at 4x: old sheet beside new wired frames, Zander at the same scale)
- knowledge/round2-2026-12-02/REPORT-r15-art2.md
- knowledge/round2-2026-12-02/diag_r15_art2_*.py

Work:
1. Read WARDROBE.md and the R15 art report first.
2. Write edit jobs that draw genuinely new Percy battle art in the accepted style, trident in one hand and flintlock in the other in every pose. Poll for results, judge the candidates, pick the ACCEPT one.
3. Convert the accepted candidate to a 168x32 sheet, wire it with sync, confirm source and build copy hashes match.
4. Update tests, run them plus the battle sprite pins, write the report with the judge verdicts quoted verbatim. Do not touch Zander's sprite or any other accepted art.

Acceptance: judge ACCEPT (quote it) on style, wardrobe, both weapons in every pose, on genuinely new model drawn art (not a recolour of the old sheet); new tests pass; contact sheet before and after at 4x; source and build copy hashes match.
