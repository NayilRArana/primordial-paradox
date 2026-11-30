/// obj_pp_game, Step: one step of the frame. Camera scaling first, then the audio bus, then the mode machine.
pp_camera_step(global.pp_camera);
pp_audio_step();
pp_app_step();
// Card t_bba01b96: the walk's step signals are drained here, after the mode machine. The world publishes them during
// its own step and pp_audio_step above runs BEFORE pp_app_step, so a drain up there would spend a frame on every step.
if (variable_struct_exists(global.pp, "world")) pp_audio_walk_events(global.pp.world);
// Card R23: the scene debug keys. F1 plays every committed scene in order and prints the run log, F2 steps one command
// of the running scene. Both are dead unless the scratch run sets the self test environment variable. The world is
// read only when the app has made one: the title room has none, and reading it here was a crash on the first step of
// the title (found while capturing the title for card t_a1170172).
if (variable_struct_exists(global.pp, "world")) pp_scene_debug_key(global.pp.world);
