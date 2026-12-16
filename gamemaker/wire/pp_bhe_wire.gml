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
    if (_mask < 0) {
        // Not one of the eight directions: the shipped code takes over from the same state.
        pp_recipe_compile(_arena.emitter);
        _arena.bhe = undefined;
        return pp_arena_step_float(_arena, _vx, _vy);
    }
    _arena.bhe_mask = _mask;
    _arena.bhe_rate = (_mask == 0) ? PP_BHE_FULL_RATE : floor(point_distance(0, 0, _vx, _vy) * PP_BHE_FULL_RATE + 0.5);
    if (!_warning) pp_arena_fx_step(_arena);
    var _hit = pp_bhe_arena_step(_arena.bhe, _mask, _arena.bhe_rate);
    pp_bhe_wire_publish(_arena, _hit, _warning);
    return { hit: _hit, cleared: _arena.cleared, ended: _arena.ended };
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

/// Copy the engine's state into the arena struct the game draws from and the shipped code could continue from.
function pp_bhe_wire_publish(_arena, _hit, _warning) {
    var _e = _arena.bhe;
    _arena.phase_steps = _e.tick;
    _arena.warn_steps = _e.warn_steps;
    _arena.ended = _e.ended;
    _arena.cleared = _e.cleared;
    _arena.capped = _e.capped;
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
        array_push(_out, {
            x: _hz.x / PP_BHE_PX,
            y: _hz.y / PP_BHE_PX,
            dir: point_direction(0, 0, _hz.dx, _hz.dy),
            curve: -_frame.curve,
            speed: _hz.spd / PP_BHE_SPEED_PX,
            sprite: variable_struct_exists(_frame, "sprite") ? _frame.sprite : "",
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
