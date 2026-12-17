/// pp_battle_director: one turn based fight as an explicit state machine (spec 07).
/// All numbers come from data\ or pp_config. The director never spawns hazards itself: it hands the pattern to
/// pp_dodge_arena and waits (spec 07 rule 7).
/// Provenance: knowledge\PROVENANCE.md, entry "battle state machine and turn loop".

// ---------------------------------------------------------------------------------------------------------------
// PARTY-INDEPENDENCE (2026-12-12): every member has their own hp, will, weapon and status effects. knowledge\PARTY-INDEPENDENCE-2026-12-12.md
// The run keeps one small record per member in ledger.members[id] = { hp, max_hp, will, will_max, weapon }. A ledger
// with none (a new run, an old save) derives them: the lead from ledger.hp and the equip flags, anyone else at full.

/// The member the old single hp pool belonged to.
function pp_party_lead_id() {
    var _lead = global.pp_data.party.characters[0];
    return variable_struct_exists(_lead, "member") ? string(_lead.member) : string(_lead.id);
}

/// The party.json characters row for a member id: the row whose `member` matches, then whose `id` matches, else the first.
function pp_party_character(_member) {
    var _rows = global.pp_data.party.characters;
    for (var i = 0; i < array_length(_rows); i++) {
        if (variable_struct_exists(_rows[i], "member") && string(_rows[i].member) == string(_member)) return _rows[i];
    }
    for (var j = 0; j < array_length(_rows); j++) {
        if (string(_rows[j].id) == string(_member)) return _rows[j];
    }
    return _rows[0];
}

/// True when party.json has a characters row of its own for this member id (not the first row standing in).
function pp_party_character_exists(_member) {
    var _rows = global.pp_data.party.characters;
    for (var i = 0; i < array_length(_rows); i++) {
        if (variable_struct_exists(_rows[i], "member") && string(_rows[i].member) == string(_member)) return true;
        if (string(_rows[i].id) == string(_member)) return true;
    }
    return false;
}

/// The saved record of one member, or undefined when the ledger has none for them.
function pp_party_state(_ledger, _member) {
    if (!is_struct(_ledger) || !variable_struct_exists(_ledger, "members") || !is_struct(_ledger.members)) return undefined;
    if (!variable_struct_exists(_ledger.members, string(_member))) return undefined;
    return _ledger.members[$ string(_member)];
}

/// The member's hp between fights: their record, else (the lead only) the old single ledger.hp, else full.
function pp_party_member_hp(_ledger, _member, _max) {
    var _st = pp_party_state(_ledger, _member);
    if (is_struct(_st) && variable_struct_exists(_st, "hp")) return clamp(_st.hp, 0, _max);
    if (string(_member) == pp_party_lead_id() && is_struct(_ledger) && variable_struct_exists(_ledger, "hp")) return clamp(_ledger.hp, 0, _max);
    return _max;
}

/// PHASE P (2026-12-13, Nayil): a member's WILL between fights is their record's, not a fresh full pool. A record with no will (an old
/// save) or no record at all starts full, so older saves load unchanged. A save star (pp_party_heal_all) still refills it.
function pp_party_member_will(_ledger, _member, _max) {
    var _st = pp_party_state(_ledger, _member);
    if (is_struct(_st) && variable_struct_exists(_st, "will")) return clamp(_st.will, 0, _max);
    return _max;
}

/// The record of a member, made when the ledger has none. Never overwrites one that exists.
function pp_party_state_ensure(_ledger, _member) {
    if (!variable_struct_exists(_ledger, "members") || !is_struct(_ledger.members)) _ledger.members = {};
    var _st = pp_party_state(_ledger, _member);
    if (is_struct(_st)) return _st;
    var _c = pp_party_character(_member);
    _st = { hp: pp_party_member_hp(_ledger, _member, _c.max_hp), max_hp: _c.max_hp, will: _c.will_max, will_max: _c.will_max };
    var _w = pp_equip_flag_weapon(_ledger, _member);
    if (_w != "") _st.weapon = _w;
    _ledger.members[$ string(_member)] = _st;
    return _st;
}

/// A save star: every member back to full hp and will, the lead's old mirror field too.
function pp_party_heal_all(_ledger) {
    var _rows = global.pp_data.party.characters;
    for (var i = 0; i < array_length(_rows); i++) {
        var _id = variable_struct_exists(_rows[i], "member") ? string(_rows[i].member) : string(_rows[i].id);
        if (_id == "percy" && (pp_ledger_flag(_ledger, "percy_lost") || pp_ledger_flag(_ledger, "percy_dead") || pp_ledger_flag(_ledger, "percy_killed"))) continue;
        var _st = pp_party_state_ensure(_ledger, _id);
        _st.hp = _rows[i].max_hp;
        _st.will = _rows[i].will_max;
        _st.effects = [];
        if (_id == pp_party_lead_id()) _ledger.hp = _rows[i].max_hp;
    }
}

/// One member's fight record.
function pp_battle_member_make(_id, _c, _ledger, _hp) {
    return {
        id: _id,
        name: _c.name,
        hp: _hp,
        max_hp: _c.max_hp,
        power_multiplier: _c.power_multiplier,
        will: pp_party_member_will(_ledger, _id, _c.will_max),
        will_max: _c.will_max,
        powers: pp_battle_saved_powers(_ledger, _c),
        items: [],
        weapon: undefined,
        effects: pp_battle_effects_from_ledger(_ledger, _id),
        extra_used: false
    };
}

/// PHASE M 2026-12-13: status effects persist between battles. A member's record in ledger.members[id].effects is a list of
/// { id, turns_left }; a new fight starts the member with exactly those instances (not fresh, so they tick at the first
/// round end), and the commit at the end of a fight writes the survivors back. Turns are counted in battle rounds only:
/// each member's effects tick once per round end (pp_battle_tick_effects), the overworld never ticks them, and a save
/// star clears them with the heal. An older save has no effects key, which reads as none.
function pp_battle_effects_from_ledger(_ledger, _id) {
    var _out = [];
    var _st = pp_party_state(_ledger, _id);
    if (!is_struct(_st) || !variable_struct_exists(_st, "effects") || !is_array(_st.effects)) return _out;
    for (var i = 0; i < array_length(_st.effects); i++) {
        var _e = _st.effects[i];
        if (!is_struct(_e) || !variable_struct_exists(_e, "id") || !variable_struct_exists(_e, "turns_left")) continue;
        var _def = pp_battle_status_def(_e.id);
        if (is_undefined(_def) || _e.turns_left <= 0 || _e.id == "knocked_out") continue;
        array_push(_out, { id: _def.id, name: _def.name, turns_left: _e.turns_left, flash: 0, fresh: false });
    }
    return _out;
}

/// The saved shape of an effect list: { id, turns_left } per instance still running.
function pp_battle_effects_to_record(_effects) {
    var _out = [];
    if (!is_array(_effects)) return _out;
    for (var i = 0; i < array_length(_effects); i++) {
        if (_effects[i].turns_left > 0 && _effects[i].id != "knocked_out") array_push(_out, { id: _effects[i].id, turns_left: _effects[i].turns_left });
    }
    return _out;
}

/// The fight's party: one record per joined slot in the layout's order (alternating turn order), falling back to a lone
/// member built from the party row when the layout names no slot. The item bag is one shared array.
function pp_battle_members_build(_party, _ledger, _legacy_hp) {
    var _out = [];
    var _slots = pp_battle_party_slots();
    var _bag = undefined;
    // Percy-holds-the-knife fix: every fight starts from a ledger where nobody shares a unique weapon.
    pp_equip_enforce(_ledger);
    for (var i = 0; i < array_length(_slots); i++) {
        var _id = string(_slots[i].id);
        var _c = pp_party_character(_id);
        var _m = pp_battle_member_make(_id, _c, _ledger, pp_party_member_hp(_ledger, _id, _c.max_hp));
        if (is_undefined(_bag)) _bag = pp_battle_start_items(_c, _ledger);
        _m.items = _bag;
        // The member's OWN weapon (record, else their own default), never the party row of whoever is first.
        var _own = pp_battle_member_weapon(_id);
        _m.weapon = is_undefined(_own) ? pp_battle_weapon(_c) : _own;
        array_push(_out, _m);
    }
    if (array_length(_out) == 0) {
        var _solo = pp_battle_member_make(string(_party.id), _party, _ledger, _legacy_hp);
        _solo.items = pp_battle_start_items(_party, _ledger);
        _solo.weapon = pp_battle_weapon(_party);
        array_push(_out, _solo);
    }
    return _out;
}

/// PHASE N 2026-12-13: the slot of the first knocked out member (0 hp), or -1.
function pp_battle_first_knocked_out(_battle) {
    for (var i = 0; i < array_length(_battle.party); i++) if (_battle.party[i].hp <= 0) return i;
    return -1;
}

/// Bring a knocked out member back: hp = the heal amount (at least 1, at most max), the KNOCKED OUT status removed.
function pp_battle_revive_member(_battle, _i, _amount) {
    var _m = _battle.party[_i];
    _m.hp = clamp(_amount, 1, _m.max_hp);
    var _list = (_i == _battle.party_index) ? _battle.actor_effects : _m.effects;
    for (var k = array_length(_list) - 1; k >= 0; k--) if (_list[k].id == "knocked_out") array_delete(_list, k, 1);
}

/// How many members are still standing.
function pp_battle_party_alive(_battle) {
    var _n = 0;
    for (var i = 0; i < array_length(_battle.party); i++) if (_battle.party[i].hp > 0) _n += 1;
    return _n;
}

/// The slot index of the first member still standing, or 0 when nobody is.
function pp_battle_first_alive(_battle) {
    for (var i = 0; i < array_length(_battle.party); i++) if (_battle.party[i].hp > 0) return i;
    return 0;
}

/// True when the member in slot _i is down. A fight with no party list reads the actor.
function pp_battle_member_down(_battle, _i) {
    if (!variable_struct_exists(_battle, "party") || _i < 0 || _i >= array_length(_battle.party)) return _battle.actor.hp <= 0;
    return _battle.party[_i].hp <= 0;
}

/// Make member _i the actor. The status effects of the one leaving are kept on its record and the new one's loaded, so
/// the effect list every reader uses (actor_effects) is always the actor's own.
function pp_battle_set_actor(_battle, _i) {
    if (_i < 0 || _i >= array_length(_battle.party)) return false;
    _battle.party[_battle.party_index].effects = _battle.actor_effects;
    _battle.party_index = _i;
    _battle.actor = _battle.party[_i];
    _battle.actor_effects = _battle.actor.effects;
    return true;
}

/// The enemy answers one living member, chosen on the fight's own rng (a lone member draws nothing, so one member
/// fights replay as before). The chosen member becomes the actor for the dodge.
function pp_battle_pick_target(_battle) {
    var _alive = [];
    for (var i = 0; i < array_length(_battle.party); i++) if (_battle.party[i].hp > 0) array_push(_alive, i);
    if (array_length(_alive) == 0) return -1;
    var _pick = _alive[0];
    if (array_length(_alive) > 1) _pick = _alive[pp_rng_int(_battle.rng, 0, array_length(_alive) - 1)];
    pp_battle_set_actor(_battle, _pick);
    _battle.target = _pick;
    return _pick;
}

/// The fight is over without a defeat: every member's hp goes back to the ledger. A member who went down is back on
/// their feet at 1 hp. ledger.hp keeps mirroring the lead, which is what the pause menu and old builds read.
function pp_battle_members_commit(_battle) {
    if (array_length(_battle.party) > 0) _battle.party[_battle.party_index].effects = _battle.actor_effects;
    for (var i = 0; i < array_length(_battle.party); i++) {
        var _m = _battle.party[i];
        var _st = pp_party_state_ensure(_battle.ledger, _m.id);
        _st.hp = clamp(_m.hp, 1, _m.max_hp);
        _st.max_hp = _m.max_hp;
        _st.will = clamp(_m.will, 0, _m.will_max);   // PHASE P: what is left, not a refill
        _st.will_max = _m.will_max;
        _st.effects = pp_battle_effects_to_record(_m.effects);
        if (is_struct(_m.weapon)) _st.weapon = string(_m.weapon.id);
        if (string(_m.id) == pp_party_lead_id()) _battle.ledger.hp = _st.hp;
    }
    pp_equip_enforce(_battle.ledger);
    if (!variable_struct_exists(_battle.ledger, "hp") || array_length(_battle.party) == 0) _battle.ledger.hp = _battle.actor.hp;
}

/// Build a fight. party is one character entry from data\characters\party.json, enemy and encounter are data entries.
function pp_battle_new(_encounter, _enemy, _party, _ledger) {
    var _hp = _party.max_hp;
    if (variable_struct_exists(_ledger, "hp")) _hp = _ledger.hp;

    // A new fight starts with a clean exit record (spec 10 rule 6). The run's counters above it are untouched.
    pp_ledger_begin_fight(_ledger);
    var _members = pp_battle_members_build(_party, _ledger, _hp);

    var _battle = {
        encounter: _encounter,
        enemy: _enemy,
        // PARTY-INDEPENDENCE 2026-12-12: one record per joined member (own hp, will, weapon, powers, status effects).
        // actor is a reference to the member whose command is being chosen, or who the enemy is hitting now, so
        // every reader of actor.hp and actor.will lands on exactly one member. party_index says which one.
        actor: _members[0],
        party: _members,
        party_index: 0,
        target: -1,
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
        // R3 wire: the big sheet this fight draws, once a phase row names a sprite. Battle local on purpose:
        // the enemy row is the shared data struct, so writing its battle_sprite would leak the transform into
        // the next fight. pp_battle_enemy_big_name reads this first, then the row.
        enemy_battle_sprite: "",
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
        // Phase transition (2026-12-17): a crossing row that names a sprite and transition_steps holds the swap
        // in phase_pending_sprite and counts phase_flash_steps down as the visible flash; phase_quip is a row's
        // one line quip, played on the board pp_battle_after_message already opens for phase_line, and
        // phase_quip_pending marks that the pending sprite waits for that board to close before it lands. The
        // enemy_phase counter above is what makes every crossing land exactly once.
        phase_quip: "",
        phase_pending_sprite: "",
        phase_quip_pending: false,
        phase_flash_steps: 0,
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
        equip_cursor: 0,
        // Item kinds and status effects (2026-11-24): the item row the ITEM list is on, and the effect instances each
        // side carries ({ id, name, turns_left }). Both start empty, so a fight with no effect plays as it always did.
        item_cursor: 0,
        actor_effects: [],
        enemy_effects: [],
        // STATUS lane 2026-11-28: snow_used marks the party's bonus round as taken; effect_log holds lines an effect
        // earned mid-round (an enemy hit that inflicted something) until the round closes and prints them.
        snow_used: false,
        member_again: false,
        effect_log: [],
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
        // Gun card 2026-11-30: crit feedback (freeze frame, screen flash, sparkle, big number) and the reticle command.
        // ret is the live reticle sequence while a gun FIGHT runs, undefined for the timing bar.
        freeze: 0,
        crit_fx: 0,
        crit_flash: 0,
        popup_crit: false,
        last_crit: false,
        crit_pending: false,
        ret: undefined,
        // Trident card 2026-12-13: the thrust command's live state (hold to draw back, release in the window, press at impact).
        thr: undefined,
        // Playtest batch 2026-12-13: the Master Bolt's conduit command (four pulses to meet), undefined otherwise.
        cdt: undefined,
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
    if (variable_struct_exists(_enemy, "talk_dialogue")) _battle.talk_set = pp_morality_dialogue_id(_enemy.talk_dialogue);
    pp_battle_apply_fear(_battle);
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
/// lands on the same hp on every machine and halving max_hp in data moves every band with it. A row may also carry
/// mercy_at_or_above (2026-12-17): entered when the mercy meter, always out of 100, reaches it. Either condition
/// entered first fires the row, once, through the counter in pp_battle_enemy_phase_sync. This is the only
/// threshold comparison in the director.
function pp_battle_enemy_phase_reached(_battle, _row) {
    var _hp_hit = false;
    if (variable_struct_exists(_row, "hp_at_or_below")) {
        _hp_hit = (_battle.enemy_hp * 100 <= _row.hp_at_or_below * _battle.enemy.max_hp);
    }
    var _mercy_hit = false;
    if (variable_struct_exists(_row, "mercy_at_or_above") && variable_struct_exists(_battle, "talk_mercy")) {
        _mercy_hit = (_battle.talk_mercy >= _row.mercy_at_or_above);
    }
    return (_hp_hit || _mercy_hit);
}

/// Apply every crossing the current hp has reached, in data order, once each. The pool only grows, the attack only
/// moves to the row's own range, the TALK set only changes when the row names one, and the row's line is queued for
/// pp_battle_after_message to play once before the enemy's turn. Called from pp_battle_hurt_enemy, which is the only
/// place enemy hp moves.
function pp_battle_enemy_phase_sync(_battle) {
    if (_battle.enemy_hp <= 0) return _battle;
    var _rows = pp_battle_enemy_phases(_battle.enemy);
    while (_battle.enemy_phase < array_length(_rows)) {
        var _row = _rows[_battle.enemy_phase];
        if (!pp_battle_enemy_phase_reached(_battle, _row)) break;
        _battle.enemy_phase += 1;
        if (variable_struct_exists(_row, "pattern_id")) array_push(_battle.pattern_pool, _row.pattern_id);
        if (variable_struct_exists(_row, "attack")) _battle.attack_range = _row.attack;
        if (variable_struct_exists(_row, "talk_set")) _battle.talk_set = pp_morality_dialogue_id(_row.talk_set);
        // A row's one line quip replaces its line_id board (2026-12-17): pp_battle_after_message opens it the
        // same way, once, before the enemy's turn.
        if (variable_struct_exists(_row, "quip")) _battle.phase_quip = string(_row.quip);
        else if (variable_struct_exists(_row, "line_id")) _battle.phase_line = pp_morality_dialogue_id(_row.line_id);
        // R3 wire: a phase row may name the big sheet from this crossing on. Swap the enemy battle_sprite
        // to the phase sprite when present, battle local, so the transform figure replaces the old one.
        // A row with transition_steps holds that swap behind its flash and its quip board instead: pending
        // here, landed in pp_battle_after_message when the board closes, so neither the flash nor the line
        // ever shows the new figure early and the counter above keeps the whole crossing to once.
        if (variable_struct_exists(_row, "sprite")) {
            if (variable_struct_exists(_row, "transition_steps") && _row.transition_steps > 0) {
                _battle.phase_pending_sprite = string(_row.sprite);
                _battle.phase_flash_steps = _row.transition_steps;
                _battle.phase_quip_pending = true;
            } else {
                _battle.enemy_battle_sprite = string(_row.sprite);
            }
        }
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

/// True when this weapon row can be wielded by _member. The row's `wielder` is the primary member; a `wielders`
/// array (R2: knife and flintlock are shared by Zander and Percy) lists every member, and `pass_on_death_to`
/// (R2: the trident is Percy only until a `pass_flag` such as percy_dead is set) hands the row to one member.
function pp_equip_wields(_row, _member, _flags = undefined) {
    var _m = string(_member);
    if (is_undefined(_flags)) _flags = pp_equip_live_flags();
    if (variable_struct_exists(_row, "wielders") && is_array(_row.wielders)) {
        for (var i = 0; i < array_length(_row.wielders); i++) if (string(_row.wielders[i]) == _m) return true;
    }
    if (variable_struct_exists(_row, "wielder") && string(_row.wielder) == _m) return true;
    if (variable_struct_exists(_row, "pass_on_death_to") && variable_struct_exists(_row, "pass_flag")
        && string(_row.pass_on_death_to) == _m && pp_equip_flag_in(_flags, string(_row.pass_flag))) return true;
    return false;
}

/// The flag table of the live ledger, or undefined.
function pp_equip_live_flags() {
    if (!variable_global_exists("pp_ledger") || !is_struct(global.pp_ledger)) return undefined;
    if (!variable_struct_exists(global.pp_ledger, "flags") || !is_struct(global.pp_ledger.flags)) return undefined;
    return global.pp_ledger.flags;
}

/// True when a flag table (ledger flags, or the flags of a save document where 1 means set) has this flag on.
function pp_equip_flag_in(_flags, _name) {
    if (!is_struct(_flags) || !variable_struct_exists(_flags, string(_name))) return false;
    var _v = _flags[$ string(_name)];
    return ((is_real(_v) || is_bool(_v)) && _v >= 0.5);
}

/// BUG FIX 2026-12-12 (Percy held dad's good knife while Zander did too): a UNIQUE weapon exists once. Single copy rows
/// are marked `unique` in data/items.json, and every row with an own_flag (found once in the story) counts as unique.
function pp_equip_unique(_row) {
    if (variable_struct_exists(_row, "unique") && _row.unique) return true;
    return variable_struct_exists(_row, "own_flag");
}

/// The weapon row whose wielder is this member id, or undefined.
function pp_battle_member_weapon(_member) {
    // Gun card: the equipped weapon (or the member's default) comes first; the scan below is the old fallback.
    var _eq = pp_equip_current(_member);
    if (!is_undefined(_eq)) return _eq;
    if (!variable_global_exists("pp") || !is_struct(global.pp)) return undefined;
    if (!variable_struct_exists(global.pp, "data") || !is_struct(global.pp.data)) return undefined;
    if (!variable_struct_exists(global.pp.data, "item_by_id") || !is_struct(global.pp.data.item_by_id)) return undefined;
    var _by = global.pp.data.item_by_id;
    var _names = variable_struct_get_names(_by);
    for (var i = 0; i < array_length(_names); i++) {
        var _row = _by[$ _names[i]];
        if (!is_struct(_row) || !variable_struct_exists(_row, "wielder")) continue;
        if (!variable_struct_exists(_row, "kind") || string(_row.kind) != "weapon") continue;
        if (!pp_equip_wields(_row, _member)) continue;
        if (string(_row.wielder) == string(_member)) return _row;
    }
    return undefined;
}

// ---------------------------------------------------------------------------------------------------------------
// Gun card (2026-11-30): the equipment system. Weapons are rows of data/items.json (kind weapon, wielder = member id).
// A row with an `own_flag` is owned once that story flag is set; a row without one is always owned (the default).
// A row with an `equip_flag` is the equipped one while that flag is set. Both flags live in the ledger, so the save
// already carries them and a save from before the gun loads with neither set: the default stays in hand.

/// Every weapon row, in data order.
function pp_equip_rows() {
    var _out = [];
    if (!variable_global_exists("pp_data") || !is_struct(global.pp_data)) return _out;
    if (!variable_struct_exists(global.pp_data, "items") || !is_struct(global.pp_data.items)) return _out;
    var _all = global.pp_data.items.items;
    if (!is_array(_all)) return _out;
    for (var i = 0; i < array_length(_all); i++) {
        var _row = _all[i];
        if (!is_struct(_row) || !variable_struct_exists(_row, "kind") || string(_row.kind) != "weapon") continue;
        array_push(_out, _row);
    }
    return _out;
}

function pp_equip_flag_set(_name) {
    if (!variable_global_exists("pp_ledger") || !is_struct(global.pp_ledger)) return false;
    return pp_ledger_flag(global.pp_ledger, string(_name)) ? true : false;
}

/// True when the player holds this weapon: no own_flag means always, otherwise the flag. _flags is optional (a save
/// document or another ledger); the live ledger is read when it is left out.
function pp_equip_owned(_row, _flags = undefined) {
    if (is_undefined(_flags)) _flags = pp_equip_live_flags();
    // R2: own_kill_tier stays as a generic owned-from-tier path; the Master Bolt now uses own_flag (own_master_bolt).
    if (variable_struct_exists(_row, "own_kill_tier") && pp_kill_tier() >= _row.own_kill_tier) return true;
    if (!variable_struct_exists(_row, "own_flag")) return !variable_struct_exists(_row, "own_kill_tier");
    return pp_equip_flag_in(_flags, _row.own_flag);
}

/// The weapon row with this id, or undefined.
function pp_equip_row_by_id(_id) {
    var _rows = pp_equip_rows();
    for (var i = 0; i < array_length(_rows); i++) if (string(_rows[i].id) == string(_id)) return _rows[i];
    return undefined;
}

/// The id of this member's OWN default weapon: the weapon named in their data\characters\party.json row (Zander: dad's
/// good knife, Percy: the trident) when they can wield and own it, else the first owned row they wield. "" for none.
/// Never another member's signature weapon: a row the member cannot wield is never a default.
function pp_equip_default_id(_member, _flags = undefined) {
    if (is_undefined(_flags)) _flags = pp_equip_live_flags();
    if (pp_party_character_exists(_member)) {
        var _c = pp_party_character(_member);
        if (variable_struct_exists(_c, "weapon")) {
            var _r = pp_equip_row_by_id(string(_c.weapon));
            if (!is_undefined(_r) && pp_equip_wields(_r, _member, _flags) && pp_equip_owned(_r, _flags)) return string(_r.id);
        }
    }
    var _rows = pp_equip_rows();
    for (var i = 0; i < array_length(_rows); i++) {
        if (!variable_struct_exists(_rows[i], "wielder") || pp_equip_unique(_rows[i])) continue;
        if (pp_equip_wields(_rows[i], _member, _flags) && pp_equip_owned(_rows[i], _flags)) return string(_rows[i].id);
    }
    return "";
}

/// The owned weapon rows one member can hold, their own default first.
function pp_equip_list(_member) {
    var _out = [];
    var _rows = pp_equip_rows();
    var _def = pp_equip_default_id(_member);
    for (var i = 0; i < array_length(_rows); i++) {
        if (!variable_struct_exists(_rows[i], "wielder") || !pp_equip_wields(_rows[i], _member)) continue;
        if (!pp_equip_owned(_rows[i])) continue;
        if (_def != "" && string(_rows[i].id) == _def) array_insert(_out, 0, _rows[i]);
        else array_push(_out, _rows[i]);
    }
    return _out;
}

/// The weapon this member swings: the owned row whose equip flag is set, else the member's default (the first
/// wielder row), else undefined.
function pp_equip_current(_member) {
    var _list = pp_equip_list(_member);
    // PARTY-INDEPENDENCE: the member's own record names their weapon. Only the lead ever fell back on the shared
    // equip flags (old saves); anyone else without a record holds the default.
    var _st = variable_global_exists("pp_ledger") ? pp_party_state(global.pp_ledger, _member) : undefined;
    if (is_struct(_st) && variable_struct_exists(_st, "weapon")) {
        for (var w = 0; w < array_length(_list); w++) {
            if (string(_list[w].id) == string(_st.weapon)) return _list[w];
        }
    } else if (string(_member) == pp_party_lead_id()) {
        for (var i = 0; i < array_length(_list); i++) {
            if (variable_struct_exists(_list[i], "equip_flag") && pp_equip_flag_set(_list[i].equip_flag)) return _list[i];
        }
    }
    if (array_length(_list) > 0) return _list[0];
    return undefined;
}

/// The id of the weapon the old shared equip flags put in the lead's hand in this ledger, or "" (also for anyone else).
function pp_equip_flag_weapon(_ledger, _member) {
    if (string(_member) != pp_party_lead_id()) return "";
    var _rows = pp_equip_rows();
    for (var i = 0; i < array_length(_rows); i++) {
        if (!variable_struct_exists(_rows[i], "equip_flag") || !pp_equip_wields(_rows[i], _member, _ledger.flags)) continue;
        if (pp_ledger_flag(_ledger, string(_rows[i].equip_flag))) return string(_rows[i].id);
    }
    return "";
}

/// THE ONE OWNERSHIP RULE (bug fix 2026-12-12). _recs is an array of structs { id, weapon } (weapon "" or missing means
/// the member's own default). Two passes, both writing the loser's `weapon` to their own default:
///  1. a weapon the member cannot wield or does not own (Percy holding dad's good knife) goes back to their default;
///  2. a unique weapon held by two members stays with _keeper, else its primary wielder, else the first holder.
/// Returns an array of note strings, one per change. Used by equip, battle build, load, write and repair.
function pp_equip_resolve(_recs, _flags, _keeper = "") {
    var _notes = [];
    for (var i = 0; i < array_length(_recs); i++) {
        var _r = _recs[i];
        var _w = (variable_struct_exists(_r, "weapon") && is_string(_r.weapon)) ? _r.weapon : "";
        if (_w == "") continue;
        var _row = pp_equip_row_by_id(_w);
        if (is_undefined(_row) || !pp_equip_wields(_row, _r.id, _flags) || !pp_equip_owned(_row, _flags)) {
            var _d = pp_equip_default_id(_r.id, _flags);
            array_push(_notes, string(_r.id) + " cannot hold " + _w + ", back to " + (_d == "" ? "nothing" : _d));
            _r.weapon = _d;
        }
    }
    var _rows = pp_equip_rows();
    for (var u = 0; u < array_length(_rows); u++) {
        if (!pp_equip_unique(_rows[u])) continue;
        var _id = string(_rows[u].id);
        var _holders = [];
        for (var h = 0; h < array_length(_recs); h++) {
            var _hw = (variable_struct_exists(_recs[h], "weapon") && is_string(_recs[h].weapon) && _recs[h].weapon != "") ? _recs[h].weapon : pp_equip_default_id(_recs[h].id, _flags);
            if (_hw == _id) array_push(_holders, h);
        }
        if (array_length(_holders) < 2) continue;
        var _keep = _holders[0];
        var _pri = variable_struct_exists(_rows[u], "wielder") ? string(_rows[u].wielder) : "";
        for (var k = 0; k < array_length(_holders); k++) {
            if (_pri != "" && string(_recs[_holders[k]].id) == _pri) { _keep = _holders[k]; break; }
        }
        for (var k2 = 0; k2 < array_length(_holders); k2++) {
            if (_keeper != "" && string(_recs[_holders[k2]].id) == string(_keeper)) { _keep = _holders[k2]; break; }
        }
        for (var l = 0; l < array_length(_holders); l++) {
            if (_holders[l] == _keep) continue;
            var _lr = _recs[_holders[l]];
            var _ld = pp_equip_default_id(_lr.id, _flags);
            if (_ld == _id) _ld = "";
            array_push(_notes, string(_lr.id) + " shared " + _id + " with " + string(_recs[_keep].id) + ", back to " + (_ld == "" ? "nothing" : _ld));
            _lr.weapon = _ld;
        }
    }
    return _notes;
}

/// Run the ownership rule over a ledger's member records. _log names a reject log line when something changed (the load
/// and write paths pass one; an equip swap does not, it is a normal action). Returns the number of changes.
function pp_equip_enforce(_ledger, _keeper = "", _log = "") {
    if (!is_struct(_ledger) || !variable_struct_exists(_ledger, "members") || !is_struct(_ledger.members)) return 0;
    var _recs = [];
    var _rows = global.pp_data.party.characters;
    for (var i = 0; i < array_length(_rows); i++) {
        var _id = variable_struct_exists(_rows[i], "member") ? string(_rows[i].member) : string(_rows[i].id);
        var _st = pp_party_state(_ledger, _id);
        if (!is_struct(_st)) continue;
        var _w = variable_struct_exists(_st, "weapon") ? string(_st.weapon) : pp_equip_flag_weapon(_ledger, _id);
        array_push(_recs, { id: _id, weapon: _w, was: _w, st: _st });
    }
    var _notes = pp_equip_resolve(_recs, _ledger.flags, _keeper);
    for (var r = 0; r < array_length(_recs); r++) {
        if (_recs[r].weapon != _recs[r].was) _recs[r].st.weapon = _recs[r].weapon;
    }
    if (array_length(_notes) > 0) {
        // The old shared flags mirror the lead, so a build that reads them agrees with the record.
        var _lead = pp_party_lead_id();
        var _lw = pp_party_state(_ledger, _lead);
        var _er = pp_equip_rows();
        for (var f = 0; f < array_length(_er); f++) {
            if (!variable_struct_exists(_er[f], "equip_flag") || !pp_equip_wields(_er[f], _lead, _ledger.flags)) continue;
            pp_ledger_set_flag(_ledger, string(_er[f].equip_flag), is_struct(_lw) && variable_struct_exists(_lw, "weapon") && string(_lw.weapon) == string(_er[f].id));
        }
        if (_log != "") {
            var _txt = "";
            for (var n = 0; n < array_length(_notes); n++) _txt += (n > 0 ? "; " : "") + string(_notes[n]);
            pp_save_reject_log(_log, "equip ownership fixed: " + _txt);
        }
    }
    return array_length(_notes);
}

/// Equip a weapon on one member. Only that member's record changes; anyone else holding the same unique weapon is
/// handed THEIR OWN default back (never another member's weapon). _member is optional: the row's own wielder is then
/// the member checked.
function pp_equip_set(_row, _member = undefined) {
    if (!variable_global_exists("pp_ledger") || !is_struct(global.pp_ledger)) return false;
    if (!pp_equip_owned(_row)) return false;
    var _who = is_undefined(_member) ? (variable_struct_exists(_row, "wielder") ? string(_row.wielder) : "") : string(_member);
    if (_who == "" || !pp_equip_wields(_row, _who)) return false;
    pp_party_state_ensure(global.pp_ledger, pp_party_lead_id());
    var _st = pp_party_state_ensure(global.pp_ledger, _who);
    _st.weapon = string(_row.id);
    pp_equip_enforce(global.pp_ledger, _who);
    // The old shared flags still mirror the lead (also when the lead had nothing to fix above).
    var _lw = global.pp_ledger.members[$ pp_party_lead_id()];
    var _rows = pp_equip_rows();
    for (var i = 0; i < array_length(_rows); i++) {
        if (!variable_struct_exists(_rows[i], "equip_flag") || !pp_equip_wields(_rows[i], pp_party_lead_id())) continue;
        pp_ledger_set_flag(global.pp_ledger, string(_rows[i].equip_flag), variable_struct_exists(_lw, "weapon") && string(_lw.weapon) == string(_rows[i].id));
    }
    return true;
}

/// PHASE P (2026-12-13, Nayil): ONE damage function for the menu and the fight. A weapon hit is the raw number times the member's
/// multiplier, rounded, at least 1, then the kill tier's corruption (capped); every resolver (bar, reticle, thrust, conduit) calls this,
/// and so do the menu rows, so the number on the menu is the number that lands. Where the two used to differ the fight's number
/// (the higher one) is what the menu now shows.
function pp_weapon_hit(_raw, _mult) {
    return pp_corrupt_damage(max(1, round(_raw * _mult)), "weapon");
}

/// A power's hit: its data number with the power corruption (or the kirin cap), the same call the fight makes.
function pp_power_damage(_power) {
    return pp_corrupt_damage(_power.power, variable_struct_exists(_power, "cap_kind") ? string(_power.cap_kind) : "power");
}

/// What a weapon row's menu shows: { lo, hi, crit } through pp_weapon_hit (the crit is the row's crit_damage, else its top number).
function pp_equip_menu_range(_row, _mult = 1) {
    // The conduit lands four pulses, each rounded on its own, and the bolt on four perfect pulses: sum them the same way the fight does.
    if (variable_struct_exists(_row, "action") && string(_row.action) == "conduit") {
        var _top = PP_CDT_BEATS * pp_weapon_hit(PP_CDT_DMG_PERFECT, _mult);
        return { lo: pp_weapon_hit(_row.damage_min, _mult), hi: _top, crit: _top + pp_weapon_hit(PP_CDT_CRIT_BONUS, _mult) };
    }
    var _crit = variable_struct_exists(_row, "crit_damage") ? _row.crit_damage : _row.damage_max;
    return { lo: pp_weapon_hit(_row.damage_min, _mult), hi: pp_weapon_hit(_row.damage_max, _mult), crit: pp_weapon_hit(_crit, _mult) };
}

/// The attack stat line for a menu: "ATK 1 to 6x3 AIM" (damage band, hits, action command name).
function pp_equip_stat_text(_row) {
    var _r = pp_equip_menu_range(_row);
    var _t = "ATK " + string(_r.lo) + " to " + string(_r.hi);
    if (variable_struct_exists(_row, "hits") && _row.hits > 1) _t += "x" + string(_row.hits);
    _t += " " + (variable_struct_exists(_row, "action_name") ? string(_row.action_name) : "TIMING");
    return _t;
}

// ---------------------------------------------------------------------------------------------------------------
// BATTLE EQUIP (2026-12-01): EQUIP is the sixth battle command. It opens a list of the active member's owned weapons
// (the same pp_equip_list the pause menu reads), Z equips, X backs out. A swap is free: it never spends the turn, so
// FIGHT or POWER is still chosen right after it. The UI strings live in data/items.json equip_ui.

/// One equip_ui string from data, with a fallback so a missing key never draws nothing.
function pp_equip_ui_text(_key, _fallback) {
    if (!variable_global_exists("pp_data") || !is_struct(global.pp_data)) return _fallback;
    if (!variable_struct_exists(global.pp_data, "items") || !is_struct(global.pp_data.items)) return _fallback;
    if (!variable_struct_exists(global.pp_data.items, "equip_ui")) return _fallback;
    var _ui = global.pp_data.items.equip_ui;
    if (!is_struct(_ui) || !variable_struct_exists(_ui, _key)) return _fallback;
    return string(_ui[$ _key]);
}

/// The owned weapons of the member whose command is being chosen.
function pp_battle_equip_list(_battle) {
    var _slot = pp_battle_active_slot(_battle);
    if (!is_struct(_slot)) return [];
    return pp_equip_list(string(_slot.id));
}

/// Signed number with its sign always shown: +3, -2, 0.
function pp_equip_signed(_n) {
    var _r = round(_n);
    return (_r > 0 ? "+" : "") + string(_r);
}

/// The stat differences of a selected weapon against the held one as rows { label, delta }: ATK is the mean damage of one
/// FIGHT (the band's middle times its hits), CRIT is the crit hit. Same sums as the pause menu's compare rows.
function pp_equip_diff_parts(_now, _sel) {
    var _nc = variable_struct_exists(_now, "crit_damage") ? _now.crit_damage : _now.damage_max;
    var _sc = variable_struct_exists(_sel, "crit_damage") ? _sel.crit_damage : _sel.damage_max;
    return [
        { label: "ATK", delta: round(pp_equip_mean_damage(_sel) - pp_equip_mean_damage(_now)) },
        { label: "CRIT", delta: _sc - _nc }
    ];
}

/// The plain word after one number: ATK +4 harder, ATK -4 softer, CRIT +3 higher, CRIT -3 lower, 0 same.
function pp_equip_diff_word(_label, _d) {
    if (_d == 0) return pp_equip_ui_text("flat", "same");
    if (_label == "ATK") return (_d > 0) ? pp_equip_ui_text("atk_up", "harder") : pp_equip_ui_text("atk_down", "softer");
    return (_d > 0) ? pp_equip_ui_text("crit_up", "higher") : pp_equip_ui_text("crit_down", "lower");
}

/// The same difference as plain text, at most 28 columns: "ATK +4 harder CRIT -3 lower". The held weapon itself reads
/// "IN HAND NOW" and no difference reads "SAME ATK AND CRIT". The font sheet has no plus glyph, so the DRAWN line paints
/// the sign (pp_battle_draw_equip_diff); this string is the log and test form.
function pp_equip_diff_text(_now, _sel) {
    if (string(_now.id) == string(_sel.id)) return pp_equip_ui_text("in_hand", "IN HAND NOW");
    var _parts = pp_equip_diff_parts(_now, _sel);
    if (_parts[0].delta == 0 && _parts[1].delta == 0) return pp_equip_ui_text("same", "SAME ATK AND CRIT");
    var _t = "";
    for (var i = 0; i < array_length(_parts); i++) {
        _t += (i > 0 ? " " : "") + _parts[i].label + " " + pp_equip_signed(_parts[i].delta) + " " + pp_equip_diff_word(_parts[i].label, _parts[i].delta);
    }
    return pp_text_fit(_t, PP_EQUIP_COLS);
}

/// Draw the difference line at (_x, _y): the words in the font, the sign as a painted plus or the font's minus.
function pp_battle_draw_equip_diff(_now, _sel, _x, _y) {
    var _parts = pp_equip_diff_parts(_now, _sel);
    if (string(_now.id) == string(_sel.id) || (_parts[0].delta == 0 && _parts[1].delta == 0)) {
        pp_font_draw(pp_equip_diff_text(_now, _sel), _x, _y, 1);
        return;
    }
    var _cx = _x;
    var _end = _x + PP_EQUIP_COLS * 8;
    for (var i = 0; i < array_length(_parts); i++) {
        var _d = _parts[i].delta;
        var _num = string(abs(_d));
        var _lab = _parts[i].label + " ";
        var _word = " " + pp_equip_diff_word(_parts[i].label, _d) + " ";
        if (_cx + (string_length(_lab) + 1 + string_length(_num) + string_length(_word)) * 8 > _end + 8) break;
        pp_font_draw(_lab, _cx, _y, 1);
        _cx += string_length(_lab) * 8;
        if (_d > 0) {
            draw_set_colour(pp_role_colour("text"));
            draw_rectangle(_cx + 1, _y + 3, _cx + 5, _y + 4, false);
            draw_rectangle(_cx + 3, _y + 1, _cx + 4, _y + 6, false);
        } else if (_d < 0) {
            pp_font_draw("-", _cx, _y, 1);
        }
        _cx += 8;
        pp_font_draw(_num + _word, _cx, _y, 1);
        _cx += (string_length(_num) + string_length(_word)) * 8;
    }
}

/// Open the list with the cursor on the held weapon.
function pp_battle_equip_open(_battle) {
    var _list = pp_battle_equip_list(_battle);
    var _cur = pp_battle_weapon_row(_battle);
    _battle.equip_cursor = 0;
    for (var i = 0; i < array_length(_list); i++) {
        if (!is_undefined(_cur) && string(_list[i].id) == string(_cur.id)) _battle.equip_cursor = i;
    }
    _battle.sub_stage = "equip";
    pp_audio_play("menu_select");
}

/// One step of the equip list: up and down walk it, Z equips (free, stays on the list's parent menu), X backs out.
function pp_battle_equip_step(_battle) {
    var _list = pp_battle_equip_list(_battle);
    var _n = array_length(_list);
    if (pp_pressed("cancel") || _n <= 0) {
        _battle.sub_stage = "";
        pp_audio_play("menu_cancel");
        return;
    }
    var _dir = pp_menu_axis("up", "down");
    if (_dir != 0) {
        _battle.equip_cursor = (_battle.equip_cursor + _dir + _n) mod _n;
        pp_audio_play("menu_move");
    }
    _battle.equip_cursor = clamp(_battle.equip_cursor, 0, _n - 1);
    if (!pp_pressed("confirm")) return;
    var _old = pp_battle_weapon_row(_battle);
    var _oldid = is_undefined(_old) ? "none" : string(_old.id);
    pp_equip_set(_list[_battle.equip_cursor], string(pp_battle_active_slot(_battle).id));
    // The HELD line reads actor.weapon, so put the new weapon in the actor's hand at once.
    pp_battle_strike_ready(_battle);
    _battle.sub_stage = "";
    pp_audio_play("menu_select");
    // The free swap, proven in the log: the turn counter is printed as it stands and is never moved by an equip.
    show_debug_message("PP: equip swap " + _oldid + " to " + string(_list[_battle.equip_cursor].id) + ", turn kept (turn " + string(_battle.turn) + ")");
}

// The crit rule for the timing bar: power is 100 at the exact centre; 94 or more is a CRIT (a 6 wide band).
#macro PP_CRIT_POWER 94
// Reticle (shrinking ring, a common bullet-hell timing device). Radii are screen pixels. The outer ring shrinks onto the centre
// ring (radius PP_RET_CENTER_R); a press within PP_RET_PERFECT px of it is a CRIT; a ring that shrinks to PP_RET_MISS_R
// without a press fires itself as a MISS (0 damage). PP_RET_HOLD is the steps a result stays up; PP_RET_TIMEOUT a
// safety cap on steps per shot.
#macro PP_RET_HOLD 16
#macro PP_RET_PERFECT 2
#macro PP_RET_TIMEOUT 200
#macro PP_RET_CENTER_R 6
#macro PP_RET_MISS_R 2
// Per shot (index = shot number, last value repeats): start radius, shrink speed in px per step, and the drift of the
// target from the enemy's centre in px, so no two shots are the same.
#macro PP_RET_START_R [30, 36, 26]
#macro PP_RET_SPEED [0.5, 0.62, 0.78]
#macro PP_RET_DRIFT_X [0, -14, 13]
#macro PP_RET_DRIFT_Y [0, 5, -7]

/// The held weapon's action command: "bar" (the timing bar, the default) or "reticle".
function pp_battle_weapon_action(_battle) {
    var _w = pp_battle_weapon_row(_battle);
    if (is_undefined(_w) || !variable_struct_exists(_w, "action")) return "bar";
    return string(_w.action);
}

/// Pick the shot's value from a per-shot array (the last entry repeats).
function pp_battle_reticle_pick(_arr, _shot) {
    return _arr[min(_shot, array_length(_arr) - 1)];
}

/// Open the reticle sequence: `shots` rings in all, each shrinking onto a target that drifts a little per shot.
/// pos is the live outer ring radius; r0 its start radius this shot.
function pp_battle_reticle_begin(_battle) {
    var _w = pp_battle_weapon_row(_battle);
    var _shots = variable_struct_exists(_w, "shots") ? clamp(round(_w.shots), 1, 6) : 3;
    var _r0 = pp_battle_reticle_pick(PP_RET_START_R, 0);
    _battle.ret = { shots: _shots, shot: 0, pos: _r0, r0: _r0, steps: 0, hold: 0, results: [], total: 0, flash: 0, hx: 0, hy: 0, dead: false, miss: false };
    if (!variable_global_exists("pp_ret_howto_seen")) global.pp_ret_howto_seen = false;
    return _battle.ret;
}

/// Shrink speed in px per step: each shot is quicker than the last (0.5, 0.62, 0.78).
function pp_battle_reticle_speed(_shot) {
    return pp_battle_reticle_pick(PP_RET_SPEED, _shot);
}

/// Damage of one shot with the outer ring at radius _pos: within PP_RET_PERFECT of the centre ring is the weapon's
/// crit_damage; farther out scales damage_min to damage_max by closeness (an early press is a graze, 1); a ring
/// already inside the centre ring counts double its distance; a ring at PP_RET_MISS_R or less is a MISS (0).
/// Multiplier and corruption apply as before; any real hit is at least 1.
function pp_battle_reticle_damage(_battle, _pos) {
    var _w = pp_battle_weapon_row(_battle);
    if (_pos <= PP_RET_MISS_R) return { dmg: 0, crit: false, miss: true };
    var _off = abs(_pos - PP_RET_CENTER_R);
    if (_pos < PP_RET_CENTER_R) _off *= 2;
    var _mult = _battle.actor.power_multiplier;
    if (_off <= PP_RET_PERFECT) {
        var _crit = variable_struct_exists(_w, "crit_damage") ? _w.crit_damage : _w.damage_max;
        return { dmg: pp_weapon_hit(_crit, _mult), crit: true, miss: false };
    }
    var _span = max(1, _battle.ret.r0 - PP_RET_CENTER_R);
    var _c = clamp(1 - _off / _span, 0, 1);
    var _raw = _w.damage_min + (_w.damage_max - _w.damage_min) * _c;
    return { dmg: pp_weapon_hit(_raw, _mult), crit: false, miss: false };
}

/// One step of the reticle command (the resolve phase while a gun FIGHT runs).
function pp_battle_step_reticle(_battle) {
    var _r = _battle.ret;
    if (_r.flash > 0) _r.flash -= 1;
    if (_r.hold > 0) {
        _r.hold -= 1;
        if (_r.hold <= 0) {
            if (_r.dead || _r.shot >= _r.shots) {
                pp_battle_reticle_finish(_battle);
            } else {
                _r.r0 = pp_battle_reticle_pick(PP_RET_START_R, _r.shot);
                _r.pos = _r.r0;
                _r.steps = 0;
            }
        }
        return;
    }
    _r.steps += 1;
    _r.pos -= pp_battle_reticle_speed(_r.shot);
    if (pp_pressed("confirm") || _r.pos <= PP_RET_MISS_R || _r.steps >= PP_RET_TIMEOUT) {
        var _shot = pp_battle_reticle_damage(_battle, _r.pos);
        if (_r.shot == 0) pp_battle_strike_begin(_battle);
        _r.hx = pp_battle_reticle_pick(PP_RET_DRIFT_X, _r.shot);
        _r.hy = pp_battle_reticle_pick(PP_RET_DRIFT_Y, _r.shot);
        _r.shot += 1;
        _r.total += _shot.dmg;
        _r.flash = 8;
        global.pp_ret_howto_seen = true;
        array_push(_r.results, _shot);
        pp_audio_play("gun_shot");
        _battle.crit_pending = _shot.crit;
        if (_shot.dmg > 0) pp_battle_hurt_enemy(_battle, _shot.dmg);
        if (_battle.enemy_hp <= 0) _r.dead = true;
        _r.hold = PP_RET_HOLD;
    }
}

/// The last shot's hold is over: close the board with the weapon's lines over the total.
function pp_battle_reticle_finish(_battle) {
    var _total = _battle.ret.total;
    _battle.ret = undefined;
    pp_battle_say(_battle, pp_battle_fight_lines(_battle, _total), "enemy_turn");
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
    var _n = array_length(_battle.party);
    // PHASE N 2026-12-13 (turn order): a member with an extra action (Snow, Jittery) takes BOTH turns back to back, Zander, Zander,
    // Percy, and only then does the order move on. When the pair is done, that member's effects tick once (so a Jittery counter drops
    // by one after the pair, before the next member moves); the lines the tick earns are logged and said with the round's.
    var _cur = clamp(_battle.active, 0, _n - 1);
    _battle.member_again = false;
    if (_n > 0 && _battle.party[_cur].hp > 0) {
        pp_battle_set_actor(_battle, _cur);
        if (!_battle.party[_cur].extra_used && pp_battle_effect_max(_battle, "actor", "actions_per_turn") >= 2) {
            _battle.party[_cur].extra_used = true;
            _battle.member_again = true;
            pp_battle_strike_ready(_battle);
            return true;
        }
        var _tl = pp_battle_tick_effects(_battle, "actor");
        for (var _t = 0; _t < array_length(_tl); _t++) array_push(_battle.effect_log, _tl[_t]);
    }
    // PARTY-INDEPENDENCE: a member who is down has no turn; the next one standing chooses.
    for (var k = _battle.active + 1; k < _n; k++) {
        if (_battle.party[k].hp <= 0) continue;
        _battle.active = k;
        pp_battle_strike_ready(_battle);
        return true;
    }
    _battle.active = pp_battle_first_alive(_battle);
    pp_battle_strike_ready(_battle);
    return false;
}

/// Put the next striker's weapon in the actor's hand, so the menu's HELD line and the FIGHT lines read it. A member with
/// no weapon row leaves the actor's own weapon (the knife of the party row) in place.
function pp_battle_strike_ready(_battle) {
    var _slot = pp_battle_next_striker(_battle);
    if (_slot < 0) return false;
    // PARTY-INDEPENDENCE: the member choosing now is the actor, with their own hp, will, weapon and effects.
    if (_slot < array_length(_battle.party)) pp_battle_set_actor(_battle, _slot);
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
    // PHASE H 2026-12-13: {who} is whoever is acting, in capitals as the turn banner shows them (Nayil: "Zander levels
    // Percy's flintlock" when Percy fired it). The row never names a member itself.
    var _who = (is_struct(_battle) and variable_struct_exists(_battle, "actor") and is_struct(_battle.actor) and variable_struct_exists(_battle.actor, "name")) ? string_upper(string(_battle.actor.name)) : "YOU";
    _out = string_replace_all(_out, "{who}", _who);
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

    // CORRUPT 2026-11-30: a weapon may carry attack_line_by_tier / damage_line_by_tier (index = kill tier 1 to 3).
    var _atk = _w.attack_line;
    // PHASE H: a row may word the line differently for one member (the flintlock is not Zander's to keep, but it is Percy's own).
    if (variable_struct_exists(_w, "attack_line_by_member") and is_struct(_w.attack_line_by_member) and variable_struct_exists(_battle.actor, "id")) {
        var _mk = string(_battle.actor.id);
        if (variable_struct_exists(_w.attack_line_by_member, _mk)) _atk = string(variable_struct_get(_w.attack_line_by_member, _mk));
    }
    var _dmg = variable_struct_exists(_w, "damage_line") ? _w.damage_line : "";
    if (variable_struct_exists(_w, "attack_line_by_tier")) { var _ta = pp_corruption_pick(_w.attack_line_by_tier); if (is_string(_ta)) _atk = _ta; }
    if (variable_struct_exists(_w, "damage_line_by_tier")) { var _td = pp_corruption_pick(_w.damage_line_by_tier); if (is_string(_td)) _dmg = _td; }
    var _lines = [pp_battle_line_fill(_atk, _battle, _damage)];
    if (is_string(_dmg) && _dmg != "") {
        array_push(_lines, pp_battle_line_fill(_dmg, _battle, _damage));
    }
    // Gun card: a crit says so in the box, in the weapon's own words when the row has them.
    if (variable_struct_exists(_battle, "last_crit") && _battle.last_crit) {
        // PLAYTEST BATCH 2026-12-13: every weapon says CRITICAL HIT, then adds its own flavour line when it has one.
        array_insert(_lines, 1, "* CRITICAL HIT!");
        if (variable_struct_exists(_w, "crit_line") && is_string(_w.crit_line) && _w.crit_line != "") array_insert(_lines, 2, _w.crit_line);
    }
    // PHASE H: an enemy that survives the hit answers in its own voice (hit_lines by turn, low_hp_line at 30 percent or less).
    if (is_struct(_battle.enemy) and _battle.enemy_hp > 0) {
        var _e = _battle.enemy;
        if (variable_struct_exists(_e, "low_hp_line") and _battle.enemy_hp / max(1, _e.max_hp) <= 0.3) {
            array_push(_lines, string(_e.low_hp_line));
        } else if (variable_struct_exists(_e, "hit_lines") and is_array(_e.hit_lines) and array_length(_e.hit_lines) > 0) {
            array_push(_lines, string(_e.hit_lines[_battle.turn mod array_length(_e.hit_lines)]));
        }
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
    // Gun card: the freeze frame of a crit holds the whole fight still for a few steps.
    if (_battle.freeze > 0) {
        _battle.freeze -= 1;
        return _battle;
    }
    if (_battle.crit_flash > 0) _battle.crit_flash -= 1;
    if (_battle.phase_flash_steps > 0) _battle.phase_flash_steps -= 1;
    if (_battle.crit_fx > 0) _battle.crit_fx -= 1;
    _battle.phase_steps += 1;
    if (_battle.power_anim == "kirin" && _battle.phase == PPBattlePhase.message && _battle.phase_steps == PP_KIRIN_STRIKE) {
        pp_audio_play("kirin_strike");   // KIRIN: the strike cue and the heavy shake land with the bolt
        _battle.shake = 40;
    }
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
        for (var _fd = 0; _fd < array_length(_battle.party); _fd++) _battle.party[_fd].hp = 0;
        _battle.actor.hp = 0;
        _battle.defeated = true;
        pp_battle_enter_result(_battle);
        return;
    }
    if (_battle.phase_steps == PP_INTRO_FLASH_STEPS + PP_FRAME_SLIDE_STEPS) {
        var _intro = pp_battle_dialogue(pp_morality_dialogue_id(_battle.encounter.intro_dialogue));
        // R8: boss intro stance stays behind the intro dialogue. It used to show
        // for the 18 intro steps only (0.3 seconds), so nobody could read it.
        if (is_array(_intro)) _battle.intro_stance = true;
        if (is_array(_intro)) pp_battle_say(_battle, _intro, "menu");
        else pp_battle_phase_set(_battle, PPBattlePhase.menu);
    }
}

function pp_battle_step_menu(_battle) {
    // R15: while the boss stance wipes out, no command can be picked under it.
    if (variable_struct_exists(_battle, "intro_wipe") && _battle.intro_wipe) {
        if (_battle.phase_steps >= PP_INTRO_WIPE_STEPS) _battle.intro_wipe = false;
        else return;
    }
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
        if (_entry.id == PPCommand.equip) {
            pp_battle_equip_open(_battle);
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
        pp_battle_commit_action(_battle);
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
    if (_battle.sub_stage == "equip") {
        pp_battle_equip_step(_battle);
        return;
    }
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
    pp_battle_commit_action(_battle);
}

/// Start the chosen command, unless a High party swaps it first (data: command_swap_chance_percent, swap_pool). A swap
/// says so on a board and the swapped command starts when the board closes (after_message "do_action").
function pp_battle_commit_action(_battle) {
    // PLAYTEST BATCH 2026-12-13: Tripping (data: lose_turn_chance_percent) can cost the whole turn. The command is not run;
    // the board says so and the round goes on as if the member had acted.
    var _trip = pp_battle_effect_max(_battle, "actor", "lose_turn_chance_percent");
    if (_trip > 0 && pp_rng_int(_battle.rng, 0, 99) < _trip) {
        pp_battle_say(_battle, ["* " + string(_battle.actor.name) + " trips over a seagull.", "* The turn is lost."], "enemy_turn");
        return;
    }
    var _swap = pp_battle_high_swap(_battle);
    if (_swap.swapped) {
        var _from = "";
        var _to = "";
        var _table = pp_command_table();
        for (var i = 0; i < array_length(_table); i++) {
            if (_table[i].id == _swap.from) _from = _table[i].label;
            if (_table[i].id == _swap.to) _to = _table[i].label;
        }
        _battle.action = _swap.to;
        pp_battle_say(_battle, ["* Too high to focus. " + _from + " turns into " + _to + "."], "do_action");
        return;
    }
    pp_battle_begin_action(_battle);
}

/// Roll the party's command swap. Returns { swapped, from, to }. Only commands that are live right now can be drawn,
/// so a swap never lands on a refused entry, and a roll that picks nothing else leaves the command alone.
function pp_battle_high_swap(_battle) {
    var _none = { swapped: false, from: _battle.action, to: _battle.action };
    var _chance = pp_battle_effect_max(_battle, "actor", "command_swap_chance_percent");
    if (_chance <= 0 || pp_rng_int(_battle.rng, 0, 99) >= _chance) return _none;
    var _pool = [];
    var _table = pp_command_table();
    for (var i = 0; i < array_length(_table); i++) {
        if (_table[i].id == _battle.action) continue;
        if (_table[i].id == PPCommand.equip) continue;   // equip is a free swap, never a turn's action
        if (!pp_command_state(_battle, _table[i].id).enabled) continue;
        array_push(_pool, _table[i].id);
    }
    if (array_length(_pool) == 0) return _none;
    var _to = _pool[pp_rng_int(_battle.rng, 0, array_length(_pool) - 1)];
    return { swapped: true, from: _battle.action, to: _to };
}

/// The power this member uses: the power row whose wielder is the active member, else the actor's first power.
function pp_battle_member_power(_battle) {
    var _slot = pp_battle_active_slot(_battle);
    if (is_struct(_slot) && variable_global_exists("pp_data") && is_struct(global.pp_data)
        && variable_struct_exists(global.pp_data, "power_by_id") && is_struct(global.pp_data.power_by_id)) {
        var _by = global.pp_data.power_by_id;
        var _names = variable_struct_get_names(_by);
        // CORRUPT 2026-11-30: the strongest unlocked power this wielder has (Sky Splitter outranks Static Jab once unlocked;
        // a power with an unlock_flag is skipped until the flag is set).
        var _best = undefined;
        for (var i = 0; i < array_length(_names); i++) {
            var _row = _by[$ _names[i]];
            if (is_struct(_row) && variable_struct_exists(_row, "wielder") && string(_row.wielder) == string(_slot.id)
                && pp_power_unlocked(_row)) {
                if (is_undefined(_best) || _row.power > _best.power) _best = _row;
            }
        }
        if (!is_undefined(_best)) return _best;
    }
    // Fallback: the actor's own list, but never another member's power (a power row with another wielder is skipped).
    for (var j = 0; j < array_length(_battle.actor.powers); j++) {
        var _p = _battle.actor.powers[j];
        if (!is_struct(_p)) continue;
        if (!variable_struct_exists(_p, "wielder") || (is_struct(_slot) && string(_p.wielder) == string(_slot.id))) return _p;
    }
    return undefined;
}

/// R16 (2026-12-04): fear follows police HEAT (pp_police_heat), not the kill tier. No fear below heat 3.
/// From heat 3 the Frightened turns are heat minus 1 (heat 3: 2 turns, heat 4: 3, heat 5: 4), short and
/// growing, never the old 99 turn row. Terrified (loses its first attack) only at heat 4 and up, 1 turn,
/// so foes keep fighting. An enemy row may list both ids in immune_to, and every boss is skipped by its
/// route kind. Police never feel fear at all (every police row lists terrified in immune_to, which
/// pp_battle_apply_effect honours, and this skips them by id as well, so fear never reaches them).
function pp_battle_fear_turns(_heat) {
    if (_heat < 3) return 0;
    return max(0, _heat - 1);
}
function pp_battle_apply_fear(_battle) {
    var _kind = variable_struct_exists(_battle.enemy, "route_kind") ? _battle.enemy.route_kind : "regular";
    if (_kind != "regular") return;
    if (string_pos("police_", string(_battle.enemy.id)) == 1) return;
    var _heat = pp_police_heat();
    var _turns = pp_battle_fear_turns(_heat);
    if (_turns <= 0) return;
    pp_battle_apply_effect(_battle, "enemy", "frightened", _turns);
    if (_heat >= 4) pp_battle_apply_effect(_battle, "enemy", "terrified", 1);
}

/// True while a POWER animation is still playing in the message phase (the board waits for it).
function pp_battle_fx_running(_battle) {
    return (_battle.power_anim != "" && _battle.action == PPCommand.power && _battle.phase == PPBattlePhase.message
            && _battle.phase_steps < ((_battle.power_anim == "kirin") ? PP_KIRIN_FX_STEPS : min(PP_POWER_FX_STEPS, pp_battle_fx_steps(_battle.power_anim))));
}

/// FX2 2026-11-30: how long one POWER animation holds the board. Static Jab's spark is short; the rest use the full clock.
// KIRIN 2026-11-30: the Master Bolt Sky Splitter holds the board 110 steps; the strike lands at PP_KIRIN_STRIKE.
#macro PP_KIRIN_FX_STEPS 110
#macro PP_KIRIN_STRIKE 76
function pp_battle_fx_steps(_anim) {
    if (_anim == "kirin") return PP_KIRIN_FX_STEPS;
    if (_anim == "spark_small") return 24;
    return PP_POWER_FX_STEPS;
}

/// FX2 2026-11-30: the attack cue an enemy pattern plays when its dodge phase starts, chosen from the pattern id.
function pp_battle_pattern_cue(_pattern_id) {
    var _id = string(_pattern_id);
    if (_id == "percy_fan") return "trident_thrust";
    if (_id == "percy_wall") return "tidal_whoosh";
    if (_id == "percy_rain") return "splash";
    if (_id == "wave_crest") return "tidal_whoosh";
    if (_id == "cutlass_sweep") return "knife_slash";
    if (string_pos("whirl", _id) > 0) return "whirlpool_swirl";
    if (string_pos("lightning", _id) > 0 || string_pos("storm", _id) > 0) return "thunder_crack";
    if (string_pos("finale", _id) > 0) return "finale_crash";
    return "";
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
            _battle.last_crit = false;
            _battle.popup_crit = false;
            _battle.ret = undefined;
            _battle.thr = undefined;
            _battle.cdt = undefined;
            if (pp_battle_weapon_action(_battle) == "conduit") pp_conduit_begin(_battle);
            if (pp_battle_weapon_action(_battle) == "reticle") pp_battle_reticle_begin(_battle);
            if (pp_battle_weapon_action(_battle) == "thrust") pp_thrust_begin(_battle);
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
            // FX2 2026-11-30: the power's own cue (data\powers.json sfx) plays once, as the animation starts.
            if (variable_struct_exists(_power, "sfx") && string(_power.sfx) != "") pp_audio_play(string(_power.sfx));
            var _pdmg = pp_power_damage(_power);
            pp_battle_hurt_enemy(_battle, _pdmg);
            var _who = pp_battle_active_slot(_battle);
            var _label = is_struct(_who) ? string(_who.name) : "";
            pp_battle_say(_battle, ["* " + _label + " uses " + _power.name + ".", "* It lands for " + string(_pdmg) + "."], "enemy_turn");
            break;

        case PPCommand.talk:
            // PLAYTEST BATCH 2026-12-13: a monster cannot be talked down or spared. One deadpan line, no mercy effect, and the
            // turn is not spent (the board closes back to the menu).
            if (pp_encounter_is_monster(_battle.encounter)) {
                // PLAYTEST BATCH 2026-12-13 (Southampton wave): a monster row may carry talk_reminder, its own three lines before the rule.
                var _rem = [];
                if (variable_struct_exists(_battle.enemy, "talk_reminder") && is_array(_battle.enemy.talk_reminder)) _rem = _battle.enemy.talk_reminder;
                if (array_length(_rem) > 0) {
                    var _rl = array_concat(_rem, ["* Monsters cannot be talked down or spared. Just kill it."]);
                    pp_battle_say(_battle, _rl, "menu");
                    break;
                }
                pp_battle_say(_battle, ["* " + string_upper(string(_battle.enemy.name)) + " is not listening.", "* Monsters cannot be talked down or spared. Just kill it."], "menu");
                break;
            }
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
            if (pp_encounter_is_monster(_battle.encounter)) {
                // TIERS 2026-12-13: monsters cannot be spared; the menu refuses the entry and this guard backs it.
            } else if (pp_battle_spare_allowed(_battle) && !pp_battle_spare_route_refused(_battle)) {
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
            var _has_use_lines = array_length(_lines) > 0;
            // The item names how long its own dose lasts (duration_turns); -1 falls back to the status row's.
            var _item_turns = variable_struct_exists(_item, "duration_turns") ? _item.duration_turns : -1;
            var _kind = variable_struct_exists(_item, "kind") ? _item.kind : "heal";
            switch (_kind) {
                case "heal":
                    var _heal = variable_struct_exists(_item, "heal") ? _item.heal : 0;
                    // PHASE N: a healing item goes to a knocked out member first (the simple rule: it revives them at the heal amount,
                    // at least 1 hp); with nobody down it heals the user as before.
                    var _ko = pp_battle_first_knocked_out(_battle);
                    if (_ko >= 0) {
                        pp_battle_revive_member(_battle, _ko, _heal);
                        array_push(_lines, "* " + string(_battle.party[_ko].name) + " is back on their feet.");
                        pp_battle_hud_refresh(_battle, "item revive");
                        break;
                    }
                    _battle.actor.hp = min(_battle.actor.max_hp, _battle.actor.hp + _heal);
                    pp_battle_hud_refresh(_battle, "item heal");
                    if (array_length(_lines) == 0) array_push(_lines, "* " + _item.name + " restores " + string(_heal) + ". Salty.");
                    break;
                case "cure":
                    var _cures = variable_struct_exists(_item, "cures") ? _item.cures : "";
                    var _was_cured = (_cures != "") && pp_battle_remove_effect(_battle, "actor", _cures);
                    if (_was_cured && !_has_use_lines) array_push(_lines, pp_battle_effect_line(_cures, "expire_line", _battle.actor.name));
                    break;
                case "will_heal":
                    var _wh = variable_struct_exists(_item, "will_heal") ? _item.will_heal : 0;
                    _battle.actor.will = min(_battle.actor.will_max, _battle.actor.will + _wh);
                    pp_battle_hud_refresh(_battle, "item will");
                    break;
                case "inflict":
                    var _inflicts = variable_struct_exists(_item, "inflicts") ? _item.inflicts : "";
                    var _target = variable_struct_exists(_item, "target") ? _item.target : "enemy";
                    if (_inflicts != "") {
                        var _who_side = (_target == "self") ? "actor" : "enemy";
                        var _applied = pp_battle_apply_effect(_battle, _who_side, _inflicts, _item_turns);
                        var _who_name = (_who_side == "actor") ? _battle.actor.name : _battle.enemy.name;
                        if (_applied > 0 && !_has_use_lines) array_push(_lines, pp_battle_effect_line(_inflicts, "inflict_line", _who_name));
                        else if (_applied == 0) array_push(_lines, "* It has no effect.");
                        // The first time it lands, say what it does so the tag on the plate makes sense.
                        if (_applied > 0) {
                            var _hint = pp_battle_effect_hint(_inflicts, _who_side);
                            if (_hint != "") array_push(_lines, "* " + _hint);
                        }
                    }
                    break;
                case "attack":
                    var _dmg = variable_struct_exists(_item, "damage") ? _item.damage : 0;
                    pp_battle_hurt_enemy(_battle, _dmg);
                    var _inflicts2 = variable_struct_exists(_item, "inflicts") ? _item.inflicts : "";
                    if (_inflicts2 != "") {
                        var _applied2 = pp_battle_apply_effect(_battle, "enemy", _inflicts2, _item_turns);
                        if (_applied2 > 0 && !_has_use_lines && _battle.enemy_hp > 0) array_push(_lines, pp_battle_effect_line(_inflicts2, "inflict_line", _battle.enemy.name));
                        if (_applied2 > 0 && _battle.enemy_hp > 0) {
                            var _hint2 = pp_battle_effect_hint(_inflicts2, "enemy");
                            if (_hint2 != "") array_push(_lines, "* " + _hint2);
                        }
                    }
                    break;
            }
            // The drawback (items.json also_inflicts, also_target, also_duration_turns): a second status the item puts on
            // itself or the enemy after its main effect, so a strong item can cost something (a hangover, a wobble).
            if (variable_struct_exists(_item, "also_inflicts") && _item.also_inflicts != "") {
                var _also_side = (variable_struct_exists(_item, "also_target") && _item.also_target == "enemy") ? "enemy" : "actor";
                var _also_turns = variable_struct_exists(_item, "also_duration_turns") ? _item.also_duration_turns : -1;
                var _also_applied = pp_battle_apply_effect(_battle, _also_side, _item.also_inflicts, _also_turns);
                if (_also_applied > 0) {
                    var _also_hint = pp_battle_effect_hint(_item.also_inflicts, _also_side);
                    if (_also_hint != "") array_push(_lines, "* " + _also_hint);
                }
            }
            if (array_length(_lines) == 0) array_push(_lines, "* Used " + _item.name + ".");
            pp_battle_say(_battle, _lines, "enemy_turn");
            break;
    }
    return _battle;
}

/// Trident card 2026-12-12: the bar's own cadence per weapon. A weapon row may carry sweep_steps (steps for one pass
/// of the bar; the knife has none and uses PP_FIGHT_SWEEP_STEPS, 60) and crit_power (the power that counts as a CRIT;
/// none means PP_CRIT_POWER, 94). The trident sweeps in 90 steps and crits only at 97 or more, for a bigger hit.
function pp_battle_bar_sweep_steps(_battle) {
    var _w = pp_battle_weapon_row(_battle);
    if (!is_undefined(_w) && variable_struct_exists(_w, "sweep_steps")) return max(20, round(_w.sweep_steps));
    return PP_FIGHT_SWEEP_STEPS;
}

/// The power at or above which the held weapon's bar hit is a CRIT (the weapon's crit_power, else PP_CRIT_POWER).
function pp_battle_bar_crit_power(_battle) {
    var _w = pp_battle_weapon_row(_battle);
    if (!is_undefined(_w) && variable_struct_exists(_w, "crit_power")) return clamp(round(_w.crit_power), 50, 100);
    return PP_CRIT_POWER;
}

/// The timing bar: 0 to 100 then back, 100/sweep per step. Confirm anywhere; power is best at the middle.
function pp_battle_step_resolve(_battle) {
    if (!is_undefined(_battle.ret)) {
        pp_battle_step_reticle(_battle);
        return;
    }
    if (!is_undefined(_battle.thr)) {
        pp_thrust_step(_battle);
        return;
    }
    if (!is_undefined(_battle.cdt)) {
        pp_conduit_step(_battle);
        return;
    }
    var _sweep = pp_battle_bar_sweep_steps(_battle);
    _battle.bar_steps += 1;
    _battle.bar_pos += _battle.bar_dir * (100 / _sweep);
    if (_battle.bar_pos >= 100) {
        _battle.bar_pos = 100;
        _battle.bar_dir = -1;
    } else if (_battle.bar_pos <= 0) {
        _battle.bar_pos = 0;
        _battle.bar_dir = 1;
    }

    if (pp_pressed("confirm") || _battle.bar_steps >= _sweep * 2) {
        _battle.power = round(100 - abs(_battle.bar_pos - 50) * 2);
        var _damage = pp_battle_fight_damage(_battle, _battle.power);
        pp_battle_strike_begin(_battle);
        _battle.crit_pending = (_battle.power >= pp_battle_bar_crit_power(_battle));
        // A weapon with its own crit_damage (the trident: 18) hits for that on a crit; the knife has none and keeps the bar's number.
        var _bw = pp_battle_weapon_row(_battle);
        if (_battle.crit_pending && !is_undefined(_bw) && variable_struct_exists(_bw, "crit_damage")) {
            _damage = pp_weapon_hit(_bw.crit_damage, _battle.actor.power_multiplier);
        }
        pp_audio_play("knife_slash");   // FX2 2026-11-30: the timing bar swing is the blade
        pp_battle_hurt_enemy(_battle, _damage);
        pp_battle_say(_battle, pp_battle_fight_lines(_battle, _damage), "enemy_turn");
    }
}

/// Damage from the bar (spec delta T7): 2 to 12 scaled by power, then the actor's multiplier, never below 1.
function pp_battle_fight_damage(_battle, _power) {
    var _p = clamp(_power, 0, 100);
    var _raw = PP_FIGHT_DAMAGE_MIN + (PP_FIGHT_DAMAGE_MAX - PP_FIGHT_DAMAGE_MIN) * (_p / 100);
    // CORRUPT 2026-11-30: the kill tier raises the weapon's hit (crit included, it is the same number); spares never do.
    return pp_weapon_hit(_raw, _battle.actor.power_multiplier);
}

/// The one crit feedback (Nayil 2026-12-13: critical hits with every weapon always give the same satisfying feedback).
/// Reads and clears crit_pending, which the weapon's command set. Returns true when it was a crit.
function pp_battle_crit_feedback(_battle) {
    _battle.popup_crit = _battle.crit_pending;
    if (!_battle.crit_pending) return false;
    _battle.last_crit = true;
    _battle.freeze = max(_battle.freeze, PP_CRIT_FREEZE);
    _battle.crit_flash = 14;
    _battle.crit_fx = 50;
    _battle.shake = max(_battle.shake, 24);
    _battle.popup_steps = PP_DAMAGE_POPUP_STEPS + 44;
    pp_audio_play("crit_star");
    _battle.crit_pending = false;
    return true;
}

#macro PP_CRIT_FREEZE 8

function pp_battle_hurt_enemy(_battle, _damage) {
    _battle.enemy_hp = max(0, _battle.enemy_hp - _damage);
    if (_damage > 0) pp_audio_play("hit_light");   // FX2 2026-11-30: the enemy takes the blow
    // Card t_8dcd842f: the hook, called by the damage path itself.
    pp_battle_hud_refresh(_battle, "enemy damage");
    _battle.popup_value = _damage;
    _battle.popup_steps = PP_DAMAGE_POPUP_STEPS + 20;
    _battle.popup_enemy = true;
    // PLAYTEST BATCH 2026-12-13: ONE crit helper. Every weapon path (the knife's bar, the flintlock's rings, the trident's
    // thrust, the Master Bolt's conduit) sets crit_pending and lands through this function, so a crit always gives the same
    // feedback: the cue, the freeze frame, the flash, the sparkle, the shake, the big number and the CRITICAL HIT line.
    pp_battle_crit_feedback(_battle);
    if (_battle.enemy_hp <= 0 && _battle.result == PPResult.none) _battle.result = PPResult.kill;
    // Spec 18 section 1: rule 3 (the kill) beats rule 5 (a crossing), so a blow that ends the fight crosses nothing.
    if (_battle.enemy_hp > 0) pp_battle_enemy_phase_sync(_battle);
    return _battle.enemy_hp;
}

/// Open a message board and remember what to do when it closes.
function pp_battle_say(_battle, _lines, _after) {
    // FX2 2026-11-30: lines that do not fit the window are split into pages; a confirm turns to the next one.
    // A talk reply draws four rows at an 8 px pitch (pp_talk_board_draw), so it is one page by design.
    var _pages = [_lines];
    if (!(variable_struct_exists(_battle, "talk_reply") && _battle.talk_reply)) _pages = pp_text_board_pages(_lines);
    _battle.msg_pages = [];
    for (var _pi = 1; _pi < array_length(_pages); _pi++) array_push(_battle.msg_pages, _pages[_pi]);
    _battle.msg_after = _after;
    _lines = _pages[0];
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
        // FX2 2026-11-30: a page with more behind it waits for a confirm press, then the next page types in.
        if (variable_struct_exists(_battle, "msg_pages") && array_length(_battle.msg_pages) > 0) {
            if (pp_pressed("confirm")) {
                var _next = _battle.msg_pages[0];
                array_delete(_battle.msg_pages, 0, 1);
                _battle.messages = pp_text_board(_next);
                pp_audio_play("menu_select");
            }
            return;
        }
        // PHASE I 2026-12-13 (Nayil: the jittery explanation "went away too fast"): EVERY board, status, skipped turn, trip, jitter,
        // damage, the intro and a talk reply alike, now waits for a fresh confirm press after the full crawl and never closes by
        // itself. pp_pressed is an edge (released, then pressed), so a held key, or the press that finished the crawl (spent by
        // skip_line above), cannot close it. Only the fight's own dissolve and power animations keep their timers.
        if (!pp_pressed("confirm")) return;
        _battle.reply_hold = 0;
        pp_battle_after_message(_battle);
    }
}

function pp_battle_after_message(_battle) {
    pp_battle_strike_end(_battle);
    _battle.messages = undefined;
    // R8: the intro stance belongs to the intro dialogue only, so it leaves
    // with that board and never shows behind a later fight message.
    // R15: the flag clears exactly here, when the board closes, and the
    // stance then wipes out over PP_INTRO_WIPE_STEPS on the menu phase
    // (pp_battle_draw_field slides it, pp_battle_step_menu holds input).
    var _was_intro_stance = variable_struct_exists(_battle, "intro_stance") && _battle.intro_stance;
    if (variable_struct_exists(_battle, "intro_stance")) _battle.intro_stance = false;
    if (_was_intro_stance && _battle.after_message == "menu") _battle.intro_wipe = true;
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
    // STATUS lane: a High swap announced the new command; it starts now that the board has closed.
    if (_after == "do_action") {
        pp_battle_begin_action(_battle);
        return;
    }
    if (_after == "enemy_turn") {
        // Spec 18 section 1: a crossing says its line once, before the enemy's turn. The id is taken and cleared
        // before the board opens, so a skipped or fast read of the board cannot play it twice.
        // A row's quip is one line on the same terms: taken and cleared first, then its board. The pending
        // sprite lands only when no quip or line board is left to open, which is the close of the crossing's
        // own board: flash, quip, then the new figure, in that order, once.
        if (_battle.phase_quip != "") {
            var _quip_line = _battle.phase_quip;
            _battle.phase_quip = "";
            _battle.phase_line = "";
            pp_battle_say(_battle, [_quip_line], "enemy_turn");
            return;
        }
        if (_battle.phase_line != "") {
            var _line_id = _battle.phase_line;
            _battle.phase_line = "";
            pp_battle_say(_battle, pp_battle_dialogue_lines(_line_id), "enemy_turn");
            return;
        }
        if (_battle.phase_quip_pending) {
            _battle.phase_quip_pending = false;
            if (_battle.phase_pending_sprite != "") {
                _battle.enemy_battle_sprite = _battle.phase_pending_sprite;
                _battle.phase_pending_sprite = "";
            }
        }
        // The party acts in order: the next member chooses before the enemy answers (message to menu is a transition
        // the phase machine already has, so the model needs no new state).
        if (pp_battle_member_advance(_battle)) {
            // PHASE N: the same member again (Snow, Jittery) says so; otherwise the next member simply chooses.
            if (_battle.member_again) {
                pp_battle_say(_battle, ["* Wired! Act again."], "menu");
                return;
            }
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
        var _skip_name = pp_battle_enemy_skip_name(_battle);
        if (_skip_name != "") {
            pp_battle_end_round(_battle, ["* " + string(_battle.enemy.name) + " cannot attack (" + _skip_name + ")."]);
            return;
        }
        // High or Drunk enemies may whiff the whole attack (command_swap_chance_percent read as a whiff chance).
        var _whiff = pp_battle_effect_max(_battle, "enemy", "command_swap_chance_percent");
        if (_whiff > 0 && pp_rng_int(_battle.rng, 0, 99) < _whiff) {
            pp_battle_end_round(_battle, ["* " + string(_battle.enemy.name) + " is too out of it to attack."]);
            return;
        }
        // Tipsy and Drunk enemies hit weaker (enemy_attack_multiplier_percent); with none it is the plain roll.
        _battle.attack_value = max(1, round(pp_battle_roll_attack(_battle) * pp_battle_effect_mult(_battle, "enemy", "enemy_attack_multiplier_percent")));
        // PARTY-INDEPENDENCE: the enemy picks which member it answers; their hp and effects take the hit.
        pp_battle_pick_target(_battle);
        pp_battle_phase_set(_battle, PPBattlePhase.telegraph);
        return;
    }
    if (_after == "menu") {
        pp_battle_phase_set(_battle, PPBattlePhase.menu);
        return;
    }
    pp_battle_phase_set(_battle, PPBattlePhase.menu);
}

/// Phase L: the enemy row's title_line (a short place or role line shown with its name, "SOLENT" for Mollie Dunn), or "".
function pp_battle_enemy_title(_battle) {
    var _e = _battle.enemy;
    if (!is_struct(_e) or !variable_struct_exists(_e, "title_line")) return "";
    return string_upper(string(_e.title_line));
}

/// True when a pattern's fx list holds a name effect (the arena then shows that name itself, at its own time).
function pp_pattern_has_name_fx(_pattern) {
    if (!is_struct(_pattern) or !variable_struct_exists(_pattern, "fx")) return false;
    for (var i = 0; i < array_length(_pattern.fx); i++) if (_pattern.fx[i].kind == "name") return true;
    return false;
}

/// The enemy answer: telegraph, then a data pattern in the arena for as long as the recipe says.
function pp_battle_step_telegraph(_battle) {
    if (_battle.phase_steps >= PP_TELEGRAPH_STEPS) {
        var _pattern = pp_battle_pick_pattern(_battle);
        if (is_undefined(_pattern)) {
            pp_battle_end_round(_battle, []);
            return;
        }
        _battle.arena = pp_arena_new(_pattern, floor(_battle.rng.state), _battle.attack_value, pp_battle_mercy_intensity(_battle));
        _battle.arena.soul_id = string(_battle.actor.id);   // card BULLETS-AND-SOUL: which SOUL sheet to draw
        // PHASE J 2026-12-13: the enemy's own bullet sheet and an attack name for every enemy. A pattern that carries a name effect keeps it
        // (Percy, the police); otherwise the enemy row's attack_names (one per turn) or, failing that, the pattern's own name is shown.
        var _ebul = _battle.enemy;
        if (is_struct(_ebul) and variable_struct_exists(_ebul, "bullet_sprite")) _battle.arena.bullet_override = string(_ebul.bullet_sprite);
        if (_battle.arena.name_steps <= 0 and !pp_pattern_has_name_fx(_pattern)) {
            var _an = "";
            var _erow = _battle.enemy;
            if (is_struct(_erow) and variable_struct_exists(_erow, "attack_names") and is_array(_erow.attack_names) and array_length(_erow.attack_names) > 0) {
                _an = string(_erow.attack_names[_battle.turn mod array_length(_erow.attack_names)]);
            } else if (is_struct(_pattern) and variable_struct_exists(_pattern, "name")) {
                _an = string_upper(string(_pattern.name));
            }
            if (_an != "") { _battle.arena.name_text = pp_text_fit(_an, 24); _battle.arena.name_steps = 70; }
        }
        pp_battle_phase_set(_battle, PPBattlePhase.dodge);
        // FX2 2026-11-30: the attack's own cue as the pattern starts (Percy: trident, tidal wall, whirlpool, finale).
        var _pcue = "";
        if (is_struct(_pattern) && variable_struct_exists(_pattern, "id")) _pcue = pp_battle_pattern_cue(_pattern.id);
        if (_pcue != "") pp_audio_play(_pcue);
    }
}

/// POLISH GODLY (spec 18 section 10): the mercy meter's share, 0 to 100, picks one of the enemy row's three mercy_bands
/// (the last band whose min is at or below it). The band rides on top of the hp phase: the data row gives a speed
/// multiplier (at most 1.3, checked by tools\check_data.py) and an fx power; the pattern's own min_band groups and
/// effects add the extra hazards, the harder shake and flash, and the second attack name. No enemy row, or one with no
/// mercy_bands, is band 0 at speed 1.0, which is exactly the old behaviour.
function pp_battle_mercy_intensity(_battle) {
    var _base = { band: 0, speed_mult: 1, fx_power: 1 };
    var _enemy = _battle.enemy;
    if (!variable_struct_exists(_enemy, "mercy_bands") || !is_array(_enemy.mercy_bands)) return pp_police_intensity(_enemy, _base);
    var _pct = pp_battle_hud_state(_battle).mercy_frac * 100;
    var _out = _base;
    for (var i = 0; i < array_length(_enemy.mercy_bands); i++) {
        var _b = _enemy.mercy_bands[i];
        if (_pct >= _b.min) _out = { band: i, speed_mult: clamp(_b.speed_mult, 1, 1.3), fx_power: clamp(_b.fx_power, 1, 3) };
    }
    return pp_police_intensity(_enemy, _out);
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
    // Tipsy and Drunk (data: arena_move_multiplier_percent) slow the SOUL by scaling the stick before the arena reads it.
    var _mv = pp_battle_effect_mult(_battle, "actor", "arena_move_multiplier_percent");
    var _ev = pp_arena_step(_battle.arena, _in.vec_x * _mv, _in.vec_y * _mv);
    if (_ev.hit) {
        // An enemy row may carry inflicts_on_hit (a status id): the first hit that lands puts it on the party.
        if (variable_struct_exists(_battle.enemy, "inflicts_on_hit")) {
            if (pp_battle_apply_effect(_battle, "actor", _battle.enemy.inflicts_on_hit) == 2) {
                array_push(_battle.effect_log, pp_battle_effect_line(_battle.enemy.inflicts_on_hit, "inflict_line", _battle.actor.name));
                var _hint3 = pp_battle_effect_hint(_battle.enemy.inflicts_on_hit, "actor");
                if (_hint3 != "") array_push(_battle.effect_log, "* " + _hint3);
            }
        }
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
            // The fight is lost only when every member is down; one down member sits out the rest of the fight.
            if (pp_battle_party_alive(_battle) <= 0) {
                _battle.defeated = true;
                pp_battle_enter_result(_battle);
                return;
            }
            // PHASE N 2026-12-13: 0 hp is the KNOCKED OUT status (data: status_effects knocked_out); any healing item brings the member back.
            _battle.actor_effects = [];
            pp_battle_apply_effect(_battle, "actor", "knocked_out", 99);
            array_push(_battle.effect_log, "* " + string(_battle.actor.name) + " is KNOCKED OUT!");
        }
        _battle.target = -1;
        pp_battle_end_round(_battle, []);
    }
}

/// Close a round after the enemy's answer (or the answer it lost): tick both sides' status effects, and if any of them
/// has a line to say, show it on a board that returns to the menu. _prefix is any lines that go first.
function pp_battle_end_round(_battle, _prefix) {
    var _lines = _prefix;
    // Lines an effect earned during the enemy's attack (a hit that inflicted something) come before the ticks.
    for (var k = 0; k < array_length(_battle.effect_log); k++) array_push(_lines, _battle.effect_log[k]);
    _battle.effect_log = [];
    // PARTY-INDEPENDENCE: every member still standing ticks their own effects; the next round opens on the first of them.
    var _a = [];
    // PHASE N: the party's effects now tick at the end of each member's own turn (pp_battle_member_advance), not here.
    for (var _m = 0; _m < array_length(_battle.party); _m++) _battle.party[_m].extra_used = false;
    _battle.active = pp_battle_first_alive(_battle);
    pp_battle_set_actor(_battle, _battle.active);
    pp_battle_strike_ready(_battle);
    var _e = pp_battle_tick_effects(_battle, "enemy");
    for (var i = 0; i < array_length(_a); i++) array_push(_lines, _a[i]);
    for (var j = 0; j < array_length(_e); j++) array_push(_lines, _e[j]);
    // A new round: the party's Snow bonus is available again.
    _battle.snow_used = false;
    if (array_length(_lines) > 0) pp_battle_say(_battle, _lines, "menu");
    else pp_battle_phase_set(_battle, PPBattlePhase.menu);
}

/// The status row for an id or one of its aliases (data: aliases), or undefined.
function pp_battle_status_def(_effect_id) {
    var _rows = global.pp_data.status_effects.status_effects;
    var _row = pp_data_find(_rows, _effect_id);
    if (!is_undefined(_row)) return _row;
    for (var i = 0; i < array_length(_rows); i++) {
        if (!variable_struct_exists(_rows[i], "aliases")) continue;
        for (var a = 0; a < array_length(_rows[i].aliases); a++) {
            if (_rows[i].aliases[a] == _effect_id) return _rows[i];
        }
    }
    return undefined;
}

/// A status row's line (inflict_line, tick_line, expire_line) with {target} filled in, or "" when the row has none.
function pp_battle_effect_line(_effect_id, _field, _target_name) {
    var _def = pp_battle_status_def(_effect_id);
    if (is_undefined(_def) || !variable_struct_exists(_def, _field)) return "";
    return string_replace(string(_def[$ _field]), "{target}", string(_target_name));
}

/// PHASE L 2026-12-13: what a status does, worded for WHO has it. Every status row carries line_actor ("You act twice.") for a party
/// target and line_enemy ("It acts twice.") for an enemy target; only the one for this side is ever shown. "" when the row has neither.
function pp_battle_status_line(_effect_id, _target) {
    var _def = pp_battle_status_def(_effect_id);
    if (is_undefined(_def)) return "";
    var _field = (_target == "actor") ? "line_actor" : "line_enemy";
    if (!variable_struct_exists(_def, _field)) return "";
    return string(_def[$ _field]);
}

/// What a status does, in one plain line for the side it landed on (data: line_actor, line_enemy), or "" when it has none.
function pp_battle_effect_hint(_effect_id, _target) {
    var _def = pp_battle_status_def(_effect_id);
    var _own = pp_battle_status_line(_effect_id, _target);
    if (_own != "") return _own;
    // PLAYTEST BATCH 2026-12-13: every status carries a plain sentence of what it does (data: plain), said whenever it is applied.
    if (!is_undefined(_def) && variable_struct_exists(_def, "plain") && string(_def.plain) != "") return string(_def.plain);
    var _field = (_target == "actor") ? "hint_actor" : "hint_enemy";
    if (is_undefined(_def) || !variable_struct_exists(_def, _field)) return "";
    return string(_def[$ _field]);
}

/// The list one side's effects live in.
function pp_battle_effect_list(_battle, _target) {
    return (_target == "actor") ? _battle.actor_effects : _battle.enemy_effects;
}

/// Product of a percent field over one side's effects, as a plain multiplier (50 and 60 give 0.3). 1 when none has it.
function pp_battle_effect_mult(_battle, _target, _field) {
    var _list = pp_battle_effect_list(_battle, _target);
    var _m = 1;
    for (var i = 0; i < array_length(_list); i++) {
        var _def = pp_battle_status_def(_list[i].id);
        if (!is_undefined(_def) && variable_struct_exists(_def, _field)) _m *= _def[$ _field] / 100;
    }
    return _m;
}

/// Largest value of a field over one side's effects, 0 when none has it.
function pp_battle_effect_max(_battle, _target, _field) {
    var _list = pp_battle_effect_list(_battle, _target);
    var _v = 0;
    for (var i = 0; i < array_length(_list); i++) {
        var _def = pp_battle_status_def(_list[i].id);
        // PHASE K 2026-12-13: an effect that has just been applied this turn (fresh, a defer_first_tick row such as Jittery) has not started
        // yet: the turn that used the item is the one it costs, and the extra action begins on the next turn.
        if (_field == "actions_per_turn" and variable_struct_exists(_list[i], "fresh") and _list[i].fresh) continue;
        if (!is_undefined(_def) and variable_struct_exists(_def, _field)) _v = max(_v, _def[$ _field]);
    }
    return _v;
}

/// The name of the first enemy effect whose data row says skip_attack, or "" when the enemy can attack.
function pp_battle_enemy_skip_name(_battle) {
    for (var i = 0; i < array_length(_battle.enemy_effects); i++) {
        var _def = pp_battle_status_def(_battle.enemy_effects[i].id);
        if (!is_undefined(_def) && variable_struct_exists(_def, "skip_attack") && _def.skip_attack) return string(_def.name);
    }
    return "";
}

/// True while the enemy carries an effect whose data row says skip_attack.
function pp_battle_enemy_skips_attack(_battle) {
    return pp_battle_enemy_skip_name(_battle) != "";
}

/// Apply a status effect to a target ("actor" or "enemy"). Stacking is "refresh": reset duration if already present.
/// Returns 0 when nothing was applied (unknown id, or a self_only effect aimed at the enemy), 1 when an existing effect
/// was refreshed, 2 when it is new. The id may be an alias. _turns above 0 overrides the row's duration_turns (an item
/// names how long its own dose lasts).
/// PHASE K 2026-12-13 (Nayil: "consume one turn, then attack twice on turn 2 and twice on turn 3"): a status row with defer_first_tick
/// does nothing on the turn it was applied (no tick, no count down, no extra action); its duration then runs over the NEXT turns.
function pp_status_defers_first_tick(_def) {
    return is_struct(_def) and variable_struct_exists(_def, "defer_first_tick") and _def.defer_first_tick;
}

/// The pure turn step of one effect instance at the end of a turn (either side). _turns_left and _fresh in; out: whether it ticks (the hp
/// change and the count down), the turns left after, whether it has expired, and whether it grants its extra action on the turn that just ended.
function pp_status_end_of_turn(_turns_left, _fresh) {
    if (_fresh) return { ticks: false, turns_left: _turns_left, expired: false, extra_action: false };
    var _left = _turns_left - 1;
    return { ticks: true, turns_left: _left, expired: (_left <= 0), extra_action: true };
}

function pp_battle_apply_effect(_battle, _target, _effect_id, _turns = -1) {
    var _effect = pp_battle_status_def(_effect_id);
    if (is_undefined(_effect)) {
        show_debug_message("PP: unknown status id " + string(_effect_id));
        return 0;
    }
    if (_target == "enemy" && variable_struct_exists(_effect, "self_only") && _effect.self_only) return 0;
    // An enemy row may list immune_to (status ids), so a boss can shrug a status off instead of being locked by it.
    if (_target == "enemy" && variable_struct_exists(_battle.enemy, "immune_to") && is_array(_battle.enemy.immune_to)) {
        for (var m = 0; m < array_length(_battle.enemy.immune_to); m++) {
            if (_battle.enemy.immune_to[m] == _effect.id) return 0;
        }
    }
    var _list = pp_battle_effect_list(_battle, _target);
    for (var i = 0; i < array_length(_list); i++) {
        if (_list[i].id == _effect.id) {
            _list[i].turns_left = (_turns > 0) ? _turns : _effect.duration_turns;
            _list[i].flash = PP_STATUS_FLASH_STEPS;
            _list[i].fresh = pp_status_defers_first_tick(_effect);
            return 1;
        }
    }
    array_push(_list, { id: _effect.id, name: _effect.name, turns_left: (_turns > 0) ? _turns : _effect.duration_turns, flash: PP_STATUS_FLASH_STEPS, fresh: pp_status_defers_first_tick(_effect) });
    return 2;
}

/// Remove a status effect by id (or alias). Returns true when something was removed.
function pp_battle_remove_effect(_battle, _target, _effect_id) {
    var _def = pp_battle_status_def(_effect_id);
    var _id = is_undefined(_def) ? _effect_id : _def.id;
    var _list = pp_battle_effect_list(_battle, _target);
    for (var i = array_length(_list) - 1; i >= 0; i--) {
        if (_list[i].id == _id) {
            array_delete(_list, i, 1);
            return true;
        }
    }
    return false;
}

/// True when the target carries the effect.
function pp_battle_has_effect(_battle, _target, _effect_id) {
    var _def = pp_battle_status_def(_effect_id);
    var _id = is_undefined(_def) ? _effect_id : _def.id;
    var _list = pp_battle_effect_list(_battle, _target);
    for (var i = 0; i < array_length(_list); i++) {
        if (_list[i].id == _id) return true;
    }
    return false;
}

/// The short tag a side shows: each effect's first three letters in capitals with its turns left, for example "TIP3 HIG1"
/// (at most 15 characters, which is what fits from x 136 to the edge). "" when none.
function pp_battle_effect_tag(_battle, _target) {
    var _list = pp_battle_effect_list(_battle, _target);
    var _text = "";
    for (var i = 0; i < array_length(_list); i++) {
        if (_list[i].id == "knocked_out") { _text += (_text == "" ? "" : " ") + "KNOCKED OUT"; continue; }
        _text += (_text == "" ? "" : " ") + string_upper(string_copy(string(_list[i].name), 1, 3)) + string(_list[i].turns_left);
    }
    return string_copy(_text, 1, 15);
}

/// Tick every effect on one side: per-turn hp loss (never below 1) or gain, then count down and expire. Returns message lines.
function pp_battle_tick_effects(_battle, _target) {
    var _lines = [];
    var _list = pp_battle_effect_list(_battle, _target);
    var _target_name = (_target == "actor") ? _battle.actor.name : _battle.enemy.name;
    for (var i = array_length(_list) - 1; i >= 0; i--) {
        var _inst = _list[i];
        var _def = pp_battle_status_def(_inst.id);
        if (is_undefined(_def)) {
            array_delete(_list, i, 1);
            continue;
        }
        // PHASE K: the turn the effect was applied on only starts it (see pp_status_end_of_turn).
        var _plan = pp_status_end_of_turn(_inst.turns_left, variable_struct_exists(_inst, "fresh") and _inst.fresh);
        if (!_plan.ticks) { _inst.fresh = false; continue; }
        var _tick = variable_struct_exists(_def, "tick_effect") ? _def.tick_effect : "none";
        var _amt = variable_struct_exists(_def, "tick_amount") ? _def.tick_amount : 1;
        if (_tick == "hp_loss" || _tick == "hp_gain") {
            var _sign = (_tick == "hp_loss") ? -1 : 1;
            if (_target == "actor") {
                _battle.actor.hp = clamp(_battle.actor.hp + _sign * _amt, 1, _battle.actor.max_hp);
            } else {
                _battle.enemy_hp = clamp(_battle.enemy_hp + _sign * _amt, 1, _battle.enemy.max_hp);
            }
            pp_battle_hud_refresh(_battle, "effect tick");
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

    // MORAL 2026-11-30: the one deadpan line when the last counted kill unlocks a power.
    if (!_battle.defeated && variable_struct_exists(_battle, "unlock_line") && _battle.unlock_line != "") {
        array_push(_lines, _battle.unlock_line);
    }
    // R2 (R25): the Master Bolt grant gets its own banner line on the closing board, so it cannot be missed.
    if (!_battle.defeated && variable_struct_exists(_battle, "bolt_granted") && _battle.bolt_granted) {
        array_push(_lines, "* YOU GOT THE MASTER BOLT. THE HERO ONLY. EQUIP IT IN THE PAUSE MENU.");
    }
    // R3 (R19): the chance drop gets its own line, so a won roll cannot be missed.
    if (!_battle.defeated && variable_struct_exists(_battle, "drop_item") && !is_undefined(_battle.drop_item)) {
        array_push(_lines, "* FOUND A " + string(_battle.drop_item.name) + ". IT IS IN THE BAG.");
    }
    // R3 (R02): the trident pass is announced on the closing board, with no member named.
    if (!_battle.defeated && variable_struct_exists(_battle, "percy_dead") && _battle.percy_dead) {
        array_push(_lines, "* HE DOES NOT GET UP.");
        array_push(_lines, "* THE TRIDENT PASSES ON.");
    }
    if (!_battle.defeated && variable_struct_exists(_battle, "rise_id") && _battle.rise_id != "") {
        var _rise = pp_battle_dialogue_lines(_battle.rise_id);
        for (var _ri = 0; _ri < array_length(_rise); _ri++) array_push(_lines, _rise[_ri]);
    }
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

/// The unlock line of the first locked power whose flag is now set, or "".
function pp_battle_unlock_line() {
    var _names = variable_struct_get_names(global.pp_data.power_by_id);
    for (var i = 0; i < array_length(_names); i++) {
        var _row = global.pp_data.power_by_id[$ _names[i]];
        if (variable_struct_exists(_row, "unlock_flag") && variable_struct_exists(_row, "unlock_line")
            && string(_row.unlock_flag) == "all_encounters_killed") return string(_row.unlock_line);
    }
    return "";
}

/// R3 (R19): roll the enemy row's chance drops on a kill and grant the winning item. The roll uses the fight's own
/// seeded stream (pp_rng_int on _battle.rng, the same stream the command swap, the whiff roll and the attack roll
/// use, seeded from the encounter in pp_battle_new), so a fight stays reproducible from its encounter seed and no
/// second RNG is introduced. The row shape is data/enemies/all.json drops: id names an item in data/items.json and
/// chance_percent is the percent chance, with count copies granted (default 1). Returns the granted item row, or
/// undefined when no drop won or no drop row names a real item. Rewards are not read or changed here: they stay on
/// their existing paths.
/// PHASE K 2026-12-13 (Nayil: "why are we finding multiple black coffees per policeman?"): a patrol officer's encounter row has ONE fixed
/// seed, so every fight of that type started the same random stream and, for the same play, drew the same numbers: the drop roll came out
/// the same every time, and when it won (28 to 40 percent) EVERY officer of that type dropped a coffee. The roll now runs on its own stream
/// seeded from the encounter seed, the number of exits the ledger holds (one more after every kill or spare) and the turn the fight ended on,
/// so each defeated officer rolls independently, once, and a win stays a 28 to 40 percent chance.
function pp_drop_seed(_seed, _exits, _turn) {
    return _seed + 7919 * (_exits + 1) + 104729 * (_turn + 1);
}

function pp_battle_roll_drop(_battle) {
    // One roll per defeated enemy, on a stream of its own (see pp_drop_seed); the grant below is at most one stack of count (default 1).
    _battle.rng = pp_rng_new(pp_drop_seed(_battle.encounter.seed, array_length(_battle.ledger.exits), _battle.turn));
    if (!variable_struct_exists(_battle.enemy, "drops") || !is_array(_battle.enemy.drops)) return undefined;
    if (!variable_struct_exists(_battle.actor, "items") || !is_array(_battle.actor.items)) _battle.actor.items = [];
    for (var i = 0; i < array_length(_battle.enemy.drops); i++) {
        var _drop = _battle.enemy.drops[i];
        if (!is_struct(_drop) || !variable_struct_exists(_drop, "id") || !variable_struct_exists(_drop, "chance_percent")) continue;
        if (pp_rng_int(_battle.rng, 0, 99) >= _drop.chance_percent) continue;
        var _item = undefined;
        if (variable_global_exists("pp_data") && is_struct(global.pp_data)
            && variable_struct_exists(global.pp_data, "items") && is_struct(global.pp_data.items)
            && variable_struct_exists(global.pp_data.items, "items")) {
            _item = pp_data_find(global.pp_data.items.items, _drop.id);
        }
        if (is_undefined(_item)) continue;
        var _count = variable_struct_exists(_drop, "count") ? clamp(round(_drop.count), 1, 99) : 1;
        // The bag cap the shop enforces (pp_shop_buy): a drop never pushes past the item row's max_carry.
        var _max_carry = variable_struct_exists(_item, "max_carry") ? _item.max_carry : 99;
        var _have = 0;
        for (var k = 0; k < array_length(_battle.actor.items); k++) {
            if (is_struct(_battle.actor.items[k]) && string(_battle.actor.items[k].id) == string(_item.id)) _have += 1;
        }
        var _granted = 0;
        for (var n = 0; n < _count; n++) {
            if (_have >= _max_carry) break;
            array_push(_battle.actor.items, _item);
            _have += 1;
            _granted += 1;
        }
        if (_granted <= 0) continue;
        // The bag the save reads is the ledger's (pp_save_snapshot_items reads _ledger.items), so point it at the
        // actor's bag and the granted copies survive the fight into the save and the next fight's start items.
        _battle.ledger.items = _battle.actor.items;
        show_debug_message("PP: drop granted " + string(_item.id) + " from " + string(_battle.enemy.id));
        return _item;
    }
    return undefined;
}

function pp_battle_record(_battle) {
    var _kind = "regular";
    if (variable_struct_exists(_battle.enemy, "route_kind")) _kind = _battle.enemy.route_kind;
    if (pp_encounter_is_monster(_battle.encounter)) _kind = "monster";
    // One call, one door (spec 10 rule 1): the ledger writes the enemy's exit row, settles the fight verdict and
    // moves the counter itself. Nothing here reads or writes a counter, so the row and the counter cannot disagree.
    if (!_battle.defeated) {
        pp_ledger_record_exit(_battle.ledger, _battle.enemy.id, _kind, _battle.result, _battle.turn);
        // MASTER BOLT 2026-12-13: any exit that is not a kill (a spare, a turned enemy) still deals with a counted storm
        // encounter. The Master Bolt is granted when all of them are dealt with, by kill or otherwise.
        if (_battle.result != PPResult.kill && pp_ledger_exit_of_result(_battle.result) >= 0
            && is_struct(_battle.encounter) && pp_encounter_counts_for_unlock(_battle.encounter) && !pp_encounter_is_monster(_battle.encounter)) {
            pp_ledger_set_flag(_battle.ledger, "dealt_" + string(_battle.encounter.id), true);
        }
        if (_battle.result != PPResult.kill && pp_storm_bolt_latch(_battle.ledger)) _battle.bolt_granted = true;
        // MORAL 2026-11-30: a kill is remembered per encounter, and the last kill that completes the set unlocks Sky Splitter.
        _battle.unlock_line = "";
        if (_battle.result == PPResult.kill) {
            // WANTED (2026-12-02, widened 2026-12-13 on Nayil's word, as in GTA): a civilian (pedestrian encounter) kill AND a police
            // kill (every police encounter except the army tier) raise wanted level. Percy and every story enemy kill never do, and a
            // spare never does. The ledger bit flags are the count.
            if (is_struct(_battle.encounter) && ((variable_struct_exists(_battle.encounter, "pedestrian") && _battle.encounter.pedestrian)
                || (variable_struct_exists(_battle.encounter, "police") && _battle.encounter.police && string_pos("police_army_", string(_battle.encounter.id)) != 1))) {
                pp_ledger_add_civilian_kill(_battle.ledger);
            }
            // Only a counted encounter is flagged: a flag not in datalags.json (Percy) would make the save refuse the file.
            if (pp_encounter_counts_for_unlock(_battle.encounter)) pp_ledger_set_flag(_battle.ledger, pp_encounter_kill_flag(_battle.encounter.id), true);
            // R2 (R16, R25): killing every counted storm encounter grants the Master Bolt itself, with a clear banner
            // line on the closing board. The power unlock line alone was easy to miss, so the grant sets its own flag.
            if (pp_storm_bolt_latch(_battle.ledger)) _battle.bolt_granted = true;
            if (pp_all_encounters_killed_latch()) {
                _battle.unlock_line = pp_battle_unlock_line();
            }
            // CORRUPT 2026-11-30: the first time the kill tier rises, the magic speaks once (corrupt_seen_N marks it done).
            _battle.rise_id = "";
            var _rt = pp_kill_tier();
            if (_rt > 0 && !pp_ledger_flag(_battle.ledger, "corrupt_seen_" + string(_rt))) {
                pp_ledger_set_flag(_battle.ledger, "corrupt_seen_" + string(_rt), true);
                _battle.rise_id = "corrupt_rise_" + string(_rt);
            }
            // R3 (R19): the chance drop. One roll per kill on the fight's seeded stream; the fixed rewards above
            // this block are untouched, since they are read on their own paths and not here.
            _battle.drop_item = pp_battle_roll_drop(_battle);
            // R3 (R02): Percy dead. There is no per member hp in the engine: the fight's only hp is the actor's
            // (the hero row), party slots carry no hp field, and pp_ledger holds flags only. So Percy's death is
            // tracked where it happens, the Percy boss fight ending in a kill, and that kill sets the trident's
            // pass_flag (percy_dead, data/items.json trident row), the one flag pp_equip_wields reads. Zander can
            // hold the trident only from this fight on. A spare recruits Percy instead (party.json roster), so a
            // spare never sets this flag.
            if (string(_battle.enemy.id) == "percy") {
                pp_ledger_set_flag(_battle.ledger, "percy_dead", true);
                pp_ledger_set_flag(_battle.ledger, "percy_lost", true);
                pp_ledger_set_flag(_battle.ledger, "own_trident", true);
                pp_ledger_set_flag(_battle.ledger, "own_percys_flintlock", true);
                pp_ledger_set_flag(_battle.ledger, "percy_recruited", false);
                if (is_struct(_battle.ledger) && variable_struct_exists(_battle.ledger, "members")
                    && is_struct(_battle.ledger.members) && variable_struct_exists(_battle.ledger.members, "percy")) {
                    variable_struct_remove(_battle.ledger.members, "percy");
                }
                _battle.percy_dead = true;
            }
        }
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
        for (var _dm = 0; _dm < array_length(_battle.party); _dm++) _battle.party[_dm].hp = _battle.party[_dm].max_hp;
        _battle.actor.hp = _battle.actor.max_hp;
    }
    if (!_battle.defeated) {
        pp_battle_members_commit(_battle);
    }
    _battle.recorded = true;
    // FINAL-SCOPE C1 (2026-11-03): the route reads the fight's result from one place.
    pp_battle_publish_outcome(_battle);
    return _battle;
}

/// R2 (R17): how much damage the fight did to the enemy (max_hp minus what is left, never negative). The overworld
/// reads it on a spare to tell a clean mercy (no damage, the NPC stays) from a damaged one (the NHS takes them).
function pp_battle_damage_done(_battle) {
    if (!variable_struct_exists(_battle, "enemy") || !is_struct(_battle.enemy)) return 0;
    if (!variable_struct_exists(_battle.enemy, "max_hp")) return 0;
    return max(0, _battle.enemy.max_hp - _battle.enemy_hp);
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
        // R2 (R17): the damage this fight did travels with the outcome, for the mercy rules on the map.
        global.pp.last_battle.damage_done = pp_battle_damage_done(_battle);
        if (variable_struct_exists(_battle.enemy, "max_hp")) global.pp.last_battle.enemy_max_hp = _battle.enemy.max_hp;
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
        _battle.gameover_note = "save could not be restored";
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
    // PHASE M 2026-12-13: police are never spared on low health. The talk meter reads full exactly when trust opens the gate
    // (pp_talk_apply), so for them SPARE needs a full meter and nothing else.
    if (variable_struct_exists(_battle.encounter, "police") && _battle.encounter.police) return false;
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
    return ["corridor", "wardroom", "deck_night", "quay_dusk", "quay_town", "ship_deck", "ship_office", "deck_night_r3", "quay_dusk_r3"];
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
    // R3 wire: the Percy boss intro. While the intro phase runs on the quay_percy_intro dialogue (PERCY SKYE,
    // Reincarnation of Poseidon, in data/dialogue/all.json), the field is the stance image instead of a strip.
    // Title text and timing are untouched: the dialogue still enters on the same step from pp_battle_step_intro
    // and the message window still draws over the top of the field. Falls back to the strip when the art is absent.
    if (((_battle.phase == PPBattlePhase.intro) || (_battle.phase == PPBattlePhase.message && variable_struct_exists(_battle, "intro_stance") && _battle.intro_stance) || (_battle.phase == PPBattlePhase.menu && variable_struct_exists(_battle, "intro_wipe") && _battle.intro_wipe))
        && is_struct(_battle.encounter)
        && variable_struct_exists(_battle.encounter, "intro_dialogue")
        && string(_battle.encounter.intro_dialogue) == "quay_percy_intro"
        && pp_art_has("boss_stance_r3")) {
        // R10 boss v3: light paper backdrop over the WHOLE frame (not just to
        // PP_MENU_TOP) so dark trousers read, an ink drop shadow offset 2 px
        // behind the stance, stance at y 92 to 204, ink ground band from 200
        // to the frame bottom with a paper top edge. The old frame had legs
        // over a black triangle and an empty teal bottom third.
        // R14: stance drawn 4 px lower so its feet overlap the ground band
        // top edge instead of ending exactly on it, where black shoes on a
        // black band read as floating.
        draw_set_colour(pp_role_colour("paper"));
        draw_rectangle(0, 0, PP_FRAME_W, PP_FRAME_H, false);
        draw_set_colour(pp_role_colour("dim"));
        draw_triangle(0, 56, PP_FRAME_W, 56, PP_FRAME_W, 120, false);
        draw_set_colour(pp_role_colour("ink"));
        for (var _sl = 0; _sl < 6; _sl++) draw_rectangle(8 + _sl * 40, 64 + (_sl mod 2) * 40, 24 + _sl * 40, 67 + (_sl mod 2) * 40, false);
        var _slide = 0;
        if (_battle.phase == PPBattlePhase.intro) _slide = -PP_FRAME_W + min(PP_FRAME_W, _battle.phase_steps * 16);
        // R15: the wipe out is the entry slide in reverse, the same 16 px
        // per step, so the stance leaves the frame it entered from the other side.
        if (_battle.phase == PPBattlePhase.menu) _slide = min(PP_FRAME_W, _battle.phase_steps * (PP_FRAME_W div PP_INTRO_WIPE_STEPS));
        pp_art_draw("boss_stance_r3", 0, _slide + 2, pp_battle_bg_y() + 94, pp_role_colour("ink"), 1);
        pp_art_draw("boss_stance_r3", 0, _slide, pp_battle_bg_y() + 92, PP_UNTINTED, 1);
        draw_set_colour(pp_role_colour("ink"));
        draw_rectangle(0, 200, PP_FRAME_W, PP_FRAME_H, false);
        draw_set_colour(pp_role_colour("paper"));
        draw_rectangle(0, 200, PP_FRAME_W, 203, false);
        draw_set_colour(pp_role_colour("dim"));
        for (var _gd = 0; _gd < 16; _gd++) draw_rectangle(_gd * 16, 212, _gd * 16 + 7, 215, false);
        return "boss_stance_r3";
    }
    var _name = _battle.bg_name;
    if (_name == "") _name = pp_battle_bg_name(_battle);

    // The ground band, 112 to the menu band, as dithered dim and ink cells instead of one flat dim slab,
    // so the strip's lower edge and the party panel share a texture rather than a blank band. The strip
    // itself (168 rows when the new scene art is in the build) covers this band; the dither is what a
    // fight with a missing strip draws on. Both roles are carried by every set in data\room_palettes.json,
    // so RULE 0 holds in every room.
    var _ground_y = pp_battle_bg_h();
    for (var _gr = 0; _gr < (PP_MENU_TOP - _ground_y) div 8; _gr++) {
        for (var _gc = 0; _gc < 32; _gc++) {
            if ((_gr + _gc) mod 2 == 0) draw_set_colour(pp_role_colour("dim"));
            else draw_set_colour(pp_role_colour("ink"));
            draw_rectangle(_gc * 8, _ground_y + _gr * 8, _gc * 8 + 7, _ground_y + _gr * 8 + 7, false);
        }
    }

    var _sprite = pp_battle_bg_sprite(_name);
    if (pp_art_has(_sprite)) {
        if (pp_battle_trip_active(_battle)) pp_battle_trip_draw(_battle, _sprite, 0, pp_battle_bg_x(), pp_battle_bg_y(), 7);
        else pp_art_draw(_sprite, 0, pp_battle_bg_x(), pp_battle_bg_y(), PP_UNTINTED, 1);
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
/// PARTY lane 2026-11-28: the roster in data\characters\party.json says who is in the party and when. A member with
/// joined "start" is always in; one with a recruit_flag is in once that story flag is set in the ledger (so the flag
/// is in the save and Continue brings the member back). A sheet the roster does not list stays in, as before.
function pp_party_member_joined(_id) {
    if (!is_struct(global.pp_data) || !variable_struct_exists(global.pp_data, "party")) return true;
    var _party = global.pp_data.party;
    if (!is_struct(_party) || !variable_struct_exists(_party, "roster") || !is_array(_party.roster)) return true;
    for (var i = 0; i < array_length(_party.roster); i++) {
        var _row = _party.roster[i];
        if (string(_row.member) != string(_id)) continue;
        if (variable_struct_exists(_row, "lost_flag") && variable_global_exists("pp_ledger") && is_struct(global.pp_ledger)
            && pp_ledger_flag(global.pp_ledger, string(_row.lost_flag))) return false;
        if (string(_row.member) == "percy" && variable_global_exists("pp_ledger") && is_struct(global.pp_ledger)
            && (pp_ledger_flag(global.pp_ledger, "percy_dead") || pp_ledger_flag(global.pp_ledger, "percy_killed"))) return false;
        if (!variable_struct_exists(_row, "recruit_flag")) return true;
        if (!variable_global_exists("pp_ledger") || !is_struct(global.pp_ledger)) return false;
        return pp_ledger_flag(global.pp_ledger, string(_row.recruit_flag));
    }
    return true;
}

function pp_battle_party_slots() {
    var _out = [];
    var _screen = pp_battle_layout();
    if (is_undefined(_screen)) return _out;
    if (!is_array(_screen.party)) return _out;
    for (var i = 0; i < array_length(_screen.party); i++) {
        var _row = _screen.party[i];
        if (!pp_party_member_joined(string_lower(string(_row.member)))) continue;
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

// ---------------------------------------------------------------------------------------------------------------
// PHASE H 2026-12-13 (Nayil): TRIPPING looks like it. On the turn of a combatant who is tripping, the enemy sprite and the battle
// background warp with a slow wave and step through four light NES tints. The turn skip and the command swap rolls are untouched
// (this is only a picture). Photosensitivity: the tint changes at most twice a second (PP_TRIP_CYCLE_STEPS is half a second of
// steps or more), the wave is a slow sine (0.06 rad a step, about 0.6 Hz), nothing flashes, and the menus, the boards and the
// party panel are never drawn through it. The pure functions are mirrored in tests/test_tripping_visual.py.
#macro PP_TRIP_CYCLE_STEPS 30
#macro PP_TRIP_AMP 3

/// True when _effects holds the tripping status.
function pp_trip_has(_effects) {
    if (!is_array(_effects)) return false;
    for (var i = 0; i < array_length(_effects); i++) if (string(_effects[i].id) == "tripping") return true;
    return false;
}

/// Whose turn the picture runs on: a tripping party member's turn (the menu and the resolve) or a tripping enemy's turn (the telegraph and the dodge).
function pp_trip_turn_of(_phase, _actor_trip, _enemy_trip) {
    if (_actor_trip and (_phase == PPBattlePhase.menu or _phase == PPBattlePhase.resolve)) return true;
    if (_enemy_trip and (_phase == PPBattlePhase.telegraph or _phase == PPBattlePhase.dodge)) return true;
    return false;
}

function pp_battle_trip_active(_battle) {
    if (!is_struct(_battle) or !variable_struct_exists(_battle, "actor_effects")) return false;
    return pp_trip_turn_of(_battle.phase, pp_trip_has(_battle.actor_effects), pp_trip_has(_battle.enemy_effects));
}

/// Which of the four tints is showing: one index per PP_TRIP_CYCLE_STEPS steps, so a change at most every half second.
function pp_trip_cycle_index(_steps) {
    return (max(0, _steps) div PP_TRIP_CYCLE_STEPS) mod 4;
}

/// The sideways shift of one sprite row: a slow sine down the rows that drifts with time.
function pp_trip_wave_dx(_row, _steps) {
    return round(sin(_row * 0.28 + _steps * 0.06) * PP_TRIP_AMP);
}

/// The four tints, the lightest step of four palette ramps (violet, moss, sea, gold), looked up by role so the palette decides them.
function pp_trip_tint(_index) {
    switch (_index mod 4) {
        case 0: return pp_role_colour("violet_5");
        case 1: return pp_role_colour("moss_5");
        case 2: return pp_role_colour("sea_5");
        case 3: return pp_role_colour("gold_5");
    }
    return PP_UNTINTED;
}

/// Draw a sheet frame row by row with the wave and the tint of the moment (the acid picture).
function pp_battle_trip_draw(_battle, _name, _frame, _x, _y, _shift) {
    var _info = pp_art_info(_name);
    if (is_undefined(_info)) return false;
    var _f = clamp(_frame, 0, _info.frames - 1);
    var _tint = pp_trip_tint(pp_trip_cycle_index(_battle.phase_steps + _shift));
    for (var _r = 0; _r < _info.frame_h; _r++) {
        draw_sprite_part_ext(_info.sprite, 0, _f * _info.frame_w, _r, _info.frame_w, 1,
                             _x + pp_trip_wave_dx(_r + _shift, _battle.phase_steps), _y + _r, 1, 1, _tint, 1);
    }
    return true;
}

/// The enemy, as background art in the battle screen's own enemy slot. PP_UNTINTED is the whole palette argument this
/// call makes: the sheet is drawn exactly as authored, in the three colours its sidecar names ($0F $02 $30), so no
/// sprite palette is spent on it and the strip keeps its four for the party.
function pp_battle_draw_enemy(_battle, _slot) {
    var _ok = pp_battle_draw_enemy_base(_battle, _slot);
    // Status marks ride on top of the enemy (big sheet's rect, or the slot for the small fallback).
    if (_battle.enemy_hp > 0 && !_battle.dissolve_active && array_length(_battle.enemy_effects) > 0) {
        var _lb = pp_battle_layout_b();
        if (!is_undefined(_lb) && pp_battle_enemy_big_name(_battle) != "") {
            var _e = _lb.enemy;
            pp_battle_draw_status_fx(_battle, "enemy", _e.cx - _e.frame_w div 2, _e.feet - _e.frame_h + 1, _e.frame_w, _e.frame_h, 4);
        } else if (!is_undefined(_slot)) {
            pp_battle_draw_status_fx(_battle, "enemy", _slot.x, _slot.y, _slot.w, _slot.h, 4);
        }
    }
    return _ok;
}

function pp_battle_draw_enemy_base(_battle, _slot) {
    // 2026-11-01: the big battle sheet at the battle_b anchor comes first; the legacy slot is the fallback.
    if (pp_battle_draw_enemy_big(_battle)) return true;
    if (is_undefined(_slot)) return false;

    var _name = pp_battle_enemy_sprite(_battle);
    if (_name != "") {
        if (pp_battle_trip_active(_battle)) pp_battle_trip_draw(_battle, _name, pp_battle_actor_frame(_battle, _name), _slot.x, _slot.y, 0);
        else pp_art_draw(_name, pp_battle_actor_frame(_battle, _name), _slot.x, _slot.y, PP_UNTINTED, 1);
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
    var _mercy_max = max(1, pp_act_mercy_max());
    var _mercy = 0;
    if (variable_struct_exists(_battle, "talk_mercy") && !is_undefined(_battle.talk_mercy)) _mercy = floor(_battle.talk_mercy);
    _mercy = clamp(_mercy, 0, _mercy_max);
    var _enemy_hp = max(0, floor(_battle.enemy_hp));
    var _enemy_max = max(1, floor(_battle.enemy.max_hp));
    return {
        member: string(_battle.actor.name),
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
    // R8: during the boss intro the stance image is the screen. The battle
    // sprites are the same two people drawn a second time over it, which hid
    // the stance Nayil asked to see, so they (and the plate) wait until the
    // intro board closes and the fight proper starts.
    var _intro_stance_on = is_struct(_battle.encounter)
        && variable_struct_exists(_battle.encounter, "intro_dialogue")
        && string(_battle.encounter.intro_dialogue) == "quay_percy_intro"
        && ((_battle.phase == PPBattlePhase.intro)
            || (variable_struct_exists(_battle, "intro_stance") && _battle.intro_stance)
            || (_battle.phase == PPBattlePhase.menu && variable_struct_exists(_battle, "intro_wipe") && _battle.intro_wipe));
    if (!_intro_stance_on) {
        pp_battle_draw_enemy(_battle, _enemy_slot);
        pp_battle_draw_party(_battle);
    }
    // Card PP-KNIFE: the swing, over the enemy's own slot for the first steps of the message a FIGHT opens. It is
    // drawn after the party so the arc crosses in front of the actors, and before the HUD so the enemy's name and
    // bars stay readable over it.
    pp_battle_draw_slash(_battle, _enemy_slot);
    pp_battle_draw_power_fx(_battle, _enemy_slot);

    if (!is_undefined(_layout_b)) {
        // 2026-11-01 battle screen B: the enemy's plate (name, HP, MERCY) is one window. It steps aside while the
        // timing bar, the telegraph line and the arena own the top of the field.
        if (_battle.phase != PPBattlePhase.dodge && !_intro_stance_on) {
            pp_battle_draw_plate_b(_battle, _layout_b);
        }
    }
    if (is_undefined(_layout_b) && !is_undefined(_enemy_slot)) {
        // Card BATTLE-FONT-WIRE: the enemy's name is the sheet's glyphs, over the slot the enemy stands in. The names
        // in data/enemies/all.json run to 11 characters (88 px) and the slot's centre would put the first glyph
        // outside the frame, so the name is centred on x 48, the nearest 8 px cell boundary that holds the longest
        // name whole (x 4 to x 92) and still reads as the enemy's own label.
        pp_font_draw_centre(pp_text_fit(string(_battle.enemy.name), 13), 48, 56, 1);
        var _title_a = pp_battle_enemy_title(_battle);   // Phase L: a row's own title line (Mollie Dunn: SOLENT) under the name
        if (_title_a != "") pp_font_draw_centre(pp_text_fit(_title_a, 13), 48, 65, 1);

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
        // MERCY v2: the fill eases toward the real value (live_mercy_shown) so a gain is seen moving, and the number sits
        // at the right end of the label row (the share is still floor(_will_w * _legacy_hud.mercy_frac) once eased).
        // MERCY is always out of 100 (2026-12-17): the fill is the meter's own share of 100, eased so a gain is
        // seen moving, and the number beside the label is the meter itself. The old trust_to_spare x 20 top (60
        // at three talks) is gone from both plates; the spare gate itself still reads trust and hp in
        // pp_battle_spare_allowed, exactly as spec 07 wrote it.
        var _spare_mercy = pp_act_mercy_max();
        var _mercy_raw = floor(clamp(_legacy_hud.mercy_frac, 0, 1) * 100);
        var _mercy_target = clamp(_mercy_raw / _spare_mercy, 0, 1) * 100;
        if (!variable_struct_exists(_battle, "live_mercy_shown") || _battle.live_mercy_shown < 0) _battle.live_mercy_shown = _mercy_target;
        _battle.live_mercy_shown += clamp(_mercy_target - _battle.live_mercy_shown, -0.8, 0.8);
        draw_rectangle(_will_x, _will_y, _will_x + floor(_will_w * (_battle.live_mercy_shown / 100)), _will_y + 3, false);
        var _mercy_num = string(min(_spare_mercy, floor(_battle.live_mercy_shown * _spare_mercy / 100))) + "/" + string(_spare_mercy);
        pp_font_draw(_mercy_num, _will_x + _will_w - pp_font_width(_mercy_num), _bar_y + 12, 1);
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
    if (!is_undefined(_layout_b) && _battle.phase == PPBattlePhase.menu && is_undefined(_battle.messages) && !_intro_stance_on
        && !pp_talk_live_open_now(_battle)) {
        var _who = pp_battle_active_slot(_battle);
        if (!is_undefined(_who)) pp_battle_draw_turn_banner(string(_who.name) + "'S TURN");
    }

    if (!is_undefined(_layout_b) && !_intro_stance_on && _battle.phase != PPBattlePhase.menu && _battle.phase != PPBattlePhase.resolve) {
        pp_battle_draw_band_frame();
        if (_battle.phase==PPBattlePhase.message && !is_undefined(_battle.messages)) pp_font_draw(pp_text_fit(pp_text_board_done(_battle.messages) ? "PRESS Z TO CONTINUE" : "READING...", 20), 16, PP_MENU_TOP + 8, 1);
    }
    if (_intro_stance_on) {
        draw_set_colour(pp_role_colour("ink"));
        draw_rectangle(0, 0, PP_FRAME_W, 55, false);
        draw_set_colour(pp_role_colour("paper"));
        draw_rectangle(0, 0, PP_FRAME_W, 3, false);
        draw_rectangle(0, 52, PP_FRAME_W, 55, false);
        pp_font_draw_centre("PERCY SKYE", PP_FRAME_W * 0.5, 8, 1);
        pp_font_draw_centre("Reincarnation of Poseidon", PP_FRAME_W * 0.5, 24, 1);
        pp_font_draw_centre("PRESS Z", PP_FRAME_W * 0.5, 40, 1);
        // R15: the intro dialogue is visible on the stance screen. The
        // message box stays suppressed (it sits at y 0 to 48 and would
        // cut the heads), so the board types in the gap between the
        // banner at y 0 to 55 and the stance top at y 92, on its own
        // paper plate at y 56 to 88. Three rows at the 10 px pitch fit.
        if (!is_undefined(_battle.messages) && _battle.phase == PPBattlePhase.message) {
            draw_set_colour(pp_role_colour("paper"));
            draw_rectangle(8, 56, PP_FRAME_W - 8, 88, false);
            draw_set_colour(pp_role_colour("dim"));
            draw_rectangle(8, 56, PP_FRAME_W - 8, 88, true);
            pp_text_board_draw(_battle.messages, 16, 60);
        }
    }
    if ((_battle.phase == PPBattlePhase.menu || _battle.phase == PPBattlePhase.resolve) && !_intro_stance_on) {
        // Card R30: while a talk is open the band draws its three options instead of the command list, and the prompt
        // takes the message window. Both shapes are spec 16 section 1: the options are the enemy's own three lines.
        // Card t_ee178652: while the live entry box is up the band is drawn empty, so the screen does not jump a
        // panel away from the player mid sentence and no command can be picked underneath a text box.
        if (pp_talk_live_open_now(_battle)) pp_battle_draw_band_empty();
        else if (_battle.talk_stage != "") pp_talk_draw_options(_battle);
        else if (_battle.phase == PPBattlePhase.resolve) pp_battle_draw_howto(_battle);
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
    } else if (!is_undefined(_battle.messages) && !_intro_stance_on) {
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
        // MERCY v2: the pop sits just under the enemy's plate, beside the meter it describes, not on the enemy's face.
        _mercy_cx = PP_FRAME_W - 68;
        pp_font_draw_plated_centre(_mercy_text, _mercy_cx, 92, 1);
        pp_battle_draw_plus(floor(_mercy_cx - pp_font_width(_mercy_text) * 0.5) + 4, 92 + 4);
    }
    if (_battle.popup_steps > 0 && _battle.popup_enemy && !is_undefined(_enemy_slot)) {
        // Card BATTLE-FONT-WIRE: the number is the sheet's glyphs on a plate of the room's ink, because it rises over
        // the enemy's sheet, and white on a light body is not a number a player can read. Card t_4275136f moves it
        // from x 200 to the enemy's own slot centre with the enemy it belongs to.
        var _pop_y = (is_undefined(_layout_b) ? 120 : 84) - clamp(PP_DAMAGE_POPUP_STEPS + 20 - _battle.popup_steps, 0, PP_DAMAGE_POPUP_STEPS);
        if (_battle.popup_crit) {
            // Gun card: a crit number sits on a gold plate, struck twice a pixel apart (heavier), under a CRIT! tag.
            var _ctext = "-" + string(_battle.popup_value);
            var _cpx = _enemy_slot.x + _enemy_slot.w * 0.5;
            var _cw = pp_font_width(_ctext);
            pp_battle_ret_rect("ink", _cpx - _cw div 2 - 5, _pop_y - 4, _cw + 11, 14);
            pp_battle_ret_rect("gold", _cpx - _cw div 2 - 3, _pop_y - 2, _cw + 7, 10);
            pp_font_draw(_ctext, _cpx - _cw div 2, _pop_y, 1);
            pp_font_draw(_ctext, _cpx - _cw div 2 + 1, _pop_y, 1);
            pp_font_draw_plated_centre("CRIT!", _cpx, _pop_y - 14, 1);
        } else {
            pp_font_draw_plated_centre("-" + string(_battle.popup_value), _enemy_slot.x + _enemy_slot.w * 0.5, _pop_y, 1);
        }
    }

    if (_battle.phase == PPBattlePhase.telegraph) {
        var _warn = "here it comes";
        if (variable_struct_exists(_battle.enemy, "telegraph_line")) _warn = _battle.enemy.telegraph_line;
        // PHASE H: an enemy may carry several attack names, one per turn (Mollie Dunn).
        if (variable_struct_exists(_battle.enemy, "telegraph_lines") and is_array(_battle.enemy.telegraph_lines) and array_length(_battle.enemy.telegraph_lines) > 0) {
            _warn = _battle.enemy.telegraph_lines[_battle.turn mod array_length(_battle.enemy.telegraph_lines)];
        }
        if (is_undefined(_layout_b)) pp_font_draw_centre(_warn, PP_FRAME_W * 0.5, 96, 1);
        else pp_battle_draw_telegraph_b(_warn);
    }

    // Gun card: the crit flash. Solid for its first steps, then flickering, in the text role like the hit flash.
    if (_battle.crit_flash > 0 && (_battle.crit_flash > 9 || (_battle.crit_flash div 2) mod 2 == 1)) {
        draw_set_alpha(_battle.crit_flash > 9 ? 0.9 : 0.6);
        draw_set_colour(pp_role_colour("text"));
        draw_rectangle(0, 0, PP_FRAME_W, PP_FRAME_H, false);
        draw_set_alpha(1);
    }
    pp_battle_draw_crit_fx(_battle, _enemy_slot);

    // Phase transition flash (2026-12-17): while a crossing's flash counts down, the enemy's slot flickers in
    // the text role. The new figure lands only when the crossing's quip board closes
    // (pp_battle_after_message), so the flash always plays over the old figure.
    if (_battle.phase_flash_steps > 0 && !is_undefined(_enemy_slot) && (_battle.phase_flash_steps div 2) mod 2 == 1) {
        draw_set_alpha(0.6);
        draw_set_colour(pp_role_colour("text"));
        draw_rectangle(_enemy_slot.x, _enemy_slot.y, _enemy_slot.x + _enemy_slot.w - 1, _enemy_slot.y + _enemy_slot.h - 1, false);
        draw_set_alpha(1);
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

/// PLAYTEST BATCH 2026-12-13 (round 2): while a weapon command runs, the command band says in plain words what to do, every
/// time, not only the first. Up to four rows of 28 characters; the title row names the weapon's move.
function pp_battle_howto_lines(_battle) {
    if (!is_undefined(_battle.cdt)) {
        var _c = _battle.cdt;
        var _n = min(_c.beat + 1, PP_CDT_BEATS);
        var _l = ["MASTER BOLT: CONDUCT", "PRESS Z AS EACH PULSE HITS", "THE GOLD NODE. PULSE " + string(_n) + " OF " + string(PP_CDT_BEATS)];
        if (array_length(_c.grades) > 0) array_push(_l, "LAST: " + pp_cdt_grade_word(_c.grades[array_length(_c.grades) - 1]));
        return _l;
    }
    if (!is_undefined(_battle.thr)) {
        var _t = _battle.thr;
        var _step = "HOLD Z TO DRAW BACK";
        if (_t.st == "draw") _step = "LET GO IN THE GOLD WINDOW";
        else if (_t.st == "stab") _step = pp_thr_twist_in_window(_t.rel) ? "PRESS Z NOW TO TWIST!" : "PRESS Z AT IMPACT TO TWIST";
        else if (_t.st == "hold") _step = _t.twisted ? "TWISTED! CRITICAL HIT" : "THAT WAS A " + string_upper(_t.grade) + " THRUST";
        return ["TRIDENT: THRUST", _step, "HOLD, LET GO, THEN TWIST"];
    }
    if (!is_undefined(_battle.ret)) {
        var _r = _battle.ret;
        return ["FLINTLOCK: RINGS", "PRESS Z WHEN THE RING HITS", "THE GOLD RING. SHOT " + string(min(_r.shot + 1, _r.shots)) + " OF " + string(_r.shots)];
    }
    return ["KNIFE: STRIKE", "PRESS Z WHEN THE MARK IS", "IN THE GOLD."];
}

function pp_cdt_grade_word(_grade) {
    switch (_grade) {
        case "perfect": return "PERFECT";
        case "good": return "GOOD";
        case "graze": return "GRAZE";
    }
    return "MISS";
}

function pp_battle_draw_howto(_battle) {
    pp_battle_draw_band_frame();
    var _lines = pp_battle_howto_lines(_battle);
    for (var i = 0; i < array_length(_lines); i++) pp_font_draw(pp_text_fit(_lines[i], 28), 16, PP_MENU_TOP + 8 + i * 12, 1);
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
        if (_state.enabled) pp_font_draw(pp_text_fit(_entry.label, 12), _x, _yy, 1);
        else pp_font_draw_struck(pp_text_fit(_entry.label, 12), _x, _yy, 1);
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
        if (_held != "") pp_font_draw(pp_text_fit("HELD: " + _held, 28), 16, PP_FRAME_H - (is_undefined(_lb) ? 16 : 20), 1);
        var _insp = pp_battle_status_inspect_line(_battle);
        if (_insp != "") pp_font_draw(pp_text_fit(_insp, 28), 16, PP_FRAME_H - (is_undefined(_lb) ? 16 : 20) - 9, 1);
    }
}

function pp_battle_draw_bar(_battle) {
    if (!is_undefined(_battle.ret)) {
        pp_battle_draw_reticle(_battle);
        return;
    }
    if (!is_undefined(_battle.thr)) {
        pp_thrust_draw(_battle);
        return;
    }
    if (!is_undefined(_battle.cdt)) {
        pp_conduit_draw(_battle);
        return;
    }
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
    if (variable_struct_exists(_battle, "enemy_battle_sprite") && string(_battle.enemy_battle_sprite) != "") _name = string(_battle.enemy_battle_sprite);
    else if (variable_struct_exists(_battle.enemy, "battle_sprite")) _name = string(_battle.enemy.battle_sprite);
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
    // PHASE H: the trident's landing knocks the enemy back and flashes its hit frame for the first 8 steps of the hold.
    if (is_struct(_battle.thr) and _battle.thr.st == "hold") {
        _shake += pp_thr_enemy_dx(_battle.thr);
        if (PP_THR_HOLD - _battle.thr.hold < 8) _hit = true;
    }
    if (pp_battle_fx_running(_battle) && _battle.power_anim == "quake") _shake = ((_battle.phase_steps div 2) mod 2 == 0) ? 3 : -3;
    if (pp_battle_fx_running(_battle) && _battle.power_anim == "tide" && _battle.phase_steps >= 26 && _battle.phase_steps < 40) {
        _shake = ((_battle.phase_steps div 2) mod 2 == 0) ? 2 : -2;
    }
    // POLISH GODLY: while the dodge phase runs the boss follows the arena's effects: it shakes with the frame, raises
    // when a strike builds, plants when it lands, breathes a pixel, and shows its hit frame during a white flash.
    var _dy = 0;
    var _glow = false;
    if (_battle.phase == PPBattlePhase.dodge && !is_undefined(_battle.arena)) {
        _shake += pp_arena_shake_x(_battle.arena);
        _dy = pp_arena_pose_dy(_battle.arena) + round(sin(_battle.phase_steps * 6));
        _glow = (_battle.arena.flash_steps > 0);
    }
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
        if ((_hit || _glow) && pp_art_frames(_name) > 2) _f = 2;
        if (pp_battle_trip_active(_battle)) pp_battle_trip_draw(_battle, _name, _f, _e.cx - _e.frame_w div 2 + _shake, _e.feet - _e.frame_h + 1 + _dy, 0);
        else pp_art_draw(_name, _f, _e.cx - _e.frame_w div 2 + _shake, _e.feet - _e.frame_h + 1 + _dy, PP_UNTINTED, 1);
        return true;
    }
    // An enemy with no big sheet keeps its small one, at the same anchor and the same scale.
    var _old = pp_battle_enemy_sprite(_battle);
    if (_old != "") {
        var _info = pp_art_info(_old);
        if (pp_battle_trip_active(_battle)) pp_battle_trip_draw(_battle, _old, pp_battle_actor_frame(_battle, _old), _e.cx - _info.frame_w div 2 + _shake, _e.feet - _info.frame_h + 1, 0);
        else pp_art_draw(_old, pp_battle_actor_frame(_battle, _old), _e.cx - _info.frame_w div 2 + _shake,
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
        case "kirin":
            // KIRIN 2026-11-30: thunderheads darken the field, forks crack down for 60 steps, a serpent bolt strikes at
            // PP_KIRIN_STRIKE with a white flash, shake, freeze frames, afterimage sparks and a scorch on the enemy.
            var _fy0 = 48;
            var _fy1 = _feet + 12;
            var _hold = (_s >= PP_KIRIN_STRIKE + 4 && _s < PP_KIRIN_STRIKE + 8);   // freeze frames: the picture stops
            var _t = _hold ? PP_KIRIN_STRIKE + 4 : _s;
            var _dark = clamp(_s / 18, 0, 1) * ((_s > 96) ? clamp((110 - _s) / 14, 0, 1) : 1);
            var _gap = (_dark < 0.5) ? 4 : 2;
            for (var _dy = _fy0; _dy < _fy1; _dy += 4) {
                if (_dark > 0.1) pp_battle_swatch("k", 0, _dy, PP_FRAME_W, (_dark < 0.5) ? 1 : 2);
                if (_dark >= 1 && (_dy div 4) mod 2 == 0) pp_battle_swatch("k", 0, _dy + 2, PP_FRAME_W, 2);
            }
            for (var _cb = 0; _cb < 8; _cb++) {
                var _bx = _cb * 34 + (pp_battle_fx_hash(_cb, 5) mod 9) - 6 + ((_t div 6 + _cb) mod 2);
                pp_battle_swatch("will", _bx, _fy0, 36, 6 + (pp_battle_fx_hash(_cb, 2) mod 10) * clamp(_t / 20, 0, 1));
            }
            if (_t >= 16 && _t < PP_KIRIN_STRIKE) {
                var _grow = (_t - 16) * 1.8;
                for (var _f = 0; _f < 3; _f++) {
                    var _fx = _cx + (_f - 1) * 52 + (pp_battle_fx_hash(_f, 7) mod 11) - 5;
                    for (var _fyy = _fy0 + 6; _fyy < min(_fy0 + 6 + _grow, _fy1 - 30); _fyy += 6) {
                        var _jx = _fx + ((pp_battle_fx_hash(_fyy div 6, _f + 3) mod 3) - 1) * 6;
                        pp_battle_swatch("will_hi", _jx - 1, _fyy, 5, 6);
                        pp_battle_swatch("white", _jx, _fyy, 2, 6);
                    }
                }
                if (_t > 40 && (_t div 3) mod 2 == 0) pp_battle_swatch("will_hi", 0, _fy0 + 6, PP_FRAME_W, 1);
            }
            if (_t >= PP_KIRIN_STRIKE - 6 && _t < PP_KIRIN_STRIKE + 12) {
                var _head = _slot.y + _slot.h div 2;
                var _rr = clamp((_t - (PP_KIRIN_STRIKE - 6)) * 22, 0, _head - _fy0);
                for (var _sy = _fy0; _sy < _fy0 + _rr; _sy += 4) {
                    var _sx = _cx + round(sin(_sy * 0.11 + _t * 0.5) * 16);
                    pp_battle_swatch("will", _sx - 7, _sy, 14, 4);
                    pp_battle_swatch("will_hi", _sx - 5, _sy, 10, 4);
                    pp_battle_swatch("white", _sx - 2, _sy, 4, 4);
                }
                var _hx = _cx + round(sin((_fy0 + _rr) * 0.11 + _t * 0.5) * 16);
                pp_battle_swatch("white", _hx - 8, _fy0 + _rr - 4, 16, 10);
                pp_battle_swatch("k", _hx - 5, _fy0 + _rr - 1, 3, 3);
                pp_battle_swatch("k", _hx + 2, _fy0 + _rr - 1, 3, 3);
            }
            if (_s >= PP_KIRIN_STRIKE && _s < PP_KIRIN_STRIKE + 3) pp_battle_swatch("white", 0, 0, PP_FRAME_W, 240);
            else if (_s >= PP_KIRIN_STRIKE + 3 && _s < PP_KIRIN_STRIKE + 6 && (_s mod 2 == 0)) pp_battle_swatch("will_hi", 0, _fy0, PP_FRAME_W, _fy1 - _fy0);
            if (_s >= PP_KIRIN_STRIKE + 8 && _s < 104) {
                for (var _k2 = 0; _k2 < 12; _k2++) {
                    var _kx = _cx + (pp_battle_fx_hash(_k2, 4) mod 61) - 30;
                    var _ky = _slot.y + _slot.h div 2 + (pp_battle_fx_hash(_k2, 8) mod 29) - 20 - ((_s - PP_KIRIN_STRIKE) mod 9);
                    if (((_s + _k2) div 2) mod 2 == 0) pp_battle_swatch((_k2 mod 2 == 0) ? "white" : "will_hi", _kx, _ky, 2, 2);
                }
            }
            if (_s >= PP_KIRIN_STRIKE + 6) {
                pp_battle_swatch("k", _cx - 14, _slot.y + _slot.h div 2 - 2, 28, 4);
                pp_battle_swatch("will", _cx - 9, _slot.y + _slot.h div 2 - 1, 18, 2);
            }
            break;
        case "spark_small":
            // FX2 2026-11-30: Static Jab, a third of Sky Splitter's scale and about a third of its length: a short 4 px
            // bolt drops onto the enemy's head from a hand's height above it, then a few sparks and a tiny ring.
            if (_s < 18) {
                var _sy = _slot.y + _slot.h div 2 - 22;
                var _ey = min(_slot.y + _slot.h div 2, _sy + 4 + _s * 2);
                for (var _zy = _sy; _zy < _ey; _zy += 3) {
                    var _zo = ((_zy div 3) mod 2 == 0) ? -2 : 2;
                    pp_battle_swatch("will_hi", _cx + _zo - 1, _zy, 4, 3);
                    pp_battle_swatch("white", _cx + _zo, _zy, 2, 3);
                }
            }
            if (_s >= 8 && _s < 20) {
                for (var _k = 0; _k < 4; _k++) {
                    var _kx = _cx + (pp_battle_fx_hash(_k, 3) mod 17) - 8;
                    var _ky = _slot.y + _slot.h div 2 - 4 + (pp_battle_fx_hash(_k, 9) mod 9) - 4;
                    if (((_s + _k) div 2) mod 2 == 0) pp_battle_swatch("white", _kx, _ky, 2, 2);
                }
            }
            break;
        case "tide":
            // A wave sweeps in from the left and rises over the enemy: foam crest, bright water, deep water, spray.
            // It hits at step 26 (white flash), then drains back out.
            // Ember fx3: wave with a curled crest on the leading columns, three foam layers, spray in two sizes, banded
            // impact, a foam collar at the feet, and a drain that runs from the right edge back out with a puddle.
            var _cols = 22;
            var _x0 = _cx - 44;
            for (var c = 0; c < _cols; c++) {
                var _cap = 34 + (pp_battle_fx_hash(c, 4) mod 8) + ((c mod 6) < 3 ? 3 : -2);
                var _hc = clamp(_s * 2 - c * 2, 0, _cap);
                if (_s >= 36) _hc = max(0, _hc - max(0, (_s - 36) * 4 - (_cols - 1 - c) * 2));
                if (_hc <= 0) continue;
                var _cxx = _x0 + c * 4;
                var _bot = _feet + (_s >= 36 ? 1 : 3);
                pp_battle_swatch("will", _cxx, _bot - _hc + 6, 4, max(0, _hc - 6));
                pp_battle_swatch("will_hi", _cxx, _bot - _hc + 2, 4, min(4, _hc - 2));
                pp_battle_swatch("white", _cxx, _bot - _hc, 4, 2);
                if (_hc > 10 && ((c + (_s div 3)) mod 5) == 0) pp_battle_swatch("white", _cxx + 1, _bot - _hc div 2, 2, 1);
                // the curl: while the front is still climbing the leading columns hook forward over the top
                if (_s >= 8 && _s < 30 && _hc >= _cap - 2 && c > 0 && (c mod 3) == 1 && _s * 2 - (c + 3) * 2 < _cap) {
                    pp_battle_swatch("will_hi", _cxx + 2, _bot - _hc - 3, 4, 3);
                    pp_battle_swatch("white", _cxx + 3, _bot - _hc - 5, 3, 2);
                }
            }
            // spray: 2x2 white drops and larger 3x3 light blue drops thrown off the crest, a second burst on impact
            if (_s >= 12 && _s < 48) {
                for (var d = 0; d < 18; d++) {
                    var _t = _s - 12 - (d mod 6) * 3;
                    if (_t < 0) continue;
                    var _dx = _x0 + 6 + (pp_battle_fx_hash(d, 6) * 76) div 97 + ((d >= 12) ? ((_s - 26) * (d mod 3 - 1)) : 0);
                    var _dy = _feet - 30 - (pp_battle_fx_hash(d, 8) mod 12) - (_t * 2 - (_t * _t) div 10);
                    if (_dy < 58 || _dy > _feet) continue;
                    var _big = (d mod 3 == 0);
                    pp_battle_swatch(_big ? "will_hi" : "white", _dx, _dy, _big ? 3 : 2, _big ? 3 : 2);
                }
            }
            // the impact: banded flashes (white then light blue) across the enemy and a foam collar at its feet
            if (_s >= 26 && _s < 32) {
                if (_s mod 2 == 0) pp_battle_swatch("white", _slot.x - 4, _slot.y + _slot.h div 3, _slot.w + 8, 4);
                else pp_battle_swatch("will_hi", _slot.x - 4, _slot.y + _slot.h div 3 + 4, _slot.w + 8, 2);
            }
            if (_s >= 26 && _s < 32 && (_s mod 3 == 0)) pp_battle_swatch("white", _slot.x - 4, _slot.y, _slot.w + 8, _slot.h);
            if (_s >= 26 && _s < 34) pp_battle_swatch("white", _x0, _feet + 1, _cols * 4, 3);
            if (_s >= 28 && _s < 36) pp_battle_swatch("will_hi", _x0, _feet + 3, _cols * 4, 2);
            // the puddle left behind as the wave retreats
            if (_s >= 46 && _s < 50) pp_battle_swatch("will_hi", _x0 + 4, _feet + 2, _cols * 4 - 8, 2);
            break;
        case "age":
            pp_battle_draw_hourglass(_cx - 14, _slot.y + 6, _s);
            pp_battle_draw_clock_ring(_cx, _slot.y + _slot.h div 2, _s);
            // the screen dims in pulses (every other scanline over the field), brightest early
            if ((_s mod 18) < 4) {
                for (var _ly = 48; _ly < 112; _ly += 2) pp_battle_swatch("k", 0, _ly, PP_FRAME_W, 1);
            }
            if (_s < 2) pp_battle_swatch("white", 0, 56, PP_FRAME_W, 56);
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

/// A clock motif: a large (scale 2) hourglass whose sand runs from the top bulb to the bottom while the enemy ages,
/// with a thin stream of falling grains from the neck down to the enemy's feet.
function pp_battle_draw_hourglass(_x, _y, _s) {
    var _p = clamp(_s / (PP_POWER_FX_STEPS - 6), 0, 1);
    for (var r = 0; r < 8; r++) {
        var _w = (14 - r * 2) * 2;
        pp_battle_swatch("white", _x + (28 - _w) div 2, _y + r * 2, _w, 2);
        pp_battle_swatch("white", _x + (28 - _w) div 2, _y + 30 - r * 2, _w, 2);
    }
    pp_battle_swatch("white", _x - 4, _y - 4, 36, 4);
    pp_battle_swatch("white", _x - 4, _y + 32, 36, 4);
    // glass interior: black behind the sand so it reads against any enemy
    for (var r = 1; r < 8; r++) {
        var _w = (14 - r * 2) * 2 - 4;
        if (_w > 0) {
            pp_battle_swatch("k", _x + (28 - _w) div 2, _y + r * 2, _w, 2);
            pp_battle_swatch("k", _x + (28 - _w) div 2, _y + 30 - r * 2, _w, 2);
        }
    }
    if (_s >= 36 && ((_s - 36) div 4) mod 2 == 0) pp_battle_swatch("grey", _x + 6, _y + 2, 16, 12);
    var _top = floor(6 * (1 - _p));
    for (var s = 0; s < _top; s++) pp_battle_swatch("gold", _x + 6 + s, _y + 14 - s * 2, 16 - s * 2, 2);
    var _bot = floor(6 * _p);
    for (var s = 0; s < _bot; s++) pp_battle_swatch("gold", _x + 6 + s, _y + 28 - s * 2, 16 - s * 2, 2);
    if (_p < 1) {
        for (var g = 0; g < 6; g++) {
            var _gy = _y + 15 + ((_s * 3 + g * 9) mod 40);
            pp_battle_swatch("gold", _x + 13 + (g mod 2), _gy, 2, 2);
        }
    }
}

/// A clock face drawn as a ring of 12 tick marks round the enemy. Tick i lights gold at step i * 3 and stays lit, so the
/// ring reads as progress; once all are lit the centre dot pulses.
function pp_battle_draw_clock_ring(_cx, _cy, _s) {
    for (var t = 0; t < 12; t++) {
        var _a = t * 30 - 90;
        var _tx = _cx + round(lengthdir_x(44, _a));
        var _ty = _cy + round(lengthdir_y(36, _a));
        var _big = (t mod 3 == 0);
        var _on = (_s >= t * 3);
        var _z = _big ? 4 : 2;
        pp_battle_swatch(_on ? "gold" : "grey", _tx - _z div 2, _ty - _z div 2, _z, _z);
    }
    // the hand, shorter and only while the ring is still filling
    if (_s < 36) {
        var _ha = _s * 10 - 90;
        for (var h = 1; h <= 4; h++) {
            pp_battle_swatch("white", _cx + round(lengthdir_x(h * 6, _ha)) - 1, _cy + round(lengthdir_y(h * 5, _ha)) - 1, 2, 2);
        }
    } else if (((_s - 36) div 6) mod 2 == 0) {
        pp_battle_swatch("white", _cx - 2, _cy - 2, 4, 4);
    }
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
        var _old = (pp_battle_fx_hash(b, 3) < (0.3 + _p * 0.9) * 97);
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
    if (_s >= 44) pp_battle_swatch("grey", _x + 6, _y + _h - 2, _w - 12, min(4, 1 + (_s - 44) div 2));
    var _cracks = floor(2 + _p * 8);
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
    if (_battle.sub_stage == "equip") return pp_battle_draw_equip(_battle);
    if (_battle.sub_stage == "power") {
        var _power = pp_battle_member_power(_battle);
        var _who = pp_battle_active_slot(_battle);
        if (is_undefined(_power)) return false;
        pp_font_draw(pp_text_fit(string(is_struct(_who) ? _who.name : "") + ": " + string(_power.name), 27), 24, _y, 1);
        pp_font_draw("DAMAGE " + string(pp_power_damage(_power)) + "  COST " + string(_power.cost), 24, _y + 14, 1);
    } else {
        return pp_battle_draw_item_list(_battle);
    }
    pp_font_draw("Z USE   X BACK", 24, _y + 34, 1);
    return true;
}

/// The plain sentence of what an item does, for the item menu: "Restores 6 HP.", "Throw at the enemy: Tipsy for 3 turns."
function pp_item_plain_text(_item) {
    var _kind = variable_struct_exists(_item, "kind") ? string(_item.kind) : "heal";
    var _t = "";
    var _turns = variable_struct_exists(_item, "duration_turns") ? string(_item.duration_turns) : "";
    switch (_kind) {
        case "heal": _t = "Restores " + string(variable_struct_exists(_item, "heal") ? _item.heal : 0) + " HP."; break;
        case "will_heal": _t = "Restores " + string(variable_struct_exists(_item, "will_heal") ? _item.will_heal : 0) + " WILL."; break;
        case "cure":
            var _cd = pp_battle_status_def(variable_struct_exists(_item, "cures") ? _item.cures : "");
            _t = "Cures " + (is_undefined(_cd) ? "a status" : string(_cd.name)) + "."; break;
        case "attack": _t = "Hits the enemy for " + string(variable_struct_exists(_item, "damage") ? _item.damage : 0) + "."; break;
        case "inflict":
            var _id = pp_battle_status_def(variable_struct_exists(_item, "inflicts") ? _item.inflicts : "");
            var _nm = is_undefined(_id) ? "a status" : string(_id.name);
            _t = ((variable_struct_exists(_item, "target") && _item.target == "self") ? "You get " : "The enemy gets ") + _nm + (_turns != "" ? " for " + _turns + " turns." : ".");
            break;
    }
    if (_kind == "attack" && variable_struct_exists(_item, "inflicts") && _item.inflicts != "") {
        var _ad = pp_battle_status_def(_item.inflicts);
        if (!is_undefined(_ad)) _t += " Then " + string(_ad.name) + ".";
    }
    if (variable_struct_exists(_item, "also_inflicts") && _item.also_inflicts != "") {
        var _bd = pp_battle_status_def(_item.also_inflicts);
        var _side = (variable_struct_exists(_item, "also_target") && _item.also_target == "enemy") ? "the enemy gets " : "you get ";
        if (!is_undefined(_bd)) _t += " But " + _side + string(_bd.name) + ".";
    }
    return _t;
}

/// How many of this item the party holds (the bag lists one entry per item).
function pp_item_count_owned(_battle, _item) {
    var _n = 0;
    for (var i = 0; i < array_length(_battle.actor.items); i++) if (string(_battle.actor.items[i].id) == string(_item.id)) _n += 1;
    return _n;
}

/// The item menu in the command band: up to three rows around the cursor (a clear arrow on the chosen one, the full name,
/// the count owned), then the plain sentence of what it does and who it lands on, then the keys.
function pp_battle_draw_item_list(_battle) {
    var _items = _battle.actor.items;
    var _n = array_length(_items);
    if (_n <= 0) return false;
    var _cur = clamp(_battle.item_cursor, 0, _n - 1);
    var _cap = 3;
    var _top = clamp(_cur - (_cap - 1), 0, max(0, _n - _cap));
    var _y0 = PP_MENU_TOP + 4;
    pp_font_draw("ITEMS   Z USE  X BACK", 16, _y0, 1);
    for (var i = 0; i < _cap && _top + i < _n; i++) {
        var _it = _items[_top + i];
        var _yy = _y0 + 9 + i * 8;
        if (_top + i == _cur) {
            draw_set_colour(pp_role_colour("dim"));
            draw_rectangle(10, _yy - 1, 232, _yy + 7, false);
            pp_font_draw(">", 14, _yy, 1);
        }
        pp_font_draw(pp_text_fit(string(_it.name), 20), 24, _yy, 1);
        var _cnt = "x" + string(pp_item_count_owned(_battle, _it));
        pp_font_draw(_cnt, 232 - pp_font_width(_cnt), _yy, 1);
    }
    var _sel = _items[_cur];
    var _tgt = (variable_struct_exists(_sel, "kind") && (_sel.kind == "attack" || (_sel.kind == "inflict" && !(variable_struct_exists(_sel, "target") && _sel.target == "self")))) ? "ON THE ENEMY" : "ON YOU";
    var _lines = pp_font_wrap(_tgt + ". " + pp_item_plain_text(_sel), 28);
    for (var k = 0; k < min(3, array_length(_lines)); k++) pp_font_draw(_lines[k], 16, _y0 + 9 + 3 * 8 + 3 + k * 8, 1);
    return true;
}

/// The equip list in the command band (28 columns, 6 rows of 8 px): up to three weapon rows with the cursor and an E on the
/// held one, then the selected weapon against the held one, its one line blurb, and the keys.
function pp_battle_draw_equip(_battle) {
    var _list = pp_battle_equip_list(_battle);
    var _n = array_length(_list);
    if (_n <= 0) return false;
    var _cur = pp_battle_weapon_row(_battle);
    var _lb = pp_battle_layout_b();
    var _cap = PP_EQUIP_BATTLE_ROWS;
    _battle.equip_cursor = clamp(_battle.equip_cursor, 0, _n - 1);
    var _top = clamp(_battle.equip_cursor - (_cap - 1), 0, max(0, _n - _cap));
    var _y0 = PP_MENU_TOP + 8;
    for (var i = 0; i < _cap && _top + i < _n; i++) {
        var _w = _list[_top + i];
        var _yy = _y0 + i * 9;
        // R16 (2026-12-04): the selected row gets a full width highlight bar behind it, so the weapon under
        // the cursor is unambiguous at a glance. The held tag sits right after the name, not at the far
        // edge of the band where it reads as a second cursor.
        if (_top + i == _battle.equip_cursor) {
            draw_set_colour(pp_role_colour("dim"));
            draw_rectangle(10, _yy - 1, 232, _yy + 7, false);
        }
        if (!is_undefined(_cur) && string(_cur.id) == string(_w.id)) pp_font_draw(pp_equip_ui_text("held_tag", "HELD"), 28 + (string_length(pp_text_fit(_w.name, 20)) + 1) * 8, _yy, 1);
        pp_font_draw(pp_text_fit(_w.name, 20), 28, _yy, 1);
        if (_top + i == _battle.equip_cursor) {
            if (!is_undefined(_lb) && pp_art_has("spr_pp_menu_cursor")) {
                pp_art_draw("spr_pp_menu_cursor", 0, 12, _yy, PP_UNTINTED, 1);
            } else {
                draw_set_colour(pp_role_colour("text"));
                draw_triangle(14, _yy, 14, _yy + 8, 20, _yy + 4, false);
            }
        }
    }
    draw_set_colour(pp_role_colour("text"));
    if (_top > 0) draw_triangle(218, _y0 + 6, 224, _y0 + 6, 221, _y0 + 1, false);
    if (_top + _cap < _n) draw_triangle(218, _y0 + (_cap - 1) * 9 + 1, 224, _y0 + (_cap - 1) * 9 + 1, 221, _y0 + (_cap - 1) * 9 + 6, false);
    var _sel = _list[_battle.equip_cursor];
    var _held = is_undefined(_cur) ? _sel : _cur;
    pp_battle_draw_equip_diff(_held, _sel, 16, _y0 + _cap * 9 + 2);
    var _blurb = variable_struct_exists(_sel, "equip_blurb") ? string(_sel.equip_blurb) : pp_equip_stat_text(_sel);
    // The effect takes the first 13 columns, the key hints the last 14: Z EQUIP X BACK.
    pp_font_draw(pp_text_fit(_blurb, 13), 16, _y0 + _cap * 9 + 11, 1);
    pp_font_draw(pp_text_fit(pp_equip_ui_text("keys", "Z EQUIP X BACK"), 14), 16 + 14 * 8, _y0 + _cap * 9 + 11, 1);
    return true;
}

#macro PP_EQUIP_BATTLE_ROWS 3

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
    // PARTY-INDEPENDENCE: while the enemy answers, the arrow sits on the member it is hitting.
    if (_battle.phase == PPBattlePhase.telegraph || _battle.phase == PPBattlePhase.dodge) return true;
    if (_battle.phase == PPBattlePhase.menu || _battle.phase == PPBattlePhase.resolve) return true;
    return (_battle.phase == PPBattlePhase.message && _battle.striker == _slot_index);
}

/// The slot the arrow marks: the member being hit while the enemy answers, otherwise the one choosing.
function pp_battle_marker_index(_battle) {
    if ((_battle.phase == PPBattlePhase.telegraph || _battle.phase == PPBattlePhase.dodge) && _battle.target >= 0) return _battle.target;
    return pp_battle_next_striker(_battle);
}

/// A member's status mark: the first active effect's boxed icon with its turns left, and +N when there are more. Any member,
/// not only the one choosing (a member who is not choosing keeps their effects in their party record).
function pp_battle_member_effects(_battle, _i) {
    if (_i == _battle.party_index) return _battle.actor_effects;
    if (_i < array_length(_battle.party) && variable_struct_exists(_battle.party[_i], "effects") && is_array(_battle.party[_i].effects)) return _battle.party[_i].effects;
    return [];
}

function pp_battle_draw_member_status(_battle, _i, _x, _y) {
    var _list = pp_battle_member_effects(_battle, _i);
    if (array_length(_list) <= 0) return false;
    pp_battle_draw_status_badge(_list[0], _x, _y);
    if (array_length(_list) > 1) pp_font_draw("+" + string(array_length(_list) - 1), _x + 18, _y + 1, 1);
    return true;
}

/// The one line the menu shows for the effects on the member choosing: what the first one does, cycling every 100 steps.
function pp_battle_status_inspect_line(_battle) {
    var _list = _battle.actor_effects;
    if (array_length(_list) <= 0) return "";
    var _e = _list[(_battle.phase_steps div 100) mod array_length(_list)];
    var _def = pp_battle_status_def(_e.id);
    // PHASE L: the sentence for a party target, whole (the old "NAME: plain" row ran past 28 columns and was cut mid word).
    var _own = pp_battle_status_line(_e.id, "actor");
    if (_own != "") return _own;
    var _txt = (!is_undefined(_def) && variable_struct_exists(_def, "plain")) ? string(_def.plain) : string(_e.name);
    return string_upper(string(_e.name)) + ": " + _txt;
}

/// The party panel: the layout's party members as portraits with their own two thin meters, then the HP and WILL bars of the member whose turn it is.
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
        if (pp_battle_member_down(_battle, i) && pp_art_frames(_name) > 6) _f = 6;
        // FINAL-SCOPE D2: the member swinging shows the sheet's three attack frames, one every PP_SLASH_FRAME_STEPS.
        if (_battle.striker == i && _battle.phase == PPBattlePhase.message && pp_art_frames(_name) > 4) {
            _f = 2 + min(2, _battle.phase_steps div PP_SLASH_FRAME_STEPS);
        }
        var _px = _q.party_x + i * _q.party_step + _shake_x;
        pp_art_draw(_name, _f, _px, _q.party_y, PP_UNTINTED, 1);
        // Playtest fix: the member whose command is being chosen carries a bobbing gold arrow above the portrait.
        if (i == pp_battle_marker_index(_battle) && pp_battle_turn_marker_now(_battle, i)) {
            var _bob = (_battle.phase_steps div 10) mod 2;
            for (var _r = 0; _r < 6; _r++) {
                pp_battle_swatch("gold", _px + 12 - (11 - _r * 2) div 2, _q.party_y - 14 + _r + _bob, 11 - _r * 2, 1);
            }
        }
        if (i == _battle.party_index) pp_battle_draw_status_fx(_battle, "actor", _px, _q.party_y, 24, 32, 2);
        // PLAYTEST BATCH 2026-12-13: every member shows their own status mark on the portrait (icon, turns left, +N more).
        pp_battle_draw_member_status(_battle, i, _px, _q.party_y + 22);
        // The member's name under the portrait (the layout's own `name`), centred on the 24 px sheet.
        var _pname = pp_text_fit(_slots[i].name, 8);
        pp_font_draw(_pname, max(4, _px + _q.name_dx - floor(pp_font_width(_pname) / 2)), _q.name_y, 1);
        // PARTY-INDEPENDENCE: each member's own hp and will, two thin meters under the name (existing dim and text roles).
        if (i < array_length(_battle.party)) {
            var _mm = _battle.party[i];
            pp_battle_draw_meter(_px, _q.name_y + 8, 24, 2, _mm.hp / max(1, _mm.max_hp));
            pp_battle_draw_meter(_px, _q.name_y + 11, 24, 2, _mm.will / max(1, _mm.will_max));
        }
        _drawn += 1;
    }
    pp_battle_swatch("grey", _q.rule_x, _q.y + 1, 1, _q.h * 8 - 2);
    // Card t_8dcd842f: the panel's two lines and two meters both come off pp_battle_hud_state, so the number a
    // player reads and the bar under it can never be one step apart.
    var _hud = pp_battle_hud_state(_battle);
    pp_font_draw(pp_text_fit(string_upper(_hud.member), 9), _q.stat_x + _shake_x, _q.hp_y - 9, 1);
    pp_font_draw(_hud.hp_text, _q.stat_x + _shake_x, _q.hp_y, 1);
    pp_battle_bar_b(_q.stat_x + _shake_x, _q.hp_bar_y, _q.bar_w, _q.bar_h, _hud.hp_frac,
                    _hud.hp_low ? "low" : "hp", _hud.hp_low ? "low_hi" : "hp_hi");
    pp_font_draw(_hud.will_text, _q.stat_x + _shake_x, _q.will_y, 1);
    pp_battle_bar_b(_q.stat_x + _shake_x, _q.will_bar_y, _q.bar_w, _q.bar_h, _hud.will_frac, "will", "will_hi");
    // R9 batt2: the party's active effects in their own window above the panel's right end, never bare
    // on the scene as the old row at panel y minus 11 was. The portraits stand at party_y, so the window
    // sits right of them from x 148; one badge per row there, two rows at most. A third party effect
    // would leave the window, which no fight in the data reaches.
    var _plist = pp_battle_effect_list(_battle, "actor");
    var _pn = min(array_length(_plist), 5);
    if (_pn > 0) {
        var _prows = min(_pn, 2);
        var _ph = 1 + _prows * 2;
        pp_battle_window_b(148, _q.y - 2 - _ph * 8, 13, _ph);
        pp_battle_draw_status_row(_battle, "actor", 152, _q.y - 2 - _ph * 8 + 3);
    }
    return _drawn;
}

/// 8x8 glyph bitmaps for the status badges (rows of 8, # set), keyed by the `indicator.glyph` field in
/// data\status_effects.json. Drawn with swatches only.
function pp_battle_status_glyph(_key) {
    switch (_key) {
        case "cup": return ["........", ".##.....", ".##.##..", ".####.#.", ".####.#.", "..###...", "..##....", "........"];
        case "leaf": return ["......##", ".....###", "...#####", "..######", ".######.", "######..", "#####...", "#......."];
        case "zzz": return ["#######.", "#######.", "....##..", "...##...", "..##....", "##......", "########", "########"];
        case "flake": return ["...##...", "#..##..#", ".#.##.#.", "..####..", "########", "..####..", ".#.##.#.", "#..##..#"];
        case "heart": return [".##..##.", "########", "########", "########", ".######.", "..####..", "...##...", "........"];
        case "eye": return ["..####..", ".######.", "##.##.##", "##.##.##", "##....##", ".##..##.", "..####..", "........"];
        case "bottle": return ["...##...", "...##...", "...##...", "..####..", "..####..", "..####..", ".######.", ".######."];
        case "skull": return [".######.", "##....##", "#.#..#.#", "#......#", ".######.", "..####..", "..####..", "..#..#.."];
        case "plus": return ["...##...", "...##...", "...##...", "########", "########", "...##...", "...##...", "...##..."];
        case "drop": return ["...##...", "...##...", "..####..", ".######.", ".######.", ".######.", "..####..", "........"];
        case "wave": return ["........", "..##....", ".####.##", "######.#", "########", "........", "########", "........"];
        case "bowl": return ["........", "........", "########", "########", ".######.", ".######.", "..####..", "........"];
        case "blob": return ["........", "...##...", "..####..", ".######.", "########", "########", ".######.", "..####.."];
        case "smirk": return ["........", ".##..##.", ".##..##.", "........", "#......#", ".#....#.", "..####..", "........"];
        case "flag": return ["#######.", "#######.", "#######.", "#######.", "#.......", "#.......", "#.......", "#......."];
        case "cloud": return ["........", "..###...", ".#####.#", "########", "########", ".######.", "........", "........"];
        case "smoke": return ["...#....", "..#.....", "...#....", "..#.....", "########", "########", "........", "........"];
        case "moon": return ["..####..", ".###....", "###.....", "###.....", "###.....", ".###....", "..####..", "........"];
        case "bolt": return ["....###.", "...###..", "..###...", ".#####..", "...###..", "..##....", ".##.....", "##......"];
        case "spiral": return ["########", "#......#", "#.####.#", "#.#..#.#", "#.#.##.#", "#.#....#", "#.######", "#......."];
        case "shroom": return ["..####..", ".######.", "########", "#.####.#", "...##...", "...##...", "...##...", "..####.."];
        case "shiver": return ["#..#..#.", ".#..#..#", "#..#..#.", ".#..#..#", "#..#..#.", ".#..#..#", "#..#..#.", "........"];
    }
    return ["########", "#......#", "#......#", "#......#", "#......#", "#......#", "#......#", "########"];
}

/// One badge: a 10x10 boxed glyph in the status's own colour, then the turns left. While the effect is new, refreshed
/// or on its last turn the badge flashes (colours swap every 4 steps).
function pp_battle_draw_status_badge(_inst, _x, _y) {
    var _def = pp_battle_status_def(_inst.id);
    var _glyph = "";
    var _col = "white";
    if (!is_undefined(_def) && variable_struct_exists(_def, "indicator")) {
        _glyph = string(_def.indicator.glyph);
        _col = string(_def.indicator.colour);
    }
    var _flash = (_inst.flash > 0 || _inst.turns_left <= 1) && ((current_time div 130) mod 2 == 0);
    pp_battle_swatch("grey", _x, _y, 10, 10);
    pp_battle_swatch(_flash ? _col : "k", _x + 1, _y + 1, 8, 8);
    var _bits = pp_battle_status_glyph(_glyph);
    for (var r = 0; r < 8; r++) {
        for (var c = 0; c < 8; c++) {
            if (string_char_at(_bits[r], c + 1) == "#") pp_battle_swatch(_flash ? "k" : _col, _x + 1 + c, _y + 1 + r, 1, 1);
        }
    }
    // R9 batt2: the real turns left, not capped. Frightened lasts 99 turns and the cap to 9 read as a
    // mystery 9 on the stray line; over 99 shows as 99+ so the number can never lie about the duration.
    pp_font_draw(pp_text_fit((_inst.turns_left > 99) ? "99+" : string(_inst.turns_left), 3), _x + 11, _y + 1, 1);
}

/// The longest status label a badge draws (data short, a whole word).
#macro PP_STATUS_SHORT_MAX 7

/// A side's active effects as badges (glyph, real turns left, the badge's own short label), wrapping to a
/// second row inside the caller's window when the frame's right edge is reached. R9 batt2: every badge
/// carries its own label (AFRAID for frightened, FROZEN for terrified), where the old row printed only
/// the last effect's short, so the AFRAID badge sat on screen with no name. The caller owns the backing
/// window: the enemy plate calls this at its own bottom rows, the party panel in a window above the panel.
/// A row is capped at 5 badges; the plate and the party window each fit two rows, so a third row would
/// leave its window, which no fight in the data reaches (the fear pair is the whole of it).
function pp_battle_draw_status_row(_battle, _target, _x, _y) {
    var _list = pp_battle_effect_list(_battle, _target);
    var _n = min(array_length(_list), 5);
    var _cx = _x;
    var _cy = _y;
    for (var i = 0; i < _n; i++) {
        if (_list[i].flash > 0) _list[i].flash -= 1;
        var _turns_text = (_list[i].turns_left > 99) ? "99+" : string(_list[i].turns_left);
        var _turns_w = pp_font_width(_turns_text);
        var _lab = string_upper(string(_list[i].name));
        var _ldef = pp_battle_status_def(_list[i].id);
        if (!is_undefined(_ldef) && variable_struct_exists(_ldef, "short")) _lab = string(_ldef.short);
        // BADGE FIX 2026-12-15 (trailer review: "SEASIK" read as a cut word): the data shorts are whole words of at most
        // PP_STATUS_SHORT_MAX letters, and the fit counts the turns number in front of the label, so it never cuts one.
        _lab = pp_text_fit(_lab, min(PP_STATUS_SHORT_MAX, pp_font_cols(PP_FRAME_W - 16 - (_x + 11 + _turns_w + 2))));
        var _need = 11 + _turns_w + 2 + pp_font_width(_lab);
        if (_cx > _x && _cx + _need > PP_FRAME_W - 16) {
            _cx = _x;
            _cy += 14;
        }
        pp_battle_draw_status_badge(_list[i], _cx, _cy);
        pp_font_draw(_lab, _cx + 11 + _turns_w + 2, _cy + 1, 1);
        _cx += _need + 6;
    }
    return _n;
}

/// Small flat-rectangle marks over a body rect (x, y, w, h) for each active effect on a side, cycling with the clock.
/// _n is how many marks per effect (4 on the enemy, 2 on a party portrait). Swatches only; a few pixels each.
function pp_battle_draw_status_fx(_battle, _target, _x, _y, _w, _h, _n) {
    var _list = pp_battle_effect_list(_battle, _target);
    var _t = current_time div 50;
    for (var e = 0; e < array_length(_list); e++) {
        var _id = _list[e].id;
        for (var i = 0; i < _n; i++) {
            var _hx = pp_battle_fx_hash(i + e * 5, 21);
            var _bx = _x + 3 + (_hx * (_w - 8)) div 97;
            var _per = 40 + pp_battle_fx_hash(i, 33) mod 20;
            var _ph = (_t + i * 13 + e * 7) mod _per;
            var _fr = _ph / _per;
            var _rise = _y + _h - 4 - floor(_fr * (_h - 8));
            var _fall = _y + 2 + floor(_fr * (_h - 8));
            switch (_id) {
                case "tipsy":
                    pp_battle_swatch((i mod 2 == 0) ? "white" : "will_hi", _bx + (((_t div 3) + i) mod 2) * 2, _rise, 3, 3);
                    break;
                case "drunk":
                    pp_battle_swatch((i mod 2 == 0) ? "low_hi" : "gold", _bx + (((_t div 4) + i) mod 2) * 2, _rise, 2, 2);
                    pp_battle_swatch("white", _bx + 3 + (((_t div 4) + i) mod 2) * 2, _rise - 3, 1, 1);
                    break;
                case "high":
                    var _sk = ["mercy_hi", "will_hi", "gold", "hp_hi"];
                    var _sp = ((_t div 6) + i) mod 4;
                    var _sx = _x + 3 + (pp_battle_fx_hash(i + (_t div 8), 5) * (_w - 8)) div 97;
                    var _sy = _y + 4 + (pp_battle_fx_hash(i + (_t div 8), 9) * (_h - 12)) div 97;
                    pp_battle_swatch(_sk[_sp], _sx, _sy + 1, 3, 1);
                    pp_battle_swatch(_sk[_sp], _sx + 1, _sy, 1, 3);
                    break;
                case "hungover":
                    // a dark cloud over the head and grey z's drifting up from it
                    if (i == 0) {
                        pp_battle_swatch("grey", _x + _w div 2 - 8, _y - 2, 16, 4);
                        pp_battle_swatch("k", _x + _w div 2 - 6, _y, 12, 3);
                        pp_battle_swatch("grey", _x + _w div 2 - 4, _y - 4, 8, 2);
                    } else if (i < 3) {
                        var _zx = _x + _w div 2 + 4 + i * 5 + floor(_fr * 6);
                        var _zy = _y - 6 - floor(_fr * 8) - i * 3;
                        pp_battle_swatch("grey", _zx, _zy, 4, 1);
                        pp_battle_swatch("grey", _zx + 2, _zy + 1, 1, 1);
                        pp_battle_swatch("grey", _zx + 1, _zy + 2, 1, 1);
                        pp_battle_swatch("grey", _zx, _zy + 3, 4, 1);
                    }
                    break;
                case "snow":
                    if (((_t div 4) + i) mod 3 != 0) {
                        var _gy = _y + 4 + (pp_battle_fx_hash(i, 14) * (_h - 12)) div 97;
                        pp_battle_swatch("white", _bx, _gy + 1, 3, 1);
                        pp_battle_swatch("white", _bx + 1, _gy, 1, 3);
                        pp_battle_swatch("will_hi", _bx + 1, _gy + 1, 1, 1);
                    }
                    break;
                case "charm":
                    var _hy = _rise;
                    pp_battle_swatch("hp_hi", _bx, _hy, 2, 2);
                    pp_battle_swatch("hp_hi", _bx + 3, _hy, 2, 2);
                    pp_battle_swatch("hp_hi", _bx, _hy + 2, 5, 1);
                    pp_battle_swatch("hp_hi", _bx + 1, _hy + 3, 3, 1);
                    pp_battle_swatch("hp_hi", _bx + 2, _hy + 4, 1, 1);
                    break;
                case "blind":
                    // a dark bar across the eyes with a pale glint that blinks
                    if (i == 0) {
                        pp_battle_swatch("grey", _x + _w div 2 - 12, _y + _h div 4 - 1, 24, 6);
                        pp_battle_swatch("k", _x + _w div 2 - 11, _y + _h div 4, 22, 4);
                        if ((_t mod 30) < 6) pp_battle_swatch("white", _x + _w div 2 - 8 + ((_t div 3) mod 16), _y + _h div 4 + 1, 2, 1);
                    }
                    break;
                case "poison":
                    pp_battle_swatch("mercy", _bx, _fall, 2, 3);
                    pp_battle_swatch("mercy_hi", _bx, _fall, 1, 1);
                    if (_ph < 3) pp_battle_swatch("mercy", _bx - 1, _y + _h - 3, 4, 1);
                    break;
                case "regen":
                    pp_battle_swatch("will_hi", _bx + 1, _rise, 1, 3);
                    pp_battle_swatch("will_hi", _bx, _rise + 1, 3, 1);
                    break;
                case "frightened":
                    // two sweat drops that slide down the side of the head
                    pp_battle_swatch("white", _bx, _fall, 1, 2);
                    pp_battle_swatch("white", _bx + 3, _fall + 3, 1, 2);
                    break;
                case "seasick":
                    pp_battle_swatch("sea_hi", _bx + (((_t div 4) + i) mod 2) * 2, _rise, 2, 2);
                    break;
                case "full":
                    pp_battle_swatch("gold", _bx + (((_t div 4) + i) mod 2) * 2, _rise, 2, 2);
                    break;
                case "saucy":
                    pp_battle_swatch("gold", _bx + (((_t div 4) + i) mod 2) * 2, _rise, 2, 2);
                    break;
                case "smug":
                    pp_battle_swatch("white", _bx + (((_t div 4) + i) mod 2) * 2, _rise, 2, 2);
                    break;
                case "pride":
                    pp_battle_swatch("hp_hi", _bx + (((_t div 4) + i) mod 2) * 2, _rise, 2, 2);
                    break;
                case "puffed":
                    pp_battle_swatch("white", _bx + (((_t div 4) + i) mod 2) * 2, _rise, 2, 2);
                    break;
                case "wheezy":
                    pp_battle_swatch("grey", _bx + (((_t div 4) + i) mod 2) * 2, _rise, 2, 2);
                    break;
                case "mellow":
                    pp_battle_swatch("mercy_hi", _bx + (((_t div 4) + i) mod 2) * 2, _rise, 2, 2);
                    break;
                case "jittery":
                    pp_battle_swatch("white", _bx + (((_t div 4) + i) mod 2) * 2, _rise, 2, 2);
                    break;
                case "tripping":
                    pp_battle_swatch("will_hi", _bx + (((_t div 4) + i) mod 2) * 2, _rise, 2, 2);
                    break;
                case "shroomed":
                    pp_battle_swatch("low_hi", _bx + (((_t div 4) + i) mod 2) * 2, _rise, 2, 2);
                    break;
                case "terrified":
                    // a pale shiver bar over the head that jumps a pixel each beat
                    pp_battle_swatch("white", _x + _w div 2 - 6 + ((_t div 4) mod 2), _y + 2, 12, 1);
                    break;
            }
        }
    }
}

/// The enemy's plate: its name, its health and its MERCY meter (the same meter the TALK options move).
function pp_battle_draw_plate_b(_battle, _lb) {
    var _p = _lb.plate;
    pp_battle_window_b(_p.x, _p.y, _p.w, _p.h);
    pp_font_draw_centre(pp_text_fit(string(_battle.enemy.name), 13), _p.x + _p.w * 4, _p.name_y, 1);
    var _title_b = pp_battle_enemy_title(_battle);   // Phase L: the title line sits on the plate's top edge, above the name
    if (_title_b != "") pp_font_draw_centre(pp_text_fit(_title_b, 13), _p.x + _p.w * 4, _p.y - 9, 1);
    // Card t_8dcd842f: the plate's two meters read the same struct as the party's, so the MERCY bar the TALK
    // options move is drawn from the value the fight holds and not from a second clamp at the draw call.
    var _hud = pp_battle_hud_state(_battle);
    pp_font_draw("HP " + string(_hud.enemy_hp) + "/" + string(_hud.enemy_max), _p.label_x, _p.hp_y, 1);
    pp_battle_bar_b(_p.bar_x, _p.hp_y + 1, _p.bar_w, _p.bar_h, _hud.enemy_frac,
                    _hud.enemy_low ? "low" : "hp", _hud.enemy_low ? "low_hi" : "hp_hi");
    // MERCY is always out of 100 (2026-12-17): the fill is the meter's own share of 100, eased so a gain is seen
    // moving, and the label carries the meter's own number. Both are display only; the meter itself is untouched.
    var _spare_m = pp_act_mercy_max();
    var _raw_m = floor(clamp(_hud.mercy_frac, 0, 1) * 100);
    var _tgt_m = clamp(_raw_m / _spare_m, 0, 1);
    if (!variable_struct_exists(_battle, "live_mercy_shown") || _battle.live_mercy_shown < 0) _battle.live_mercy_shown = _tgt_m * 100;
    _battle.live_mercy_shown += clamp(_tgt_m * 100 - _battle.live_mercy_shown, -0.8, 0.8);
    var _lab_m = string(_hud.mercy_label) + " " + string(min(100, floor(_battle.live_mercy_shown * _spare_m / 100)));
    pp_font_draw(pp_text_fit(_lab_m, 8), _p.label_x, _p.mercy_y, 1);
    pp_battle_bar_b(_p.bar_x, _p.mercy_y + 1, _p.bar_w, _p.bar_h, _battle.live_mercy_shown / 100, "mercy", "mercy_hi");
    // R9 batt2: the enemy's active effects, inside the plate's own bottom rows (the plate is 7 tiles
    // tall in data\ui_layouts.json), where the plate window is their backing. The row used to sit 2 px
    // below the plate on the scene with no box at all.
    pp_battle_draw_status_row(_battle, "enemy", _p.label_x, _p.y + _p.h * 8 - 27);
}

/// The enemy's telegraph line, in a window at the top of the field instead of text laid over the picture.
function pp_battle_draw_telegraph_b(_text) {
    var _tiles = clamp(string_length(_text) + 2, 3, 32);
    var _x = (PP_FRAME_W - _tiles * 8) div 2;
    pp_battle_window_b(_x, 8, _tiles, 3);
    pp_font_draw(pp_text_fit(_text, _tiles - 2), _x + 8, 12, 1);
}

/// A filled rectangle in a battle role: the swatch atlas on screen B, the text/ink role otherwise.
function pp_battle_ret_rect(_key, _x, _y, _w, _h) {
    if (pp_battle_swatch(_key, _x, _y, _w, _h)) return;
    draw_set_colour(pp_role_colour(_key == "white" ? "text" : (_key == "gold" ? "text" : "ink")));
    draw_rectangle(_x, _y, _x + _w - 1, _y + _h - 1, false);
}

/// A ring of 2x2 swatch dots (NES style, no draw_circle) of radius _rad around (_cx, _cy).
function pp_battle_ret_ring(_key, _cx, _cy, _rad) {
    var _n = max(12, round(_rad * 1.6));
    for (var k = 0; k < _n; k++) {
        var _a = k * 2 * pi / _n;
        pp_battle_ret_rect(_key, round(_cx + cos(_a) * _rad) - 1, round(_cy + sin(_a) * _rad) - 1, 2, 2);
    }
}

// ---------------------------------------------------------------------------------------------------------------
// The Master Bolt's conduit (Playtest batch 2026-12-13, Nayil: it must not feel like the knife).
//   Four pulses run along the conduit toward the gold node, each a little quicker than the last. Press confirm as a pulse
//   reaches the node: dead on is a PERFECT arc (4), near is a GOOD arc (3), any other press a GRAZE (1), and a pulse let
//   go past the node is a MISS (0). Four perfect arcs call the bolt down for the CRIT (the bonus, PP_CDT_CRIT_BONUS).
//   Numbers before the actor's multiplier: 4 pulses, 4 + 3 + 1 + 0 per pulse, 16 at most plain, 24 with the crit.
//   Cannot soft lock: a pulse that is not answered times out by itself, the rests are fixed, the whole command is under
//   250 steps. Existing cues only (zap, thunder_crack, crit_star, hit_light, miss). Percy's trident and the knife are not
//   touched. tests/test_conduit.py mirrors these functions and pins the text.
#macro PP_CDT_BEATS 4
#macro PP_CDT_LEAD [26, 22, 18, 16]
#macro PP_CDT_PERFECT 2
#macro PP_CDT_GOOD 5
#macro PP_CDT_LATE 9
#macro PP_CDT_REST 10
#macro PP_CDT_START_REST 14
#macro PP_CDT_HOLD 14
#macro PP_CDT_DMG_PERFECT 4
#macro PP_CDT_DMG_GOOD 3
#macro PP_CDT_DMG_GRAZE 1
#macro PP_CDT_CRIT_BONUS 20

/// The grade of a press _err steps after (positive) or before (negative) the pulse reaches the node.
function pp_cdt_grade(_err) {
    if (abs(_err) <= PP_CDT_PERFECT) return "perfect";
    if (abs(_err) <= PP_CDT_GOOD) return "good";
    return "graze";
}

/// The damage of a grade before the actor's multiplier.
function pp_cdt_base_damage(_grade) {
    switch (_grade) {
        case "perfect": return PP_CDT_DMG_PERFECT;
        case "good": return PP_CDT_DMG_GOOD;
        case "graze": return PP_CDT_DMG_GRAZE;
    }
    return 0;
}

/// Steps a pulse takes to reach the node, by pulse number (0 to 3).
function pp_cdt_lead(_beat) {
    var _l = PP_CDT_LEAD;
    return _l[clamp(_beat, 0, array_length(_l) - 1)];
}

/// The crit: every pulse answered dead on.
function pp_cdt_is_crit(_grades) {
    if (array_length(_grades) < PP_CDT_BEATS) return false;
    for (var i = 0; i < array_length(_grades); i++) if (_grades[i] != "perfect") return false;
    return true;
}

function pp_conduit_begin(_battle) {
    _battle.cdt = { st: "rest", beat: 0, steps: 0, grades: [], total: 0, flash: 0, flash_x: 0, hold: 0, dead: false };
    return _battle.cdt;
}

/// One pulse is answered (a press, or its time ran out): damage, the cue and the small freeze for a perfect arc.
function pp_conduit_answer(_battle, _grade) {
    var _c = _battle.cdt;
    array_push(_c.grades, _grade);
    var _d = pp_cdt_base_damage(_grade);
    if (_d > 0) {
        if (_c.beat == 0) pp_battle_strike_begin(_battle);
        var _dmg = pp_weapon_hit(_d, _battle.actor.power_multiplier);
        _c.total += _dmg;
        pp_audio_play("zap");
        pp_battle_hurt_enemy(_battle, _dmg);
        if (_grade == "perfect") _battle.freeze = max(_battle.freeze, 2);
        _c.flash = 8;
    } else {
        pp_audio_play("miss");
    }
    if (_battle.enemy_hp <= 0) _c.dead = true;
    _c.beat += 1;
    _c.steps = 0;
    _c.st = "rest";
}

function pp_conduit_step(_battle) {
    var _c = _battle.cdt;
    if (_c.flash > 0) _c.flash -= 1;
    if (_c.st == "hold") {
        _c.hold -= 1;
        if (_c.hold <= 0) {
            var _total = _c.total;
            _battle.cdt = undefined;
            pp_battle_say(_battle, pp_battle_fight_lines(_battle, _total), "enemy_turn");
        }
        return;
    }
    _c.steps += 1;
    if (_c.st == "rest") {
        var _rest = (_c.beat == 0) ? PP_CDT_START_REST : PP_CDT_REST;
        if (_c.dead || _c.beat >= PP_CDT_BEATS) {
            if (!_c.dead && pp_cdt_is_crit(_c.grades)) {
                // Four perfect arcs: the bolt itself comes down. The same crit helper every weapon uses.
                _battle.crit_pending = true;
                var _b = pp_weapon_hit(PP_CDT_CRIT_BONUS, _battle.actor.power_multiplier);
                _c.total += _b;
                pp_audio_play("thunder_crack");
                pp_battle_hurt_enemy(_battle, _b);
                _c.flash = 14;
            }
            _c.st = "hold";
            _c.hold = PP_CDT_HOLD;
            return;
        }
        if (_c.steps >= _rest) {
            _c.st = "run";
            _c.steps = 0;
        }
        return;
    }
    // run: a pulse travels to the node
    var _lead = pp_cdt_lead(_c.beat);
    if (pp_pressed("confirm")) {
        pp_conduit_answer(_battle, pp_cdt_grade(_c.steps - _lead));
    } else if (_c.steps > _lead + PP_CDT_LATE) {
        pp_conduit_answer(_battle, "miss");
    }
}

/// The conduit's picture: the pulse track and node in the timing window, the beat marks, and the bolt from the top of
/// the screen onto the enemy on every arc.
function pp_conduit_draw(_battle) {
    var _c = _battle.cdt;
    var _lb = pp_battle_layout_b();
    var _slot = is_undefined(_lb) ? pp_battle_enemy_slot() : pp_battle_enemy_rect_b(_lb);
    var _bx = 48;
    var _by = 120;
    var _bw = 160;
    if (!is_undefined(_lb)) {
        var _w = _lb.timing;
        pp_battle_window_b(_w.x, _w.y, _w.w, _w.h);
        pp_battle_bar_b(_w.bar_x, _w.bar_y, _w.bar_w, _w.bar_h, 0, "hp", "hp_hi");
        _bx = _w.bar_x;
        _by = _w.bar_y;
        _bw = _w.bar_w;
    } else {
        pp_battle_ret_rect("ink", _bx, _by, _bw, 6);
    }
    var _node = _bx + _bw div 2;
    pp_battle_ret_rect("gold", _node - 3, _by + 1, 6, 5);
    if (_c.st == "run") {
        var _lead = pp_cdt_lead(_c.beat);
        var _speed = (_bw / 2) / _lead;
        var _px = _node + floor((_c.steps - _lead) * _speed);
        pp_battle_ret_rect("white", clamp(_px, _bx, _bx + _bw - 3) - 1, _by - 3, 3, 13);
    }
    var _marks = "";
    for (var i = 0; i < PP_CDT_BEATS; i++) {
        var _m = "-";
        if (i < array_length(_c.grades)) {
            var _g = _c.grades[i];
            _m = (_g == "perfect") ? "!" : ((_g == "good") ? "o" : ((_g == "graze") ? "." : "x"));
        }
        _marks += _m + ((i < PP_CDT_BEATS - 1) ? " " : "");
    }
    // PHASE H: the timing window's inner row is 19 columns (window x 40, 22 tiles wide, an 8 pixel border each side, from the bar at 56:
    // 152 pixels). The text takes 11 columns, the four marks 7 and sit flush right, so nothing crosses the border.
    var _text = (_c.st == "hold") ? (pp_cdt_is_crit(_c.grades) ? "BOLT FALLS" : "ARCS") : "Z ON GOLD";
    // per pulse feedback: the word of the last grade shows in the window until the next pulse runs
    if (_c.st != "hold" && _c.st != "run" && array_length(_c.grades) > 0) _text = pp_cdt_grade_word(_c.grades[array_length(_c.grades) - 1]) + "!";
    pp_font_draw(pp_text_fit(_text, 11), _bx, _by + 11, 1);
    pp_font_draw(_marks, _bx + 152 - string_length(_marks) * 8, _by + 11, 1);

    if (is_undefined(_slot)) return;
    var _cx = _slot.x + _slot.w div 2;
    var _cy = _slot.y + _slot.h div 2;
    if (_c.flash > 0) {
        // a jagged bolt from the top of the screen onto the enemy: three short gold bars that step sideways
        pp_battle_ret_rect("gold", _cx - 1, 0, 3, _cy div 3);
        pp_battle_ret_rect("white", _cx - 3, _cy div 3, 3, _cy div 3);
        pp_battle_ret_rect("gold", _cx - 1, (_cy div 3) * 2, 3, _cy - (_cy div 3) * 2);
        var _wrow = pp_battle_weapon_row(_battle);
        var _spr = (!is_undefined(_wrow) and variable_struct_exists(_wrow, "sprite")) ? string(_wrow.sprite) : "";
        if (_spr != "" and pp_art_has(_spr)) pp_art_draw(_spr, 1 + (_c.flash mod 3), _cx - 8, _cy - 8, PP_UNTINTED, 1);
    }
}

// ---------------------------------------------------------------------------------------------------------------
// The trident's thrust (Trident card 2026-12-13, Nayil: it must not feel like the knife's bar).
//   1. Press and HOLD the confirm key (Z, space, enter or the pad's face button): Percy draws the trident back and the
//      charge meter builds, 0 to 100 in PP_THR_FULL_STEPS steps.
//   2. LET GO inside the gold window (PP_THR_WIN_LO to PP_THR_WIN_HI) for the full thrust. Too early is a weak prod
//      (the grade names it), too late is an overdrawn slip; holding to 100 lets go by itself.
//   3. Press confirm again as the prongs land (the TWIST window, PP_THR_TWIST_SPAN steps either side of the impact)
//      and a full thrust twists for the CRIT (PP_THR_CRIT_MULT times). A twist on any other grade does nothing.
// It cannot soft lock: with no press at all the wait ends by itself (PP_THR_WAIT_TIMEOUT) as a fumbled tap, a hold
// ends at full charge, and the stab and the result hold are fixed lengths. All the numbers are the pure functions
// below; tests/test_trident_thrust.py mirrors them and pins the GML text. The sounds are the shipped cues
// (tidal_whoosh, trident_thrust, splash, crit_star, hit_light); nothing new is generated.
#macro PP_THR_FULL_STEPS 75
#macro PP_THR_WIN_LO 60
#macro PP_THR_WIN_HI 85
#macro PP_THR_WAIT_TIMEOUT 240
#macro PP_THR_TRAVEL 12
#macro PP_THR_TWIST_SPAN 3
// PLAYTEST 2026-12-13 (round 2): the twist window opens PP_THR_TWIST_LEAD steps before the impact, because players press early, not late.
// 7 steps (116 ms) was too tight to ever see the crit; 12 steps (200 ms) is generous and still earned.
#macro PP_THR_TWIST_LEAD 8
#macro PP_THR_HOLD 16
#macro PP_THR_CRIT_MULT 1.5
#macro PP_THR_FULL_DAMAGE 12

/// The charge (0 to 100) after _steps steps of holding.
function pp_thr_charge(_steps) {
    return min(100, max(0, _steps) * 100 / PP_THR_FULL_STEPS);
}

/// The grade of a release at _charge: "tap" (under 8, a fumble), "weak" (under 25), "part" (under the window), "full"
/// (in the gold window, edges included) or "over" (past it, an overdrawn slip).
function pp_thr_grade(_charge) {
    if (_charge < 8) return "tap";
    if (_charge < 25) return "weak";
    if (_charge < PP_THR_WIN_LO) return "part";
    if (_charge <= PP_THR_WIN_HI) return "full";
    return "over";
}

/// The base damage of a grade before the actor's multiplier and the corruption cap: tap 1, weak 2, part 2 to 9 climbing
/// with the charge, full 12, over 4.
function pp_thr_base_damage(_charge) {
    switch (pp_thr_grade(_charge)) {
        case "tap": return 1;
        case "weak": return 2;
        case "part": return 2 + round((_charge - 25) / (PP_THR_WIN_LO - 25) * 7);
        case "full": return PP_THR_FULL_DAMAGE;
        case "over": return 4;
    }
    return 1;
}

/// True when a press _rel steps after the release lands inside the twist window around the impact step.
function pp_thr_twist_in_window(_rel) {
    return _rel >= PP_THR_TRAVEL - PP_THR_TWIST_LEAD && _rel <= PP_THR_TRAVEL + PP_THR_TWIST_SPAN;
}

/// The hit before the actor's multiplier: a twisted full thrust is the crit (PP_THR_CRIT_MULT times 12, which is 18),
/// every other case is the grade's base damage.
function pp_thr_hit_damage(_charge, _twisted) {
    var _d = pp_thr_base_damage(_charge);
    if (_twisted && pp_thr_grade(_charge) == "full") return round(_d * PP_THR_CRIT_MULT);
    return _d;
}

/// The box line for a grade that was not a clean full thrust, "" for full.
function pp_thr_grade_line(_grade) {
    switch (_grade) {
        case "tap": return "* A fumble. The prongs barely touch.";
        case "weak": return "* Too soon. A limp prod.";
        case "part": return "* Not a full draw. It glances.";
        case "over": return "* Held too long. The thrust slips.";
    }
    return "";
}

/// Open the thrust: it waits for a fresh press, so the press that chose FIGHT can never count as the draw.
function pp_thrust_begin(_battle) {
    _battle.thr = { st: "wait", steps: 0, charge: 0, rel: 0, twisted: false, grade: "", dmg: 0, hold: 0 };
    return _battle.thr;
}

/// Let go: the grade is fixed from the charge and the stab begins.
function pp_thrust_release(_battle) {
    var _t = _battle.thr;
    _t.grade = pp_thr_grade(_t.charge);
    _t.st = "stab";
    _t.rel = 0;
    pp_audio_play("trident_thrust");
}

/// The prongs land: damage with the actor's multiplier and the corruption cap, the crit flag, the hit pause (a freeze
/// frame, longer for a full thrust and longest for the twisted crit) and a shake.
function pp_thrust_land(_battle) {
    var _t = _battle.thr;
    var _crit = _t.twisted && _t.grade == "full";
    var _dmg = pp_weapon_hit(pp_thr_hit_damage(_t.charge, _t.twisted), _battle.actor.power_multiplier);
    _t.dmg = _dmg;
    pp_battle_strike_begin(_battle);
    _battle.crit_pending = _crit;
    pp_battle_hurt_enemy(_battle, _dmg);
    _battle.freeze = max(_battle.freeze, _crit ? PP_CRIT_FREEZE : ((_t.grade == "full") ? 7 : 3));
    _battle.shake = max(_battle.shake, _crit ? 26 : ((_t.grade == "full") ? 14 : 4));
    _t.st = "hold";
    _t.hold = PP_THR_HOLD;
}

/// One step of the thrust (the resolve phase while a trident FIGHT runs).
function pp_thrust_step(_battle) {
    var _t = _battle.thr;
    if (_t.st == "wait") {
        _t.steps += 1;
        if (pp_pressed("confirm")) {
            _t.st = "draw";
            _t.steps = 0;
            pp_audio_play("tidal_whoosh");
        } else if (_t.steps >= PP_THR_WAIT_TIMEOUT) {
            _t.charge = 0;
            pp_thrust_release(_battle);
        }
        return;
    }
    if (_t.st == "draw") {
        _t.steps += 1;
        _t.charge = pp_thr_charge(_t.steps);
        if (pp_released("confirm") || !pp_action("confirm") || _t.charge >= 100) pp_thrust_release(_battle);
        return;
    }
    if (_t.st == "stab") {
        _t.rel += 1;
        if (!_t.twisted && pp_pressed("confirm") && pp_thr_twist_in_window(_t.rel)) {
            _t.twisted = true;
            pp_audio_play("splash");
        }
        if (_t.rel >= PP_THR_TRAVEL + PP_THR_TWIST_SPAN) pp_thrust_land(_battle);
        return;
    }
    if (_t.st == "hold") {
        _t.hold -= 1;
        if (_t.hold <= 0) {
            var _dmg = _t.dmg;
            var _line = pp_thr_grade_line(_t.grade);
            _battle.thr = undefined;
            var _lines = pp_battle_fight_lines(_battle, _dmg);
            if (_line != "") array_insert(_lines, 1, _line);
            pp_battle_say(_battle, _lines, "enemy_turn");
        }
    }
}

/// The frame of spr_pp_trident_thrust for the thrust's state: 0 waiting, 1 to 3 as the draw climbs (under a third, under
/// two thirds, then the full coil), 4 in flight, 5 the impact, 6 to 8 rolling on a twist.
function pp_thr_frame(_t) {
    if (_t.st == "draw") return (_t.charge < 34) ? 1 : ((_t.charge < 67) ? 2 : 3);
    if (_t.st == "stab") return 4;
    if (_t.st == "hold") return _t.twisted ? 6 + ((_t.hold div 2) mod 3) : 5;
    return 0;
}

/// How far the enemy is knocked back along x while the thrust's hold runs: a push that eases off (6 pixels for a full
/// thrust, 9 for the twist, 2 for any other grade) with a two pixel shake over the first 10 steps.
function pp_thr_enemy_dx(_t) {
    if (!is_struct(_t) or _t.st != "hold") return 0;
    var _age = PP_THR_HOLD - _t.hold;
    var _push = (_t.grade == "full") ? (_t.twisted ? 9 : 6) : 2;
    return max(0, _push - (_age div 2) * 2) + ((_age < 10) ? ((((_age div 2) mod 2) == 0) ? 2 : -2) : 0);
}

/// The thrust's picture: the charge window over the enemy, the trident drawn back, sliding in, spinning on a twist.
/// Only swatch colours and the weapon sheet (frame 0 icon, 1 to 3 the strike).
function pp_thrust_draw(_battle) {
    var _t = _battle.thr;
    var _lb = pp_battle_layout_b();
    var _slot = is_undefined(_lb) ? pp_battle_enemy_slot() : pp_battle_enemy_rect_b(_lb);
    var _bx = 48;
    var _by = 120;
    var _bw = 160;
    if (!is_undefined(_lb)) {
        var _w = _lb.timing;
        pp_battle_window_b(_w.x, _w.y, _w.w, _w.h);
        pp_battle_bar_b(_w.bar_x, _w.bar_y, _w.bar_w, _w.bar_h, 0, "hp", "hp_hi");
        _bx = _w.bar_x;
        _by = _w.bar_y;
        _bw = _w.bar_w;
    } else {
        pp_battle_ret_rect("ink", _bx, _by, _bw, 6);
    }
    var _gx = _bx + floor(_bw * PP_THR_WIN_LO / 100);
    var _gw = max(2, floor(_bw * (PP_THR_WIN_HI - PP_THR_WIN_LO) / 100));
    pp_battle_ret_rect("gold", _gx, _by + 1, _gw, 5);
    if (_t.st == "draw" || _t.st == "stab" || _t.st == "hold") {
        pp_battle_ret_rect("white", _bx + floor(_bw * _t.charge / 100) - 1, _by - 3, 3, 13);
    }
    var _text = "HOLD Z TO DRAW BACK";
    if (_t.st == "draw") _text = "LET GO IN THE GOLD";
    if (_t.st == "stab") _text = pp_thr_twist_in_window(_t.rel) ? "Z NOW TO TWIST!" : "Z AT IMPACT: TWIST";
    if (_t.st == "hold") _text = _t.twisted ? "TWIST" : string_upper(_t.grade);
    pp_font_draw(pp_text_fit(_text, 19), _bx, _by + 11, 1);

    if (is_undefined(_slot)) return;
    // PHASE H 2026-12-13: the thrust has its own nine frame sheet (ready, three draw frames, thrust, impact, three twist
    // frames). It used to draw frame 0 of the weapon sheet, the upright inventory icon, all the way in: a still picture.
    var _spr = "spr_pp_trident_thrust";
    if (!pp_art_has(_spr)) {
        var _wrow = pp_battle_weapon_row(_battle);
        _spr = (!is_undefined(_wrow) and variable_struct_exists(_wrow, "sprite")) ? string(_wrow.sprite) : "";
    }
    if (_spr == "" or !pp_art_has(_spr)) return;
    var _cx = _slot.x + _slot.w div 2;
    var _cy = _slot.y + _slot.h div 2;
    var _home = _slot.x - 34;
    var _x = _home;
    var _frame = 0;
    if (_t.st == "draw") {
        _x = _home - floor(_t.charge * 0.22);
        if (_t.charge >= PP_THR_WIN_LO && _t.charge <= PP_THR_WIN_HI) _x += ((_t.steps div 2) mod 2 == 0) ? 1 : -1;   // the shaft trembles in the window
    } else if (_t.st == "stab" || _t.st == "hold") {
        var _back = _home - floor(_t.charge * 0.22);
        var _p = clamp(_t.st == "hold" ? 1 : _t.rel / PP_THR_TRAVEL, 0, 1);
        _x = floor(_back + (_cx - 10 - _back) * _p * _p);
    }
    _frame = pp_thr_frame(_t);
    if (_spr != "spr_pp_trident_thrust") _frame = (_t.st == "hold" and _t.twisted) ? 1 + ((_t.hold div 2) mod 3) : ((_t.st == "hold") ? 1 : 0);
    pp_art_draw(_spr, _frame, _x - 8, _cy - 8, PP_UNTINTED, 1);
}

/// The reticle command (gun, shrinking ring): over the enemy a gold centre ring with crosshair ticks and a white outer
/// ring that shrinks onto it (the ring turns gold inside the perfect zone). The target drifts a little each shot. The
/// timing window holds a closeness meter (gold at the centre), the shot count, the per shot list (number, ! = CRIT,
/// x = miss) and, until the first shot of the session, a one line how-to. Only swatch colours and the weapon sheet.
function pp_battle_draw_reticle(_battle) {
    var _r = _battle.ret;
    var _lb = pp_battle_layout_b();
    var _slot = is_undefined(_lb) ? pp_battle_enemy_slot() : pp_battle_enemy_rect_b(_lb);
    var _bx = 48;
    var _by = 120;
    var _bw = 160;
    if (!is_undefined(_lb)) {
        var _t = _lb.timing;
        pp_battle_window_b(_t.x, _t.y, _t.w, _t.h);
        pp_battle_bar_b(_t.bar_x, _t.bar_y, _t.bar_w, _t.bar_h, 0, "hp", "hp_hi");
        _bx = _t.bar_x;
        _by = _t.bar_y;
        _bw = _t.bar_w;
    } else {
        pp_battle_ret_rect("ink", _bx, _by, _bw, 6);
    }
    var _centre = _bx + _bw div 2;
    pp_battle_ret_rect("gold", _centre - 6, _by + 1, 12, 5);
    var _span = max(1, _r.r0 - PP_RET_CENTER_R);
    var _frac = clamp((_r.pos - PP_RET_CENTER_R) / _span, 0, 1);
    var _mx = _centre + floor((_bw div 2) * _frac);
    pp_battle_ret_rect("white", _mx - 1, _by - 3, 3, 13);
    var _text = string(min(_r.shot + 1, _r.shots)) + "/" + string(_r.shots) + " Z FIRE";
    var _list = "";
    for (var i = 0; i < array_length(_r.results); i++) _list += " " + (_r.results[i].miss ? "x" : string(_r.results[i].dmg) + (_r.results[i].crit ? "!" : ""));
    if (!global.pp_ret_howto_seen) _text = "Z ON THE GOLD RING";
    pp_font_draw(pp_text_fit(_text, 19), _bx, _by + 11, 1);
    if (_list != "") pp_font_draw(_list, _bx + 152 - string_length(_list) * 8, _by + 11, 1);

    if (is_undefined(_slot)) return;
    var _idx = min(_r.shot, _r.shots - 1);
    var _dx = (_r.hold > 0) ? _r.hx : pp_battle_reticle_pick(PP_RET_DRIFT_X, _idx);
    var _dy = (_r.hold > 0) ? _r.hy : pp_battle_reticle_pick(PP_RET_DRIFT_Y, _idx);
    var _cx = _slot.x + _slot.w div 2 + _dx;
    var _cy = _slot.y + _slot.h div 2 + _dy;
    if (_r.hold <= 0) {
        var _perfect = (_r.pos >= PP_RET_CENTER_R - PP_RET_PERFECT / 2 and _r.pos <= PP_RET_CENTER_R + PP_RET_PERFECT);
        pp_battle_ret_ring("gold", _cx, _cy, PP_RET_CENTER_R);
        pp_battle_ret_ring(_perfect ? "gold" : "white", _cx, _cy, _r.pos);
        var _key = "white";
        pp_battle_ret_rect(_key, _cx - 11, _cy, 4, 1);
        pp_battle_ret_rect(_key, _cx + 8, _cy, 4, 1);
        pp_battle_ret_rect(_key, _cx, _cy - 11, 1, 4);
        pp_battle_ret_rect(_key, _cx, _cy + 8, 1, 4);
        pp_battle_ret_rect("gold", _cx, _cy, 1, 1);
    }
    var _wrow = pp_battle_weapon_row(_battle);
    var _fx_sprite = (!is_undefined(_wrow) and variable_struct_exists(_wrow, "sprite")) ? string(_wrow.sprite) : "";
    if (_r.flash > 0 and _fx_sprite != "" and pp_art_has(_fx_sprite)) {
        pp_art_draw(_fx_sprite, 1, _cx - 8, _cy - 8, PP_UNTINTED, 1);
    }
}

/// The crit sparkle: six plus shaped glints that spread out from the enemy's centre and wink, gold then white.
function pp_battle_draw_crit_fx(_battle, _slot) {
    if (_battle.crit_fx <= 0 || is_undefined(_slot)) return;
    var _age = 50 - _battle.crit_fx;
    var _cx = _slot.x + _slot.w div 2;
    var _cy = _slot.y + _slot.h div 2;
    var _rad = 6 + min(_age, 24);
    for (var k = 0; k < 6; k++) {
        var _a = (k * 60 + _age * 6) * pi / 180;
        var _x = round(_cx + cos(_a) * _rad * 1.3);
        var _y = round(_cy + sin(_a) * _rad * 0.9);
        if (((_age div 3) + k) mod 3 == 2) continue;
        var _key = (k mod 2 == 0) ? "gold" : "white";
        pp_battle_ret_rect(_key, _x - 1, _y, 3, 1);
        pp_battle_ret_rect(_key, _x, _y - 1, 1, 3);
    }
}

/// The FIGHT timing bar in a window at the top of the field: track, gold sweet spot, white marker, the Z hint.
function pp_battle_draw_timing_b(_battle, _lb) {
    var _t = _lb.timing;
    pp_battle_window_b(_t.x, _t.y, _t.w, _t.h);
    pp_battle_bar_b(_t.bar_x, _t.bar_y, _t.bar_w, _t.bar_h, 0, "hp", "hp_hi");
    // The gold sweet spot is as wide as the weapon's crit band in pixels: 6 for the knife (94 and up), 3 for the trident (97 and up).
    var _gw = clamp(100 - pp_battle_bar_crit_power(_battle), 2, 12);
    pp_battle_swatch("gold", _t.bar_x + _t.bar_w div 2 - _gw div 2, _t.bar_y + 1, _gw, _t.bar_h - 2);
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
