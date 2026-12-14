/// pp_ledger: the route ledger (spec 10). Two records, one door each. The counters are cumulative and the route is
/// derived on read and never stored, because two stored copies of one fact drift and then the save lies. The exit rows
/// are the last fight exactly as it happened, one row per enemy, and the fight verdict is a function of those rows.
/// Provenance: knowledge\PROVENANCE.md, entry "battle state machine and turn loop", written before the notice of
/// 2026-10-19 and re-confirmed by the clean-room re-review of the same date. Counters, flags and a route derived on
/// read are spec 10. The exit rows and the verdict are spec 10 rule 6, added by card t_48020b30 from
/// knowledge\FOX-STYLE.md section 2.

/// A fresh ledger at the start of a run. No fight has been fought, so no rows and a quiet verdict.
function pp_ledger_new() {
    return {
        counters: {
            bosses_killed: 0,
            bosses_spared: 0,
            regulars_killed: 0,
            regulars_spared: 0
        },
        flags: {},
        stage: 0,
        exits: [],
        verdict: PPFightVerdict.quiet,
        gold: 0,
        // PARTY-INDEPENDENCE 2026-12-12: per member { hp, max_hp, will, will_max, weapon }, keyed by member id.
        members: {}
    };
}

/// The most gold a run can carry. Equal to the save's counter ceiling, so a saved gold figure always validates.
#macro PP_GOLD_MAX 9999

/// Add gold to the ledger. Never goes below 0, never above PP_GOLD_MAX.
function pp_ledger_add_gold(_ledger, _amount) {
    if (!variable_struct_exists(_ledger, "gold")) _ledger.gold = 0;
    _ledger.gold = clamp(_ledger.gold + _amount, 0, PP_GOLD_MAX);
    return _ledger.gold;
}

/// Read gold, defaulting to 0 for old saves.
function pp_ledger_gold(_ledger) {
    if (!variable_struct_exists(_ledger, "gold")) return 0;
    return _ledger.gold;
}

// ---------------------------------------------------------------------------------------------------------------
// The per-fight record (spec 10 rule 6)

/// Start a fight with a clean record. The counters above are the run's history and stay; only the last fight's rows
/// and its verdict are cleared, so the F3 view shows the fight the player just walked out of.
function pp_ledger_begin_fight(_ledger) {
    _ledger.exits = [];
    _ledger.verdict = PPFightVerdict.quiet;
    return _ledger;
}

/// One result enum as one of the three exit states, or -1 for a result that leaves no row (none, or a defeat, which is
/// the party leaving the field rather than the enemy). The three names are the doctrine's, and this is the only place
/// the two vocabularies meet.
function pp_ledger_exit_of_result(_result) {
    switch (_result) {
        case PPResult.kill: return PPExit.down;
        case PPResult.spare: return PPExit.spared;
        case PPResult.interrupt: return PPExit.turned;
    }
    return -1;
}

/// The only door that records an enemy leaving a fight (spec 10 rule 1). It writes the row, then recomputes the
/// verdict from the rows, then increments the counter, in that order and in this one call, so a caller cannot write a
/// row without the counter or a counter without the row. Nothing else in the tree touches a counter.
///
/// kind is "boss" or "regular" and decides which counter moves. A turned enemy is neither a kill nor a spare, so it
/// moves no counter and still gets its row: the record stays exact where the counters are deliberately coarse.
function pp_ledger_record_exit(_ledger, _enemy_id, _kind, _result, _round) {
    var _exit = pp_ledger_exit_of_result(_result);
    if (_exit < 0) return _ledger;

    array_push(_ledger.exits, { id: _enemy_id, exit: _exit, round: _round });
    _ledger.verdict = pp_ledger_verdict_of(_ledger.exits);

    // TIERS 2026-12-13: a monster leaves its row and nothing else; no kill or spare counter (so no route, no kill tier,
    // no spare lock) ever hears of it.
    if (_kind == "monster") return _ledger;
    if (_exit == PPExit.down) {
        if (_kind == "boss") _ledger.counters.bosses_killed += 1;
        else _ledger.counters.regulars_killed += 1;
    } else if (_exit == PPExit.spared) {
        if (_kind == "boss") _ledger.counters.bosses_spared += 1;
        else _ledger.counters.regulars_spared += 1;
    }
    return _ledger;
}

/// The verdict a set of rows earns. Generous on purpose and in this order: any enemy who left without being put down
/// lifts the fight out of violent, and a fight with no down at all reads quiet. The rows underneath stay exact, so the
/// soft word never hides what happened.
function pp_ledger_verdict_of(_rows) {
    var _down = 0;
    var _soft = 0;
    for (var i = 0; i < array_length(_rows); i++) {
        if (_rows[i].exit == PPExit.down) _down += 1;
        else _soft += 1;
    }
    if (_down == 0) return PPFightVerdict.quiet;
    if (_soft > 0) return PPFightVerdict.mixed;
    return PPFightVerdict.violent;
}

/// How many rows ended one way. The debug view and the tests read the record through this rather than by walking it.
function pp_ledger_exit_count(_ledger, _exit) {
    var _n = 0;
    for (var i = 0; i < array_length(_ledger.exits); i++) {
        if (_ledger.exits[i].exit == _exit) _n += 1;
    }
    return _n;
}

function pp_ledger_exit_name(_exit) {
    switch (_exit) {
        case PPExit.down: return "down";
        case PPExit.spared: return "spared";
        case PPExit.turned: return "turned";
    }
    return "unknown";
}

function pp_ledger_verdict_name(_verdict) {
    switch (_verdict) {
        case PPFightVerdict.quiet: return "quiet";
        case PPFightVerdict.mixed: return "mixed";
        case PPFightVerdict.violent: return "violent";
    }
    return "quiet";
}

// ---------------------------------------------------------------------------------------------------------------
// The run's counters and flags (spec 10 rules 1 to 4)

/// Total kills, which is what the route and the NPC line variants read.
function pp_ledger_kills(_ledger) {
    return _ledger.counters.bosses_killed + _ledger.counters.regulars_killed;
}

function pp_ledger_spares(_ledger) {
    return _ledger.counters.bosses_spared + _ledger.counters.regulars_spared;
}

/// WANTED (2026-12-02): civilian kills, the only input to wanted level (police heat). A civilian is a pedestrian
/// encounter (data\\encounters\\all.json rows with pedestrian true, the walk_* rows). Story and boss kills never
/// count here, and a spare never counts. The count is stored as bit flags (wanted_kill_1, _2, _4, _8, _16, _32,
/// _64 in data\\flags.json) because the save document carries the four route counters and the named flags and
/// nothing else (spec 11): flags survive a save and a game over CONTINUE, a fifth counter would be refused by
/// pp_save validation. Exact for 0 to 127 kills, which is past every star threshold in data\\project.json heat.
function pp_ledger_civilian_kills(_ledger) {
    var _n = 0;
    var _w = [1, 2, 4, 8, 16, 32, 64];
    for (var i = 0; i < array_length(_w); i++) {
        if (pp_ledger_flag(_ledger, "wanted_kill_" + string(_w[i]))) _n += _w[i];
    }
    return _n;
}

/// Write a civilian kill count as bit flags. Clamped to the exact range the flags encode.
function pp_ledger_set_civilian_kills(_ledger, _n) {
    var _v = clamp(floor(_n), 0, 127);
    var _w = [1, 2, 4, 8, 16, 32, 64];
    for (var i = 0; i < array_length(_w); i++) {
        pp_ledger_set_flag(_ledger, "wanted_kill_" + string(_w[i]), (floor(_v / _w[i]) mod 2) == 1);
    }
    return _v;
}

/// One more civilian killed. Called once per civilian fight that ends in a kill (pp_battle_record).
function pp_ledger_add_civilian_kill(_ledger) {
    return pp_ledger_set_civilian_kills(_ledger, pp_ledger_civilian_kills(_ledger) + 1);
}

/// Clear the civilian kill count. The Percy fight ending resets wanted to 0 (pp_police_reset_wanted).
function pp_ledger_reset_civilian_kills(_ledger) {
    return pp_ledger_set_civilian_kills(_ledger, 0);
}

/// Flags are named booleans from data. An unknown name is created on first set, so a checker is what catches typos.
function pp_ledger_flag(_ledger, _name) {
    if (variable_struct_exists(_ledger.flags, _name)) return _ledger.flags[$ _name];
    return false;
}

function pp_ledger_set_flag(_ledger, _name, _value) {
    _ledger.flags[$ _name] = _value;
    return _ledger;
}

/// Derived route (spec 10 table, delta T12): counters first, then the story stage for the undecided case.
/// prison_stage comes from data\project.json, so the story can move the boundary without touching code.
function pp_ledger_route(_ledger, _prison_stage) {
    if (_ledger.counters.bosses_killed > 0) return PPRoute.genocide;
    if (_ledger.counters.regulars_killed > 0) return PPRoute.blooded;
    if (_ledger.stage >= _prison_stage) return PPRoute.mercy;
    return PPRoute.undecided;
}

function pp_ledger_route_name(_route) {
    switch (_route) {
        case PPRoute.mercy: return "mercy";
        case PPRoute.blooded: return "blooded";
        case PPRoute.genocide: return "genocide";
    }
    return "undecided";
}

/// Advance the story stage. Only ever forward, so a scene replay cannot rewind the route.
function pp_ledger_advance_stage(_ledger, _stage) {
    if (_stage > _ledger.stage) _ledger.stage = _stage;
    return _ledger;
}

/// Plain multi line dump for the F3 debug view (spec 10 rule 5). The last fight's rows are one line each, so a tester
/// can see that the counters and the record agree without reading the save file.
function pp_ledger_debug_text(_ledger, _prison_stage) {
    var _t = "kills " + string(pp_ledger_kills(_ledger)) + "  spares " + string(pp_ledger_spares(_ledger))
        + "  stage " + string(_ledger.stage) + "\n"
        + "route " + pp_ledger_route_name(pp_ledger_route(_ledger, _prison_stage))
        + "  fight " + pp_ledger_verdict_name(_ledger.verdict);
    for (var i = 0; i < array_length(_ledger.exits); i++) {
        var _row = _ledger.exits[i];
        _t += "\n" + string(i + 1) + " " + string(_row.id) + " " + pp_ledger_exit_name(_row.exit)
            + " r" + string(_row.round);
    }
    var _flags = pp_ledger_flag_text(_ledger);
    if (_flags != "") _t += "\n" + _flags;
    return _t;
}

/// The set flags on one line, or "" when none is set. Shared with the line count below so the F3 box cannot disagree
/// with the text it draws.
function pp_ledger_flag_text(_ledger) {
    var _names = variable_struct_get_names(_ledger.flags);
    var _t = "";
    for (var i = 0; i < array_length(_names); i++) {
        if (_ledger.flags[$ _names[i]]) _t += "  " + _names[i];
    }
    if (_t == "") return "";
    return "flags" + _t;
}

/// How many lines pp_ledger_debug_text will draw, so the F3 box can size itself and never clip a row.
function pp_ledger_debug_lines(_ledger) {
    var _n = 2 + array_length(_ledger.exits);
    if (pp_ledger_flag_text(_ledger) != "") _n += 1;
    return _n;
}

// ---------------------------------------------------------------------------------------------------------------
// Morality consequences (Nayil 2026-11-30): what the kill count unlocks and how the world reacts to it. All of it is
// derived on read from the counters and the per-encounter kill flags; nothing here is stored twice.

/// The ledger flag a kill of this encounter sets (written by pp_battle_record, listed in data\flags.json).
function pp_encounter_kill_flag(_encounter_id) {
    return "kill_" + string(_encounter_id);
}

/// PHASE O (2026-12-13): the flag an ambulance leaves. A spare after damage sends the person to hospital for the run:
/// the flag is a plain ledger flag, so it is in the save and a Continue keeps them gone (map actors, spared variants
/// and pedestrian markers all read it).
function pp_encounter_nhs_flag(_encounter_id) {
    return "nhs_" + string(_encounter_id);
}

/// Does this encounter row count towards the unlock? Every fight does except a forced defeat and a row that says
/// unlock_exempt (Percy: the unlock exists to help beat him, so it cannot wait for him to die).
function pp_encounter_counts_for_unlock(_enc) {
    if (variable_struct_exists(_enc, "forced_defeat") && _enc.forced_defeat) return false;
    if (variable_struct_exists(_enc, "unlock_exempt") && _enc.unlock_exempt) return false;
    return true;
}

/// TIERS 2026-12-13 (Nayil): two tiers of enemy. A MONSTER is a storm encounter that is not Morgan or Percy (the data row says
/// tier "monster"); every other enemy is a human. Monsters always have to be killed: no spare, no mercy meter, no kill or spare
/// counter. One field, one helper.
function pp_encounter_is_monster(_enc) {
    return is_struct(_enc) && variable_struct_exists(_enc, "tier") && string(_enc.tier) == "monster";
}

/// The encounter row of an id, or undefined.
function pp_encounter_row(_id) {
    if (!variable_global_exists("pp_data") || !is_struct(global.pp_data) || !variable_struct_exists(global.pp_data, "encounters")) return undefined;
    var _list = global.pp_data.encounters.encounters;
    for (var i = 0; i < array_length(_list); i++) if (string(_list[i].id) == string(_id)) return _list[i];
    return undefined;
}

/// True when the encounter id names a monster.
function pp_encounter_id_is_monster(_id) {
    return pp_encounter_is_monster(pp_encounter_row(_id));
}

/// GATE 2026-12-13: a monster is gone when its kill_<id> flag is set, or its dealt_<id> flag (an older save where it was
/// spared before monsters could not be: counted gone, the kinder choice, so such a save never needs a monster back).
function pp_monster_gone(_ledger, _id) {
    return pp_ledger_flag(_ledger, pp_encounter_kill_flag(_id)) || pp_ledger_flag(_ledger, "dealt_" + string(_id));
}

/// { have, total }: monsters gone out of every monster in the data.
function pp_monster_count(_ledger) {
    var _have = 0;
    var _total = 0;
    if (variable_global_exists("pp_data") && is_struct(global.pp_data) && variable_struct_exists(global.pp_data, "encounters")) {
        var _list = global.pp_data.encounters.encounters;
        for (var i = 0; i < array_length(_list); i++) {
            if (!pp_encounter_is_monster(_list[i])) continue;
            _total += 1;
            if (pp_monster_gone(_ledger, _list[i].id)) _have += 1;
        }
    }
    return { have: _have, total: _total };
}

/// GATE FIX 2026-11-30, TIERS 2026-12-13: the Sky Splitter set. True when every monster is gone. Sparing a human never
/// blocks it. Flags only: the kill counters are NEVER used to credit a missing flag.
function pp_all_encounters_killed() {
    return pp_calm_first_missing() == "";
}

/// The id of the first monster that is not gone yet, "" when none is. Humans are not part of this set (Morgan and
/// Percy included; see pp_calm_condition).
function pp_calm_first_missing() {
    if (!variable_global_exists("pp_ledger") || !is_struct(global.pp_ledger)) return "ledger";
    if (!variable_global_exists("pp_data") || !is_struct(global.pp_data)) return "data";
    var _list = global.pp_data.encounters.encounters;
    var _counted = 0;
    for (var i = 0; i < array_length(_list); i++) {
        if (!pp_encounter_is_monster(_list[i])) continue;
        _counted += 1;
        if (!pp_monster_gone(global.pp_ledger, _list[i].id)) return string(_list[i].id);
    }
    if (_counted <= 0) return "data";
    return "";
}

/// The calm rule (Nayil 2026-12-13): every monster is gone AND Percy is out of the story (killed, spared or resolved; the same
/// gate pp_world_percy_gone reads), so the storm is not calmed under Morgan and Percy's own scenes.
function pp_calm_condition() {
    if (!pp_all_encounters_killed()) return false;
    return pp_ledger_flag(global.pp_ledger, "percy_killed") || pp_ledger_flag(global.pp_ledger, "kill_percy")
        || pp_ledger_flag(global.pp_ledger, "percy_spared") || pp_ledger_flag(global.pp_ledger, "percy_resolved");
}

/// The name of what is still missing for the calm, with its tile: "RATS AT 23,33", "PERCY", "" when nothing.
function pp_calm_missing_text() {
    var _id = pp_calm_first_missing();
    if (_id == "") {
        if (pp_calm_condition()) return "";
        return "PERCY";
    }
    var _maps = global.pp_data.maps.maps;
    for (var m = 0; m < array_length(_maps); m++) {
        var _trs = _maps[m].triggers;
        for (var t = 0; t < array_length(_trs); t++) {
            if (_trs[t].kind == "marker" && string(_trs[t].id) == _id) return string_upper(string_replace(_id, "quay_", "")) + " AT " + string(_trs[t].x) + "," + string(_trs[t].y);
        }
    }
    return string_upper(_id);
}

/// CALM FIX 2026-11-30: the scenes set morgan_killed and sailor_killed when those fights end in a kill. Credit the matching
/// kill_<id> flag, so a kill that only reached the story flag (an older save, a scene path) still counts. Percy stays exempt.
function pp_calm_credit_story_kills() {
    if (!variable_global_exists("pp_ledger") || !is_struct(global.pp_ledger)) return;
    var _pairs = [["morgan_killed", "kill_morgan_gate"], ["sailor_killed", "kill_tutorial_sailors"]];
    for (var i = 0; i < array_length(_pairs); i++) {
        if (pp_ledger_flag(global.pp_ledger, _pairs[i][0]) && !pp_ledger_flag(global.pp_ledger, _pairs[i][1])) {
            pp_ledger_set_flag(global.pp_ledger, _pairs[i][1], true);
        }
    }
}

/// CALM FIX 2026-11-30: one cheap check that can run anywhere (save load, map load, return from a fight, a slow poll while
/// walking). Credits story kills, latches all_encounters_killed (Sky Splitter) when its set holds, then latches world_calm
/// when Percy is dead too. True only the first time the calm latches.
function pp_calm_evaluate() {
    if (!variable_global_exists("pp_ledger") || !is_struct(global.pp_ledger)) return false;
    if (!variable_global_exists("pp_data") || !is_struct(global.pp_data)) return false;
    pp_calm_credit_story_kills();
    pp_storm_migrate_legacy(global.pp_ledger);
    pp_storm_bolt_latch(global.pp_ledger);
    pp_all_encounters_killed_latch();
    if (pp_ledger_flag(global.pp_ledger, "world_calm")) return false;
    if (!pp_calm_condition()) return false;
    pp_ledger_set_flag(global.pp_ledger, "world_calm", true);
    return true;
}

/// Debug text for the unlock progress, "KILLS 7/8 RATS AT 23,33", with the first missing thing named. Shown while K is held on the pause menu.
function pp_calm_progress_text() {
    if (!variable_global_exists("pp_ledger") || !is_struct(global.pp_ledger)) return "";
    if (!variable_global_exists("pp_data") || !is_struct(global.pp_data)) return "";
    var _mc = pp_monster_count(global.pp_ledger);
    var _counted = _mc.total;
    var _have = _mc.have;
    var _t = "KILLS " + string(_have) + "/" + string(_counted);
    if (pp_world_calm()) return "CALM " + _t;
    var _m = pp_calm_missing_text();
    if (_m != "") _t += " " + _m;
    return _t;
}

/// Latch the all_encounters_killed flag the first time the rule holds. Returns true only on that first time, so the
/// caller shows the unlock line once.
function pp_all_encounters_killed_latch() {
    if (pp_ledger_flag(global.pp_ledger, "all_encounters_killed")) return false;
    if (!pp_all_encounters_killed()) return false;
    pp_ledger_set_flag(global.pp_ledger, "all_encounters_killed", true);
    return true;
}

/// MASTER BOLT 2026-12-13 (Nayil: storm enemies need only be killed, spared or dealt with). One source of truth for the
/// bolt and the objectives screen. A counted storm encounter is DEALT WITH when its kill flag is set, or its dealt_<id>
/// flag (written by pp_battle_record for a spare or any other exit that is not a kill), or the story flags of Morgan
/// (morgan_killed, morgan_spared). Sky Splitter and the calm world still read kills only (pp_all_encounters_killed).
function pp_storm_encounter_dealt(_ledger, _id) {
    if (pp_ledger_flag(_ledger, pp_encounter_kill_flag(_id))) return true;
    if (pp_ledger_flag(_ledger, "dealt_" + string(_id))) return true;
    if (string(_id) == "morgan_gate" && (pp_ledger_flag(_ledger, "morgan_killed") || pp_ledger_flag(_ledger, "morgan_spared"))) return true;
    return false;
}

/// { have, total }: counted storm encounters that are dealt with, out of every counted encounter in the data.
function pp_storm_dealt_count(_ledger) {
    var _have = 0;
    var _total = 0;
    if (variable_global_exists("pp_data") && is_struct(global.pp_data) && variable_struct_exists(global.pp_data, "encounters")) {
        var _list = global.pp_data.encounters.encounters;
        for (var i = 0; i < array_length(_list); i++) {
            if (!pp_encounter_counts_for_unlock(_list[i])) continue;
            _total += 1;
            if (pp_storm_encounter_dealt(_ledger, _list[i].id)) _have += 1;
        }
    }
    return { have: _have, total: _total };
}

/// One time, on an older save: spares made before dealt_<id> existed left only the counters. Credit the first
/// undealt counted encounters for each spare the flags do not account for, write their dealt_ flags, then set
/// storm_dealt_migrated so it never runs again (so later spares of non counted enemies cannot leak credit).
function pp_storm_migrate_legacy(_ledger) {
    if (pp_ledger_flag(_ledger, "storm_dealt_migrated")) return 0;
    if (!variable_global_exists("pp_data") || !is_struct(global.pp_data) || !variable_struct_exists(global.pp_data, "encounters")) return 0;
    var _list = global.pp_data.encounters.encounters;
    var _accounted = 0;
    var _monster_ids = [];
    for (var i = 0; i < array_length(_list); i++) {
        if (pp_encounter_is_monster(_list[i])) {
            array_push(_monster_ids, string(_list[i].id));
            if (pp_ledger_flag(_ledger, "dealt_" + string(_list[i].id))) _accounted += 1;
        } else if (pp_encounter_counts_for_unlock(_list[i]) && pp_ledger_flag(_ledger, "dealt_" + string(_list[i].id))) {
            _accounted += 1;
        }
    }
    var _others = ["morgan_spared", "percy_spared", "sailor_spared", "kronos_spared"];
    for (var o = 0; o < array_length(_others); o++) if (pp_ledger_flag(_ledger, _others[o])) _accounted += 1;
    // TIERS 2026-12-13: monsters can no longer be spared, so a spare the flags do not account for is credited to a monster
    // that was spared before the rule: that monster counts as gone (the kinder choice; nobody has to find it again).
    var _credit = (_ledger.counters.bosses_spared + _ledger.counters.regulars_spared) - _accounted;
    var _given = 0;
    for (var k = 0; k < array_length(_monster_ids) && _credit > 0; k++) {
        if (pp_monster_gone(_ledger, _monster_ids[k])) continue;
        pp_ledger_set_flag(_ledger, "dealt_" + _monster_ids[k], true);
        _credit -= 1;
        _given += 1;
    }
    pp_ledger_set_flag(_ledger, "storm_dealt_migrated", true);
    return _given;
}

/// Grant the Master Bolt once every counted storm encounter is dealt with. Idempotent: the flag is the item, so a second
/// call, a reload or a second path cannot add a second one. True only the first time.
function pp_storm_bolt_latch(_ledger) {
    if (pp_ledger_flag(_ledger, "own_master_bolt")) return false;
    var _c = pp_storm_dealt_count(_ledger);
    if (_c.total <= 0 || _c.have < _c.total) return false;
    pp_ledger_set_flag(_ledger, "own_master_bolt", true);
    return true;
}

/// The calm quay (Nayil 2026-11-30): true once the calm rule latched (flag world_calm: every counted encounter killed, Percy
/// killed, nobody spared). No storm, no navy hurricane dressing; random pedestrians become the encounters.
function pp_world_calm() {
    if (!variable_global_exists("pp_ledger") || !is_struct(global.pp_ledger)) return false;
    return pp_ledger_flag(global.pp_ledger, "world_calm");
}

/// Content switch (data\project.json substances_enabled, default true): false hides the substance items and the dealer.
function pp_substances_enabled() {
    if (!variable_global_exists("pp_data") || !is_struct(global.pp_data) || !variable_struct_exists(global.pp_data, "project")) return true;
    var _p = global.pp_data.project;
    if (is_struct(_p) && variable_struct_exists(_p, "substances_enabled")) return _p.substances_enabled == true;
    return true;
}

/// The pedestrian a calm marker starts: a stable pick from the encounter rows flagged pedestrian, stepped by the world's
/// step count, the tile and a running count, so no seeded game stream is read.
function pp_pedestrian_pick(_world, _tr) {
    var _list = global.pp_data.encounters.encounters;
    var _ids = [];
    for (var i = 0; i < array_length(_list); i++) {
        // actor_only (Mollie Dunn): a pedestrian encounter only her own actor starts, never a random walker.
        if (variable_struct_exists(_list[i], "pedestrian") && _list[i].pedestrian && !(variable_struct_exists(_list[i], "actor_only") && _list[i].actor_only)) array_push(_ids, _list[i].id);
    }
    if (array_length(_ids) == 0) return _tr.id;
    if (!variable_global_exists("pp_ped_count")) global.pp_ped_count = 0;
    global.pp_ped_count += 1;
    var _k = (_world.steps * 31 + _tr.x * 7 + _tr.y * 13 + global.pp_ped_count * 17) mod array_length(_ids);
    return _ids[_k];
}

/// A power row is usable when it names no unlock_flag, or the flag is set.
function pp_power_unlocked(_power) {
    if (!is_struct(_power)) return true;
    // KIRIN 2026-11-30: unlock_weapon unlocks the power while that weapon is the wielder's equipped one (either condition).
    if (variable_struct_exists(_power, "unlock_weapon") && variable_struct_exists(_power, "wielder")) {
        var _cw = pp_equip_current(string(_power.wielder));
        if (!is_undefined(_cw) && string(_cw.id) == string(_power.unlock_weapon)) return true;
        if (!variable_struct_exists(_power, "unlock_flag")) return false;
    }
    if (!variable_struct_exists(_power, "unlock_flag")) return true;
    if (!variable_global_exists("pp_ledger") || !is_struct(global.pp_ledger)) return false;
    return pp_ledger_flag(global.pp_ledger, string(_power.unlock_flag));
}

/// The kill tier, 0 to 3, from the run's kill count and data\project.json kill_tiers (default 1, 3, 6).
/// 0 none, 1 a few, 2 many, 3 a great many (or all).
function pp_kill_tier() {
    if (!variable_global_exists("pp_ledger") || !is_struct(global.pp_ledger)) return 0;
    var _kills = pp_ledger_kills(global.pp_ledger);
    var _t = [1, 3, 6];
    if (variable_global_exists("pp_data") && is_struct(global.pp_data) && is_struct(global.pp_data.project)
        && variable_struct_exists(global.pp_data.project, "kill_tiers")) _t = global.pp_data.project.kill_tiers;
    var _tier = 0;
    for (var i = 0; i < array_length(_t); i++) {
        if (_kills >= _t[i]) _tier = i + 1;
    }
    return _tier;
}

/// CORRUPT 2026-11-30: the gods' magic leaks into the one who kills. One table in data\project.json (corruption) holds a
/// weapon and a power multiplier per kill tier 0 to 3, and a cap for each. Tier 0 (every spare route) is always 1.0.
function pp_corruption_value(_key, _tier, _default) {
    var _t = clamp(_tier, 0, 3);
    var _arr = _default;
    if (variable_global_exists("pp_data") && is_struct(global.pp_data) && is_struct(global.pp_data.project)
        && variable_struct_exists(global.pp_data.project, "corruption") && is_struct(global.pp_data.project.corruption)
        && variable_struct_exists(global.pp_data.project.corruption, _key)) _arr = global.pp_data.project.corruption[$ _key];
    if (!is_array(_arr) || array_length(_arr) == 0) _arr = _default;
    return _arr[min(_t, array_length(_arr) - 1)];
}

/// The weapon multiplier at the current kill tier. Never below 1.0.
function pp_corruption_weapon_mult() {
    if (pp_kill_tier() <= 0) return 1.0;
    return max(1.0, pp_corruption_value("weapon_mult", pp_kill_tier(), [1.0, 1.15, 1.3, 1.5]));
}

/// The power multiplier at the current kill tier. Never below 1.0.
function pp_corruption_power_mult() {
    if (pp_kill_tier() <= 0) return 1.0;
    return max(1.0, pp_corruption_value("power_mult", pp_kill_tier(), [1.0, 1.2, 1.4, 1.7]));
}

/// A damage number after corruption. kind is "weapon" or "power". Tier 0 returns it untouched; a raised number is capped
/// (project.json corruption weapon_cap / power_cap) but never below the base, so the table cannot weaken a hit.
function pp_corrupt_damage(_base, _kind) {
    var _m = (_kind == "power" || _kind == "kirin") ? pp_corruption_power_mult() : pp_corruption_weapon_mult();
    if (_m <= 1.0) return _base;
    var _cap = 99;
    if (variable_global_exists("pp_data") && is_struct(global.pp_data) && is_struct(global.pp_data.project)
        && variable_struct_exists(global.pp_data.project, "corruption")) {
        var _c = global.pp_data.project.corruption;
        var _k = (_kind == "kirin") ? "kirin_cap" : ((_kind == "power") ? "power_cap" : "weapon_cap");
        if (is_struct(_c) && variable_struct_exists(_c, _k)) _cap = _c[$ _k];
    }
    return max(_base, min(round(_base * _m), _cap));
}

/// The corruption flavor index for a by_tier list: the kill tier clamped to the list length.
function pp_corruption_pick(_list) {
    if (!is_array(_list) || array_length(_list) == 0) return undefined;
    var _t = pp_kill_tier();
    if (_t <= 0) return undefined;
    return _list[min(_t - 1, array_length(_list) - 1)];
}

/// The dialogue id suffix for the player's record: "" when nothing has been decided, "__k0" for a player who has spared
/// and never killed (Percy pleads), "__k1" to "__k3" by kill tier.
function pp_morality_suffix() {
    var _tier = pp_kill_tier();
    if (_tier > 0) return "__k" + string(_tier);
    if (variable_global_exists("pp_ledger") && is_struct(global.pp_ledger) && pp_ledger_spares(global.pp_ledger) > 0) return "__k0";
    return "";
}

/// A dialogue id with the morality variant if data\dialogue\all.json has one, else the id itself. Data driven: a new
/// variant is a new dialogue row named <id>__k1 .. __k3 (and __k0), no code change.
function pp_morality_dialogue_id(_id) {
    var _suffix = pp_morality_suffix();
    if (_suffix == "" || !is_string(_id) || _id == "") return _id;
    if (!is_undefined(pp_data_find(global.pp_data.dialogue.dialogue, _id + _suffix))) return _id + _suffix;
    return _id;
}
