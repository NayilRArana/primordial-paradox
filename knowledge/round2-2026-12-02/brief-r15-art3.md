# R15 art lane 3: make the wired Percy weapons legible at 24x32

Repository: D:\AI Agent Automations\Shared\projects\primordial-paradox ; cd there first, work only there. No em or en dashes anywhere. Never read credentials, .env or auth files. No game window launch.

Context: art lane 2 (REPORT-r15-art2.md) drew genuinely new Percy battle art. Strip C was judged ACCEPT by Meta at strip level (quoted in that report). The converted wired sheet (168x32, seven 24x32 frames, hash 8f1e6d055673257b986f219fbb2cfe59fa58bf711918a91f945286a280fcca1b) was REJECTED twice by Meta on weapon legibility: "does not show both a trident and a flintlock pistol in every pose" and "clean-shaven orange-haired Percy does not match the bearded accepted reference". Gemini said pose 2 is missing the trident. The conversion shrinks the weapons too far at 24x32 and loses the beard.

Your job: fix the conversion, not the concept. Keep strip C (knowledge/round2-2026-12-02/art/r15_art2_percy_strip_c.png) as the source art unless the judge proves it unusable. In tools/make_percy_battle_r15.py, make both weapons unmissable at 24x32: thicker trident shaft and prongs, larger flintlock silhouette, stronger contrast against the navy uniform, and restore a clear ginger beard mass on every face. You may hand touch up pixels on the sheet after conversion if your script and tests record it plainly, the way the R5 Percy face was hand placed. Every frame must still fit its 24x32 slot with margin (R14 box fit rule), nes_check must pass, and the wardrobe colours must stay in palette.

Art rules: only image models draw and only vision models judge. You cannot call them from your shell. Write knowledge/round2-2026-12-02/ART-JOBS.json (format in art_run.py) only when it is absent, one writer at a time, never while the driver is running it. Judge jobs judge the WIRED sheet at 4x beside the accepted refs (art/refs/percy_battle_1.png, art/refs/zander_battle_1.png) and must ask specifically: are the trident and the flintlock each clearly visible in every one of the 7 poses at this size, is the ginger beard visible, is anyone in armour or fantasy costume. If the wired judge REJECTS, change the sheet and rejudge. Do not ship a sheet the wired judge rejected.

Files you own (never edit anything else):
- knowledge/round2-2026-12-02/ART-JOBS.json (only while absent)
- game/sprites_src/chars/percy_battle.png and game/sprites_src/chars/percy_battle.json
- game/datafiles/art/percy_battle.png (only via repo sync tools, never by hand)
- tools/make_percy_battle_r15.py
- tests/test_r15_percy_battle.py (update the hash pin to your final sheet, keep weapon and box fit checks, keep the old hash different assertion)
- knowledge/round2-2026-12-02/contact-r15-percy.png (final before and after at 4x)
- knowledge/round2-2026-12-02/REPORT-r15-art3.md
- knowledge/round2-2026-12-02/diag_r15_art3_*.py

Acceptance: wired judge ACCEPT quoted in the report (Meta at minimum, Gemini if it answers, log TimeoutError and move on); tests pass; contact sheet shows the final sheet; source and mirror hashes match. If after two honest conversion attempts the wired judge still rejects, say so plainly, keep the best sheet, and mark it PARTIAL in your report with the verdicts quoted. Do not touch Zander's sprite or any other accepted art.
