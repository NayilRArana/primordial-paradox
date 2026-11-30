/// pp_battle_director: one turn based fight as an explicit state machine (spec 07).
/// All numbers come from data\ or pp_config. The director never spawns hazards itself: it hands the pattern to
/// pp_dodge_arena and waits (spec 07 rule 7).
/// Provenance: knowledge\PROVENANCE.md, entry "battle state machine and turn loop".

/// Build a fight. party is one character entry from data\characters\party.json, enemy and encounter are data entries.
function pp_battle_new(_encounter, _enemy, _party, _ledger) {
    var _hp = _party.max_hp;
    if (variable_struct_exists(_ledger, "hp")) _hp = _ledger.hp;

    // A new fight starts with a clean exit record (spec 10 rule 6). The run's counters above it are untouched.
    pp_ledger_begin_fight(_ledger);

    var _battle = {
        encounter: _encounter,
        enemy: _enemy,
        actor: {
            id: _party.id,
            name: _party.name,
            hp: _hp,
            max_hp: _party.max_hp,
            power_multiplier: _party.power_multiplier,
            will: _party.will_max,
            will_max: _party.will_max,
            powers: pp_battle_saved_powers(_ledger, _party),
            items: pp_battle_start_items(_party, _ledger),
            // Card PP-KNIFE: the row the party's own data names as its weapon, resolved once at the top of the fight
            // from data/items.json. Undefined when the party names none, and the director then prints its plain line.
            weapon: pp_battle_weapon(_party)
        },
        ledger: _ledger,
        phase: PPBattlePhase.intro,
        phase_steps: 0,
        turn: 0,
        cursor: PPCommand.fight,
        cursor_note: "",
        cursor_note_steps: 0,
        action: PPCommand.fight,
        bar_pos: 0,
        bar_dir: 1,
        bar_steps: 0,
        power: 0,
        messages: undefined,
        after_message: "",
        trust: 0,
        enemy_hp: _enemy.max_hp,
        // Spec 18 section 1: the enemy's phases are the fight's shape, and they are data. The pool, the attack range
        // and the TALK set start from the enemy row and only ever change through pp_battle_enemy_phase_sync, which
        // reads a row's fields and nothing else. No field here is chosen by the enemy's id: an enemy with no phases
        // list keeps its own patterns, attack and talk dialogue for the whole fight, and a boss with four rows gets
        // four crossings from the same code.
        enemy_phase: 0,
        pattern_pool: pp_battle_pattern_pool(_enemy),
        attack_range: _enemy.attack,
        talk_set: "",
        // Card R30 (spec 19 sections 2 to 11): the baked talk of this fight. talk_mercy is the meter the effect enum
        // moves; talk_stage is "" or "options", the panel the menu phase draws instead of the command list; talk_hint
        // is the line under the box that Q9 puts there. trust above stays the spare gate spec 07 defines and this
        // card does not change it: three talks still reach SPARE whether the bake answers or the card pool does.
        talk_mercy: 0,
        talk_stage: "",
        talk_options: [],
        talk_cursor: 0,
        talk_delta: 0,
        talk_effect: "none",
        talk_mood: "guarded",
        talk_hint: "",
        talk_reply: false,
        talk_last_effect: "none",
        // Card t_ee178652 (W2 LIVE-TALK): the fifth TALK entry's own state, in one place. live_stage is "" (closed),
        // "entry" (the box is up), "listen" (recording) or "wait" (a request is out); live_text is the line being
        // built; live_tries counts free text tries this battle and closes the entry at the data file's cap;
        // live_source is where the last answer came from, which is the label the debug line and the debug overlay
        // print. Declared by pp_talk_live_state_init in pp_battle_new below rather than written here, so the module
        // that owns the names owns the list.
        phase_line: "",
        arena: undefined,
        attack_value: 0,
        popup_value: 0,
        popup_steps: 0,
        result: PPResult.none,
        recorded: false,
        // FINAL-SCOPE D3: the kill's disintegration. dissolve_lines is the closing board it hands over to.
        // FINAL-SCOPE D2: FIGHT rotates through the party. striker is the slot swinging now (-1 between swings) and
        // fight_count how many FIGHTs have resolved, so the first FIGHT is the first member's weapon, the next the second's.
        striker: -1,
        fight_count: 0,
        // FINAL-SCOPE 2026-11-03 (playtest): the party acts in order. active is the slot whose command is being
        // chosen; it passes through every slot each round, and the enemy answers after the last one.
        active: 0,
        sub_stage: "",
        // Item kinds and status effects (2026-11-24): the item row the ITEM list is on, and the effect instances each
        // side carries ({ id, name, turns_left }). Both start empty, so a fight with no effect plays as it always did.
        item_cursor: 0,
        actor_effects: [],
        enemy_effects: [],
        power_anim: "",
        mercy_popup: 0,
        popup_enemy: false,
        mercy_popup_steps: 0,
        dissolve_active: false,
        dissolve_steps: 0,
        dissolve_lines: [],
        defeated: false,
        // Card BATTLE-FULL (2026-10-27): hit feedback and the ACT effect. hurt_flash and shake count down from the step
        // the marker is hit; skip_enemy_turn is set by a TALK option whose enemy row says skip_turn (act_responses).
        hurt_flash: 0,
        shake: 0,
        skip_enemy_turn: false,
        // Card R27 (spec 07 acceptance 4, spec 11 rule 5): the game over. A defeat never becomes PPBattlePhase.ended
        // by itself. The result phase holds the fade to black, then the game over frame, then the two ways out.
        // gameover_choice is "" while the screen waits, "wait" while the save read is in flight, "continue" once the
        // save has been put back, and "title" once the room move has been asked for. A choice that is already made
        // is never taken again, which is what keeps the screen still during the app's own fade.
        gameover_cursor: 0,
        gameover_choice: "",
        gameover_note: "",
        gameover_note_steps: 0,
        gameover_pixel_rows: 0,
        // Card R48: the strip this fight draws on, resolved once at build time by pp_battle_bg_name, and a flag so
        // a build that is missing the art says so once instead of every step.
        bg_name: "",
        bg_missing_said: false,
        // Card t_4275136f: the same courtesy for the enemy's own sheet, which is looked up in the art index by the
        // enemy row's id at draw time rather than cached here, because the index is the build's, not the fight's.
        enemy_art_said: false,
        rng: pp_rng_new(_encounter.seed)
    };

    _battle.bg_name = pp_battle_bg_name(_battle);
    if (variable_struct_exists(_enemy, "talk_dialogue")) _battle.talk_set = _enemy.talk_dialogue;
    pp_talk_live_state_init(_battle);
    pp_battle_strike_ready(_battle);

    pp_battle_phase_set(_battle, PPBattlePhase.intro);
    // Card t_8dcd842f: the readout's first line, so a recording's log carries "HP 20/20" at fight start without
    // reading a pixel, and every later line can be compared with it.
    pp_battle_hud_refresh(_battle, "fight start");
    return _battle;
}

/// The enemy's own patterns list is phase 1's pool (spec 18 section 1). A crossing appends to this copy, never to the
/// data row, so a second fight against the same enemy starts from the same pool.
function pp_battle_pattern_pool(_enemy) {
    var _out = [];
    if (!variable_struct_exists(_enemy, "patterns") || !is_array(_enemy.patterns)) return _out;
    for (var i = 0; i < array_length(_enemy.patterns); i++) array_push(_out, _enemy.patterns[i]);
    return _out;
}

/// The phase rows, or an empty list. At most four by the checker (PHASE_ROWS_MAX). Nothing here reads an enemy id.
function pp_battle_enemy_phases(_enemy) {
    if (variable_struct_exists(_enemy, "phases") && is_array(_enemy.phases)) return _enemy.phases;
    return [];
}

/// Spec 18 section 1: a row is entered when hp * 100 <= hp_at_or_below * max_hp, in integers only, so the crossing
/// lands on the same hp on every machine and halving max_hp in data moves every band with it. This is the only
/// threshold comparison in the director.
function pp_battle_enemy_phase_reached(_battle, _row) {
    return (_battle.enemy_hp * 100 <= _row.hp_at_or_below * _battle.enemy.max_hp);
}

/// Apply every crossing the current hp has reached, in data order, once each. The pool only grows, the attack only
/// moves to the row's own range, the TALK set only changes when the row names one, and the row's line is queued for
/// pp_battle_after_message to play once before the enemy's turn. Called from pp_battle_hurt_enemy, which is the only
/// place enemy hp moves.
function pp_battle_enemy_phase_sync(_battle) {
    var _rows = pp_battle_enemy_phases(_battle.enemy);
    while (_battle.enemy_phase < array_length(_rows)) {
        var _row = _rows[_battle.enemy_phase];
        if (!pp_battle_enemy_phase_reached(_battle, _row)) break;
        _battle.enemy_phase += 1;
        array_push(_battle.pattern_pool, _row.pattern_id);
        if (variable_struct_exists(_row, "attack")) _battle.attack_range = _row.attack;
        if (variable_struct_exists(_row, "talk_set")) _battle.talk_set = _row.talk_set;
        if (variable_struct_exists(_row, "line_id")) _battle.phase_line = _row.line_id;
    }
    return _battle;
}

/// Powers carry over from the ledger once they are earned. Card THREE-BATTLES (2026-11-01): a party row may also name
/// starting_powers (ids in data\powers.json). A fight uses them while the ledger holds none, so POWER works in every fight.
function pp_battle_saved_powers(_ledger, _party) {
    if (variable_struct_exists(_ledger, "powers") && is_array(_ledger.powers) && array_length(_ledger.powers) > 0) return _ledger.powers;
    var _out = [];
    if (is_struct(_party) && variable_struct_exists(_party, "starting_powers") && is_array(_party.starting_powers)) {
        for (var i = 0; i < array_length(_party.starting_powers); i++) {
            var _id = _party.starting_powers[i];
            if (variable_struct_exists(global.pp_data.power_by_id, _id)) array_push(_out, global.pp_data.power_by_id[$ _id]);
        }
    }
    return _out;
}

/// Starting items come from party data, expanded to one record per copy so using one is one array delete.
function pp_battle_start_items(_party, _ledger) {
    var _out = [];
    if (variable_struct_exists(_ledger, "items") && array_length(_ledger.items) > 0) return _ledger.items;
    if (!variable_struct_exists(_party, "starting_items")) return _out;

    var _start = _party.starting_items;
    for (var i = 0; i < array_length(_start); i++) {
        var _ref = _start[i];
        var _item = pp_data_find(global.pp_data.items.items, _ref.id);
        if (is_undefined(_item)) continue;
        for (var n = 0; n < _ref.count; n++) {
            array_push(_out, _item);
        }
    }
    return _out;
}

// ---------------------------------------------------------------------------------------------------------------
// Card PP-KNIFE (t_503707c8): what the party's hand is holding. One id in data\characters\party.json names one row
// of data\items.json, and every reader (the attack line, the damage line, the menu row, the sheet and its frames)
// takes it from there. The name is never written in GML, so renaming the knife is a data edit and nothing else.

/// The item row the party's data names as its weapon, or undefined. Undefined is the honest answer for a party with
/// no weapon field, for a build with no items index, and for an id that names something that is not a weapon, so a
/// fight with no knife is a fight that prints its plain line instead of an empty box.
function pp_battle_weapon(_party) {
    if (!is_struct(_party)) return undefined;
    if (!variable_struct_exists(_party, "weapon")) return undefined;
    if (!variable_global_exists("pp")) return undefined;
    if (!is_struct(global.pp)) return undefined;
    if (!variable_struct_exists(global.pp, "data") || !is_struct(global.pp.data)) return undefined;
    if (!variable_struct_exists(global.pp.data, "item_by_id")) return undefined;
    var _by = global.pp.data.item_by_id;
    if (!is_struct(_by)) return undefined;
    var _id = string(_party.weapon);
    if (_id == "") return undefined;
    if (!variable_struct_exists(_by, _id)) return undefined;
    var _row = _by[$ _id];
    if (!is_struct(_row)) return undefined;
    if (!variable_struct_exists(_row, "kind") || string(_row.kind) != "weapon") return undefined;
    return _row;
}

// ---------------------------------------------------------------------------------------------------------------
// FINAL-SCOPE D2 (2026-11-03): every party member holds a signature weapon and FIGHT rotates through them. The weapon
// rows are data (data/items.json, kind weapon, `wielder` = the member's sheet id), so no member or weapon is named here.

/// The weapon row whose wielder is this member id, or undefined.
function pp_battle_member_weapon(_member) {
    if (!variable_global_exists("pp") || !is_struct(global.pp)) return undefined;
    if (!variable_struct_exists(global.pp, "data") || !is_struct(global.pp.data)) return undefined;
    if (!variable_struct_exists(global.pp.data, "item_by_id") || !is_struct(global.pp.data.item_by_id)) return undefined;
    var _by = global.pp.data.item_by_id;
    var _names = variable_struct_get_names(_by);
    for (var i = 0; i < array_length(_names); i++) {
        var _row = _by[$ _names[i]];
        if (!is_struct(_row) || !variable_struct_exists(_row, "wielder")) continue;
        if (!variable_struct_exists(_row, "kind") || string(_row.kind) != "weapon") continue;
        if (string(_row.wielder) == string(_member)) return _row;
    }
    return undefined;
}

/// The party slot that swings on the next FIGHT, or -1 when the party column has no members.
function pp_battle_next_striker(_battle) {
    var _n = array_length(pp_battle_party_slots());
    if (_n <= 0) return -1;
    return clamp(_battle.active, 0, _n - 1);
}

/// The member whose command is being chosen, as the layout's slot (id, name, ...), or undefined.
function pp_battle_active_slot(_battle) {
    var _i = pp_battle_next_striker(_battle);
    if (_i < 0) return undefined;
    return pp_battle_party_slots()[_i];
}

/// Pass the turn to the next member. Returns true while another member still has to choose this round; at the end of
/// the round the order starts over at the first member and the enemy answers.
function pp_battle_member_advance(_battle) {
    var _n = array_length(pp_battle_party_slots());
    if (_n <= 1) return false;
    if (_battle.active < _n - 1) {
        _battle.active += 1;
        pp_battle_strike_ready(_battle);
        return true;
    }
    _battle.active = 0;
    pp_battle_strike_ready(_battle);
    return false;
}

/// Put the next striker's weapon in the actor's hand, so the menu's HELD line and the FIGHT lines read it. A member with
/// no weapon row leaves the actor's own weapon (the knife of the party row) in place.
function pp_battle_strike_ready(_battle) {
    var _slot = pp_battle_next_striker(_battle);
    if (_slot < 0) return false;
    var _row = pp_battle_member_weapon(pp_battle_party_slots()[_slot].id);
    if (is_undefined(_row)) return false;
    _battle.actor.weapon = _row;
    return true;
}

/// A FIGHT lands: the next member is the one swinging.
function pp_battle_strike_begin(_battle) {
    _battle.striker = pp_battle_next_striker(_battle);
}

/// The swing is over (the FIGHT board has closed): the weapon of the member after this one is the held one.
function pp_battle_strike_end(_battle) {
    _battle.power_anim = "";
    if (_battle.striker < 0) return;
    _battle.striker = -1;
    _battle.fight_count += 1;
}

/// The held weapon row of a fight, or undefined.
function pp_battle_weapon_row(_battle) {
    if (!is_struct(_battle)) return undefined;
    if (!variable_struct_exists(_battle, "actor") || !is_struct(_battle.actor)) return undefined;
    if (!variable_struct_exists(_battle.actor, "weapon")) return undefined;
    if (!is_struct(_battle.actor.weapon)) return undefined;
    return _battle.actor.weapon;
}

/// The held weapon's name, or "" when this fight carries none. This is the one string the menu, the attack line and
/// the damage line all print, and it comes out of data.
function pp_battle_weapon_name(_battle) {
    var _w = pp_battle_weapon_row(_battle);
    if (is_undefined(_w)) return "";
    if (!variable_struct_exists(_w, "name")) return "";
    return string(_w.name);
}

/// One data line with its two tokens filled: {name} and {damage}. A line with neither is returned unchanged, so the
/// data may hold a plain sentence where a line does not need one.
function pp_battle_line_fill(_text, _battle, _damage) {
    var _out = string(_text);
    _out = string_replace_all(_out, "{name}", pp_battle_weapon_name(_battle));
    _out = string_replace_all(_out, "{damage}", string(_damage));
    return _out;
}

/// The FIGHT message, built from the weapon row: its attack line, then its damage line when the row carries one. A
/// fight whose party names no weapon still resolves and never opens an empty board, on a plain line of its own. Card
/// PP-KNIFE retires the pre knife wording here, so no live line reads like the old weapon: the replacement is the
/// repo's own voice study, not a sentence invented in this file.
function pp_battle_fight_lines(_battle, _damage) {
    var _plain = "* You swing for " + string(_damage) + ". No comment.";
    var _w = pp_battle_weapon_row(_battle);
    if (is_undefined(_w)) return [_plain];
    if (!variable_struct_exists(_w, "attack_line")) return [_plain];
    if (!is_string(_w.attack_line) || _w.attack_line == "") return [_plain];

    var _lines = [pp_battle_line_fill(_w.attack_line, _battle, _damage)];
    if (variable_struct_exists(_w, "damage_line") && is_string(_w.damage_line) && _w.damage_line != "") {
        array_push(_lines, pp_battle_line_fill(_w.damage_line, _battle, _damage));
    }
    return _lines;
}

/// The swing. The held weapon's sheet holds its icon at frame 0 and its slash frames after it, and the message that
/// follows a FIGHT walks one slash frame every PP_SLASH_FRAME_STEPS steps. Returns the frame to draw, or 0 when
/// nothing is swinging: no weapon, no frames, another command, a closed board, or the swing has finished. 0 is the
/// icon's own number, which is why the data may only name frames 1 and up.
function pp_battle_slash_frame(_battle) {
    if (!is_struct(_battle)) return 0;
    if (_battle.action != PPCommand.fight) return 0;
    if (_battle.phase != PPBattlePhase.message) return 0;
    if (is_undefined(_battle.messages)) return 0;
    var _w = pp_battle_weapon_row(_battle);
    if (is_undefined(_w)) return 0;
    if (!variable_struct_exists(_w, "slash_frames")) return 0;
    var _frames = _w.slash_frames;
    if (!is_array(_frames)) return 0;
    var _count = array_length(_frames);
    if (_count <= 0) return 0;
    var _index = _battle.phase_steps div PP_SLASH_FRAME_STEPS;
    if (_index >= _count) return 0;
    return _frames[_index];
}

/// Draw the swing over the enemy's own slot, from the sheet its row names, with no tint: the sheet's three colours
/// are the strip's own reserved hero triple, so a tint here would ask the PPU for a colour it cannot output.
function pp_battle_draw_slash(_battle, _slot) {
    if (is_undefined(_slot)) return false;
    var _frame = pp_battle_slash_frame(_battle);
    if (_frame <= 0) return false;
    var _w = pp_battle_weapon_row(_battle);
    if (!variable_struct_exists(_w, "sprite")) return false;
    var _name = string(_w.sprite);
    if (_name == "" || !pp_art_has(_name)) return false;
    var _fw = pp_art_info(_name).frame_w;
    var _fh = pp_art_info(_name).frame_h;
    var _x = _slot.x + (_slot.w - _fw) div 2;
    var _y = _slot.y + (_slot.h - _fh) div 2;
    return pp_art_draw(_name, _frame, _x, _y, PP_UNTINTED, 1);
}

/// Every phase change goes through here, which is what makes the debug print and the step counter trustworthy.
function pp_battle_phase_set(_battle, _phase) {
    _battle.phase = _phase;
    _battle.phase_steps = 0;
    if (PP_DEBUG) {
        show_debug_message("battle phase " + string(_phase) + " turn " + string(_battle.turn));
    }
    return _battle;
}

/// One step of the fight. Called from obj_pp_game's Step event through pp_app.
function pp_battle_step(_battle) {
    _battle.phase_steps += 1;
    if (_battle.popup_steps > 0) _battle.popup_steps -= 1;
    if (_battle.mercy_popup_steps > 0) _battle.mercy_popup_steps -= 1;
    if (_battle.cursor_note_steps > 0) _battle.cursor_note_steps -= 1;
    if (_battle.hurt_flash > 0) _battle.hurt_flash -= 1;
    if (_battle.shake > 0) _battle.shake -= 1;
    // Card t_8dcd842f: the HUD's safety net. Four comparisons while nothing moved; a logged refresh the step after
    // any meter changes, including the two written outside this file.
    pp_battle_hud_guard(_battle);

    switch (_battle.phase) {
        case PPBattlePhase.intro: pp_battle_step_intro(_battle); break;
        case PPBattlePhase.menu: pp_battle_step_menu(_battle); break;
        case PPBattlePhase.resolve: pp_battle_step_resolve(_battle); break;
        case PPBattlePhase.message: pp_battle_step_message(_battle); break;
        case PPBattlePhase.telegraph: pp_battle_step_telegraph(_battle); break;
        case PPBattlePhase.dodge: pp_battle_step_dodge(_battle); break;
        case PPBattlePhase.result: pp_battle_step_result(_battle); break;
        case PPBattlePhase.ended: break;
    }
    return _battle;
}

function pp_battle_step_intro(_battle) {
    // Card t_866814e6: DEMO-SCRIPT N1's forced defeat, as one data field on one encounter row (data/encounters/all.json,
    // deck_collapse). No fight in the slice can be lost, so the demo's S6.4 beat had nothing to land on. The fight's own
    // actor is put to 0 and the result is entered on the intro's first step, so the 12 step fade, the game over card and
    // CONTINUE all come from the one path R27 built and no second defeat path exists. An encounter without the field
    // reaches the same step it always did, because the read is guarded by variable_struct_exists.
    if (_battle.phase_steps == 1 && variable_struct_exists(_battle.encounter, "forced_defeat")
        && _battle.encounter.forced_defeat) {
        _battle.actor.hp = 0;
        _battle.defeated = true;
        pp_battle_enter_result(_battle);
        return;
    }
    if (_battle.phase_steps == PP_INTRO_FLASH_STEPS + PP_FRAME_SLIDE_STEPS) {
        var _intro = pp_battle_dialogue(_battle.encounter.intro_dialogue);
        if (is_array(_intro)) pp_battle_say(_battle, _intro, "menu");
        else pp_battle_phase_set(_battle, PPBattlePhase.menu);
    }
}

function pp_battle_step_menu(_battle) {
    // Card t_27aa179e: the command list says once per entry that it is live, with the cursor it opened on. A driver
    // outside the game (tools\capture_talk_fight.py) needs to know when a press will land on the list and not on a
    // board, a telegraph or a dodge, and a log after the run needs to say which cursor a key was read against. Once
    // per phase entry, so a fight writes one line per turn and not one per step.
    if (_battle.phase_steps == 1) {
        show_debug_message("PP: battle menu, turn " + string(_battle.turn) + ", cursor " + string(_battle.cursor)
            + ", enemy hp " + string(_battle.enemy_hp) + "/" + string(_battle.enemy.max_hp));
    }

    // Card t_ee178652: the live entry box and its answer. The box is the menu phase's third shape, exactly as the
    // option panel is its second, so the turn loop above is untouched. F6 flips replay and live without a rebuild.
    if (pp_pressed("live_mode")) pp_talk_live_mode_flip();
    if (pp_talk_live_open_now(_battle)) {
        pp_talk_live_step(_battle);
        return;
    }

    // Card R30: an open talk owns the menu while it runs. The panel is the menu phase's second shape, not a new
    // phase, so the turn loop above is untouched and the panel's pick hands its reply to the same board (pp_talk_step).
    if (_battle.talk_stage != "") {
        pp_talk_step(_battle);
        return;
    }
    // POWER and ITEM open a one row list first; X backs out of it to the command menu (nothing is spent).
    if (_battle.sub_stage != "") {
        pp_battle_sub_step(_battle);
        return;
    }

    var _dir = pp_menu_axis("up", "down");
    if (_dir != 0) pp_command_move(_battle, _dir);
    // Playtest fix: LEFT and RIGHT cross between the two columns of the menu.
    var _dir_h = pp_menu_axis("left", "right");
    if (_dir_h != 0) pp_command_move_h(_battle, _dir_h);

    if (pp_pressed("confirm")) {
        var _entry = pp_command_current(_battle);
        var _state = pp_command_state(_battle, _entry.id);
        if (!_state.enabled) {
            // Spec 07 rule 1: a refused entry is visible and audible and never advances the turn.
            _battle.cursor_note = _state.reason;
            _battle.cursor_note_steps = 30;
            return;
        }
        if (_entry.id == PPCommand.power || _entry.id == PPCommand.item) {
            _battle.sub_stage = (_entry.id == PPCommand.power) ? "power" : "item";
            _battle.item_cursor = 0;
            pp_audio_play("menu_select");
            return;
        }
        _battle.action = _entry.id;
        _battle.turn += 1;
        pp_battle_begin_action(_battle);
    }
    // X in the command menu: a member who already acted cannot be taken back (their turn has been played), so it only
    // says so; for the first member there is nothing to go back to.
    if (pp_pressed("cancel")) {
        pp_audio_play("menu_cancel");
        if (_battle.active > 0) {
            _battle.cursor_note = "that turn is played";
            _battle.cursor_note_steps = 30;
        }
    }
}

/// One step of the POWER or ITEM row. Z uses it (the turn is spent here, exactly as the old direct press did), X goes back.
function pp_battle_sub_step(_battle) {
    if (pp_pressed("cancel")) {
        _battle.sub_stage = "";
        pp_audio_play("menu_cancel");
        return;
    }
    // ITEM: up and down walk the bag; the cursor is kept inside it (items leave the array as they are used).
    if (_battle.sub_stage == "item") {
        var _count = array_length(_battle.actor.items);
        if (_count <= 0) {
            _battle.sub_stage = "";
            return;
        }
        var _idir = pp_menu_axis("up", "down");
        if (_idir != 0) {
            _battle.item_cursor = (_battle.item_cursor + _idir + _count) mod _count;
            pp_audio_play("menu_move");
        }
        _battle.item_cursor = clamp(_battle.item_cursor, 0, _count - 1);
    }
    if (!pp_pressed("confirm")) return;
    var _which = _battle.sub_stage;
    _battle.sub_stage = "";
    _battle.action = (_which == "power") ? PPCommand.power : PPCommand.item;
    _battle.turn += 1;
    pp_battle_begin_action(_battle);
}

/// The power this member uses: the power row whose wielder is the active member, else the actor's first power.
function pp_battle_member_power(_battle) {
    var _slot = pp_battle_active_slot(_battle);
    if (is_struct(_slot) && variable_global_exists("pp_data") && is_struct(global.pp_data)
        && variable_struct_exists(global.pp_data, "power_by_id") && is_struct(global.pp_data.power_by_id)) {
        var _by = global.pp_data.power_by_id;
        var _names = variable_struct_get_names(_by);
        for (var i = 0; i < array_length(_names); i++) {
            var _row = _by[$ _names[i]];
            if (is_struct(_row) && variable_struct_exists(_row, "wielder") && string(_row.wielder) == string(_slot.id)) return _row;
        }
    }
    if (array_length(_battle.actor.powers) > 0) return _battle.actor.powers[0];
    return undefined;
}

/// True while a POWER animation is still playing in the message phase (the board waits for it).
function pp_battle_fx_running(_battle) {
    return (_battle.power_anim != "" && _battle.action == PPCommand.power && _battle.phase == PPBattlePhase.message
            && _battle.phase_steps < PP_POWER_FX_STEPS);
}

/// Start the chosen command. FIGHT opens the timing bar, the rest resolve at once.
function pp_battle_begin_action(_battle) {
    // Card R30: the hint under the box and the reply flag last only until the player's next command, which is what
    // "cleared on the next confirm" means once the box has finished typing (spec 19 section 5, Q9).
    _battle.talk_hint = "";
    _battle.talk_reply = false;

    // Card t_27aa179e: one line per command, naming the command the player actually chose. `PP: battle start` says a
    // fight began and cannot say whether it was fought or talked through, which is the claim the hackathon evidence
    // has to support; this line is the one that can. The key comes off the same table the menu draws. It is written
    // before the command's own body, so a spare's line carries the enemy's bar as the press found it, full or not,
    // which is what separates a spare earned by trust from one earned by health.
    var _key = "unknown";
    var _table = pp_command_table();
    for (var i = 0; i < array_length(_table); i++) {
        if (_table[i].id == _battle.action) _key = _table[i].key;
    }
    show_debug_message("PP: command " + _key + ", turn " + string(_battle.turn) + ", enemy "
        + string(_battle.enemy.id) + ", enemy hp " + string(_battle.enemy_hp)
        + ", party hp " + string(_battle.actor.hp));

    switch (_battle.action) {
        case PPCommand.fight:
            _battle.bar_pos = 0;
            _battle.bar_dir = 1;
            _battle.bar_steps = 0;
            pp_battle_phase_set(_battle, PPBattlePhase.resolve);
            break;

        case PPCommand.power:
            var _power = pp_battle_member_power(_battle);
            if (is_undefined(_power)) break;
            _battle.actor.will = max(0, _battle.actor.will - _power.cost);
            // Card t_8dcd842f: the resource meter this hud shows moved, so the log says so before the hit lands.
            pp_battle_hud_refresh(_battle, "will spent");
            // FINAL-SCOPE 2026-11-03: each member's own POWER, named in the message line and played as its own animation.
            pp_battle_strike_begin(_battle);
            _battle.power_anim = variable_struct_exists(_power, "anim") ? string(_power.anim) : "";
            if (_battle.power_anim == "quake") _battle.shake = 36;
            pp_battle_hurt_enemy(_battle, _power.power);
            var _who = pp_battle_active_slot(_battle);
            var _label = is_struct(_who) ? string(_who.name) : "";
            pp_battle_say(_battle, ["* " + _label + " uses " + _power.name + ".", "* It lands for " + string(_power.power) + "."], "enemy_turn");
            break;

        case PPCommand.talk:
            _battle.trust += _battle.encounter.trust_per_talk;
            // Card R30 (spec 19 sections 2 to 11): TALK opens the option panel. The three options, their reply text,
            // their hint and the mercy each one moves all come from data/meta_bake.json through pp_talk_begin, with the
            // card's own pool as the fallback; this case keeps the trust row spec 07 defines and nothing else, so the
            // SPARE gate still opens after three talks with no model in the build at all.
            pp_talk_begin(_battle);
            break;

        case PPCommand.spare:
            // Card t_905a18ce (F4): a route may refuse this entry, and the menu refuses it before the press arrives
            // (pp_battle_spare_route_refused). The same read guards the action, so a caller that bypasses the menu
            // cannot turn a refusal the data wrote into a spare.
            if (pp_battle_spare_allowed(_battle) && !pp_battle_spare_route_refused(_battle)) {
                _battle.result = PPResult.spare;
                _battle.enemy_hp = 0;
                pp_battle_hud_refresh(_battle, "spare");
                pp_battle_enter_result(_battle);
            } else if (pp_battle_interrupt_ready(_battle)) {
                // Spec 18 section 4 rule 4: a refused SPARE at or below the enemy's interrupt threshold is the story
                // exit. The enemy is not killed and the party is not beaten, no counters move, and the turn is not
                // spent (spec 07 acceptance 3), so the player who asks for mercy pays nothing for asking.
                _battle.result = PPResult.interrupt;
                pp_battle_enter_interrupt(_battle);
            }
            break;

        case PPCommand.item:
            // Item kinds (2026-11-24): the row under the ITEM cursor is used and leaves the bag. heal, cure, will_heal,
            // inflict and attack come from data\items.json; a row with no kind is the old Salt Salve, a plain heal.
            var _idx = variable_struct_exists(_battle, "item_cursor") ? _battle.item_cursor : 0;
            if (_idx < 0 || _idx >= array_length(_battle.actor.items)) break;
            var _item = _battle.actor.items[_idx];
            array_delete(_battle.actor.items, _idx, 1);
            _battle.item_cursor = 0;
            var _lines = [];
            if (variable_struct_exists(_item, "use_lines") && is_array(_item.use_lines)) {
                for (var _u = 0; _u < array_length(_item.use_lines); _u++) {
                    array_push(_lines, string_replace(_item.use_lines[_u], "{enemy}", _battle.enemy.name));
                }
            }
            var _kind = variable_struct_exists(_item, "kind") ? _item.kind : "heal";
            switch (_kind) {
                case "heal":
                    var _heal = variable_struct_exists(_item, "heal") ? _item.heal : 0;
                    _battle.actor.hp = min(_battle.actor.max_hp, _battle.actor.hp + _heal);
                    pp_battle_hud_refresh(_battle, "item heal");
                    if (array_length(_lines) == 0) array_push(_lines, "* " + _item.name + " restores " + string(_heal) + ". Salty.");
                    break;
                case "cure":
                    var _cures = variable_struct_exists(_item, "cures") ? _item.cures : "";
                    if (_cures != "") pp_battle_remove_effect(_battle, "actor", _cures);
                    break;
                case "will_heal":
                    var _wh = variable_struct_exists(_item, "will_heal") ? _item.will_heal : 0;
                    _battle.actor.will = min(_battle.actor.will_max, _battle.actor.will + _wh);
                    pp_battle_hud_refresh(_battle, "item will");
                    break;
                case "inflict":
                    var _inflicts = variable_struct_exists(_item, "inflicts") ? _item.inflicts : "";
                    var _target = variable_struct_exists(_item, "target") ? _item.target : "enemy";
                    if (_inflicts != "") pp_battle_apply_effect(_battle, (_target == "self") ? "actor" : "enemy", _inflicts);
                    break;
                case "attack":
                    var _dmg = variable_struct_exists(_item, "damage") ? _item.damage : 0;
                    pp_battle_hurt_enemy(_battle, _dmg);
                    var _inflicts2 = variable_struct_exists(_item, "inflicts") ? _item.inflicts : "";
                    if (_inflicts2 != "") pp_battle_apply_effect(_battle, "enemy", _inflicts2);
                    break;
            }
            if (array_length(_lines) == 0) array_push(_lines, "* Used " + _item.name + ".");
            pp_battle_say(_battle, _lines, "enemy_turn");
            break;
    }
    return _battle;
}

/// The timing bar: 0 to 100 then back, 100/60 per step. Confirm anywhere; power is best at the middle.
function pp_battle_step_resolve(_battle) {
    _battle.bar_steps += 1;
    _battle.bar_pos += _battle.bar_dir * (100 / PP_FIGHT_SWEEP_STEPS);
    if (_battle.bar_pos >= 100) {
        _battle.bar_pos = 100;
        _battle.bar_dir = -1;
    } else if (_battle.bar_pos <= 0) {
        _battle.bar_pos = 0;
        _battle.bar_dir = 1;
    }

    if (pp_pressed("confirm") || _battle.bar_steps >= PP_FIGHT_SWEEP_STEPS * 2) {
        _battle.power = round(100 - abs(_battle.bar_pos - 50) * 2);
        var _damage = pp_battle_fight_damage(_battle, _battle.power);
        pp_battle_strike_begin(_battle);
        pp_battle_hurt_enemy(_battle, _damage);
        pp_battle_say(_battle, pp_battle_fight_lines(_battle, _damage), "enemy_turn");
    }
}

/// Damage from the bar (spec delta T7): 2 to 12 scaled by power, then the actor's multiplier, never below 1.
function pp_battle_fight_damage(_battle, _power) {
    var _p = clamp(_power, 0, 100);
    var _raw = PP_FIGHT_DAMAGE_MIN + (PP_FIGHT_DAMAGE_MAX - PP_FIGHT_DAMAGE_MIN) * (_p / 100);
    return max(1, round(_raw * _battle.actor.power_multiplier));
}

function pp_battle_hurt_enemy(_battle, _damage) {
    _battle.enemy_hp = max(0, _battle.enemy_hp - _damage);
    // Card t_8dcd842f: the hook, called by the damage path itself.
    pp_battle_hud_refresh(_battle, "enemy damage");
    _battle.popup_value = _damage;
    _battle.popup_steps = PP_DAMAGE_POPUP_STEPS + 20;
    _battle.popup_enemy = true;
    if (_battle.enemy_hp <= 0 && _battle.result == PPResult.none) _battle.result = PPResult.kill;
    // Spec 18 section 1: rule 3 (the kill) beats rule 5 (a crossing), so a blow that ends the fight crosses nothing.
    if (_battle.enemy_hp > 0) pp_battle_enemy_phase_sync(_battle);
    return _battle.enemy_hp;
}

/// Open a message board and remember what to do when it closes.
function pp_battle_say(_battle, _lines, _after) {
    _battle.messages = pp_text_board(_lines);
    _battle.after_message = _after;
    pp_battle_phase_set(_battle, PPBattlePhase.message);
    return _battle;
}

function pp_battle_step_message(_battle) {
    if (pp_battle_dissolve_step(_battle)) return;
    if (is_undefined(_battle.messages)) {
        pp_battle_after_message(_battle);
        return;
    }
    var _fast = pp_action("confirm");
    pp_text_board_step(_battle.messages, _fast);

    if (pp_pressed("confirm") && !pp_text_board_done(_battle.messages)) {
        pp_text_board_skip_line(_battle.messages);
    } else if (pp_text_board_done(_battle.messages) && !pp_battle_fx_running(_battle)) {
        pp_battle_after_message(_battle);
    }
}

function pp_battle_after_message(_battle) {
    pp_battle_strike_end(_battle);
    _battle.messages = undefined;
    var _after = _battle.after_message;
    _battle.after_message = "";

    // The closing board always ends the fight, so it is checked first and cannot re-enter itself.
    if (_after == "_closing") {
        pp_battle_phase_set(_battle, PPBattlePhase.result);
        return;
    }
    if (_after == "result") {
        pp_battle_enter_result(_battle);
        return;
    }
    if (_battle.defeated || _battle.result != PPResult.none) {
        pp_battle_enter_result(_battle);
        return;
    }
    if (_after == "enemy_turn") {
        // Spec 18 section 1: a crossing says its line once, before the enemy's turn. The id is taken and cleared
        // before the board opens, so a skipped or fast read of the board cannot play it twice.
        if (_battle.phase_line != "") {
            var _line_id = _battle.phase_line;
            _battle.phase_line = "";
            pp_battle_say(_battle, pp_battle_dialogue_lines(_line_id), "enemy_turn");
            return;
        }
        // The party acts in order: the next member chooses before the enemy answers (message to menu is a transition
        // the phase machine already has, so the model needs no new state).
        if (pp_battle_member_advance(_battle)) {
            pp_battle_phase_set(_battle, PPBattlePhase.menu);
            return;
        }
        // An ACT that made the enemy lose its turn (enemy row act_responses, skip_turn) spends it here, once.
        if (_battle.skip_enemy_turn) {
            _battle.skip_enemy_turn = false;
            pp_battle_end_round(_battle, []);
            return;
        }
        // Charm (data\status_effects.json, skip_attack): a charmed enemy loses its attack, then the round closes as usual.
        if (pp_battle_enemy_skips_attack(_battle)) {
            pp_battle_end_round(_battle, ["* " + string(_battle.enemy.name) + " is too charmed to attack."]);
            return;
        }
        _battle.attack_value = pp_battle_roll_attack(_battle);
        pp_battle_phase_set(_battle, PPBattlePhase.telegraph);
        return;
    }
    if (_after == "menu") {
        pp_battle_phase_set(_battle, PPBattlePhase.menu);
        return;
    }
    pp_battle_phase_set(_battle, PPBattlePhase.menu);
}

/// The enemy answer: telegraph, then a data pattern in the arena for as long as the recipe says.
function pp_battle_step_telegraph(_battle) {
    if (_battle.phase_steps >= PP_TELEGRAPH_STEPS) {
        var _pattern = pp_battle_pick_pattern(_battle);
        if (is_undefined(_pattern)) {
            pp_battle_end_round(_battle, []);
            return;
        }
        _battle.arena = pp_arena_new(_pattern, floor(_battle.rng.state), _battle.attack_value);
        pp_battle_phase_set(_battle, PPBattlePhase.dodge);
    }
}

function pp_battle_pick_pattern(_battle) {
    // Spec 18 section 1: the pool is the enemy's own patterns plus every pattern_id a crossing has added, in data
    // order. Reading _battle.pattern_pool instead of the enemy row is what keeps a phase's pattern reachable.
    var _ids = _battle.pattern_pool;
    if (!is_array(_ids) || array_length(_ids) == 0) return undefined;
    var _id = _ids[pp_rng_int(_battle.rng, 0, array_length(_ids) - 1)];
    var _pattern = pp_data_find(global.pp_data.patterns.patterns, _id);
    if (!is_undefined(_pattern)) return _pattern;
    if (array_length(global.pp_data.patterns.patterns) > 0) return global.pp_data.patterns.patterns[0];
    return undefined;
}

/// Apply the enemy row's act_responses entry for the TALK option just picked (data only, no enemy id in code).
/// Returns the extra narration line, or "" when the option changes nothing.
function pp_battle_act_apply(_battle, _option) {
    var _enemy = _battle.enemy;
    if (!variable_struct_exists(_enemy, "act_responses")) return "";
    var _rows = _enemy.act_responses;
    for (var i = 0; i < array_length(_rows); i++) {
        var _r = _rows[i];
        if (_r.option != _option) continue;
        if (variable_struct_exists(_r, "pattern_pool")) _battle.pattern_pool = _r.pattern_pool;
        if (variable_struct_exists(_r, "attack_delta")) {
            var _a = _battle.attack_range;
            _battle.attack_range = { min: max(1, _a.min + _r.attack_delta), max: max(1, _a.max + _r.attack_delta) };
        }
        if (variable_struct_exists(_r, "skip_turn") && _r.skip_turn) _battle.skip_enemy_turn = true;
        show_debug_message("PP: act response, option " + string(_option) + ", enemy " + string(_enemy.id));
        if (variable_struct_exists(_r, "line")) return _r.line;
    }
    return "";
}

function pp_battle_roll_attack(_battle) {
    // Spec 18 section 6 consequence 1: a phase row may raise the attack inside the enemy's own band, so the roll
    // reads the range the current phase put in force and never the enemy row directly.
    var _atk = _battle.attack_range;
    return pp_rng_int(_battle.rng, _atk.min, _atk.max);
}

function pp_battle_step_dodge(_battle) {
    var _in = global.pp_input;
    var _ev = pp_arena_step(_battle.arena, _in.vec_x, _in.vec_y);
    if (_ev.hit) {
        _battle.actor.hp = max(0, _battle.actor.hp - _battle.arena.attack);
        // Card t_8dcd842f: the party's hp moved, which is the one number this hud exists to show while dodging.
        pp_battle_hud_refresh(_battle, "party hit");
        _battle.popup_value = _battle.arena.attack;
        _battle.popup_steps = PP_DAMAGE_POPUP_STEPS;
        _battle.popup_enemy = false;
        // Hit feedback: a screen flash, a shake of the party row and the existing hit cue.
        _battle.hurt_flash = 6;
        _battle.shake = 12;
        pp_audio_play("hit");
    }
    if (_ev.ended) {
        _battle.arena = undefined;
        if (_battle.actor.hp <= 0) {
            _battle.defeated = true;
            pp_battle_enter_result(_battle);
            return;
        }
        pp_battle_end_round(_battle, []);
    }
}

/// Close a round after the enemy's answer (or the answer it lost): tick both sides' status effects, and if any of them
/// has a line to say, show it on a board that returns to the menu. _prefix is any lines that go first.
function pp_battle_end_round(_battle, _prefix) {
    var _lines = _prefix;
    var _a = pp_battle_tick_effects(_battle, "actor");
    var _e = pp_battle_tick_effects(_battle, "enemy");
    for (var i = 0; i < array_length(_a); i++) array_push(_lines, _a[i]);
    for (var j = 0; j < array_length(_e); j++) array_push(_lines, _e[j]);
    if (array_length(_lines) > 0) pp_battle_say(_battle, _lines, "menu");
    else pp_battle_phase_set(_battle, PPBattlePhase.menu);
}

/// True while the enemy carries an effect whose data row says skip_attack.
function pp_battle_enemy_skips_attack(_battle) {
    for (var i = 0; i < array_length(_battle.enemy_effects); i++) {
        var _def = pp_data_find(global.pp_data.status_effects.status_effects, _battle.enemy_effects[i].id);
        if (!is_undefined(_def) && variable_struct_exists(_def, "skip_attack") && _def.skip_attack) return true;
    }
    return false;
}

/// Apply a status effect to a target ("actor" or "enemy"). Stacking is "refresh": reset duration if already present.
function pp_battle_apply_effect(_battle, _target, _effect_id) {
    var _effect = pp_data_find(global.pp_data.status_effects.status_effects, _effect_id);
    if (is_undefined(_effect)) return;
    var _list = (_target == "actor") ? _battle.actor_effects : _battle.enemy_effects;
    for (var i = 0; i < array_length(_list); i++) {
        if (_list[i].id == _effect_id) {
            _list[i].turns_left = _effect.duration_turns;
            return;
        }
    }
    array_push(_list, { id: _effect.id, name: _effect.name, turns_left: _effect.duration_turns });
}

/// Remove a status effect by id.
function pp_battle_remove_effect(_battle, _target, _effect_id) {
    var _list = (_target == "actor") ? _battle.actor_effects : _battle.enemy_effects;
    for (var i = array_length(_list) - 1; i >= 0; i--) {
        if (_list[i].id == _effect_id) {
            array_delete(_list, i, 1);
            return;
        }
    }
}

/// True when the target carries the effect.
function pp_battle_has_effect(_battle, _target, _effect_id) {
    var _list = (_target == "actor") ? _battle.actor_effects : _battle.enemy_effects;
    for (var i = 0; i < array_length(_list); i++) {
        if (_list[i].id == _effect_id) return true;
    }
    return false;
}

/// Tick every effect on one side: per-turn hp loss (never below 1), then count down and expire. Returns message lines.
function pp_battle_tick_effects(_battle, _target) {
    var _lines = [];
    var _list = (_target == "actor") ? _battle.actor_effects : _battle.enemy_effects;
    var _target_name = (_target == "actor") ? _battle.actor.name : _battle.enemy.name;
    for (var i = array_length(_list) - 1; i >= 0; i--) {
        var _inst = _list[i];
        var _def = pp_data_find(global.pp_data.status_effects.status_effects, _inst.id);
        if (is_undefined(_def)) {
            array_delete(_list, i, 1);
            continue;
        }
        if (variable_struct_exists(_def, "tick_effect") && _def.tick_effect == "hp_loss") {
            var _amt = variable_struct_exists(_def, "tick_amount") ? _def.tick_amount : 1;
            if (_target == "actor") {
                _battle.actor.hp = max(1, _battle.actor.hp - _amt);
                pp_battle_hud_refresh(_battle, "effect tick");
            } else {
                _battle.enemy_hp = max(1, _battle.enemy_hp - _amt);
                pp_battle_hud_refresh(_battle, "effect tick");
            }
            var _tick_line = variable_struct_exists(_def, "tick_line") ? _def.tick_line : "";
            if (_tick_line != "") array_push(_lines, string_replace(_tick_line, "{target}", _target_name));
        }
        _inst.turns_left -= 1;
        if (_inst.turns_left <= 0) {
            var _expire_line = variable_struct_exists(_def, "expire_line") ? _def.expire_line : "";
            if (_expire_line != "") array_push(_lines, string_replace(_expire_line, "{target}", _target_name));
            array_delete(_list, i, 1);
        }
    }
    return _lines;
}

/// Build the closing board (spec delta M5) and record the outcome exactly once through the ledger's single door.
function pp_battle_enter_result(_battle) {
    if (!_battle.recorded) pp_battle_record(_battle);

    // Card t_27aa179e: the result names the outcome word the panel prints, so a capture can tie the picture on the
    // panel to a line the game wrote. The word and the enemy are the two facts a reader cannot get from the frames:
    // `spare` and `kill` are both a result panel, and only this line says which one the game chose. The hp here is
    // the bar the word left behind (a spare sets it to 0 through the same door), so the line a full health spare is
    // proved on is the command line, which the director writes before the spare's own body runs.
    show_debug_message("PP: fight result " + pp_battle_outcome(_battle) + ", turn " + string(_battle.turn)
        + ", enemy " + string(_battle.enemy.id) + ", enemy hp " + string(_battle.enemy_hp)
        + "/" + string(_battle.enemy.max_hp));

    // Card MUSIC-EVERYWHERE: a lost fight ends the music over the full fade (spec 12 rule 5), so nothing plays under the game
    // over screen; a win and a spare keep the fight cue until the player's press hands the music back to the room.
    if (_battle.defeated) pp_audio_music_stop();

    var _lines;
    if (_battle.defeated) _lines = pp_battle_dialogue_lines(_battle.encounter.lose_dialogue);
    else if (_battle.result == PPResult.spare) _lines = pp_battle_dialogue_lines(_battle.encounter.win_dialogue_spare);
    else if (_battle.result == PPResult.kill) _lines = pp_battle_dialogue_lines(_battle.encounter.win_dialogue_kill);
    else _lines = ["* The fight ends."];

    // The gold line closes a win or a spare (pp_battle_record set gold_earned).
    if (!_battle.defeated && variable_struct_exists(_battle, "gold_earned") && _battle.gold_earned > 0) {
        array_push(_lines, "* Got " + string(_battle.gold_earned) + " gold.");
    }

    // FINAL-SCOPE D3: a kill shows the enemy breaking apart first, then the closing board. It stays inside the message
    // phase (a board with no text), so the phase machine has no new state.
    if (_battle.result == PPResult.kill && !_battle.defeated && pp_battle_dissolve_possible(_battle)) {
        pp_battle_dissolve_begin(_battle, _lines);
        return;
    }

    pp_battle_say(_battle, _lines, "_closing");
}

/// True when the fight's enemy has a big sheet to break apart.
function pp_battle_dissolve_possible(_battle) {
    return pp_battle_enemy_big_name(_battle) != "";
}

/// Start the disintegration: no board, the message phase counts it down, then opens the closing board.
function pp_battle_dissolve_begin(_battle, _lines) {
    _battle.dissolve_active = true;
    _battle.dissolve_steps = 0;
    _battle.dissolve_lines = _lines;
    _battle.messages = undefined;
    _battle.after_message = "";
    pp_battle_phase_set(_battle, PPBattlePhase.message);
    pp_audio_play("hit_heavy");
    show_debug_message("PP: battle dissolve start, " + string(PP_DISSOLVE_STEPS) + " steps");
    return _battle;
}

/// One step of the disintegration. Returns true while it still owns the message phase.
function pp_battle_dissolve_step(_battle) {
    if (!_battle.dissolve_active) return false;
    _battle.dissolve_steps += 1;
    if (_battle.dissolve_steps == 30) pp_audio_play("crit");
    if (_battle.dissolve_steps >= PP_DISSOLVE_STEPS) {
        _battle.dissolve_active = false;
        pp_battle_say(_battle, _battle.dissolve_lines, "_closing");
    }
    return true;
}

/// Draw the enemy's first frame as blocks that rise and spread, then thin out on a dither (no blended colour). Block
/// (bx, by) starts moving after its own delay, so the figure peels away rather than vanishing at once.
function pp_battle_draw_dissolve(_battle, _name, _x, _y, _w, _h) {
    var _info = pp_art_info(_name);
    if (is_undefined(_info)) return false;
    var _b = PP_DISSOLVE_BLOCK;
    var _cols = _w div _b;
    var _rows = _h div _b;
    var _life = PP_DISSOLVE_STEPS - 40;
    for (var by = 0; by < _rows; by++) {
        for (var bx = 0; bx < _cols; bx++) {
            var _delay = (bx * 37 + by * 91) mod 40;
            var _t = _battle.dissolve_steps - _delay;
            var _dx = 0;
            var _dy = 0;
            if (_t > 0) {
                if (_t >= _life) continue;
                var _speed = 0.35 + ((bx * 13 + by * 7) mod 5) * 0.12;
                _dx = floor((bx - _cols * 0.5) * _t * 0.09) + (((bx + by) mod 3) - 1);
                _dy = -floor(_t * _speed);
                var _k = (bx + by + _battle.dissolve_steps) mod 4;
                if (_t > _life * 0.8 && _k != 0) continue;
                if (_t > _life * 0.5 && (_k mod 2) == 1) continue;
            }
            draw_sprite_part_ext(_info.sprite, 0, bx * _b, by * _b, _b, _b, _x + bx * _b + _dx, _y + by * _b + _dy, 1, 1, PP_UNTINTED, 1);
        }
    }
    return true;
}

/// Gold dropped by an enemy. Reads shop.json gold_drops by enemy id; falls back to the default range by route kind.
function pp_battle_gold_drop(_battle) {
    if (!variable_struct_exists(global.pp_data, "shop") || !is_struct(global.pp_data.shop)) return 0;
    var _shop = global.pp_data.shop;
    if (!variable_struct_exists(_shop, "gold_drops")) return 0;
    var _drops = _shop.gold_drops;
    var _enemy_id = _battle.enemy.id;
    // Named drop
    if (variable_struct_exists(_drops, _enemy_id) && is_real(_drops[$ _enemy_id])) return _drops[$ _enemy_id];
    // Default range by route kind (the enemy row carries route_kind, as pp_battle_record reads it)
    var _kind = variable_struct_exists(_battle.enemy, "route_kind") ? _battle.enemy.route_kind : "regular";
    var _range_key = (_kind == "boss") ? "default_boss_range" : "default_new_enemy_range";
    if (variable_struct_exists(_drops, _range_key) && is_array(_drops[$ _range_key])) {
        var _r = _drops[$ _range_key];
        return _r[0] + irandom(_r[1] - _r[0]);
    }
    return 5;
}

function pp_battle_record(_battle) {
    var _kind = "regular";
    if (variable_struct_exists(_battle.enemy, "route_kind")) _kind = _battle.enemy.route_kind;
    // One call, one door (spec 10 rule 1): the ledger writes the enemy's exit row, settles the fight verdict and
    // moves the counter itself. Nothing here reads or writes a counter, so the row and the counter cannot disagree.
    if (!_battle.defeated) {
        pp_ledger_record_exit(_battle.ledger, _battle.enemy.id, _kind, _battle.result, _battle.turn);
        // Gold (shop.json gold_drops): a kill or a spare pays once, here, because pp_battle_record runs once per fight.
        if (_battle.result == PPResult.kill || _battle.result == PPResult.spare) {
            var _gold = pp_battle_gold_drop(_battle);
            if (_gold > 0) pp_ledger_add_gold(_battle.ledger, _gold);
            _battle.gold_earned = _gold;
        }
    }

    // A defeat is an explicit decision, not a side effect (knowledge\SPEC-DELTAS.md, C7). Card R27 replaces the
    // stand in that used to send the party back to the map at full health: a lost fight now hands the screen to the
    // game over, and the only honest health a run has after a defeat is the one in the save, put back by
    // pp_battle_continue. So the fight's own actor is still put back to full, because nothing downstream of a fight
    // may read a 0 that no one restores, but the run's ledger is left alone on a defeat instead of being written
    // with either the 0 the fight ended on or a full bar the player did not earn.
    if (_battle.defeated) {
        _battle.actor.hp = _battle.actor.max_hp;
    }
    if (!_battle.defeated) {
        _battle.ledger.hp = _battle.actor.hp;
    }
    _battle.recorded = true;
    // FINAL-SCOPE C1 (2026-11-03): the route reads the fight's result from one place.
    pp_battle_publish_outcome(_battle);
    return _battle;
}

/// FINAL-SCOPE C1 (2026-11-03): tell the route how this fight ended. The record door runs exactly once per fight, on
/// every road out of it (a kill, a spare, a defeat, an interruption), and it runs before control can return to the
/// route, so one write here is always in place when the route looks. The enemy word is the enemy row's own id and the
/// outcome word is pp_battle_outcome's: "spare", "kill" or "defeat" on the Town Quay ("interrupted" and "unresolved"
/// exist only on the old ship route, where no run goes). The line is the proof a human playthrough prints.
function pp_battle_publish_outcome(_battle) {
    var _enemy = "";
    if (is_struct(_battle.enemy) && variable_struct_exists(_battle.enemy, "id")) _enemy = string(_battle.enemy.id);
    var _outcome = pp_battle_outcome(_battle);
    if (variable_global_exists("pp") && is_struct(global.pp)) {
        global.pp.last_battle = { enemy: _enemy, outcome: _outcome };
        // Card t_4d11b46d: the mercy the fight reached travels with its outcome, because the Town Quay's wind gate
        // reads it back as the wind meter (pp_storm.gml). One value, written where the WILL bar's own number lives,
        // so the bar on the map and the bar in the battle cannot drift.
        if (variable_struct_exists(_battle, "talk_mercy") && !is_undefined(_battle.talk_mercy)) {
            global.pp.last_battle.mercy = clamp(floor(_battle.talk_mercy), 0, 100);
        }
    }
    show_debug_message("PP: battle outcome " + _enemy + " " + _outcome);
    return _outcome;
}

// ---------------------------------------------------------------------------------------------------------------
// The game over screen (spec 07 acceptance 4, spec 11 rule 5, spec 13 look)
//
// A defeat runs here instead of the 30 step result beat: a 12 step fade over the last fight frame, then a static
// frame with CONTINUE and RETURN TO TITLE. Nothing about the fight is written to the run, so the screen has one
// source of truth for what to restore and it is the save on disk, never a copy kept in memory (spec 11 rule 5).

/// How many steps the frame spends fading out before the game over screen appears. It is the app's own fade number
/// (spec 01, PP_FADE_STEPS 12) so a player never learns two different fade speeds.
function pp_battle_gameover_fade_steps() {
    return PP_FADE_STEPS;
}

/// True once the fade is done and the frame, not the fight, owns the screen. Input is refused before this, so a
/// player holding the confirm key cannot skip the fade or pick a row they never saw.
function pp_battle_gameover_clear(_battle) {
    return _battle.phase_steps > pp_battle_gameover_fade_steps();
}

/// The two rows, in cursor order. CONTINUE is refused, visibly and audibly, when the slot holds nothing to load
/// (spec 07 rule 1: a disabled entry is drawn in the second ink, makes a low blip and never advances).
function pp_battle_gameover_rows() {
    return ["CONTINUE", "RETURN TO TITLE"];
}

/// Is CONTINUE usable right now. The slot is the only answer: a run that never wrote a save has no earlier state for
/// the player to return to, and the row says so instead of loading something else.
function pp_battle_gameover_can_continue() {
    if (pp_save_ready()) return true;
    if (pp_save_busy()) return false;
    if (!is_struct(global.pp.save)) return false;
    // A slot that has been read and refused, and a slot that is not there, both mean no. A slot nobody has asked
    // about yet is asked here, once, which is the read pp_battle_continue starts on the player's own press.
    return (global.pp.save.state != PPSaveState.absent && global.pp.save.state != PPSaveState.failed);
}

function pp_battle_step_gameover(_battle) {
    if (_battle.gameover_note_steps > 0) _battle.gameover_note_steps -= 1;

    // A read that is in flight settles here. The screen keeps drawing the frame while it lands, so the pause is a
    // "Loading" panel over the game over screen and never a black window (spec 11 numbers).
    if (_battle.gameover_choice == "wait") {
        if (pp_save_busy()) return;
        if (pp_save_ready()) {
            pp_battle_continue(_battle);
            return;
        }
        // The file was not there or did not validate. The row goes back to refused and says why, in words, instead
        // of a screen that looks like the key did nothing.
        _battle.gameover_choice = "";
        if (global.pp.save.state == PPSaveState.absent) _battle.gameover_note = "there is no save to continue";
        else _battle.gameover_note = "the save could not be read";
        _battle.gameover_note_steps = 90;
        pp_audio_play("menu_cancel");
        return;
    }
    if (_battle.gameover_choice != "") return;
    if (!pp_battle_gameover_clear(_battle)) return;

    var _rows = pp_battle_gameover_rows();
    var _dir = pp_menu_axis("up", "down");
    if (_dir == 0) _dir = pp_menu_axis("left", "right");
    if (_dir != 0) {
        _battle.gameover_cursor = (_battle.gameover_cursor + _dir + array_length(_rows)) mod array_length(_rows);
        pp_audio_play("menu_move");
        _battle.gameover_note = "";
        _battle.gameover_note_steps = 0;
    }

    if (!pp_pressed("confirm")) return;

    if (_battle.gameover_cursor == 0) {
        // CONTINUE: the slot is read again before it is applied, because the save this run read at the title was
        // consumed when the run started. A save that is already in memory is applied at once.
        if (pp_save_ready()) {
            pp_battle_continue(_battle);
            return;
        }
        if (pp_save_busy()) {
            _battle.gameover_choice = "wait";
            return;
        }
        if (!pp_battle_gameover_can_continue()) {
            _battle.gameover_note = "there is no save to continue";
            _battle.gameover_note_steps = 90;
            pp_audio_play("menu_cancel");
            return;
        }
        pp_audio_play("menu_select");
        _battle.gameover_choice = "wait";
        // The purpose is a label only: it is what the save module prints beside the read, so a run log says which
        // screen asked for the slot.
        pp_save_read("game over continue");
        return;
    }

    // RETURN TO TITLE: the title owns its own room (card W1), so the move is asked for through the one room door and
    // the room's own object enters the screen. Every pixel behind this is already black, so the change is invisible.
    pp_audio_play("menu_select");
    _battle.gameover_choice = "title";
    global.pp.battle = undefined;
    pp_app_enter_room(PPMode.title, {}, rm_pp_title);
}

/// Put the last save back and hand control to the overworld. pp_save_apply is the only door that restores a run
/// (spec 11 rule 5), so the map, the tile, the health, the flag block, the counters, the items, the powers and the
/// music all come back through it and this card adds no second restorer.
function pp_battle_continue(_battle) {
    _battle.gameover_choice = "continue";
    if (!pp_save_apply()) {
        _battle.gameover_choice = "";
        _battle.gameover_note = "the save could not be put back";
        _battle.gameover_note_steps = 90;
        show_debug_message("PP: game over, CONTINUE failed, nothing was restored");
        return;
    }
    show_debug_message("PP: game over, CONTINUE restored the last save");
    return;
}


function pp_battle_step_result(_battle) {
    // Card R27: a defeat holds the result phase for the game over screen, so it never reaches PPBattlePhase.ended on
    // its own, and pp_battle_finished keeps the old "press Z, go back to the map" door shut for a lost fight. A win
    // and a spare keep the 30 step beat that already returned control to the caller.
    if (_battle.defeated) {
        pp_battle_step_gameover(_battle);
        return;
    }
    if (_battle.phase_steps >= PP_RESULT_STEPS) {
        pp_battle_phase_set(_battle, PPBattlePhase.ended);
    }
}

function pp_battle_finished(_battle) {
    return _battle.phase == PPBattlePhase.ended;
}

/// True from the moment the player's health reaches 0, for as long as the game over screen owns the frame (card R27).
/// It is deliberately not pp_battle_finished: a lost fight hands the screen to the game over card instead of setting
/// the 30 step result beat to ended, because that beat is the door back to the map and a defeat has no road back to
/// the map that is not CONTINUE or RETURN TO TITLE. Anything that needs to know a fight was lost, without taking the
/// door, asks this one. Two callers today: the card, and the demo walk's lose edge, which still reads
/// pp_battle_finished and so no longer sees a defeat (recorded as an ordering dependency on the R24 lane).
function pp_battle_lost(_battle) {
    return _battle.defeated;
}

function pp_battle_outcome(_battle) {
    if (_battle.defeated) return "defeat";
    // Spec 18 section 4: the fourth ending a fight can have, no victory and no defeat. The card and the overworld
    // read this word, and the scene the fight hands over to comes from pp_battle_interrupt_scene.
    if (_battle.result == PPResult.interrupt) return "interrupted";
    if (_battle.result == PPResult.spare) return "spare";
    if (_battle.result == PPResult.kill) return "kill";
    return "unresolved";
}

function pp_battle_has_talk(_battle) {
    return is_string(_battle.talk_set) && _battle.talk_set != ""
        && !is_undefined(pp_data_find(global.pp_data.dialogue.dialogue, _battle.talk_set));
}

function pp_battle_usable_item_count(_battle) {
    return array_length(_battle.actor.items);
}

/// Spec 07: spare is allowed once trust reaches the enemy's threshold, or its health is at or below its percentage.
function pp_battle_spare_allowed(_battle) {
    if (_battle.enemy_hp <= 0) return false;
    if (_battle.trust >= _battle.enemy.trust_to_spare) return true;
    return (_battle.enemy_hp <= (_battle.enemy.max_hp * _battle.enemy.spare_hp_percent / 100));
}

// ---------------------------------------------------------------------------------------------------------------
// The interruption (spec 18 section 4, card t_e5fa86d3)
//
// A fight can stop without a victory and without a defeat, and a scene does the story work. The enemy row's
// `interrupt` block says so, and the trigger is a SPARE press the enemy refuses at or below the block's threshold:
// NOT an hp crossing. Spec 18 section 8 A18-1 is the reason and it is arithmetic, not taste: rule 3 (a killing blow)
// only wins when one blow takes the bar from above the threshold all the way to 0, and the biggest legal blow is 12
// (18 with tide_step), so a crossing trigger above 11 hp of 120 (17 with the power) makes the boss unkillable on every
// route. Nothing in this section names an enemy, a scene or a route: the block comes off the row the way the phases do.

/// The enemy's interrupt block, or undefined. At most one per enemy, and the checker refuses the second (spec 18
/// section 7 refusal 7).
function pp_battle_interrupt_block(_enemy) {
    if (variable_struct_exists(_enemy, "interrupt") && is_struct(_enemy.interrupt)) return _enemy.interrupt;
    return undefined;
}

/// Does this SPARE press stop the fight instead of being refused? The order the spec writes is the order here: a dead
/// enemy is a kill, an accepted spare is a spare, and only then may the interrupt fire. The threshold is the gate on
/// the REQUEST, compared in integers exactly like a phase crossing, so no float and no rounding can move it.
function pp_battle_interrupt_ready(_battle) {
    if (_battle.enemy_hp <= 0) return false;
    if (pp_battle_spare_allowed(_battle)) return false;
    // FINAL-SCOPE D3: the Town Quay fights end in spare, kill or defeat only. An encounter row may switch the enemy's
    // interrupt off (interrupt_off), which only ever removes behaviours the formal model already allows.
    if (variable_struct_exists(_battle.encounter, "interrupt_off") && _battle.encounter.interrupt_off) return false;
    var _block = pp_battle_interrupt_block(_battle.enemy);
    if (is_undefined(_block)) return false;
    if (!variable_struct_exists(_block, "on") || _block.on != "spare_refused") return false;
    // A story beat that already happened does not happen twice. The flag is optional, and the checker proves it names
    // a real flag in data\flags.json.
    if (variable_struct_exists(_block, "unless_flag")) {
        if (pp_ledger_flag(_battle.ledger, _block.unless_flag)) return false;
    }
    if (!variable_struct_exists(_block, "hp_at_or_below")) return false;
    return (_battle.enemy_hp * 100 <= _block.hp_at_or_below * _battle.enemy.max_hp);
}

/// The route this fight is on, derived on read from the counters and the stage the way spec 10 asks (never stored).
/// `prison_stage` is the story's own boundary and lives in data\project.json, so a route key in a data row is compared
/// against a route nothing has written down (A18-4).
function pp_battle_route_name(_battle) {
    var _stage = 3;
    if (is_struct(global.pp_data.project) && variable_struct_exists(global.pp_data.project, "prison_stage")) {
        _stage = global.pp_data.project.prison_stage;
    }
    return pp_ledger_route_name(pp_ledger_route(_battle.ledger, _stage));
}

/// True when the encounter row refuses SPARE on the route this run is on. `spare_refuses_on_route` names a route key
/// (spec 07 line 33, spec 10's genocide row: the opposite entry is refused visibly). It is read in pp_command_state,
/// where every other refusal is read, because a field no code reads is a claim and not a rule (card t_905a18ce F4).
/// An empty or absent field refuses nothing: the demo's default is that mercy is always available.
function pp_battle_spare_route_refused(_battle) {
    var _enc = _battle.encounter;
    if (!is_struct(_enc)) return false;
    if (!variable_struct_exists(_enc, "spare_refuses_on_route")) return false;
    var _route = _enc.spare_refuses_on_route;
    if (!is_string(_route) || _route == "") return false;
    return (pp_battle_route_name(_battle) == _route);
}

/// The scene a finished fight hands its caller, or "" when it hands nothing over (spec 18 section 4 steps 4 and 6).
/// The caller takes this id BEFORE it clears the battle, because the row it is read from belongs to the fight.
function pp_battle_handoff_scene(_battle) {
    if (_battle.result == PPResult.interrupt) return pp_battle_interrupt_scene(_battle);
    return "";
}

/// The scene the interruption hands the fight to. One id, or the id under the route this run is on. The route is
/// derived HERE, from the counters and the exit row the fight has already written, because spec 10 recomputes the
/// route per read and never stores it: that is how a per route scene id exists without a stored route (A18-4).
/// Returns "" when the block names no scene, and the checker refuses that before the build can.
function pp_battle_interrupt_scene(_battle) {
    var _block = pp_battle_interrupt_block(_battle.enemy);
    if (is_undefined(_block) || !variable_struct_exists(_block, "scene")) return "";
    if (is_string(_block.scene)) return _block.scene;
    if (!is_struct(_block.scene)) return "";

    var _key = pp_battle_route_name(_battle);
    if (variable_struct_exists(_block.scene, _key)) return _block.scene[$ _key];
    return "";
}

/// Record the exit row and go straight to the result beat. An interruption opens no closing board: the scene that
/// takes over is where the story text lives, and spec 18 section 4 step 4 says the caller continues with no press.
/// The exit row is `turned` (PPResult.interrupt through pp_ledger_exit_of_result), which counts nothing and keeps the
/// row, so F3 shows the fight stopped rather than won or lost.
function pp_battle_enter_interrupt(_battle) {
    if (!_battle.recorded) pp_battle_record(_battle);
    _battle.messages = undefined;
    _battle.after_message = "";
    pp_battle_phase_set(_battle, PPBattlePhase.result);
    show_debug_message("PP: fight interrupted, scene " + pp_battle_interrupt_scene(_battle));
    return _battle;
}

/// Dialogue lines by id, or undefined. The checker proves every id exists before this can miss.
function pp_battle_dialogue(_id) {
    var _d = pp_data_find(global.pp_data.dialogue.dialogue, _id);
    if (is_undefined(_d)) return undefined;
    if (variable_struct_exists(_d, "lines")) return _d.lines;
    // FLOW 2026-11-03: a row written as pages is read as its lines in order, so the battle prints it the same way.
    var _out = [];
    if (variable_struct_exists(_d, "pages") && is_array(_d.pages)) {
        for (var _p = 0; _p < array_length(_d.pages); _p += 1) {
            var _page_lines = _d.pages[_p].lines;
            for (var _l = 0; _l < array_length(_page_lines); _l += 1) array_push(_out, _page_lines[_l]);
        }
    }
    if (array_length(_out) == 0) return undefined;
    return _out;
}

function pp_battle_dialogue_lines(_id) {
    var _lines = pp_battle_dialogue(_id);
    if (is_undefined(_lines)) return ["* ..."];
    return _lines;
}

// ---------------------------------------------------------------------------------------------------------------
// The battle background (card R48, spec 07's field)
//
// Card BG-BATTLE baked four 256x112 strips: corridor, wardroom, deck_night, quay_dusk. Each is drawn on the 16x16
// attribute grid as 16 by 7 cells, every cell painted from one of that scene's four background palettes, which is
// what lets it sit behind the arena without breaking the NES rules. This section puts one of them on screen.
//
// The origin is (0, 0) and it is not adjustable. The strip is exactly 7 cells tall and 16 cells wide, so its own
// attribute areas only land on the screen's 16 pixel grid when its top edge and left edge are on that grid: 0 is
// the only origin that keeps every cell boundary a multiple of 16, and the art lane's own sidecar already writes
// "strip_y": 0 for the frame it previews. The field runs to PP_MENU_TOP (168, spec 07's lower third), so the
// strip covers rows 0 to 112 and the ground band under it covers 112 to 168 in one palette role.
//
// The strip is chosen by the encounter row first and the map row second, so a fight that has been given its own
// backdrop keeps it on any map, and a fight on a map keeps the map's room. A fight that names neither draws the
// corridor strip and says nothing in play: R48's check 4, silent because a fallback is not something a player can
// act on.

/// The four strips, spelled the way the art lane's own files and the scene palette sets spell them.
function pp_battle_bg_strips() {
    return ["corridor", "wardroom", "deck_night", "quay_dusk", "quay_town", "ship_deck", "ship_office"];
}

/// The field origin. One function so the probe and the draw cannot disagree about it.
function pp_battle_bg_x() { return 0; }
function pp_battle_bg_y() { return 0; }
function pp_battle_bg_w() { return 256; }
function pp_battle_bg_h() { return 112; }

/// The message window over the field: whole 16 pixel cells from the top (0 to 48), full width, which is 48 pixels
/// of text area for the four lines a spec 05 page holds at the 8 pixel pitch of Q2 in the 2026-10-22 decisions.
/// It is cell aligned on purpose: a window that sits on whole attribute areas shares no 16x16 cell with the strip,
/// so the frame stays inside the NES rule of 3 background colours plus the backdrop per area even while a message
/// covers the top of the field. Neither "text box" is drawn over the strip's art in any other sense: the window is
/// opaque and the strip simply stops being visible behind it.
function pp_battle_text_box_x1() { return 0; }
function pp_battle_text_box_y1() { return 0; }
function pp_battle_text_box_x2() { return 256; }
function pp_battle_text_box_y2() { return 48; }

/// A strip name from data, normalised: "corridor", "bg_battle_corridor", "battle_corridor" and "BG-BATTLE corridor"
/// all resolve to a strip that exists, and anything else resolves to "" so the caller falls back. Case and spaces
/// are folded because the name is written by a person in a data row, and a strip id is not a place to be strict.
function pp_battle_bg_clean(_raw) {
    if (!is_string(_raw)) return "";
    var _s = string_lower(string_replace_all(string_replace_all(_raw, " ", "_"), "-", "_"));
    if (string_length(_s) >= 10 && string_copy(_s, 1, 10) == "bg_battle_") _s = string_delete(_s, 1, 10);
    else if (string_length(_s) >= 7 && string_copy(_s, 1, 7) == "battle_") _s = string_delete(_s, 1, 7);
    var _names = pp_battle_bg_strips();
    for (var i = 0; i < array_length(_names); i++) {
        if (_names[i] == _s) return _s;
    }
    return "";
}

/// The strip a room palette set draws on. Three of the four sets are ship rooms and each has a matching baked
/// strip; the ui set is not a room at all, so it names none and the caller keeps its fallback. deck_day draws the
/// deck at night because that is the only open deck strip that exists, and a day deck strip is not this card's art.
function pp_battle_bg_for_room(_set) {
    switch (string(_set)) {
        case "lower_deck": return "corridor";
        case "ship_cabin": return "wardroom";
        case "deck_day": return "deck_night";
        case "quay_night": return "quay_town";
    }
    return "";
}

/// The room palette set the map the player is standing on declared, or "" when no world is loaded.
function pp_battle_bg_room_set() {
    if (!variable_global_exists("pp")) return "";
    if (!is_struct(global.pp)) return "";
    if (!variable_struct_exists(global.pp, "world")) return "";
    var _world = global.pp.world;
    if (!is_struct(_world)) return "";
    if (!variable_struct_exists(_world, "map")) return "";
    var _map = _world.map;
    if (!is_struct(_map)) return "";
    if (!variable_struct_exists(_map, "room_palette")) return "";
    return string(_map.room_palette);
}

/// The strip this fight draws on. Encounter row first, map row second, corridor last, and the last one is silent.
function pp_battle_bg_name(_battle) {
    if (is_struct(_battle) && variable_struct_exists(_battle, "encounter") && is_struct(_battle.encounter)) {
        var _enc = _battle.encounter;
        if (variable_struct_exists(_enc, "bg_battle")) {
            var _own = pp_battle_bg_clean(_enc.bg_battle);
            if (_own != "") return _own;
        }
        if (variable_struct_exists(_enc, "background")) {
            var _bg = pp_battle_bg_clean(_enc.background);
            if (_bg != "") return _bg;
        }
    }

    var _from_room = pp_battle_bg_for_room(pp_battle_bg_room_set());
    if (_from_room != "") return _from_room;

    return "corridor";
}

/// The art index name of a strip: the mirror writes one row per PNG, so the name is the file's stem.
function pp_battle_bg_sprite(_name) {
    // 2026-11-01: the three weak 256x112 strips have real 256x168 scenes now; a build that has them draws them.
    var _new = pp_battle_bg_upgrade(_name);
    if (_new != string(_name) && pp_art_has("bg_battle_" + _new)) return "bg_battle_" + _new;
    return "bg_battle_" + string(_name);
}

/// Draw the field: the ground band, then the strip at the spec 07 origin. Returns the strip that was asked for, so
/// the probe can prove the row really chose it.
function pp_battle_draw_field(_battle) {
    var _name = _battle.bg_name;
    if (_name == "") _name = pp_battle_bg_name(_battle);

    // The ground band, 112 to the menu band in one role. dim is one of the four roles every set in
    // data\room_palettes.json carries (the same four the game over card spends), so RULE 0 holds in every room and
    // the band can never fall through to PP_COLOUR_MISSING.
    draw_set_colour(pp_role_colour("dim"));
    draw_rectangle(pp_battle_bg_x(), pp_battle_bg_h(), pp_battle_bg_x() + pp_battle_bg_w() - 1, PP_MENU_TOP - 1, false);

    var _sprite = pp_battle_bg_sprite(_name);
    if (pp_art_has(_sprite)) {
        pp_art_draw(_sprite, 0, pp_battle_bg_x(), pp_battle_bg_y(), PP_UNTINTED, 1);
        // A 168 row scene fills the field down to the command band; what is left of the frame is black.
        var _scene_h = pp_art_info(_sprite).frame_h;
        if (_scene_h > pp_battle_bg_h()) pp_battle_swatch("k", 0, _scene_h, PP_FRAME_W, PP_FRAME_H - _scene_h);
        return _name;
    }

    // Card t_4275136f: the strip reaches the build now. tools\sync_art.py mirrors game\sprites_src\bg\ (and the enemy
    // sheets) into game\datafiles\art, so this branch is the build that is missing the file rather than every build.
    // A missing strip is a field with no picture and never an error, and it is said once rather than every step.
    if (!_battle.bg_missing_said) {
        _battle.bg_missing_said = true;
        show_debug_message("PP battle: " + _sprite + " is not in the art index, the field draws without its strip");
    }
    return _name;
}

// ---------------------------------------------------------------------------------------------------------------
// The actors: the enemy sheet and the party's sheets (card t_4275136f)
//
// Ruling 7.5 of knowledge\PALETTE-RULINGS-2026-10-25.md: on a battle strip that draws all four heroes the enemy is
// BACKGROUND art, and the four sprite palettes are the party's. The two draws below are not interchangeable. The
// party's sheets cost one sprite triple each, which are the four reserved hero triples (ruling 7.2, the paint landed
// on card t_d5483a88); the enemy's sheet costs no sprite palette at all, because its three colours are already
// carried by the background triple of the area it stands on plus the scene's one shared backdrop. On the deck that
// is bg2 $00 $30 $02 plus $0F, which carries the sailor's sheet ($02 $0F $30) whole (rulings 15.3 and 15.4, card
// t_34b1d96a). That is why the enemy is drawn with PP_UNTINTED: it is background art standing in the background's
// own colours, not a sprite that needs a row.
//
// Every number here is the battle screen's own row in data\ui_layouts.json, read at run time instead of restated in
// code: the enemy's slot is that row's first `enemies` entry (tile 3,8 at 32x32) and the party column is its `party`
// array (four 24x32 slots at tile x 28, tile y 4, 8, 12 and 16), whose `member` names are the ids the sheets are
// named after. No hero and no enemy is named in this file, because a table in code is a second place to disagree
// with the art lane; tests\test_enemy_phases.py and tests\test_prometheus_interrupt.py already refuse an enemy name
// here for the same reason, and tests\test_battle_draw.py holds these readers to the file's own members and tiles.

/// The battle screen's row in data\ui_layouts.json, or undefined when the bundle has none. One reader, so the slots
/// below cannot disagree with each other or with the file.
function pp_battle_layout() {
    if (!is_struct(global.pp_data)) return undefined;
    if (!variable_struct_exists(global.pp_data, "ui_layouts")) return undefined;
    var _file = global.pp_data.ui_layouts;
    if (!is_struct(_file) || !is_array(_file.screens)) return undefined;
    for (var i = 0; i < array_length(_file.screens); i++) {
        if (string(_file.screens[i].name) == "battle") return _file.screens[i];
    }
    return undefined;
}

/// "24x32" as [24, 32]. A layout row states a tile rect and the pixel size a sheet is, and the pixel size is what a
/// draw call needs; the tile rect is what the tests check the pixel size against.
function pp_battle_pixels(_text) {
    var _parts = string_split(string(_text), "x");
    if (array_length(_parts) < 2) return [0, 0];
    return [real(_parts[0]), real(_parts[1])];
}

/// The battle screen's first enemy slot, in pixels: the layout's tile rect times 8, and the size its row states.
/// Undefined when there is no layout, which is a bundle the boot card has already complained about.
function pp_battle_enemy_slot() {
    var _screen = pp_battle_layout();
    if (is_undefined(_screen)) return undefined;
    if (!is_array(_screen.enemies) || array_length(_screen.enemies) == 0) return undefined;
    var _row = _screen.enemies[0];
    var _size = pp_battle_pixels(_row.pixels);
    return { x: _row.x * 8, y: _row.y * 8, w: _size[0], h: _size[1] };
}

/// The party column: one slot per member the layout names, in the file's own order, top slot first. The id is the
/// member name lowered, because the sheets are named after the hero (game\sprites_src\chars\<id>_battle.png).
function pp_battle_party_slots() {
    var _out = [];
    var _screen = pp_battle_layout();
    if (is_undefined(_screen)) return _out;
    if (!is_array(_screen.party)) return _out;
    for (var i = 0; i < array_length(_screen.party); i++) {
        var _row = _screen.party[i];
        var _size = pp_battle_pixels(_row.pixels);
        // 2026-11-02: three party members. `member` stays the sheet id; the row's `name` in the layout file is
        // the word the party panel prints under the portrait.
        var _label = variable_struct_exists(_row, "name") ? string(_row.name) : string_upper(string(_row.member));
        array_push(_out, { id: string_lower(string(_row.member)), name: _label,
                           x: _row.x * 8, y: _row.y * 8, w: _size[0], h: _size[1] });
    }
    return _out;
}

/// The art index name of a hero's battle sheet: the hero id and "_battle". tools\sync_art.py has mirrored that
/// folder since card ASSEMBLE, so the sheets were in the index before anything drew them.
function pp_battle_party_sprite(_id) {
    return string(_id) + "_battle";
}

/// The art index name of the enemy's sheet, or "" when this build has none. game\sprites_src\enemies\ holds one
/// sheet per enemy id that has art, which is why the id is the name: no table maps an enemy to a file, and a second
/// table would be a second place to disagree with the art lane. An enemy with no sheet returns "" and draws a block.
function pp_battle_enemy_sprite(_battle) {
    if (!is_struct(_battle) || !is_struct(_battle.enemy)) return "";
    if (!variable_struct_exists(_battle.enemy, "id")) return "";
    var _name = string(_battle.enemy.id);
    if (_name == "") return "";
    if (!pp_art_has(_name)) return "";
    return _name;
}

/// The frame an actor's sheet is on. The sheets are 8 fps strips (frames 0 and 1 are the idle pair and the last is
/// the hit frame), so the frame comes off the fight's own counters: the turn, at 120 steps, plus the steps since the
/// phase began. pp_art_frame_at does the wrap, so a sheet with one frame is always frame 0.
function pp_battle_actor_frame(_battle, _name) {
    return pp_art_frame_at(_name, _battle.turn * 120 + _battle.phase_steps);
}

/// The enemy, as background art in the battle screen's own enemy slot. PP_UNTINTED is the whole palette argument this
/// call makes: the sheet is drawn exactly as authored, in the three colours its sidecar names ($0F $02 $30), so no
/// sprite palette is spent on it and the strip keeps its four for the party.
function pp_battle_draw_enemy(_battle, _slot) {
    // 2026-11-01: the big battle sheet at the battle_b anchor comes first; the legacy slot is the fallback.
    if (pp_battle_draw_enemy_big(_battle)) return true;
    if (is_undefined(_slot)) return false;

    var _name = pp_battle_enemy_sprite(_battle);
    if (_name != "") {
        pp_art_draw(_name, pp_battle_actor_frame(_battle, _name), _slot.x, _slot.y, PP_UNTINTED, 1);
        return true;
    }

    // No sheet in the index for this enemy: the flat block the screen drew before the art landed, in the same slot,
    // so a fight still shows an enemy standing there. Said once per fight, not once per step.
    if (!_battle.enemy_art_said) {
        _battle.enemy_art_said = true;
        show_debug_message("PP battle: no sheet for enemy " + string(_battle.enemy.id)
            + " in the art index, the slot draws a block");
    }
    draw_set_colour(pp_role_colour("text"));
    draw_rectangle(_slot.x, _slot.y, _slot.x + _slot.w - 1, _slot.y + _slot.h - 1, false);
    return false;
}

/// The party: one battle sheet per slot the layout names, in the reserved hero triples the sheets are painted on. A
/// slot whose sheet is not in the build is skipped and the rest still draw, because one missing sheet must not empty
/// the block. Returns how many were drawn, which is the number the test and the capture both read.
function pp_battle_draw_party(_battle) {
    var _lb = pp_battle_layout_b();
    if (!is_undefined(_lb)) return pp_battle_draw_party_b(_battle, _lb);
    var _slots = pp_battle_party_slots();
    var _drawn = 0;
    for (var i = 0; i < array_length(_slots); i++) {
        var _slot = _slots[i];
        var _name = pp_battle_party_sprite(_slot.id);
        if (!pp_art_has(_name)) continue;
        pp_art_draw(_name, pp_battle_actor_frame(_battle, _name), _slot.x, _slot.y, PP_UNTINTED, 1);
        _drawn += 1;
    }
    return _drawn;
}

// ---------------------------------------------------------------------------------------------------------------
// Drawing. The field is a baked strip, the enemy and the party are their own sheets, and every other mark is a flat
// rectangle or a glyph in a palette role (spec 13 owns the final art).
//
// RULE 0 first (card R48): the battle screen spends four roles and no others, ink, paper, dim and text, the only
// four every set in data\room_palettes.json carries. The field used to ask for hazard, accent and warn, and a fight
// on the small ship's deck (ship_small, room_palette deck_day) declares none of the three, so the enemy body, the
// health bar, the cursor, the damage popup, the timing bar and the telegraph line all drew as
// PP_COLOUR_MISSING (255, 0, 255) in the one room the demo fights in. A role a set does not carry is not a colour
// the map's room palette holds, which is exactly what R48's check refuses.

// ---------------------------------------------------------------------------------------------------------------
// The HUD's numbers, and its refresh hook (card t_8dcd842f).
//
// The battle screen prints four numbers: the party's hp and will, the enemy's hp and the MERCY meter. Until this
// card each of those marks did its own division and its own clamp at the draw site, so a text line and the bar
// beside it could disagree by a rounding step, and nothing outside a draw call could say what the player was
// looking at. One reader answers for all of them here, and one hook says when a number moved.
//
// This is NOT a second stats store. pp_battle_hud_state reads the fields the fight already moves, actor.hp,
// actor.max_hp, actor.will, actor.will_max, enemy_hp, enemy.max_hp and talk_mercy over data\talk_live.json's
// will.max, and writes none of them back. The fractions are clamped to 0..1 here so no caller has to remember to,
// and every maximum is floored at 1 so a data row holding a 0 cannot divide by zero.
//
// The low band is 0.3, the same share the legacy screen's enemy bar used before this card, stated once.

/// What the HUD is showing, in one struct, read from the fight's own fields. Side effect free: a draw site, a probe
/// or a test can call it without touching the fight.
function pp_battle_hud_state(_battle) {
    var _d = pp_talk_live_data();
    var _hp = max(0, floor(_battle.actor.hp));
    var _hp_max = max(1, floor(_battle.actor.max_hp));
    var _will = max(0, floor(_battle.actor.will));
    var _will_max = max(1, floor(_battle.actor.will_max));
    var _mercy_max = max(1, floor(_d.will_max));
    var _mercy = 0;
    if (variable_struct_exists(_battle, "talk_mercy") && !is_undefined(_battle.talk_mercy)) _mercy = floor(_battle.talk_mercy);
    _mercy = clamp(_mercy, 0, _mercy_max);
    var _enemy_hp = max(0, floor(_battle.enemy_hp));
    var _enemy_max = max(1, floor(_battle.enemy.max_hp));
    return {
        hp: _hp,
        hp_max: _hp_max,
        hp_frac: clamp(_hp / _hp_max, 0, 1),
        hp_low: (_hp / _hp_max <= 0.3),
        hp_text: "HP " + string(_hp) + "/" + string(_hp_max),
        will: _will,
        will_max: _will_max,
        will_frac: clamp(_will / _will_max, 0, 1),
        will_text: "WILL " + string(_will) + "/" + string(_will_max),
        mercy: _mercy,
        mercy_max: _mercy_max,
        mercy_frac: clamp(_mercy / _mercy_max, 0, 1),
        mercy_label: string(_d.will_label),
        enemy_hp: _enemy_hp,
        enemy_max: _enemy_max,
        enemy_frac: clamp(_enemy_hp / _enemy_max, 0, 1),
        enemy_low: (_enemy_hp / _enemy_max <= 0.3)
    };
}

/// THE REFRESH HOOK. Call it immediately after any code changes the party's hp or will, the enemy's hp or the MERCY
/// meter: pp_battle_hud_refresh(_battle, "why"). It stores the state on the fight as battle.hud and writes ONE log
/// line, and only when a number actually changed, so a recording's log says when the readout stepped and to what:
///
///     PP: hud HP 20/20, WILL 3/3, MERCY 0/100, enemy hp 15/15, after fight start
///
/// It draws nothing. Every draw site calls pp_battle_hud_state itself, so a caller that forgets the hook cannot
/// leave the screen stale; it only loses the line. pp_battle_step runs pp_battle_hud_guard once a step as the
/// safety net for the two meters written outside this file (pp_battle_text's pp_talk_apply and pp_talk_live's
/// answer), so neither module needs an edit of its own to be covered.
function pp_battle_hud_refresh(_battle, _why) {
    var _hud = pp_battle_hud_state(_battle);
    var _last = undefined;
    if (variable_struct_exists(_battle, "hud") && is_struct(_battle.hud)) _last = _battle.hud;
    _battle.hud = _hud;
    if (!is_undefined(_last) && _last.hp == _hud.hp && _last.will == _hud.will
        && _last.enemy_hp == _hud.enemy_hp && _last.mercy == _hud.mercy) {
        return _hud;
    }
    show_debug_message("PP: hud " + _hud.hp_text + ", " + _hud.will_text + ", " + _hud.mercy_label + " "
        + string(_hud.mercy) + "/" + string(_hud.mercy_max) + ", enemy hp " + string(_hud.enemy_hp) + "/"
        + string(_hud.enemy_max) + ", after " + string(_why));
    return _hud;
}

/// The safety net: four integer comparisons a step while a number is still, and a refresh the moment one moves.
function pp_battle_hud_guard(_battle) {
    if (!variable_struct_exists(_battle, "hud") || !is_struct(_battle.hud)) {
        pp_battle_hud_refresh(_battle, "first step");
        return;
    }
    var _last = _battle.hud;
    if (_last.hp != _battle.actor.hp || _last.will != _battle.actor.will
        || _last.enemy_hp != _battle.enemy_hp || _last.mercy != _battle.talk_mercy) {
        pp_battle_hud_refresh(_battle, "step");
    }
}

// The party panel (battle screen B) and the legacy stat row are both inside the area the dodge arena draws over: the
// arena is 160 x 100 on 128, 120 (pp_config's arena macros), so it runs from y 70 to y 170 and swallows the panel at
// y 120 to 160 whole. During the dodge phase, which is the only phase that takes hp off the party, the number the
// hazards are lowering is underneath the bullet board and cannot be read at all. Moving the arena is not this
// card's: its size is what every pattern in data\dodge is validated against (tools\check_data.py simulates them on
// the same 160 x 100 box). Drawing the panel over the arena instead would hide the bottom 40 pixels of the board
// and the player's own marker with it, which breaks the dodging to make a number readable.
//
// So the same four numbers are printed where nothing else draws: the top left corner, above the board's first row at
// y 70. The plate is the room's ink, the letters are the sheet's own glyphs, and the two bars are the dim track and
// text fill the legacy screen already spends, so the strip asks for no role a room lacks and covers no hazard.

/// The strip's rect: x 8 to 179, y 8 to 35. The tests hold it above the arena's top edge and inside the frame.
function pp_battle_hud_strip() {
    return { x1: 8, y1: 8, x2: 179, y2: 35, text_x: 12, bar_x: 100, bar_w: 76, bar_h: 5, hp_y: 12, will_y: 24 };
}

/// One bar: dim track, text fill, whole pixels, and a fraction below one whole pixel still shows as one pixel so a
/// meter that has moved at all is visible. The same rule the screen B meters state.
function pp_battle_draw_meter(_x, _y, _w, _h, _frac) {
    draw_set_colour(pp_role_colour("dim"));
    draw_rectangle(_x, _y, _x + _w - 1, _y + _h - 1, false);
    var _fill = floor(_w * clamp(_frac, 0, 1));
    if (_frac > 0 && _fill < 1) _fill = 1;
    if (_fill <= 0) return 0;
    draw_set_colour(pp_role_colour("text"));
    draw_rectangle(_x, _y, _x + _fill - 1, _y + _h - 1, false);
    return _fill;
}

/// The readout during the dodge phase, over the corner of the field the arena does not reach.
function pp_battle_draw_hud_field(_battle) {
    var _hud = pp_battle_hud_state(_battle);
    var _s = pp_battle_hud_strip();
    draw_set_colour(pp_role_colour("ink"));
    draw_rectangle(_s.x1, _s.y1, _s.x2, _s.y2, false);
    pp_font_draw(_hud.hp_text, _s.text_x, _s.hp_y, 1);
    pp_font_draw(_hud.will_text, _s.text_x, _s.will_y, 1);
    pp_battle_draw_meter(_s.bar_x, _s.hp_y + 1, _s.bar_w, _s.bar_h, _hud.hp_frac);
    pp_battle_draw_meter(_s.bar_x, _s.will_y + 1, _s.bar_w, _s.bar_h, _hud.will_frac);
    return _hud;
}

function pp_battle_draw(_battle) {
    draw_set_alpha(1);
    draw_set_colour(pp_role_colour("paper"));
    draw_rectangle(0, 0, PP_FRAME_W, PP_FRAME_H, false);

    // Card R48: the baked strip is the field, drawn first so every actor, the arena and every window sit on top of
    // it (knowledge\SPEC-DELTAS.md T1's draw order: map, dimmer, battle field, GUI).
    pp_battle_draw_field(_battle);

    // Card t_4275136f: the actors. The enemy stands in the battle screen's own enemy slot as background art and the
    // party's sheets fill the slots its `party` array names, both read from data\ui_layouts.json. The two flat
    // rectangles that used to be here (a hero at 40,96 and an enemy block at 176,72) were the pre art stand-ins and
    // they are gone, because a placeholder left on screen beside the real draws would read as a second enemy. The
    // enemy's name, its health bar and the damage popup follow it to the left half for the same reason.
    var _layout_b = pp_battle_layout_b();
    var _enemy_slot = pp_battle_enemy_slot();
    if (!is_undefined(_layout_b)) _enemy_slot = pp_battle_enemy_rect_b(_layout_b);
    pp_battle_draw_enemy(_battle, _enemy_slot);
    pp_battle_draw_party(_battle);
    // Card PP-KNIFE: the swing, over the enemy's own slot for the first steps of the message a FIGHT opens. It is
    // drawn after the party so the arc crosses in front of the actors, and before the HUD so the enemy's name and
    // bars stay readable over it.
    pp_battle_draw_slash(_battle, _enemy_slot);
    pp_battle_draw_power_fx(_battle, _enemy_slot);

    if (!is_undefined(_layout_b)) {
        // 2026-11-01 battle screen B: the enemy's plate (name, HP, MERCY) is one window. It steps aside while the
        // timing bar, the telegraph line and the arena own the top of the field.
        if (_battle.phase != PPBattlePhase.dodge) {
            pp_battle_draw_plate_b(_battle, _layout_b);
        }
    }
    if (is_undefined(_layout_b) && !is_undefined(_enemy_slot)) {
        // Card BATTLE-FONT-WIRE: the enemy's name is the sheet's glyphs, over the slot the enemy stands in. The names
        // in data/enemies/all.json run to 11 characters (88 px) and the slot's centre would put the first glyph
        // outside the frame, so the name is centred on x 48, the nearest 8 px cell boundary that holds the longest
        // name whole (x 4 to x 92) and still reads as the enemy's own label.
        pp_font_draw_centre(_battle.enemy.name, 48, 56, 1);

        // Enemy health bar, twice the slot's width, under the enemy's own body: on the deck that is x 8 to 71,
        // y 100 to 103, inside the strip's lower band and clear of the party column.
        var _bar_w = _enemy_slot.w * 2;
        var _bar_x = _enemy_slot.x - 16;
        var _bar_y = _enemy_slot.y + _enemy_slot.h + 4;
        var _legacy_hud = pp_battle_hud_state(_battle);
        var _hp_frac = _legacy_hud.enemy_frac;
        draw_set_colour(pp_role_colour("dim"));
        draw_rectangle(_bar_x, _bar_y, _bar_x + _bar_w - 1, _bar_y + 3, false);
        draw_set_colour(pp_role_colour("text"));
        draw_rectangle(_bar_x, _bar_y, _bar_x + floor(_bar_w * _hp_frac), _bar_y + 3, false);

        // The enemy's MERCY bar (card t_ee178652). It is the same meter the authored TALK options move and the live
        // TALK answer moves (battle.talk_mercy, 0 to 100). It is drawn under the health bar because a number in a
        // debug log is not a thing a judge can see, and it is labelled MERCY and not WILL because the player's own
        // will is already printed at y 156 and two things called WILL on one screen is one thing too many.
        // Label on the first free row, bar across the whole 64 pixel track below it: a 12 pixel fill was what the
        // number-reserving layout left, and a bar a judge cannot see move is not evidence of anything.
        // Card t_8dcd842f: the label stays this exact data call because tools\capture_talk_live.py reads this line as
        // the MERCY row's position; the meter's two numbers come from the state reader below.
        pp_font_draw(pp_talk_live_data().will_label, _bar_x, _bar_y + 12, 1);
        var _will_x = _bar_x;
        var _will_y = _bar_y + 20;
        var _will_w = _bar_w;
        draw_set_colour(pp_role_colour("dim"));
        draw_rectangle(_will_x, _will_y, _will_x + _will_w - 1, _will_y + 3, false);
        draw_set_colour(pp_role_colour("text"));
        draw_rectangle(_will_x, _will_y, _will_x + floor(_will_w * _legacy_hud.mercy_frac), _will_y + 3, false);
    }

    // Player health and will. Card BATTLE-FONT-WIRE wrote this as `HP 12 OF 12` because the sheet had no slash;
    // card SHEET-GLYPH-GAP (t_f476435e, decision D13) grew the sheet a slash and the two brackets, so the line now
    // reads the way the rest of the idiom writes it. 22 characters at the slice's numbers, x 16 to x 192, inside the
    // frame.
    var _shake_x = 0;
    if (_battle.shake > 0) _shake_x = ((_battle.shake div 2) mod 2 == 0) ? 3 : -3;
    if (is_undefined(_layout_b)) {
        // Card t_8dcd842f: the row's two numbers and their text come from the one reader, the same struct the bars
        // and the dodge phase's strip use, so the line cannot disagree with a meter drawn from it.
        var _row_hud = pp_battle_hud_state(_battle);
        pp_font_draw(_row_hud.hp_text + "   " + _row_hud.will_text, 16 + _shake_x, 156, 1);
    }

    if (_battle.phase == PPBattlePhase.intro) {
        if (_battle.phase_steps < PP_INTRO_FLASH_STEPS && (_battle.phase_steps div 4) mod 2 == 0) {
            draw_set_alpha(0.7);
            draw_set_colour(pp_role_colour("text"));
            draw_rectangle(0, 0, PP_FRAME_W, PP_FRAME_H, false);
            draw_set_alpha(1);
        }
    }

    // Card R48: the arena draws before the menu band, because spec 08 dims "the rest of the field" and spec 07's
    // command band is not field: the box frame reaches row 170, and with the band drawn first those 2 pixels would be
    // painted over the command window's top border. Drawing the band last keeps the overhang inside the field.
    if (_battle.phase == PPBattlePhase.dodge && !is_undefined(_battle.arena)) {
        pp_arena_draw(_battle.arena);
        // Card t_8dcd842f: the board covers the party panel whole (the arena runs from y 70 to y 170 and the panel
        // sits at y 120 to 160), so the same numbers are printed in the corner above it while the player dodges.
        // Drawn after the arena because the arena dims the whole frame first.
        pp_battle_draw_hud_field(_battle);
    }

    // Playtest fix: whose turn it is, named in a window at the top of the field while a command is being chosen.
    if (!is_undefined(_layout_b) && _battle.phase == PPBattlePhase.menu && is_undefined(_battle.messages)
        && !pp_talk_live_open_now(_battle)) {
        var _who = pp_battle_active_slot(_battle);
        if (!is_undefined(_who)) pp_battle_draw_turn_banner(string(_who.name) + "'S TURN");
    }

    if (!is_undefined(_layout_b) && _battle.phase != PPBattlePhase.menu && _battle.phase != PPBattlePhase.resolve) {
        pp_battle_draw_band_frame();
    }
    if (_battle.phase == PPBattlePhase.menu || _battle.phase == PPBattlePhase.resolve) {
        // Card R30: while a talk is open the band draws its three options instead of the command list, and the prompt
        // takes the message window. Both shapes are spec 16 section 1: the options are the enemy's own three lines.
        // Card t_ee178652: while the live entry box is up the band is drawn empty, so the screen does not jump a
        // panel away from the player mid sentence and no command can be picked underneath a text box.
        if (pp_talk_live_open_now(_battle)) pp_battle_draw_band_empty();
        else if (_battle.talk_stage != "") pp_talk_draw_options(_battle);
        else if (_battle.sub_stage != "") pp_battle_draw_sub(_battle);
        else pp_battle_draw_menu(_battle);
    }

    if (_battle.phase == PPBattlePhase.resolve) {
        pp_battle_draw_bar(_battle);
    }

    // Card R48: the message window sits on whole 16 pixel cells so it shares no attribute area with the strip.
    // Card t_ee178652: the live entry box owns the same window while it is open, before the board branch, because a
    // typed line is not a message board and drawing one over the other would print the box under a reply.
    if (pp_talk_live_open_now(_battle)) {
        pp_battle_draw_message_box();
        pp_talk_live_draw(_battle);
    } else if (!is_undefined(_battle.messages)) {
        pp_battle_draw_message_box();
        // Card R30: a baked reply draws at spec 19's 8 pixel pitch with the hint on the row under it (Q2 and Q9), and
        // every other line keeps spec 05's pitch. The window does not grow for either.
        if (_battle.talk_reply) {
            pp_talk_board_draw(_battle.messages, pp_talk_text_x(), pp_talk_text_y());
            // The hint waits until the reply has finished typing, so a half typed line never sits above a whole hint.
            if (pp_text_board_done(_battle.messages)) pp_talk_hint_draw(_battle.talk_hint);
        } else {
            pp_text_board_draw(_battle.messages, 16, 16);
        }
    }

    // Playtest fix: after a TALK the mercy it earned shows beside the enemy for a second, as "+35 MERCY".
    if (_battle.mercy_popup_steps > 0 && !is_undefined(_enemy_slot)) {
        // The font has no plus glyph, so the sign is two bars drawn into the two leading spaces of the line.
        var _mercy_text = "  " + string(_battle.mercy_popup) + " " + string(pp_talk_live_data().will_label);
        var _mercy_cx = _enemy_slot.x + _enemy_slot.w * 0.5;
        pp_font_draw_plated_centre(_mercy_text, _mercy_cx, 62, 1);
        pp_battle_draw_plus(floor(_mercy_cx - pp_font_width(_mercy_text) * 0.5) + 4, 62 + 4);
    }
    if (_battle.popup_steps > 0 && _battle.popup_enemy && !is_undefined(_enemy_slot)) {
        // Card BATTLE-FONT-WIRE: the number is the sheet's glyphs on a plate of the room's ink, because it rises over
        // the enemy's sheet, and white on a light body is not a number a player can read. Card t_4275136f moves it
        // from x 200 to the enemy's own slot centre with the enemy it belongs to.
        pp_font_draw_plated_centre("-" + string(_battle.popup_value), _enemy_slot.x + _enemy_slot.w * 0.5,
                                   (is_undefined(_layout_b) ? 120 : 84) - clamp(PP_DAMAGE_POPUP_STEPS + 20 - _battle.popup_steps, 0, PP_DAMAGE_POPUP_STEPS), 1);
    }

    if (_battle.phase == PPBattlePhase.telegraph) {
        var _warn = "here it comes";
        if (variable_struct_exists(_battle.enemy, "telegraph_line")) _warn = _battle.enemy.telegraph_line;
        if (is_undefined(_layout_b)) pp_font_draw_centre(_warn, PP_FRAME_W * 0.5, 96, 1);
        else pp_battle_draw_telegraph_b(_warn);
    }

    // Hit flash: two flickers of the text role over the whole frame, no new colour.
    if (_battle.hurt_flash > 0 && (_battle.hurt_flash div 2) mod 2 == 1) {
        draw_set_alpha(0.5);
        draw_set_colour(pp_role_colour("text"));
        draw_rectangle(0, 0, PP_FRAME_W, PP_FRAME_H, false);
        draw_set_alpha(1);
    }

    // Card R27: a lost fight fades out here and the game over frame takes the screen.
    if (_battle.defeated && _battle.phase == PPBattlePhase.result) {
        pp_battle_draw_gameover(_battle);
    }

    // Card t_855887d8: a won fight ends on its victory panel. Drawn last so it sits over the field, the actors, the
    // plate and the command band, which is where the panel in pp_app's battle draw used to stand.
    if (pp_battle_victory_shown(_battle)) pp_battle_draw_victory(_battle);
}

/// The game over screen (spec 07 acceptance 4, spec 13 look). Two parts and both are whole pixels: the 12 step fade
/// over the last fight frame, then a static card.
///
/// RULE 0 first (knowledge\ART-BIBLE.md line 283): the frame invents no colour and no role. It spends four roles,
/// ink, paper, dim and text, which are the only four every palette set in data\room_palettes.json carries (the deck,
/// the cabin, the lower deck and the ui set all name them, while hazard and warn are in some and not others), so the
/// screen reads the same in every room and no role can fall through to PP_COLOUR_MISSING. Four of the 16 colours
/// spec 13 allows, and none of them blended: the fade is one rectangle over the whole frame whose alpha steps in
/// twelfths, and a blended pixel there is the app's own fade, not part of the card.
///
/// The card carries no asterisk, because the 8x8 sheet has no glyph for one and a missing glyph is a box on screen.
function pp_battle_draw_gameover(_battle) {
    var _fade = pp_battle_gameover_fade_steps();

    // The fade out. Nothing else is drawn over it, so the last fight frame is what the player sees go dark.
    if (_battle.phase_steps <= _fade) {
        draw_set_alpha(_battle.phase_steps / _fade);
        draw_set_colour(pp_role_colour("ink"));
        draw_rectangle(0, 0, PP_FRAME_W, PP_FRAME_H, false);
        draw_set_alpha(1);
        return;
    }

    if (_battle.gameover_pixel_rows == 0) {
        _battle.gameover_pixel_rows = 1;
        show_debug_message("PP: game over frame, " + string(_fade) + " step fade, 4 roles (ink, paper, dim, text)");
    }

    // Black card, then the 1 pixel outer line of spec 05 and the 2 pixel frame it sits inside (spec 13 font and UI).
    draw_set_colour(pp_role_colour("ink"));
    draw_rectangle(0, 0, PP_FRAME_W, PP_FRAME_H, false);
    draw_set_colour(pp_role_colour("dim"));
    draw_rectangle(63, 63, 193, 177, false);
    draw_set_colour(pp_role_colour("paper"));
    draw_rectangle(64, 64, 192, 176, false);
    draw_set_colour(pp_role_colour("ink"));
    draw_rectangle(66, 66, 190, 174, false);

    // Card BATTLE-FONT-WIRE: the card's title, its rule and every row are the sheet's glyphs now. The card's inner
    // ink area is x 66 to x 190, 124 px, which is 15 glyphs a row: a sentence wraps there at the sheet's 8 px pitch
    // and the two rows it can take land inside the card's bottom edge at y 174.
    var _card_cols = pp_font_cols(124);
    pp_font_draw_centre("GAME OVER", PP_FRAME_W * 0.5, 78, 1);

    // The rule under the title: 2 pixels, dim, no gradient and no shadow (spec 13 line and shape).
    draw_set_colour(pp_role_colour("dim"));
    draw_rectangle(96, 94, 160, 96, false);

    // The enemy is named on the card, because this screen is the only place the run says what took the player down.
    // No asterisk: the 8x8 sheet carries no glyph for one, and this is a card and not a dialogue line (spec 05).
    pp_font_draw_wrapped_centre(string(_battle.enemy.name) + " stands over you.",
        PP_FRAME_W * 0.5, 102, _card_cols, 8, 1);

    var _rows = pp_battle_gameover_rows();
    var _can_continue = pp_battle_gameover_can_continue();
    for (var i = 0; i < array_length(_rows); i++) {
        var _label = _rows[i];
        var _enabled = (i != 0) || _can_continue;
        var _y = 132 + i * 16;
        var _w = pp_font_width(_label);
        var _x = floor(PP_FRAME_W * 0.5 - _w * 0.5);

        // One ink (rule 6): a row that cannot be picked is ruled through rather than greyed, and the row the cursor is
        // on carries a 2 px rule under it rather than a lighter label. The old frame spent three roles on three states
        // of the same nine glyphs, which the sheet cannot do without a multiply no PPU can output.
        if (!_enabled) pp_font_draw_centre_struck(_label, PP_FRAME_W * 0.5, _y, 1);
        else pp_font_draw_centre(_label, PP_FRAME_W * 0.5, _y, 1);

        if (i == _battle.gameover_cursor && _enabled && ((_battle.phase_steps div 15) mod 2 == 0)) {
            draw_set_colour(pp_role_colour("text"));
            draw_rectangle(_x, _y + 9, _x + _w - 1, _y + 10, false);
        }
    }

    // The card has no room left for a sentence once its rows and its cursor rule are drawn: 8 px cells are 2.6 times
    // the width of the old default font, and the two row notes here are 27 and 30 characters. So the sentence sits
    // on the black band under the card, one full width row at 30 columns, which is inside the frame and clear of the
    // card's bottom edge at y 177. It is the same sentence in the same place in the flow: it appears when a row is
    // refused and lasts 90 steps.
    var _note_cols = pp_font_cols(PP_FRAME_W - 16);
    if (_battle.gameover_choice == "wait") {
        pp_font_draw_wrapped_centre("reading the last save. paperwork", PP_FRAME_W * 0.5, 182, _note_cols, 8, 1);
    } else if (_battle.gameover_note_steps > 0 && _battle.gameover_note != "") {
        pp_font_draw_wrapped_centre(_battle.gameover_note, PP_FRAME_W * 0.5, 182, _note_cols, 8, 1);
    }
}

/// The command band with nothing in it. Card t_ee178652: while the live entry box is up the band keeps the frame the
/// command list had, so the screen around the box does not jump, and no label can be read as a command that could be
/// pressed while the player is typing.
function pp_battle_draw_band_empty() {
    pp_battle_draw_band_frame();
}

function pp_battle_draw_menu(_battle) {
    var _lb = pp_battle_layout_b();
    var _y = PP_MENU_TOP + (is_undefined(_lb) ? 8 : 10);
    var _pitch = is_undefined(_lb) ? 20 : 14;
    pp_battle_draw_band_frame();

    var _table = pp_command_table();
    for (var i = 0; i < array_length(_table); i++) {
        var _entry = _table[i];
        var _state = pp_command_state(_battle, _entry.id);
        var _x = 24 + (i mod 2) * 104;
        var _yy = _y + (i div 2) * _pitch;
        // Card BATTLE-FONT-WIRE: the label is the sheet's glyphs in the sheet's one ink. A refused entry used to be
        // drawn in the dim role, which the sheet cannot do without a multiply no PPU can output, so it is ruled
        // through instead (rule 6); the cursor arrow still marks the row the player is on.
        if (_state.enabled) pp_font_draw(_entry.label, _x, _yy, 1);
        else pp_font_draw_struck(_entry.label, _x, _yy, 1);
        if (i == _battle.cursor) {
            if (!is_undefined(_lb) && pp_art_has("spr_pp_menu_cursor")) {
                pp_art_draw("spr_pp_menu_cursor", 0, _x - 12, _yy, PP_UNTINTED, 1);
            } else {
                draw_set_colour(pp_role_colour("text"));
                draw_triangle(_x - 10, _yy, _x - 10, _yy + 8, _x - 4, _yy + 4, false);
            }
        }
    }

    if (_battle.cursor_note_steps > 0 && _battle.cursor_note != "") {
        // The reason a row is refused, one row on the band's bottom line at 28 columns. It sat at PP_FRAME_H - 20
        // before, which crosses the third label row at 216 once a glyph is 8 px tall; at PP_FRAME_H - 16 its 8 px
        // clear the labels' bottom edge at 224 and the band's own border at 232.
        pp_font_draw_wrapped(_battle.cursor_note, 16, PP_FRAME_H - (is_undefined(_lb) ? 16 : 20), pp_font_cols(PP_FRAME_W - 32), 8, 1);
    } else {
        // Card PP-KNIFE (t_503707c8): the menu text for the weapon. The band's bottom line is empty whenever nothing
        // is refused, and the row the player's hand points with is the one that should say what the hand is holding.
        // The name is data (data/items.json), so this line renames itself with it; a fight with no weapon draws
        // nothing here rather than a label with nothing after it. 22 characters at the demo's name, in the 28 the
        // line holds.
        var _held = pp_battle_weapon_name(_battle);
        if (_held != "") pp_font_draw("HELD: " + _held, 16, PP_FRAME_H - (is_undefined(_lb) ? 16 : 20), 1);
    }
}

function pp_battle_draw_bar(_battle) {
    var _lb = pp_battle_layout_b();
    if (!is_undefined(_lb) && pp_art_has("spr_pp_window")) {
        pp_battle_draw_timing_b(_battle, _lb);
        return;
    }
    var _y = 120;
    draw_set_colour(pp_role_colour("dim"));
    draw_rectangle(48, _y, 208, _y + 6, false);
    draw_set_colour(pp_role_colour("ink"));
    draw_rectangle(126, _y - 2, 130, _y + 8, false);
    draw_set_colour(pp_role_colour("text"));
    draw_rectangle(48 + floor(1.6 * _battle.bar_pos) - 1, _y - 4, 48 + floor(1.6 * _battle.bar_pos) + 1, _y + 10, false);
    pp_font_draw("Z", 48, _y + 12, 1);
}


// ---------------------------------------------------------------------------------------------------------------
// Battle screen B (2026-11-01 redesign). The geometry is the battle_b row of data\ui_layouts.json and nothing here
// restates it: tools\render_battle_visuals.py reads the same row and the same sheets and draws this screen offline, so
// the pictures in output\battle_visuals_2026-11-01 are this code's own layout. Windows are the project's nine slice
// window sheet, letters are the 8x8 font, the cursor is spr_pp_menu_cursor, and every bar colour is cut out of the
// bg_battle_hud swatch atlas (PP_UNTINTED art), so the screen invents no colour and asks for no role a room lacks.

/// The battle_b layout (a top level key of data\ui_layouts.json, outside the three screens the UI gate counts), or
/// undefined when the bundle has none and the legacy draw runs unchanged.
function pp_battle_layout_b() {
    if (!variable_global_exists("pp_data") || !is_struct(global.pp_data)) return undefined;
    if (!variable_struct_exists(global.pp_data, "ui_layouts")) return undefined;
    var _file = global.pp_data.ui_layouts;
    if (!is_struct(_file) || !variable_struct_exists(_file, "battle_b")) return undefined;
    return _file.battle_b;
}

/// A flat rectangle in one atlas colour: one pixel cut from the swatch cell and stretched, so a bar is exact art.
function pp_battle_swatch(_key, _x, _y, _w, _h) {
    if (_w <= 0 || _h <= 0) return false;
    var _lb = pp_battle_layout_b();
    if (is_undefined(_lb)) return false;
    var _sw = _lb.swatches;
    if (!variable_struct_exists(_sw, _key)) return false;
    var _info = pp_art_info(_sw.sprite);
    if (is_undefined(_info)) return false;
    var _cell = _sw.cell;
    draw_sprite_part_ext(_info.sprite, 0, _sw[$ _key] * _cell + _cell div 2, _cell div 2, 1, 1, _x, _y, floor(_w), floor(_h), PP_UNTINTED, 1);
    return true;
}

/// A meter: grey outline, black track, a fill colour and its one pixel highlight row. Whole pixels only.
function pp_battle_bar_b(_x, _y, _w, _h, _frac, _fill, _hi) {
    pp_battle_swatch("grey", _x, _y, _w, _h);
    pp_battle_swatch("k", _x + 1, _y + 1, _w - 2, _h - 2);
    var _n = floor((_w - 2) * clamp(_frac, 0, 1));
    if (_frac > 0 && _n < 1) _n = 1;
    pp_battle_swatch(_fill, _x + 1, _y + 1, _n, _h - 2);
    pp_battle_swatch(_hi, _x + 1, _y + 1, _n, 1);
}

/// One window in the project's nine slice sheet, size in 8 pixel tiles; a drawn box when the sheet is missing.
function pp_battle_window_b(_x, _y, _w, _h) {
    if (pp_window_draw(_x, _y, _w, _h, 1)) return true;
    draw_set_colour(pp_role_colour("paper"));
    draw_rectangle(_x, _y, _x + _w * 8 - 1, _y + _h * 8 - 1, false);
    draw_set_colour(pp_role_colour("dim"));
    draw_rectangle(_x, _y, _x + _w * 8 - 1, _y + _h * 8 - 1, true);
    return false;
}

/// The command band's frame, drawn in every phase so the lower part of the screen is never an empty slab.
function pp_battle_draw_band_frame() {
    var _lb = pp_battle_layout_b();
    if (!is_undefined(_lb) && pp_art_has("spr_pp_window")) {
        var _m = _lb.command;
        pp_battle_window_b(_m.x, _m.y, _m.w, _m.h);
        return;
    }
    draw_set_colour(pp_role_colour("paper"));
    draw_rectangle(8, PP_MENU_TOP, PP_FRAME_W - 8, PP_FRAME_H - 8, false);
    draw_set_colour(pp_role_colour("dim"));
    draw_rectangle(8, PP_MENU_TOP, PP_FRAME_W - 8, PP_FRAME_H - 8, true);
}

/// The message window over the top of the field (the text board and the live entry box draw inside it).
function pp_battle_draw_message_box() {
    var _lb = pp_battle_layout_b();
    if (!is_undefined(_lb) && pp_art_has("spr_pp_window")) {
        var _g = _lb.message;
        pp_battle_window_b(_g.x, _g.y, _g.w, _g.h);
        return;
    }
    draw_set_colour(pp_role_colour("paper"));
    draw_rectangle(pp_battle_text_box_x1(), pp_battle_text_box_y1(),
                   pp_battle_text_box_x2() - 1, pp_battle_text_box_y2() - 1, false);
    draw_set_colour(pp_role_colour("dim"));
    draw_rectangle(pp_battle_text_box_x1(), pp_battle_text_box_y1(),
                   pp_battle_text_box_x2() - 1, pp_battle_text_box_y2() - 1, true);
}

/// The big enemy frame as a rect: bottom centre anchored on the scene's floor (battle_b enemy row).
function pp_battle_enemy_rect_b(_lb) {
    var _e = _lb.enemy;
    return { x: _e.cx - _e.frame_w div 2, y: _e.feet - _e.frame_h + 1, w: _e.frame_w, h: _e.frame_h };
}

/// The art name of the enemy's big sheet: the row's own battle_sprite when it names one, else its id plus the suffix.
function pp_battle_enemy_big_name(_battle) {
    if (!is_struct(_battle) || !is_struct(_battle.enemy)) return "";
    var _lb = pp_battle_layout_b();
    if (is_undefined(_lb)) return "";
    var _name = "";
    if (variable_struct_exists(_battle.enemy, "battle_sprite")) _name = string(_battle.enemy.battle_sprite);
    else if (variable_struct_exists(_battle.enemy, "id")) _name = string(_battle.enemy.id) + string(_lb.enemy.suffix);
    if (_name == "" || !pp_art_has(_name)) return "";
    return _name;
}

/// True for the first steps of the message a FIGHT or a POWER opens: the enemy shows its hit frame and shudders.
function pp_battle_enemy_hit_now(_battle) {
    if (_battle.phase != PPBattlePhase.message) return false;
    if (_battle.action != PPCommand.fight && _battle.action != PPCommand.power) return false;
    return (_battle.popup_steps > 0 && _battle.phase_steps < 18);
}

/// The enemy, large, standing on the scene's floor. Frames 0 and 1 are a one pixel breath, frame 2 is the hit.
function pp_battle_draw_enemy_big(_battle) {
    var _lb = pp_battle_layout_b();
    if (is_undefined(_lb)) return false;
    var _e = _lb.enemy;
    var _hit = pp_battle_enemy_hit_now(_battle);
    var _shake = 0;
    if (_hit) _shake = ((_battle.phase_steps div 2) mod 2 == 0) ? 2 : -2;
    if (pp_battle_fx_running(_battle) && _battle.power_anim == "quake") _shake = ((_battle.phase_steps div 2) mod 2 == 0) ? 3 : -3;
    var _name = pp_battle_enemy_big_name(_battle);
    if (_name != "" && pp_battle_fx_running(_battle) && _battle.power_anim == "age") {
        return pp_battle_draw_aged(_battle, _name, _e.cx - _e.frame_w div 2, _e.feet - _e.frame_h + 1, _e.frame_w, _e.frame_h);
    }
    if (_name != "" && _battle.dissolve_active) {
        return pp_battle_draw_dissolve(_battle, _name, _e.cx - _e.frame_w div 2, _e.feet - _e.frame_h + 1, _e.frame_w, _e.frame_h);
    }
    if (_name != "" && _battle.result == PPResult.kill && _battle.phase != PPBattlePhase.menu) {
        // Once it has broken apart the enemy stays gone for the closing board and the victory panel.
        if (_battle.dissolve_steps >= PP_DISSOLVE_STEPS) return true;
    }
    if (_name != "") {
        var _f = (_battle.phase_steps div 30) mod 2;
        if (_hit && pp_art_frames(_name) > 2) _f = 2;
        pp_art_draw(_name, _f, _e.cx - _e.frame_w div 2 + _shake, _e.feet - _e.frame_h + 1, PP_UNTINTED, 1);
        return true;
    }
    // An enemy with no big sheet keeps its small one, at the same anchor and the same scale.
    var _old = pp_battle_enemy_sprite(_battle);
    if (_old != "") {
        var _info = pp_art_info(_old);
        pp_art_draw(_old, pp_battle_actor_frame(_battle, _old), _e.cx - _info.frame_w div 2 + _shake,
                    _e.feet - _info.frame_h + 1, PP_UNTINTED, 1);
        return true;
    }
    return false;
}

// ---------------------------------------------------------------------------------------------------------------
// FINAL-SCOPE 2026-11-03: the three POWER animations. Every mark is a flat rectangle cut from the HUD swatch atlas (or
// the enemy's own sheet), so no colour outside the strip's art is ever drawn. `phase_steps` of the message that
// announces the move is the clock, PP_POWER_FX_STEPS long.

/// A hash that is the same on every machine: the animations place their parts with it.
function pp_battle_fx_hash(_a, _b) {
    return ((_a * 73 + _b * 151 + _a * _b * 7) mod 97 + 97) mod 97;
}

function pp_battle_draw_power_fx(_battle, _slot) {
    if (is_undefined(_slot) || !pp_battle_fx_running(_battle)) return false;
    var _s = _battle.phase_steps;
    var _cx = _slot.x + _slot.w div 2;
    var _feet = _slot.y + _slot.h;
    switch (_battle.power_anim) {
        case "bolt_sky":
            // A charge flash, then a thick jagged bolt falls from the top of the frame onto the enemy, then a ring.
            if (_s < 10 && (_s div 2) mod 2 == 0) pp_battle_swatch("white", 0, 48, PP_FRAME_W, 4);
            if (_s >= 10 && _s < 44) {
                var _top = 48;
                var _bottom = _slot.y + _slot.h div 2;
                var _reach = min(_bottom, _top + (_s - 10) * 14);
                for (var _by = _top; _by < _reach; _by += 6) {
                    var _off = ((_by div 6) mod 2 == 0) ? -5 : 5;
                    pp_battle_swatch("will_hi", _cx + _off - 3, _by, 10, 6);
                    pp_battle_swatch("white", _cx + _off - 1, _by, 5, 6);
                }
                if (_s >= 14 && pp_art_has("spr_pp_master_bolt")) {
                    var _f = 1 + min(2, (_s - 14) div 8);
                    var _info = pp_art_info("spr_pp_master_bolt");
                    draw_sprite_part_ext(_info.sprite, 0, _f * _info.frame_w, 0, _info.frame_w, _info.frame_h,
                                         _cx - _info.frame_w, _slot.y + _slot.h div 2 - _info.frame_h, 2, 2, PP_UNTINTED, 1);
                }
                if (_s >= 16 && (_s div 3) mod 2 == 0) pp_battle_swatch("white", _slot.x - 8, _slot.y + 8, _slot.w + 16, 2);
            }
            break;
        case "age":
            pp_battle_draw_hourglass(_cx + _slot.w div 2 + 8, _slot.y + 14, _s);
            break;
        case "quake":
            // Gem shards rise out of the ground in a row under the enemy, each a pointed prism.
            var _keys = ["mercy_hi", "will_hi", "hp_hi", "gold", "mercy", "will_hi", "gold"];
            for (var i = 0; i < 7; i++) {
                var _cap = 14 + (pp_battle_fx_hash(i, 5) mod 14);
                var _h = floor(clamp((_s - i * 3) * 1.4, 0, _cap));
                if (_h <= 0) continue;
                var _gx = _cx - 42 + i * 14;
                for (var r = 0; r < _h; r++) {
                    var _w = (r < 6) ? 2 + r : 8;
                    var _yy = _feet + 4 - _h + r;
                    pp_battle_swatch(_keys[i], _gx - _w div 2, _yy, _w, 1);
                    pp_battle_swatch("white", _gx - _w div 2 + 1, _yy, 1, 1);
                }
            }
            // The ground splits: dark cracks run out from under the enemy.
            if (_s > 4) {
                for (var c = 0; c < 6; c++) {
                    var _len = min(28, (_s - 4) * 2);
                    pp_battle_swatch("k", _cx - 44 + c * 16, _feet + 6 + (c mod 2) * 3, _len div 3, 2);
                }
            }
            break;
    }
    return true;
}

/// A clock motif: an hourglass whose sand runs from the top bulb to the bottom while the enemy ages.
function pp_battle_draw_hourglass(_x, _y, _s) {
    var _p = clamp(_s / (PP_POWER_FX_STEPS - 6), 0, 1);
    for (var r = 0; r < 8; r++) {
        var _w = 14 - r * 2;
        pp_battle_swatch("white", _x + (14 - _w) div 2, _y + r, _w, 1);
        pp_battle_swatch("white", _x + (14 - _w) div 2, _y + 15 - r, _w, 1);
    }
    pp_battle_swatch("white", _x - 2, _y - 2, 18, 2);
    pp_battle_swatch("white", _x - 2, _y + 16, 18, 2);
    // sand: the top bulb drains, the bottom pile grows, one falling grain between
    var _top = floor(6 * (1 - _p));
    for (var s = 0; s < _top; s++) pp_battle_swatch("gold", _x + 3 + s div 2, _y + 1 + (6 - s), 8 - s, 1);
    var _bot = floor(6 * _p);
    for (var s = 0; s < _bot; s++) pp_battle_swatch("gold", _x + 3 + s div 2, _y + 14 - s, 8 - s, 1);
    if (_p < 1) pp_battle_swatch("gold", _x + 6, _y + 7 + (_s mod 4), 2, 2);
    // clock ticks beside it, one more lit every few steps
    var _ticks = floor(_s / 5) mod 8;
    for (var t = 0; t <= _ticks; t++) pp_battle_swatch("grey", _x - 8 + (t mod 2) * 30, _y + t * 3, 2, 2);
}

/// The enemy growing old: bands of its sheet fade to a scanline dither one after another, black cracks spread over it,
/// the top of the figure sags, and in the last steps the lowest bands crumble away and fall as grey grit.
function pp_battle_draw_aged(_battle, _name, _x, _y, _w, _h) {
    var _info = pp_art_info(_name);
    if (is_undefined(_info)) return false;
    var _s = _battle.phase_steps;
    var _p = clamp(_s / (PP_POWER_FX_STEPS - 8), 0, 1);
    var _band = 4;
    var _bands = _h div _band;
    for (var b = 0; b < _bands; b++) {
        var _sag = floor(_p * 3 * (1 - b / _bands));
        var _old = (pp_battle_fx_hash(b, 3) < _p * 97);
        var _drop = (_s > PP_POWER_FX_STEPS - 22 && b > _bands - 7
                     && pp_battle_fx_hash(b, 9) < (_s - (PP_POWER_FX_STEPS - 22)) * 5);
        if (_drop) continue;
        if (_old) {
            for (var r = (_s div 2) mod 2; r < _band; r += 2) {
                draw_sprite_part_ext(_info.sprite, 0, 0, b * _band + r, _w, 1, _x, _y + b * _band + r + _sag, 1, 1, PP_UNTINTED, 1);
            }
        } else {
            draw_sprite_part_ext(_info.sprite, 0, 0, b * _band, _w, _band, _x, _y + b * _band + _sag, 1, 1, PP_UNTINTED, 1);
        }
    }
    if (_s > PP_POWER_FX_STEPS - 22) {
        for (var c = 0; c < 14; c++) {
            var _gx = _x + 8 + (pp_battle_fx_hash(c, 2) * (_w - 16)) div 97;
            var _gy = _y + _h - 14 + (_s - (PP_POWER_FX_STEPS - 22)) * 2 + (c mod 3) * 3;
            if (_gy < _y + _h + 24) pp_battle_swatch("grey", _gx, _gy, 3, 3);
        }
    }
    var _cracks = floor(_p * 7);
    for (var k = 0; k < _cracks; k++) {
        var _kx = _x + 8 + (pp_battle_fx_hash(k, 11) * (_w - 16)) div 97;
        var _ky = _y + 10 + (pp_battle_fx_hash(k, 17) * (_h - 30)) div 97;
        for (var j = 0; j < 7; j++) pp_battle_swatch("k", _kx + ((j mod 2) * 2) - j div 2, _ky + j * 2, 2, 2);
    }
    return true;
}

/// The one row POWER or ITEM opens in the command band: what it is, what it does, and the two keys.
function pp_battle_draw_sub(_battle) {
    pp_battle_draw_band_frame();
    var _y = PP_MENU_TOP + 10;
    if (_battle.sub_stage == "power") {
        var _power = pp_battle_member_power(_battle);
        var _who = pp_battle_active_slot(_battle);
        if (is_undefined(_power)) return false;
        pp_font_draw(string(is_struct(_who) ? _who.name : "") + ": " + string(_power.name), 24, _y, 1);
        pp_font_draw("DAMAGE " + string(_power.power) + "  COST " + string(_power.cost), 24, _y + 14, 1);
    } else {
        // Minimal read of the item under the cursor so non-heal rows (no heal field) cannot crash the band; the full
        // item picker is a separate task.
        var _ic = clamp(_battle.item_cursor, 0, max(0, array_length(_battle.actor.items) - 1));
        var _item = (array_length(_battle.actor.items) > 0) ? _battle.actor.items[_ic] : undefined;
        if (is_undefined(_item)) return false;
        var _stat = "";
        if (variable_struct_exists(_item, "heal")) _stat = "HEAL " + string(_item.heal);
        else if (variable_struct_exists(_item, "will_heal")) _stat = "WILL " + string(_item.will_heal);
        else if (variable_struct_exists(_item, "damage")) _stat = "DAMAGE " + string(_item.damage);
        pp_font_draw(string(_item.name), 24, _y, 1);
        pp_font_draw(_stat + "  LEFT " + string(array_length(_battle.actor.items)), 24, _y + 14, 1);
    }
    pp_font_draw("Z USE   X BACK", 24, _y + 34, 1);
    return true;
}

/// The turn banner: a window at the top of the field with its text on the first interior row (the window's own top
/// ring is the 8 pixels above it), so no glyph row falls on the border.
function pp_battle_draw_turn_banner(_text) {
    var _tiles = clamp(string_length(_text) + 2, 3, 32);
    var _x = (PP_FRAME_W - _tiles * 8) div 2;
    pp_battle_window_b(_x, 8, _tiles, 3);
    pp_font_draw(_text, _x + 8, 16, 1);
    return true;
}

/// A plus sign, 7 pixels across, centred on a point: two bars cut from the white swatch.
function pp_battle_draw_plus(_cx, _cy) {
    pp_battle_swatch("white", _cx - 3, _cy - 1, 7, 2);
    pp_battle_swatch("white", _cx - 1, _cy - 3, 2, 7);
    return true;
}

/// True while this slot's marker is drawn: its command is being chosen, or its swing is playing.
function pp_battle_turn_marker_now(_battle, _slot_index) {
    if (_battle.phase == PPBattlePhase.menu || _battle.phase == PPBattlePhase.resolve) return true;
    return (_battle.phase == PPBattlePhase.message && _battle.striker == _slot_index);
}

/// The party panel: the layout's party members as portraits, then one shared HP bar and one shared WILL bar.
function pp_battle_draw_party_b(_battle, _lb) {
    var _q = _lb.panel;
    pp_battle_window_b(_q.x, _q.y, _q.w, _q.h);
    var _slots = pp_battle_party_slots();
    var _shake_x = 0;
    if (_battle.shake > 0) _shake_x = ((_battle.shake div 2) mod 2 == 0) ? 3 : -3;
    var _drawn = 0;
    for (var i = 0; i < array_length(_slots); i++) {
        var _name = pp_battle_party_sprite(_slots[i].id);
        if (!pp_art_has(_name)) continue;
        var _f = 0;
        if (_battle.actor.hp <= 0 && pp_art_frames(_name) > 6) _f = 6;
        // FINAL-SCOPE D2: the member swinging shows the sheet's three attack frames, one every PP_SLASH_FRAME_STEPS.
        if (_battle.striker == i && _battle.phase == PPBattlePhase.message && pp_art_frames(_name) > 4) {
            _f = 2 + min(2, _battle.phase_steps div PP_SLASH_FRAME_STEPS);
        }
        var _px = _q.party_x + i * _q.party_step + _shake_x;
        pp_art_draw(_name, _f, _px, _q.party_y, PP_UNTINTED, 1);
        // Playtest fix: the member whose command is being chosen carries a bobbing gold arrow above the portrait.
        if (i == pp_battle_next_striker(_battle) && pp_battle_turn_marker_now(_battle, i)) {
            var _bob = (_battle.phase_steps div 10) mod 2;
            for (var _r = 0; _r < 6; _r++) {
                pp_battle_swatch("gold", _px + 12 - (11 - _r * 2) div 2, _q.party_y - 14 + _r + _bob, 11 - _r * 2, 1);
            }
        }
        // The member's name under the portrait (the layout's own `name`), centred on the 24 px sheet.
        pp_font_draw_centre(_slots[i].name, _px + _q.name_dx, _q.name_y, 1);
        _drawn += 1;
    }
    pp_battle_swatch("grey", _q.rule_x, _q.party_y + 1, 1, 30);
    // Card t_8dcd842f: the panel's two lines and two meters both come off pp_battle_hud_state, so the number a
    // player reads and the bar under it can never be one step apart.
    var _hud = pp_battle_hud_state(_battle);
    pp_font_draw(_hud.hp_text, _q.stat_x + _shake_x, _q.hp_y, 1);
    pp_battle_bar_b(_q.stat_x + _shake_x, _q.hp_bar_y, _q.bar_w, _q.bar_h, _hud.hp_frac,
                    _hud.hp_low ? "low" : "hp", _hud.hp_low ? "low_hi" : "hp_hi");
    pp_font_draw(_hud.will_text, _q.stat_x + _shake_x, _q.will_y, 1);
    pp_battle_bar_b(_q.stat_x + _shake_x, _q.will_bar_y, _q.bar_w, _q.bar_h, _hud.will_frac, "will", "will_hi");
    return _drawn;
}

/// The enemy's plate: its name, its health and its MERCY meter (the same meter the TALK options move).
function pp_battle_draw_plate_b(_battle, _lb) {
    var _p = _lb.plate;
    pp_battle_window_b(_p.x, _p.y, _p.w, _p.h);
    pp_font_draw_centre(string(_battle.enemy.name), _p.x + _p.w * 4, _p.name_y, 1);
    // Card t_8dcd842f: the plate's two meters read the same struct as the party's, so the MERCY bar the TALK
    // options move is drawn from the value the fight holds and not from a second clamp at the draw call.
    var _hud = pp_battle_hud_state(_battle);
    pp_font_draw("HP " + string(_hud.enemy_hp) + "/" + string(_hud.enemy_max), _p.label_x, _p.hp_y, 1);
    pp_battle_bar_b(_p.bar_x, _p.hp_y + 1, _p.bar_w, _p.bar_h, _hud.enemy_frac,
                    _hud.enemy_low ? "low" : "hp", _hud.enemy_low ? "low_hi" : "hp_hi");
    pp_font_draw(_hud.mercy_label, _p.label_x, _p.mercy_y, 1);
    pp_battle_bar_b(_p.bar_x, _p.mercy_y + 1, _p.bar_w, _p.bar_h, _hud.mercy_frac, "mercy", "mercy_hi");
}

/// The enemy's telegraph line, in a window at the top of the field instead of text laid over the picture.
function pp_battle_draw_telegraph_b(_text) {
    var _tiles = clamp(string_length(_text) + 2, 3, 32);
    var _x = (PP_FRAME_W - _tiles * 8) div 2;
    pp_battle_window_b(_x, 8, _tiles, 3);
    pp_font_draw(_text, _x + 8, 12, 1);
}

/// The FIGHT timing bar in a window at the top of the field: track, gold sweet spot, white marker, the Z hint.
function pp_battle_draw_timing_b(_battle, _lb) {
    var _t = _lb.timing;
    pp_battle_window_b(_t.x, _t.y, _t.w, _t.h);
    pp_battle_bar_b(_t.bar_x, _t.bar_y, _t.bar_w, _t.bar_h, 0, "hp", "hp_hi");
    pp_battle_swatch("gold", _t.bar_x + _t.bar_w div 2 - 3, _t.bar_y + 1, 6, _t.bar_h - 2);
    pp_battle_swatch("white", _t.bar_x + floor(1.6 * _battle.bar_pos) - 1, _t.bar_y - 3, 3, _t.bar_h + 6);
    pp_font_draw("Z", _t.bar_x, _t.bar_y + 11, 1);
}

/// The three weak strips and the scenes that replace them: a legacy name resolves to its new scene when the build has it.
function pp_battle_bg_upgrade(_name) {
    switch (string(_name)) {
        case "quay_dusk": return "quay_town";
        case "deck_night": return "ship_deck";
        case "wardroom": return "ship_office";
    }
    return string(_name);
}

// ---------------------------------------------------------------------------------------------------------------
// The victory panel (card t_855887d8)
//
// A fight that is won used to stop on nothing: a paper rectangle with the bare outcome word on it, drawn out of the
// director's own file. The panel here is a window in the battle screen's own nine slice (pp_battle_window_b, the same
// frame the enemy plate, the party panel, the telegraph and the command band draw), with a paper field inside it, the
// word VICTORY, the outcome word the fight chose, and the one key that leaves. It invents no colour: the frame is art
// the other windows already draw, the field is the paper role, and the words are the sheet's own glyphs.
//
// The geometry is data (data/ui_layouts.json, battle_b.victory), so the offline renderer and this draw call cannot
// disagree about where the panel is. The legacy branch is used only when the layout is absent, and it is the old
// rectangle with the same three words, so a build without the battle screen still ends a fight on a panel.

/// True while a WON fight shows its victory panel: the fight chose kill or spare, its result beat has started, and the
/// fight is not handing the screen to a scene. The interruption is excluded by its own outcome (PPResult.interrupt),
/// and a defeat by both fields, so the game over card keeps the frame a lost fight hands it.
function pp_battle_victory_shown(_battle) {
    if (!is_struct(_battle)) return false;
    if (_battle.defeated) return false;
    if (_battle.result != PPResult.kill && _battle.result != PPResult.spare) return false;
    if (pp_battle_handoff_scene(_battle) != "") return false;
    return _battle.phase == PPBattlePhase.result || _battle.phase == PPBattlePhase.ended;
}

/// The panel itself. The three words are the state's own: "VICTORY" is the title, pp_battle_outcome is the word the
/// fight wrote (kill or spare), and the prompt is drawn only once pp_battle_finished, because before that the mode
/// still refuses a press and a prompt that cannot be taken is a lie.
function pp_battle_draw_victory(_battle) {
    var _lb = pp_battle_layout_b();
    if (is_undefined(_lb) || !variable_struct_exists(_lb, "victory")) {
        pp_battle_draw_victory_plain(_battle);
        return 0;
    }

    var _v = _lb.victory;
    var _x2 = _v.x + _v.w * 8 - 1;
    var _y2 = _v.y + _v.h * 8 - 1;

    // The frame first, then the paper field inside its own 8 pixel border. The panel is a window, not a hole: the
    // words sit on the role the screen's text is read against, and the frame is the HUD's.
    pp_battle_window_b(_v.x, _v.y, _v.w, _v.h);
    draw_set_colour(pp_role_colour("paper"));
    draw_rectangle(_v.x + 8, _v.y + 8, _x2 - 8, _y2 - 8, false);

    // One rule under the title, the same dim hairline the party panel rules its sprite column with.
    draw_set_colour(pp_role_colour("dim"));
    draw_line_width(_v.x + 16, _v.title_y + 9, _x2 - 16, _v.title_y + 9, 1);

    var _cx = _v.x + _v.w * 4;
    pp_font_draw_centre("VICTORY", _cx, _v.title_y, 1);
    pp_font_draw_centre(pp_battle_outcome(_battle), _cx, _v.word_y, 1);
    if (pp_battle_finished(_battle)) pp_font_draw_centre("press Z", _cx, _v.press_y, 1);
    return 1;
}

/// The same panel for a build that carries no battle_b layout: the rectangle the old draw call used, a dim outline so
/// it is a window and not a fill, and the same three words in the same order.
function pp_battle_draw_victory_plain(_battle) {
    draw_set_colour(pp_role_colour("paper"));
    draw_rectangle(40, 100, PP_FRAME_W - 40, 140, false);
    draw_set_colour(pp_role_colour("dim"));
    draw_rectangle(40, 100, PP_FRAME_W - 40, 140, true);
    draw_line_width(56, 110, PP_FRAME_W - 56, 110, 1);
    pp_font_draw_centre("VICTORY", PP_FRAME_W * 0.5, 101, 1);
    pp_font_draw_centre(pp_battle_outcome(_battle), PP_FRAME_W * 0.5, 112, 1);
    if (pp_battle_finished(_battle)) pp_font_draw_centre("press Z", PP_FRAME_W * 0.5, 126, 1);
    return 0;
}
