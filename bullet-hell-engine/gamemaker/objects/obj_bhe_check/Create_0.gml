/// Checks one recorded run per step, then lets you play the patterns in GameMaker with the ported engine.
/// With BHE_AUTOCLOSE=1 in the environment it closes by itself after the check (run_check.ps1 sets it).
buffer = buffer_create(1024, buffer_grow, 1);
vectors = undefined;
var _text = pp_bhe_read_text("bhe_vectors.json");
if (_text != "") vectors = json_parse(_text);
autoclose = (environment_get_variable("BHE_AUTOCLOSE") == "1");
next_run = 0;
failed = 0;
steps = 0;
first_failure = "";
verdict = "";
arena = undefined;
play_index = 0;
if (is_undefined(vectors)) {
    verdict = "BHE RESULT: FAIL, bhe_vectors.json is missing";
    show_debug_message(verdict);
}
