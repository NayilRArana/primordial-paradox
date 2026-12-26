/// pp_bhe_check: replays recorded in Python, played again here, every step's hash compared.

/// A text file's whole contents, or "" when it is missing.
function pp_bhe_read_text(_path) {
    if (!file_exists(_path)) return "";
    var _buffer = buffer_load(_path);
    var _text = buffer_read(_buffer, buffer_text);
    buffer_delete(_buffer);
    return _text;
}

/// The raw recipe with this id, or undefined.
function pp_bhe_find_recipe(_recipes, _id) {
    for (var _i = 0; _i < array_length(_recipes); _i++) {
        if (_recipes[_i].id == _id) return _recipes[_i];
    }
    return undefined;
}

/// Play one recorded run. Returns { ok, steps, text }; text says what went wrong and at which step.
function pp_bhe_check_run(_recipes, _run, _buffer) {
    var _label = string(_run.pattern) + " band " + string(_run.band) + " seed " + string(_run.seed);
    var _recipe = pp_bhe_find_recipe(_recipes, _run.pattern);
    if (is_undefined(_recipe)) return { ok: false, steps: 0, text: _label + ": no such pattern" };
    var _pattern = pp_bhe_compile(_recipe, _run.band, _run.speed_mult);

    var _power = variable_struct_exists(_run, "power") ? _run.power : 0;   // a name or a kind; none when the run had none
    var _arena = pp_bhe_arena_new(_pattern, _run.seed, _power);
    for (var _i = 0; _i < array_length(_run.inputs); _i++) {
        var _mask = _run.inputs[_i][0];
        var _steps = _run.inputs[_i][1];
        var _rate = (array_length(_run.inputs[_i]) > 2) ? _run.inputs[_i][2] : PP_BHE_FULL_RATE;
        for (var _s = 0; _s < _steps; _s++) {
            var _want = _run.hashes[_arena.tick];
            if (_arena.ended) {
                return { ok: false, steps: _arena.tick, text: _label + ": ended early, after step " + string(_arena.tick) };
            }
            pp_bhe_arena_step(_arena, _mask, _rate);
            var _got = pp_bhe_arena_hash(_arena, _buffer);
            if (_got != _want) {
                return { ok: false, steps: _arena.tick, text: _label + ": step " + string(_arena.tick) + " expected "
                    + _want + " got " + _got };
            }
        }
    }
    if (!_arena.ended) return { ok: false, steps: _arena.tick, text: _label + ": still running after the last step" };
    return { ok: true, steps: _arena.tick, text: _label + ": " + string(_arena.tick) + " steps match" };
}
