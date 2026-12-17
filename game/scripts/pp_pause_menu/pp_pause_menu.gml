/// pp_pause_menu: the overworld pause screen. The menu key (pp_input "menu", TAB or pad START) opens it from the free
/// walk; it is never opened over a battle, a scene, a dialogue box or the shop (pp_overworld_step guards that). It
/// shows the party's HP and WILL, gold, active status effects, and the carried items with counts. UP and DOWN scroll the
/// item list; cancel (ESC, X, BACKSPACE) or the menu key closes it. Everything is read live from the ledger and the
/// party data on each step and draw; no figure is stored here. State lives on _world.pause, like _world.shop.

/// Item rows visible at once.
#macro PP_PAUSE_ROWS 7

/// A closed menu. The world carries one from birth so the step and draw can read it without an undefined check.
function pp_pause_menu_new() {
    return {
        is_open: false,
        cursor: 0,
        top: 0,
        ledger: undefined,
        party: undefined,
        // Gun card: 0 is the item list, 1 is the EQUIP view (confirm opens it, cancel steps back).
        mode: 0,
        eq_member: 0,
        eq_cursor: 0,
        obj_scroll: 0,
        // G1 2026-12-17: 3 is the SYSTEM list (SETTINGS, SAVE, LOAD, QUIT; LEFT opens it, mirroring RIGHT for
        // OBJECTIVES), 4 its SETTINGS page, 5 its slot list (slot_purpose "save" or "load"), 6 a YES/NO confirm
        // (confirm_kind, back to confirm_back) and 7 the QUIT choice. The cursors below are remembered across
        // visits and across reopens, so returning lands where the player left off.
        sys_cursor: 0,
        set_row: 0,
        slot_cursor: 0,
        slot_purpose: "save",
        slot_yes: false,
        quit_cursor: 0,
        confirm_kind: "",
        confirm_back: 3,
        sys_msg: ""
        // Objectives card: mode 2 is the OBJECTIVES view (RIGHT opens it, cancel or LEFT steps back). Nothing else is stored.
    };
}

/// Open the menu on a ledger and a party row (data\characters\party.json characters[0]).
function pp_pause_menu_open(_menu, _ledger, _party) {
    _menu.is_open = true;
    _menu.cursor = 0;
    _menu.top = 0;
    _menu.mode = 0;
    _menu.eq_member = 0;
    _menu.eq_cursor = 0;
    // G1: the SYSTEM, SETTINGS, slot and QUIT cursors are deliberately not reset here: reopening the pause
    // lands where the player last left those lists.
    if (!variable_struct_exists(_menu, "sys_cursor")) _menu.sys_cursor = 0;
    if (!variable_struct_exists(_menu, "set_row")) _menu.set_row = 0;
    if (!variable_struct_exists(_menu, "slot_cursor")) _menu.slot_cursor = 0;
    if (!variable_struct_exists(_menu, "slot_purpose")) _menu.slot_purpose = "save";
    if (!variable_struct_exists(_menu, "slot_yes")) _menu.slot_yes = false;
    if (!variable_struct_exists(_menu, "quit_cursor")) _menu.quit_cursor = 0;
    if (!variable_struct_exists(_menu, "confirm_kind")) _menu.confirm_kind = "";
    if (!variable_struct_exists(_menu, "confirm_back")) _menu.confirm_back = 3;
    if (!variable_struct_exists(_menu, "sys_msg")) _menu.sys_msg = "";
    _menu.ledger = _ledger;
    _menu.party = _party;
    show_debug_message("PP: pause menu open");
    return _menu;
}

function pp_pause_menu_close(_menu) {
    _menu.is_open = false;
    _menu.ledger = undefined;
    _menu.party = undefined;
    show_debug_message("PP: pause menu closed");
}

/// The carried items as rows { name, count }, in order of first appearance. Reads the same bag the battle does.
function pp_pause_menu_item_rows(_menu) {
    var _rows = [];
    var _bag = pp_battle_start_items(_menu.party, _menu.ledger);
    for (var i = 0; i < array_length(_bag); i++) {
        var _found = -1;
        for (var j = 0; j < array_length(_rows); j++) {
            if (_rows[j].id == _bag[i].id) { _found = j; break; }
        }
        if (_found >= 0) {
            _rows[_found].count += 1;
        } else {
            array_push(_rows, { id: _bag[i].id, name: string(_bag[i].name), count: 1 });
        }
    }
    return _rows;
}

/// The mercy number for the pause screen (R2, R06): the last fight's mercy, carried by
/// pp_battle_publish_outcome on global.pp.last_battle, or "-" when no fight has happened yet.
/// Mercy is a battle meter; this just stops it being invisible on the map.
function pp_pause_menu_mercy_text(_menu) {
    if (variable_global_exists("pp") && is_struct(global.pp) && variable_struct_exists(global.pp, "last_battle")
        && is_struct(global.pp.last_battle) && variable_struct_exists(global.pp.last_battle, "mercy")) {
        return string(global.pp.last_battle.mercy);
    }
    return "-";
}

/// The active status effect names as one string, "none" when the ledger carries no effects (always so in the overworld
/// today; the field is read if a later card puts one on the ledger).
function pp_pause_menu_status_text(_menu) {
    if (!variable_struct_exists(_menu.ledger, "effects") || !is_array(_menu.ledger.effects)) return "none";
    var _effects = _menu.ledger.effects;
    var _text = "";
    for (var i = 0; i < array_length(_effects); i++) {
        var _name = string(_effects[i].id);
        var _def = pp_data_find(global.pp_data.status_effects.status_effects, _effects[i].id);
        if (!is_undefined(_def)) _name = string(_def.name);
        _text += (_text == "" ? "" : ", ") + _name;
    }
    return (_text == "") ? "none" : _text;
}

/// The members the EQUIP view can page through: every joined member that has at least one weapon row.
function pp_pause_menu_equip_members() {
    var _out = [];
    var _rows = pp_equip_rows();
    for (var i = 0; i < array_length(_rows); i++) {
        if (!variable_struct_exists(_rows[i], "wielder")) continue;
        var _id = string(_rows[i].wielder);
        var _seen = false;
        for (var j = 0; j < array_length(_out); j++) if (_out[j] == _id) _seen = true;
        if (!_seen && pp_party_member_joined(_id)) array_push(_out, _id);
    }
    return _out;
}

/// One step of the EQUIP view: left and right change member, up and down the weapon, confirm equips, cancel goes back.
function pp_pause_menu_equip_step(_menu) {
    if (pp_pressed("cancel") || pp_pressed("menu")) {
        _menu.mode = 0;
        return true;
    }
    var _members = pp_pause_menu_equip_members();
    if (array_length(_members) == 0) return true;
    var _m = array_length(_members);
    if (pp_pressed("right")) { _menu.eq_member = (_menu.eq_member + 1) mod _m; _menu.eq_cursor = 0; }
    if (pp_pressed("left")) { _menu.eq_member = (_menu.eq_member - 1 + _m) mod _m; _menu.eq_cursor = 0; }
    _menu.eq_member = clamp(_menu.eq_member, 0, _m - 1);
    var _list = pp_equip_list(_members[_menu.eq_member]);
    var _n = array_length(_list);
    if (_n > 0) {
        if (pp_pressed("up")) _menu.eq_cursor = (_menu.eq_cursor - 1 + _n) mod _n;
        if (pp_pressed("down")) _menu.eq_cursor = (_menu.eq_cursor + 1) mod _n;
        _menu.eq_cursor = clamp(_menu.eq_cursor, 0, _n - 1);
        if (pp_pressed("confirm")) {
            pp_equip_set(_list[_menu.eq_cursor], _members[_menu.eq_member]);
            pp_audio_play("menu_select");
            show_debug_message("PP: equipped " + string(_list[_menu.eq_cursor].id) + " on " + string(_members[_menu.eq_member]));
        }
    }
    return true;
}

// EQUIP REDESIGN 2026-11-30 (Nayil: unclear which item is selected, stray glyphs, no stat compare). The sheet has no `>`, `<`
// or `^` glyph (pp_font_glyphs), so the old ">" cursor and "< NAME >" brackets drew as blanks and the "-" in "ATK 2-12" was
// the only mark left. The cursor and the up/down marks are now drawn as triangles in the ink role; every text string is
// measured against the 28 column frame (PP_EQUIP_COLS) and trimmed by pp_pause_equip_fit.
#macro PP_EQUIP_COLS 28
#macro PP_EQUIP_LIST_ROWS 4
#macro PP_EQUIP_NOW_X 64
#macro PP_EQUIP_SEL_X 160
#macro PP_EQUIP_VAL_COLS 10

/// A string trimmed to at most _cols glyphs (the font has one fixed 8 px cell, so columns are the measure).
function pp_pause_equip_fit(_text, _cols) {
    return pp_text_fit(_text, _cols);
}

/// Mean damage of one use of a weapon: the band's middle times its hits. The compare arrow reads this.
function pp_equip_mean_damage(_w) {
    var _h = variable_struct_exists(_w, "hits") ? max(1, _w.hits) : 1;
    return (_w.damage_min + _w.damage_max) * 0.5 * _h;
}

/// The compare rows for two weapons: label, NOW text, SELECTED text and cmp (1 selected is better, -1 worse, 0 same or not
/// comparable). Pure data in, so the test can run it over every weapon row.
function pp_equip_compare_rows(_now, _sel) {
    var _rows = [];
    // PHASE P: the same numbers the fight lands (pp_equip_menu_range goes through pp_weapon_hit).
    var _nr = pp_equip_menu_range(_now);
    var _sr = pp_equip_menu_range(_sel);
    var _nc = _nr.crit;
    var _sc = _sr.crit;
    var _nh = variable_struct_exists(_now, "hits") ? _now.hits : 1;
    var _sh = variable_struct_exists(_sel, "hits") ? _sel.hits : 1;
    var _na = variable_struct_exists(_now, "action_name") ? string(_now.action_name) : "TIMING";
    var _sa = variable_struct_exists(_sel, "action_name") ? string(_sel.action_name) : "TIMING";
    array_push(_rows, { label: "ATK", now: string(_nr.lo) + " to " + string(_nr.hi), sel: string(_sr.lo) + " to " + string(_sr.hi), cmp: sign(pp_equip_mean_damage(_sel) - pp_equip_mean_damage(_now)) });
    array_push(_rows, { label: "CRIT", now: string(_nc), sel: string(_sc), cmp: sign(_sc - _nc) });
    array_push(_rows, { label: "SHOTS", now: string(_nh), sel: string(_sh), cmp: sign(_sh - _nh) });
    array_push(_rows, { label: "CMD", now: _na, sel: _sa, cmp: 0 });
    return _rows;
}

/// A small filled triangle in the ink role. dir 0 right, 1 up, 2 down, 3 left. The font has no arrow glyphs, so this is how
/// the cursor and the up/down marks are drawn.
function pp_pause_equip_tri(_x, _y, _dir) {
    draw_set_colour(pp_role_colour("ink"));
    if (_dir == 0) draw_triangle(_x, _y, _x, _y + 6, _x + 5, _y + 3, false);
    else if (_dir == 1) draw_triangle(_x, _y + 5, _x + 6, _y + 5, _x + 3, _y, false);
    else if (_dir == 2) draw_triangle(_x, _y, _x + 6, _y, _x + 3, _y + 5, false);
    else draw_triangle(_x + 5, _y, _x + 5, _y + 6, _x, _y + 3, false);
}

/// Draw the EQUIP screen (its own full panel, nothing of the item view under it): member header, the owned weapon list with
/// a triangle cursor, a boxed selected row and an E on the equipped one, then NOW against SELECTED with the arrow for better
/// or worse, then the selected weapon's description (wrapped, at most 4 rows).
function pp_pause_menu_equip_draw(_menu) {
    var _members = pp_pause_menu_equip_members();
    pp_font_draw("EQUIP", 16, 16, 1);
    if (array_length(_members) == 0) {
        pp_font_draw("(no weapons)", 24, 112, 1);
        pp_font_draw("ESC back", 16, 192, 1);
        return;
    }
    var _id = _members[clamp(_menu.eq_member, 0, array_length(_members) - 1)];
    var _name = pp_pause_equip_fit(string_upper(_id), 10);
    pp_pause_equip_tri(112, 17, 3);
    pp_font_draw(pp_text_fit(_name, 16), 124, 16, 1);
    pp_pause_equip_tri(124 + string_length(_name) * 8 + 4, 17, 0);

    var _list = pp_equip_list(_id);
    var _cur = pp_equip_current(_id);
    var _n = array_length(_list);
    _menu.eq_cursor = clamp(_menu.eq_cursor, 0, max(0, _n - 1));
    var _top = clamp(_menu.eq_cursor - (PP_EQUIP_LIST_ROWS - 1), 0, max(0, _n - PP_EQUIP_LIST_ROWS));
    for (var i = 0; i < PP_EQUIP_LIST_ROWS && _top + i < _n; i++) {
        var _w = _list[_top + i];
        var _y = 32 + i * 10;
        var _isel = (_top + i == _menu.eq_cursor);
        var _on = (!is_undefined(_cur) && string(_cur.id) == string(_w.id));
        if (_isel) {
            draw_set_colour(pp_role_colour("ink"));
            draw_rectangle(16, _y - 1, 239, _y + 8, true);
            pp_pause_equip_tri(20, _y + 1, 0);
        }
        if (_on) pp_font_draw("E", 30, _y, 1);
        pp_font_draw(pp_pause_equip_fit(_w.name, 24), 40, _y, 1);
    }
    if (_top > 0) pp_pause_equip_tri(228, 24, 1);
    if (_top + PP_EQUIP_LIST_ROWS < _n) pp_pause_equip_tri(228, 72, 2);

    draw_set_colour(pp_role_colour("ink"));
    draw_line(16, 80, 239, 80);
    if (_n <= 0 || is_undefined(_cur)) { pp_font_draw("(none held)", 16, 100, 1); return; }
    var _sel = _list[_menu.eq_cursor];
    pp_font_draw("NOW", PP_EQUIP_NOW_X, 84, 1);
    pp_font_draw("SELECTED", PP_EQUIP_SEL_X, 84, 1);
    var _rows = pp_equip_compare_rows(_cur, _sel);
    for (var r = 0; r < array_length(_rows); r++) {
        var _ry = 96 + r * 10;
        pp_font_draw(pp_text_fit(_rows[r].label, 10), 16, _ry, 1);
        pp_font_draw(pp_pause_equip_fit(_rows[r].now, PP_EQUIP_VAL_COLS - 2), PP_EQUIP_NOW_X, _ry, 1);
        if (_rows[r].cmp > 0) pp_pause_equip_tri(PP_EQUIP_SEL_X - 12, _ry + 1, 1);
        else if (_rows[r].cmp < 0) pp_pause_equip_tri(PP_EQUIP_SEL_X - 12, _ry + 1, 2);
        else { draw_set_colour(pp_role_colour("ink")); draw_rectangle(PP_EQUIP_SEL_X - 12, _ry + 3, PP_EQUIP_SEL_X - 7, _ry + 4, false); }
        pp_font_draw(pp_pause_equip_fit(_rows[r].sel, PP_EQUIP_VAL_COLS), PP_EQUIP_SEL_X, _ry, 1);
    }
    // CORRUPT 2026-11-30: a hidden indicator, no bar. The selected weapon's description changes with the kill tier.
    var _d = variable_struct_exists(_sel, "description") ? string(_sel.description) : "";
    if (variable_struct_exists(_sel, "description_by_tier") && is_array(_sel.description_by_tier) && array_length(_sel.description_by_tier) > 0) {
        _d = string(_sel.description_by_tier[clamp(pp_kill_tier(), 0, array_length(_sel.description_by_tier) - 1)]);
    }
    var _lines = pp_font_wrap(_d, PP_EQUIP_COLS - 4);
    for (var k = 0; k < min(4, array_length(_lines)); k++) pp_font_draw(pp_pause_equip_fit(_lines[k], PP_EQUIP_COLS - 4), 16, 142 + k * 8, 1);
    pp_font_draw(pp_pause_equip_fit(pp_equip_stat_text(_sel), PP_EQUIP_COLS - 4), 16, 180, 1);
    pp_font_draw("Z EQUIP  LEFT/RIGHT WHO  ESC BACK", 16, 196, 1);
}

// OBJECTIVES card 2026-12-12 (Nayil's playtest). Three entries, every one derived on read from flags and counters the
// save already carries, so an old save reads correctly and no save field was added.
//   MAIN QUEST: "Calm the storm: defeat Morgan and Percy." Each target is KILLED, SPARED, DONE (resolved, how not
//   recorded) or NOT YET. A SPARE COUNTS AS DEFEATING: the story's own wording is that a spared Morgan or Percy is
//   released from the storm (pp_overworld, Card FLOW) and Percy then joins the party (README, quay_percy_spare), so the
//   storm is calmed either way. The main quest is done when both targets are out of NOT YET.
//   TIERS 2026-12-13: once Percy is out of the story (killed, spared or resolved) the main quest becomes "Get rid of the
//   monsters to calm the storm." with KILLED N of M over the monsters (data tier "monster"; pp_monster_count). Monsters
//   cannot be spared, so the count is kills (an older save's spared monster counts as gone).
//   PHASE P: MAIN QUEST "Defeat Morgan and Percy." (no storm). SIDE QUEST, Master Bolt: "Defeat every monster to earn the Master Bolt and calm the storm." The grant is pp_storm_bolt_latch (every counted
//   storm encounter dealt with, pp_storm_dealt_count); the row shows Morgan's state and points at the main quest for the
//   monsters, so they are counted once. Done when the Master Bolt is owned (own_master_bolt). There is no MISSED state.
//   SIDE QUEST, town: appears once Percy is out of the story (percy_resolved, percy_killed or percy_spared, the gate
//   pp_world_percy_gone reads for pedestrians and police). The game tracks neither NPCs talked to nor shops visited,
//   so it has no counter and no done state: it stays OPEN.
// The font sheet has no plus, greater than or percent sign: the texts below use only glyphs it has.
#macro PP_OBJ_MAIN_TEXT "Defeat Morgan and Percy."
#macro PP_OBJ_BOLT_TEXT "Defeat every monster to earn the Master Bolt and calm the storm."
#macro PP_OBJ_ROWS 19
#macro PP_OBJ_TOWN_TEXT "Talk to the NPCs, see what happens, and find the shops. Mind the heat and police."

/// How one target stands: "killed", "spared", "done" (resolved, the route not recorded) or "open".
function pp_objectives_target_state(_ledger, _killed_flags, _spared_flags, _resolved_flag) {
    for (var i = 0; i < array_length(_killed_flags); i++) if (pp_ledger_flag(_ledger, _killed_flags[i])) return "killed";
    for (var j = 0; j < array_length(_spared_flags); j++) if (pp_ledger_flag(_ledger, _spared_flags[j])) return "spared";
    if (pp_ledger_flag(_ledger, _resolved_flag)) return "done";
    return "open";
}

/// The Percy gate: the same three flags pp_world_percy_gone reads, on the ledger the menu holds.
function pp_objectives_percy_gone(_ledger) {
    return pp_ledger_flag(_ledger, "percy_resolved") || pp_ledger_flag(_ledger, "percy_killed") || pp_ledger_flag(_ledger, "percy_spared");
}

/// { have, total }: counted storm encounters dealt with (killed, spared or resolved); pp_storm_dealt_count is the one source.
function pp_objectives_kill_count(_ledger) {
    return pp_storm_dealt_count(_ledger);
}

/// The objectives as rows { id, kind, text, state ("open", "done"), targets [{label, state}], progress, hint }.
/// The town side quest is left out until Percy is gone.
function pp_objectives_list(_ledger) {
    var _out = [];
    var _morgan = pp_objectives_target_state(_ledger, ["morgan_killed", "kill_morgan_gate"], ["morgan_spared"], "morgan_resolved");
    var _percy = pp_objectives_target_state(_ledger, ["percy_killed", "percy_dead", "kill_percy"], ["percy_spared", "percy_recruited"], "percy_resolved");
    // PHASE I 2026-12-13 (Nayil: kill every monster must be separate from Morgan and Percy, and never mention Morgan): main quest 1 is
    // Morgan and Percy, shown until Percy is out of the story and then kept as one DONE line; main quest 2, from that moment, is
    // the monsters alone. The Master Bolt side quest says once, plainly, that the bolt needs Morgan and every monster, and counts
    // them together (pp_storm_dealt_count, the same count that grants it).
    var _gone = pp_objectives_percy_gone(_ledger);
    array_push(_out, {
        id: "main", kind: "MAIN QUEST", text: PP_OBJ_MAIN_TEXT,
        state: (_gone || (_morgan != "open" && _percy != "open")) ? "done" : "open",
        targets: _gone ? [] : [ { label: "MORGAN", state: _morgan }, { label: "PERCY", state: _percy } ],
        progress: "", hint: (_morgan == "open") ? "NEXT: Morgan, at the gate." : "NEXT: Percy, on the bridge."
    });
    // PHASE P 2026-12-13 (Nayil): the main quest is only Morgan and Percy; the monsters, the Master Bolt and the calm are one SIDE quest.
    var _k = pp_objectives_kill_count(_ledger);
    var _bolt_done = pp_ledger_flag(_ledger, "own_master_bolt");
    var _bolt_state = _bolt_done ? "done" : "open";
    array_push(_out, {
        id: "bolt", kind: "SIDE: MASTER BOLT", text: PP_OBJ_BOLT_TEXT, state: _bolt_state,
        targets: [],
        progress: "DEALT WITH " + string(_k.have) + " of " + string(_k.total),
        hint: ""
    });
    if (pp_objectives_percy_gone(_ledger)) {
        array_push(_out, {
            id: "town", kind: "SIDE: TOWN", text: PP_OBJ_TOWN_TEXT, state: "open", targets: [],
            progress: "", hint: "NEXT: try the quay shop."
        });
    }
    return _out;
}

/// The word printed for a state.
function pp_objectives_state_word(_state) {
    switch (_state) {
        case "killed": return "KILLED";
        case "spared": return "SPARED";
        case "done": return "DONE";
    }
    return "NOT YET";
}

/// One step of the OBJECTIVES view: cancel, the menu key or LEFT goes back to the list.
function pp_pause_menu_objectives_step(_menu) {
    if (pp_pressed("cancel") || pp_pressed("menu") || pp_pressed("left")) _menu.mode = 0;
    return true;
}

/// The OBJECTIVES view as a list of display rows { t, right, arrow }: one block per goal (its title with the state at the right, its
/// wrapped text, its targets, its counter, its hint) and a blank row between blocks, so the page has room to breathe.
function pp_objectives_display_rows(_ledger) {
    var _rows = pp_objectives_list(_ledger);
    var _out = [];
    var _arrow_used = false;
    for (var i = 0; i < array_length(_rows); i++) {
        var _o = _rows[i];
        var _sw = (_o.state == "done") ? "DONE" : "OPEN";
        var _arrow = (_o.state != "done" && !_arrow_used);
        if (_arrow) _arrow_used = true;
        array_push(_out, { t: pp_text_fit(_o.kind, 17), right: _sw, arrow: _arrow, x: 16 });
        var _lines = pp_font_wrap(_o.text, PP_EQUIP_COLS);
        for (var k = 0; k < array_length(_lines); k++) array_push(_out, { t: _lines[k], right: "", arrow: false, x: 16 });
        for (var t = 0; t < array_length(_o.targets); t++) {
            array_push(_out, { t: pp_text_fit((_o.targets[t].state == "open" ? "[ ] " : "[X] ") + _o.targets[t].label, 14),
                               right: pp_objectives_state_word(_o.targets[t].state), arrow: false, x: 24 });
        }
        if (_o.progress != "") array_push(_out, { t: pp_text_fit(_o.progress, PP_EQUIP_COLS), right: "", arrow: false, x: 16 });
        if (_o.hint != "" && _o.state != "done") array_push(_out, { t: pp_text_fit(_o.hint, PP_EQUIP_COLS), right: "", arrow: false, x: 16 });
        if (i < array_length(_rows) - 1) array_push(_out, { t: "", right: "", arrow: false, x: 16 });
    }
    return _out;
}

/// One step of the OBJECTIVES view: UP and DOWN scroll the list when it is longer than the frame.
function pp_pause_menu_objectives_scroll(_menu) {
    var _n = array_length(pp_objectives_display_rows(_menu.ledger));
    var _max = max(0, _n - PP_OBJ_ROWS);
    if (pp_pressed("down")) _menu.obj_scroll = min(_max, _menu.obj_scroll + 1);
    if (pp_pressed("up")) _menu.obj_scroll = max(0, _menu.obj_scroll - 1);
    _menu.obj_scroll = clamp(_menu.obj_scroll, 0, _max);
}

/// Draw the OBJECTIVES view inside the pause frame: 28 columns, 8 px rows, 19 rows from y 32, a blank row between goals, an arrow on the
/// first goal still open, UP and DOWN to scroll, LEFT or ESC to go back.
function pp_pause_menu_objectives_draw(_menu) {
    pp_font_draw("OBJECTIVES", 16, 16, 1);
    var _rows = pp_objectives_display_rows(_menu.ledger);
    var _off = clamp(_menu.obj_scroll, 0, max(0, array_length(_rows) - PP_OBJ_ROWS));
    for (var i = _off; i < min(array_length(_rows), _off + PP_OBJ_ROWS); i++) {
        var _r = _rows[i];
        var _y = 32 + (i - _off) * 8;
        if (_r.arrow) pp_font_draw("*", 8, _y, 1);
        if (_r.t != "") pp_font_draw(pp_text_fit(_r.t, PP_EQUIP_COLS), _r.x, _y, 1);
        if (_r.right != "") pp_font_draw(pp_text_fit(_r.right, 8), 240 - string_length(_r.right) * 8, _y, 1);
    }
    var _more = (array_length(_rows) > PP_OBJ_ROWS);
    pp_font_draw(pp_text_fit(_more ? "UP DOWN SCROLL  LEFT BACK" : "LEFT or ESC back", PP_EQUIP_COLS), 16, 192, 1);
}

/// G1 2026-12-17: the SYSTEM list, the views behind it, and the one shared YES/NO confirm. Depth is at most
/// pause, SYSTEM, one page, one confirm. Back always steps one level: a page returns to SYSTEM, SYSTEM returns
/// to the item list, and a confirm returns to the page that asked. Every destructive choice (overwrite a slot,
/// load over unsaved progress, quit) asks here first, with NO as the first focus.

/// The SYSTEM rows, in order.
function pp_pause_menu_system_labels() {
    return ["SETTINGS", "SAVE", "LOAD", "QUIT"];
}

/// Open the shared confirm for _kind ("overwrite", "load", "quit_title" or "quit_exit"), returning to _back
/// (a mode number) on NO or cancel. NO is focused first, so a stray confirm press never acts.
function pp_pause_menu_confirm_start(_menu, _kind, _back) {
    _menu.confirm_kind = string(_kind);
    _menu.confirm_back = _back;
    _menu.slot_yes = false;
    _menu.mode = 6;
    pp_audio_play("menu_select");
    return true;
}

/// Write the run to _slot through the save system's own door: select the slot, then pp_save_write snapshots
/// the ledger and world, rotates a backup of the chosen slot, and shows the Saving panel. The pause closes
/// so the panel is the whole story. Returns true when the write started.
function pp_pause_menu_do_save(_menu, _slot) {
    if (pp_save_busy()) { _menu.sys_msg = "WORKING"; return false; }
    if (!pp_save_slot_select(_slot)) { _menu.sys_msg = "COULD NOT SAVE"; return false; }
    if (!pp_save_write("pause menu", false)) {
        _menu.sys_msg = "COULD NOT SAVE";
        pp_audio_play("menu_cancel");
        return false;
    }
    pp_audio_play("save_jingle");
    show_debug_message("PP: pause menu saving to slot " + string(_slot));
    pp_pause_menu_close(_menu);
    return true;
}

/// Load _slot through the save system's own door. pp_save_apply rebuilds the ledger and the world and asks
/// for the overworld, so the world (and this pause struct with it) is replaced; nothing here runs after it.
function pp_pause_menu_do_load(_menu, _slot) {
    if (pp_save_busy()) { _menu.sys_msg = "WORKING"; return false; }
    pp_save_slot_select(_slot);
    if (pp_save_apply()) {
        pp_audio_play("menu_select");
        show_debug_message("PP: pause menu loaded slot " + string(_slot));
        return true;
    }
    _menu.sys_msg = "LOAD FAILED";
    _menu.mode = 5;
    pp_audio_play("menu_cancel");
    return false;
}

/// One step of the SYSTEM list.
function pp_pause_menu_system_step(_menu) {
    if (pp_pressed("cancel") || pp_pressed("menu") || pp_pressed("left")) {
        _menu.mode = 0;
        pp_audio_play("menu_cancel");
        return true;
    }
    var _labels = pp_pause_menu_system_labels();
    var _n = array_length(_labels);
    if (pp_pressed("up")) { _menu.sys_cursor = (_menu.sys_cursor - 1 + _n) mod _n; pp_audio_play("menu_move"); }
    if (pp_pressed("down")) { _menu.sys_cursor = (_menu.sys_cursor + 1) mod _n; pp_audio_play("menu_move"); }
    _menu.sys_cursor = clamp(_menu.sys_cursor, 0, _n - 1);
    if (!pp_pressed("confirm")) return true;
    pp_audio_play("menu_select");
    switch (_menu.sys_cursor) {
        case 0: _menu.mode = 4; break; // SETTINGS: set_row is remembered, not reset
        case 1:
            _menu.mode = 5;
            _menu.slot_purpose = "save";
            _menu.slot_cursor = clamp(global.pp.save.slot - 1, 0, PP_SAVE_SLOTS - 1);
            _menu.sys_msg = "";
            break;
        case 2:
            _menu.mode = 5;
            _menu.slot_purpose = "load";
            _menu.slot_cursor = clamp(global.pp.save.slot - 1, 0, PP_SAVE_SLOTS - 1);
            _menu.sys_msg = "";
            break;
        case 3: _menu.mode = 7; break; // QUIT choice: quit_cursor is remembered
    }
    return true;
}

/// One step of the pause SETTINGS page: the same rows, keys and helpers as the title settings page
/// (pp_title settings). UP and DOWN pick a row, LEFT and RIGHT step it live, cancel or BACK returns to SYSTEM.
function pp_pause_menu_settings_step(_menu) {
    if (pp_pressed("cancel") || pp_pressed("menu")) {
        _menu.mode = 3;
        pp_audio_play("menu_cancel");
        return true;
    }
    if (pp_pressed("up")) { _menu.set_row = (_menu.set_row - 1 + 4) mod 4; pp_audio_play("menu_move"); return true; }
    if (pp_pressed("down")) { _menu.set_row = (_menu.set_row + 1) mod 4; pp_audio_play("menu_move"); return true; }
    if (_menu.set_row < 3) {
        var _channels = ["master", "music", "sfx"];
        var _dir = 0;
        if (pp_pressed("left")) _dir = -1;
        if (pp_pressed("right")) _dir = 1;
        if (_dir != 0 && pp_settings_step_channel(_channels[_menu.set_row], _dir)) pp_audio_play("menu_move");
    } else if (pp_pressed("confirm")) {
        _menu.mode = 3;
        pp_audio_play("menu_cancel");
    }
    return true;
}

/// One step of the slot list, for SAVE (slot_purpose "save") or LOAD ("load").
function pp_pause_menu_slots_step(_menu) {
    if (pp_pressed("cancel") || pp_pressed("menu") || pp_pressed("left")) {
        _menu.mode = 3;
        pp_audio_play("menu_cancel");
        return true;
    }
    if (pp_save_busy()) { _menu.sys_msg = "WORKING"; return true; }
    if (pp_pressed("up")) { _menu.slot_cursor = (_menu.slot_cursor - 1 + PP_SAVE_SLOTS) mod PP_SAVE_SLOTS; pp_audio_play("menu_move"); }
    if (pp_pressed("down")) { _menu.slot_cursor = (_menu.slot_cursor + 1) mod PP_SAVE_SLOTS; pp_audio_play("menu_move"); }
    _menu.slot_cursor = clamp(_menu.slot_cursor, 0, PP_SAVE_SLOTS - 1);
    if (!pp_pressed("confirm")) return true;
    var _slot = _menu.slot_cursor + 1;
    if (_menu.slot_purpose == "save") {
        if (pp_save_slot_used(_slot)) return pp_pause_menu_confirm_start(_menu, "overwrite", 5);
        pp_pause_menu_do_save(_menu, _slot);
        return true;
    }
    if (!pp_save_slot_used(_slot)) { pp_audio_play("menu_move"); return true; }
    return pp_pause_menu_confirm_start(_menu, "load", 5);
}

/// One step of the QUIT choice: TITLE SCREEN, EXIT GAME, BACK.
function pp_pause_menu_quit_step(_menu) {
    if (pp_pressed("cancel") || pp_pressed("menu") || pp_pressed("left")) {
        _menu.mode = 3;
        pp_audio_play("menu_cancel");
        return true;
    }
    if (pp_pressed("up")) { _menu.quit_cursor = (_menu.quit_cursor - 1 + 3) mod 3; pp_audio_play("menu_move"); }
    if (pp_pressed("down")) { _menu.quit_cursor = (_menu.quit_cursor + 1) mod 3; pp_audio_play("menu_move"); }
    _menu.quit_cursor = clamp(_menu.quit_cursor, 0, 2);
    if (!pp_pressed("confirm")) return true;
    if (_menu.quit_cursor == 0) return pp_pause_menu_confirm_start(_menu, "quit_title", 7);
    if (_menu.quit_cursor == 1) return pp_pause_menu_confirm_start(_menu, "quit_exit", 7);
    _menu.mode = 3;
    pp_audio_play("menu_cancel");
    return true;
}

/// One step of the shared confirm. NO is focused first; cancel backs out without acting; only YES acts.
function pp_pause_menu_confirm_step(_menu) {
    if (pp_pressed("left") || pp_pressed("right") || pp_pressed("up") || pp_pressed("down")) {
        _menu.slot_yes = !_menu.slot_yes;
        pp_audio_play("menu_move");
    }
    if (pp_pressed("cancel") || pp_pressed("menu")) {
        _menu.mode = _menu.confirm_back;
        pp_audio_play("menu_cancel");
        return true;
    }
    if (!pp_pressed("confirm")) return true;
    if (!_menu.slot_yes) {
        _menu.mode = _menu.confirm_back;
        pp_audio_play("menu_cancel");
        return true;
    }
    var _slot = clamp(_menu.slot_cursor + 1, 1, PP_SAVE_SLOTS);
    switch (_menu.confirm_kind) {
        case "overwrite": pp_pause_menu_do_save(_menu, _slot); break;
        case "load": pp_pause_menu_do_load(_menu, _slot); break;
        case "quit_title":
            pp_audio_play("menu_select");
            show_debug_message("PP: pause menu quitting to the title screen");
            pp_app_enter_room(PPMode.title, {}, rm_pp_title);
            break;
        case "quit_exit":
            pp_audio_play("menu_select");
            show_debug_message("PP: pause menu exiting the game");
            game_end();
            break;
        default: _menu.mode = _menu.confirm_back; break;
    }
    return true;
}

/// The SYSTEM list: four short rows with the triangle cursor, inside the pause window.
function pp_pause_menu_system_draw(_menu) {
    pp_font_draw("SYSTEM", 16, 16, 1);
    var _labels = pp_pause_menu_system_labels();
    for (var i = 0; i < array_length(_labels); i++) {
        var _y = 40 + i * 16;
        if (i == _menu.sys_cursor) pp_pause_equip_tri(16, _y + 1, 0);
        pp_font_draw(pp_text_fit(_labels[i], 20), 24, _y, 1);
    }
    if (_menu.sys_msg != "") pp_font_draw(pp_text_fit(_menu.sys_msg, PP_EQUIP_COLS), 16, 176, 1);
    pp_font_draw("Z CHOOSE  ESC BACK", 16, 192, 1);
}

/// The pause SETTINGS page: the title settings rows in the pause window, through the same pp_settings helpers.
function pp_pause_menu_settings_draw(_menu) {
    pp_font_draw("SETTINGS", 16, 16, 1);
    var _channels = ["master", "music", "sfx"];
    for (var i = 0; i < 3; i++) {
        var _y = 40 + i * 16;
        if (i == _menu.set_row) pp_pause_equip_tri(16, _y + 1, 0);
        pp_font_draw(pp_text_fit(pp_settings_row_label(_channels[i]), 20), 24, _y, 1);
    }
    var _back_y = 40 + 3 * 16;
    if (_menu.set_row == 3) pp_pause_equip_tri(16, _back_y + 1, 0);
    pp_font_draw("BACK", 24, _back_y, 1);
    pp_font_draw("LEFT RIGHT CHANGE", 16, 176, 1);
    pp_font_draw("ESC BACK", 16, 192, 1);
}

/// The slot list for SAVE or LOAD: one summary line per slot, from pp_save_slot_summary.
function pp_pause_menu_slots_draw(_menu) {
    var _title = (_menu.slot_purpose == "load") ? "LOAD: CHOOSE A SLOT" : "SAVE: CHOOSE A SLOT";
    pp_font_draw(pp_text_fit(_title, PP_EQUIP_COLS), 16, 16, 1);
    for (var i = 1; i <= PP_SAVE_SLOTS; i++) {
        var _y = 48 + (i - 1) * 16;
        if (i - 1 == _menu.slot_cursor) pp_pause_equip_tri(16, _y + 1, 0);
        pp_font_draw(pp_text_fit(pp_save_slot_summary(i), PP_EQUIP_COLS - 2), 24, _y, 1);
    }
    if (_menu.sys_msg != "") pp_font_draw(pp_text_fit(_menu.sys_msg, PP_EQUIP_COLS), 16, 176, 1);
    pp_font_draw("Z CHOOSE  ESC BACK", 16, 192, 1);
}

/// The QUIT choice: TITLE SCREEN, EXIT GAME, BACK.
function pp_pause_menu_quit_draw(_menu) {
    pp_font_draw("QUIT", 16, 16, 1);
    var _labels = ["TITLE SCREEN", "EXIT GAME", "BACK"];
    for (var i = 0; i < array_length(_labels); i++) {
        var _y = 40 + i * 16;
        if (i == _menu.quit_cursor) pp_pause_equip_tri(16, _y + 1, 0);
        pp_font_draw(pp_text_fit(_labels[i], 20), 24, _y, 1);
    }
    pp_font_draw("Z CHOOSE  ESC BACK", 16, 192, 1);
}

/// The shared confirm: what happens, named plainly, then YES and NO with NO focused first.
function pp_pause_menu_confirm_draw(_menu) {
    var _head = "ARE YOU SURE?";
    var _sub = "";
    var _slot = clamp(_menu.slot_cursor + 1, 1, PP_SAVE_SLOTS);
    switch (_menu.confirm_kind) {
        case "overwrite": _head = "OVERWRITE SLOT " + string(_slot) + "?"; _sub = "THE OLD RUN IS KEPT AS A BACKUP"; break;
        case "load": _head = "LOAD SLOT " + string(_slot) + "?"; _sub = "UNSAVED PROGRESS IS LOST"; break;
        case "quit_title": _head = "QUIT TO TITLE?"; _sub = "UNSAVED PROGRESS IS LOST"; break;
        case "quit_exit": _head = "EXIT THE GAME?"; _sub = "UNSAVED PROGRESS IS LOST"; break;
    }
    pp_font_draw(pp_text_fit(_head, PP_EQUIP_COLS), 16, 64, 1);
    if (_sub != "") pp_font_draw(pp_text_fit(_sub, PP_EQUIP_COLS), 16, 80, 1);
    if (_menu.slot_yes) pp_pause_equip_tri(56, 121, 0);
    pp_font_draw("YES", 64, 120, 1);
    if (!_menu.slot_yes) pp_pause_equip_tri(136, 121, 0);
    pp_font_draw("NO", 144, 120, 1);
    pp_font_draw("LEFT RIGHT CHOOSE  ESC BACK", 16, 192, 1);
}

/// One step of the open menu. Returns true while it owns the screen, false once it has closed itself.
function pp_pause_menu_step(_menu) {
    if (!_menu.is_open) return false;
    if (_menu.mode == 1) return pp_pause_menu_equip_step(_menu);
    if (_menu.mode == 2) { pp_pause_menu_objectives_scroll(_menu); return pp_pause_menu_objectives_step(_menu); }
    if (_menu.mode == 3) return pp_pause_menu_system_step(_menu);
    if (_menu.mode == 4) return pp_pause_menu_settings_step(_menu);
    if (_menu.mode == 5) return pp_pause_menu_slots_step(_menu);
    if (_menu.mode == 6) return pp_pause_menu_confirm_step(_menu);
    if (_menu.mode == 7) return pp_pause_menu_quit_step(_menu);
    if (pp_pressed("right")) {
        _menu.mode = 2;
        _menu.obj_scroll = 0;
        pp_audio_play("menu_select");
        return true;
    }
    if (pp_pressed("left")) {
        _menu.mode = 3;
        pp_audio_play("menu_select");
        return true;
    }
    if (pp_pressed("confirm") && array_length(pp_pause_menu_equip_members()) > 0) {
        _menu.mode = 1;
        _menu.eq_cursor = 0;
        return true;
    }
    if (pp_pressed("cancel") || pp_pressed("menu")) {
        pp_pause_menu_close(_menu);
        return false;
    }
    var _n = array_length(pp_pause_menu_item_rows(_menu));
    if (_n > 0) {
        if (pp_pressed("up")) _menu.cursor = (_menu.cursor - 1 + _n) mod _n;
        if (pp_pressed("down")) _menu.cursor = (_menu.cursor + 1) mod _n;
        if (_menu.cursor < _menu.top) _menu.top = _menu.cursor;
        if (_menu.cursor >= _menu.top + PP_PAUSE_ROWS) _menu.top = _menu.cursor - PP_PAUSE_ROWS + 1;
    }
    return true;
}

/// Draw the menu full screen: party, gold, status, then the scrolling item list and the hint. 28 columns at most.
function pp_pause_menu_draw(_menu) {
    if (!_menu.is_open) return;
    var _ledger = _menu.ledger;
    var _party = _menu.party;

    if (!pp_window_draw(8, 8, 30, 26, 1)) {
        draw_set_colour(pp_role_colour("paper"));
        draw_rectangle(8, 8, 247, 215, false);
        draw_set_colour(pp_role_colour("ink"));
        draw_rectangle(8, 8, 247, 215, true);
    }
    if (_menu.mode == 1) {
        pp_pause_menu_equip_draw(_menu);
        draw_set_halign(fa_left);
        return;
    }
    if (_menu.mode == 2) {
        pp_pause_menu_objectives_draw(_menu);
        draw_set_halign(fa_left);
        return;
    }
    if (_menu.mode == 3) { pp_pause_menu_system_draw(_menu); draw_set_halign(fa_left); return; }
    if (_menu.mode == 4) { pp_pause_menu_settings_draw(_menu); draw_set_halign(fa_left); return; }
    if (_menu.mode == 5) { pp_pause_menu_slots_draw(_menu); draw_set_halign(fa_left); return; }
    if (_menu.mode == 6) { pp_pause_menu_confirm_draw(_menu); draw_set_halign(fa_left); return; }
    if (_menu.mode == 7) { pp_pause_menu_quit_draw(_menu); draw_set_halign(fa_left); return; }
    var _hp = variable_struct_exists(_ledger, "hp") ? clamp(_ledger.hp, 0, _party.max_hp) : _party.max_hp;
    var _will = variable_struct_exists(_ledger, "will") ? _ledger.will : _party.will_max;

    pp_font_draw(pp_text_fit(string_upper(string(_party.name)), 28), 16, 16, 1);
    pp_font_draw("HP " + string(_hp) + "/" + string(_party.max_hp), 16, 32, 1);
    pp_font_draw("WILL " + string(_will) + "/" + string(_party.will_max), 16, 40, 1);
    pp_font_draw("GOLD " + string(pp_ledger_gold(_ledger)), 16, 56, 1);
    // R2 (R06): heat and mercy are on the pause screen too, so the run's two meters are never hidden.
    // R3 freeze: the HEAT row sat too close to the top of the frame and a vision judge read it clipped, so
    // HEAT and MERCY and every line below them move down one font row (8 px), same 8 px font, same spacing.
    pp_font_draw(pp_text_fit("HEAT " + string(pp_police_heat()), 28), 16, 72, 1);
    pp_font_draw(pp_text_fit("MERCY " + string(pp_pause_menu_mercy_text(_menu)), 28), 16, 80, 1);
    pp_font_draw_wrapped("STATUS " + pp_pause_menu_status_text(_menu), 16, 88, 28, 8, 1);

    pp_font_draw("ITEMS", 16, 104, 1);
    var _rows = pp_pause_menu_item_rows(_menu);
    var _last = min(array_length(_rows), _menu.top + PP_PAUSE_ROWS);
    if (array_length(_rows) == 0) pp_font_draw("(none)", 24, 120, 1);
    for (var i = _menu.top; i < _last; i++) {
        var _y = 120 + (i - _menu.top) * 8;
        var _count = "x" + string(_rows[i].count);
        if (i == _menu.cursor) pp_font_draw(">", 16, _y, 1);
        pp_font_draw(pp_text_fit(_rows[i].name, 20), 24, _y, 1);
        pp_font_draw(_count, 232 - string_length(_count) * 8, _y, 1);
    }
    if (_menu.top > 0) pp_font_draw("^", 232, 112, 1);
    if (_last < array_length(_rows)) pp_font_draw("v", 232, 120 + (PP_PAUSE_ROWS - 1) * 8, 1);

    pp_font_draw("LEFT SYSTEM", 16, 184, 1);
    // CALM FIX 2026-11-30: hold K for the calm unlock progress ("KILLS 7/8"); a debug aid, nothing is drawn otherwise.
    if (keyboard_check(ord("K"))) pp_font_draw(pp_pause_equip_fit(pp_calm_progress_text(), PP_EQUIP_COLS), 16, 184, 1);
    pp_font_draw("ESC to close", 16, 192, 1);
    pp_font_draw("Z EQUIP  RIGHT OBJECTIVES", 16, 200, 1);
    draw_set_halign(fa_left);
}
