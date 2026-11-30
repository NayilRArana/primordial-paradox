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
        party: undefined
    };
}

/// Open the menu on a ledger and a party row (data\characters\party.json characters[0]).
function pp_pause_menu_open(_menu, _ledger, _party) {
    _menu.is_open = true;
    _menu.cursor = 0;
    _menu.top = 0;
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

/// One step of the open menu. Returns true while it owns the screen, false once it has closed itself.
function pp_pause_menu_step(_menu) {
    if (!_menu.is_open) return false;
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
    var _hp = variable_struct_exists(_ledger, "hp") ? clamp(_ledger.hp, 0, _party.max_hp) : _party.max_hp;
    var _will = variable_struct_exists(_ledger, "will") ? _ledger.will : _party.will_max;

    pp_font_draw(string_copy(string_upper(string(_party.name)), 1, 28), 16, 16, 1);
    pp_font_draw("HP " + string(_hp) + "/" + string(_party.max_hp), 16, 32, 1);
    pp_font_draw("WILL " + string(_will) + "/" + string(_party.will_max), 16, 40, 1);
    pp_font_draw("GOLD " + string(pp_ledger_gold(_ledger)), 16, 56, 1);
    pp_font_draw_wrapped("STATUS " + pp_pause_menu_status_text(_menu), 16, 72, 28, 8, 1);

    pp_font_draw("ITEMS", 16, 96, 1);
    var _rows = pp_pause_menu_item_rows(_menu);
    var _last = min(array_length(_rows), _menu.top + PP_PAUSE_ROWS);
    if (array_length(_rows) == 0) pp_font_draw("(none)", 24, 112, 1);
    for (var i = _menu.top; i < _last; i++) {
        var _y = 112 + (i - _menu.top) * 8;
        var _count = "x" + string(_rows[i].count);
        if (i == _menu.cursor) pp_font_draw(">", 16, _y, 1);
        pp_font_draw(string_copy(_rows[i].name, 1, 20), 24, _y, 1);
        pp_font_draw(_count, 232 - string_length(_count) * 8, _y, 1);
    }
    if (_menu.top > 0) pp_font_draw("^", 232, 104, 1);
    if (_last < array_length(_rows)) pp_font_draw("v", 232, 112 + (PP_PAUSE_ROWS - 1) * 8, 1);

    pp_font_draw("ESC to close", 16, 192, 1);
    draw_set_halign(fa_left);
}
