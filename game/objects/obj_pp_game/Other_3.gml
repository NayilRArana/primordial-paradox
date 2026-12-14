/// obj_pp_game, Game End: the window was closed or game_end ran. If a progress trigger is still waiting (a calm, a battle end), write it
/// now, synchronously, through pp_save_exit_write (settled overworld only, never over a newer file). Never throws.
try {
    pp_save_exit_write();
} catch (_e) {
}
