/// pp_bhe_wire: puts the whole-number engine (pp_bhe) under the game's dodge arena.
///
/// To wire it in: add pp_bhe and this script to the game, and in pp_dodge_arena rename `pp_arena_new` to
/// `pp_arena_new_float` and `pp_arena_step` to `pp_arena_step_float`. Nothing else changes: the battle director calls
/// the same two names, and drawing reads the same arena struct, because every step is published back into it.
///
/// Every pattern, mercy band and status effect runs on the whole-number engine. A phase steered by an analogue stick at an
/// angle that is not one of the eight directions moves to the shipped code from that step on.

/// pp_arena_new, with the whole-number engine attached as `bhe`.
function pp_arena_new(_pattern, _seed, _attack_value, _intensity = undefined) {
    var _arena = pp_arena_new_float(_pattern, _seed, _attack_value, _intensity);
    _arena.bhe = undefined;
    _arena.bhe_mask = 0;
    _arena.bhe_rate = PP_BHE_FULL_RATE;
    _arena.bhe_seed = _seed;
    if (variable_global_exists("pp_bhe_on") && !global.pp_bhe_on) return _arena;
    _arena.bhe = pp_bhe_arena_new(pp_bhe_compile(_pattern, _arena.intensity.band, _arena.intensity.speed_mult), _seed);
    return _arena;
}

/// pp_arena_step. Same arguments, same answer.
function pp_arena_step(_arena, _vx, _vy) {
    if (is_undefined(_arena.bhe)) return pp_arena_step_float(_arena, _vx, _vy);
    if (_arena.ended) return { hit: false, cleared: _arena.cleared, ended: true };

    var _warning = (_arena.warn_steps > 0);
    var _mask = _warning ? 0 : pp_bhe_wire_mask(_vx, _vy);
    if (_mask < 0 && pp_bhe_wire_needs_engine(_arena.pattern)) {
        _mask = pp_bhe_wire_snap_mask(_vx, _vy);   // warn or moves: stay on the engine, snapped to the nearest direction
    }
    if (_mask < 0) {
        // Not one of the eight directions: the shipped code takes over from the same state.
        pp_recipe_compile(_arena.emitter);
        _arena.bhe = undefined;
        if (variable_global_exists("pp_bhe_log")) global.pp_bhe_log.run = undefined;     // not a whole recording any more
        return pp_arena_step_float(_arena, _vx, _vy);
    }
    _arena.bhe_mask = _mask;
    _arena.bhe_rate = (_mask == 0) ? PP_BHE_FULL_RATE : floor(point_distance(0, 0, _vx, _vy) * PP_BHE_FULL_RATE + 0.5);
    if (!_warning) pp_arena_fx_step(_arena);
    var _hit = pp_bhe_arena_step(_arena.bhe, _mask, _arena.bhe_rate);
    pp_bhe_log_step(_arena);
    pp_bhe_wire_publish(_arena, _hit, _warning);
    return { hit: _hit, cleared: _arena.cleared, ended: _arena.ended };
}

// ---- proof from a running game. Dead unless the environment names PP_BHE_LOG=1.
//
// Each finished dodge is written to the save folder as bhe_dodge_1.json, bhe_dodge_2.json and so on: its pattern, band,
// seed, every input and the state hash of every step. `python -m bhe logs FOLDER` plays each one again in Python and
// compares every hash, so it says whether this build of the game runs the engine exactly.
#macro PP_BHE_LOG "PP_" + "BHE_LOG"

/// Note one step. Call after the engine has taken it.
function pp_bhe_log_step(_arena) {
    if (!variable_global_exists("pp_bhe_log")) {
        global.pp_bhe_log = { on: environment_get_variable(PP_BHE_LOG) == "1", count: 0, run: undefined };
    }
    var _log = global.pp_bhe_log;
    if (!_log.on) return;
    var _e = _arena.bhe;
    if (_e.tick == 1) {
        _log.run = { format: 3, kind: "replay", pattern: _e.pattern.id, band: _arena.intensity.band,
            speed_mult: _arena.intensity.speed_mult, fingerprint: "", seed: _arena.bhe_seed, inputs: [], hashes: [] };
    }
    var _run = _log.run;
    if (is_undefined(_run)) return;
    var _buffer = buffer_create(1024, buffer_grow, 1);
    array_push(_run.hashes, pp_bhe_arena_hash(_e, _buffer));
    buffer_delete(_buffer);
    var _n = array_length(_run.inputs);
    if (_n > 0 && _run.inputs[_n - 1][0] == _arena.bhe_mask && _run.inputs[_n - 1][2] == _arena.bhe_rate) {
        _run.inputs[_n - 1][1] += 1;
    } else {
        array_push(_run.inputs, [_arena.bhe_mask, 1, _arena.bhe_rate]);
    }
    if (!_e.ended) return;

    _run.result = { ticks: _e.tick, hits: _e.hits, cleared: _e.cleared, capped: _e.capped };
    _log.count += 1;
    var _name = "bhe_dodge_" + string(_log.count) + ".json";
    var _file = file_text_open_write(_name);
    if (_file != -1) {
        file_text_write_string(_file, json_stringify(_run));
        file_text_close(_file);
    }
    show_debug_message("PP BHE LOG: " + _name + " " + string(_run.pattern) + ", " + string(_e.tick) + " steps, "
        + string(_e.hits) + " hits");
    _log.run = undefined;
}

/// The input mask for a direction vector of any length, or -1 when it is not one of the eight directions.
function pp_bhe_wire_mask(_vx, _vy) {
    var _ax = abs(_vx);
    var _ay = abs(_vy);
    if (_ax > 0.001 && _ay > 0.001 && abs(_ax - _ay) > 0.001) return -1;
    var _mask = 0;
    if (_vx < -0.001) _mask += PP_BHE_LEFT;
    if (_vx > 0.001) _mask += PP_BHE_RIGHT;
    if (_vy < -0.001) _mask += PP_BHE_UP;
    if (_vy > 0.001) _mask += PP_BHE_DOWN;
    return _mask;
}

/// True when a recipe uses warn or moves, so a stick between directions snaps instead of handing over.
function pp_bhe_wire_needs_engine(_pattern) {
    for (var _f = 0; _f < array_length(_pattern.frames); _f++) {
        var _frame = _pattern.frames[_f];
        if (variable_struct_exists(_frame, "warn") && _frame.warn != 0) return true;
        if (variable_struct_exists(_frame, "moves") && array_length(_frame.moves) > 0) return true;
    }
    return false;
}

/// The nearest of the eight directions to a vector between two of them.
function pp_bhe_wire_snap_mask(_vx, _vy) {
    var _ax = abs(_vx);
    var _ay = abs(_vy);
    var _mask = 0;
    if (_vx < -0.001) _mask += PP_BHE_LEFT;
    if (_vx > 0.001) _mask += PP_BHE_RIGHT;
    if (_vy < -0.001) _mask += PP_BHE_UP;
    if (_vy > 0.001) _mask += PP_BHE_DOWN;
    if ((_mask & (PP_BHE_LEFT | PP_BHE_RIGHT)) != 0 && (_mask & (PP_BHE_UP | PP_BHE_DOWN)) != 0) {
        // Diagonal is nearer than the straights only within a small angle of it; otherwise take the nearer straight.
        if (_ax > _ay * 2.414) _mask = _mask & (PP_BHE_LEFT | PP_BHE_RIGHT);
        else if (_ay > _ax * 2.414) _mask = _mask & (PP_BHE_UP | PP_BHE_DOWN);
    }
    return _mask;
}

/// Ticks until a hazard's next burst step is due: -1 for none, -2 for a burst waiting on the edge.
function pp_bhe_wire_burst_in(_hz) {
    if (_hz.next_step >= array_length(_hz.prog)) return -1;
    var _st = _hz.prog[_hz.next_step];
    if (is_undefined(_st.burst)) return -1;
    return (_st.after < 0) ? -2 : (_hz.mark + _st.after - _hz.age);
}

/// The eight way frame for a heading, clockwise from the right, when the game has a sheet named sprite + "_dir".
/// sprite_dir is that sheet's name or "", and dir_index its frame (0 to 7), or -1 when there is none.
function pp_bhe_wire_dir_sheet(_sprite, _dx, _dy) {
    if (_sprite == "") return { sprite_dir: "", dir_index: -1 };
    var _name = _sprite + "_dir";
    if (asset_get_index(_name) == -1) return { sprite_dir: "", dir_index: -1 };
    var _deg = point_direction(0, 0, _dx, _dy);
    return { sprite_dir: _name, dir_index: floor(((_deg + 22.5) mod 360) / 45) };
}

/// Telegraph data for drawing: a spawn about to appear from a known point or the centre (closing box), and each
/// live hazard with its warning left and burst due. Edge and corner spawns are left out: their place is drawn only
/// when they spawn. The boxes and the dotted line are drawn by pp_bhe_wire_telegraphs_draw and pp_bhe_wire_mark.
function pp_bhe_wire_make_telegraphs(_e) {
    var _out = [];
    var _events = _e.pattern.events;
    for (var _i = _e.cursor; _i < array_length(_events); _i++) {
        var _ev = _events[_i];
        var _in = _ev.at - _e.elapsed;
        if (_in > 40) break;
        var _x = -1;
        var _y = -1;
        if (_ev.origin == "point") {
            _x = _ev.ox;
            _y = _ev.oy;
        } else if (_ev.origin == "centre") {
            _x = PP_BHE_CX;
            _y = PP_BHE_CY;
        }
        if (_x >= 0) array_push(_out, { kind: "spawn", x: _x, y: _y, size: _ev.size, warn_left: _ev.warn, spawn_in: _in, burst_in: -1 });
    }
    for (var _h = 0; _h < array_length(_e.hazards); _h++) {
        var _hz = _e.hazards[_h];
        array_push(_out, { kind: "hazard", x: _hz.x, y: _hz.y, size: _hz.size, warn_left: max(0, _hz.warn - _hz.age),
            spawn_in: -1, burst_in: pp_bhe_wire_burst_in(_hz) });
    }
    return _out;
}

/// Draw the closing box before a spawn, the warning outline on a hazard that cannot hit yet, and the opening box
/// before a burst. Call in a Draw event.
function pp_bhe_wire_telegraphs_draw(_arena) {
    var _e = _arena.bhe;
    if (is_undefined(_e)) return;
    var _old_alpha = draw_get_alpha();
    draw_set_alpha(1);
    for (var _i = 0; _i < array_length(_arena.bhe_telegraphs); _i++) {
        var _t = _arena.bhe_telegraphs[_i];
        var _x = _t.x / PP_BHE_PX;
        var _y = _t.y / PP_BHE_PX;
        var _s = _t.size / PP_BHE_PX;
        if (_t.kind == "spawn") {
            var _grow = _t.spawn_in / 4;
            draw_rectangle(_x - _grow, _y - _grow, _x + _s + _grow, _y + _s + _grow, true);
        } else {
            if (_t.warn_left > 0) {
                var _g2 = _t.warn_left / 2;
                draw_rectangle(_x - _g2, _y - _g2, _x + _s + _g2, _y + _s + _g2, true);
            }
            if (_t.burst_in >= 0 && _t.burst_in <= 40) {
                var _inset = _t.burst_in / 4;
                draw_rectangle(_x + _inset, _y + _inset, _x + _s - _inset, _y + _s - _inset, true);
            } else if (_t.burst_in == -2) {
                draw_rectangle(_x - 2, _y - 2, _x + _s + 2, _y + _s + 2, true);
            }
        }
    }
    draw_set_alpha(_old_alpha);
}

/// Draw a dotted line along the heading of every bullet that stands with its direction chosen, for the whole time
/// it stands once its warning is over. Call in a Draw event.
function pp_bhe_wire_mark(_arena) {
    var _e = _arena.bhe;
    if (is_undefined(_e)) return;
    var _old_alpha = draw_get_alpha();
    draw_set_alpha(1);
    for (var _h = 0; _h < array_length(_e.hazards); _h++) {
        var _hz = _e.hazards[_h];
        if (_hz.spd != 0 || array_length(_hz.prog) == 0 || _hz.age <= _hz.warn) continue;
        var _half = _hz.size / 2;
        var _cx = (_hz.x + _half) / PP_BHE_PX;
        var _cy = (_hz.y + _half) / PP_BHE_PX;
        var _ux = _hz.dx / PP_BHE_TRIG_ONE;
        var _uy = _hz.dy / PP_BHE_TRIG_ONE;
        for (var _d = 4; _d < 96; _d += 8) {
            draw_line(_cx + _ux * _d, _cy + _uy * _d, _cx + _ux * (_d + 4), _cy + _uy * (_d + 4));
        }
    }
    draw_set_alpha(_old_alpha);
}

/// Copy the engine's state into the arena struct the game draws from and the shipped code could continue from.
function pp_bhe_wire_publish(_arena, _hit, _warning) {
    var _e = _arena.bhe;
    _arena.phase_steps = _e.tick;
    _arena.warn_steps = _e.warn_steps;
    _arena.ended = _e.ended;
    _arena.cleared = _e.cleared;
    _arena.capped = _e.capped;
    _arena.bhe_telegraphs = pp_bhe_wire_make_telegraphs(_e);
    if (_warning) return;

    var _m = _arena.marker;
    _m.x = _e.x / PP_BHE_PX;
    _m.y = _e.y / PP_BHE_PX;
    _m.inv = _e.inv;
    var _trail = [{ x: floor(_m.x), y: floor(_m.y) }];
    for (var _i = 0; _i < min(3, array_length(_m.trail)); _i++) array_push(_trail, _m.trail[_i]);
    _m.trail = _trail;

    _arena.hits = _e.hits;
    if (_hit) _arena.hit_flash = 6;
    if (_arena.hit_flash > 0) _arena.hit_flash -= 1;

    _arena.emitter.elapsed = _e.elapsed;
    _arena.emitter.cursor = _e.cursor;
    _arena.emitter.done = _e.emitter_done;
    _arena.emitter.rng.state = _e.rng;

    var _out = [];
    for (var _h = 0; _h < array_length(_e.hazards); _h++) {
        var _hz = _e.hazards[_h];
        var _frame = _arena.pattern.frames[_hz.group];
        var _sprite = variable_struct_exists(_frame, "sprite") ? _frame.sprite : "";
        var _sheet = pp_bhe_wire_dir_sheet(_sprite, _hz.dx, _hz.dy);
        array_push(_out, {
            x: _hz.x / PP_BHE_PX,
            y: _hz.y / PP_BHE_PX,
            dir: point_direction(0, 0, _hz.dx, _hz.dy),
            curve: -_frame.curve,
            speed: _hz.spd / PP_BHE_SPEED_PX,
            sprite: _sheet.sprite_dir != "" ? _sheet.sprite_dir : _sprite,
            sprite_dir: _sheet.sprite_dir,
            dir_index: _sheet.dir_index,
            warn: _hz.warn,
            warn_left: max(0, _hz.warn - _hz.age),
            burst_in: pp_bhe_wire_burst_in(_hz),
            standing: _hz.spd == 0,
            accel: _frame.accel,
            life: _hz.life,
            age: _hz.age,
            size: _hz.size / PP_BHE_PX,
            wobble_amp: _frame.wobble.amp,
            wobble_period: _frame.wobble.period,
            alive: true,
            outside_steps: _hz.outside_steps
        });
    }
    _arena.hazards = _out;
}
