/// pp_postcredits: TEAM G7 post credits systems (2026-12-17). Small data driven helpers on top of the
/// existing systems: data/postcredits.json (NPC roster, wanted fine table, Master Bolt mission),
/// data/project.json heat (wanted stars 0 to 5, decay, police roster), the actor fight ask for human
/// NPCs, and data/status_effects.json g7_* rows for Ye Olde Curiosities. Nothing here touches ACT or
/// mercy code (G2A), act data (G2B), free type (G3), menus (G1) or kill route rewards (G6).
/// Integrator hooks already wired: pp_flow_credits_start sets the postcredits flag before the pre
/// credits save; pp_overworld_actor_new hides postcredits actors until then (and pc_percy_after
/// whenever percy_dead or percy_recruited, the G6 flag); pp_overworld_battle_finished calls
/// pp_postcredits_battle_finished after every fight; pp_overworld_step calls pp_postcredits_step
/// beside pp_police_step; pp_shop_step routes the pay_wanted_fine service row here and pp_shop_sell
/// multiplies by pp_postcredits_money_mult. One hook is deliberately NOT wired because it sits in
/// G2A territory: when the battle director applies a g7 status it should also call
/// pp_postcredits_apply(status_id) so the step timed overworld fields (reversed controls, palette
/// swap, teleport on expire, lucky money, rhyming ACT answers) run outside battle. See
/// knowledge/talk-2026-12-17/MANIFEST-g7.md. The pure logic here (fine cost, mission counts,
/// effect expiry) is mirrored in tests/test_postcredits_g7.py.

#macro PP_POSTCREDITS_FLAG "postcredits"

/// The postcredits data row, or undefined when the datafile is not registered yet.
function pp_postcredits_cfg() {
    if (variable_global_exists("pp_data") && is_struct(global.pp_data)
        && variable_struct_exists(global.pp_data, "postcredits") && is_struct(global.pp_data.postcredits)) {
        return global.pp_data.postcredits;
    }
    return undefined;
}

/// True once the credits have started (pp_flow_credits_start latches the flag before its save write,
/// so a Continue after the credits is post credits at once).
function pp_postcredits_active() {
    if (!variable_global_exists("pp_ledger") || !is_struct(global.pp_ledger)) return false;
    return pp_ledger_flag(global.pp_ledger, PP_POSTCREDITS_FLAG);
}

/// Latch the post credits flag. Called by pp_flow_credits_start before pp_save_write.
function pp_postcredits_begin() {
    if (variable_global_exists("pp_ledger") && is_struct(global.pp_ledger)) {
        pp_ledger_set_flag(global.pp_ledger, PP_POSTCREDITS_FLAG, true);
    }
    show_debug_message("PP: postcredits on");
}

/// True when a map actor row must not be placed. Only rows tagged postcredits true are gated here;
/// every other row keeps the old placement rules exactly.
function pp_postcredits_actor_hidden(_row) {
    if (!is_struct(_row) || !variable_struct_exists(_row, "postcredits") || !_row.postcredits) return false;
    if (!pp_postcredits_active()) return true;
    // G6 flag: a lost Percy never appears. pc_percy_after is also hidden while he walks with the
    // party (percy_recruited), and its map row condition !percy_dead says the same thing in data.
    if (string(_row.id) == "pc_percy_after"
        && (pp_ledger_flag(global.pp_ledger, "percy_dead") || pp_ledger_flag(global.pp_ledger, "percy_lost")
            || pp_ledger_flag(global.pp_ledger, "percy_recruited"))) {
        return true;
    }
    return false;
}

/// The fine for a wanted level, gold. Table from data/postcredits.json wanted.fine_gold_by_star,
/// index clamped 0 to 5. The literals are the fallback when the datafile is not registered yet.
function pp_postcredits_fine_cost(_stars) {
    var _table = [0, 15, 30, 60, 120, 250];
    var _c = pp_postcredits_cfg();
    if (!is_undefined(_c) && variable_struct_exists(_c, "wanted")
        && variable_struct_exists(_c.wanted, "fine_gold_by_star")) {
        _table = _c.wanted.fine_gold_by_star;
    }
    return _table[clamp(floor(_stars), 0, array_length(_table) - 1)];
}

/// Pay the current wanted fine at a shop. Returns "ok", "poor" or "none" (no wanted level).
/// On ok the gold leaves the ledger and wanted resets to exactly 0 through the existing
/// pp_police_reset_wanted (civilian kill bits cleared, calm clock cleared, roster stood down).
function pp_postcredits_pay_fine(_world) {
    var _stars = pp_police_heat();
    if (_stars <= 0) return "none";
    var _cost = pp_postcredits_fine_cost(_stars);
    if (pp_ledger_gold(global.pp_ledger) < _cost) return "poor";
    pp_ledger_add_gold(global.pp_ledger, -_cost);
    pp_ledger_set_flag(global.pp_ledger, "wanted_fine_paid", true);
    pp_police_reset_wanted(_world);
    show_debug_message("PP: wanted fine paid " + string(_cost) + " gold at " + string(_stars) + " stars, wanted 0");
    return "ok";
}

/// Death resets wanted (a lost fight goes through the game over CONTINUE from the last save, which
/// also drops the kill bits; this latch makes the reset hold in the live run too).
function pp_postcredits_on_death(_world) {
    if (!pp_postcredits_active()) return;
    pp_police_reset_wanted(_world);
    show_debug_message("PP: wanted reset on death");
}

/// The Master Bolt mission count: { have, total, remaining } over the tier monster encounters,
/// counting KILLED only (kill_<id> flags), never dealt or spared credit. This is the counter the
/// menu shows; pp_postcredits_master_bolt_label formats it for team G1.
function pp_postcredits_master_bolt_counts() {
    var _have = 0;
    var _total = 0;
    var _remaining = [];
    if (variable_global_exists("pp_ledger") && is_struct(global.pp_ledger)
        && variable_global_exists("pp_data") && is_struct(global.pp_data)
        && variable_struct_exists(global.pp_data, "encounters")) {
        var _list = global.pp_data.encounters.encounters;
        for (var i = 0; i < array_length(_list); i++) {
            if (!pp_encounter_is_monster(_list[i])) continue;
            _total += 1;
            if (pp_ledger_flag(global.pp_ledger, pp_encounter_kill_flag(_list[i].id))) {
                _have += 1;
            } else {
                array_push(_remaining, string(_list[i].id));
            }
        }
    }
    return { have: _have, total: _total, remaining: _remaining };
}

/// Menu text for the mission, for example "MASTER BOLT 2/4". The pause menu is G1 territory;
/// this is the string it draws when it chooses to.
function pp_postcredits_master_bolt_label() {
    var _c = pp_postcredits_master_bolt_counts();
    if (_c.total <= 0) return "";
    return "MASTER BOLT " + string(_c.have) + "/" + string(_c.total);
}

/// After a finished fight: a defeat resets wanted, and killing the last monster post credits
/// grants the remade Master Bolt once and opens its short scene dialogue. Idempotent through the
/// own flag, the same latch shape as pp_storm_bolt_latch. Returns true only on the grant step.
function pp_postcredits_battle_finished(_world, _encounter_id, _outcome) {
    if (string(_outcome) == "lose" || string(_outcome) == "defeat" || string(_outcome) == "down") {
        pp_postcredits_on_death(_world);
        return false;
    }
    if (string(_outcome) != "kill" || !pp_postcredits_active()) return false;
    if (pp_ledger_flag(global.pp_ledger, "own_master_bolt_remade")) return false;
    var _c = pp_postcredits_master_bolt_counts();
    if (_c.total <= 0 || _c.have < _c.total) return false;
    pp_ledger_set_flag(global.pp_ledger, "own_master_bolt_remade", true);
    pp_ledger_set_flag(global.pp_ledger, "master_bolt_mission_done", true);
    if (is_struct(_world)) _world.dialogue = pp_dialogue_open("pc_master_bolt_scene");
    show_debug_message("PP: Master Bolt Remade granted, every monster killed post credits");
    return true;
}

// ---------------------------------------------------------------------------------------------------
// Ye Olde Curiosities effects. Battle fields on the g7_* status rows (arena speed, enemy attack,
// command swap) apply through the existing status system. The step timed overworld effects live
// here: a small list on global.pp_postcredits_effects, each { id, steps_left }.

function pp_postcredits_effects() {
    if (!variable_global_exists("pp_postcredits_effects") || !is_array(global.pp_postcredits_effects)) {
        global.pp_postcredits_effects = [];
    }
    return global.pp_postcredits_effects;
}

/// Start (or refresh) a step timed effect from its status row. No row, no effect.
function pp_postcredits_apply(_effect_id) {
    if (!variable_global_exists("pp_data") || !is_struct(global.pp_data)) return false;
    var _row = undefined;
    if (variable_struct_exists(global.pp_data, "status_by_id")
        && variable_struct_exists(global.pp_data.status_by_id, string(_effect_id))) {
        _row = global.pp_data.status_by_id[$ string(_effect_id)];
    }
    if (is_undefined(_row)) return false;
    var _steps = variable_struct_exists(_row, "duration_steps") ? _row.duration_steps : 0;
    if (_steps <= 0) return true;
    var _list = pp_postcredits_effects();
    for (var i = 0; i < array_length(_list); i++) {
        if (string(_list[i].id) == string(_effect_id)) {
            _list[i].steps_left = _steps;
            return true;
        }
    }
    array_push(_list, { id: string(_effect_id), steps_left: _steps });
    return true;
}

function pp_postcredits_effect_active(_field) {
    var _list = pp_postcredits_effects();
    for (var i = 0; i < array_length(_list); i++) {
        if (variable_global_exists("pp_data") && variable_struct_exists(global.pp_data, "status_by_id")
            && variable_struct_exists(global.pp_data.status_by_id, string(_list[i].id))) {
            var _row = global.pp_data.status_by_id[$ string(_list[i].id)];
            if (variable_struct_exists(_row, _field) && _row[$ _field]) return true;
        }
    }
    return false;
}

/// Reversed controls while g7_backwards runs. Read by the input hook (integrator, MANIFEST-g7).
function pp_postcredits_reversed() {
    return pp_postcredits_effect_active("reverse_controls_steps");
}

/// Palette swap while g7_palette runs. Read by pp_look (integrator, MANIFEST-g7).
function pp_postcredits_palette() {
    return pp_postcredits_effect_active("palette_swap");
}

/// Rhyming ACT answers while g7_rhyming runs. Read by ACT text (G2A, integrator, MANIFEST-g7).
function pp_postcredits_rhyming() {
    return pp_postcredits_effect_active("rhyme_act_only");
}

/// Money multiplier from g7_lucky (200 percent in data means double). 1.0 when not lucky.
function pp_postcredits_money_mult() {
    var _list = pp_postcredits_effects();
    var _m = 1.0;
    for (var i = 0; i < array_length(_list); i++) {
        if (variable_global_exists("pp_data") && variable_struct_exists(global.pp_data, "status_by_id")
            && variable_struct_exists(global.pp_data.status_by_id, string(_list[i].id))) {
            var _row = global.pp_data.status_by_id[$ string(_list[i].id)];
            if (variable_struct_exists(_row, "money_multiplier_percent")) {
                _m = max(_m, _row.money_multiplier_percent / 100);
            }
        }
    }
    return _m;
}

/// One overworld step of the step timed effects. On expiry a teleport effect blinks the hero to a
/// seeded walkable tile on the same map. Called by pp_overworld_step beside pp_police_step.
function pp_postcredits_step(_world) {
    var _list = pp_postcredits_effects();
    if (array_length(_list) <= 0) return;
    for (var i = array_length(_list) - 1; i >= 0; i--) {
        _list[i].steps_left -= 1;
        if (_list[i].steps_left > 0) continue;
        var _id = string(_list[i].id);
        array_delete(_list, i, 1);
        if (variable_global_exists("pp_data") && variable_struct_exists(global.pp_data, "status_by_id")
            && variable_struct_exists(global.pp_data.status_by_id, _id)) {
            var _row = global.pp_data.status_by_id[$ _id];
            if (variable_struct_exists(_row, "teleport_on_expire") && _row.teleport_on_expire) {
                pp_postcredits_teleport(_world);
            }
        }
        show_debug_message("PP: postcredits effect expired " + _id);
    }
}

/// Blink the hero to a walkable tile on the same map (seeded by map and steps, so a replay blinks
/// the same way). Falls back to doing nothing when the map has no free tile second try.
function pp_postcredits_teleport(_world) {
    if (!is_struct(_world) || !variable_struct_exists(_world, "map") || !variable_struct_exists(_world, "hero")) return false;
    var _rng = pp_rng_new(20261217 + string_length(string(_world.map.id)) * 31 + _world.steps);
    for (var _try = 0; _try < 60; _try++) {
        var _tx = pp_rng_int(_rng, 1, _world.map.w - 2);
        var _ty = pp_rng_int(_rng, 1, _world.map.h - 2);
        if (!pp_map_walkable(_world.map, _tx, _ty)) continue;
        if (_tx == _world.hero.tx && _ty == _world.hero.ty) continue;
        _world.hero.tx = _tx;
        _world.hero.ty = _ty;
        _world.hero.px = _tx * PP_TILE;
        _world.hero.py = _ty * PP_TILE;
        show_debug_message("PP: treasure bun blink to " + string(_tx) + "," + string(_ty));
        return true;
    }
    return false;
}
