/// pp_dodge_arena: the box, the marker and the fairness rules (spec 08).
/// Hazards are structs in one array, not instances, so a whole phase can be simulated by the data checker and by the
/// debug preview. Geometry comes from pp_config so no number is repeated here.
/// Provenance: knowledge\PROVENANCE.md, entry "battle state machine and turn loop".

/// Inclusive box bounds in frame coordinates.
function pp_arena_geometry() {
    var _x1 = PP_ARENA_CX - PP_ARENA_W * 0.5;
    var _y1 = PP_ARENA_CY - PP_ARENA_H * 0.5;
    return { x1: _x1, y1: _y1, x2: _x1 + PP_ARENA_W, y2: _y1 + PP_ARENA_H };
}

/// The one conversion from a data recipe angle to a GameMaker direction, and the only place either handedness is named.
/// A data recipe is written the way an artist reads the box on the screen: 0 right, 90 down, 180 left, 270 up, so a
/// positive turn is clockwise. GameMaker directions run the other way: 0 right, 90 up, 180 left, 270 down (the manual's
/// direction page states it, checked 2026-10-19), so the two differ by a mirror. Every degree a recipe states passes
/// through here exactly once, at spawn:
/// - frame.angle (plus spread) is converted here,
/// - frame.curve is negated here, because a positive curve means clockwise on screen while adding to a GameMaker
///   direction turns counter-clockwise. The hazard carries the already converted curve.
/// `aim` is exempt: point_direction reads screen coordinates and already returns a GameMaker direction.
function pp_angle_to_gm(_data_angle) {
    return ((360 - (_data_angle mod 360)) mod 360);
}

/// A fresh arena for one pattern. The marker starts centred every phase (spec 08 geometry).
function pp_arena_new_float(_pattern, _seed, _attack_value, _intensity = undefined) {
    var _g = pp_arena_geometry();
    // POLISH GODLY: the mercy intensity band, {band 0 to 2, speed_mult, fx_power 1 to 3}; the baseline is band 0.
    if (is_undefined(_intensity)) _intensity = { band: 0, speed_mult: 1, fx_power: 1 };
    var _cx = PP_ARENA_CX - PP_MARKER_SIZE * 0.5;
    var _cy = PP_ARENA_CY - PP_MARKER_SIZE * 0.5;
    return {
        pattern: _pattern,
        geometry: _g,
        emitter: pp_recipe_begin(_pattern, _seed, _intensity.band, _intensity.speed_mult),
        intensity: _intensity,
        shake_steps: 0, shake_power: 1, flash_steps: 0, flash_total: 0, name_text: "", name_steps: 0,
        tint: 0, pose: "", pose_steps: 0, tells: [],
        bullet_override: "",   // Phase J: the enemy row's own bullet sheet (the director sets it), used when a hazard names no sprite

        warn_steps: PP_ARENA_WARN_STEPS,
        phase_steps: 0,
        hazards: [],
        marker: { x: _cx, y: _cy, inv: 0, trail: [] },
        hit_flash: 0,
        hits: 0,
        cleared: false,
        ended: false,
        capped: false,
        attack: _attack_value,
        soul_id: ""    // the party member the SOUL stands for; the director sets it after pp_arena_new (card BULLETS-AND-SOUL)
    };
}

/// Card BULLETS-AND-SOUL (knowledge\BULLETS-AND-SOUL-2026-11-28.md): the bullet sprite that depicts one attack, chosen by
/// pattern id. Every pattern today uses size 8, the size of these sprites, so drawing never changes a hit box. An id with
/// no row returns "" and the caller draws the old block, so a new pattern needs no art to work.
function pp_arena_bullet_sprite(_pattern_id) {
    switch (_pattern_id) {
        case "tutorial_slow_rain": return "spr_pp_bul_mop";        // Navy Sailor, Deck Hound: wet mop head and its drips
        case "percy_rain": return "spr_pp_bul_tide";               // Percy: falling seawater
        case "percy_wall": return "spr_pp_bul_crest";              // Percy: breakwater, a wave crest with foam
        case "percy_fan": return "spr_pp_bul_prong";               // Percy: trident head
        case "officer_stamp": return "spr_pp_bul_stamp";           // Morgan: rubber stamps
        case "officer_stamp_grid": return "spr_pp_bul_stamp";       // Morgan: stamp grid, stamps press and linger
        case "officer_clipboard": return "spr_pp_bul_clipboard";   // Morgan: flying clipboards
        case "officer_paperwork": return "spr_pp_bul_paper";       // Morgan: loose sheets
        // Lane PATTERNS (2026-11-28): the eight attacks that had no recipe.
        case "deck_rat_scurry": return "spr_pp_bul_rat";           // Deck Rat: rats scurrying along the floor
        case "gull_dive": return "spr_pp_bul_gull";                // Gull: diving gull (frames 0,1), shed feather (2,3)
        case "wave_crest": return "spr_pp_bul_wave";               // Rogue Wave: 16 px crest wall with a gap
        case "rope_knot_tighten": return "spr_pp_bul_knot";        // Rope Knot: rope loop that tightens
        case "slime_splat": return "spr_pp_bul_slime";             // Bilge Slime: glob (0,1), lingering puddle (2,3)
        case "whistle_rings": return "spr_pp_bul_whistle";         // Whistle: expanding sound ring
        case "rum_bottle_lob": return "spr_pp_bul_rum";            // Morgan: rum bottle (0,1), glass shards (2,3)
        case "cutlass_sweep": return "spr_pp_bul_cutlass";         // Morgan: cutlass crescent
    }
    return "";
}

/// Sheets drawn facing left that are mirrored when the hazard travels right (the rats run both ways).
function pp_arena_bullet_flip(_pattern_id) {
    return (_pattern_id == "deck_rat_scurry");
}

/// The SOUL sprite name for this arena, or "" when no sheet is in the art index (the caller then draws the old block).
/// A party id with no sheet of its own gets the hero's, which is the unassigned god's heart cut by the knife.
function pp_arena_soul_sprite(_arena) {
    var _id = "";
    if (variable_struct_exists(_arena, "soul_id")) _id = _arena.soul_id;
    var _name = "spr_pp_soul_" + string(_id);
    if (_id != "" && pp_art_has(_name)) return _name;
    if (pp_art_has("spr_pp_soul_hero")) return "spr_pp_soul_hero";
    return "";
}

/// Marker centre in frame coordinates.
function pp_arena_marker_centre(_arena) {
    return {
        x: _arena.marker.x + PP_MARKER_SIZE * 0.5,
        y: _arena.marker.y + PP_MARKER_SIZE * 0.5
    };
}

function pp_arena_add_hazard(_arena, _hz) {
    if (!variable_struct_exists(_hz, "outside_steps")) _hz.outside_steps = 0;
    array_push(_arena.hazards, _hz);
    return _hz;
}

/// Fairness rule 2 (spec 08): no hazard appears within 24 pixels of the marker. A spawn that would break it is pushed
/// away from the marker to exactly the exclusion radius, which keeps the recipe's shape intent without a silent skip.
function pp_arena_fit_spawn(_arena, _x, _y, _size) {
    var _m = pp_arena_marker_centre(_arena);
    var _hx = _x + _size * 0.5;
    var _hy = _y + _size * 0.5;
    var _d = point_distance(_m.x, _m.y, _hx, _hy);
    if (_d >= PP_SPAWN_EXCLUSION) return { x: _x, y: _y };

    if (_d < 0.001) {
        return { x: _x, y: _y - PP_SPAWN_EXCLUSION };
    }
    var _dir = point_direction(_m.x, _m.y, _hx, _hy);
    return {
        x: _m.x + lengthdir_x(PP_SPAWN_EXCLUSION, _dir) - _size * 0.5,
        y: _m.y + lengthdir_y(PP_SPAWN_EXCLUSION, _dir) - _size * 0.5
    };
}

/// Effective position of a hazard, including its wobble. Collision and drawing both use this, never the raw position.
/// The wobble offset is perpendicular to travel; a sine swings both ways, so the sign of the quarter turn does not
/// change the path and `dir + 90` stays in GameMaker terms.
function pp_arena_hazard_pos(_hz) {
    if (_hz.wobble_amp <= 0 || _hz.wobble_period <= 0) return { x: _hz.x, y: _hz.y };
    var _wob = sin(_hz.age * 360 / _hz.wobble_period) * _hz.wobble_amp;
    return {
        x: _hz.x + lengthdir_x(_wob, _hz.dir + 90),
        y: _hz.y + lengthdir_y(_wob, _hz.dir + 90)
    };
}

/// One step of the phase. Returns {hit, cleared, ended}.
/// The director applies the health loss, so the arena never touches the party.
function pp_arena_step_float(_arena, _vx, _vy) {
    if (_arena.ended) return { hit: false, cleared: _arena.cleared, ended: true };

    _arena.phase_steps += 1;

    if (_arena.warn_steps > 0) {
        _arena.warn_steps -= 1;
        return { hit: false, cleared: false, ended: false };
    }

    pp_arena_move_marker(_arena, _vx, _vy);
    pp_arena_fx_step(_arena);
    pp_recipe_step(_arena.emitter, _arena);
    pp_arena_move_hazards(_arena);

    var _hit_now = pp_arena_check_hit(_arena);
    if (_hit_now) {
        _arena.hits += 1;
        _arena.hit_flash = 6;
        _arena.marker.inv = PP_INVULN_STEPS;
    }

    if (_arena.hit_flash > 0) _arena.hit_flash -= 1;
    if (_arena.marker.inv > 0) _arena.marker.inv -= 1;

    var _by_cap = (_arena.phase_steps >= PP_ARENA_CAP_STEPS);
    var _by_content = _arena.emitter.done && pp_arena_live_hazards(_arena) == 0;
    if (_by_cap || _by_content) {
        _arena.ended = true;
        _arena.capped = _by_cap;
        _arena.cleared = (_arena.hits == 0) && !_by_cap;
    }

    return { hit: _hit_now, cleared: _arena.cleared, ended: _arena.ended };
}

/// POLISH GODLY (2026-11-30): effects are data (pattern.fx) and never hazards. column and lane are telegraphs that sit
/// in the pattern ahead of the hazard they announce; the other kinds set a timer the draw reads. A row with a min_band
/// above the arena's band is skipped. Hit boxes never move with a shake.
function pp_arena_fx_step(_arena) {
    var _pat = _arena.pattern;
    var _now = _arena.emitter.elapsed;
    var _int = _arena.intensity;
    if (_arena.shake_steps > 0) _arena.shake_steps -= 1;
    if (_arena.flash_steps > 0) _arena.flash_steps -= 1;
    if (_arena.name_steps > 0) _arena.name_steps -= 1;
    if (_arena.pose_steps > 0) _arena.pose_steps -= 1;
    if (_arena.pose_steps <= 0) _arena.pose = "";
    if (!variable_struct_exists(_pat, "fx")) return;
    for (var i = 0; i < array_length(_pat.fx); i++) {
        var _fx = _pat.fx[i];
        if (_fx.at != _now) continue;
        if (variable_struct_exists(_fx, "min_band") && _fx.min_band > _int.band) continue;
        var _power = (variable_struct_exists(_fx, "power") ? _fx.power : 1) + (_int.fx_power - 1);
        switch (_fx.kind) {
            case "shake":
                _arena.shake_steps = _fx.dur;
                _arena.shake_power = clamp(_power, 1, 4);
                break;
            case "flash":
                _arena.flash_steps = _fx.dur + (_int.fx_power - 1) * 2;
                _arena.flash_total = _arena.flash_steps;
                break;
            case "name":
                _arena.name_text = _fx.text;
                if (_int.band >= 1 && variable_struct_exists(_fx, "alt") && array_length(_fx.alt) >= _int.band) {
                    _arena.name_text = _fx.alt[_int.band - 1];
                }
                _arena.name_steps = _fx.dur;
                break;
            case "tint":
                _arena.tint = _fx.power;
                break;
            case "raise":
            case "plant":
                _arena.pose = _fx.kind;
                _arena.pose_steps = _fx.dur;
                if (_fx.kind == "plant") { _arena.shake_steps = max(_arena.shake_steps, 10); _arena.shake_power = clamp(_power, 1, 4); }
                break;
            default:   // column, lane, ring: drawn while they are live
                array_push(_arena.tells, { kind: _fx.kind, from: _fx.at, until: _fx.at + _fx.dur,
                    x: variable_struct_exists(_fx, "x") ? _fx.x : 0, y: variable_struct_exists(_fx, "y") ? _fx.y : 0,
                    w: variable_struct_exists(_fx, "w") ? _fx.w : 8, h: variable_struct_exists(_fx, "h") ? _fx.h : 8 });
        }
    }
}

/// Horizontal offset of the frame and the boss while the arena shakes (the hazards and the marker never move).
function pp_arena_shake_x(_arena) {
    if (_arena.shake_steps <= 0) return 0;
    var _m = ((_arena.shake_steps div 2) mod 2 == 0) ? 1 : -1;
    return _m * _arena.shake_power;
}

/// Vertical offset of the boss: raised while a telegraph builds, planted when the strike lands.
function pp_arena_pose_dy(_arena) {
    if (_arena.pose == "raise") return -4;
    if (_arena.pose == "plant") return 3;
    return 0;
}

/// Background pass: the phase tint (storm rain outside the box, darker box), the flash, then the live telegraphs.
function pp_arena_draw_back(_arena) {
    var _g = _arena.geometry;
    var _now = _arena.emitter.elapsed;
    if (_arena.tint >= 1) {
        // Rain streaks over the field outside the box: the box fill below covers any that fall inside it.
        draw_set_colour(pp_role_colour("dim"));
        var _n = (_arena.tint >= 2) ? 40 : 24;
        for (var i = 0; i < _n; i++) {
            var _rx = (i * 43 + _arena.phase_steps * 2) mod PP_FRAME_W;
            var _ry = (i * 71 + _arena.phase_steps * 5) mod PP_FRAME_H;
            draw_line(_rx, _ry, _rx - 2, _ry + 5);
        }
        draw_set_colour(pp_role_colour("ink"));
        if (_arena.tint >= 2) {
            draw_rectangle(_g.x1, _g.y1, _g.x2, _g.y2, false);
        } else {
            for (var yy = _g.y1; yy <= _g.y2; yy += 2) draw_line(_g.x1, yy, _g.x2, yy);
        }
    }
    if (_arena.flash_steps > 0 && (_arena.flash_steps div 2) mod 2 == 0) {
        pp_art_draw_tiled("spr_pp_dither", 0, 0, pp_role_colour("text"), 1);
        if (_arena.intensity.fx_power >= 3 && _arena.flash_steps > _arena.flash_total - 3) {
            pp_art_draw_tiled("spr_pp_dither", 1, 0, pp_role_colour("text"), 1);   // the two checkers make one solid white
        }
    }
    for (var i = 0; i < array_length(_arena.tells); i++) {
        var _tl = _arena.tells[i];
        if (_now < _tl.from || _now >= _tl.until) continue;
        var _left = _tl.until - _now;
        var _lit = (_left > 10) ? ((_left div 3) mod 2 == 0) : ((_left div 1) mod 2 == 0);
        draw_set_colour(_lit ? pp_role_colour("text") : pp_role_colour("dim"));
        if (_tl.kind == "column") {
            draw_rectangle(_tl.x, _g.y1, _tl.x + _tl.w - 1, _g.y2, true);
            draw_rectangle(_tl.x + 1, _g.y1 + 1, _tl.x + _tl.w - 2, _g.y2 - 1, true);
            for (var yy = _g.y1; yy <= _g.y2; yy += 4) draw_line(_tl.x, yy, _tl.x + _tl.w - 1, yy);
        } else if (_tl.kind == "lane") {
            draw_rectangle(_g.x1, _tl.y, _g.x2, _tl.y + _tl.h - 1, true);
            draw_rectangle(_g.x1 + 1, _tl.y + 1, _g.x2 - 1, _tl.y + _tl.h - 2, true);
            for (var xx = _g.x1; xx <= _g.x2; xx += 4) draw_line(xx, _tl.y, xx, _tl.y + _tl.h - 1);
        } else if (_tl.kind == "ring") {
            // A whirlpool outline: 12 dashes turning round the centre (x, y), radius running from w down to h.
            var _span = max(1, _tl.until - _tl.from);
            var _r = lerp(_tl.w, _tl.h, (_now - _tl.from) / _span);
            for (var k = 0; k < 12; k++) {
                var _a = k * 30 + _now * 6;
                draw_rectangle(_tl.x + lengthdir_x(_r, _a) - 1, _tl.y + lengthdir_y(_r, _a) - 1,
                               _tl.x + lengthdir_x(_r, _a) + 1, _tl.y + lengthdir_y(_r, _a) + 1, false);
            }
        }
    }
}

function pp_arena_move_marker(_arena, _vx, _vy) {
    var _g = _arena.geometry;
    var _m = _arena.marker;
    _m.x += _vx * PP_MARKER_SPEED;
    _m.y += _vy * PP_MARKER_SPEED;
    var _maxx = _g.x2 - PP_MARKER_SIZE;
    var _maxy = _g.y2 - PP_MARKER_SIZE;
    _m.x = clamp(_m.x, _g.x1, _maxx);
    _m.y = clamp(_m.y, _g.y1, _maxy);

    // Four step trail, newest first, snapped for drawing.
    var _trail = [{ x: floor(_m.x), y: floor(_m.y) }];
    for (var i = 0; i < min(3, array_length(_m.trail)); i++) array_push(_trail, _m.trail[i]);
    _m.trail = _trail;
}

function pp_arena_move_hazards(_arena) {
    var _g = _arena.geometry;
    var _keep = [];
    for (var i = 0; i < array_length(_arena.hazards); i++) {
        var _hz = _arena.hazards[i];
        if (!_hz.alive) continue;

        _hz.speed = max(0, _hz.speed + _hz.accel);
        // dir and curve are already in GameMaker terms: pp_recipe_spawn converted them once (pp_angle_to_gm).
        _hz.dir += _hz.curve;
        _hz.x += lengthdir_x(_hz.speed, _hz.dir);
        _hz.y += lengthdir_y(_hz.speed, _hz.dir);
        _hz.age += 1;

        // A hazard leaves when its life runs out, or when it has been fully off the arena for 12 steps.
        var _outside = (_hz.x + _hz.size < _g.x1) || (_hz.x > _g.x2) || (_hz.y + _hz.size < _g.y1) || (_hz.y > _g.y2);
        _hz.outside_steps = _outside ? (_hz.outside_steps + 1) : 0;

        if (_hz.age >= _hz.life || _hz.outside_steps > 12) {
            _hz.alive = false;
            continue;
        }
        array_push(_keep, _hz);
    }
    _arena.hazards = _keep;
}

function pp_arena_live_hazards(_arena) {
    var _n = 0;
    for (var i = 0; i < array_length(_arena.hazards); i++) {
        if (_arena.hazards[i].alive) _n += 1;
    }
    return _n;
}

/// Two pixel inset per side, on both the hazard and the marker (spec 08 geometry).
function pp_arena_check_hit(_arena) {
    if (_arena.marker.inv > 0) return false;
    var _m = pp_arena_marker_centre(_arena);
    var _mh = PP_MARKER_SIZE * 0.5 - PP_HITBOX_INSET;
    for (var i = 0; i < array_length(_arena.hazards); i++) {
        var _hz = _arena.hazards[i];
        if (!_hz.alive) continue;
        var _p = pp_arena_hazard_pos(_hz);
        var _hc = { x: _p.x + _hz.size * 0.5, y: _p.y + _hz.size * 0.5 };
        var _hh = _hz.size * 0.5 - PP_HITBOX_INSET;
        if (abs(_hc.x - _m.x) < (_hh + _mh) && abs(_hc.y - _m.y) < (_hh + _mh)) return true;
    }
    return false;
}

/// Draw the whole phase: dim, frame, hazards, marker, warning flashes, clear text.
function pp_arena_draw(_arena) {
    var _g = _arena.geometry;

    // Card t_06ef8607: the dim is the 50 percent checker spec 13 allows, in the room's own ink role, and not a band of
    // alpha. Spec 08 line 11's "60 percent black rectangle" was drawn as draw_rectangle at alpha 0.6, which is a blended
    // ramp: it turned every pixel under it into a colour the 54 master entries do not name (a real dodge frame measured
    // 0.6702 against the capture's 0.90 floor, measured in knowledge\BATTLE-DIM-OFF-PALETTE-2026-10-26.md). Spec 13
    // line 21 allows two dithers and says "A gradient is a stack of those, never a blended ramp", and ART-BIBLE RULE 0
    // point 1 says every scene's colours come from the master palette, so the dim is now a dither: the one pixel checker
    // in spr_pp_dither, tinted to exactly the ink role, 240 quads in one draw call for the whole frame. A mask that is
    // not in the art index leaves the field undimmed rather than spending a blend.
    if (!pp_art_draw_tiled("spr_pp_dither", 0, 0, pp_role_colour("ink"), 1)) {
        show_debug_message("PP arena: spr_pp_dither is not in the art index, the field is not dimmed this phase");
    }

    // Card t_06ef8607: the four roles below are the only four every set in data\room_palettes.json carries, ink, paper,
    // dim and text. The arena used to ask for hazard, marker and marker_trail, and the deck the demo fights on
    // (deck_day) declares none of the three, so the dodge phase drew its hazards and the player's marker in
    // PP_COLOUR_MISSING magenta (build\first_fight_talk_game.log:88 to :90). A role a set does not carry is not a colour
    // the screen may spend, which is card R48's finding for the battle field, so the arena spends what every set has:
    // the marker in text, the brightest of the four and the brightest role in the master palette (luminance 0.5834, spec
    // 08's "brightest palette colour"), the hazards in dim so they read as solid blocks against the dimmed field, and
    // the trail in paper, the quietest of the four, so the marker stays the highest contrast thing on screen.
    pp_arena_draw_back(_arena);
    var _sx = pp_arena_shake_x(_arena);
    var _frame_colour = pp_role_colour("ink");
    if (_arena.warn_steps > 0 && (_arena.warn_steps div 3) mod 2 == 0) _frame_colour = pp_role_colour("text");
    if (_arena.hit_flash > 0 && (_arena.hit_flash div 2) mod 2 == 0) _frame_colour = pp_role_colour("text");

    draw_set_colour(pp_role_colour("dim"));
    draw_rectangle(_g.x1 - 2 + _sx, _g.y1 - 2, _g.x2 + 2 + _sx, _g.y2 + 2, true);
    draw_set_colour(_frame_colour);
    draw_rectangle(_g.x1 - 1 + _sx, _g.y1 - 1, _g.x2 + 1 + _sx, _g.y2 + 1, true);

    var _hazard_colour = pp_role_colour("dim");
    var _bul = pp_arena_bullet_sprite(_arena.pattern.id);
    // PHASE J 2026-12-13: an enemy that shares a pattern with others may carry its own bullet (enemy row bullet_sprite). A group that names
    // its own sprite still wins (below); otherwise the override replaces the pattern's sheet when it is in the art index.
    if (variable_struct_exists(_arena, "bullet_override") && _arena.bullet_override != "" && pp_art_has(_arena.bullet_override)) _bul = _arena.bullet_override;
    var _bul_ok = (_bul != "") && pp_art_has(_bul);
    var _bul_info = _bul_ok ? pp_art_info(_bul) : undefined;
    var _bul_w = _bul_ok ? _bul_info.frame_w : 8;
    for (var i = 0; i < array_length(_arena.hazards); i++) {
        var _hz = _arena.hazards[i];
        if (!_hz.alive) continue;
        var _p = pp_arena_hazard_pos(_hz);
        // POLISH GODLY: a group may name its own sheet; it counts only when the sheet is in the art index and as wide
        // as the hazard, so a wrong name falls back to the pattern's sheet and then to the block.
        var _use = _bul; var _use_ok = _bul_ok; var _use_info = _bul_info; var _use_w = _bul_w;
        if (variable_struct_exists(_hz, "sprite") && _hz.sprite != "" && pp_art_has(_hz.sprite)) {
            _use = _hz.sprite; _use_info = pp_art_info(_use); _use_ok = true; _use_w = _use_info.frame_w;
        }
        // Card BULLETS-AND-SOUL: the attack's own picture when the sheet exists and the hazard is as wide as the
        // sprite; otherwise the old block. Position and size are untouched, so the hit box is exactly what it was.
        if (_use_ok && _hz.size == _use_w) {
            var _bf = pp_art_frame_at(_use, _hz.age) mod 2;
            if (string_pos("_spin", _use) > 0) _bf = pp_art_frame_at(_use, _hz.age);   // spinning sheets play every frame
            // Lane PATTERNS: a 4 frame sheet holds a second pair (feather, puddle, shards) used while the hazard is
            // standing still or fluttering (wobble); a plain moving bullet uses frames 0 and 1.
            if (string_pos("_spin", _use) == 0 && _use_info.frames >= 4 && (_hz.speed <= 0 || _hz.wobble_amp > 0)) _bf += 2;
            var _bx = floor(_p.x);
            var _by = floor(_p.y);
            if (pp_arena_bullet_flip(_arena.pattern.id) && lengthdir_x(1, _hz.dir) > 0) {
                // Rats facing left are mirrored when they run right.
                pp_art_draw_flipped(_use, _bf, _bx, _by);
            } else {
                pp_art_draw_plain(_use, _bf, _bx, _by);
            }
        } else {
            draw_set_colour(_hazard_colour);
            draw_rectangle(floor(_p.x), floor(_p.y), floor(_p.x + _hz.size) - 1, floor(_p.y + _hz.size) - 1, false);
        }
    }

    // Trail first, then the marker, so the marker is always the brightest thing on screen (spec 08 goal).
    // Card BULLETS-AND-SOUL: the SOUL is the party member's sigil heart (frame 0 and 1 pulse, 2 hit flash, 3 trail
    // ghost); with no sheet in the art index the old squares are drawn.
    var _soul = pp_arena_soul_sprite(_arena);
    for (var t = array_length(_arena.marker.trail) - 1; t >= 1; t--) {
        var _tr = _arena.marker.trail[t];
        if (_soul != "") {
            pp_art_draw_plain(_soul, 3, _tr.x, _tr.y);
        } else {
            draw_set_colour(pp_role_colour("paper"));
            draw_rectangle(_tr.x, _tr.y, _tr.x + PP_MARKER_SIZE - 1, _tr.y + PP_MARKER_SIZE - 1, false);
        }
    }

    var _blink = (_arena.marker.inv > 0) && ((_arena.marker.inv div 4) mod 2 == 0);
    if (!_blink) {
        var _mx = floor(_arena.marker.x);
        var _my = floor(_arena.marker.y);
        if (_soul != "") {
            var _sf = ((_arena.phase_steps div 20) mod 2);                    // slow pulse
            if (_arena.hit_flash > 0 && (_arena.hit_flash div 2) mod 2 == 0) _sf = 2;   // hit flash, all white
            pp_art_draw_plain(_soul, _sf, _mx, _my);
        } else {
            draw_set_colour(pp_role_colour("text"));
            draw_rectangle(_mx, _my, _mx + PP_MARKER_SIZE - 1, _my + PP_MARKER_SIZE - 1, false);
        }
    }

    // The attack's name, flashed for a moment above the box in the plated font (the same call the CLEAR line uses).
    if (_arena.name_steps > 0 && (_arena.name_steps > 24 || (_arena.name_steps div 3) mod 2 == 0)) {
        pp_font_draw_plated_centre(_arena.name_text, PP_ARENA_CX + _sx, _g.y1 - 13, 1);
    }

    if (_arena.ended && _arena.cleared) {
        // Card BATTLE-FONT-WIRE: the sheet's glyphs on a plate of the room's ink, because this line sits over the
        // baked field strip and the sheet has one ink that no role colour may tint.
        pp_font_draw_plated_centre("clear", PP_ARENA_CX, _g.y2 + 12, 1);
    }

    if (PP_DEBUG) {
        pp_font_draw_wrapped(_arena.pattern.id + "  step " + string(_arena.phase_steps)
            + "  live " + string(pp_arena_live_hazards(_arena)), 8, 8, pp_font_cols(PP_FRAME_W - 16), 10, 1);
    }
}
