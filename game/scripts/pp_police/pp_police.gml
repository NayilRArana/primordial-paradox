/// pp_police: the WANTED / HEAT system (2026-12-01, wanted rules 2026-12-02). Heat 0 to 5 comes from the civilian
/// (pedestrian) kill count only (data project.json heat): heat = max(0, stars(civilian_kills) - floor(calm_steps
/// / decay_steps)). Story, boss and police kills never raise wanted, sparing a civilian never raises it, and the
/// Percy fight ending resets wanted to exactly 0 (pp_police_reset_wanted). At heat 1 or more, police roam the open
/// maps, patrol, chase on sight and start a police fight (encounter id = the police enemy id) on a fresh touch:
/// an officer already overlapping the hero when a grace period ends does not start a fight, only a new contact
/// after the grace does (the touch latch in pp_police_step). Every number is data. The pure functions
/// (pp_police_stars, pp_police_heat_of, pp_police_ai, pp_police_los, pp_police_scale) are mirrored in
/// tests test_police.py. Never runs during a scene, dialogue, menu, shop or pending battle (pp_overworld_step returns first).

#macro PP_POLICE_SHEET "police_ow_v1"

function pp_police_cfg() {
    if (variable_global_exists("pp_data") && is_struct(global.pp_data) && is_struct(global.pp_data.project)
        && variable_struct_exists(global.pp_data.project, "heat")) return global.pp_data.project.heat;
    return undefined;
}

/// Stars (0 to 5) for a kill count: the number of star_kills thresholds reached.
function pp_police_stars(_kills, _thresholds) {
    var _s = 0;
    for (var i = 0; i < array_length(_thresholds); i++) if (_kills >= _thresholds[i]) _s = i + 1;
    return _s;
}

/// Heat from kills and the steps since the last kill.
function pp_police_heat_of(_kills, _calm_steps, _thresholds, _decay_steps) {
    return max(0, pp_police_stars(_kills, _thresholds) - floor(_calm_steps / max(1, _decay_steps)));
}

/// The heat now. Tracks the civilian kill count in global.pp_heat; a new civilian kill resets the calm clock.
/// Wanted is an overworld value only: it reads the civilian kill count, never the mercy meter and never the
/// total kill count, so an in-battle mercy reading cannot move it (wanted rules 2026-12-02).
function pp_police_heat() {
    var _c = pp_police_cfg();
    if (is_undefined(_c) || !variable_global_exists("pp_ledger") || !is_struct(global.pp_ledger)) return 0;
    if (!variable_global_exists("pp_heat") || !is_struct(global.pp_heat)) global.pp_heat = { kills: -1, calm: 0 };
    return pp_police_heat_of(pp_ledger_civilian_kills(global.pp_ledger), global.pp_heat.calm, _c.star_kills, _c.decay_steps);
}

/// One overworld step of the heat clock (call once per free walk step).
function pp_police_heat_tick() {
    if (!variable_global_exists("pp_ledger") || !is_struct(global.pp_ledger)) return;
    if (!variable_global_exists("pp_heat") || !is_struct(global.pp_heat)) global.pp_heat = { kills: -1, calm: 0 };
    var _k = pp_ledger_civilian_kills(global.pp_ledger);
    if (_k != global.pp_heat.kills) {
        if (_k > global.pp_heat.kills && global.pp_heat.kills >= 0) global.pp_heat.calm = 0;
        global.pp_heat.kills = _k;
    }
    global.pp_heat.calm += 1;
}

/// WANTED RESET (2026-12-02): the Percy fight ending puts wanted at exactly 0, whether Percy was killed or
/// spared, whatever the mercy meter or the earlier kill count was. Heat is derived from the civilian kill
/// count and a calm clock, so clearing both is the whole reset; the roster is cleared and stood down so no
/// officer is left standing from before the fight. Called by pp_overworld_battle_finished on the Percy
/// kill and spare paths only, never on a defeat or an interruption of the Percy fight.
function pp_police_reset_wanted(_world) {
    if (variable_global_exists("pp_ledger") && is_struct(global.pp_ledger)) pp_ledger_reset_civilian_kills(global.pp_ledger);
    if (!variable_global_exists("pp_heat") || !is_struct(global.pp_heat)) {
        global.pp_heat = { kills: 0, calm: 0 };
    } else {
        global.pp_heat.kills = 0;
        global.pp_heat.calm = 0;
    }
    var _c = pp_police_cfg();
    _world.police = [];
    _world.police_engaged = -1;
    _world.police_cool = is_undefined(_c) ? 900 : _c.respawn_steps;
    _world.police_grace = is_undefined(_c) ? 180 : _c.touch_grace_steps;
    _world.police_heat = 0;
    if (variable_struct_exists(_world, "map") && is_struct(_world.map)) _world.police_map = _world.map.id;
    show_debug_message("PP: wanted reset to 0 on the Percy fight ending");
}

/// The chase state machine. state "patrol" or "chase"; returns { state, lost }. Sight starts a chase; losing sight for
/// lose_steps ends it; an inactive world (scene, menu) always drops back to patrol.
function pp_police_ai(_state, _lost, _seen, _active, _lose_steps) {
    if (!_active) return { state: "patrol", lost: 0 };
    if (_state == "patrol") return _seen ? { state: "chase", lost: 0 } : { state: "patrol", lost: 0 };
    if (_seen) return { state: "chase", lost: 0 };
    if (_lost + 1 >= _lose_steps) return { state: "patrol", lost: 0 };
    return { state: "chase", lost: _lost + 1 };
}

/// Line of sight between two tiles, stepping the straight line and asking pp_map_walkable for each tile.
function pp_police_los(_map, _ax, _ay, _bx, _by) {
    var _n = max(abs(_bx - _ax), abs(_by - _ay));
    for (var i = 1; i < _n; i++) {
        var _tx = round(_ax + (_bx - _ax) * i / _n);
        var _ty = round(_ay + (_by - _ay) * i / _n);
        if (!pp_map_walkable(_map, _tx, _ty)) return false;
    }
    return true;
}

/// The type row for a slot: slot 0 is the current heat's type, slot 1 one heat lower, down to tier 1; the Detective
/// takes the last slot at max heat until his done flag is set. Returns the type struct { id, tier, look, chase }.
function pp_police_type_for(_heat, _slot, _total) {
    var _c = pp_police_cfg();
    if (is_undefined(_c)) return undefined;
    // G7 2026-12-17: the armoured van boss takes the first slot at heat 5 until his done flag is set
    // (data project.json heat.van_boss); the rest of the roster then follows the old chain.
    if (variable_struct_exists(_c, "van_boss") && _heat >= _c.van_boss.heat && _slot == 0
        && !pp_ledger_flag(global.pp_ledger, _c.van_boss.done_flag)) {
        return { id: _c.van_boss.id, tier: _c.van_boss.heat, look: _c.van_boss.look, chase: _c.van_boss.chase };
    }
    var _d = _c.detective;
    if (!is_undefined(_d) && _heat >= _d.heat && _slot == _total - 1 && _total >= 3 && !pp_ledger_flag(global.pp_ledger, _d.done_flag)) {
        return { id: _d.id, tier: _d.heat, look: _d.look, chase: _d.chase };
    }
    var _army = pp_police_army_type(_c, _heat, _slot);
    if (!is_undefined(_army)) return _army;
    var _tier = clamp(_heat - _slot, 1, array_length(_c.types));
    return _c.types[_tier - 1];
}

/// ARMY TIER 2026-12-13: at heat 4 and 5 the first slots come from heat.army.slots[heat] (Soldier Squad, Armoured Car, Tank, Sniper).
/// Returns the type struct or undefined when the heat has no army slot for this index.
function pp_police_army_type(_c, _heat, _slot) {
    if (!variable_struct_exists(_c, "army")) return undefined;
    var _key = string(_heat);
    if (!variable_struct_exists(_c.army.slots, _key)) return undefined;
    var _list = variable_struct_get(_c.army.slots, _key);
    if (_slot < 0 || _slot >= array_length(_list)) return undefined;
    for (var i = 0; i < array_length(_c.army.types); i++) if (_c.army.types[i].id == _list[_slot]) return _c.army.types[i];
    return undefined;
}

/// The heat scaled enemy: a copy with more hp, a higher attack, a faster base and a higher band, never a weaker one.
/// extra = heat - tier (0 or more). Non police enemies and heat 0 come back untouched.
function pp_police_scale(_enemy) {
    var _c = pp_police_cfg();
    if (is_undefined(_c) || !is_struct(_enemy) || string_pos("police_", string(_enemy.id)) != 1) return _enemy;
    var _heat = pp_police_heat();
    var _tier = 1;
    for (var i = 0; i < array_length(_c.types); i++) if (_c.types[i].id == _enemy.id) _tier = _c.types[i].tier;
    if (_enemy.id == _c.detective.id) _tier = _c.detective.heat;
    if (variable_struct_exists(_c, "army")) for (var j = 0; j < array_length(_c.army.types); j++) if (_c.army.types[j].id == _enemy.id) _tier = _c.army.types[j].tier;
    var _extra = max(0, _heat - _tier);
    if (_extra <= 0) return _enemy;
    var _e = variable_clone(_enemy);
    _e.max_hp = ceil(_enemy.max_hp * (1 + _c.scale.hp_per_extra * _extra));
    _e.attack = { min: _enemy.attack.min + _c.scale.attack_per_extra * _extra, max: _enemy.attack.max + _c.scale.attack_per_extra * _extra };
    _e.heat_band = min(2, _extra);
    _e.heat_speed = min(1.3, 1 + _c.scale.speed_per_extra * _extra);
    return _e;
}

/// Folds the heat band and speed of a scaled police enemy into the mercy intensity {band, speed_mult, fx_power}.
function pp_police_intensity(_enemy, _out) {
    if (!variable_struct_exists(_enemy, "heat_band")) return _out;
    return { band: max(_out.band, _enemy.heat_band), speed_mult: min(1.3, max(_out.speed_mult, _enemy.heat_speed)), fx_power: max(_out.fx_power, 1 + _enemy.heat_band) };
}

function pp_police_open_map(_world) {
    var _c = pp_police_cfg();
    if (is_undefined(_c)) return false;
    for (var i = 0; i < array_length(_c.maps); i++) if (_c.maps[i] == _world.map.id) return true;
    return false;
}

function pp_police_walkable_px(_world, _px, _py) {
    return !pp_world_blocked(_world, _px, _py);
}

/// Plan and place the roster for the current heat on this map: count_by_heat officers, far from the hero.
function pp_police_spawn(_world, _heat) {
    var _c = pp_police_cfg();
    _world.police = [];
    _world.police_heat = _heat;
    if (_heat <= 0) return;
    var _total = _c.count_by_heat[min(_heat, array_length(_c.count_by_heat) - 1)];
    var _rng = pp_rng_new(20261201 + _heat * 131 + string_length(string(_world.map.id)));
    var _w = _world.map.w;
    var _h = _world.map.h;
    var _placed = 0;
    var _tries = 0;
    while (_placed < _total && _tries < 400) {
        _tries += 1;
        var _tx = pp_rng_int(_rng, 1, _w - 2);
        var _ty = pp_rng_int(_rng, 1, _h - 2);
        if (!pp_map_walkable(_world.map, _tx, _ty)) continue;
        if (max(abs(_tx - _world.hero.tx), abs(_ty - _world.hero.ty)) < _c.spawn_min_tiles) continue;
        if (!pp_police_walkable_px(_world, _tx * PP_TILE, _ty * PP_TILE)) continue;
        var _t = pp_police_type_for(_heat, _placed, _total);
        if (is_undefined(_t)) continue;
        array_push(_world.police, { type: _t, px: _tx * PP_TILE, py: _ty * PP_TILE, hx: _tx, hy: _ty, goal_x: _tx * PP_TILE, goal_y: _ty * PP_TILE,
                                    state: "patrol", lost: 0, wait: 0, bob: 0, touch: false });
        _placed += 1;
    }
    var _ids = "";
    for (var k = 0; k < array_length(_world.police); k++) _ids += (k > 0 ? "," : "") + string(_world.police[k].type.id);
    show_debug_message("PP: police spawn heat " + string(_heat) + " on " + string(_world.map.id) + " roster " + string(array_length(_world.police)) + " " + _ids);
}

/// LIFECYCLE 2026-12-01: the Detective Inspector is a one time boss. Once his done flag is set (his fight ended in a kill or a
/// spare) no inspector may stay on the roster, whatever spawned him. Returns how many were removed.
function pp_police_purge_done(_world) {
    var _c = pp_police_cfg();
    if (is_undefined(_c) || !variable_struct_exists(_world, "police")) return 0;
    if (!pp_ledger_flag(global.pp_ledger, _c.detective.done_flag)) return 0;
    var _n = 0;
    for (var i = array_length(_world.police) - 1; i >= 0; i--) {
        if (_world.police[i].type.id == _c.detective.id) { array_delete(_world.police, i, 1); _n += 1; }
    }
    return _n;
}

/// Move one officer toward a pixel goal at speed px/step, one axis at a time, sliding on walls.
function pp_police_move(_world, _o, _gx, _gy, _speed) {
    var _dx = _gx - _o.px;
    var _dy = _gy - _o.py;
    var _d = max(abs(_dx), abs(_dy), 0.001);
    var _vx = clamp(_dx, -_speed, _speed) * (abs(_dx) / _d);
    var _vy = clamp(_dy, -_speed, _speed) * (abs(_dy) / _d);
    if (pp_police_walkable_px(_world, _o.px + _vx, _o.py)) _o.px += _vx;
    if (pp_police_walkable_px(_world, _o.px, _o.py + _vy)) _o.py += _vy;
}

/// PHASE H 2026-12-13 (Nayil: a policeman trails behind me and contact sometimes does nothing). Root cause: chase speeds are
/// 0.7 to 0.95 of the hero's walk (data heat note: never above 1.0), so a walking hero is never caught and the officer simply
/// trails; and the fight needed a strict feet box overlap on a fresh contact, so an officer who did overlap during a grace
/// stayed latched as touching for as long as the boxes stayed together and could never start the fight. These pure
/// functions (mirrored in tests/test_police_contact.py) replace the strict test.
#macro PP_POLICE_REACH_PX 16
#macro PP_POLICE_NEAR_PX 32
#macro PP_POLICE_NEAR_STEPS 45
#macro PP_POLICE_LATCH_STEPS 45
#macro PP_POLICE_STALE_MS 250

/// Contact: the officer is within about one tile of the hero (the larger of the two pixel offsets), or within two tiles
/// for PP_POLICE_NEAR_STEPS steps, the short grace a trailing officer needs to close in.
function pp_police_contact(_dx, _dy, _near_steps) {
    var _d = max(abs(_dx), abs(_dy));
    if (_d <= PP_POLICE_REACH_PX) return true;
    return _d <= PP_POLICE_NEAR_PX && _near_steps >= PP_POLICE_NEAR_STEPS;
}

/// Chase speed factor: the data factor, lifted to the hero's own speed (1.0, never above) once the officer is within three tiles.
function pp_police_chase_factor(_base, _dist_px) {
    return (_dist_px <= PP_TILE * 3) ? max(_base, 1.0) : _base;
}

/// True when a contact starts the fight: a fresh contact as before, or a latched one that has lasted PP_POLICE_LATCH_STEPS steps
/// while the hero keeps walking (the trailing officer), never in the grace and never with a battle already requested.
function pp_police_fires(_contact, _was_touch, _touch_age, _hero_moving, _grace, _requested) {
    if (!_contact || _grace || _requested) return false;
    if (!_was_touch) return true;
    return _hero_moving && _touch_age >= PP_POLICE_LATCH_STEPS;
}

/// A step gap longer than PP_POLICE_STALE_MS means the overworld did not run (a scene, a menu, a battle, a load): every
/// chase then ends, so a chase left over from before never resumes as a sprite trailing the hero.
function pp_police_stale(_last_ms, _now_ms) {
    return _last_ms >= 0 && (_now_ms - _last_ms) > PP_POLICE_STALE_MS;
}

/// One step of all police. Returns true when a touch started a police fight (the caller then ends its step).
function pp_police_step(_world) {
    var _c = pp_police_cfg();
    if (is_undefined(_c)) return false;
    pp_police_heat_tick();
    if (!pp_police_open_map(_world)) { _world.police = []; return false; }
    // 2026-12-12 (Nayil): no officer exists (no spawn, draw, collision or touch fight) until Percy is out of the story.
    if (!pp_world_percy_gone()) { _world.police = []; return false; }
    var _heat = pp_police_heat();
    if (!variable_struct_exists(_world, "police") || !variable_struct_exists(_world, "police_map") || _world.police_map != _world.map.id
        || (variable_struct_exists(_world, "police_heat") && _world.police_heat != _heat)) {
        _world.police_map = _world.map.id;
        _world.police_cool = _c.respawn_steps;
        pp_police_spawn(_world, _heat);
        // LIFECYCLE: a roster built now (new world after a load, a game over CONTINUE, a map change, a heat change) may not touch the
        // hero for entry_grace_steps. The measured repro: CONTINUE put the hero 4 tiles from a fresh Inspector, who started the fight again.
        _world.police_grace = max(variable_struct_exists(_world, "police_grace") ? _world.police_grace : 0, variable_struct_exists(_c, "entry_grace_steps") ? _c.entry_grace_steps : 300);
    }
    // PHASE H: heat at zero ends everything now: no officer stays on the map and none chases.
    if (_heat <= 0) {
        if (array_length(_world.police) > 0) _world.police = [];
        return false;
    }
    // PHASE H: the overworld did not run for a while (scene, menu, battle, load): stand every chase down.
    var _now = current_time;
    var _last = variable_struct_exists(_world, "police_last_ms") ? _world.police_last_ms : -1;
    _world.police_last_ms = _now;
    if (pp_police_stale(_last, _now)) {
        for (var s = 0; s < array_length(_world.police); s++) { _world.police[s].state = "patrol"; _world.police[s].lost = 0; _world.police[s].near = 0; }
        _world.police_grace = max(variable_struct_exists(_world, "police_grace") ? _world.police_grace : 0, 30);
    }
    pp_police_purge_done(_world);
    // LIFECYCLE: the Inspector's done flag has to survive a game over CONTINUE, which reloads the last SAVE, not the live ledger.
    // So once the flag is set the run is saved (silently) as soon as the overworld is settled; a refused write retries next step.
    if (pp_ledger_flag(global.pp_ledger, _c.detective.done_flag) && !(variable_struct_exists(_world, "police_saved") && _world.police_saved)
        && !pp_scene_running(_world.scene) && pp_save_write("inspector done", true)) {
        _world.police_saved = true;
        show_debug_message("PP: police inspector done, run saved");
    }
    if (_world.police_cool > 0) _world.police_cool -= 1;
    // LIFECYCLE: a cleared roster comes back as a fresh wave once the respawn cooldown (set when the last fight ended) runs out.
    if (array_length(_world.police) == 0 && _world.police_cool <= 0) {
        _world.police_cool = _c.respawn_steps;
        pp_police_spawn(_world, _heat);
        pp_police_purge_done(_world);
        // A fresh wave after a fight may not touch the hero for the entry grace either: the first contact after
        // the wave arrives must be a new contact after the grace, never a leftover overlap.
        _world.police_grace = max(_world.police_grace, variable_struct_exists(_c, "entry_grace_steps") ? _c.entry_grace_steps : 300);
    }
    var _grace = (variable_struct_exists(_world, "police_grace") && _world.police_grace > 0);
    if (_grace) _world.police_grace -= 1;
    var _hero = _world.hero;
    var _hb = pp_world_feet_box(_hero.px, _hero.py);
    var _speed = PP_WALK_STEP_PX;
    var _hero_moving = (!variable_struct_exists(_world, "police_hpx") || _world.police_hpx != _hero.px || _world.police_hpy != _hero.py);
    _world.police_hpx = _hero.px;
    _world.police_hpy = _hero.py;
    for (var i = 0; i < array_length(_world.police); i++) {
        var _o = _world.police[i];
        var _tx = floor((_o.px + PP_TILE * 0.5) / PP_TILE);
        var _ty = floor((_o.py + PP_TILE * 0.5) / PP_TILE);
        var _dist = max(abs(_tx - _hero.tx), abs(_ty - _hero.ty));
        var _seen = (_dist <= _c.sight_tiles[min(_heat, array_length(_c.sight_tiles) - 1)]) && pp_police_los(_world.map, _tx, _ty, _hero.tx, _hero.ty);
        var _next = pp_police_ai(_o.state, _o.lost, _seen, true, _c.lose_steps);
        _o.state = _next.state;
        _o.lost = _next.lost;
        _o.bob = (_o.bob + 1) mod 16;
        if (_o.state == "chase") {
            // R16 (2026-12-04): the officer may step onto the hero's feet box on the very step a touch
            // starts a fight. The old revert stopped him at the box edge, so only a hero who walked into
            // the officer ever started a fight. Now the touch check below runs on the same step and the
            // fight starts at once, whichever side moved. The revert stays only while a fight may not
            // start this step (grace, or a battle already requested), so nobody stands inside the sprite.
            var _cx = _o.px, _cy = _o.py;
            pp_police_move(_world, _o, _hero.px, _hero.py, _speed * pp_police_chase_factor(_o.type.chase, max(abs(_o.px - _hero.px), abs(_o.py - _hero.py))));
            if (pp_world_boxes_overlap(pp_world_feet_box(_hero.px, _hero.py), pp_world_feet_box(_o.px, _o.py))) {
                if (_grace || _world.battle_request != "") { _o.px = _cx; _o.py = _cy; }
            }
        } else if (_o.wait > 0) {
            _o.wait -= 1;
        } else {
            if (abs(_o.goal_x - _o.px) < 1 && abs(_o.goal_y - _o.py) < 1) {
                var _r = _c.patrol_radius_tiles;
                var _gx = _o.hx + irandom_range(-_r, _r);
                var _gy = _o.hy + irandom_range(-_r, _r);
                if (pp_map_walkable(_world.map, _gx, _gy)) { _o.goal_x = _gx * PP_TILE; _o.goal_y = _gy * PP_TILE; }
                _o.wait = 40;
            } else {
                var _bx = _o.px;
                var _by = _o.py;
                pp_police_move(_world, _o, _o.goal_x, _o.goal_y, _c.patrol_speed);
                if (_bx == _o.px && _by == _o.py) { _o.goal_x = _o.px; _o.goal_y = _o.py; }
            }
        }
        var _ob = pp_world_feet_box(_o.px, _o.py);
        // CONTACT EDGE (2026-12-02): a fight starts only on a fresh contact, an officer who was not touching the
        // hero last step and is now, after the grace, the trigger lock and the battle hold. An officer who walked
        // onto the hero during the grace, or was left overlapping by the fight that just ended, or was spawned
        // near the hero on a CONTINUE, stays latched as touching and cannot start a fight until the boxes come
        // apart and a real new contact happens. That is the double police fight fix: a level test fired the
        // moment the grace ran out while the player never moved.
        // R2 (R18): the old gate also waited on trigger_lock and battle_hold (45 + 20 steps), which is the "takes a
        // bit of a sec" delay. Police already has its own grace, so those two locks no longer hold a police touch up.
        // PHASE H: contact is within about one tile (pp_police_contact), not a strict box overlap; a trailing officer within two
        // tiles for 45 steps counts too, and a latch no longer holds a fight back forever while the hero keeps walking.
        var _ddx = _o.px - _hero.px;
        var _ddy = _o.py - _hero.py;
        var _near = variable_struct_exists(_o, "near") ? _o.near : 0;
        _near = (_o.state == "chase" && max(abs(_ddx), abs(_ddy)) <= PP_POLICE_NEAR_PX) ? _near + 1 : 0;
        _o.near = _near;
        var _overlap = pp_police_contact(_ddx, _ddy, _near);
        var _was_touch = variable_struct_exists(_o, "touch") ? _o.touch : false;
        var _age = variable_struct_exists(_o, "touch_age") ? _o.touch_age : 0;
        if (pp_police_fires(_overlap, _was_touch, _age, _hero_moving, _grace, _world.battle_request != "")) {
            _world.police_engaged = i;
            pp_overworld_start_encounter(_world, _o.type.id);
            return true;
        }
        _o.touch_age = (_overlap && _was_touch) ? _age + 1 : 0;
        _o.touch = _overlap;
    }
    return false;
}

/// A battle is over. Any battle (police, pedestrian, side fight) gives the roster a stand down window, so the officers that
/// chased the hero through it cannot touch him on the first step back. A police fight also removes the officer that fought
/// (by the index the touch stored, else the nearest officer of that type), and the Inspector's fight, once its done flag is set
/// by a kill or a spare, removes every inspector. The cleared roster waits police_cool steps before a new wave.
function pp_police_battle_finished(_world, _encounter_id, _outcome) {
    var _c = pp_police_cfg();
    _world.police_grace = is_undefined(_c) ? 180 : _c.touch_grace_steps;
    if (!variable_struct_exists(_world, "police")) return;
    var _removed = 0;
    if (string_pos("police_", string(_encounter_id)) == 1) {
        var _idx = -1;
        if (variable_struct_exists(_world, "police_engaged") && _world.police_engaged >= 0 && _world.police_engaged < array_length(_world.police)
            && _world.police[_world.police_engaged].type.id == _encounter_id) {
            _idx = _world.police_engaged;
        } else {
            var _best = 1000000;
            for (var i = 0; i < array_length(_world.police); i++) {
                if (_world.police[i].type.id != _encounter_id) continue;
                var _d = abs(_world.police[i].px - _world.hero.px) + abs(_world.police[i].py - _world.hero.py);
                if (_d < _best) { _best = _d; _idx = i; }
            }
        }
        if (_idx >= 0) { array_delete(_world.police, _idx, 1); _removed += 1; }
        if (!is_undefined(_c) && _encounter_id == _c.detective.id) _removed += pp_police_purge_done(_world);
        if (!is_undefined(_c)) _world.police_cool = _c.respawn_steps;
    }
    _world.police_engaged = -1;
    var _hero_box = pp_world_feet_box(_world.hero.px, _world.hero.py);
    for (var i = 0; i < array_length(_world.police); i++) {
        _world.police[i].state = "patrol";
        _world.police[i].lost = 0;
        // R2 (R20): every officer goes home. A chase ends with the officer standing on the hero's tile; leaving him
        // there made him follow the hero stuck behind the sprite when an NPC was near. Home is the spawn tile hx, hy.
        _world.police[i].px = _world.police[i].hx * PP_TILE;
        _world.police[i].py = _world.police[i].hy * PP_TILE;
        _world.police[i].goal_x = _world.police[i].px;
        _world.police[i].goal_y = _world.police[i].py;
        // Latch any officer left overlapping the hero as already touching, so the grace expiring cannot start
        // a second fight: he needs a real separation and a real new contact first (contact edge, pp_police_step).
        _world.police[i].touch = pp_world_boxes_overlap(_hero_box, pp_world_feet_box(_world.police[i].px, _world.police[i].py));
    }
    show_debug_message("PP: police battle over " + string(_encounter_id) + " " + string(_outcome) + " removed " + string(_removed)
        + " roster " + string(array_length(_world.police)) + " grace " + string(_world.police_grace));
}

function pp_police_draw(_world, _ox, _oy) {
    if (!variable_struct_exists(_world, "police") || pp_police_heat() <= 0 || !pp_world_percy_gone()) return;
    for (var i = 0; i < array_length(_world.police); i++) {
        var _o = _world.police[i];
        var _sx = floor(_o.px) - floor(_world.cam_x) + _ox;
        var _sy = floor(_o.py) - floor(_world.cam_y) + _oy - ((_o.state == "chase" && _o.bob < 8) ? 1 : 0);
        if (!pp_art_draw(PP_POLICE_SHEET, _o.type.look, _sx, _sy, PP_UNTINTED, 1)) {
            draw_set_colour(pp_role_colour("hazard"));
            draw_rectangle(_sx + 4, _sy + 3, _sx + 11, _sy + 15, false);
        }
        if (_o.state == "chase") pp_font_draw("!", _sx + 6, _sy - 8, 1);
    }
}

/// The heat and mercy rows: HEAT with five cells, then MERCY with the last fight's number. R2 (R06): both draw
/// always, heat 0 included (empty cells), so the player can see both meters on the map and not only mid fight.
/// Mercy is the last fight's number carried on global.pp.last_battle, "-" before any fight.
function pp_police_hud_draw(_world) {
    var _heat = pp_police_heat();
    var _y = PP_STORM_HUD_Y;
    var _right = PP_FRAME_W - 8;
    var _x = _right - 5 * 6;
    pp_font_draw("HEAT", _x - 4 - pp_font_width("HEAT"), _y, 1);
    for (var c = 0; c < 5; c++) {
        draw_set_colour(pp_role_colour((c < _heat) ? "text" : "dim"));
        draw_rectangle(_x + c * 6, _y, _x + c * 6 + 4, _y + 4, false);
        // G7: a filled cell also draws a star, so the wanted level reads as stars, GTA style.
        if (c < _heat) pp_font_draw("*", _x + c * 6 - 1, _y - 1, 1);
    }
    var _mercy = "-";
    if (variable_global_exists("pp") && is_struct(global.pp) && variable_struct_exists(global.pp, "last_battle")
        && is_struct(global.pp.last_battle) && variable_struct_exists(global.pp.last_battle, "mercy")) {
        _mercy = string(global.pp.last_battle.mercy);
    }
    var _mt = "MERCY " + _mercy;
    pp_font_draw(pp_text_fit(_mt, 20), _right - pp_font_width(_mt), _y + 8, 1);
}
