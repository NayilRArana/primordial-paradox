if (keyboard_check_pressed(vk_escape)) {
    game_end();
    exit;
}

if (verdict == "") {
    var _result = pp_bhe_check_run(vectors.patterns, vectors.runs[next_run], buffer);
    show_debug_message((_result.ok ? "BHE ok    " : "BHE WRONG ") + _result.text);
    steps += _result.steps;
    if (!_result.ok) {
        failed += 1;
        if (first_failure == "") first_failure = _result.text;
    }
    next_run += 1;
    if (next_run >= array_length(vectors.runs)) {
        verdict = "BHE RESULT: " + ((failed == 0) ? "PASS, " : "FAIL, ") + string(next_run - failed) + " of "
            + string(next_run) + " runs, " + string(steps) + " step hashes";
        show_debug_message(verdict);
    }
    exit;
}

if (autoclose) {
    game_end();
    exit;
}
if (is_undefined(vectors)) exit;

// Live play. TAB changes the pattern, R starts it again.
if (keyboard_check_pressed(vk_tab)) {
    play_index = (play_index + 1) mod array_length(vectors.patterns);
    arena = undefined;
}
if (is_undefined(arena) || keyboard_check_pressed(ord("R"))) {
    arena = pp_bhe_arena_new(pp_bhe_compile(vectors.patterns[play_index]), 1);
}
var _mask = 0;
if (keyboard_check(vk_left) || keyboard_check(ord("A"))) _mask += PP_BHE_LEFT;
if (keyboard_check(vk_right) || keyboard_check(ord("D"))) _mask += PP_BHE_RIGHT;
if (keyboard_check(vk_up) || keyboard_check(ord("W"))) _mask += PP_BHE_UP;
if (keyboard_check(vk_down) || keyboard_check(ord("S"))) _mask += PP_BHE_DOWN;
pp_bhe_arena_step(arena, _mask);
