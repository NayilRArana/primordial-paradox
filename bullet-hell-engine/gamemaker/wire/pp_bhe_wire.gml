/// pp_bhe_wire: puts the whole-number engine (pp_bhe) under the game's dodge arena.
///
/// To wire it in: add pp_bhe and this script to the game, and rename `pp_arena_new`, `pp_arena_step` and
/// `pp_arena_draw` in pp_dodge_arena to their `_float` names, `pp_battle_draw_enemy_big` and
/// `pp_battle_draw_band_frame` likewise. Nothing else changes: the battle director calls the same names,
/// and drawing reads the same arena struct, because every step is published back into it.
///
/// Every pattern, mercy band and status effect runs on the whole-number engine. A phase steered by an analogue
/// stick at an angle that is not one of the eight directions moves to the shipped code from that step on,
/// except for patterns with warn, moves, fade, unseen, an actor, a mode, shifts or an echo, where it snaps
/// to the nearest direction and stays on the engine. Keys held during the warning are passed on.

/// pp_arena_new, with the whole-number engine attached as `bhe`.
/// The power is given by whose dodge it is (hero or zander flash, percy tide, hadrian helm, konrad slow),
/// read from the pattern fields the game carries when it has them, else from the pattern id; the global
/// `pp_bhe_power` overrides it. The power key is the game's confirm action.
function pp_arena_new(_pattern, _seed, _attack_value, _intensity = undefined) {
    var _arena = pp_arena_new_float(_pattern, _seed, _attack_value, _intensity);
    _arena.bhe = undefined;
    _arena.bhe_mask = 0;
    _arena.bhe_rate = PP_BHE_FULL_RATE;
    _arena.bhe_seed = _seed;
    _arena.bhe_power = pp_bhe_wire_power_of(_pattern);
    _arena.bhe_shield_flash = 0;
    _arena.bhe_shield_stopped = 0;
    _arena.pp_bhe_ring = 0;
    _arena.pp_bhe_prev_charge = PP_BHE_POWER_MAX;
    _arena.bhe_prev_left = 0;
    if (variable_global_exists("pp_bhe_on") && !global.pp_bhe_on) return _arena;
    _arena.bhe = pp_bhe_arena_new(pp_bhe_compile(_pattern, _arena.intensity.band, _arena.intensity.speed_mult), _seed, _arena.bhe_power);
    _arena.pp_bhe_prev_charge = _arena.bhe.power_charge;
    global.pp_bhe_wire_arena = _arena;
    return _arena;
}

/// The power for a dodge: the global override, then a power, owner, enemy or hero field on the pattern,
/// then the pattern id, else flash.
function pp_bhe_wire_power_of(_pattern) {
    if (variable_global_exists("pp_bhe_power")) return global.pp_bhe_power;
    var _who = "";
    var _fields = ["power", "owner", "enemy", "hero"];
    for (var _i = 0; _i < array_length(_fields); _i++) {
        if (variable_struct_exists(_pattern, _fields[_i])) {
            var _value = variable_struct_get(_pattern, _fields[_i]);
            if (is_string(_value)) _who += string_lower(_value) + " ";
            else return _value;
        }
    }
    _who += string_lower(string(_pattern.id));
    if (string_pos("percy", _who) > 0) return "tide";
    if (string_pos("hadrian", _who) > 0) return "helm";
    if (string_pos("konrad", _who) > 0) return "slow";
    return "flash";
}

/// A power kind as the name the replay and the words window use, or "" for none.
function pp_bhe_power_name(_kind) {
    if (_kind == 1) return "flash";
    if (_kind == 2) return "tide";
    if (_kind == 3) return "helm";
    if (_kind == 4) return "slow";
    return "";
}

/// pp_arena_step. Same arguments, same answer.
function pp_arena_step(_arena, _vx, _vy) {
    if (is_undefined(_arena.bhe)) return pp_arena_step_float(_arena, _vx, _vy);
    if (_arena.ended) return { hit: false, cleared: _arena.cleared, ended: true };
    global.pp_bhe_wire_arena = _arena;

    var _warning = (_arena.warn_steps > 0);
    var _mask = pp_bhe_wire_mask(_vx, _vy);
    if (_mask < 0 && pp_bhe_wire_needs_engine(_arena.pattern)) {
        _mask = pp_bhe_wire_snap_mask(_vx, _vy);   // warn, moves, fade, unseen, actor, modes, shifts, echo: stay on the engine
    }
    if (_mask < 0) {
        // Not one of the eight directions: the shipped code takes over from the same state.
        pp_recipe_compile(_arena.emitter);
        _arena.bhe = undefined;
        if (variable_global_exists("pp_bhe_log")) global.pp_bhe_log.run = undefined;     // not a whole recording any more
        return pp_arena_step_float(_arena, _vx, _vy);
    }
    if (pp_action("confirm")) _mask += PP_BHE_POWER_KEY;
    _arena.bhe_mask = _mask;
    _arena.bhe_rate = ((_mask & (PP_BHE_LEFT | PP_BHE_RIGHT | PP_BHE_UP | PP_BHE_DOWN)) == 0)
        ? PP_BHE_FULL_RATE : floor(point_distance(0, 0, _vx, _vy) * PP_BHE_FULL_RATE + 0.5);
    if (!_warning) pp_arena_fx_step(_arena);
    var _hit = pp_bhe_arena_step(_arena.bhe, _mask, _arena.bhe_rate);
    pp_bhe_log_step(_arena);
    pp_bhe_wire_publish(_arena, _hit, _warning);
    return { hit: _hit, cleared: _arena.cleared, ended: _arena.ended };
}

/// pp_arena_draw: the shipped drawing first, then the engine overlay (lines, shield, effects, warnings,
/// announcements, glints, the aim marker and the charge ring), with the heart drawn last of all.
function pp_arena_draw(_arena) {
    pp_arena_draw_float(_arena);
    pp_bhe_wire_overlay(_arena);
}

// ---- proof from a running game. Dead unless the environment names PP_BHE_LOG=1.
//
// Each finished dodge is written to the save folder as bhe_dodge_1.json, bhe_dodge_2.json and so on: its pattern, band,
// seed, power, every input and the state hash of every step. `python -m bhe logs FOLDER` plays each one again in Python and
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
        var _pname = pp_bhe_power_name(_e.power_kind);
        if (_pname != "") _log.run.power = _pname;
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

/// True when a recipe uses anything only the engine plays right: warn, moves, fade, unseen, an actor, a
/// mode, shifts or an echo. A stick between directions then snaps instead of handing over.
function pp_bhe_wire_needs_engine(_pattern) {
    if (variable_struct_exists(_pattern, "actor")) return true;
    if (variable_struct_exists(_pattern, "echo")) return true;
    if (variable_struct_exists(_pattern, "shifts") && is_array(_pattern.shifts) && array_length(_pattern.shifts) > 0) return true;
    if (variable_struct_exists(_pattern, "mode")) {
        var _mode = _pattern.mode;
        if (_mode == "guard" || _mode == "lines" || _mode == 1 || _mode == 2) return true;
    }
    for (var _f = 0; _f < array_length(_pattern.frames); _f++) {
        var _frame = _pattern.frames[_f];
        if (variable_struct_exists(_frame, "warn") && _frame.warn != 0) return true;
        if (variable_struct_exists(_frame, "moves") && array_length(_frame.moves) > 0) return true;
        if (variable_struct_exists(_frame, "fade")) return true;
        if (variable_struct_exists(_frame, "unseen")) return true;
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

// ---- pictures. The game loads its art while it runs (pp_art), so a sheet is found by its art index name, never with
// asset_get_index, which knows only sprites built into the project and answered -1 for every sheet the engine asked for.

/// Draw one frame of a sheet with its middle at x, y. False when the game has no such sheet.
function pp_bhe_wire_pic(_name, _frame, _x, _y) {
    if (!pp_art_has(_name)) return false;
    var _info = pp_art_info(_name);
    pp_art_draw_plain(_name, _frame mod _info.frames, floor(_x - _info.frame_w / 2), floor(_y - _info.frame_h / 2));
    return true;
}

/// The sheet for a bullet as wide as the bullet: its own, its spinning one, the one for its heading, or its copy at that
/// size ("_s8" and so on). The arena draws a block when the widths differ.
function pp_bhe_wire_sheet_for(_sprite, _size, _dx, _dy) {
    if (_sprite == "") return "";
    var _name = _sprite;
    if (!pp_art_has(_name) && pp_art_has(_name + "_spin")) _name += "_spin";
    var _heading = _name + "_d" + string(floor(((point_direction(0, 0, _dx, _dy) + 22.5) mod 360) / 45));
    if (pp_art_has(_heading)) _name = _heading;
    if (!pp_art_has(_name) || pp_art_info(_name).frame_w == _size) return _name;
    var _sized = _name + "_s" + string(_size);
    return pp_art_has(_sized) ? _sized : _name;
}

/// The eight way frame for a heading, clockwise from the right, when the game has a sheet named sprite + "_dir".
/// sprite_dir is that sheet's name or "", and dir_index its frame (0 to 7), or -1 when there is none.
function pp_bhe_wire_dir_sheet(_sprite, _dx, _dy) {
    if (_sprite == "") return { sprite_dir: "", dir_index: -1 };
    var _name = _sprite + "_dir";
    if (!pp_art_has(_name)) return { sprite_dir: "", dir_index: -1 };
    var _deg = point_direction(0, 0, _dx, _dy);
    return { sprite_dir: _name, dir_index: floor(((_deg + 22.5) mod 360) / 45) };
}

/// Telegraph data for drawing: a spawn about to appear from a known point or the centre (closing box), each
/// live hazard with its warning left, burst due and faint stretch left, and each unseen hazard in its hidden
/// stretch with whether its glint shows this tick (6 steps of every 12). Edge and corner spawns are left out:
/// their place is drawn only when they spawn. The boxes, the dotted line and the glints are drawn by
/// pp_bhe_wire_telegraphs_draw and pp_bhe_wire_mark.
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
        if (_x >= 0) array_push(_out, { kind: "spawn", x: _x, y: _y, size: _ev.size, warn_left: _ev.warn,
            spawn_in: _in, burst_in: -1, faint_left: 0, glint: false, age: 0 });
    }
    for (var _h = 0; _h < array_length(_e.hazards); _h++) {
        var _hz = _e.hazards[_h];
        if (!pp_bhe_hazard_visible(_hz)) {
            array_push(_out, { kind: "unseen", x: _hz.x, y: _hz.y, size: _hz.size,
                warn_left: max(0, _hz.warn - _hz.age), spawn_in: -1, burst_in: -1, faint_left: 0,
                glint: ((_hz.age mod 12) < 6), age: _hz.age });
        } else {
            array_push(_out, { kind: "hazard", x: _hz.x, y: _hz.y, size: _hz.size, warn_left: max(0, _hz.warn - _hz.age),
                spawn_in: -1, burst_in: pp_bhe_wire_burst_in(_hz), faint_left: pp_bhe_hazard_faint_left(_hz),
                glint: false, age: _hz.age });
        }
    }
    return _out;
}

/// Draw the closing box before a spawn, the warning outline on a hazard that cannot hit yet, the opening box
/// before a burst, the same closing box in a hazard last 14 faint steps, and a glint where an unseen hazard
/// is while it is out of sight. Call in a Draw event.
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
        } else if (_t.kind == "unseen") {
            if (_t.glint) {
                if (!pp_bhe_wire_pic("spr_pp_fx_glint", floor(_t.age / 4) mod 3, _x + _s / 2, _y + _s / 2)) draw_rectangle(_x - 2, _y - 2, _x + _s + 2, _y + _s + 2, true);
            }
        } else {
            if (_t.warn_left > 0) {
                var _g2 = _t.warn_left / 2;
                draw_rectangle(_x - _g2, _y - _g2, _x + _s + _g2, _y + _s + _g2, true);
            }
            if (_t.faint_left > 0 && _t.faint_left <= 14) {
                var _g3 = _t.faint_left / 2;
                draw_rectangle(_x - _g3, _y - _g3, _x + _s + _g3, _y + _s + _g3, true);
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
        if (!pp_bhe_hazard_visible(_hz)) continue;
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
/// Beyond the old fields it publishes the wire contract: mode, facing, the three line heights in px, glide
/// ticks left, ticks to the next shift, the power kind, charge and ticks left, the flash aim point while
/// aiming, and the unseen enemy feet while they glint (9 steps of every 16). Unseen hazards in a hidden
/// stretch are left out of arena.hazards, and a faint hazard is published with its `_faint` sheet when the
/// game has one.
function pp_bhe_wire_publish(_arena, _hit, _warning) {
    var _e = _arena.bhe;
    _arena.phase_steps = _e.tick;
    _arena.warn_steps = _e.warn_steps;
    _arena.ended = _e.ended;
    _arena.cleared = _e.cleared;
    _arena.capped = _e.capped;
    _arena.mode = _e.mode;
    _arena.facing = _e.facing;
    _arena.lines = [_e.lines[0] / PP_BHE_PX, _e.lines[1] / PP_BHE_PX, _e.lines[2] / PP_BHE_PX];
    _arena.glide = _e.glide;
    _arena.shift_in = pp_bhe_shift_in(_e);
    _arena.pp_bhe_power_kind = _e.power_kind;
    _arena.pp_bhe_power_charge = _e.power_charge;
    _arena.pp_bhe_power_active = _e.power_left;
    if (_e.aiming) {
        var _target = pp_bhe_flash_target(_e);
        if (!is_undefined(_target)) {
            _arena.pp_bhe_power_aim_x = _target.x / PP_BHE_PX;
            _arena.pp_bhe_power_aim_y = _target.y / PP_BHE_PX;
        } else {
            _arena.pp_bhe_power_aim_x = undefined;
            _arena.pp_bhe_power_aim_y = undefined;
        }
    } else {
        _arena.pp_bhe_power_aim_x = undefined;
        _arena.pp_bhe_power_aim_y = undefined;
    }
    if (!is_undefined(_e.enemy) && _e.enemy.unseen && ((_e.tick mod 16) < 9)) {
        _arena.pp_bhe_unseen_feet = { x: _e.enemy.x / PP_BHE_PX, y: _e.enemy.y / PP_BHE_PX };
    } else {
        _arena.pp_bhe_unseen_feet = undefined;
    }
    if (_e.power_kind == 1 && _e.power_left > 0 && _arena.bhe_prev_left == 0) {
        pp_audio_sfx("sfx", "sfx_pp_flash_step");   // a flash goes, or a parry is made
    }
    _arena.bhe_prev_left = _e.power_left;
    if (_e.stopped > _arena.bhe_shield_stopped) {
        _arena.bhe_shield_stopped = _e.stopped;
        _arena.bhe_shield_flash = 6;
    } else if (_arena.bhe_shield_flash > 0) {
        _arena.bhe_shield_flash -= 1;
    }
    if (_e.power_kind != 0 && _e.power_charge >= PP_BHE_POWER_MAX && _arena.pp_bhe_prev_charge < PP_BHE_POWER_MAX) {
        _arena.pp_bhe_ring = 10;
    } else if (_arena.pp_bhe_ring > 0) {
        _arena.pp_bhe_ring -= 1;
    }
    _arena.pp_bhe_prev_charge = _e.power_charge;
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
        if (!pp_bhe_hazard_visible(_hz)) continue;
        var _sprite = (_hz.group < 0) ? "spr_pp_bul_echo" : "";     // no group: a mark left by the echo field
        var _curve = 0;
        var _accel = 0;
        var _wobble_amp = 0;
        var _wobble_period = 60;
        if (_hz.group >= 0 && _hz.group < array_length(_arena.pattern.frames)) {
            var _frame = _arena.pattern.frames[_hz.group];
            _sprite = variable_struct_exists(_frame, "sprite") ? _frame.sprite : "";
            _curve = -_frame.curve;
            _accel = _frame.accel;
            _wobble_amp = _frame.wobble.amp;
            _wobble_period = _frame.wobble.period;
        }
        var _sheet = pp_bhe_wire_dir_sheet(_sprite, _hz.dx, _hz.dy);
        var _shown = (_sheet.sprite_dir != "") ? _sheet.sprite_dir : _sprite;
        var _faint = pp_bhe_hazard_faint(_hz);
        if (_faint && _sprite != "") {
            var _fname = _sprite + "_faint";
            if (pp_art_has(_fname)) _shown = _fname;
        }
        _shown = pp_bhe_wire_sheet_for(_shown, _hz.size / PP_BHE_PX, _hz.dx, _hz.dy);
        array_push(_out, {
            x: _hz.x / PP_BHE_PX,
            y: _hz.y / PP_BHE_PX,
            dir: point_direction(0, 0, _hz.dx, _hz.dy),
            curve: _curve,
            speed: _hz.spd / PP_BHE_SPEED_PX,
            sprite: _shown,
            sprite_dir: _sheet.sprite_dir,
            dir_index: _sheet.dir_index,
            warn: _hz.warn,
            warn_left: max(0, _hz.warn - _hz.age),
            burst_in: pp_bhe_wire_burst_in(_hz),
            standing: _hz.spd == 0,
            accel: _accel,
            life: _hz.life,
            age: _hz.age,
            size: _hz.size / PP_BHE_PX,
            wobble_amp: _wobble_amp,
            wobble_period: _wobble_period,
            faint: _faint,
            faint_left: pp_bhe_hazard_faint_left(_hz),
            alive: true,
            outside_steps: _hz.outside_steps
        });
    }
    _arena.hazards = _out;
}

// ---- the overlay drawn over the shipped drawing, and the two battle windows stood in for.

/// Everything the engine adds over the shipped arena drawing: the rails, the shield, power effects, the
/// telegraphs and dotted lines, the shift announcement and glints, the flash aim marker and the charge
/// ring, and the heart last, in front of everything.
function pp_bhe_wire_overlay(_arena) {
    var _e = _arena.bhe;
    if (is_undefined(_e)) return;
    var _old_alpha = draw_get_alpha();
    draw_set_alpha(1);
    if (!is_undefined(_e.enemy) && _e.enemy.y / PP_BHE_PX > 115) pp_bhe_wire_draw_actor(_arena);
    draw_set_alpha(1);
    pp_bhe_wire_draw_lines(_arena);
    pp_bhe_wire_telegraphs_draw(_arena);
    pp_bhe_wire_mark(_arena);
    pp_bhe_wire_draw_shield(_arena);
    pp_bhe_wire_draw_effects(_arena);
    pp_bhe_wire_draw_shift(_arena);
    pp_bhe_wire_draw_heart(_arena);
    draw_set_alpha(_old_alpha);
}

/// The three rails across the box, the player's bright and the others dim.
function pp_bhe_wire_draw_lines(_arena) {
    var _e = _arena.bhe;
    if (_e.mode != PP_BHE_MODE_LINES) return;
    var _x1 = PP_BHE_X1 / PP_BHE_PX;
    var _x2 = PP_BHE_X2 / PP_BHE_PX;
    for (var _i = 0; _i < 3; _i++) {
        var _y = _e.lines[_i] / PP_BHE_PX;
        draw_set_colour((_i == _e.line) ? c_white : c_navy);
        draw_line(_x1, _y, _x2, _y);
    }
    draw_set_colour(c_white);
}

/// The guard shield on its facing side of the heart, brighter for 6 steps after it stops something.
function pp_bhe_wire_draw_shield(_arena) {
    var _e = _arena.bhe;
    if (_e.mode != PP_BHE_MODE_GUARD) return;
    if (_e.power_kind == 3 && _e.power_left > 0) return;   // with helm in guard the shield is gone
    var _cx = (_e.x + PP_BHE_MARKER_HALF) / PP_BHE_PX;
    var _cy = (_e.y + PP_BHE_MARKER_HALF) / PP_BHE_PX;
    if (pp_bhe_wire_pic("spr_pp_guard", _e.facing + ((_arena.bhe_shield_flash > 0) ? 4 : 0), _cx, _cy)) return;
    draw_set_colour((_arena.bhe_shield_flash > 0) ? c_lime : c_white);
    if (_e.facing == 0) draw_rectangle(_cx - 12, _cy - 18, _cx + 12, _cy - 14, false);
    else if (_e.facing == 1) draw_rectangle(_cx + 14, _cy - 12, _cx + 18, _cy + 12, false);
    else if (_e.facing == 2) draw_rectangle(_cx - 12, _cy + 14, _cx + 12, _cy + 18, false);
    else draw_rectangle(_cx - 18, _cy - 12, _cx - 14, _cy + 12, false);
    draw_set_colour(c_white);
}

/// Power effects: a flash leaves sparks, a tide washes water or a wave along its rail, helm and slowed
/// time show their marks, the ghost heart shows while nothing can hit, and a charged power rings.
function pp_bhe_wire_draw_effects(_arena) {
    var _e = _arena.bhe;
    var _cx = (_e.x + PP_BHE_MARKER_HALF) / PP_BHE_PX;
    var _cy = (_e.y + PP_BHE_MARKER_HALF) / PP_BHE_PX;
    if (_e.power_kind == 1 && _e.power_left > 0) {
        var _m = _arena.marker;
        for (var _i = 0; _i < array_length(_m.trail); _i++) {
            var _tx = _m.trail[_i].x + 4;
            var _ty = _m.trail[_i].y + 4;
            if (!pp_bhe_wire_pic("spr_pp_fx_sparks", (_e.tick + _i) mod 6, _tx, _ty)) draw_rectangle(_tx - 1, _ty - 1, _tx + 1, _ty + 1, false);
        }
    }
    if (_e.aiming) {
        var _aim = pp_bhe_flash_target(_e);
        if (!is_undefined(_aim)) {
            var _ax = _aim.x / PP_BHE_PX;
            var _ay = _aim.y / PP_BHE_PX;
            var _fr = (_e.power_charge >= PP_BHE_POWER_MAX) ? (floor(_e.tick / 6) mod 2) : 2;
            if (!pp_bhe_wire_pic("spr_pp_fx_aim", _fr, _ax, _ay)) {
                draw_set_colour((_e.power_charge >= PP_BHE_POWER_MAX) ? c_white : c_navy);
                draw_rectangle(_ax - 6, _ay - 6, _ax + 6, _ay + 6, true);
                draw_set_colour(c_white);
            }
        }
    }
    if (_e.power_kind == 2 && _e.power_left > 0) {
        if (_e.mode == PP_BHE_MODE_LINES) {
            var _reach = 10 + 4 * (_e.wave_age + 1);
            draw_set_colour(c_aqua);
            draw_line((_e.wave_x / PP_BHE_PX) - _reach, _e.wave_y / PP_BHE_PX,
                (_e.wave_x / PP_BHE_PX) + _reach, _e.wave_y / PP_BHE_PX);
            draw_set_colour(c_white);
        } else {
            if (!pp_bhe_wire_pic("spr_pp_fx_aura", floor(_e.tick / 6) mod 4, _cx, _cy)) draw_rectangle(_cx - 16, _cy - 16, _cx + 16, _cy + 16, true);
        }
    }
    if (_e.power_kind == 4 && _e.power_left > 0) {
        if (!pp_bhe_wire_pic("spr_pp_fx_clock", floor(_e.tick / 15) mod 8, _cx, _cy)) draw_line(_cx, _cy, _cx + 10 * cos(_e.tick * 0.1), _cy + 10 * sin(_e.tick * 0.1));
    }
    if (_e.power_kind == 3 && _e.power_left > 0) {
        pp_bhe_wire_pic("spr_pp_soul_ghost", floor(_e.tick / 15) mod 2, _cx, _cy);
    }
    if (_arena.pp_bhe_ring > 0) {
        var _ring_r = 8 + (10 - _arena.pp_bhe_ring);
        for (var _k = 0; _k < 8; _k++) {
            var _ang = _k * 45;
            var _dx8 = lengthdir_x(_ring_r, _ang);
            var _dy8 = lengthdir_y(_ring_r, _ang);
            draw_rectangle(_cx + _dx8 - 1, _cy + _dy8 - 1, _cx + _dx8 + 1, _cy + _dy8 + 1, false);
        }
    }
}

/// For 45 steps before a shift, its name stands over the box, with what will be where it will be blinking:
/// the guard plates, the dashed rails, or four arrows into free play, and dots from the heart to its place.
function pp_bhe_wire_draw_shift(_arena) {
    var _e = _arena.bhe;
    var _in = pp_bhe_shift_in(_e);
    if (_in <= 0 || _in > 45) return;
    var _next = _e.pattern.shifts[_e.shift_idx];
    var _word = "BREAK FREE!";
    if (_next.mode == PP_BHE_MODE_GUARD) _word = "SHIELD!";
    else if (_next.mode == PP_BHE_MODE_LINES) _word = "RAILS!";
    var _x1 = PP_BHE_X1 / PP_BHE_PX;
    var _x2 = PP_BHE_X2 / PP_BHE_PX;
    var _y1 = PP_BHE_Y1 / PP_BHE_PX;
    var _y2 = PP_BHE_Y2 / PP_BHE_PX;
    var _cx = (_e.x + PP_BHE_MARKER_HALF) / PP_BHE_PX;
    var _cy = (_e.y + PP_BHE_MARKER_HALF) / PP_BHE_PX;
    var _recent = ((_e.tick >= 0) && (((_e.tick - _in) mod 16) < 8));
    draw_set_colour(c_white);
    pp_font_draw_centre(_word, (PP_BHE_X1 + PP_BHE_X2) / 2 / PP_BHE_PX, _y1 - 10, 1);
    if (_recent) {
        if (_next.mode == PP_BHE_MODE_GUARD) {
            draw_rectangle(_x1 - 4, _y1 - 4, _x2 + 4, _y1, false);
            draw_rectangle(_x1 - 4, _y2, _x2 + 4, _y2 + 4, false);
            draw_rectangle(_x1 - 4, _y1, _x1, _y2, false);
            draw_rectangle(_x2, _y1, _x2 + 4, _y2, false);
        } else if (_next.mode == PP_BHE_MODE_LINES) {
            for (var _i = 0; _i < 3; _i++) {
                var _ly = _next.lines[_i] / PP_BHE_PX;
                for (var _x = _x1; _x < _x2; _x += 10) draw_line(_x, _ly, _x + 5, _ly);
            }
        } else {
            draw_line(_cx, _cy, _x1, _y1);
            draw_line(_cx, _cy, _x2, _y1);
            draw_line(_cx, _cy, _x1, _y2);
            draw_line(_cx, _cy, _x2, _y2);
        }
    }
    var _tx = _cx;
    var _ty = _cy;
    if (_next.mode == PP_BHE_MODE_GUARD) {
        _tx = PP_BHE_CX / PP_BHE_PX;
        _ty = PP_BHE_CY / PP_BHE_PX;
    } else if (_next.mode == PP_BHE_MODE_LINES) {
        var _best = 0;
        var _best_d = abs(_next.lines[0] - (_e.y + PP_BHE_MARKER_HALF));
        for (var _j = 1; _j < 3; _j++) {
            var _d = abs(_next.lines[_j] - (_e.y + PP_BHE_MARKER_HALF));
            if (_d < _best_d) {
                _best_d = _d;
                _best = _j;
            }
        }
        _ty = _next.lines[_best] / PP_BHE_PX;
    }
    if (_tx != _cx || _ty != _cy) {
        for (var _s = 4; _s < 80; _s += 8) {
            var _frac = _s / 80;
            var _px = _cx + (_tx - _cx) * _frac;
            var _py = _cy + (_ty - _cy) * _frac;
            if (point_distance(_cx, _cy, _px, _py) >= point_distance(_cx, _cy, _tx, _ty)) break;
            draw_rectangle(_px - 1, _py - 1, _px + 1, _py + 1, false);
        }
    }
}

/// The heart, last, in front of everything: the power soul sheet when the game has it, else a block.
function pp_bhe_wire_draw_heart(_arena) {
    var _e = _arena.bhe;
    var _m = _arena.marker;
    var _cx = _m.x + 4;
    var _cy = _m.y + 4;
    var _names = ["", "spr_pp_soul_zander", "spr_pp_soul_percy", "spr_pp_soul_hadrian", "spr_pp_soul_konrad"];
    var _soul = (_e.power_kind >= 1 && _e.power_kind <= 4) ? _names[_e.power_kind] : "";
    // Frames 0 and 1 are the pulse, 2 the white hit flash and 3 the trail, as the game's own arena reads them.
    var _frame = floor(_e.tick / 20) mod 2;
    if (_arena.hit_flash > 0 && (_arena.hit_flash div 2) mod 2 == 0) _frame = 2;
    if (_soul != "" && pp_art_has(_soul)) {
        if (_m.inv <= 0 || (_m.inv div 4) mod 2 != 0) pp_bhe_wire_pic(_soul, _frame, _cx, _cy);
        return;
    }
    if (pp_arena_soul_sprite(_arena) != "") return;         // the game has already drawn its own heart
    draw_set_colour(c_red);
    draw_rectangle(_m.x, _m.y, _m.x + 8, _m.y + 8, false);
    draw_set_colour(c_white);
}

/// The words and the charge bar in the command window, and the state word itself as the answer.
function pp_bhe_wire_words(_arena) {
    var _e = _arena.bhe;
    if (is_undefined(_e) || _e.power_kind == 0) return "";
    var _name = "";
    var _line1 = "";
    var _line2 = "";
    if (_e.power_kind == 1) {
        if (_e.mode == PP_BHE_MODE_GUARD) {
            _name = "Parry";
            _line1 = "PRESS Z AS A SHOT LANDS";
            _line2 = "A STOP RECHARGES IT";
        } else if (_e.mode == PP_BHE_MODE_LINES) {
            _name = "Flash";
            _line1 = "HOLD Z, PICK A RAIL";
            _line2 = "LET GO TO DASH TO IT";
        } else {
            _name = "Flash";
            _line1 = "HOLD Z, AIM, LET GO TO DASH";
            _line2 = "UNTOUCHABLE WHILE IT FLIES";
        }
    } else if (_e.power_kind == 2) {
        if (_e.mode == PP_BHE_MODE_GUARD) {
            _name = "Tide";
            _line1 = "A SECOND SHIELD BEHIND YOU";
            _line2 = "IT GUARDS, IT DOES NOT WASH";
        } else if (_e.mode == PP_BHE_MODE_LINES) {
            _name = "Wave";
            _line1 = "A WAVE RUNS ALONG YOUR RAIL";
            _line2 = "HOP OFF AND YOU CAN BE HIT";
        } else {
            _name = "Tide";
            _line1 = "RIDE THE WASH THROUGH SHOTS";
            _line2 = "IT EATS WHAT IT TOUCHES";
        }
    } else if (_e.power_kind == 3) {
        _name = "Helm";
        _line1 = "NOTHING HURTS FOR A WHILE";
        _line2 = (_e.mode == PP_BHE_MODE_FREE) ? "SHOTS PASS THROUGH YOU" : "SHOTS VANISH AND RECHARGE";
    } else {
        _name = "Slow";
        _line1 = "EVERYTHING ELSE CRAWLS";
        _line2 = (_e.mode == PP_BHE_MODE_GUARD) ? "STOPPED SHOTS ADD TIME" : "YOU KEEP YOUR SPEED";
    }
    var _state = "WAIT";
    if (_e.aiming) _state = (_e.power_charge >= PP_BHE_POWER_MAX) ? "LET GO!" : "NOT YET";
    else if (_e.power_left > 0) _state = "ACTIVE";
    else if (_e.power_charge >= PP_BHE_POWER_MAX) _state = "READY";
    var _old_alpha = draw_get_alpha();
    var _old_colour = draw_get_colour();
    draw_set_alpha(1);
    draw_set_colour(c_white);
    pp_font_draw("Z " + string_upper(_name) + "  " + _state, 16, 176, 1);
    var _frac = 0;
    if (_e.power_left > 0 && _e.pow_dur > 0) _frac = _e.power_left / _e.pow_dur;
    else _frac = _e.power_charge / PP_BHE_POWER_MAX;
    draw_rectangle(16, 188, 240, 194, true);
    if (_frac > 0) draw_rectangle(16, 188, 16 + 224 * _frac, 194, false);
    pp_font_draw(_line1, 16, 202, 1);
    pp_font_draw(_line2, 16, 214, 1);
    draw_set_colour(_old_colour);
    draw_set_alpha(_old_alpha);
    return _state;
}

/// The command window frame with the power words in it while a dodge runs on the engine.
function pp_battle_draw_band_frame() {
    var _arena = undefined;
    if (variable_global_exists("pp_bhe_wire_arena")) _arena = global.pp_bhe_wire_arena;
    if (is_undefined(_arena) || !variable_struct_exists(_arena, "bhe") || is_undefined(_arena.bhe)) {
        pp_battle_draw_band_frame_float();
        return;
    }
    pp_battle_draw_band_frame_float();
    pp_bhe_wire_words(_arena);
}

/// Where the next live strike will go, found by looking down the acts to the one that makes the weapon
/// live: from the fist to the tip it will reach, and whether it sweeps. Undefined when there is none.
function pp_bhe_wire_strike_preview(_e) {
    var _en = _e.enemy;
    var _acts = _e.pattern.actor.acts;
    for (var _i = _en.next_act; _i < array_length(_acts); _i++) {
        var _act = _acts[_i];
        if (is_undefined(_act.live) || !_act.live) continue;
        var _fist = pp_bhe_enemy_fist(_e);
        var _ux = _fist.ux;
        var _uy = _fist.uy;
        if (_act.aim) {
            var _dx = (_e.x + PP_BHE_MARKER_HALF) - _fist.x;
            var _dy = (_e.y + PP_BHE_MARKER_HALF) - _fist.y;
            var _d = pp_bhe_length(_dx, _dy);
            if (_d != 0) {
                _ux = pp_bhe_round_div(_dx * 256 * PP_BHE_TRIG_ONE, _d);
                _uy = pp_bhe_round_div(_dy * 256 * PP_BHE_TRIG_ONE, _d);
            }
        } else if (_act.angle >= 0) {
            var _t = pp_bhe_cos_sin(_act.angle);
            _ux = _t.c;
            _uy = _t.s;
        }
        var _sweep = false;
        if (!is_undefined(_act.turn) && _act.turn != 0) {
            _sweep = true;
            var _turned = pp_bhe_rotate(_ux, _uy, _act.turn);
            _ux = _turned.x;
            _uy = _turned.y;
        }
        var _reach = is_undefined(_act.reach) ? _en.reach : _act.reach;
        return {
            x1: _fist.x, y1: _fist.y,
            x2: _fist.x + pp_bhe_round_div(_fist.ux * _en.reach, PP_BHE_TRIG_ONE),
            y2: _fist.y + pp_bhe_round_div(_fist.uy * _en.reach, PP_BHE_TRIG_ONE),
            x3: _fist.x + pp_bhe_round_div(_ux * _reach, PP_BHE_TRIG_ONE),
            y3: _fist.y + pp_bhe_round_div(_uy * _reach, PP_BHE_TRIG_ONE),
            sweep: _sweep
        };
    }
    return undefined;
}

/// Where an enemy about to come down on the player will land, in position units, or undefined.
function pp_bhe_wire_landing(_e) {
    var _en = _e.enemy;
    var _acts = _e.pattern.actor.acts;
    var _from = max(0, _en.next_act - 1);
    for (var _i = _from; _i < array_length(_acts); _i++) {
        var _act = _acts[_i];
        if (is_undefined(_act.to_x)) continue;
        if (_act.to_x != PP_BHE_COORD_PLAYER && _act.to_y != PP_BHE_COORD_PLAYER) continue;
        return {
            x: pp_bhe_resolve_coord(_e, _act.to_x, 0),
            y: pp_bhe_resolve_coord(_e, _act.to_y, 1)
        };
    }
    return undefined;
}

/// pp_battle_draw_enemy_big stood in for: an enemy that is an actor is drawn beside the box from the
/// engine (its pose, its weapon out of 2 px squares at any angle, the lane or sweep of its next strike,
/// and a growing shadow where it will land on the player), and nowhere else. Any other enemy is drawn
/// by the shipped code. An unseen actor is not drawn; its feet glint through arena.pp_bhe_unseen_feet.
function pp_battle_draw_enemy_big(_battle) {
    if (!is_struct(_battle) || !variable_struct_exists(_battle, "arena") || is_undefined(_battle.arena)) {
        return pp_battle_draw_enemy_big_float(_battle);
    }
    var _arena = _battle.arena;
    if (!variable_struct_exists(_arena, "bhe") || is_undefined(_arena.bhe) || is_undefined(_arena.bhe.enemy)) {
        return pp_battle_draw_enemy_big_float(_battle);
    }
    // The party's windows are drawn after the backdrop, so an enemy whose feet are below the backdrop waits for the
    // overlay; drawn here he would be behind them.
    if (_arena.bhe.enemy.y / PP_BHE_PX <= 115) pp_bhe_wire_draw_actor(_arena);
    return true;
}

/// Draw the enemy who is in the fight in person.
function pp_bhe_wire_draw_actor(_arena) {
    var _e = _arena.bhe;
    var _en = _e.enemy;
    var _actor = _e.pattern.actor;
    if (_en.unseen) return true;
    var _old_alpha = draw_get_alpha();
    draw_set_alpha(1);

    var _landing = pp_bhe_wire_landing(_e);
    if (!is_undefined(_landing)) {
        var _grow = 6;
        if (_en.over > 0 && _en.went < _en.over) _grow = 4 + 12 * _en.went / _en.over;
        var _lx = _landing.x / PP_BHE_PX;
        var _ly = _landing.y / PP_BHE_PX;
        draw_set_colour(c_navy);
        draw_rectangle(_lx - _grow, _ly - 2, _lx + _grow, _ly + 2, true);
        draw_set_colour(c_white);
    }

    var _preview = pp_bhe_wire_strike_preview(_e);
    if (!is_undefined(_preview)) {
        var _x1 = _preview.x1 / PP_BHE_PX;
        var _y1 = _preview.y1 / PP_BHE_PX;
        var _x2 = _preview.x2 / PP_BHE_PX;
        var _y2 = _preview.y2 / PP_BHE_PX;
        var _x3 = _preview.x3 / PP_BHE_PX;
        var _y3 = _preview.y3 / PP_BHE_PX;
        if (_preview.sweep) {
            draw_line(_x1, _y1, _x2, _y2);
            draw_line(_x1, _y1, _x3, _y3);
            for (var _s = 0; _s <= 8; _s++) {
                var _f = _s / 8;
                draw_rectangle(_x1 + (_x3 - _x2) * _f + _x2 - 1, _y1 + (_y3 - _y2) * _f + _y2 - 1,
                    _x1 + (_x3 - _x2) * _f + _x2 + 1, _y1 + (_y3 - _y2) * _f + _y2 + 1, false);
            }
        } else {
            for (var _d = 4; _d < 160; _d += 8) {
                var _total = point_distance(_x1, _y1, _x3, _y3);
                if (_d >= _total) break;
                var _ux = (_x3 - _x1) / max(1, _total);
                var _uy = (_y3 - _y1) / max(1, _total);
                draw_line(_x1 + _ux * _d, _y1 + _uy * _d, _x1 + _ux * min(_d + 4, _total), _y1 + _uy * min(_d + 4, _total));
            }
        }
    }

    var _fx = _en.x / PP_BHE_PX;
    var _fy = _en.y / PP_BHE_PX;
    if (_actor.sprite != "") {
        if (pp_art_has(_actor.sprite)) {
            var _info = pp_art_info(_actor.sprite);
            var _frame = _en.pose;
            if (_frame < 0 || _frame >= _info.frames) _frame = 0;
            var _left = floor(_fx - _info.frame_w / 2);
            var _top = floor(_fy) - _info.frame_h + 2;      // two rows of sole under the feet
            if (_en.face > 0) pp_art_draw_plain(_actor.sprite, _frame, _left, _top);
            else pp_art_draw_flipped(_actor.sprite, _frame, _left, _top);
        }
    }

    var _fist = pp_bhe_enemy_fist(_e);
    var _fpx = _fist.x / PP_BHE_PX;
    var _fpy = _fist.y / PP_BHE_PX;
    if (_actor.weapon == "boathook") {
        var _butt = _en.reach - _actor.length;
        var _bx = _fist.x + pp_bhe_round_div(_fist.ux * _butt, PP_BHE_TRIG_ONE);
        var _by = _fist.y + pp_bhe_round_div(_fist.uy * _butt, PP_BHE_TRIG_ONE);
        var _hx = _fist.x + pp_bhe_round_div(_fist.ux * _en.reach, PP_BHE_TRIG_ONE);
        var _hy = _fist.y + pp_bhe_round_div(_fist.uy * _en.reach, PP_BHE_TRIG_ONE);
        draw_line(_fpx, _fpy, _hx / PP_BHE_PX, _hy / PP_BHE_PX);
        draw_line(_hx / PP_BHE_PX, _hy / PP_BHE_PX, (_bx / PP_BHE_PX), (_by / PP_BHE_PX));
        var _side_x = -_fist.uy / PP_BHE_TRIG_ONE;
        var _side_y = _fist.ux / PP_BHE_TRIG_ONE;
        draw_line(_hx / PP_BHE_PX, _hy / PP_BHE_PX,
            (_hx - _fist.ux * 10 * PP_BHE_PX / PP_BHE_TRIG_ONE + _side_x * 5 * PP_BHE_PX) / PP_BHE_PX,
            (_hy - _fist.uy * 10 * PP_BHE_PX / PP_BHE_TRIG_ONE + _side_y * 5 * PP_BHE_PX) / PP_BHE_PX);
        if (!_en.live) {
            var _chain = _en.reach - _actor.length;
            for (var _cd = _en.reach; _cd > _chain; _cd -= 5 * PP_BHE_PX) {
                var _cx2 = (_fist.x + pp_bhe_round_div(_fist.ux * _cd, PP_BHE_TRIG_ONE)) / PP_BHE_PX;
                var _cy2 = (_fist.y + pp_bhe_round_div(_fist.uy * _cd, PP_BHE_TRIG_ONE)) / PP_BHE_PX;
                draw_rectangle(_cx2 - 1, _cy2 - 1, _cx2 + 1, _cy2 + 1, false);
            }
        }
    } else {
        var _idx = 0;
        for (var _wd = _en.reach; _wd >= _en.reach - _actor.length; _wd -= 4 * PP_BHE_PX) {
            if (_en.live || ((_idx mod 3) == 0)) {
                var _wx = (_fist.x + pp_bhe_round_div(_fist.ux * _wd, PP_BHE_TRIG_ONE)) / PP_BHE_PX;
                var _wy = (_fist.y + pp_bhe_round_div(_fist.uy * _wd, PP_BHE_TRIG_ONE)) / PP_BHE_PX;
                draw_rectangle(_wx - 1, _wy - 1, _wx + 1, _wy + 1, false);
            }
            _idx += 1;
        }
    }
    draw_set_alpha(_old_alpha);
    return true;
}
