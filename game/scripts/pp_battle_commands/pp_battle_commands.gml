/// pp_battle_commands: the five entry battle menu (spec 07 table and rule 1).
/// An entry is a record with an id, a label and an enabled test that returns the reason it is refused. The menu draws
/// the reason, so a disabled entry never silently does nothing.
/// Provenance: knowledge\PROVENANCE.md, entry "battle state machine and turn loop", written before the notice of
/// 2026-10-19 and re-confirmed by the clean-room re-review of the same date. The table is spec 07's five entries; the
/// enable test that returns a reason string is our own shape.

/// The command list, in cursor order.
function pp_command_table() {
    return [
        { id: PPCommand.fight, key: "fight", label: "FIGHT" },
        { id: PPCommand.power, key: "power", label: "POWER" },
        { id: PPCommand.talk,  key: "talk",  label: "TALK"  },
        { id: PPCommand.spare, key: "spare", label: "SPARE" },
        { id: PPCommand.item,  key: "item",  label: "ITEM"  },
        { id: PPCommand.equip, key: "equip", label: "EQUIP" }
    ];
}

/// Enabled test. Returns {enabled, reason}. reason is drawn in the second ink when enabled is false.
function pp_command_state(_battle, _cmd) {
    var _reason = "";

    switch (_cmd) {
        case PPCommand.fight:
            return { enabled: true, reason: "" };

        case PPCommand.power:
            if (array_length(_battle.actor.powers) == 0) _reason = "no power. none taken";
            else if (_battle.actor.will <= 0) _reason = "no will left";
            if (_reason != "") return { enabled: false, reason: _reason };
            return { enabled: true, reason: "" };

        case PPCommand.talk:
            if (!pp_battle_has_talk(_battle)) _reason = "it is not listening";
            if (_reason != "") return { enabled: false, reason: _reason };
            return { enabled: true, reason: "" };

        case PPCommand.spare:
            // TIERS 2026-12-13: a monster always has to be killed. No spare entry, not even the story exit.
            if (pp_encounter_is_monster(_battle.encounter)) return { enabled: false, reason: "it will not stop" };
            // Card t_905a18ce (F1): a SPARE the enemy refuses inside its interrupt gate is the story exit (spec 18
            // section 4 rule 4), so the press has to LIVE in that window. Disabling the entry on the spare gate alone
            // made every hp from the interrupt threshold down to the spare line a press that never arrived: spare is
            // accepted at 25 percent of 120 (30 hp) and the gate is 40 percent (48 hp), so 31 hp to 48 hp was dead.
            if (pp_battle_interrupt_ready(_battle)) return { enabled: true, reason: "" };

            // Card t_905a18ce (F4): the encounter row may refuse this entry on a route (`spare_refuses_on_route`,
            // spec 07 line 33 and spec 10's genocide row). The field is read HERE, where every other refusal is read,
            // so the menu draws the reason and the director never has to answer a press the data refused. The route
            // itself is derived, never stored (spec 10 rule 7, pp_battle_route_name).
            if (pp_battle_spare_route_refused(_battle)) _reason = "mercy is off duty";
            else if (!pp_battle_spare_allowed(_battle)) _reason = "it is not ready";
            // Card THREE-BATTLES: the enemy row may word the gentle refusal (spare_refusal in data).
            if (_reason == "it is not ready") _reason = pp_battle_spare_refusal(_battle);
            if (_reason != "") return { enabled: false, reason: _reason };
            return { enabled: true, reason: "" };

        case PPCommand.item:
            if (pp_battle_usable_item_count(_battle) <= 0) _reason = "pockets empty";
            if (_reason != "") return { enabled: false, reason: _reason };
            return { enabled: true, reason: "" };

        case PPCommand.equip:
            // Equip from the battle menu (2026-12-01): live when the active member owns a second weapon to hold.
            if (array_length(pp_battle_equip_list(_battle)) < 2) _reason = pp_equip_ui_text("refused", "nothing else to hold");
            if (_reason != "") return { enabled: false, reason: _reason };
            return { enabled: true, reason: "" };
    }
    return { enabled: false, reason: "unknown" };
}

/// Move the cursor by one and wrap. Disabled entries are not skipped: the player must be able to see why (spec 07
/// rule 1), so only the reason is drawn, and the cursor still lands on them.
function pp_command_move(_battle, _dir) {
    // Playtest fix 2026-11-25: the menu draws two columns, so UP and DOWN walk the rows of the cursor's own column
    // (a step of two), wrapping inside that column. The old step of one jumped across columns and felt random.
    var _n = array_length(pp_command_table());
    var _col = _battle.cursor mod 2;
    var _rows = ((_n - 1 - _col) div 2) + 1;
    var _row = _battle.cursor div 2;
    _row = ((_row + _dir) mod _rows + _rows) mod _rows;
    _battle.cursor = _row * 2 + _col;
    _battle.cursor_note = "";
    pp_audio_play("menu_move");
    return _battle.cursor;
}

/// LEFT and RIGHT: cross to the other column of the same row (the menu is two columns wide). A row with no partner
/// keeps the cursor where it is.
function pp_command_move_h(_battle, _dir) {
    var _n = array_length(pp_command_table());
    var _to = _battle.cursor + ((_battle.cursor mod 2 == 0) ? 1 : -1);
    if (_to >= 0 && _to < _n) {
        _battle.cursor = _to;
        _battle.cursor_note = "";
        pp_audio_play("menu_move");
    }
    return _battle.cursor;
}

/// The entry under the cursor.
function pp_command_current(_battle) {
    var _t = pp_command_table();
    return _t[_battle.cursor];
}

/// The label plus, when refused, a short plain note. Used by the director's menu drawing.
function pp_command_label(_battle, _entry) {
    var _state = pp_command_state(_battle, _entry.id);
    if (_state.enabled) return _entry.label;
    return _entry.label + "  (" + _state.reason + ")";
}

/// Card THREE-BATTLES: the gentle refusal a SPARE press gets before its condition is met. The enemy row's spare_refusal
/// first, the old plain words second. It is a reason drawn in the menu, so the press never advances the turn.
function pp_battle_spare_refusal(_battle) {
    var _enemy = _battle.enemy;
    if (is_struct(_enemy) && variable_struct_exists(_enemy, "spare_refusal") && is_string(_enemy.spare_refusal) && _enemy.spare_refusal != "") return _enemy.spare_refusal;
    return "it is not ready";
}
