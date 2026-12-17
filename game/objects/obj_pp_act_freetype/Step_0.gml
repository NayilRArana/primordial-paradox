/// obj_pp_act_freetype Step: drive the typing and showing phases; destroy itself when done.
/// The result struct in global.pp_act_freetype_result stays readable after the object is gone.
pp_act_ft_ui_step();
if (variable_global_exists("pp_act_ft_ui") && !is_undefined(global.pp_act_ft_ui) && global.pp_act_ft_ui.done) {
    instance_destroy();
}
