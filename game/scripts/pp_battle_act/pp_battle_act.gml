/// pp_battle_act (team G2A, 2026-12-17): the ACT command's data door.
///
/// The command the player used to know as TALK is ACT now (pp_battle_commands holds the label). This module owns
/// everything behind that label that is not the panel's drawing or stepping (pp_battle_text): reading one enemy's
/// act file under the shared ACT DATA CONTRACT, filtering its acts to the party member who is acting, formatting
/// each act's text the way its kind asks, and converting the old talk options for an enemy with no act file yet, so
/// a fight with no act file plays exactly as it did before, on the 100 point mercy meter.
///
/// Act files live beside the encounters file: data/encounters/all.json's folder, then act/<enemy_id>.json. At run
/// time that is encounters/act/<enemy_id>.json through pp_data_json, the same door every other data file uses.
/// One sample file ships with this module (deck_hound) to prove the shape; the rest of the content is another
/// team's. The last menu entry, "Type...", calls the free type entry point scr_act_freetype_open(enemy_id, actor)
/// when the build carries that script, and is hidden when it does not: an entry that opens nothing is a lie the
/// menu must not tell (spec 07 rule 1).

/// The mercy meter's one maximum. Every enemy, every encounter: 100. The HUD, both enemy plates, the talk apply
/// and the live answer all read this number or clamp to it; nothing derives a mercy maximum from trust, will or
/// an encounter row any more.
function pp_act_mercy_max() { return 100; }

/// Scale one mercy grant from an old maximum onto the 100 point meter: new = round(old / old_max * 100), clamped
/// to the meter. This is the only scaling arithmetic in the battle system; MERCY-SCALE.md records every old value
/// it is applied to.
function pp_act_scale(_value, _old_max) {
    var _max = (_old_max > 0) ? _old_max : pp_act_mercy_max();
    return clamp(round(_value / _max * 100), -100, 100);
}

/// The old mercy maximum the current encounter's grants were written against, for the load time conversion.
/// The encounter's own mercy_to_spare names it where a talk block exists (60 on every shipped row); an encounter
/// with a talk_mercy table already wrote grants against the 100 clamp pp_talk_apply always applied, so its old
/// maximum is 100 and its grants scale unchanged; anything else falls to the old display maximum, trust_to_spare
/// talks at 20 points each, floored at 20, which is what both enemy plates used to draw as the meter's top.
function pp_act_old_max(_battle) {
    if (is_struct(_battle) && variable_struct_exists(_battle, "encounter") && is_struct(_battle.encounter)) {
        var _enc = _battle.encounter;
        if (variable_struct_exists(_enc, "talk") && is_struct(_enc.talk)
            && variable_struct_exists(_enc.talk, "mercy_to_spare") && _enc.talk.mercy_to_spare > 0) {
            return _enc.talk.mercy_to_spare;
        }
        if (variable_struct_exists(_enc, "talk_mercy") && is_struct(_enc.talk_mercy)) return 100;
    }
    if (is_struct(_battle) && variable_struct_exists(_battle, "enemy") && is_struct(_battle.enemy)
        && variable_struct_exists(_battle.enemy, "trust_to_spare")) {
        return max(20, _battle.enemy.trust_to_spare * 20);
    }
    return 60;
}

/// The id of the party member acting right now, lower case, or "" when the fight state carries none. The act
/// filter compares this against each act's actor field ("any" always passes), so an unnamed actor still gets the
/// acts written for anybody.
function pp_act_actor_id(_battle) {
    if (!is_struct(_battle) || !variable_struct_exists(_battle, "actor") || !is_struct(_battle.actor)) return "";
    var _a = _battle.actor;
    if (variable_struct_exists(_a, "id") && string(_a.id) != "") return string_lower(string(_a.id));
    if (variable_struct_exists(_a, "name")) return string_lower(string_trim(string(_a.name)));
    return "";
}

/// Every act file read so far, parsed once. The table lives under a name no function in the project carries, for
/// the reason pp_talk_bake's own comment records: a script function is itself a global, and a cache named after
/// one reads as loaded before its first call.
function pp_act_table() {
    if (variable_global_exists("pp_act_table_cache") && is_struct(global.pp_act_table_cache)) return global.pp_act_table_cache;
    global.pp_act_table_cache = {};
    return global.pp_act_table_cache;
}

/// One enemy's act file under the contract, or undefined when there is none, it will not parse, or the file names
/// a different enemy. Undefined is the fallback's door: the caller converts the old talk options instead, so no
/// fight breaks for want of a file another team has not written yet.
function pp_act_data(_enemy_id) {
    var _id = string(_enemy_id);
    if (_id == "") return undefined;
    var _table = pp_act_table();
    if (variable_struct_exists(_table, _id)) return _table[$ _id];
    var _doc = pp_data_json("encounters/act/" + _id + ".json");
    var _out = undefined;
    if (is_struct(_doc) && variable_struct_exists(_doc, "acts") && is_array(_doc.acts) && array_length(_doc.acts) > 0
        && (!variable_struct_exists(_doc, "enemy_id") || string(_doc.enemy_id) == _id)) {
        _out = _doc;
    }
    _table[$ _id] = _out;
    return _out;
}

/// True when this build carries the free type entry point (team G3's scr_act_freetype_open). Checked at run time
/// and asked fresh at every panel build, so a build without the script simply never grows the "Type..." entry.
function pp_act_freetype_available() {
    var _idx = asset_get_index("scr_act_freetype_open");
    return (_idx >= 0 && script_exists(_idx));
}

/// Call the free type entry point scr_act_freetype_open(enemy_id, actor). Returns false, and does nothing, when
/// the build does not carry it: the entry that would call this is hidden in that build, so a false here means a
/// caller reached past the panel, never a dead press the player saw. The asset is resolved by name at run time,
/// so this module compiles in a build that has not merged the entry point yet.
function pp_act_freetype_open_call(_enemy_id, _actor) {
    if (!pp_act_freetype_available()) return false;
    script_execute(asset_get_index("scr_act_freetype_open"), string(_enemy_id), string(_actor));
    return true;
}

/// One act's player text in its kind's shape: an action is narration wrapped in asterisks, a talk is a spoken
/// line in quotes. Marks already on the text are stripped first, so a file that wrote either shape still lands
/// in the one shape its kind asks for, exactly once.
function pp_act_format_text(_act) {
    var _text = "";
    if (is_struct(_act) && variable_struct_exists(_act, "player_text")) _text = string_trim(string(_act.player_text));
    if (string_length(_text) >= 2 && string_copy(_text, 1, 1) == "*" && string_char_at(_text, string_length(_text)) == "*") {
        _text = string_trim(string_delete(string_delete(_text, string_length(_text), 1), 1, 1));
    }
    if (string_length(_text) >= 2 && string_char_at(_text, 1) == "\"" && string_char_at(_text, string_length(_text)) == "\"") {
        _text = string_trim(string_delete(string_delete(_text, string_length(_text), 1), 1, 1));
    }
    var _kind = "talk";
    if (is_struct(_act) && variable_struct_exists(_act, "kind")) _kind = string_lower(string(_act.kind));
    if (_kind == "action") return "*" + _text + "*";
    return "\"" + _text + "\"";
}

/// The board an act pick plays: its formatted text first, then the enemy's reply lines, each wrapped to the
/// talk board's 28 columns and capped at the board's four rows. A reply line that arrives costumed keeps its
/// costume; the game adds none of its own here.
function pp_act_lines(_act) {
    var _out = [];
    var _first = pp_talk_wrap(pp_act_format_text(_act), 28);
    for (var i = 0; i < array_length(_first); i++) array_push(_out, _first[i]);
    if (is_struct(_act) && variable_struct_exists(_act, "enemy_reply") && is_array(_act.enemy_reply)) {
        for (var r = 0; r < array_length(_act.enemy_reply); r++) {
            var _rows = pp_talk_wrap(string(_act.enemy_reply[r]), 28);
            for (var w = 0; w < array_length(_rows); w++) array_push(_out, _rows[w]);
        }
    }
    while (array_length(_out) > pp_talk_lines_max()) array_delete(_out, array_length(_out) - 1, 1);
    return _out;
}

/// The "Type..." entry, or undefined when the build has no free type script. It is always the panel's last entry,
/// under the rule the old fifth entry drew, and it carries no delta of its own because the typed line's answer
/// decides both mercy and reply, in the module that owns that entry point.
function pp_act_freetype_entry() {
    if (!pp_act_freetype_available()) return undefined;
    return {
        label: "Type...",
        source: "",
        baked: false,
        effect: "freetype",
        mood: "guarded",
        delta: 0,
        lines: [],
        hint: "",
        is_act: true,
        is_act_file: false,
        freetype: true,
        act_index: -1,
        act_id: ""
    };
}

/// The option list the ACT panel draws, in the record shape pp_talk_step and pp_talk_draw_options already read.
/// With an act file: every act whose actor field is the member acting or "any", in file order, delta the act's
/// own mercy points on the 100 meter, effect named by the sign of that delta so the verdict words still follow.
/// Without a file: the old talk options (pp_talk_options) converted at load time, each delta scaled from the
/// encounter's old maximum onto 100 by pp_act_scale, the old live entry dropped in favour of "Type...". The
/// converted records keep their old effect and their authored index, so the enemy row's act_responses and the
/// talk_mercy boosts of pp_talk_apply keep landing on the same options they always did. File acts set
/// is_act_file, which exempts them from those boosts: their mercy is the file's own number, already on the
/// 100 meter by the contract.
function pp_act_options(_battle) {
    var _out = [];
    var _enemy_id = pp_talk_enemy_id(_battle);
    var _doc = pp_act_data(_enemy_id);
    if (!is_undefined(_doc)) {
        var _actor = pp_act_actor_id(_battle);
        var _acts = _doc.acts;
        for (var i = 0; i < array_length(_acts); i++) {
            var _act = _acts[i];
            if (!is_struct(_act)) continue;
            var _who = "any";
            if (variable_struct_exists(_act, "actor")) _who = string_lower(string(_act.actor));
            if (_who != "any" && _who != _actor) continue;
            var _mercy = 0;
            if (variable_struct_exists(_act, "mercy")) _mercy = clamp(round(_act.mercy), -100, 100);
            var _label = "";
            if (variable_struct_exists(_act, "label") && string(_act.label) != "") _label = string(_act.label);
            else _label = pp_talk_option_label(pp_act_format_text(_act));
            var _effect = "none";
            if (_mercy > 0) _effect = "soften";
            else if (_mercy < 0) _effect = "setback";
            var _id = "";
            if (variable_struct_exists(_act, "id")) _id = string(_act.id);
            array_push(_out, {
                label: pp_talk_cut(_label, 28),
                source: "",
                baked: false,
                effect: _effect,
                mood: "guarded",
                delta: _mercy,
                lines: pp_act_lines(_act),
                hint: "",
                is_act: true,
                is_act_file: true,
                freetype: false,
                act_index: -1,
                act_id: _id
            });
        }
    } else {
        var _old_max = pp_act_old_max(_battle);
        var _old = pp_talk_options(_battle);
        for (var k = 0; k < array_length(_old); k++) {
            var _record = _old[k];
            if (variable_struct_exists(_record, "live") && _record.live == true) continue;
            _record.delta = pp_act_scale(_record.delta, _old_max);
            _record.is_act = true;
            _record.is_act_file = false;
            _record.freetype = false;
            _record.act_index = k;
            _record.act_id = "";
            array_push(_out, _record);
        }
    }
    var _type_entry = pp_act_freetype_entry();
    if (!is_undefined(_type_entry)) array_push(_out, _type_entry);
    return _out;
}
