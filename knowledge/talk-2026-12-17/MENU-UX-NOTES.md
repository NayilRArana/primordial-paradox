# MENU-UX-NOTES (Team G1, 2026-12-17)

## Sources opened

Modern practice:

- GameDesignerX, Boot to Pause: Specifying the Menus Nobody Remembers to Design.
  https://gamedesignerx.com/blog/boot-to-pause-specifying-the-menus-nobody-remembers-to-design
  Points used: every screen declares its Back target; settings returns to whoever opened it (title or pause), not always to the title; first focus on a destructive prompt is Cancel; confirmations are reserved for destructive or expensive actions (overwriting a save, quitting); audio sliders apply instantly because players tune audio by ear; settings live in their own file separate from save games.
- Bugnet, How to Design a Good Options Menu.
  https://bugnet.io/blog/how-to-design-a-good-options-menu
  Points used: volume applies and previews live with an audible test cue while changing; separate master, music and effects sliders; settings persist in a config outside save files and migrate gracefully; the options menu must be reachable from both the main menu and the pause menu.
- Position Is Everything, Best Video Game Menus (search result summary, not opened in full).
  https://positioniseverything.net/best-video-game-menus
  Points used: confirmation for destructive actions names the affected object (the slot, not a bare "are you sure"); consistent cancel placement; immediate audible and visual feedback on every press.

NES era conventions:

- PixelGuides, EarthBound controls and core systems.
  https://pixelguides.org/earthbound/controls-and-systems/
  Points used: D-pad moves the cursor in windows; A confirms and opens windows; B cancels and returns to the previous screen; the same two keys mean the same thing on every screen.
- Project's own code, read before designing: title menu window and blinking cursor sprite (game/scripts/pp_title/pp_title.gml), pause window with EQUIP and OBJECTIVES subviews opened by confirm and by RIGHT (game/scripts/pp_pause_menu/pp_pause_menu.gml), menu_move, menu_select and menu_cancel blips per move (game/scripts/pp_audio/pp_audio.gml).

No Pine research call was made. Reason: the web sources above were reachable and sufficient, and the project's own menu code fixed most of the remaining choices. Spend on research: USD 0.

## Choices made for PP

1. One settings screen, two doors. The title SETTINGS page and the pause SETTINGS page share the same rows, keys and persistence helpers in pp_app (pp_settings_step_channel and friends), differing only in the window they are drawn in. Back from pause settings returns to the pause system list; back from title settings returns to the title menu. This follows the GameDesignerX rule that settings returns to its caller.
2. Three volume rows, MASTER, MUSIC, SFX, each a step from 0 to 10, 10 being the level the game always had. MASTER still drives audio_master_gain exactly as before, so the existing single volume behaviour and PP_MUTE are unchanged. MUSIC scales every music gain the bus starts and repairs (music cues, title theme, duck and unduck). SFX scales effects, text blips, the held wind and scene beds. Default 10 on all three means an untouched settings file sounds identical to the old build.
3. Live preview, no Apply button. A left or right press steps the value, applies it to whatever instance is playing right now (pp_audio_apply_volumes), writes the settings file, and plays the menu_move blip at the new SFX level, so the player hears the change in the same step. No confirmation when a volume goes to 0: that is a trivial, reversible action, and the row still answers later presses.
4. Settings file format. pp_settings.txt gains music= and sfx= lines beside the existing volume= line (master). An old file with only volume=7 still loads: master 7, music and sfx full. The file lives outside the save slots, as before, so a damaged save never costs the player their volumes.
5. Pause entry point. The pause screen keeps its item list, Z for EQUIP and RIGHT for OBJECTIVES, because tests and players already know those keys. LEFT, unused on that screen, opens the new SYSTEM list (SETTINGS, SAVE, LOAD, QUIT), mirroring RIGHT for OBJECTIVES: one side key per extra view, minimal depth (pause, then one level, then at most one confirm).
6. Cursor memory. The system cursor, the settings row and the slot cursor are not reset when a subview is left or the pause is reopened: returning lands where the player left off. One caveat: the first open of a session starts at the top row.
7. Save and load use the existing three slots and summaries (pp_save_slot_summary). SAVE defaults the cursor to the slot the run is playing on; choosing a used slot asks OVERWRITE SLOT N? with NO as the first focus; choosing an empty slot writes at once. The write goes through pp_save_slot_select plus pp_save_write, so the existing backup rotation and the Saving panel apply unchanged. LOAD refuses empty slots with the move blip only, and asks LOAD SLOT N? UNSAVED PROGRESS IS LOST before pp_save_apply runs. Loading replaces the world, so the pause screen belongs to the old world and is gone with it.
8. Quit. QUIT offers TITLE SCREEN and EXIT GAME, each behind its own confirm with NO first: LEAVE THIS RUN? for the title (back through pp_app_enter_room to rm_pp_title, the same door the credits use) and EXIT THE GAME? for exit (game_end, the same call the title QUIT row makes). No save is written on the way out; the confirm text says unsaved progress is lost.
9. NES look kept. Same window sprite and fallback box, same 8 px font, short uppercase labels that fit the 28 column frame, triangle cursor in the EQUIP view's ink (the font sheet has no arrow glyphs needed here), and a blip on every move, confirm and cancel. No new glyphs, no new colours, no new resources for the .yyp.
10. Depth map. Pause items: LEFT to SYSTEM, RIGHT to OBJECTIVES, Z to EQUIP, ESC or TAB closes. SYSTEM: Z opens a row, ESC, TAB or LEFT goes back to items. SETTINGS: UP and DOWN pick a row, LEFT and RIGHT step it, Z on BACK or ESC returns to SYSTEM. SAVE and LOAD: UP and DOWN pick a slot, Z confirms or asks, ESC returns to SYSTEM. Confirm screens: LEFT or RIGHT toggles YES and NO, ESC backs out without acting, Z acts only on YES.

## Not done

- No per-row reset to default entry. The brief asked for volume, save, load and quit only; a reset row can come later with the same confirm pattern.
- No gamepad glyphs beyond the existing action names; the pause hints keep the keyboard words the screen already uses.
