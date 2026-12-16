/// pp_bhe: the whole-number bullet engine, ported line by line from bhe/fixed.py, bhe/recipe.py and bhe/arena.py.
/// Same pattern, seed and inputs give the same state hash on every tick as the Python does; pp_bhe_check proves it.
///
/// Units: positions are whole numbers of 1/256 px, velocities whole numbers of 1/65536 px per step. Every value stays
/// below 2^53, so a GML real holds it exactly. Division is always floor(a / b), never div, which truncates toward zero.

#macro PP_BHE_PX 256
#macro PP_BHE_SUB 256
#macro PP_BHE_VEL_PX 65536
#macro PP_BHE_SPEED_PX 4194304
#macro PP_BHE_DEG 65536
#macro PP_BHE_TRIG_ONE 16777216
#macro PP_BHE_PI_TRIG 52707179
#macro PP_BHE_RNG_MOD 4294967296
#macro PP_BHE_WOBBLE_TURN 1351777034

// The arena of spec 08: 160 by 100 px centred on (128, 120). Box edges and lengths are in position units.
#macro PP_BHE_X1 12288
#macro PP_BHE_Y1 17920
#macro PP_BHE_X2 53248
#macro PP_BHE_Y2 43520
#macro PP_BHE_CX 32768
#macro PP_BHE_CY 30720
#macro PP_BHE_MARKER_SIZE 2048
#macro PP_BHE_MARKER_HALF 1024
#macro PP_BHE_INSET 512
#macro PP_BHE_EXCLUSION 6144
#macro PP_BHE_HALF_UNIT 128
#macro PP_BHE_STRAIGHT 131072
#macro PP_BHE_DIAGONAL 92682
#macro PP_BHE_FULL_RATE 65536
#macro PP_BHE_VEL_DIV 1073741824
#macro PP_BHE_SWING_DIV 4294967296
#macro PP_BHE_WARN_STEPS 12
#macro PP_BHE_INVULN_STEPS 30
#macro PP_BHE_OUTSIDE_STEPS 12
#macro PP_BHE_CAP_STEPS 900

// One step of input is a sum of these. Opposite directions cancel.
#macro PP_BHE_LEFT 1
#macro PP_BHE_RIGHT 2
#macro PP_BHE_UP 4
#macro PP_BHE_DOWN 8

/// _n / _d to the nearest whole number, halves away from zero. _d > 0.
function pp_bhe_round_div(_n, _d) {
    if (_n < 0) return -floor((-2 * _n + _d) / (2 * _d));
    return floor((2 * _n + _d) / (2 * _d));
}

/// _n / _d rounded away from zero. _d > 0.
function pp_bhe_ceil_away_div(_n, _d) {
    if (_n < 0) return -floor((-_n + _d - 1) / _d);
    return floor((_n + _d - 1) / _d);
}

/// Length of (_dx, _dy) times 256, rounded down.
function pp_bhe_length(_dx, _dy) {
    return floor(sqrt((_dx * _dx + _dy * _dy) * 65536));
}

/// A recipe number in engine units, nearest.
function pp_bhe_to_fixed(_value, _one) {
    return floor(_value * _one + 0.5);
}

/// Cosine and sine of 0 to 45 degrees, by series.
function pp_bhe_taylor(_a) {
    var _x = pp_bhe_round_div(_a * PP_BHE_PI_TRIG, 180 * PP_BHE_DEG);
    var _xx = pp_bhe_round_div(_x * _x, PP_BHE_TRIG_ONE);
    var _c = PP_BHE_TRIG_ONE;
    var _s = _x;
    var _tc = PP_BHE_TRIG_ONE;
    var _ts = _x;
    for (var _k = 2; _k <= 8; _k += 2) {
        _tc = -pp_bhe_round_div(_tc * _xx, PP_BHE_TRIG_ONE * _k * (_k - 1));
        _ts = -pp_bhe_round_div(_ts * _xx, PP_BHE_TRIG_ONE * _k * (_k + 1));
        _c += _tc;
        _s += _ts;
    }
    return { c: _c, s: _s };
}

/// Cosine and sine times PP_BHE_TRIG_ONE of an angle in 1/65536 degrees. Screen terms: 0 right, 90 down.
function pp_bhe_cos_sin(_a) {
    _a = _a - floor(_a / (360 * PP_BHE_DEG)) * 360 * PP_BHE_DEG;
    var _quarter = floor(_a / (90 * PP_BHE_DEG));
    _a -= _quarter * 90 * PP_BHE_DEG;
    var _t;
    var _c;
    var _s;
    if (_a <= 45 * PP_BHE_DEG) {
        _t = pp_bhe_taylor(_a);
        _c = _t.c;
        _s = _t.s;
    } else {
        _t = pp_bhe_taylor(90 * PP_BHE_DEG - _a);
        _c = _t.s;
        _s = _t.c;
    }
    if (_quarter == 0) return { c: _c, s: _s };
    if (_quarter == 1) return { c: -_s, s: _c };
    if (_quarter == 2) return { c: -_c, s: -_s };
    return { c: _s, s: -_c };
}

/// A direction, in PP_BHE_TRIG_ONE units, turned clockwise on screen by an angle in 1/65536 degrees.
function pp_bhe_rotate(_x, _y, _a) {
    if (_a == 0) return { x: _x, y: _y };
    var _t = pp_bhe_cos_sin(_a);
    return {
        x: pp_bhe_round_div(_x * _t.c - _y * _t.s, PP_BHE_TRIG_ONE),
        y: pp_bhe_round_div(_x * _t.s + _y * _t.c, PP_BHE_TRIG_ONE)
    };
}

/// Advance the arena's random stream and return its new state.
function pp_bhe_rng_next(_arena) {
    _arena.rng = (_arena.rng * 1664525 + 1013904223) mod PP_BHE_RNG_MOD;
    return _arena.rng;
}

/// The next whole number in [_lo, _hi).
function pp_bhe_rng_range(_arena, _lo, _hi) {
    var _width = _hi - _lo;
    var _state = pp_bhe_rng_next(_arena);
    var _high = floor(_state / 65536);          // in two halves, so a wide range stays below 2^53
    var _low = _state - _high * 65536;
    return _lo + floor((_width * _high + floor(_width * _low / 65536)) / 65536);
}

/// Compile a recipe from data/patterns/all.json into spawn events, as the arena plays it at one mercy band.
function pp_bhe_compile(_recipe, _band = 0, _speed_mult = 1) {
    var _events = [];
    for (var _f = 0; _f < array_length(_recipe.frames); _f++) {
        var _frame = _recipe.frames[_f];
        if (variable_struct_exists(_frame, "min_band") && _frame.min_band > _band) continue;
        var _angle = pp_bhe_to_fixed(_frame.angle, PP_BHE_DEG);
        var _spread = pp_bhe_to_fixed(_frame.spread, PP_BHE_DEG);
        var _origin = _frame.origin;
        var _ox = 0;
        var _oy = 0;
        if (is_struct(_origin)) {
            _ox = pp_bhe_to_fixed(_origin.x, PP_BHE_PX);
            _oy = pp_bhe_to_fixed(_origin.y, PP_BHE_PX);
            _origin = "point";
        }
        for (var _m = 0; _m < _frame.count; _m++) {
            var _fan = 0;
            if (_frame.count > 1) {
                _fan = pp_bhe_round_div((2 * _m - (_frame.count - 1)) * _spread, 2 * (_frame.count - 1));
            }
            var _ev = {
                at: _frame.at + _m * _frame.delay,
                index: _m,
                group: _f,      // which recipe frame this came from; the drawing side uses it, the hash does not
                origin: _origin,
                ox: _ox,
                oy: _oy,
                aim: _recipe.aim == "at_marker",
                angle: _angle + _fan,
                fan: _fan,
                jitter: pp_bhe_to_fixed(_frame.jitter_angle, PP_BHE_DEG),
                spd: pp_bhe_to_fixed(min(4, _frame.speed * _speed_mult), PP_BHE_SPEED_PX),
                accel: pp_bhe_to_fixed(_frame.accel, PP_BHE_SPEED_PX),
                curve: pp_bhe_to_fixed(_frame.curve, PP_BHE_DEG),
                wobble: pp_bhe_to_fixed(_frame.wobble.amp, PP_BHE_PX),
                wobble_turn: floor(PP_BHE_WOBBLE_TURN / _frame.wobble.period + 0.5),
                size: real(_frame.size) * PP_BHE_PX,
                life: _frame.life
            };
            // Insert by time, then member index; equal events keep file order.
            var _j = array_length(_events);
            array_push(_events, _ev);
            while (_j > 0 && pp_bhe_event_before(_ev, _events[_j - 1])) {
                _events[_j] = _events[_j - 1];
                _j -= 1;
            }
            _events[_j] = _ev;
        }
    }
    return { id: _recipe.id, steps: _recipe.length, events: _events };
}

function pp_bhe_event_before(_a, _b) {
    if (_a.at == _b.at) return _a.index < _b.index;
    return _a.at < _b.at;
}

/// A fresh phase of one compiled pattern.
function pp_bhe_arena_new(_pattern, _seed) {
    _seed = real(_seed);
    return {
        pattern: _pattern,
        rng: _seed - floor(_seed / PP_BHE_RNG_MOD) * PP_BHE_RNG_MOD,
        tick: 0,
        warn_steps: PP_BHE_WARN_STEPS,
        x: PP_BHE_CX - PP_BHE_MARKER_HALF,
        y: PP_BHE_CY - PP_BHE_MARKER_HALF,
        rx: PP_BHE_HALF_UNIT,
        ry: PP_BHE_HALF_UNIT,
        inv: 0,
        hits: 0,
        elapsed: 0,
        cursor: 0,
        emitter_done: false,
        ended: false,
        cleared: false,
        capped: false,
        hazards: []
    };
}

/// One step. Returns true on the step a hit lands. Does nothing once the phase has ended.
/// _rate is the player's speed in 1/65536 of normal; a status effect such as Tipsy changes it.
function pp_bhe_arena_step(_arena, _mask, _rate = PP_BHE_FULL_RATE) {
    if (_arena.ended) return false;
    _arena.tick += 1;
    if (_arena.warn_steps > 0) {
        _arena.warn_steps -= 1;
        return false;
    }

    pp_bhe_move_marker(_arena, _mask, _rate);
    pp_bhe_emit(_arena);
    pp_bhe_move_hazards(_arena);
    var _hit = (_arena.inv == 0) && pp_bhe_overlaps(_arena);
    if (_hit) {
        _arena.hits += 1;
        _arena.inv = PP_BHE_INVULN_STEPS;
    }
    if (_arena.inv > 0) _arena.inv -= 1;

    _arena.capped = (_arena.tick >= PP_BHE_CAP_STEPS);
    if (_arena.capped || (_arena.emitter_done && array_length(_arena.hazards) == 0)) {
        _arena.ended = true;
        _arena.cleared = (_arena.hits == 0) && !_arena.capped;
    }
    return _hit;
}

/// Move the marker or a hazard, carrying what is smaller than a position unit in rx and ry.
function pp_bhe_advance(_mover, _vx, _vy) {
    var _total = _mover.rx + _vx;
    var _whole = floor(_total / PP_BHE_SUB);
    _mover.x += _whole;
    _mover.rx = _total - _whole * PP_BHE_SUB;
    _total = _mover.ry + _vy;
    _whole = floor(_total / PP_BHE_SUB);
    _mover.y += _whole;
    _mover.ry = _total - _whole * PP_BHE_SUB;
}

function pp_bhe_move_marker(_arena, _mask, _rate) {
    var _sx = (((_mask & PP_BHE_RIGHT) != 0) ? 1 : 0) - (((_mask & PP_BHE_LEFT) != 0) ? 1 : 0);
    var _sy = (((_mask & PP_BHE_DOWN) != 0) ? 1 : 0) - (((_mask & PP_BHE_UP) != 0) ? 1 : 0);
    var _speed = pp_bhe_round_div(((_sx != 0 && _sy != 0) ? PP_BHE_DIAGONAL : PP_BHE_STRAIGHT) * _rate, PP_BHE_FULL_RATE);
    pp_bhe_advance(_arena, _sx * _speed, _sy * _speed);

    var _max_x = PP_BHE_X2 - PP_BHE_MARKER_SIZE;
    var _max_y = PP_BHE_Y2 - PP_BHE_MARKER_SIZE;
    if (_arena.x < PP_BHE_X1) { _arena.x = PP_BHE_X1; _arena.rx = PP_BHE_HALF_UNIT; }
    if (_arena.x >= _max_x) { _arena.x = _max_x; _arena.rx = PP_BHE_HALF_UNIT; }
    if (_arena.y < PP_BHE_Y1) { _arena.y = PP_BHE_Y1; _arena.ry = PP_BHE_HALF_UNIT; }
    if (_arena.y >= _max_y) { _arena.y = _max_y; _arena.ry = PP_BHE_HALF_UNIT; }
}

function pp_bhe_emit(_arena) {
    if (_arena.emitter_done) return;
    var _events = _arena.pattern.events;
    while (_arena.cursor < array_length(_events) && _events[_arena.cursor].at <= _arena.elapsed) {
        pp_bhe_spawn(_arena, _events[_arena.cursor]);
        _arena.cursor += 1;
    }
    _arena.elapsed += 1;
    if (_arena.elapsed >= _arena.pattern.steps && _arena.cursor >= array_length(_events)) _arena.emitter_done = true;
}

/// The spawn point, before the exclusion push. Draws from the random stream exactly once for an edge or a corner.
function pp_bhe_origin(_arena, _ev) {
    switch (_ev.origin) {
        case "point": return { x: _ev.ox, y: _ev.oy };
        case "centre": return { x: PP_BHE_CX, y: PP_BHE_CY };
        case "top": return { x: pp_bhe_rng_range(_arena, PP_BHE_X1, PP_BHE_X2), y: PP_BHE_Y1 - _ev.size };
        case "bottom": return { x: pp_bhe_rng_range(_arena, PP_BHE_X1, PP_BHE_X2), y: PP_BHE_Y2 + _ev.size };
        case "left": return { x: PP_BHE_X1 - _ev.size, y: pp_bhe_rng_range(_arena, PP_BHE_Y1, PP_BHE_Y2) };
        case "right": return { x: PP_BHE_X2 + _ev.size, y: pp_bhe_rng_range(_arena, PP_BHE_Y1, PP_BHE_Y2) };
    }
    var _corner = pp_bhe_rng_range(_arena, 0, 4);
    return {
        x: (_corner == 0 || _corner == 2) ? PP_BHE_X1 - _ev.size : PP_BHE_X2 + _ev.size,
        y: (_corner < 2) ? PP_BHE_Y1 - _ev.size : PP_BHE_Y2 + _ev.size
    };
}

/// Origin, exclusion push, aim, then jitter, in the order of pp_recipe_spawn.
function pp_bhe_spawn(_arena, _ev) {
    var _at = pp_bhe_origin(_arena, _ev);
    var _half = _ev.size / 2;
    var _mx = _arena.x + PP_BHE_MARKER_HALF;
    var _my = _arena.y + PP_BHE_MARKER_HALF;

    var _dx = _at.x + _half - _mx;
    var _dy = _at.y + _half - _my;
    var _d;
    if (_dx * _dx + _dy * _dy < PP_BHE_EXCLUSION * PP_BHE_EXCLUSION) {
        if (_dx == 0 && _dy == 0) {
            _at.y -= PP_BHE_EXCLUSION;
        } else {
            _d = pp_bhe_length(_dx, _dy);
            _at.x = _mx + pp_bhe_ceil_away_div(PP_BHE_EXCLUSION * _dx * 256, _d) - _half;
            _at.y = _my + pp_bhe_ceil_away_div(PP_BHE_EXCLUSION * _dy * 256, _d) - _half;
        }
    }

    var _off = 0;
    if (_ev.jitter > 0) _off = -pp_bhe_rng_range(_arena, -_ev.jitter, _ev.jitter);      // GameMaker turns the other way
    var _u;
    if (_ev.aim) {
        // Centre to centre, then turned by this member's place in the fan. The push keeps the two 24 px apart.
        _dx = _mx - _at.x - _half;
        _dy = _my - _at.y - _half;
        _d = pp_bhe_length(_dx, _dy);
        _u = pp_bhe_rotate(pp_bhe_round_div(_dx * 256 * PP_BHE_TRIG_ONE, _d),
            pp_bhe_round_div(_dy * 256 * PP_BHE_TRIG_ONE, _d), _ev.fan + _off);
    } else {
        var _t = pp_bhe_cos_sin(_ev.angle + _off);
        _u = { x: _t.c, y: _t.s };
    }
    // ux, uy is the direction it left in; turn is how far it has curved since; dx, dy is where it heads now.
    var _hz = {
        x: _at.x, y: _at.y, rx: PP_BHE_HALF_UNIT, ry: PP_BHE_HALF_UNIT, vx: 0, vy: 0,
        ux: _u.x, uy: _u.y, dx: _u.x, dy: _u.y, turn: 0, curve: _ev.curve, spd: _ev.spd, accel: _ev.accel,
        wobble: _ev.wobble, wobble_turn: _ev.wobble_turn,
        size: _ev.size, life: _ev.life, age: 0, outside_steps: 0, group: _ev.group
    };
    pp_bhe_set_velocity(_hz);
    array_push(_arena.hazards, _hz);
}

function pp_bhe_set_velocity(_hz) {
    _hz.vx = pp_bhe_round_div(_hz.spd * _hz.dx, PP_BHE_VEL_DIV);
    _hz.vy = pp_bhe_round_div(_hz.spd * _hz.dy, PP_BHE_VEL_DIV);
}

/// Where a hazard is drawn and where it hits, which is off its path when it wobbles. As pp_arena_hazard_pos: that passes
/// age * 360 / period to sin(), which reads radians, so a stated period of 60 steps really swings about every 22.
function pp_bhe_place(_hz) {
    if (_hz.wobble == 0) return { x: _hz.x, y: _hz.y };
    var _t = pp_bhe_cos_sin(_hz.age * _hz.wobble_turn);
    var _swing = pp_bhe_round_div(_hz.wobble * _t.s, 65536);
    return {
        x: _hz.x + pp_bhe_round_div(_swing * _hz.dy, PP_BHE_SWING_DIV),
        y: _hz.y - pp_bhe_round_div(_swing * _hz.dx, PP_BHE_SWING_DIV)
    };
}

function pp_bhe_move_hazards(_arena) {
    var _keep = [];
    for (var _i = 0; _i < array_length(_arena.hazards); _i++) {
        var _hz = _arena.hazards[_i];
        if (_hz.accel != 0 || _hz.curve != 0) {
            _hz.spd = max(0, _hz.spd + _hz.accel);
            _hz.turn += _hz.curve;
            var _u = pp_bhe_rotate(_hz.ux, _hz.uy, _hz.turn);
            _hz.dx = _u.x;
            _hz.dy = _u.y;
            pp_bhe_set_velocity(_hz);
        }
        pp_bhe_advance(_hz, _hz.vx, _hz.vy);
        _hz.age += 1;
        if (_hz.x + _hz.size < PP_BHE_X1 || _hz.x > PP_BHE_X2 || _hz.y + _hz.size < PP_BHE_Y1 || _hz.y > PP_BHE_Y2) {
            _hz.outside_steps += 1;
        } else {
            _hz.outside_steps = 0;
        }
        if (_hz.age < _hz.life && _hz.outside_steps <= PP_BHE_OUTSIDE_STEPS) array_push(_keep, _hz);
    }
    _arena.hazards = _keep;
}

/// Centre distance strictly below the sum of the inset half sizes, on both axes.
function pp_bhe_overlaps(_arena) {
    var _mx = _arena.x + PP_BHE_MARKER_HALF;
    var _my = _arena.y + PP_BHE_MARKER_HALF;
    for (var _i = 0; _i < array_length(_arena.hazards); _i++) {
        var _hz = _arena.hazards[_i];
        var _half = _hz.size / 2;
        var _reach = _half - PP_BHE_INSET + PP_BHE_MARKER_HALF - PP_BHE_INSET;
        var _p = pp_bhe_place(_hz);
        if (abs(_p.x + _half - _mx) < _reach && abs(_p.y + _half - _my) < _reach) return true;
    }
    return false;
}

/// The state hash: the first 16 hex digits of SHA-1 over the state as one u32 and then s32 values.
/// _buffer is a scratch buffer from buffer_create(1024, buffer_grow, 1); the caller owns it.
function pp_bhe_arena_hash(_arena, _buffer) {
    buffer_seek(_buffer, buffer_seek_start, 0);
    buffer_write(_buffer, buffer_u32, _arena.rng);
    var _head = [_arena.tick, _arena.warn_steps, _arena.x, _arena.y, _arena.rx, _arena.ry, _arena.inv, _arena.hits,
        _arena.elapsed, _arena.cursor, _arena.emitter_done ? 1 : 0, _arena.ended ? 1 : 0, _arena.cleared ? 1 : 0,
        _arena.capped ? 1 : 0, array_length(_arena.hazards)];
    for (var _i = 0; _i < array_length(_head); _i++) buffer_write(_buffer, buffer_s32, _head[_i]);
    for (var _h = 0; _h < array_length(_arena.hazards); _h++) {
        var _hz = _arena.hazards[_h];
        var _row = [_hz.x, _hz.y, _hz.rx, _hz.ry, _hz.vx, _hz.vy, _hz.ux, _hz.uy, _hz.dx, _hz.dy, _hz.turn, _hz.curve, _hz.spd,
            _hz.accel, _hz.wobble, _hz.wobble_turn, _hz.size / PP_BHE_PX, _hz.life, _hz.age, _hz.outside_steps];
        for (var _r = 0; _r < array_length(_row); _r++) buffer_write(_buffer, buffer_s32, _row[_r]);
    }
    return string_copy(buffer_sha1(_buffer, 0, buffer_tell(_buffer)), 1, 16);
}
