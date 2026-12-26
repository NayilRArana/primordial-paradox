/// pp_bhe: the whole-number bullet engine, ported line by line from bhe/fixed.py, bhe/recipe.py and bhe/arena.py.
/// Same pattern, seed, power and inputs give the same state hash on every tick as the Python does; pp_bhe_check
/// proves it.
///
/// Units: positions are whole numbers of 1/256 px, velocities whole numbers of 1/65536 px per step. Every value stays
/// below 2^53, so a GML real holds it exactly. Division is always floor(a / b), never div, which truncates toward zero.
///
/// Newer fields, only present when a recipe uses them (so patterns without them keep their hashes): fade and unseen
/// on a frame, an actor with acts, mode (free, guard or lines) with lines, shifts between modes, powers (flash,
/// tide, helm, slow on mask bit 16) and an echo trail. Reconciled numbers, from the wave 2 shared contract: powers
/// start charged at 180 and charge back at flash 8, tide 6, helm 4 and slow 4 a tick; durations and mode variants
/// follow the detailed first powers block of the spec, with the second block filling in where the first is silent
/// (a tide does not wash away a harmless bullet, faint included). Where the two blocks disagree the first block
/// wins: flash lasts 16 ticks (14 as a guard parry), tide in guard lasts 180 with a second shield on the far
/// side, and helm in guard and on lines eats a shot that touches the heart for 40 charge back.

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

// One step of input is a sum of these. Opposite directions cancel in free play; the mask still carries both bits.
#macro PP_BHE_LEFT 1
#macro PP_BHE_RIGHT 2
#macro PP_BHE_UP 4
#macro PP_BHE_DOWN 8
#macro PP_BHE_POWER_KEY 16

// Modes and powers. Kinds 1 to 4 are flash, tide, helm and slow.
#macro PP_BHE_MODE_FREE 0
#macro PP_BHE_MODE_GUARD 1
#macro PP_BHE_MODE_LINES 2
#macro PP_BHE_POWER_MAX 180
#macro PP_BHE_POWER_RATE_FLASH 8
#macro PP_BHE_POWER_RATE_TIDE 6
#macro PP_BHE_POWER_RATE_HELM 4
#macro PP_BHE_POWER_RATE_SLOW 4
#macro PP_BHE_GLIDE_STEPS 16
#macro PP_BHE_HOP_STEPS 5
#macro PP_BHE_FLASH_SPEED 655360
#macro PP_BHE_FLASH_DIAGONAL 463410
#macro PP_BHE_TIDE_HOME 229376
#macro PP_BHE_TIDE_HOME_DIAGONAL 162194
#macro PP_BHE_TIDE_TARGET 180224
#macro PP_BHE_TIDE_DIAGONAL 127438
// Compiled actor coordinates that name the player or the enemy's own place, resolved when the act is taken.
#macro PP_BHE_COORD_PLAYER 1073741824
#macro PP_BHE_COORD_HERE 536870912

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

/// A power as a kind number: 0 none, 1 flash, 2 tide, 3 helm, 4 slow. A name, a number or none are all read.
function pp_bhe_power_kind_of(_power) {
    if (is_undefined(_power)) return 0;
    if (is_string(_power)) {
        if (_power == "flash") return 1;
        if (_power == "tide") return 2;
        if (_power == "helm") return 3;
        if (_power == "slow") return 4;
        return 0;
    }
    var _kind = floor(real(_power) + 0.5);
    if (_kind < 0) return 0;
    if (_kind > 4) return 4;
    return _kind;
}

/// Charge back a tick, by kind. Flash 8, tide 6, helm 4 and slow 4: back in 0.75 to 1.5 seconds at 60 steps.
function pp_bhe_power_rate(_kind) {
    switch (_kind) {
        case 1: return PP_BHE_POWER_RATE_FLASH;
        case 2: return PP_BHE_POWER_RATE_TIDE;
        case 3: return PP_BHE_POWER_RATE_HELM;
        case 4: return PP_BHE_POWER_RATE_SLOW;
    }
    return 0;
}

/// A mode word as a number: 0 free, 1 guard, 2 lines.
function pp_bhe_mode_of(_mode) {
    if (is_undefined(_mode)) return PP_BHE_MODE_FREE;
    if (is_string(_mode)) {
        if (_mode == "guard") return PP_BHE_MODE_GUARD;
        if (_mode == "lines") return PP_BHE_MODE_LINES;
        return PP_BHE_MODE_FREE;
    }
    var _m = floor(real(_mode) + 0.5);
    if (_m < 0) return PP_BHE_MODE_FREE;
    if (_m > 2) return PP_BHE_MODE_LINES;
    return _m;
}

/// A facing as 1 for right, 0 for left. _default when the value says neither.
function pp_bhe_face_of(_face, _default = -1) {
    if (is_undefined(_face)) return _default;
    if (is_string(_face)) {
        if (_face == "right") return 1;
        if (_face == "left") return 0;
        return _default;
    }
    if (_face == true) return 1;
    if (_face == false) return 0;
    var _n = floor(real(_face) + 0.5);
    if (_n == 1) return 1;
    if (_n == 0) return 0;
    return _default;
}

/// The shield facing for one direction bit: 0 up, 1 right, 2 down, 3 left.
function pp_bhe_facing_of_bit(_bit) {
    if (_bit == PP_BHE_UP) return 0;
    if (_bit == PP_BHE_RIGHT) return 1;
    if (_bit == PP_BHE_DOWN) return 2;
    return 3;
}

/// How many of the four direction bits are set.
function pp_bhe_bit_count(_bits) {
    var _n = 0;
    var _all = [PP_BHE_LEFT, PP_BHE_RIGHT, PP_BHE_UP, PP_BHE_DOWN];
    for (var _i = 0; _i < 4; _i++) {
        if ((_bits & _all[_i]) != 0) _n += 1;
    }
    return _n;
}

/// The side of a point from an offset: left or right when the horizontal part is the larger, else above or below.
function pp_bhe_side_of(_dx, _dy) {
    if (abs(_dx) > abs(_dy)) return (_dx > 0) ? 1 : 3;
    return (_dy > 0) ? 2 : 0;
}

/// Compile a burst from a moves step. aim or angle picks the middle direction; with neither the heading is used.
/// sprite is drawing only and is not compiled, so renaming art does not change behaviour.
function pp_bhe_compile_burst(_burst, _speed_mult) {
    return {
        count: _burst.count,
        spread: pp_bhe_to_fixed(_burst.spread, PP_BHE_DEG),
        spd: pp_bhe_to_fixed(min(4, _burst.speed * _speed_mult), PP_BHE_SPEED_PX),
        life: _burst.life,
        size: real(_burst.size) * PP_BHE_PX,
        aim: (variable_struct_exists(_burst, "aim") && (_burst.aim == true || _burst.aim == "at_marker")) ? 1 : 0,
        angle: variable_struct_exists(_burst, "angle") ? pp_bhe_to_fixed(_burst.angle, PP_BHE_DEG) : -1,
        accel: pp_bhe_to_fixed(variable_struct_exists(_burst, "accel") ? _burst.accel : 0, PP_BHE_SPEED_PX),
        curve: pp_bhe_to_fixed(variable_struct_exists(_burst, "curve") ? _burst.curve : 0, PP_BHE_DEG),
        keep: (variable_struct_exists(_burst, "keep") && _burst.keep) ? 1 : 0
    };
}

/// Compile a frame's moves (its to-do list) into step structs. after is -1 for "edge".
/// A frame with no moves gets an empty array, program 0.
function pp_bhe_compile_moves(_frame, _speed_mult) {
    var _out = [];
    if (!variable_struct_exists(_frame, "moves")) return _out;
    for (var _i = 0; _i < array_length(_frame.moves); _i++) {
        var _step = _frame.moves[_i];
        array_push(_out, {
            after: (_step.after == "edge") ? -1 : _step.after,
            aim: (variable_struct_exists(_step, "aim") && (_step.aim == true || _step.aim == "at_marker")) ? 1 : 0,
            turn: variable_struct_exists(_step, "turn") ? pp_bhe_to_fixed(_step.turn, PP_BHE_DEG) : undefined,
            spd: variable_struct_exists(_step, "speed")
                ? pp_bhe_to_fixed(min(4, _step.speed * _speed_mult), PP_BHE_SPEED_PX) : undefined,
            accel: variable_struct_exists(_step, "accel") ? pp_bhe_to_fixed(_step.accel, PP_BHE_SPEED_PX) : undefined,
            curve: variable_struct_exists(_step, "curve") ? pp_bhe_to_fixed(_step.curve, PP_BHE_DEG) : undefined,
            burst: variable_struct_exists(_step, "burst") ? pp_bhe_compile_burst(_step.burst, _speed_mult) : undefined
        });
    }
    return _out;
}

/// Three rail heights in position units, top first. The default is 95, 120 and 145 px.
function pp_bhe_compile_lines(_lines) {
    var _out = [95 * PP_BHE_PX, 120 * PP_BHE_PX, 145 * PP_BHE_PX];
    if (is_undefined(_lines)) return _out;
    for (var _i = 0; _i < 3; _i++) {
        if (is_array(_lines) && _i < array_length(_lines)) _out[_i] = pp_bhe_to_fixed(_lines[_i], PP_BHE_PX);
    }
    return _out;
}

/// One actor coordinate: "player" and "here" become their sentinels, a number becomes position units.
function pp_bhe_compile_coord(_value) {
    if (_value == "player") return PP_BHE_COORD_PLAYER;
    if (_value == "here") return PP_BHE_COORD_HERE;
    return pp_bhe_to_fixed(_value, PP_BHE_PX);
}

/// The number of the pose with this name, in the alphabetical numbering both sides use, or -1.
function pp_bhe_pose_index(_poses, _name) {
    if (is_undefined(_name)) return -1;
    if (!is_string(_name)) return floor(real(_name) + 0.5);
    for (var _i = 0; _i < array_length(_poses); _i++) {
        if (_poses[_i].name == _name) return _i;
    }
    return -1;
}

/// Compile a pattern's actor: feet, pose and face at the start, the weapon length, each pose with its hand
/// from the feet when facing right, and each act. Drawing only fields (sprite, foot, vanish, weapon name,
/// frames, shake) ride along for the wire and never move a hazard or a hash. An act's strike is divided by
/// the speed multiplier, nearest, at least 1.
function pp_bhe_compile_actor(_actor, _speed_mult) {
    var _poses = [];
    if (variable_struct_exists(_actor, "poses")) {
        var _raw = _actor.poses;
        var _named = [];
        if (is_array(_raw)) {
            for (var _i = 0; _i < array_length(_raw); _i++) {
                var _p = _raw[_i];
                array_push(_named, {
                    name: variable_struct_exists(_p, "name") ? string(_p.name) : string(_i),
                    hand_x: pp_bhe_to_fixed(_p.hand.x, PP_BHE_PX),
                    hand_y: pp_bhe_to_fixed(_p.hand.y, PP_BHE_PX),
                    frames: variable_struct_exists(_p, "frames") ? _p.frames : []
                });
            }
        } else {
            var _names = variable_struct_get_names(_raw);
            array_sort(_names, true);
            for (var _j = 0; _j < array_length(_names); _j++) {
                var _q = variable_struct_get(_raw, _names[_j]);
                array_push(_named, {
                    name: string(_names[_j]),
                    hand_x: pp_bhe_to_fixed(_q.hand.x, PP_BHE_PX),
                    hand_y: pp_bhe_to_fixed(_q.hand.y, PP_BHE_PX),
                    frames: variable_struct_exists(_q, "frames") ? _q.frames : []
                });
            }
        }
        // Alphabetical order. A struct already arrives sorted above; an array is inserted by name here.
        for (var _a = 0; _a < array_length(_named); _a++) {
            var _one = _named[_a];
            var _at = _a;
            array_push(_poses, _one);
            while (_at > 0 && _poses[_at].name < _poses[_at - 1].name) {
                _poses[_at] = _poses[_at - 1];
                _at -= 1;
            }
            _poses[_at] = _one;
        }
    }
    var _acts = [];
    if (variable_struct_exists(_actor, "acts")) {
        for (var _k = 0; _k < array_length(_actor.acts); _k++) {
            var _act = _actor.acts[_k];
            var _has_to = variable_struct_exists(_act, "to");
            var _to_x = undefined;
            var _to_y = undefined;
            if (_has_to) {
                if (is_string(_act.to)) {
                    _to_x = pp_bhe_compile_coord(_act.to);
                    _to_y = pp_bhe_compile_coord(_act.to);
                } else {
                    _to_x = variable_struct_exists(_act.to, "x") ? pp_bhe_compile_coord(_act.to.x) : PP_BHE_COORD_HERE;
                    _to_y = variable_struct_exists(_act.to, "y") ? pp_bhe_compile_coord(_act.to.y) : PP_BHE_COORD_HERE;
                }
            }
            var _fire = undefined;
            if (variable_struct_exists(_act, "fire")) {
                _fire = pp_bhe_compile_burst(_act.fire, _speed_mult);
                _fire.from = variable_struct_exists(_act.fire, "from") ? string(_act.fire.from) : "hand";
            }
            array_push(_acts, {
                after: _act.after,
                pose: variable_struct_exists(_act, "pose") ? pp_bhe_pose_index(_poses, _act.pose) : -1,
                face: variable_struct_exists(_act, "face") ? pp_bhe_face_of(_act.face) : -1,
                to_x: _to_x,
                to_y: _to_y,
                over: variable_struct_exists(_act, "over") ? _act.over : 0,
                arc: variable_struct_exists(_act, "arc") ? pp_bhe_to_fixed(_act.arc, PP_BHE_PX) : 0,
                aim: (variable_struct_exists(_act, "aim") && (_act.aim == true || _act.aim == "at_marker")) ? 1 : 0,
                angle: variable_struct_exists(_act, "angle") ? pp_bhe_to_fixed(_act.angle, PP_BHE_DEG) : -1,
                turn: variable_struct_exists(_act, "turn") ? pp_bhe_to_fixed(_act.turn, PP_BHE_DEG) : undefined,
                reach: variable_struct_exists(_act, "reach") ? pp_bhe_to_fixed(_act.reach, PP_BHE_PX) : undefined,
                strike: variable_struct_exists(_act, "strike")
                    ? max(1, floor(_act.strike / _speed_mult + 0.5)) : 1,
                live: variable_struct_exists(_act, "live") ? (_act.live ? 1 : 0) : undefined,
                body: variable_struct_exists(_act, "body") ? (_act.body ? 1 : 0) : undefined,
                unseen: variable_struct_exists(_act, "unseen") ? (_act.unseen ? 1 : 0) : undefined,
                fire: _fire,
                shake: variable_struct_exists(_act, "shake") ? _act.shake : 0
            });
        }
    }
    var _pose0 = variable_struct_exists(_actor, "pose") ? pp_bhe_pose_index(_poses, _actor.pose) : 0;
    if (_pose0 < 0) _pose0 = 0;
    return {
        x: variable_struct_exists(_actor, "at") ? pp_bhe_to_fixed(_actor.at.x, PP_BHE_PX) : 0,
        y: variable_struct_exists(_actor, "at") ? pp_bhe_to_fixed(_actor.at.y, PP_BHE_PX) : 0,
        pose: _pose0,
        face: variable_struct_exists(_actor, "face") ? pp_bhe_face_of(_actor.face, 1) : 1,
        length: variable_struct_exists(_actor, "length") ? pp_bhe_to_fixed(_actor.length, PP_BHE_PX) : 64 * PP_BHE_PX,
        weapon: variable_struct_exists(_actor, "weapon") ? string(_actor.weapon) : "trident",
        sprite: variable_struct_exists(_actor, "sprite") ? string(_actor.sprite) : "",
        foot: variable_struct_exists(_actor, "foot") ? _actor.foot : undefined,
        vanish: variable_struct_exists(_actor, "vanish") ? string(_actor.vanish) : "",
        poses: _poses,
        acts: _acts
    };
}

/// Compile a recipe from data/patterns/all.json into spawn events, as the arena plays it at one mercy band.
/// A frame's fade compiles to [solid, faint, from] and its unseen to [seen, hidden]; both ride on the event
/// only when the frame has them. The pattern gains mode, lines, shifts, actor and echo, each absent or its
/// default when the recipe does not name it, so older recipes compile exactly as they did.
function pp_bhe_compile(_recipe, _band = 0, _speed_mult = 1) {
    var _events = [];
    var _program_counter = 0;       // program 0 is no program; each frame with moves takes the next number, in file order
    for (var _f = 0; _f < array_length(_recipe.frames); _f++) {
        var _frame = _recipe.frames[_f];
        var _warn = variable_struct_exists(_frame, "warn") ? _frame.warn : 0;
        var _fade = undefined;
        if (variable_struct_exists(_frame, "fade")) {
            _fade = [_frame.fade.solid, _frame.fade.faint,
                variable_struct_exists(_frame.fade, "from") ? _frame.fade.from : 0];
        }
        var _unseen = undefined;
        if (variable_struct_exists(_frame, "unseen")) {
            _unseen = [_frame.unseen.seen, _frame.unseen.hidden];
        }
        var _frame_echo = undefined;
        if (variable_struct_exists(_frame, "echo")) {
            _frame_echo = {
                delay: _frame.echo.delay,
                every: _frame.echo.every,
                size: real(_frame.echo.size),
                warn: _frame.echo.warn,
                life: _frame.echo.life
            };
        }
        var _program = pp_bhe_compile_moves(_frame, _speed_mult);
        var _program_id = 0;
        if (array_length(_program) > 0) {
            _program_counter += 1;
            _program_id = _program_counter;
        }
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
                wobble_turn: pp_bhe_to_fixed(360 / _frame.wobble.period, PP_BHE_DEG),
                size: real(_frame.size) * PP_BHE_PX,
                life: _frame.life,
                warn: _warn,
                fade: _fade,
                unseen: _unseen,
                echo: _frame_echo,
                program: _program,
                program_id: _program_id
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
    var _shifts = [];
    if (variable_struct_exists(_recipe, "shifts")) {
        for (var _s = 0; _s < array_length(_recipe.shifts); _s++) {
            var _one_shift = _recipe.shifts[_s];
            array_push(_shifts, {
                at: _one_shift.at,
                mode: pp_bhe_mode_of(variable_struct_exists(_one_shift, "mode") ? _one_shift.mode : undefined),
                lines: variable_struct_exists(_one_shift, "lines") ? pp_bhe_compile_lines(_one_shift.lines) : undefined
            });
        }
    }
    var _echo = undefined;
    if (variable_struct_exists(_recipe, "echo")) {
        _echo = {
            delay: _recipe.echo.delay,
            every: _recipe.echo.every,
            size: real(_recipe.echo.size),
            warn: _recipe.echo.warn,
            life: _recipe.echo.life
        };
    }
    // Distinct frame echoes in event order, as the Python compile builds echo_specs. A top level echo
    // on a hand built recipe still counts when no frame carries one.
    var _echo_specs = [];
    for (var _e = 0; _e < array_length(_events); _e++) {
        var _spec = _events[_e].echo;
        if (is_undefined(_spec)) continue;
        var _seen = false;
        for (var _q = 0; _q < array_length(_echo_specs); _q++) {
            var _other = _echo_specs[_q];
            if (_other.delay == _spec.delay && _other.every == _spec.every && _other.size == _spec.size
                && _other.warn == _spec.warn && _other.life == _spec.life) { _seen = true; break; }
        }
        if (!_seen) array_push(_echo_specs, _spec);
    }
    if (array_length(_echo_specs) == 0 && !is_undefined(_echo)) array_push(_echo_specs, _echo);
    return {
        id: _recipe.id,
        steps: _recipe.length,
        events: _events,
        mode: pp_bhe_mode_of(variable_struct_exists(_recipe, "mode") ? _recipe.mode : undefined),
        lines: pp_bhe_compile_lines(variable_struct_exists(_recipe, "lines") ? _recipe.lines : undefined),
        shifts: _shifts,
        actor: variable_struct_exists(_recipe, "actor") ? pp_bhe_compile_actor(_recipe.actor, _speed_mult) : undefined,
        echo: (array_length(_echo_specs) > 0) ? _echo_specs[0] : undefined,
        echo_specs: _echo_specs
    };
}

function pp_bhe_event_before(_a, _b) {
    if (_a.at == _b.at) return _a.index < _b.index;
    return _a.at < _b.at;
}

/// A fresh phase of one compiled pattern. _power is 0 or undefined for none, a kind 1 to 4, or a name.
/// The power key (mask bit 16) starts as held, since the key that chose FIGHT may still be down.
function pp_bhe_arena_new(_pattern, _seed, _power = 0) {
    _seed = real(_seed);
    if (!variable_struct_exists(_pattern, "mode")) _pattern.mode = PP_BHE_MODE_FREE;
    if (!variable_struct_exists(_pattern, "lines")) _pattern.lines = pp_bhe_compile_lines(undefined);
    if (!variable_struct_exists(_pattern, "shifts")) _pattern.shifts = [];
    if (!variable_struct_exists(_pattern, "actor")) _pattern.actor = undefined;
    if (!variable_struct_exists(_pattern, "echo")) _pattern.echo = undefined;
    if (!variable_struct_exists(_pattern, "echo_specs") || is_undefined(_pattern.echo_specs)) {
        _pattern.echo_specs = (!is_undefined(_pattern.echo)) ? [_pattern.echo] : [];
    }
    var _kind = pp_bhe_power_kind_of(_power);
    var _enemy = undefined;
    if (!is_undefined(_pattern.actor)) {
        var _actor = _pattern.actor;
        var _reach0 = floor(_actor.length / 2);
        _enemy = {
            x: _actor.x, y: _actor.y, pose: _actor.pose, face: _actor.face,
            next_act: 0, mark: 0, clock: 0,
            x0: _actor.x, y0: _actor.y, x1: _actor.x, y1: _actor.y, arc: 0, over: 0, went: 0,
            ux: 0, uy: -PP_BHE_TRIG_ONE, turn: 0, turn0: 0, turn1: 0,
            reach: _reach0, reach0: _reach0, reach1: _reach0, strike: 0, struck: 0,
            live: 0, body: 0, unseen: 0
        };
    }
    var _x0 = PP_BHE_CX - PP_BHE_MARKER_HALF;
    var _y0 = (_pattern.mode == PP_BHE_MODE_LINES) ? _pattern.lines[1] - PP_BHE_MARKER_HALF : PP_BHE_CY - PP_BHE_MARKER_HALF;
    return {
        pattern: _pattern,
        rng: _seed - floor(_seed / PP_BHE_RNG_MOD) * PP_BHE_RNG_MOD,
        tick: 0,
        warn_steps: PP_BHE_WARN_STEPS,
        x: _x0,
        y: _y0,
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
        hazards: [],
        enemy: _enemy,
        trail: [],
        mode: _pattern.mode,
        lines: _pattern.lines,
        line: 1,
        facing: 0,
        hop_left: 0,
        hop_went: 0,
        hop_from_y: _y0,
        hop_to_y: _y0,
        prev_mask: 0,
        press_dir: 0,
        stopped: 0,
        shift_idx: 0,
        glide: 0,
        glide_from_x: _x0,
        glide_from_y: _y0,
        glide_to_x: _x0,
        glide_to_y: _y0,
        power_kind: _kind,
        power_charge: (_kind != 0) ? PP_BHE_POWER_MAX : 0,
        power_left: 0,
        pow_dur: 0,
        pow_vx: 0,
        pow_vy: 0,
        prev_key: 1,
        key_held: 1,
        aiming: 0,
        last_dir: PP_BHE_RIGHT,
        last_mask: 0,
        chosen_line: 1,
        pow_sx: 0,
        pow_sy: 0,
        pow_travel: 0,
        pow_went: 0,
        pow_from_y: _y0,
        pow_to_y: _y0,
        wave_x: 0,
        wave_y: 0,
        wave_age: 0,
        power_fresh: 0,
        flash_from_x: _x0,
        flash_from_y: _y0,
        flash_tx: _x0,
        flash_ty: _y0
    };
}

/// Where a flash would land with the direction keys of the last tick: the centre in position units, or
/// undefined when no flash is being aimed. Free play travels 10 px a tick for 4 ticks through the same
/// walls; on lines it is the chosen rail and 40 px along when left or right is held or the rail is the same.
function pp_bhe_flash_target(_arena) {
    if (_arena.power_kind != 1 || _arena.power_left > 0 || !_arena.aiming) return undefined;
    var _sx = (((_arena.last_mask & PP_BHE_RIGHT) != 0) ? 1 : 0) - (((_arena.last_mask & PP_BHE_LEFT) != 0) ? 1 : 0);
    var _sy = (((_arena.last_mask & PP_BHE_DOWN) != 0) ? 1 : 0) - (((_arena.last_mask & PP_BHE_UP) != 0) ? 1 : 0);
    if (_arena.mode == PP_BHE_MODE_LINES) {
        var _cx = _arena.x + PP_BHE_MARKER_HALF;
        if (_sx != 0 || _arena.chosen_line == _arena.line) _cx += _sx * 40 * PP_BHE_PX;
        _cx = min(max(_cx, PP_BHE_X1 + PP_BHE_MARKER_HALF), PP_BHE_X2 - PP_BHE_MARKER_HALF);
        return { x: _cx, y: _arena.lines[_arena.chosen_line] };
    }
    if (_arena.mode != PP_BHE_MODE_FREE) return undefined;
    var _axis = (_sx != 0 && _sy != 0) ? PP_BHE_FLASH_DIAGONAL : PP_BHE_FLASH_SPEED;
    var _tx = _arena.x;
    var _trx = _arena.rx;
    var _ty = _arena.y;
    var _try = _arena.ry;
    for (var _i = 0; _i < 4; _i++) {
        var _total = _trx + _sx * _axis;
        var _whole = floor(_total / PP_BHE_SUB);
        _tx += _whole;
        _trx = _total - _whole * PP_BHE_SUB;
        _total = _try + _sy * _axis;
        _whole = floor(_total / PP_BHE_SUB);
        _ty += _whole;
        _try = _total - _whole * PP_BHE_SUB;
        if (_tx < PP_BHE_X1) { _tx = PP_BHE_X1; _trx = PP_BHE_HALF_UNIT; }
        if (_tx >= PP_BHE_X2 - PP_BHE_MARKER_SIZE) { _tx = PP_BHE_X2 - PP_BHE_MARKER_SIZE; _trx = PP_BHE_HALF_UNIT; }
        if (_ty < PP_BHE_Y1) { _ty = PP_BHE_Y1; _try = PP_BHE_HALF_UNIT; }
        if (_ty >= PP_BHE_Y2 - PP_BHE_MARKER_SIZE) { _ty = PP_BHE_Y2 - PP_BHE_MARKER_SIZE; _try = PP_BHE_HALF_UNIT; }
    }
    return { x: _tx + PP_BHE_MARKER_HALF, y: _ty + PP_BHE_MARKER_HALF };
}

/// One step. Returns true on the step a hit lands. Does nothing once the phase has ended.
/// _rate is the player's speed in 1/65536 of normal; a status effect such as Tipsy changes it.
/// Order: count the tick (warning ticks stop here, only remembering the keys), apply a due shift, start
/// the power, move the player or turn the shield or hop, record the centre for an echo trail, then unless
/// slowed time skips this tick: event spawns and echo spawns, hazard moves, the enemy, a tide wash,
/// shield stops. Then the hit test, then the power counts down or charges up, then the end checks.
function pp_bhe_arena_step(_arena, _mask, _rate = PP_BHE_FULL_RATE) {
    if (_arena.ended) return false;
    var _tick_before = _arena.tick;
    _arena.tick += 1;
    var _key = ((_mask & PP_BHE_POWER_KEY) != 0) ? 1 : 0;
    var _dirbits = _mask & (PP_BHE_LEFT | PP_BHE_RIGHT | PP_BHE_UP | PP_BHE_DOWN);
    if (_arena.warn_steps > 0) {
        _arena.warn_steps -= 1;
        _arena.prev_mask = _dirbits;
        _arena.last_mask = _dirbits;
        return false;
    }

    pp_bhe_apply_shift_if_due(_arena);
    pp_bhe_power_start(_arena, _mask, _dirbits);
    pp_bhe_move_player(_arena, _mask, _rate);
    pp_bhe_record_trail(_arena);

    var _slow_skip = (_arena.power_kind == 4 && _arena.power_left > 0 && (_tick_before mod 2) == 1);
    if (!_slow_skip) {
        pp_bhe_emit(_arena);
        pp_bhe_move_hazards(_arena);
        if (!is_undefined(_arena.enemy)) pp_bhe_enemy_tick(_arena);
        if (_arena.power_kind == 2 && _arena.power_left > 0) pp_bhe_tide_wash(_arena);
        pp_bhe_shield_stop(_arena);
    }

    var _hit = pp_bhe_hit_test(_arena);
    if (_hit) {
        _arena.hits += 1;
        _arena.inv = PP_BHE_INVULN_STEPS;
    }
    if (_arena.inv > 0) _arena.inv -= 1;

    pp_bhe_power_count(_arena);

    _arena.capped = (_arena.tick >= PP_BHE_CAP_STEPS);
    if (_arena.capped || (_arena.emitter_done && array_length(_arena.hazards) == 0 && pp_bhe_enemy_done(_arena))) {
        _arena.ended = true;
        _arena.cleared = (_arena.hits == 0) && !_arena.capped;
    }
    return _hit;
}

/// Start the player's power when its key goes down, aim a flash while the key is held, and fire it when
/// the key is let go. Also remembers the direction keys that went down this tick (press_dir, for the
/// shield, hops and choosing a rail) and the last direction pressed, for a flash with no direction held.
/// prev_key and prev_mask are updated at the end of the move, so a key held through the warning does
/// not hop, turn or start anything on the first tick after it.
function pp_bhe_power_start(_arena, _mask, _dirbits) {
    var _held = ((_mask & PP_BHE_POWER_KEY) != 0) ? 1 : 0;
    var _edge = (_held && !_arena.prev_key) ? 1 : 0;
    var _release = (!_held && _arena.prev_key) ? 1 : 0;
    _arena.press_dir = _dirbits - (_dirbits & _arena.prev_mask);
    _arena.key_held = _held;
    if (_arena.press_dir != 0) _arena.last_dir = _arena.press_dir;
    var _kind = _arena.power_kind;
    if (_kind == 0 || _arena.glide > 0 || _arena.power_left > 0) {
        if (_arena.glide > 0) _arena.aiming = 0;
        else if (_kind == 1 && _arena.power_left == 0 && !_held) _arena.aiming = 0;
        return;
    }
    if (_kind == 1) {
        if (_arena.mode == PP_BHE_MODE_GUARD) {
            // A parry: the shield is on every side for a while, and stopping a shot refills the charge.
            if (_edge && _arena.power_charge >= PP_BHE_POWER_MAX) {
                _arena.power_charge = 0;
                _arena.power_left = 14;
                _arena.pow_dur = 14;
                _arena.pow_vx = 0;
                _arena.pow_vy = 0;
            }
            return;
        }
        if (!_arena.aiming && _edge) {
            _arena.aiming = 1;
            _arena.chosen_line = _arena.line;
        }
        if (_arena.aiming && _arena.mode == PP_BHE_MODE_LINES) {
            if (_arena.press_dir == PP_BHE_UP) _arena.chosen_line = max(0, _arena.chosen_line - 1);
            if (_arena.press_dir == PP_BHE_DOWN) _arena.chosen_line = min(2, _arena.chosen_line + 1);
        }
        if (_release && _arena.aiming) {
            _arena.aiming = 0;
            if (_arena.power_charge >= PP_BHE_POWER_MAX) {
                var _sx = (((_dirbits & PP_BHE_RIGHT) != 0) ? 1 : 0) - (((_dirbits & PP_BHE_LEFT) != 0) ? 1 : 0);
                var _sy = (((_dirbits & PP_BHE_DOWN) != 0) ? 1 : 0) - (((_dirbits & PP_BHE_UP) != 0) ? 1 : 0);
                _arena.power_charge = 0;
                _arena.power_left = 16;
                _arena.pow_dur = 16;
                _arena.flash_from_x = _arena.x;
                _arena.flash_from_y = _arena.y;
                if (_arena.mode == PP_BHE_MODE_LINES) {
                    _arena.pow_travel = PP_BHE_HOP_STEPS;
                    _arena.pow_went = 0;
                    _arena.pow_from_y = _arena.y;
                    _arena.pow_to_y = _arena.lines[_arena.chosen_line] - PP_BHE_MARKER_HALF;
                    var _fsx = _sx;
                    if (_fsx == 0 && _arena.chosen_line == _arena.line) {
                        _fsx = (((_arena.last_dir & PP_BHE_RIGHT) != 0) ? 1 : 0) - (((_arena.last_dir & PP_BHE_LEFT) != 0) ? 1 : 0);
                        if (_fsx == 0) _fsx = 1;
                    }
                    _arena.pow_sx = _fsx;
                    _arena.pow_sy = 0;
                    _arena.pow_vx = _fsx * PP_BHE_FLASH_SPEED;
                    _arena.pow_vy = 0;
                    _arena.flash_tx = min(max(_arena.x + _fsx * 40 * PP_BHE_PX, PP_BHE_X1), PP_BHE_X2 - PP_BHE_MARKER_SIZE);
                    _arena.flash_ty = _arena.pow_to_y;
                    if (_arena.chosen_line != _arena.line) _arena.line = _arena.chosen_line;
                } else {
                    var _dm = (_dirbits != 0) ? _dirbits : _arena.last_dir;
                    _sx = (((_dm & PP_BHE_RIGHT) != 0) ? 1 : 0) - (((_dm & PP_BHE_LEFT) != 0) ? 1 : 0);
                    _sy = (((_dm & PP_BHE_DOWN) != 0) ? 1 : 0) - (((_dm & PP_BHE_UP) != 0) ? 1 : 0);
                    var _axis = (_sx != 0 && _sy != 0) ? PP_BHE_FLASH_DIAGONAL : PP_BHE_FLASH_SPEED;
                    _arena.pow_travel = 4;
                    _arena.pow_went = 0;
                    _arena.pow_sx = _sx;
                    _arena.pow_sy = _sy;
                    _arena.pow_vx = _sx * _axis;
                    _arena.pow_vy = _sy * _axis;
                }
            }
            // Let go too early, uncharged, costs nothing: no travel, no charge spent.
        }
        return;
    }
    if (!_edge || _arena.power_charge < PP_BHE_POWER_MAX) return;
    _arena.power_charge = 0;
    _arena.power_fresh = 1;
    _arena.pow_vx = 0;
    _arena.pow_vy = 0;
    if (_kind == 2) {
        if (_arena.mode == PP_BHE_MODE_GUARD) {
            _arena.power_left = 180;
            _arena.pow_dur = 180;
        } else {
            _arena.power_left = 40;
            _arena.pow_dur = 40;
            if (_arena.mode == PP_BHE_MODE_LINES) {
                _arena.wave_x = _arena.x + PP_BHE_MARKER_HALF;
                _arena.wave_y = _arena.y + PP_BHE_MARKER_HALF;
                _arena.wave_age = 0;
            } else {
                var _sx2 = (((_dirbits & PP_BHE_RIGHT) != 0) ? 1 : 0) - (((_dirbits & PP_BHE_LEFT) != 0) ? 1 : 0);
                var _sy2 = (((_dirbits & PP_BHE_DOWN) != 0) ? 1 : 0) - (((_dirbits & PP_BHE_UP) != 0) ? 1 : 0);
                var _axis2 = (_sx2 != 0 && _sy2 != 0) ? PP_BHE_TIDE_HOME_DIAGONAL : PP_BHE_TIDE_HOME;
                _arena.pow_vx = _sx2 * _axis2;
                _arena.pow_vy = _sy2 * _axis2;
            }
        }
    } else if (_kind == 3) {
        _arena.power_left = 75;
        _arena.pow_dur = 75;
    } else if (_kind == 4) {
        _arena.power_left = 120;
        _arena.pow_dur = 120;
    }
}

/// Count the power down, or charge it up when its own ticks are over. Fired in the last step of a tick,
/// after the hit test, so a shot stopped this tick can still refill or extend it.
function pp_bhe_power_count(_arena) {
    if (_arena.power_kind == 0) return;
    if (_arena.power_left > 0) {
        _arena.power_left -= 1;
        if (_arena.power_left == 0) {
            _arena.aiming = 0;
            _arena.pow_travel = 0;
        }
        return;
    }
    if (_arena.power_charge < PP_BHE_POWER_MAX) {
        _arena.power_charge = min(PP_BHE_POWER_MAX, _arena.power_charge + pp_bhe_power_rate(_arena.power_kind));
    }
}

/// Whether the power in work means nothing can hit the player this tick, by kind and by mode.
function pp_bhe_power_invulnerable(_arena) {
    if (_arena.power_left <= 0) return false;
    if (_arena.power_kind == 1) return true;
    if (_arena.power_kind == 3) return true;
    if (_arena.power_kind == 2 && _arena.mode == PP_BHE_MODE_FREE) return true;
    return false;
}

/// Wall clamps for the marker top-left corner, resetting the remainder at a wall.
function pp_bhe_clamp_marker(_arena) {
    var _max_x = PP_BHE_X2 - PP_BHE_MARKER_SIZE;
    var _max_y = PP_BHE_Y2 - PP_BHE_MARKER_SIZE;
    if (_arena.x < PP_BHE_X1) { _arena.x = PP_BHE_X1; _arena.rx = PP_BHE_HALF_UNIT; }
    if (_arena.x >= _max_x) { _arena.x = _max_x; _arena.rx = PP_BHE_HALF_UNIT; }
    if (_arena.y < PP_BHE_Y1) { _arena.y = PP_BHE_Y1; _arena.ry = PP_BHE_HALF_UNIT; }
    if (_arena.y >= _max_y) { _arena.y = _max_y; _arena.ry = PP_BHE_HALF_UNIT; }
}

/// Move the marker a hazard-style mover, carrying what is smaller than a position unit in rx and ry.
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

/// The movement step, by mode. A glide cannot be steered, the shield turns instead of walking, on lines
/// left and right run along the rail and up or down hops one rail in 5 ticks, and in free play a tide in
/// work moves the player itself while a flash in work travels. Ends by remembering this tick keys.
function pp_bhe_move_player(_arena, _mask, _rate) {
    var _sx = (((_mask & PP_BHE_RIGHT) != 0) ? 1 : 0) - (((_mask & PP_BHE_LEFT) != 0) ? 1 : 0);
    var _sy = (((_mask & PP_BHE_DOWN) != 0) ? 1 : 0) - (((_mask & PP_BHE_UP) != 0) ? 1 : 0);
    var _dirbits = _mask & (PP_BHE_LEFT | PP_BHE_RIGHT | PP_BHE_UP | PP_BHE_DOWN);

    if (_arena.glide > 0) {
        _arena.glide -= 1;
        var _went = PP_BHE_GLIDE_STEPS - _arena.glide;
        _arena.x = _arena.glide_from_x + pp_bhe_round_div((_arena.glide_to_x - _arena.glide_from_x) * _went, PP_BHE_GLIDE_STEPS);
        _arena.y = _arena.glide_from_y + pp_bhe_round_div((_arena.glide_to_y - _arena.glide_from_y) * _went, PP_BHE_GLIDE_STEPS);
        if (_arena.glide == 0) {
            _arena.x = _arena.glide_to_x;
            _arena.y = _arena.glide_to_y;
            _arena.rx = PP_BHE_HALF_UNIT;
            _arena.ry = PP_BHE_HALF_UNIT;
        }
    } else if (_arena.mode == PP_BHE_MODE_GUARD) {
        pp_bhe_guard_turn(_arena, _dirbits);
    } else if (_arena.mode == PP_BHE_MODE_LINES) {
        pp_bhe_move_lines(_arena, _sx, _sy, _rate);
    } else if (_arena.power_kind == 2 && _arena.power_left > 0) {
        pp_bhe_tide_move(_arena, _sx, _sy);
    } else if (_arena.power_kind == 1 && _arena.power_left > 0 && _arena.pow_travel > 0) {
        pp_bhe_advance(_arena, _arena.pow_vx, _arena.pow_vy);
        pp_bhe_clamp_marker(_arena);
        _arena.pow_travel -= 1;
    } else {
        pp_bhe_move_marker(_arena, _mask, _rate);
    }

    _arena.prev_mask = _dirbits;
    _arena.prev_key = ((_mask & PP_BHE_POWER_KEY) != 0) ? 1 : 0;
    _arena.last_mask = _dirbits;
    _arena.key_held = _arena.prev_key;
}

/// Free play movement, with the player's own speed rate.
function pp_bhe_move_marker(_arena, _mask, _rate) {
    var _sx = (((_mask & PP_BHE_RIGHT) != 0) ? 1 : 0) - (((_mask & PP_BHE_LEFT) != 0) ? 1 : 0);
    var _sy = (((_mask & PP_BHE_DOWN) != 0) ? 1 : 0) - (((_mask & PP_BHE_UP) != 0) ? 1 : 0);
    var _speed = pp_bhe_round_div(((_sx != 0 && _sy != 0) ? PP_BHE_DIAGONAL : PP_BHE_STRAIGHT) * _rate, PP_BHE_FULL_RATE);
    pp_bhe_advance(_arena, _sx * _speed, _sy * _speed);
    pp_bhe_clamp_marker(_arena);
}

/// Turn the shield to the direction key that went down last, or to the only one held. Two going down
/// together do nothing.
function pp_bhe_guard_turn(_arena, _dirbits) {
    if (pp_bhe_bit_count(_arena.press_dir) == 1) {
        _arena.facing = pp_bhe_facing_of_bit(_arena.press_dir);
    } else if (pp_bhe_bit_count(_arena.press_dir) == 0 && pp_bhe_bit_count(_dirbits) == 1) {
        _arena.facing = pp_bhe_facing_of_bit(_dirbits);
    }
}

/// Movement on the rails: along the line at the player's speed, hopping one line in 5 ticks when up or
/// down goes down, or travelling a flash to the chosen line. A new hop waits for the hop in hand to end.
function pp_bhe_move_lines(_arena, _sx, _sy, _rate) {
    if (_arena.power_kind == 1 && _arena.power_left > 0 && _arena.pow_travel > 0) {
        _arena.pow_travel -= 1;
        _arena.pow_went += 1;
        _arena.y = _arena.pow_from_y
            + pp_bhe_round_div((_arena.pow_to_y - _arena.pow_from_y) * _arena.pow_went, PP_BHE_HOP_STEPS);
        // Along the rail only on the travel ticks: the fifth tick settles onto the rail with no step along it.
        if (_arena.pow_went <= PP_BHE_HOP_STEPS - 1) {
            pp_bhe_advance(_arena, _arena.pow_vx, 0);
            pp_bhe_clamp_marker(_arena);
        }
        if (_arena.pow_went >= PP_BHE_HOP_STEPS) {
            _arena.y = _arena.pow_to_y;
            _arena.line = _arena.chosen_line;
        }
        return;
    }
    var _speed = pp_bhe_round_div(PP_BHE_STRAIGHT * _rate, PP_BHE_FULL_RATE);
    pp_bhe_advance(_arena, _sx * _speed, 0);
    pp_bhe_clamp_marker(_arena);
    if (_arena.aiming) return;
    if (_arena.hop_left > 0) {
        _arena.hop_went += 1;
        _arena.hop_left = PP_BHE_HOP_STEPS - _arena.hop_went;
        _arena.y = _arena.hop_from_y
            + pp_bhe_round_div((_arena.hop_to_y - _arena.hop_from_y) * _arena.hop_went, PP_BHE_HOP_STEPS);
        if (_arena.hop_went >= PP_BHE_HOP_STEPS) {
            _arena.y = _arena.hop_to_y;
            _arena.hop_left = 0;
        }
        return;
    }
    // A hop needs the vertical key that went down and that direction still winning among the held keys:
    // up and down held together cancel, so a fresh up while down is held hops nowhere.
    var _up = ((_arena.press_dir & PP_BHE_UP) != 0 && (_arena.press_dir & PP_BHE_DOWN) == 0 && _sy < 0);
    var _down = ((_arena.press_dir & PP_BHE_DOWN) != 0 && (_arena.press_dir & PP_BHE_UP) == 0 && _sy > 0);
    if (!_up && !_down) return;
    var _target = _arena.line + (_down ? 1 : -1);
    if (_target < 0 || _target > 2) return;
    _arena.hop_from_y = _arena.y;
    _arena.hop_to_y = _arena.lines[_target] - PP_BHE_MARKER_HALF;
    _arena.line = _target;
    _arena.hop_went = 1;
    _arena.hop_left = PP_BHE_HOP_STEPS - 1;
    _arena.y = _arena.hop_from_y
        + pp_bhe_round_div((_arena.hop_to_y - _arena.hop_from_y) * 1, PP_BHE_HOP_STEPS);
}

/// A tide in free play moves the player: its velocity moves a tenth of the way to cruising speed in the
/// direction held each tick, and keeps going with no direction held.
function pp_bhe_tide_move(_arena, _sx, _sy) {
    if ((_sx != 0 || _sy != 0) && !_arena.power_fresh) {
        var _axis = (_sx != 0 && _sy != 0) ? PP_BHE_TIDE_DIAGONAL : PP_BHE_TIDE_TARGET;
        _arena.pow_vx += pp_bhe_round_div(_sx * _axis - _arena.pow_vx, 10);
        _arena.pow_vy += pp_bhe_round_div(_sy * _axis - _arena.pow_vy, 10);
    }
    _arena.power_fresh = 0;
    pp_bhe_advance(_arena, _arena.pow_vx, _arena.pow_vy);
    pp_bhe_clamp_marker(_arena);
}

/// Record the player centre for an echo to stand on later. One centre is appended on every tick past
/// the warning, slowed or not, so the trail index is append order, never the pattern clock: a tick where
/// slowed time skips the emit still appends, and an echo reads trail[elapsed - delay] in that order.
function pp_bhe_record_trail(_arena) {
    array_push(_arena.trail, { x: _arena.x + PP_BHE_MARKER_HALF, y: _arena.y + PP_BHE_MARKER_HALF });
}

/// Apply the next shift when the pattern clock shows its tick, at most one per step. Called at the
/// start of a step, before the power starts and before movement, so a glide into guard or lines
/// takes its first tick on this same tick.
function pp_bhe_apply_shift_if_due(_arena) {
    if (!variable_struct_exists(_arena.pattern, "shifts")) return;
    if (_arena.shift_idx >= array_length(_arena.pattern.shifts)) return;
    var _shift = _arena.pattern.shifts[_arena.shift_idx];
    if (_arena.elapsed != _shift.at) return;
    pp_bhe_apply_shift(_arena, _shift);
    _arena.shift_idx += 1;
}

/// Apply one shift at the pattern clock: the mode and lines change, the shield faces up, a hop ends, a
/// power at work stops fully charged (an aimed flash is let go of), and into guard or lines the heart
/// glides for 16 ticks, evenly, to the centre or straight to the nearest line (the upper of two as near).
/// Into free it is simply let go.
function pp_bhe_apply_shift(_arena, _shift) {
    _arena.mode = _shift.mode;
    if (!is_undefined(_shift.lines)) _arena.lines = _shift.lines;
    _arena.facing = 0;
    _arena.hop_left = 0;
    _arena.hop_went = 0;
    _arena.power_left = 0;
    _arena.pow_dur = 0;
    _arena.aiming = 0;
    _arena.power_fresh = 0;
    _arena.wave_age = 0;
    _arena.pow_travel = 0;
    _arena.pow_vx = 0;
    _arena.pow_vy = 0;
    if (_arena.power_kind != 0) _arena.power_charge = PP_BHE_POWER_MAX;
    _arena.glide = 0;
    if (_shift.mode == PP_BHE_MODE_GUARD) {
        _arena.glide_from_x = _arena.x;
        _arena.glide_from_y = _arena.y;
        _arena.glide_to_x = PP_BHE_CX - PP_BHE_MARKER_HALF;
        _arena.glide_to_y = PP_BHE_CY - PP_BHE_MARKER_HALF;
        _arena.glide = PP_BHE_GLIDE_STEPS;
        _arena.chosen_line = _arena.line;
    } else if (_shift.mode == PP_BHE_MODE_LINES) {
        var _cy = _arena.y + PP_BHE_MARKER_HALF;
        var _best = 0;
        var _best_d = abs(_arena.lines[0] - _cy);
        for (var _i = 1; _i < 3; _i++) {
            var _d = abs(_arena.lines[_i] - _cy);
            if (_d < _best_d) {
                _best_d = _d;
                _best = _i;
            }
        }
        _arena.line = _best;
        _arena.glide_from_x = _arena.x;
        _arena.glide_from_y = _arena.y;
        _arena.glide_to_x = _arena.x;
        _arena.glide_to_y = _arena.lines[_best] - PP_BHE_MARKER_HALF;
        _arena.glide = PP_BHE_GLIDE_STEPS;
        _arena.chosen_line = _arena.line;
    }
}

/// Ticks until the next shift from the pattern clock now showing, or 0 when there is none left.
function pp_bhe_shift_in(_arena) {
    if (!variable_struct_exists(_arena.pattern, "shifts")) return 0;
    if (_arena.shift_idx >= array_length(_arena.pattern.shifts)) return 0;
    var _in = _arena.pattern.shifts[_arena.shift_idx].at - _arena.elapsed;
    return (_in > 0) ? _in : 0;
}

/// Event spawns, then echo spawns, as the pattern clock reaches them. The clock itself ticks
/// at the end, so an event at time t spawns on the tick whose clock shows t.
function pp_bhe_emit(_arena) {
    if (_arena.emitter_done) return;
    var _t = _arena.elapsed;
    var _events = _arena.pattern.events;
    while (_arena.cursor < array_length(_events) && _events[_arena.cursor].at <= _arena.elapsed) {
        pp_bhe_spawn(_arena, _events[_arena.cursor]);
        _arena.cursor += 1;
    }
    if (variable_struct_exists(_arena.pattern, "echo_specs") && is_array(_arena.pattern.echo_specs)) {
        for (var _s = 0; _s < array_length(_arena.pattern.echo_specs); _s++) {
            var _echo = _arena.pattern.echo_specs[_s];
            if (_t >= _echo.delay && ((_t - _echo.delay) mod _echo.every) == 0) {
                var _src = _t - _echo.delay;
                if (_src >= 0 && _src < array_length(_arena.trail)) {
                    pp_bhe_spawn_echo(_arena, _arena.trail[_src], _echo);
                }
            }
        }
    }
    _arena.elapsed += 1;
    if (_arena.elapsed >= _arena.pattern.steps && _arena.cursor >= array_length(_events)) _arena.emitter_done = true;
}

/// A stationary echo hazard at a recorded centre, with the echo size, warning and life. It first moves
/// (without moving) this same tick, as a spawned event does.
function pp_bhe_spawn_echo(_arena, _centre, _echo) {
    var _size = _echo.size * PP_BHE_PX;
    var _half = _size / 2;
    var _cx = _centre.x;
    var _cy = _centre.y;
    var _hz = {
        x: _cx - _half, y: _cy - _half, rx: PP_BHE_HALF_UNIT, ry: PP_BHE_HALF_UNIT, vx: 0, vy: 0,
        ux: PP_BHE_TRIG_ONE, uy: 0, dx: PP_BHE_TRIG_ONE, dy: 0, turn: 0, curve: 0, spd: 0, accel: 0,
        wobble: 0, wobble_turn: 0, size: _size, life: _echo.life, age: 0, outside_steps: 0, group: -1,
        warn: _echo.warn, fade: undefined, unseen_seen: 0, unseen_hidden: 0,
        program: 0, prog: [], next_step: 0, mark: 0,
        inside: (_cx >= PP_BHE_X1 && _cx < PP_BHE_X2 && _cy >= PP_BHE_Y1 && _cy < PP_BHE_Y2) ? 1 : 0
    };
    pp_bhe_set_velocity(_hz);
    array_push(_arena.hazards, _hz);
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
        // Centre to centre, then turned by this member place in the fan. The push keeps the two 24 px apart.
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
    // prog is the to-do list itself, program its number for the hash; next_step and mark say where it has got to.
    var _cx = _at.x + _half;
    var _cy = _at.y + _half;
    var _hz = {
        x: _at.x, y: _at.y, rx: PP_BHE_HALF_UNIT, ry: PP_BHE_HALF_UNIT, vx: 0, vy: 0,
        ux: _u.x, uy: _u.y, dx: _u.x, dy: _u.y, turn: 0, curve: _ev.curve, spd: _ev.spd, accel: _ev.accel,
        wobble: _ev.wobble, wobble_turn: _ev.wobble_turn,
        size: _ev.size, life: _ev.life, age: 0, outside_steps: 0, group: _ev.group,
        warn: _ev.warn, fade: _ev.fade,
        unseen_seen: is_undefined(_ev.unseen) ? 0 : _ev.unseen[0],
        unseen_hidden: is_undefined(_ev.unseen) ? 0 : _ev.unseen[1],
        program: _ev.program_id, prog: _ev.program, next_step: 0, mark: 0,
        inside: (_cx >= PP_BHE_X1 && _cx < PP_BHE_X2 && _cy >= PP_BHE_Y1 && _cy < PP_BHE_Y2) ? 1 : 0
    };
    pp_bhe_set_velocity(_hz);
    array_push(_arena.hazards, _hz);
}

function pp_bhe_set_velocity(_hz) {
    _hz.vx = pp_bhe_round_div(_hz.spd * _hz.dx, PP_BHE_VEL_DIV);
    _hz.vy = pp_bhe_round_div(_hz.spd * _hz.dy, PP_BHE_VEL_DIV);
}

/// Where a hazard is drawn and where it hits, which is off its path when it wobbles. Wobble sways sideways to the
/// heading by amp * sin(age * 360 / period degrees), at the stated period.
function pp_bhe_place(_hz) {
    if (_hz.wobble == 0) return { x: _hz.x, y: _hz.y };
    var _t = pp_bhe_cos_sin(_hz.age * _hz.wobble_turn);
    var _swing = pp_bhe_round_div(_hz.wobble * _t.s, 65536);
    return {
        x: _hz.x + pp_bhe_round_div(_swing * _hz.dy, PP_BHE_SWING_DIV),
        y: _hz.y - pp_bhe_round_div(_swing * _hz.dx, PP_BHE_SWING_DIV)
    };
}

/// Whether a hazard is faint this tick: with a fade, while (age + from) mod (solid + faint) is solid or more.
/// Pieces of a burst never fade, as they carry no fade.
function pp_bhe_hazard_faint(_hz) {
    if (is_undefined(_hz.fade)) return false;
    var _cycle = _hz.fade[0] + _hz.fade[1];
    if (_cycle <= 0) return false;
    return (((_hz.age + _hz.fade[2]) mod _cycle) >= _hz.fade[0]);
}

/// Ticks left in the faint stretch this hazard is in, or 0 when it is not faint.
function pp_bhe_hazard_faint_left(_hz) {
    if (!pp_bhe_hazard_faint(_hz)) return 0;
    var _cycle = _hz.fade[0] + _hz.fade[1];
    return _cycle - ((_hz.age + _hz.fade[2]) mod _cycle);
}

/// Whether a hazard may hit: older than its warn and not faint. Pieces of a burst never fade.
function pp_bhe_hazard_harmless(_hz) {
    if (_hz.age <= _hz.warn) return true;
    return pp_bhe_hazard_faint(_hz);
}

/// Whether an unseen hazard is drawn this tick: seen ticks drawn, then hidden ticks not, over and over
/// on its age. Unseen decides only what is drawn; the hazard hits either way.
function pp_bhe_hazard_visible(_hz) {
    if (_hz.unseen_seen <= 0) return true;
    var _cycle = _hz.unseen_seen + _hz.unseen_hidden;
    if (_cycle <= 0) return true;
    return ((_hz.age mod _cycle) < _hz.unseen_seen);
}

/// The pieces of one burst, around the parent centre. The caller adds them after every hazard has moved,
/// so they first move next tick.
function pp_bhe_burst_pieces(_arena, _parent, _burst, _out) {
    var _half = _parent.size / 2;
    var _cx = _parent.x + _half;
    var _cy = _parent.y + _half;
    var _bx = _parent.dx;
    var _by = _parent.dy;
    if (_burst.aim) {
        var _dx = (_arena.x + PP_BHE_MARKER_HALF) - _cx;
        var _dy = (_arena.y + PP_BHE_MARKER_HALF) - _cy;
        var _d = pp_bhe_length(_dx, _dy);
        if (_d != 0) {
            _bx = pp_bhe_round_div(_dx * 256 * PP_BHE_TRIG_ONE, _d);
            _by = pp_bhe_round_div(_dy * 256 * PP_BHE_TRIG_ONE, _d);
        }
    } else if (_burst.angle >= 0) {
        var _t = pp_bhe_cos_sin(_burst.angle);
        _bx = _t.c;
        _by = _t.s;
    }
    pp_bhe_burst_at(_burst, _cx, _cy, _bx, _by, _parent.group, _out);
}

/// Pieces of a burst around one centre point, fanned about its middle direction, first moving next tick.
function pp_bhe_burst_at(_burst, _cx, _cy, _bx, _by, _group, _out) {
    var _phalf = _burst.size / 2;
    for (var _m = 0; _m < _burst.count; _m++) {
        var _fan = 0;
        if (_burst.count > 1) _fan = pp_bhe_round_div((2 * _m - (_burst.count - 1)) * _burst.spread, 2 * (_burst.count - 1));
        var _u = pp_bhe_rotate(_bx, _by, _fan);
        var _hz = {
            x: _cx - _phalf, y: _cy - _phalf, rx: PP_BHE_HALF_UNIT, ry: PP_BHE_HALF_UNIT, vx: 0, vy: 0,
            ux: _u.x, uy: _u.y, dx: _u.x, dy: _u.y, turn: 0, curve: _burst.curve, spd: _burst.spd, accel: _burst.accel,
            wobble: 0, wobble_turn: 0, size: _burst.size, life: _burst.life, age: 0, outside_steps: 0, group: _group,
            warn: 0, fade: undefined, unseen_seen: 0, unseen_hidden: 0,
            program: 0, prog: [], next_step: 0, mark: 0,
            inside: (_cx >= PP_BHE_X1 && _cx < PP_BHE_X2 && _cy >= PP_BHE_Y1 && _cy < PP_BHE_Y2) ? 1 : 0
        };
        pp_bhe_set_velocity(_hz);
        array_push(_out, _hz);
    }
}

/// Each hazard first takes the steps of its to-do list that are due, in order. Without keep in a burst, it ends there.
function pp_bhe_move_hazards(_arena) {
    var _keep = [];
    var _born = [];
    for (var _i = 0; _i < array_length(_arena.hazards); _i++) {
        var _hz = _arena.hazards[_i];
        var _took = false;
        var _dead = false;
        while (_hz.next_step < array_length(_hz.prog)) {
            var _st = _hz.prog[_hz.next_step];
            if (_st.after < 0) {
                var _half = _hz.size / 2;
                var _cx = _hz.x + _half;
                var _cy = _hz.y + _half;
                var _inside_now = (_cx >= PP_BHE_X1 && _cx < PP_BHE_X2 && _cy >= PP_BHE_Y1 && _cy < PP_BHE_Y2);
                if (_inside_now) _hz.inside = 1;
                if (!_hz.inside || _inside_now) break;
                _hz.x += min(max(_cx, PP_BHE_X1), PP_BHE_X2 - 1) - _cx;
                _hz.y += min(max(_cy, PP_BHE_Y1), PP_BHE_Y2 - 1) - _cy;
                _hz.inside = 1;
            } else if (_hz.age - _hz.mark < _st.after) {
                break;
            }
            _hz.next_step += 1;
            _hz.mark = _hz.age;
            _took = true;
            if (_st.aim || !is_undefined(_st.turn)) {
                if (_st.aim) {
                    var _h2 = _hz.size / 2;
                    var _dx = (_arena.x + PP_BHE_MARKER_HALF) - (_hz.x + _h2);
                    var _dy = (_arena.y + PP_BHE_MARKER_HALF) - (_hz.y + _h2);
                    var _d = pp_bhe_length(_dx, _dy);
                    if (_d != 0) {
                        _hz.ux = pp_bhe_round_div(_dx * 256 * PP_BHE_TRIG_ONE, _d);
                        _hz.uy = pp_bhe_round_div(_dy * 256 * PP_BHE_TRIG_ONE, _d);
                    }
                }
                if (!is_undefined(_st.turn)) {
                    var _u2 = pp_bhe_rotate(_hz.ux, _hz.uy, _st.turn);
                    _hz.ux = _u2.x;
                    _hz.uy = _u2.y;
                }
                _hz.turn = 0;
                _hz.dx = _hz.ux;
                _hz.dy = _hz.uy;
            }
            if (!is_undefined(_st.spd)) _hz.spd = _st.spd;
            if (!is_undefined(_st.accel)) _hz.accel = _st.accel;
            if (!is_undefined(_st.curve)) _hz.curve = _st.curve;
            if (!is_undefined(_st.burst)) {
                pp_bhe_burst_pieces(_arena, _hz, _st.burst, _born);
                if (!_st.burst.keep) {
                    _dead = true;
                    break;
                }
            }
        }
        if (_dead) continue;
        if (_hz.accel != 0 || _hz.curve != 0) {
            _hz.spd = max(0, _hz.spd + _hz.accel);
            _hz.turn += _hz.curve;
            var _u = pp_bhe_rotate(_hz.ux, _hz.uy, _hz.turn);
            _hz.dx = _u.x;
            _hz.dy = _u.y;
            pp_bhe_set_velocity(_hz);
        } else if (_took) {
            pp_bhe_set_velocity(_hz);
        }
        pp_bhe_advance(_hz, _hz.vx, _hz.vy);
        _hz.age += 1;
        if (_hz.x + _hz.size < PP_BHE_X1 || _hz.x > PP_BHE_X2 || _hz.y + _hz.size < PP_BHE_Y1 || _hz.y > PP_BHE_Y2) {
            _hz.outside_steps += 1;
        } else {
            _hz.outside_steps = 0;
        }
        var _s2 = _hz.size / 2;
        if (_hz.x + _s2 >= PP_BHE_X1 && _hz.x + _s2 < PP_BHE_X2 && _hz.y + _s2 >= PP_BHE_Y1 && _hz.y + _s2 < PP_BHE_Y2) {
            _hz.inside = 1;
        }
        if (_hz.age < _hz.life && _hz.outside_steps <= PP_BHE_OUTSIDE_STEPS) array_push(_keep, _hz);
    }
    for (var _b = 0; _b < array_length(_born); _b++) array_push(_keep, _born[_b]);
    _arena.hazards = _keep;
}

/// The fist centre and the weapon heading now: the pose hand from the feet, mirrored when facing left,
/// and the starting direction turned by the turn so far.
function pp_bhe_enemy_fist(_arena) {
    var _en = _arena.enemy;
    var _poses = _arena.pattern.actor.poses;
    var _hand_x = 0;
    var _hand_y = 0;
    if (_en.pose >= 0 && _en.pose < array_length(_poses)) {
        _hand_x = _en.face ? _poses[_en.pose].hand_x : -_poses[_en.pose].hand_x;
        _hand_y = _poses[_en.pose].hand_y;
    }
    var _h = pp_bhe_rotate(_en.ux, _en.uy, _en.turn);
    return { x: _en.x + _hand_x, y: _en.y + _hand_y, ux: _h.x, uy: _h.y };
}

/// One actor coordinate when its act is taken. A player coordinate brings the fist, in the new pose and
/// facing, to the player centre; here is where the enemy already is.
function pp_bhe_resolve_coord(_arena, _value, _axis) {
    var _en = _arena.enemy;
    if (_value == PP_BHE_COORD_PLAYER) {
        var _fist = pp_bhe_enemy_fist(_arena);
        if (_axis == 0) return (_arena.x + PP_BHE_MARKER_HALF) - (_fist.x - _en.x);
        return (_arena.y + PP_BHE_MARKER_HALF) - (_fist.y - _en.y);
    }
    if (_value == PP_BHE_COORD_HERE) return (_axis == 0) ? _en.x : _en.y;
    return _value;
}

/// Fire an act burst from the tip (reach from the fist along the heading) or from the hand.
function pp_bhe_enemy_fire(_arena, _burst) {
    var _fist = pp_bhe_enemy_fist(_arena);
    var _ox = _fist.x;
    var _oy = _fist.y;
    if (_burst.from == "tip") {
        _ox += pp_bhe_round_div(_fist.ux * _arena.enemy.reach, PP_BHE_TRIG_ONE);
        _oy += pp_bhe_round_div(_fist.uy * _arena.enemy.reach, PP_BHE_TRIG_ONE);
    }
    var _bx = _fist.ux;
    var _by = _fist.uy;
    if (_burst.aim) {
        var _dx = (_arena.x + PP_BHE_MARKER_HALF) - _ox;
        var _dy = (_arena.y + PP_BHE_MARKER_HALF) - _oy;
        var _d = pp_bhe_length(_dx, _dy);
        if (_d != 0) {
            _bx = pp_bhe_round_div(_dx * 256 * PP_BHE_TRIG_ONE, _d);
            _by = pp_bhe_round_div(_dy * 256 * PP_BHE_TRIG_ONE, _d);
        }
    } else if (_burst.angle >= 0) {
        var _t = pp_bhe_cos_sin(_burst.angle);
        _bx = _t.c;
        _by = _t.s;
    }
    pp_bhe_burst_at(_burst, _ox, _oy, _bx, _by, -1, _arena.hazards);
}

/// Take one act at the enemy: pose and face first, then its walk, its weapon direction, its strike,
/// then live, body and unseen, then fire.
function pp_bhe_enemy_apply_act(_arena, _act) {
    var _en = _arena.enemy;
    if (_act.pose >= 0) _en.pose = _act.pose;
    if (_act.face >= 0) _en.face = _act.face;
    if (!is_undefined(_act.to_x)) {
        _en.x0 = _en.x;
        _en.y0 = _en.y;
        _en.x1 = pp_bhe_resolve_coord(_arena, _act.to_x, 0);
        _en.y1 = pp_bhe_resolve_coord(_arena, _act.to_y, 1);
        _en.over = _act.over;
        _en.arc = _act.arc;
        _en.went = 0;
        if (_en.over <= 0) {
            _en.x = _en.x1;
            _en.y = _en.y1;
        }
    }
    if (_act.aim || _act.angle >= 0) {
        if (_act.aim) {
            var _fist = pp_bhe_enemy_fist(_arena);
            var _dx = (_arena.x + PP_BHE_MARKER_HALF) - _fist.x;
            var _dy = (_arena.y + PP_BHE_MARKER_HALF) - _fist.y;
            var _d = pp_bhe_length(_dx, _dy);
            if (_d != 0) {
                _en.ux = pp_bhe_round_div(_dx * 256 * PP_BHE_TRIG_ONE, _d);
                _en.uy = pp_bhe_round_div(_dy * 256 * PP_BHE_TRIG_ONE, _d);
            }
        } else {
            var _t = pp_bhe_cos_sin(_act.angle);
            _en.ux = _t.c;
            _en.uy = _t.s;
        }
        _en.turn = 0;
        _en.turn0 = 0;
        _en.turn1 = 0;
    }
    if (!is_undefined(_act.turn) || !is_undefined(_act.reach)) {
        _en.turn0 = _en.turn;
        _en.reach0 = _en.reach;
        _en.turn1 = is_undefined(_act.turn) ? _en.turn : _act.turn;
        _en.reach1 = is_undefined(_act.reach) ? _en.reach : _act.reach;
        _en.strike = _act.strike;
        _en.struck = 0;
    }
    if (!is_undefined(_act.live)) _en.live = _act.live;
    if (!is_undefined(_act.body)) _en.body = _act.body;
    if (!is_undefined(_act.unseen)) _en.unseen = _act.unseen;
    if (!is_undefined(_act.fire)) pp_bhe_enemy_fire(_arena, _act.fire);
}

/// The enemy, one tick: every act whose time has come since the last one, in order, then count its
/// clock, then one tick of its walk and one of its strike. The walk position is from plus the share
/// gone, and the height loses the arc share, which is nothing at either end.
function pp_bhe_enemy_tick(_arena) {
    var _en = _arena.enemy;
    var _acts = _arena.pattern.actor.acts;
    while (_en.next_act < array_length(_acts)) {
        var _act = _acts[_en.next_act];
        if (_en.clock - _en.mark < _act.after) break;
        pp_bhe_enemy_apply_act(_arena, _act);
        _en.next_act += 1;
        _en.mark = _en.clock;
    }
    _en.clock += 1;
    if (_en.went < _en.over) {
        _en.went += 1;
        _en.x = _en.x0 + pp_bhe_round_div((_en.x1 - _en.x0) * _en.went, _en.over);
        _en.y = _en.y0 + pp_bhe_round_div((_en.y1 - _en.y0) * _en.went, _en.over)
            - pp_bhe_round_div(4 * _en.arc * _en.went * (_en.over - _en.went), _en.over * _en.over);
    }
    if (_en.struck < _en.strike) {
        _en.struck += 1;
        _en.turn = _en.turn0 + pp_bhe_round_div((_en.turn1 - _en.turn0) * _en.struck, _en.strike);
        _en.reach = _en.reach0 + pp_bhe_round_div((_en.reach1 - _en.reach0) * _en.struck, _en.strike);
    }
}

/// Whether the enemy has nothing more to do: no act left, and its walk and strike are done.
function pp_bhe_enemy_done(_arena) {
    if (is_undefined(_arena.enemy)) return true;
    var _en = _arena.enemy;
    if (_en.next_act < array_length(_arena.pattern.actor.acts)) return false;
    if (_en.went < _en.over || _en.struck < _en.strike) return false;
    return true;
}

/// A tide washes away what it touches, after the hazards and the enemy have moved, before the shield.
/// Free play eats every bullet not harmless whose hit box comes within 14 px of the centre. On lines a
/// wave from where the player stood reaches 14 px and 4 px more a tick both ways, eating bullets within
/// 8 px of its height and that far along. In guard there is no wash: the second shield stops them.
function pp_bhe_tide_wash(_arena) {
    var _mx = _arena.x + PP_BHE_MARKER_HALF;
    var _my = _arena.y + PP_BHE_MARKER_HALF;
    var _keep = [];
    if (_arena.mode == PP_BHE_MODE_LINES) {
        _arena.wave_age += 1;
        var _reach = (10 + 4 * _arena.wave_age) * PP_BHE_PX;
        for (var _i = 0; _i < array_length(_arena.hazards); _i++) {
            var _hz = _arena.hazards[_i];
            var _gone = false;
            if (!pp_bhe_hazard_harmless(_hz)) {
                var _p = pp_bhe_place(_hz);
                var _half = _hz.size / 2;
                if (abs(_p.y + _half - _arena.wave_y) <= 8 * PP_BHE_PX
                    && abs(_p.x + _half - _arena.wave_x) <= _reach) {
                    _gone = true;
                }
            }
            if (!_gone) array_push(_keep, _hz);
        }
    } else if (_arena.mode == PP_BHE_MODE_FREE) {
        for (var _j = 0; _j < array_length(_arena.hazards); _j++) {
            var _h2 = _arena.hazards[_j];
            var _gone2 = false;
            if (!pp_bhe_hazard_harmless(_h2)) {
                var _p2 = pp_bhe_place(_h2);
                var _half2 = _h2.size / 2;
                var _reach2 = _half2 - PP_BHE_INSET + 14 * PP_BHE_PX;
                if (abs(_p2.x + _half2 - _mx) < _reach2 && abs(_p2.y + _half2 - _my) < _reach2) _gone2 = true;
            }
            if (!_gone2) array_push(_keep, _h2);
        }
    } else {
        return;
    }
    _arena.hazards = _keep;
}

/// The shield stops what it faces. A bullet not harmless is stopped when its centre is closer than
/// 15 + size/2 - 2 px on the larger axis and the shield is on its side. A flash parry stops on every
/// side, a tide in guard also on the far side, and with helm in guard the shield is gone. A stopped
/// shot refills a parry, and in slowed time adds 16 ticks up to 120.
function pp_bhe_shield_stop(_arena) {
    if (_arena.mode != PP_BHE_MODE_GUARD) return;
    if (_arena.power_kind == 3 && _arena.power_left > 0) return;
    var _mx = _arena.x + PP_BHE_MARKER_HALF;
    var _my = _arena.y + PP_BHE_MARKER_HALF;
    var _parry = (_arena.power_kind == 1 && _arena.power_left > 0);
    var _second = (_arena.power_kind == 2 && _arena.power_left > 0);
    var _keep = [];
    for (var _i = 0; _i < array_length(_arena.hazards); _i++) {
        var _hz = _arena.hazards[_i];
        var _stopped = false;
        if (!pp_bhe_hazard_harmless(_hz)) {
            var _p = pp_bhe_place(_hz);
            var _half = _hz.size / 2;
            var _dx = (_p.x + _half) - _mx;
            var _dy = (_p.y + _half) - _my;
            if (max(abs(_dx), abs(_dy)) < 15 * PP_BHE_PX + _half - 2 * PP_BHE_PX) {
                var _side = pp_bhe_side_of(_dx, _dy);
                if (_parry || _side == _arena.facing || (_second && _side == ((_arena.facing + 2) mod 4))) {
                    _stopped = true;
                }
            }
        }
        if (_stopped) {
            _arena.stopped += 1;
            if (_parry) _arena.power_charge = PP_BHE_POWER_MAX;
            if (_arena.power_kind == 4 && _arena.power_left > 0) {
                _arena.power_left = min(120, _arena.power_left + 16);
            }
        } else {
            array_push(_keep, _hz);
        }
    }
    _arena.hazards = _keep;
}

/// Centre distance strictly below the sum of the inset half sizes, on both axes, and not harmless.
function pp_bhe_hazard_overlaps(_arena, _hz) {
    if (pp_bhe_hazard_harmless(_hz)) return false;
    var _mx = _arena.x + PP_BHE_MARKER_HALF;
    var _my = _arena.y + PP_BHE_MARKER_HALF;
    var _half = _hz.size / 2;
    var _reach = _half - PP_BHE_INSET + PP_BHE_MARKER_HALF - PP_BHE_INSET;
    var _p = pp_bhe_place(_hz);
    return (abs(_p.x + _half - _mx) < _reach && abs(_p.y + _half - _my) < _reach);
}

/// The weapon is a row of squares 4 px apart from its head, reach from the fist, back toward its butt.
/// A square of the first 14 px touches the player within 7 px on both axes, the rest within 3. In guard
/// the weapon cannot hit while the fist is on the shield side.
function pp_bhe_weapon_hits(_arena) {
    var _en = _arena.enemy;
    if (_en.live == 0) return false;
    var _mx = _arena.x + PP_BHE_MARKER_HALF;
    var _my = _arena.y + PP_BHE_MARKER_HALF;
    var _fist = pp_bhe_enemy_fist(_arena);
    if (_arena.mode == PP_BHE_MODE_GUARD) {
        if (pp_bhe_side_of(_fist.x - _mx, _fist.y - _my) == _arena.facing) return false;
    }
    var _actor = _arena.pattern.actor;
    for (var _d = _en.reach; _d >= _en.reach - _actor.length; _d -= 4 * PP_BHE_PX) {
        var _sx = _fist.x + pp_bhe_round_div(_fist.ux * _d, PP_BHE_TRIG_ONE);
        var _sy = _fist.y + pp_bhe_round_div(_fist.uy * _d, PP_BHE_TRIG_ONE);
        var _tol = ((_en.reach - _d) < 14 * PP_BHE_PX) ? 7 * PP_BHE_PX : 3 * PP_BHE_PX;
        if (abs(_sx - _mx) < _tol && abs(_sy - _my) < _tol) return true;
    }
    return false;
}

/// The body while an act has set it: within 11 px each side of the feet, and from 2 px under them to
/// 46 px above.
function pp_bhe_body_hits(_arena) {
    var _en = _arena.enemy;
    if (_en.body == 0) return false;
    var _mx = _arena.x + PP_BHE_MARKER_HALF;
    var _my = _arena.y + PP_BHE_MARKER_HALF;
    return (abs(_mx - _en.x) < 11 * PP_BHE_PX && _my > _en.y - 46 * PP_BHE_PX && _my < _en.y + 2 * PP_BHE_PX);
}

/// Centre distance strictly below the sum of the inset half sizes, on both axes, for hazards and the enemy.
function pp_bhe_overlaps(_arena) {
    for (var _i = 0; _i < array_length(_arena.hazards); _i++) {
        if (pp_bhe_hazard_overlaps(_arena, _arena.hazards[_i])) return true;
    }
    if (!is_undefined(_arena.enemy)) {
        if (pp_bhe_body_hits(_arena)) return true;
        if (pp_bhe_weapon_hits(_arena)) return true;
    }
    return false;
}

/// The hit test. Nothing can hit on a glide, while safe from the last hit, or while the power covers
/// the player. Helm in guard and on lines eats a shot that touches the heart instead, for 40 charge
/// back a shot. In guard a bullet that touches the heart on a hit is then removed.
function pp_bhe_hit_test(_arena) {
    if (_arena.glide > 0) return false;
    if (_arena.power_kind == 3 && _arena.power_left > 0 && _arena.mode != PP_BHE_MODE_FREE) {
        var _keep = [];
        for (var _i = 0; _i < array_length(_arena.hazards); _i++) {
            var _hz = _arena.hazards[_i];
            if (pp_bhe_hazard_overlaps(_arena, _hz)) {
                _arena.power_charge = min(PP_BHE_POWER_MAX, _arena.power_charge + 40);
            } else {
                array_push(_keep, _hz);
            }
        }
        _arena.hazards = _keep;
        return false;
    }
    if (_arena.inv > 0 || pp_bhe_power_invulnerable(_arena)) return false;
    if (!pp_bhe_overlaps(_arena)) return false;
    if (_arena.mode == PP_BHE_MODE_GUARD) {
        var _left = [];
        for (var _j = 0; _j < array_length(_arena.hazards); _j++) {
            var _h2 = _arena.hazards[_j];
            if (!pp_bhe_hazard_overlaps(_arena, _h2)) array_push(_left, _h2);
        }
        _arena.hazards = _left;
    }
    return true;
}

/// The state hash: the first 16 hex digits of SHA-1 over the state as one u32 and then s32 values.
/// _buffer is a scratch buffer from buffer_create(1024, buffer_grow, 1); the caller owns it.
/// Sections are gained only when the pattern has the field behind them, so older patterns keep the
/// hash they had: a hazard gains solid, faint and from when it has a fade, the enemy block follows the
/// hazards when there is an actor, the guard and lines block is in guard and on lines, the shift block
/// is in a pattern with shifts, the power block is with a power, and the echo trail is in a pattern
/// with an echo.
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
            _hz.accel, _hz.wobble, _hz.wobble_turn, _hz.size / PP_BHE_PX, _hz.life, _hz.age, _hz.outside_steps,
            _hz.warn, _hz.program, _hz.next_step, _hz.mark, _hz.inside];
        if (!is_undefined(_hz.fade)) {
            array_push(_row, _hz.fade[0]);
            array_push(_row, _hz.fade[1]);
            array_push(_row, _hz.fade[2]);
        }
        if (_hz.unseen_seen != 0 || _hz.unseen_hidden != 0) {
            array_push(_row, _hz.unseen_seen);
            array_push(_row, _hz.unseen_hidden);
        }
        for (var _r = 0; _r < array_length(_row); _r++) buffer_write(_buffer, buffer_s32, _row[_r]);
    }
    if (!is_undefined(_arena.enemy)) {
        var _en = _arena.enemy;
        var _erow = [_en.x, _en.y, _en.pose, _en.face, _en.next_act, _en.mark, _en.clock, _en.x0, _en.y0, _en.x1, _en.y1,
            _en.arc, _en.over, _en.went, _en.ux, _en.uy, _en.turn, _en.turn0, _en.turn1, _en.reach, _en.reach0,
            _en.reach1, _en.strike, _en.struck, _en.live, _en.body];
        for (var _e = 0; _e < array_length(_erow); _e++) buffer_write(_buffer, buffer_s32, _erow[_e]);
    }
    var _has_shifts = (variable_struct_exists(_arena.pattern, "shifts") && array_length(_arena.pattern.shifts) > 0);
    if (_arena.mode == PP_BHE_MODE_GUARD || _arena.mode == PP_BHE_MODE_LINES || _has_shifts) {
        var _mrow = [_arena.mode, _arena.facing, _arena.line, _arena.hop_left, _arena.hop_from_y,
            _arena.prev_mask, _arena.stopped];
        if (_has_shifts) {
            array_push(_mrow, _arena.shift_idx);
            array_push(_mrow, _arena.glide);
            array_push(_mrow, _arena.glide_from_x);
            array_push(_mrow, _arena.glide_from_y);
        }
        for (var _m = 0; _m < array_length(_mrow); _m++) buffer_write(_buffer, buffer_s32, _mrow[_m]);
    }
    if (_arena.power_kind != 0) {
        var _prow = [_arena.power_kind, _arena.power_charge, _arena.power_left, _arena.key_held,
            _arena.pow_vx, _arena.pow_vy, _arena.aiming, _arena.last_dir, _arena.chosen_line,
            _arena.power_fresh, _arena.wave_x, _arena.wave_y, _arena.wave_age,
            _arena.flash_from_x, _arena.flash_from_y, _arena.flash_tx, _arena.flash_ty,
            _arena.hop_to_y, _arena.glide_to_x, _arena.glide_to_y];
        for (var _p = 0; _p < array_length(_prow); _p++) buffer_write(_buffer, buffer_s32, _prow[_p]);
    }
    if (variable_struct_exists(_arena.pattern, "echo_specs") && is_array(_arena.pattern.echo_specs)
        && array_length(_arena.pattern.echo_specs) > 0) {
        for (var _t = 0; _t < array_length(_arena.trail); _t++) {
            buffer_write(_buffer, buffer_s32, _arena.trail[_t].x);
            buffer_write(_buffer, buffer_s32, _arena.trail[_t].y);
        }
    }
    return string_copy(buffer_sha1(_buffer, 0, buffer_tell(_buffer)), 1, 16);
}
