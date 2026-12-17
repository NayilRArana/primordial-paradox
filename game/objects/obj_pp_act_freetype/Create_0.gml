/// obj_pp_act_freetype: the free type ACT input box (team G3). Created by scr_act_freetype_open with the
/// pending enemy and actor in global.pp_act_ft_pending. All logic lives in scripts\pp_act_freetype.
var _pending = global.pp_act_ft_pending;
pp_act_ft_ui_begin(_pending.enemy_id, _pending.actor);
