# MANIFEST G1 (menus, 2026-12-17)

No new GameMaker resources were created. No .yyp entries to register.

Extended existing scripts only (each backed up as <file>.bak-20261217-g1):

- game/scripts/pp_app/pp_app.gml (three volume channels, settings file with volume=, music=, sfx= lines)
- game/scripts/pp_audio/pp_audio.gml (pp_audio_music_gain, pp_audio_sfx_gain, pp_audio_apply_volumes; all bus gains routed through them)
- game/scripts/pp_title/pp_title.gml (settings page: MASTER, MUSIC, SFX, BACK; row remembered)
- game/scripts/pp_pause_menu/pp_pause_menu.gml (SYSTEM list with SETTINGS, SAVE, LOAD, QUIT; slot lists; shared YES/NO confirm; quit to title or exit)

Other files:

- knowledge/talk-2026-12-17/MENU-UX-NOTES.md (research notes with sources opened and choices made)
- tests/test_volume_setting.py (updated for three channels; backup .bak-20261217-g1)
- tests/test_g1_pause_system.py (new; source pin tests, not a .yyp resource)

Touched nothing in battle code (G2A), act data (G2B) or free type (G3).
