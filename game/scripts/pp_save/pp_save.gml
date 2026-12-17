/// pp_save: one save slot (spec 11). The game writes a versioned JSON document into a 64 KB buffer and hands it to the
/// asynchronous buffer functions, so no step ever waits on the disk, and it reads it back the same way and validates
/// every field before a single value is applied. The route ledger (spec 10) is saved as its four counters, its named
/// flags and the last fight's exit rows; the route name and the fight verdict are never stored, they are derived on read
/// by pp_ledger_route and pp_ledger_verdict_of.
/// Provenance: knowledge\PROVENANCE.md, entry "save, load and resume". Sources are specs\11, 10 and 01 plus the manual
/// pages named below, all read on 2026-10-20. Nothing was studied for this module.
///
/// Manual pages read for this module, 2026-10-20 (daily branch):
/// - Async Events/Save_Load: buffer_save_async and buffer_load_async end in this event, which holds the built in
///   async_load map with "id" (the value the function returned) and "status" (true when the transfer worked). The
///   documented poll is ds_map_find_value(async_load, "id") against the stored id, then "status".
/// - buffer_save_async / buffer_load_async: (buffer, filename, offset, size); a relative filename lands in the save
///   area's "default" folder, and every other file function would need that folder in the path. This module therefore
///   never uses file_exists or file_copy on the slot: the async load's "status" is the only existence test, which is
///   also why the title asks once at boot instead of guessing at a path.
/// - buffer_create (size, type, alignment), buffer_write and buffer_read (buffer_string carries a terminator,
///   buffer_text does not), buffer_tell, buffer_seek, buffer_delete.
/// - json_stringify, json_parse (it throws on invalid text, so every parse sits in a try/catch),
///   date_current_datetime and date_datetime_string.
///
/// File layout: a 4 byte byte-count, then the JSON text as a null terminated string, then nothing. The count is what
/// lets a truncated or foreign file be refused instead of half parsed (spec 11 numbers: a larger save is a clear
/// error, never a silent truncation).
///
/// Two writers, one slot (spec 11 rule 4): the panel at a save point the player confirms, and the entry autosave,
/// once per map entry, after the fade in, never while a scene, a dialogue or a fight owns the screen. The autosave is
/// silent on screen and still prints one line to the log, because a save that leaves no trace cannot be told apart
/// from a save that never happened (the lesson of the slot probe, 2026-10-22).

/// The state of the slot. Every async step is a state, and pp_save_async_event is the only thing that moves it on.
///
/// The two buffer fields hold a buffer handle or undefined, never a number. That is not a style choice: in this
/// runtime a buffer handle is a reference, not a number (measured 2026-10-20: typeof is "ref" and is_real is false),
/// so the old -1 sentinel made every "is there a buffer" test compare a reference against a number, and the
/// is_real guard in pp_save_payload_text refused every valid buffer. undefined is the one value that means
/// "no buffer" and is safe to test with is_undefined.
function pp_save_init() {
    global.pp.save = {
        state: PPSaveState.idle,
        payload: undefined,
        spare: undefined,
        request: -1,
        purpose: "",
        source: "main",
        main_loaded: false,
        present: false,
        data: undefined,
        error: "",
        note: "",
        panel: 0,
        ticks: 0,
        // The entry autosave (spec 11 rule 4). autosave_map is the map a fresh entry armed and "" when nothing is
        // armed; silent marks a save the player did not ask for, so the panel stays off the screen.
        autosave_map: "",
        ending_save: "",
        // PHASE R: progress triggers waiting for a settled screen (coalesced into one write), and a cooldown so a refused write cannot storm.
        pending_trigger: "",
        pending_cooldown: 0,
        silent: false,
        // Three slots (2026-11-30). slot is the one the run plays on (CONTINUE and NEW GAME choose it, the pause point
        // and the autosave write to it); io_slot is the slot the transfer in flight belongs to. cache holds what the
        // title scan read from each file (a struct with state, data, error and note, or undefined before the scan),
        // slot_present says whether this session read slot N as a good save, which is what lets the next write rotate
        // it to a backup. scan is 0 when idle and the slot being read while the title scan runs.
        slot: 1,
        io_slot: 1,
        scan: 0,
        cache: array_create(PP_SAVE_SLOTS, undefined),
        slot_present: array_create(PP_SAVE_SLOTS, false),
        pending_doc: undefined
    };
    return global.pp.save;
}

/// The file of one slot. Slot 1 is the original file, so a save written before the slots existed is slot 1 untouched.
function pp_save_slot_file(_slot) {
    if (_slot <= 1) return PP_SAVE_SLOT;
    return "pp_save_0" + string(min(_slot, PP_SAVE_SLOTS)) + ".json";
}

function pp_save_name_main() {
    return pp_save_slot_file(global.pp.save.io_slot);
}

function pp_save_name_backup() {
    return pp_save_name_main() + ".bak";
}

/// Every key of the document, in the order spec 11 lists them. A save with a key outside this list, or without one of
/// them, is refused rather than partially read: a missing field is not a default, it is a file this build did not write.
/// The one exception is the optional key below, which pp_save_optional_keys names and which a save written before it
/// existed simply does not carry.
function pp_save_key_list() {
    return [
        "format", "game_version", "saved_at", "play_seconds", "map", "spawn", "x", "y",
        "hp", "max_hp", "powers", "items", "flags", "counters", "seen_scenes", "music",
        "fight_exits", "gold", "party"
    ];
}

/// A key this build writes but a save written before it existed does not have (spec 10 rule 6). Absent means empty,
/// not damaged, so a player's older save keeps loading and the ledger starts with no rows.
function pp_save_optional_keys() {
    return ["fight_exits", "gold", "party"];
}

/// Play time as a plain clock, because the title shows it to the player (spec 11 goal).
function pp_save_clock_text(_seconds) {
    var _s = max(0, floor(_seconds));
    var _m = floor(_s / 60);
    var _r = _s mod 60;
    if (_r < 10) return string(_m) + ":0" + string(_r);
    return string(_m) + ":" + string(_r);
}

function pp_save_busy() {
    var _s = global.pp.save;
    if (is_undefined(_s)) return false;
    return _s.state == PPSaveState.reading || _s.state == PPSaveState.retrying
        || _s.state == PPSaveState.backing || _s.state == PPSaveState.backing_write
        || _s.state == PPSaveState.writing;
}

// ---------------------------------------------------------------------------------------------------------------
// The entry autosave (spec 11 rule 4: it fires on entering a new map, after the fade in, never in battle)

/// Arm one silent save for the map the player has just entered. Called by pp_overworld on a fresh map and on a map
/// change; the write itself waits for pp_save_autosave_step, so a scene that opens on the new map is never cut into.
function pp_save_autosave_arm(_map_id) {
    var _s = global.pp.save;
    if (is_undefined(_s) || !is_struct(_s)) return false;
    _s.autosave_map = string(_map_id);
    return true;
}

/// Drop the armed entry save. A load cancels it: a save that was just read is the state the player resumes, so
/// writing it straight back would rotate the backup for nothing (spec 11 rule 5).
function pp_save_autosave_cancel() {
    var _s = global.pp.save;
    if (is_undefined(_s) || !is_struct(_s)) return false;
    _s.autosave_map = "";
    return true;
}

/// The map id the armed entry save belongs to, or "" when nothing is armed.
function pp_save_autosave_armed() {
    var _s = global.pp.save;
    if (is_undefined(_s) || !is_struct(_s)) return "";
    return _s.autosave_map;
}

/// The app's fade is the one the player sees, and it is over when its direction is 0 and its alpha has reached 0.
/// Nothing else in the module reads the app frame; this is the one fact an entry save needs from it.
function pp_save_fade_settled() {
    var _app = global.pp.app;
    if (is_undefined(_app) || !is_struct(_app)) return true;
    if (_app.fade_dir != 0) return false;
    return _app.fade_alpha <= 0;
}

/// The screen has settled after an entry: on a map, no scene, no dialogue, no fight asked for, and the fade is done.
/// A scene plays over the overworld, so the mode alone would let a save land inside one; this is the test that does not.
function pp_save_entry_settled(_world) {
    if (pp_app_mode() != PPMode.overworld) return false;
    if (is_undefined(_world) || !is_struct(_world)) return false;
    if (pp_scene_running(_world.scene)) return false;
    if (!pp_dialogue_closed(_world.dialogue)) return false;
    if (_world.battle_request != "") return false;
    return pp_save_fade_settled();
}

/// True when no scene, dialogue or requested fight owns the screen. Used by the write as the second half of the
/// "only from the overworld" rule: a scene runs inside the overworld mode, so the mode check cannot see it.
function pp_save_screen_free() {
    var _world = global.pp.world;
    if (is_undefined(_world) || !is_struct(_world)) return true;
    if (pp_scene_running(_world.scene)) return false;
    if (!pp_dialogue_closed(_world.dialogue)) return false;
    if (_world.battle_request != "") return false;
    return true;
}

/// Queue the ending autosave (called while the mode is still battle); pp_save_autosave_step writes it.
function pp_save_ending_queue(_purpose) {
    var _s = global.pp.save;
    if (is_undefined(_s) || !is_struct(_s)) return false;
    _s.ending_save = string(_purpose);
    return true;
}

/// PHASE R (2026-12-13): ask for ONE progress write at the next settled moment. Triggers that arrive before it is written are
/// coalesced into a single write whose log tag lists them ("calm+battle spare"). Used by the calm latch, every battle end and the exit.
function pp_save_request(_trigger) {
    var _s = global.pp.save;
    if (is_undefined(_s) || !is_struct(_s) || !variable_struct_exists(_s, "pending_trigger")) return false;
    var _t = string(_trigger);
    if (_s.pending_trigger == "") _s.pending_trigger = _t;
    else if (string_pos(_t, _s.pending_trigger) == 0) _s.pending_trigger += "+" + _t;
    return true;
}

/// The pending progress write, on a settled overworld screen (no scene, dialogue, fight request or fade), never while a transfer is
/// in flight. The calm latches are re-derived first, so a request made by the last battle also carries the calm and the Master Bolt.
function pp_save_pending_step(_world) {
    var _s = global.pp.save;
    if (is_undefined(_s) || !is_struct(_s) || !variable_struct_exists(_s, "pending_trigger") || _s.pending_trigger == "") return false;
    if (_s.pending_cooldown > 0) { _s.pending_cooldown -= 1; return false; }
    if (pp_save_busy() || !pp_save_entry_settled(_world)) return false;
    if (pp_calm_evaluate()) pp_save_request("calm");
    var _tag = _s.pending_trigger;
    if (pp_save_write(_tag, true)) {
        _s.pending_trigger = "";
        return true;
    }
    _s.pending_cooldown = 60;
    pp_save_log("write deferred trigger=" + _tag + " (refused, retry in 60 steps)");
    return false;
}

/// PHASE R: the exit write. The Game End event (the window closed, game_end) cannot wait for an asynchronous transfer, so this one is
/// synchronous: buffer_save into the live folder, in the same layout as a normal write (a length, then the JSON text), after the same
/// snapshot, repair and validation. It writes only when a progress trigger is still pending and the game is on the overworld with the
/// screen free, so it never saves mid battle or mid scene, and it never replaces a save that is newer than this one.
function pp_save_exit_write() {
    var _s = global.pp.save;
    if (is_undefined(_s) || !is_struct(_s) || !variable_struct_exists(_s, "pending_trigger") || _s.pending_trigger == "") return false;
    if (pp_app_mode() != PPMode.overworld || !pp_save_screen_free()) {
        pp_save_log("exit write skipped trigger=" + _s.pending_trigger + " (not a settled overworld)");
        return false;
    }
    try {
        if (variable_global_exists("pp_ledger")) pp_calm_evaluate();
        var _snapshot = pp_save_snapshot();
        if (is_undefined(_snapshot)) return false;
        pp_save_repair(_snapshot, "exit");
        var _text = json_stringify(_snapshot, true);
        if (!is_string(_text) || _text == "" || string_byte_length(_text) > PP_SAVE_BUFFER - 5) {
            pp_save_log("write FAILED slot " + string(_s.slot) + " trigger=exit: the save could not be made");
            return false;
        }
        var _file = "default/" + pp_save_slot_file(_s.slot);
        if (!directory_exists("default")) directory_create("default");
        if (file_exists(_file)) {
            var _old = buffer_load(_file);
            var _doc = pp_save_peek(_old);
            if (is_struct(_doc) && !pp_save_doc_newer(_snapshot, _doc) && pp_save_doc_key(_snapshot) < pp_save_doc_key(_doc)) {
                buffer_delete(_old);
                pp_save_log("write FAILED slot " + string(_s.slot) + " trigger=exit: the file on disk is newer, kept");
                return false;
            }
            if (is_struct(_doc)) buffer_save(_old, _file + ".bak");
            buffer_delete(_old);
        }
        var _buf = buffer_create(PP_SAVE_BUFFER, buffer_fixed, 1);
        buffer_write(_buf, buffer_u32, string_byte_length(_text));
        buffer_write(_buf, buffer_string, _text);
        buffer_save(_buf, _file);
        buffer_delete(_buf);
        pp_save_log("write ok slot " + string(_s.slot) + " trigger=exit(" + _s.pending_trigger + ") saved " + string(_snapshot.saved_at)
            + " calm " + string(variable_struct_exists(_snapshot.flags, "world_calm")) + " bolt " + string(variable_struct_exists(_snapshot.flags, "own_master_bolt")));
        _s.pending_trigger = "";
        return true;
    } catch (_e) {
        pp_save_log("write FAILED slot " + string(_s.slot) + " trigger=exit: " + string(_e.message));
    }
    return false;
}

/// The queued ending autosave (Percy killed or spared), written once the world is on screen.
function pp_save_ending_step(_world) {
    var _s = global.pp.save;
    // The ending autosave (Percy killed or spared) queued by pp_flow_battle_result; written once the world is on screen.
    if (variable_struct_exists(_s, "ending_save") && is_string(_s.ending_save) && _s.ending_save != ""
        && is_struct(_world) && !pp_save_busy() && pp_app_mode() == PPMode.overworld) {
        var _purpose = _s.ending_save;
        _s.ending_save = "";
        var _ok = false;
        try { _ok = pp_save_write(_purpose, true, true); } catch (_end_err) { show_debug_message("PP: ending autosave failed: " + string(_end_err.message)); }
        show_debug_message("PP: ending autosave " + (_ok ? "written" : "refused") + " (" + _purpose + ") slot " + string(_s.slot));
        return _ok;
    }
    return false;
}

/// One step of the entry autosave. Fires once for the armed map, only after the fade and only on a settled screen,
/// and it is silent: the panel is for a save the player asked for. A transfer already in flight keeps it armed for
/// the next step instead of losing the save.
function pp_save_autosave_step(_world) {
    var _s = global.pp.save;
    if (is_undefined(_s) || !is_struct(_s)) return false;
    if (pp_save_ending_step(_world)) return true;
    if (pp_save_pending_step(_world)) return true;
    var _map = _s.autosave_map;
    if (!is_string(_map) || _map == "") return false;
    // The arm belongs to one world. A throwaway world built by the scene self test arms a map the player is not
    // standing on, and that arm is dropped here rather than written over the player's slot.
    if (!is_struct(_world) || !is_struct(_world.map) || _world.map.id != _map) {
        _s.autosave_map = "";
        return false;
    }
    if (pp_save_busy()) return false;
    if (!pp_save_entry_settled(_world)) return false;
    _s.autosave_map = "";
    if (!pp_save_write("entry " + string(_map), true)) return false;
    // Silence on screen, not in the log: a save that leaves no line cannot be told from one that never happened
    // (the lesson of the slot probe, 2026-10-22).
    show_debug_message("PP: autosave, " + string(_map) + " " + string(_world.hero.tx) + "," + string(_world.hero.ty));
    return true;
}

/// A save that was read and validated, and can be applied. A save that was just written is "saved", not "ready":
/// nothing was read back, so nothing here claims it loads.
function pp_save_ready() {
    var _s = global.pp.save;
    if (is_undefined(_s)) return false;
    return _s.state == PPSaveState.ready && !is_undefined(_s.data);
}

/// The title line: where the player is and how long they have played (spec 11 goal). Empty when there is no save.
function pp_save_status_line() {
    if (!pp_save_ready()) return "";
    var _d = global.pp.save.data;
    var _map = pp_data_find(global.pp_data.maps.maps, _d.map);
    var _name = _d.map;
    if (!is_undefined(_map)) _name = _map.name;
    return "Continue: " + string(_name) + ", " + pp_save_clock_text(_d.play_seconds);
}

/// The second title line: a plain sentence while the slot is being checked, when a file was refused, or when the
/// backup was the one that loaded. Plain words, no codes (spec 11 rule 1).
function pp_save_title_note() {
    var _s = global.pp.save;
    if (is_undefined(_s)) return "";
    if (pp_save_busy()) return "checking the save";
    if (_s.state == PPSaveState.failed) return _s.error;
    if (_s.note != "") return _s.note;
    return "";
}

/// Ask the slots what they hold, once, when the title appears: a scan reads slot 1, then 2, then 3, each through the
/// same asynchronous read (and the same backup fallback) the single slot always used, and keeps what each one held in
/// _s.cache. The answer arrives through pp_save_async_event. A slot that was just written is asked again too.
function pp_save_title_start() {
    var _s = global.pp.save;
    if (is_undefined(_s)) return false;
    if (_s.state != PPSaveState.idle && _s.state != PPSaveState.saved) return false;
    _s.scan = 1;
    _s.cache = array_create(PP_SAVE_SLOTS, undefined);
    if (!pp_save_read("title", 1)) {
        _s.scan = 0;
        return false;
    }
    pp_save_scan_after();
    return true;
}

/// Called every step (pp_save_panel_step) and after a read that was refused at once. When a scan read has reached an end
/// state, it files the answer under its slot and starts the next slot; after the last one it makes the player's slot
/// the current state again (the slot in use if it holds a save, otherwise the first one that does).
function pp_save_scan_after() {
    var _s = global.pp.save;
    if (is_undefined(_s) || !is_struct(_s) || _s.scan <= 0) return false;
    if (pp_save_busy()) return false;
    var _st = _s.state;
    if (_st != PPSaveState.ready && _st != PPSaveState.absent && _st != PPSaveState.failed) return false;
    var _entry = { state: _st, data: undefined, error: _s.error, note: _s.note };
    if (_st == PPSaveState.ready) _entry.data = _s.data;
    _s.cache[_s.scan - 1] = _entry;
    if (_s.scan < PP_SAVE_SLOTS) {
        _s.scan += 1;
        pp_save_read("title", _s.scan);
        return pp_save_scan_after();
    }
    _s.scan = 0;
    pp_save_migrate_old();
    // PHASE Q (2026-12-13, demo blocker): CONTINUE loads the NEWEST save across the slots (by saved_at), not whichever slot was
    // current. The laptop run kept slot 1 (yesterday) selected while today's calm save sat in slot 2, and the autosave after
    // CONTINUE then overwrote slot 1.
    var _pick = pp_save_newest_slot();
    if (_pick < 1) _pick = _s.slot;
    pp_save_slot_select(_pick);
    pp_save_log("scan done: " + pp_save_scan_summary() + " | picked slot " + string(_pick) + " | save area " + string(game_save_id));
    return true;
}

/// A sortable number from a saved_at text, or -1. The document writes date_datetime_string, which follows the machine's locale:
/// "12/13/2026 10:52:07 AM" (month first, 12 hour) is the laptop's. Day first and 24 hour texts are read too (a first number
/// over 12 can only be a day). The number is year, month, day, hour, minute, second as one digit string.
function pp_save_time_key(_text) {
    var _t = string_upper(string(_text));
    var _nums = [];
    var _cur = "";
    for (var i = 1; i <= string_length(_t) + 1; i++) {
        var _c = (i <= string_length(_t)) ? string_char_at(_t, i) : " ";
        if (_c >= "0" && _c <= "9") _cur += _c;
        else if (_cur != "") { array_push(_nums, real(_cur)); _cur = ""; }
    }
    if (array_length(_nums) < 6) return -1;
    var _a = _nums[0]; var _b = _nums[1]; var _y = _nums[2]; var _h = _nums[3]; var _mi = _nums[4]; var _sec = _nums[5];
    var _month = _a; var _day = _b;
    if (_a > 12) { _day = _a; _month = _b; }
    if (_y < 100) _y += 2000;
    if (string_pos("PM", _t) > 0 && _h < 12) _h += 12;
    if (string_pos("AM", _t) > 0 && _h == 12) _h = 0;
    return (((((_y * 100 + _month) * 100 + _day) * 100 + _h) * 100 + _mi) * 100) + _sec;
}

/// The time key of a save document (-1 when it has no readable saved_at).
function pp_save_doc_key(_doc) {
    if (!is_struct(_doc) || !variable_struct_exists(_doc, "saved_at")) return -1;
    return pp_save_time_key(_doc.saved_at);
}

/// True when document A is newer than B: the later saved_at, then more play time when the times are equal or unreadable.
function pp_save_doc_newer(_a, _b) {
    if (!is_struct(_b)) return true;
    var _ka = pp_save_doc_key(_a);
    var _kb = pp_save_doc_key(_b);
    if (_ka != _kb) return _ka > _kb;
    return _a.play_seconds > _b.play_seconds;
}

/// The slot whose valid save is newest, or 0 when no slot holds one. Ties go to the lower slot.
function pp_save_newest_slot() {
    var _s = global.pp.save;
    var _best = 0;
    for (var i = 1; i <= PP_SAVE_SLOTS; i++) {
        if (!pp_save_slot_used(i)) continue;
        if (_best == 0 || pp_save_doc_newer(_s.cache[i - 1].data, _s.cache[_best - 1].data)) _best = i;
    }
    return _best;
}

/// One line per slot for the log: which saves the scan saw and when each was written.
function pp_save_scan_summary() {
    var _s = global.pp.save;
    var _t = "";
    for (var i = 1; i <= PP_SAVE_SLOTS; i++) {
        var _e = _s.cache[i - 1];
        if (pp_save_slot_used(i)) _t += "slot " + string(i) + " " + string(_e.data.saved_at) + " play " + string(_e.data.play_seconds) + "; ";
        else _t += "slot " + string(i) + " empty; ";
    }
    return _t;
}

/// The save diagnostics log, next to the save (pp_save.log in the save area): one line per scan, load, write and failure, so a
/// laptop session can be read afterwards. Never throws, never stops play.
function pp_save_log(_text) {
    var _line = date_datetime_string(date_current_datetime()) + " | " + string(_text);
    try {
        var _f = file_text_open_append(pp_save_area_path("pp_save.log"));
        if (_f >= 0) {
            file_text_write_string(_f, _line);
            file_text_writeln(_f);
            file_text_close(_f);
        }
    } catch (_err) {
    }
    show_debug_message("PP: save log: " + string(_text));
}

/// Folders (relative to the save area) where earlier builds or a different launch environment left saves: the normal
/// "default" folder, and the copies nested under AppData/Local/<game> once and twice (the laptop layout, 2026-12-12).
function pp_save_old_folders() {
    var _nest = "AppData/Local/PrimordialParadox/";
    return ["default/", "", _nest + "default/", _nest, _nest + _nest + "default/", _nest + _nest, _nest + _nest + _nest + "default/"];
}

/// A save buffer read to a validated document, or undefined. No state is touched and nothing is logged.
function pp_save_peek(_buf) {
    var _text = pp_save_payload_text(_buf);
    if (!is_string(_text)) return undefined;
    try {
        var _doc = json_parse(_text);
        if (!is_struct(_doc)) return undefined;
        var _why = pp_save_validate(_doc);
        if (_why != "") { show_debug_message("PP: save migrate, a candidate was refused: " + _why); return undefined; }
        return _doc;
    } catch (_e) {
    }
    return undefined;
}

/// For EVERY slot: look in the old folders for a valid save NEWER than what the slot holds (later saved_at, then more play time),
/// show it to CONTINUE and copy it into the real slot folder. PHASE Q (2026-12-13): this used to run only for empty slots and compare
/// play time alone, so a stale slot 1 hid the newer nested copies. Nothing is deleted; the slot file it replaces is first kept as
/// <file>.pre-migrate. Synchronous, relative names only.
function pp_save_migrate_old() {
    var _s = global.pp.save;
    if (is_undefined(_s) || !is_struct(_s)) return 0;
    var _moved = 0;
    var _folders = pp_save_old_folders();
    pp_save_log("migrate: scanning " + string(array_length(_folders)) + " folders, save area " + string(game_save_id));
    for (var _slot = 1; _slot <= PP_SAVE_SLOTS; _slot++) {
        var _best = undefined;
        var _best_buf = undefined;
        var _best_from = "";
        for (var f = 0; f < array_length(_folders); f++) {
            if (_folders[f] == "default/") continue;     // the live folder: the async scan already read it
            var _name = _folders[f] + pp_save_slot_file(_slot);
            for (var _b = 0; _b < 2; _b++) {
                var _try = _name + (_b == 1 ? ".bak" : "");
                try {
                    if (!file_exists(_try)) continue;
                    var _buf = buffer_load(_try);
                    var _doc = pp_save_peek(_buf);
                    pp_save_log("migrate: candidate " + _try + (is_undefined(_doc) ? " unreadable" : " saved " + string(_doc.saved_at) + " play " + string(_doc.play_seconds)));
                    if (is_undefined(_doc) || (!is_undefined(_best) && !pp_save_doc_newer(_doc, _best))) {
                        buffer_delete(_buf);
                        continue;
                    }
                    if (!is_undefined(_best_buf)) buffer_delete(_best_buf);
                    _best = _doc;
                    _best_buf = _buf;
                    _best_from = _try;
                } catch (_e) {
                }
            }
        }
        if (is_undefined(_best)) continue;
        var _held = pp_save_slot_used(_slot) ? _s.cache[_slot - 1].data : undefined;
        if (is_struct(_held) && !pp_save_doc_newer(_best, _held)) {
            buffer_delete(_best_buf);
            continue;       // the slot already holds the newer save: never overwrite it with an older one
        }
        try {
            if (!directory_exists("default")) directory_create("default");
            var _file = "default/" + pp_save_slot_file(_slot);
            if (is_struct(_held) && file_exists(_file)) {
                var _old = buffer_load(_file);
                buffer_save(_old, _file + ".pre-migrate");
                buffer_delete(_old);
            }
            buffer_save(_best_buf, _file);
        } catch (_e) {
            pp_save_reject_log("migrate slot " + string(_slot), "copy into place failed: " + string(_e.message));
            pp_save_log("migrate slot " + string(_slot) + " copy failed: " + string(_e.message));
        }
        _s.cache[_slot - 1] = { state: PPSaveState.ready, data: _best, error: "", note: "loaded from an older save folder" };
        _s.slot_present[_slot - 1] = true;
        _moved += 1;
        buffer_delete(_best_buf);
        pp_save_log("migrate: slot " + string(_slot) + " now holds the save from " + _best_from + " saved " + string(_best.saved_at));
    }
    return _moved;
}

/// True when the scan found a save that was read and validated in this slot.
function pp_save_slot_used(_slot) {
    var _s = global.pp.save;
    if (is_undefined(_s) || !is_struct(_s) || _slot < 1 || _slot > PP_SAVE_SLOTS) return false;
    var _e = _s.cache[_slot - 1];
    return is_struct(_e) && _e.state == PPSaveState.ready && is_struct(_e.data);
}

/// True when any slot holds a save CONTINUE could load.
function pp_save_any_ready() {
    for (var i = 1; i <= PP_SAVE_SLOTS; i++) {
        if (pp_save_slot_used(i)) return true;
    }
    return pp_save_ready();
}

/// Make one slot the current one: the state and data the rest of the module reads are what the scan found there.
function pp_save_slot_select(_slot) {
    var _s = global.pp.save;
    if (is_undefined(_s) || !is_struct(_s) || _slot < 1 || _slot > PP_SAVE_SLOTS) return false;
    if (pp_save_busy()) return false;
    _s.slot = _slot;
    var _e = _s.cache[_slot - 1];
    _s.data = undefined;
    _s.error = "";
    _s.note = "";
    if (!is_struct(_e) || _e.state == PPSaveState.absent) {
        _s.state = PPSaveState.absent;
    } else if (_e.state == PPSaveState.ready) {
        _s.state = PPSaveState.ready;
        _s.data = _e.data;
        _s.note = _e.note;
    } else {
        _s.state = PPSaveState.failed;
        _s.error = _e.error;
    }
    return true;
}

/// The party size a save document stands for: the hero plus every roster member whose recruit flag is set in the file.
function pp_save_party_size(_d) {
    var _n = 1;
    if (!is_struct(_d) || !is_struct(_d.flags)) return _n;
    var _roster = [];
    if (is_struct(global.pp_data.party) && variable_struct_exists(global.pp_data.party, "roster")
        && is_array(global.pp_data.party.roster)) _roster = global.pp_data.party.roster;
    for (var i = 0; i < array_length(_roster); i++) {
        var _row = _roster[i];
        if (!is_struct(_row) || !variable_struct_exists(_row, "recruit_flag")) continue;
        var _f = string(_row.recruit_flag);
        if (variable_struct_exists(_row, "lost_flag") && variable_struct_exists(_d.flags, string(_row.lost_flag)) && _d.flags[$ string(_row.lost_flag)]) continue;
        if (string(_row.member) == "percy" && ((variable_struct_exists(_d.flags, "percy_dead") && _d.flags[$ "percy_dead"]) || (variable_struct_exists(_d.flags, "percy_killed") && _d.flags[$ "percy_killed"]))) continue;
        if (variable_struct_exists(_d.flags, _f) && _d.flags[$ _f]) _n += 1;
    }
    return _n;
}

/// The one line a slot shows in the picker: its number, where the run stands, the play time, the party size and the
/// kills. At most PP_SAVE_SUMMARY_COLS characters, the 8 px font's 28 columns, so it always fits the frame. An empty
/// slot says EMPTY and a slot whose file was refused says DAMAGED.
function pp_save_slot_summary(_slot) {
    var _s = global.pp.save;
    var _head = string(_slot) + " ";
    if (is_undefined(_s) || !is_struct(_s) || _slot < 1 || _slot > PP_SAVE_SLOTS) return _head + "EMPTY";
    var _e = _s.cache[_slot - 1];
    if (!is_struct(_e) || _e.state == PPSaveState.absent) return _head + "EMPTY";
    if (_e.state != PPSaveState.ready || !is_struct(_e.data)) return _head + "DAMAGED";
    var _d = _e.data;
    var _name = string(_d.map);
    var _map = pp_data_find(global.pp_data.maps.maps, _d.map);
    if (!is_undefined(_map)) _name = string(_map.name);
    var _kills = min(99, _d.counters.bosses_killed + _d.counters.regulars_killed);
    var _tail = " " + pp_save_clock_text(_d.play_seconds) + " P" + string(pp_save_party_size(_d)) + " K" + string(_kills);
    var _room = PP_SAVE_SUMMARY_COLS - string_length(_head) - string_length(_tail);
    return _head + string_copy(string_upper(_name), 1, max(1, _room)) + _tail;
}

/// Start a new run: a fresh ledger, the clock at zero, and the slice's first map. The save file is not touched; it is
/// only replaced when the player next saves (spec 11 out of scope: no slot deletion screen).
function pp_save_new_game() {
    global.pp_ledger = pp_ledger_new();
    global.pp.world = undefined;
    var _s = global.pp.save;
    if (!is_undefined(_s)) {
        _s.ticks = 0;
        _s.data = undefined;
        _s.note = "";
        _s.state = PPSaveState.idle;
    }
    var _slice = global.pp_data.slice;
    // Card ASSEMBLE: a new run opens on the ship lower deck, rm_pp_ship, and the ship map is played from
    // data\maps\ship_sample.json. No scene is played on entry, so the player walks the moment the fade lifts.
    // Card PP-INTRO (t_def3d8fc): the run now opens on the Wessex Lane courtyard and the approach scene plays on
    // entry, because the story opens with the move in, not with a deck. Both are the constants, so the change is one
    // line each and the map row and the scene row are what the data says, not what this file remembers.
    pp_app_request(PPMode.overworld, { map_id: PP_NEW_GAME_MAP, spawn: PP_NEW_GAME_SPAWN, scene: PP_NEW_GAME_SCENE });
    // The room the run is played in. obj_pp_game is persistent, so it is the same controller instance inside
    // rm_pp_ship; the room exists so the frame has a real home and the map is not drawn inside the title room.
    // asset_get_index keeps a build that predates the room from failing to compile, and the request above
    // still plays the map either way.
    var _room = asset_get_index(PP_NEW_GAME_ROOM);
    if (_room != -1 && room != _room) room_goto(_room);
    return true;
}

// ---------------------------------------------------------------------------------------------------------------
// Writing

/// Save now, at a save point the caller has already established (spec 11 rule 4). Never from a battle: the mode check
/// is the mechanical half of "only at a save point, never mid battle", the trigger data is the other half.
///
/// _purpose names the point for the player's sake (a save row's id is a label, not a row in a table), and _silent
/// marks the entry autosave, whose panel never appears. A scene plays over the overworld, so the mode check alone
/// does not keep a save out of one; pp_save_screen_free is the check that does, and the refusal is printed by name.
function pp_save_write(_purpose, _silent, _from_scene = false) {
    var _s = global.pp.save;
    if (is_undefined(_s) || !is_struct(_s)) return false;
    if (pp_save_busy()) return false;
    // The write belongs to the slot the run is played on.
    _s.io_slot = _s.slot;
    _s.present = _s.slot_present[_s.slot - 1];
    if (pp_app_mode() != PPMode.overworld) {
        show_debug_message("PP: save refused, the game is not on a map");
        return false;
    }
    // PARTY lane: the spare scene hands over to the credits with a story flag just set; _from_scene lets that one
    // call write it, so Continue after the title brings the recruit back.
    if (!_from_scene && !pp_save_screen_free()) {
        show_debug_message("PP: save refused, a scene or a dialogue is running");
        return false;
    }

    var _snapshot = pp_save_snapshot();
    if (is_undefined(_snapshot)) return false;
    pp_save_repair(_snapshot, string(_purpose));
    var _json = json_stringify(_snapshot, true);
    if (!is_string(_json) || _json == "") {
        pp_save_fail("the save could not be written as text");
        return false;
    }
    if (string_byte_length(_json) > PP_SAVE_BUFFER - 5) {
        pp_save_fail("the save is larger than one slot can hold");
        return false;
    }

    pp_save_free();
    var _buf = buffer_create(PP_SAVE_BUFFER, buffer_fixed, 1);
    var _e1 = buffer_write(_buf, buffer_u32, string_byte_length(_json));
    var _e2 = buffer_write(_buf, buffer_string, _json);
    if (_e1 != 0 || _e2 != 0) {
        buffer_delete(_buf);
        pp_save_fail("the save is larger than one slot can hold");
        return false;
    }
    _s.payload = _buf;
    _s.purpose = _purpose;
    _s.source = "main";
    _s.error = "";
    _s.note = "";
    _s.panel = 0;
    _s.silent = (_silent == true);
    _s.pending_doc = _snapshot;

    // Rotate the file only when this session read it as a good save. A corrupt file is never copied over the last
    // good backup, which is the one property spec 11 rule 2 exists for.
    if (_s.present) {
        // Rotate by reading the current file back through the async pair, so there is no synchronous copy and no path
        // guess. The request id is 0 for the first asynchronous transfer in a process (measured 2026-10-20), so the
        // test for "the transfer did not start" is a negative id, never "less than or equal to zero".
        _s.spare = buffer_create(PP_SAVE_BUFFER, buffer_fixed, 1);
        var _id = buffer_load_async(_s.spare, pp_save_name_main(), 0, PP_SAVE_BUFFER);
        if (_id >= 0) {
            _s.request = _id;
            _s.state = PPSaveState.backing;
            return true;
        }
        // The runtime refused the transfer, so nothing will report back. The buffer is abandoned rather than freed:
        // the runtime may still be holding it, and buffer_delete would raise "in use" (see pp_save_read).
        _s.spare = undefined;
    }

    pp_save_start_write();
    return true;
}

/// Hand the payload to the disk. The buffer stays alive until the event reports back, because the transfer reads it.
function pp_save_start_write() {
    var _s = global.pp.save;
    var _id = buffer_save_async(_s.payload, pp_save_name_main(), 0, buffer_tell(_s.payload));
    if (_id < 0) {
        // The runtime refused to start the transfer, so nothing will ever report back and it may still be holding
        // this buffer. Abandon it rather than free it: one lost 64 KB is cheaper than the player's window.
        _s.payload = undefined;
        pp_save_fail("the save could not be started");
        return false;
    }
    _s.request = _id;
    _s.state = PPSaveState.writing;
    return true;
}

// ---------------------------------------------------------------------------------------------------------------
// Reading

/// Read the slot. On a failed or invalid main file the backup is tried once (spec 11 rule 3), and only then is the
/// player told, in plain words, that the save could not be read.
///
/// There is no existence test before the buffer is made. A relative name given to buffer_load_async lands in the
/// save area's "default" folder, while file_exists resolves the same name against the save area root, so a
/// file_exists check cannot see the slot this module writes (measured 2026-10-20: file_exists("pp_save_01.json")
/// was false while file_exists("default/pp_save_01.json") was true, and the slot lived in the latter). The async
/// load's own "status" is the honest existence test, which is also what the manual describes.
function pp_save_read(_from, _slot = -1) {
    var _s = global.pp.save;
    if (is_undefined(_s) || !is_struct(_s)) return false;
    if (pp_save_busy()) return false;
    pp_save_free();
    _s.io_slot = (_slot >= 1 && _slot <= PP_SAVE_SLOTS) ? _slot : _s.slot;
    _s.data = undefined;
    _s.source = "main";
    _s.purpose = _from;
    _s.error = "";
    _s.note = "";
    _s.panel = 0;
    _s.main_loaded = false;

    _s.spare = buffer_create(PP_SAVE_BUFFER, buffer_fixed, 1);
    // The request id is 0 for the first asynchronous transfer in a process (measured 2026-10-20), so the test for
    // "the transfer did not start" is a negative id. The old test took the zero id as a refusal, and then
    // pp_save_read_backup deleted a buffer the runtime was still holding: "Cannot delete buffer, it's in use by
    // 1 others", which is the crash this card was raised for.
    var _id = buffer_load_async(_s.spare, pp_save_name_main(), 0, PP_SAVE_BUFFER);
    if (_id < 0) {
        // The runtime refused to start the transfer, so nothing will ever report back. The buffer is abandoned
        // rather than freed: the runtime may still be holding it, and one lost 64 KB is cheaper than the window.
        _s.spare = undefined;
        return pp_save_read_backup();
    }
    _s.request = _id;
    _s.state = PPSaveState.reading;
    return true;
}

/// Try the backup once. Only ever deletes a buffer that a transfer has already reported back, which is the one moment
/// the runtime no longer holds it.
function pp_save_read_backup() {
    var _s = global.pp.save;
    if (!is_undefined(_s.spare)) {
        buffer_delete(_s.spare);
        _s.spare = undefined;
    }
    _s.source = "backup";
    _s.spare = buffer_create(PP_SAVE_BUFFER, buffer_fixed, 1);
    var _id = buffer_load_async(_s.spare, pp_save_name_backup(), 0, PP_SAVE_BUFFER);
    if (_id < 0) {
        // Refused, so nothing will report back and the runtime may still be holding this buffer. Abandon it.
        _s.spare = undefined;
        return pp_save_absent();
    }
    _s.request = _id;
    _s.state = PPSaveState.retrying;
    return true;
}

/// No file at all, both names refused to load. Not an error: a player who has never saved sees a plain title.
function pp_save_absent() {
    var _s = global.pp.save;
    if (!is_undefined(_s.spare)) {
        buffer_delete(_s.spare);
        _s.spare = undefined;
    }
    _s.state = PPSaveState.absent;
    _s.data = undefined;
    _s.error = "";
    _s.request = -1;
    return true;
}

function pp_save_fail(_message) {
    var _s = global.pp.save;
    pp_save_log("FAIL: " + string(_message));
    _s.state = PPSaveState.failed;
    _s.error = _message;
    _s.panel = 0;
    _s.request = -1;
    // Nothing is in flight when this is called: a transfer that cannot start, or one that has already reported. So the
    // buffers can be released here and a failed save never leaves 64 KB behind.
    pp_save_free();
    show_debug_message("PP: save problem, " + string(_message));
    return true;
}

/// Free every buffer this module owns. Only ever called when nothing is in flight, because the runner reads a buffer
/// for the length of a transfer.
function pp_save_free() {
    var _s = global.pp.save;
    if (is_undefined(_s)) return false;
    if (!is_undefined(_s.payload)) buffer_delete(_s.payload);
    _s.payload = undefined;
    if (!is_undefined(_s.spare)) buffer_delete(_s.spare);
    _s.spare = undefined;
    return true;
}

// ---------------------------------------------------------------------------------------------------------------
// The asynchronous event

/// Called from obj_pp_game's Save/Load event only. One id matches one request; anything else (an audio group load
/// later, for instance) is left alone, so this module never mistakes another transfer's callback for its own.
function pp_save_async_event() {
    var _s = global.pp.save;
    if (is_undefined(_s) || !is_struct(_s)) return false;
    var _id = ds_map_find_value(async_load, "id");
    var _ok = ds_map_find_value(async_load, "status");
    // The request id is 0 for the first asynchronous transfer in a process (measured 2026-10-20), so the guard is
    // "no request" as a negative number, not "less than or equal to zero".
    if (is_undefined(_id) || _s.request < 0 || _id != _s.request) return false;

    switch (_s.state) {
        case PPSaveState.backing:
            // The copy is in _s.spare as raw file bytes. Re-emit those bytes into a buffer whose length is known, and
            // then let the same async pair write the backup. No sync file call, no "default" folder guess.
            if (_ok) {
                var _text = pp_save_payload_text(_s.spare);
                if (is_string(_text)) {
                    if (!is_undefined(_s.spare)) buffer_delete(_s.spare);
                    _s.spare = undefined;
                    var _bak = buffer_create(PP_SAVE_BUFFER, buffer_fixed, 1);
                    var _b1 = buffer_write(_bak, buffer_u32, string_byte_length(_text));
                    var _b2 = buffer_write(_bak, buffer_string, _text);
                    if (_b1 == 0 && _b2 == 0) {
                        var _wid = buffer_save_async(_bak, pp_save_name_backup(), 0, buffer_tell(_bak));
                        if (_wid >= 0) {
                            _s.spare = _bak;
                            _s.request = _wid;
                            _s.state = PPSaveState.backing_write;
                            return true;
                        }
                    }
                    // The backup write could not be started, so nothing will report back and the runtime may still be
                    // holding this buffer. Abandon it rather than free it.
                    _s.spare = undefined;
                }
            }
            // No usable current file: write the new one anyway. A save that does not happen because a backup could not
            // be made would be the worse failure.
            if (!is_undefined(_s.spare)) {
                buffer_delete(_s.spare);
                _s.spare = undefined;
            }
            return pp_save_start_write();

        case PPSaveState.backing_write:
            if (!_ok) _s.error = "the backup was not written";
            if (!is_undefined(_s.spare)) {
                buffer_delete(_s.spare);
                _s.spare = undefined;
            }
            return pp_save_start_write();

        case PPSaveState.writing:
            if (!is_undefined(_s.payload)) {
                buffer_delete(_s.payload);
                _s.payload = undefined;
            }
            _s.panel = 0;
            _s.request = -1;
            if (_ok) {
                _s.state = PPSaveState.saved;
                _s.present = true;
                _s.slot_present[_s.io_slot - 1] = true;
                // What was just written is what the slot holds now, so the picker shows it without a re-read.
                _s.cache[_s.io_slot - 1] = { state: PPSaveState.ready, data: _s.pending_doc, error: "", note: "" };
                // PHASE Q: every confirmed write is logged next to the save, with the story flags that matter, so a session can be read back.
                var _wd = _s.pending_doc;
                pp_save_log("write ok slot " + string(_s.io_slot) + " trigger=" + string(_s.purpose) + " saved " + string(is_struct(_wd) ? _wd.saved_at : "?")
                    + " calm " + string(is_struct(_wd) && variable_struct_exists(_wd.flags, "world_calm"))
                    + " bolt " + string(is_struct(_wd) && variable_struct_exists(_wd.flags, "own_master_bolt")));
                _s.pending_doc = undefined;
                return true;
            }
            pp_save_log("write FAILED slot " + string(_s.io_slot) + " (" + string(_s.purpose) + "): the runtime reported the transfer as not done");
            pp_save_fail("the save could not be written");
            return false;

        case PPSaveState.reading:
            _s.main_loaded = _ok;
            if (_ok && pp_save_parse(_s.spare)) {
                if (!is_undefined(_s.spare)) {
                    buffer_delete(_s.spare);
                    _s.spare = undefined;
                }
                _s.state = PPSaveState.ready;
                _s.present = true;
                _s.slot_present[_s.io_slot - 1] = true;
                _s.request = -1;
                _s.panel = 0;
                return true;
            }
            return pp_save_read_backup();

        case PPSaveState.retrying:
            if (_ok && pp_save_parse(_s.spare)) {
                if (!is_undefined(_s.spare)) {
                    buffer_delete(_s.spare);
                    _s.spare = undefined;
                }
                _s.state = PPSaveState.ready;
                // The main file is the damaged one here, so present stays false: the next write must not rotate that
                // file over the backup that just proved itself.
                _s.slot_present[_s.io_slot - 1] = false;
                _s.request = -1;
                _s.panel = 0;
                _s.note = "the save was damaged, so the backup was loaded";
                return true;
            }
            if (!is_undefined(_s.spare)) {
                buffer_delete(_s.spare);
                _s.spare = undefined;
            }
            _s.request = -1;
            if (!_s.main_loaded && !_ok) {
                return pp_save_absent();
            }
            var _why = _s.error;
            if (_why == "") _why = "the save file is unreadable";
            return pp_save_fail(_why);
    }
    return false;
}

// ---------------------------------------------------------------------------------------------------------------
// Parsing and validation

/// The JSON text out of a file buffer, or undefined when the header does not agree with the bytes. The length prefix is
/// what turns a truncated file into a clear error instead of a half parsed document.
///
/// The buffer handle is not a number in this runtime (measured 2026-10-20: typeof is "ref" and is_real is false), so
/// the old "is it a number, and is it non negative" guard refused every valid buffer and made every load fail with
/// "the save file is not whole". The only test that is true of a real buffer and false of nothing is is_undefined,
/// and the byte count and the string are checked afterwards, so a wrong buffer still cannot slip through.
function pp_save_payload_text(_buf) {
    if (is_undefined(_buf)) return undefined;
    buffer_seek(_buf, buffer_seek_start, 0);
    var _size = buffer_read(_buf, buffer_u32);
    // A number read out of a buffer is an int64 in this runtime (measured 2026-10-20: typeof is "int64" and is_real
    // is false, while is_numeric is true), so is_real would refuse a perfectly good length prefix. is_numeric is the
    // test that is true of every number and false of a string.
    if (!is_numeric(_size) || _size <= 0 || _size > PP_SAVE_BUFFER - 5) return undefined;
    var _text = buffer_read(_buf, buffer_string);
    if (!is_string(_text)) return undefined;
    if (string_byte_length(_text) != _size) return undefined;
    return _text;
}

/// Read one file buffer into a validated save. False leaves a plain sentence in _s.error.
function pp_save_parse(_buf) {
    var _s = global.pp.save;
    var _text = pp_save_payload_text(_buf);
    if (!is_string(_text)) {
        _s.error = "the save file is not whole";
        pp_save_reject_log("read slot " + string(_s.io_slot) + " " + string(_s.source), _s.error);
        return false;
    }
    var _parsed = undefined;
    try {
        _parsed = json_parse(_text);
    } catch (_e) {
        _s.error = "the save file is not readable text";
        pp_save_reject_log("read slot " + string(_s.io_slot) + " " + string(_s.source), _s.error);
        return false;
    }
    if (!is_struct(_parsed)) {
        _s.error = "the save file does not hold a save";
        return false;
    }
    var _problem = pp_save_validate(_parsed);
    if (_problem != "") {
        _s.error = _problem;
        pp_save_reject_log("read slot " + string(_s.io_slot) + " " + string(_s.source), _problem);
        return false;
    }
    _s.data = _parsed;
    _s.error = "";
    // A read that is accepted prints one line, the mirror of the failure line in pp_save_fail. Silence cannot tell
    // "the slot was read and accepted" from "the slot was never asked", which is exactly how a killed runtime run was
    // read as a clean load on 2026-10-22.
    show_debug_message("PP: save read and accepted, music " + string(_parsed.music));
    return true;
}

/// A whole number in range, or undefined. Used for every number in the file, so a string "20" and a fraction are both
/// refused rather than silently coerced.
function pp_save_number(_value, _min, _max) {
    // is_real is false for an int64, and an enum member (PPExit.down is 0) is an int64 in this runtime, so the old
    // is_real test refused a valid exit row of 0 on every write (2026-12-12, found in the laptop pp_save_reject.log).
    // is_numeric is true for every number and for a bool, and a bool is not a count, so it is refused by name.
    if (is_bool(_value) || !is_numeric(_value)) return undefined;
    if (_value != floor(_value)) return undefined;
    if (_value < _min || _value > _max) return undefined;
    return _value;
}

function pp_save_boolish(_value) {
    if (is_bool(_value)) return true;
    if (!is_numeric(_value)) return false;
    return _value == 0 || _value == 1;
}

function pp_save_strings_have(_list, _value) {
    if (!is_array(_list)) return false;
    for (var i = 0; i < array_length(_list); i++) {
        if (_list[i] == _value) return true;
    }
    return false;
}

/// The scene a derived scene flag stands for, or "" when the name is not one of ours.
function pp_save_scene_flag_id(_name) {
    if (!is_string(_name)) return "";
    if (string_copy(_name, 1, 6) != "scene_") return "";
    return string_delete(_name, 1, 6);
}

/// A flag name this build could have written: a story flag from data\flags.json, a scene flag for a real scene, or a
/// derived trigger flag. Anything else is a typo or a foreign file, and the save says so by name (spec 10 rule 3).
function pp_save_flag_allowed(_name) {
    if (!is_string(_name) || _name == "") return false;
    if (string_length(_name) > PP_SAVE_MAX_FLAG_CHARS) return false;
    if (string_pos(" ", _name) > 0) return false;
    var _known = [];
    if (is_struct(global.pp_data.flags) && is_array(global.pp_data.flags.flags)) _known = global.pp_data.flags.flags;
    if (pp_save_strings_have(_known, _name)) return true;
    var _scene = pp_save_scene_flag_id(_name);
    if (_scene != "") return variable_struct_exists(global.pp_data.scene_by_id, _scene);
    // Trigger flags are derived from a map and a tile by pp_overworld_trigger_flag. Their exact set is a function of
    // the map data, so the name shape is checked here and the tile itself is not second guessed.
    if (string_copy(_name, 1, 5) == "trig_") return true;
    // PHASE O (2026-12-13): per encounter flags written by pp_overworld: kill_<encounter> (a killed pedestrian stays gone) and
    // nhs_<encounter> (the ambulance took them). Only the data flag list was accepted before, so a pedestrian kill flag such as
    // kill_walk_greggs was dropped as unknown on a load and the person walked back. The shape is checked; the id is not resolved.
    if (string_copy(_name, 1, 5) == "kill_" || string_copy(_name, 1, 4) == "nhs_") return true;
    // PHASE P (2026-12-13): the other flags pp_battle_record and the calm latches write per enemy or per count: dealt_<encounter>,
    // corrupt_seen_<tier>, wanted_kill_<bit> and <enemy>_spared. Only the data list was accepted, so every save write and load dropped
    // the ones not listed (40 enemies have no _spared row in flags.json), and the calm and Sky Splitter checks that read them
    // came back different after a Continue. Shape checked, id not resolved.
    if (string_copy(_name, 1, 6) == "dealt_" || string_copy(_name, 1, 13) == "corrupt_seen_" || string_copy(_name, 1, 12) == "wanted_kill_") return true;
    // pp_overworld sets <enemy id>_killed when a pedestrian or field enemy dies (lines near pp_overworld_ped_encounter
    // and the recruit kill), one flag per enemy in data\enemies, so the set is the enemy table and not a fixed list.
    // The repair used to drop these on every write (laptop log 2026-12-12: "flag deck_rat_killed"), which raised the
    // dead again after a load. The shape is checked, the id is not resolved, for the same reason as the exit rows.
    var _n = string_length(_name);
    if (_n > 7 && string_copy(_name, _n - 6, 7) == "_killed") return true;
    if (_n > 7 && string_copy(_name, _n - 6, 7) == "_spared") return true;   // PHASE P: <enemy>_spared, see the block above
    return false;
}

function pp_save_counter_keys() {
    return ["bosses_killed", "bosses_spared", "regulars_killed", "regulars_spared"];
}

/// One exit row of the last fight, checked as strictly as every other record in the file (spec 10 rule 6). The enemy
/// id is checked for shape and not resolved against data\enemies, because a row is a record of what already happened:
/// a later balance change that retires an enemy must not make a player's save unreadable.
function pp_save_exit_row_problem(_row) {
    var _shape = "a saved fight exit is not a record of an id, an exit and a round";
    if (!is_struct(_row)) return _shape;
    if (array_length(variable_struct_get_names(_row)) != 3) return _shape;
    if (!variable_struct_exists(_row, "id") || !variable_struct_exists(_row, "exit")
        || !variable_struct_exists(_row, "round")) return _shape;
    if (!is_string(_row.id) || _row.id == "") return "a saved fight exit id is not a name";
    if (string_length(_row.id) > PP_SAVE_MAX_FLAG_CHARS) return "a saved fight exit id is too long";
    if (string_pos(" ", _row.id) > 0) return "a saved fight exit id is not a name";
    if (is_undefined(pp_save_number(_row.exit, PPExit.down, PPExit.turned))) {
        return "a saved fight exit is not one of the three exits";
    }
    if (is_undefined(pp_save_number(_row.round, 0, PP_SAVE_MAX_ROUND))) return "a saved fight exit round is out of range";
    return "";
}

function pp_save_exit_rows_problem(_rows) {
    if (!is_array(_rows)) return "the save fight exits are not a list";
    if (array_length(_rows) > PP_SAVE_MAX_EXIT_ROWS) return "the save records more fight exits than one fight holds";
    for (var i = 0; i < array_length(_rows); i++) {
        var _problem = pp_save_exit_row_problem(_rows[i]);
        if (_problem != "") return _problem;
    }
    return "";
}

/// The whole contract of the file, checked in the order the player would notice it: format first, so an unknown file is
/// refused before any other field is looked at, then the key set, then every id and every number.
function pp_save_validate(_d) {
    // Validation reads the map, spawn, item, power, scene, flag and audio lists, so a data failure is named here rather
    // than crashing inside a lookup.
    if (!is_struct(global.pp_data) || !is_struct(global.pp_data.maps)) return "the data did not load, so no save can be read";
    if (!variable_struct_exists(_d, "format")) return "the save file has no format";
    var _format = pp_save_number(_d.format, -2147483647, 2147483647);
    if (is_undefined(_format)) return "the save format is not a number";
    if (_format != PP_SAVE_FORMAT) {
        return "the save is format " + string(_format) + ", and this build reads format " + string(PP_SAVE_FORMAT);
    }

    var _keys = pp_save_key_list();
    var _names = variable_struct_get_names(_d);
    for (var i = 0; i < array_length(_names); i++) {
        if (!pp_save_strings_have(_keys, _names[i])) return "the save has a field this build does not know: " + string(_names[i]);
    }
    for (var j = 0; j < array_length(_keys); j++) {
        if (!variable_struct_exists(_d, _keys[j])) {
            // The optional key is here so a save written before it existed still loads. Absent means empty.
            if (pp_save_strings_have(pp_save_optional_keys(), _keys[j])) continue;
            return "the save is missing the field " + string(_keys[j]);
        }
    }

    if (!is_string(_d.game_version) || _d.game_version == "") return "the save has no game version";
    if (!is_string(_d.saved_at)) return "the save has no save time";
    if (is_undefined(pp_save_number(_d.play_seconds, 0, PP_SAVE_MAX_PLAY_SECONDS))) return "the play time is out of range";

    if (!is_string(_d.map)) return "the save map is not a name";
    var _map = pp_data_find(global.pp_data.maps.maps, _d.map);
    if (is_undefined(_map)) return "the save names a map this build does not have: " + string(_d.map);
    if (!is_string(_d.spawn)) return "the save spawn is not a name";
    if (!is_struct(_map.spawns) || !variable_struct_exists(_map.spawns, _d.spawn)) {
        return "the save names a spawn point this build does not have: " + string(_d.spawn);
    }
    if (is_undefined(pp_save_number(_d.x, 0, _map.width - 1))) return "the save x is outside the map";
    if (is_undefined(pp_save_number(_d.y, 0, _map.height - 1))) return "the save y is outside the map";

    var _max_hp = pp_save_number(_d.max_hp, 1, PP_SAVE_MAX_HP);
    if (is_undefined(_max_hp)) return "the save max hp is out of range";
    var _hp = pp_save_number(_d.hp, 0, _max_hp);
    if (is_undefined(_hp)) return "the save hp is out of range";

    if (!is_array(_d.powers)) return "the save powers are not a list";
    for (var p = 0; p < array_length(_d.powers); p++) {
        if (!is_string(_d.powers[p])) return "a saved power is not a name";
        if (!variable_struct_exists(global.pp_data.power_by_id, _d.powers[p])) {
            return "the save names a power this build does not have: " + string(_d.powers[p]);
        }
    }

    if (!is_array(_d.items)) return "the save items are not a list";
    for (var t = 0; t < array_length(_d.items); t++) {
        var _bag = _d.items[t];
        if (!is_struct(_bag)) return "a saved item is not a record";
        var _bag_names = variable_struct_get_names(_bag);
        if (array_length(_bag_names) != 2) return "a saved item has fields it should not have";
        if (!variable_struct_exists(_bag, "id") || !variable_struct_exists(_bag, "count")) {
            return "a saved item needs an id and a count";
        }
        if (!is_string(_bag.id)) return "a saved item id is not a name";
        if (!variable_struct_exists(global.pp_data.item_by_id, _bag.id)) {
            return "the save names an item this build does not have: " + string(_bag.id);
        }
        if (is_undefined(pp_save_number(_bag.count, 1, PP_SAVE_MAX_ITEM_COUNT))) return "a saved item count is out of range";
    }

    if (!is_struct(_d.flags)) return "the save flags are not a table";
    var _flag_names = variable_struct_get_names(_d.flags);
    var _scene_ids = [];
    for (var f = 0; f < array_length(_flag_names); f++) {
        var _fname = _flag_names[f];
        if (!pp_save_flag_allowed(_fname)) return "the save carries a flag this build does not know: " + string(_fname);
        if (!pp_save_boolish(_d.flags[$ _fname])) return "the flag " + string(_fname) + " is not true or false";
        var _sf = pp_save_scene_flag_id(_fname);
        if (_sf != "") array_push(_scene_ids, _sf);
    }

    if (!is_struct(_d.counters)) return "the save counters are not a table";
    var _counter_keys = pp_save_counter_keys();
    var _counter_names = variable_struct_get_names(_d.counters);
    if (array_length(_counter_names) != array_length(_counter_keys)) return "the save counters are not the four the route reads";
    for (var c = 0; c < array_length(_counter_names); c++) {
        if (!pp_save_strings_have(_counter_keys, _counter_names[c])) {
            return "the save counters carry a name the route does not read: " + string(_counter_names[c]);
        }
    }
    for (var k = 0; k < array_length(_counter_keys); k++) {
        var _count = pp_save_number(_d.counters[$ _counter_keys[k]], 0, PP_SAVE_MAX_COUNTER);
        if (is_undefined(_count)) return "the counter " + string(_counter_keys[k]) + " is out of range";
    }

    // The last fight's exit rows (spec 10 rule 6). The key is optional, so an older save has none and starts empty.
    if (variable_struct_exists(_d, "fight_exits")) {
        var _exits_problem = pp_save_exit_rows_problem(_d.fight_exits);
        if (_exits_problem != "") return _exits_problem;
    }

    // Gold is optional: a save written before the shop existed carries none and loads with 0.
    if (variable_struct_exists(_d, "gold")) {
        if (is_undefined(pp_save_number(_d.gold, 0, PP_GOLD_MAX))) return "the save gold is out of range";
    }

    // PARTY-INDEPENDENCE: each member's own hp, will and weapon. Optional: an older save has none and is migrated on load.
    if (variable_struct_exists(_d, "party")) {
        var _party_problem = pp_save_party_problem(_d.party);
        if (_party_problem != "") return _party_problem;
    }

    if (!is_array(_d.seen_scenes)) return "the save seen scenes are not a list";
    for (var v = 0; v < array_length(_d.seen_scenes); v++) {
        if (!is_string(_d.seen_scenes[v])) return "a seen scene is not a name";
        if (!variable_struct_exists(global.pp_data.scene_by_id, _d.seen_scenes[v])) {
            return "the save names a scene this build does not have: " + string(_d.seen_scenes[v]);
        }
    }
    // The flags are the record and seen_scenes is the same fact written plainly. Two copies of one fact are only safe
    // when they are checked against each other, which is what the next two loops do.
    for (var a = 0; a < array_length(_scene_ids); a++) {
        if (!pp_save_strings_have(_d.seen_scenes, _scene_ids[a])) {
            return "the save flags and seen scenes disagree about the scene " + string(_scene_ids[a]);
        }
    }
    for (var b = 0; b < array_length(_d.seen_scenes); b++) {
        var _seen_name = "scene_" + string(_d.seen_scenes[b]);
        if (!variable_struct_exists(_d.flags, _seen_name)) {
            return "the save seen scenes and flags disagree about the scene " + string(_d.seen_scenes[b]);
        }
        if (!_d.flags[$ _seen_name]) {
            return "the save seen scenes and flags disagree about the scene " + string(_d.seen_scenes[b]);
        }
    }

    if (!is_string(_d.music)) return "the save music is not a name";
    if (_d.music != "") {
        if (!variable_struct_exists(global.pp_data.audio_by_id, _d.music)) {
            return "the save names music this build does not have: " + string(_d.music);
        }
        var _track = global.pp_data.audio_by_id[$ _d.music];
        if (!is_struct(_track) || !variable_struct_exists(_track, "kind") || _track.kind != "music") {
            return "the save names a sound that is not music: " + string(_d.music);
        }
    }

    return "";
}

// ---------------------------------------------------------------------------------------------------------------
// The snapshot

/// The spawn name a save may carry. A scene that moves the walker to another map (the Percy kill and spare endings do)
/// sets world.spawn_name to "", and validation refuses a spawn the map does not have, so the file read back as
/// DAMAGED. The saved tile is what a load restores; the spawn is only the fallback, so any real spawn of the map will do:
/// the named one, else "start", else the first one the map lists.
function pp_save_spawn_name(_w) {
    var _spawns = _w.map.spawns;
    var _name = _w.spawn_name;
    if (is_string(_name) && is_struct(_spawns) && variable_struct_exists(_spawns, _name)) return _name;
    if (is_struct(_spawns) && variable_struct_exists(_spawns, "start")) return "start";
    if (is_struct(_spawns)) {
        var _names = variable_struct_get_names(_spawns);
        if (array_length(_names) > 0) return _names[0];
    }
    return "";
}

/// The live game as a save document, or undefined when there is no world to save. Nothing here reads the clock for
/// gameplay, and nothing stores a route name: counters and flags only (spec 10). The ledger's story stage is not in the
/// document either: spec 10 records the four counters and the flags and nothing else, so the stage stays memory only
/// until a spec says a save carries it.
function pp_save_snapshot() {
    var _w = global.pp.world;
    if (is_undefined(_w) || !is_struct(_w)) return undefined;
    var _ledger = global.pp_ledger;
    var _party = global.pp_data.party.characters[0];
    var _max_hp = _party.max_hp;
    var _hp = _max_hp;
    if (variable_struct_exists(_ledger, "hp")) _hp = clamp(_ledger.hp, 0, _max_hp);

    return {
        format: PP_SAVE_FORMAT,
        game_version: PP_SAVE_GAME_VERSION,
        saved_at: date_datetime_string(date_current_datetime()),
        play_seconds: floor(global.pp.save.ticks / PP_STEPS_PER_SECOND),
        map: _w.map.id,
        spawn: pp_save_spawn_name(_w),
        x: _w.hero.tx,
        y: _w.hero.ty,
        hp: _hp,
        max_hp: _max_hp,
        powers: pp_save_snapshot_powers(_ledger),
        items: pp_save_snapshot_items(_ledger, _party),
        flags: pp_save_snapshot_flags(_ledger),
        counters: {
            bosses_killed: _ledger.counters.bosses_killed,
            bosses_spared: _ledger.counters.bosses_spared,
            regulars_killed: _ledger.counters.regulars_killed,
            regulars_spared: _ledger.counters.regulars_spared
        },
        fight_exits: pp_save_snapshot_exits(_ledger),
        gold: pp_ledger_gold(_ledger),
        party: pp_save_snapshot_party(_ledger),
        seen_scenes: pp_save_snapshot_scenes(_ledger),
        music: _w.music
    };
}

/// The member ids party.json knows (the `member` of each characters row, else its id).
function pp_save_party_ids() {
    var _out = [];
    var _rows = global.pp_data.party.characters;
    for (var i = 0; i < array_length(_rows); i++) {
        array_push(_out, variable_struct_exists(_rows[i], "member") ? string(_rows[i].member) : string(_rows[i].id));
    }
    return _out;
}

/// "" when the party rows are sound, else the first problem. Ids are known and unique, numbers in range, will not above
/// its max, hp not above max_hp, weapon "" or a weapon row of the item data.
function pp_save_party_problem(_rows) {
    if (!is_array(_rows)) return "the save party is not a list";
    if (array_length(_rows) > 8) return "the save party has too many members";
    var _ids = pp_save_party_ids();
    var _seen = [];
    for (var i = 0; i < array_length(_rows); i++) {
        var _r = _rows[i];
        if (!is_struct(_r)) return "a save party row is not a table";
        var _need = ["id", "hp", "max_hp", "will", "will_max", "weapon"];
        for (var n = 0; n < array_length(_need); n++) {
            if (!variable_struct_exists(_r, _need[n])) return "a save party row is missing " + _need[n];
        }
        if (!is_string(_r.id) || !pp_save_strings_have(_ids, _r.id)) return "the save names a party member this build does not have: " + string(_r.id);
        if (pp_save_strings_have(_seen, _r.id)) return "the save lists a party member twice: " + string(_r.id);
        array_push(_seen, _r.id);
        var _max = pp_save_number(_r.max_hp, 1, PP_SAVE_MAX_HP);
        if (is_undefined(_max)) return "the party max hp of " + _r.id + " is out of range";
        if (is_undefined(pp_save_number(_r.hp, 0, _max))) return "the party hp of " + _r.id + " is out of range";
        var _wmax = pp_save_number(_r.will_max, 1, 99);
        if (is_undefined(_wmax)) return "the party max will of " + _r.id + " is out of range";
        if (is_undefined(pp_save_number(_r.will, 0, _wmax))) return "the party will of " + _r.id + " is out of range";
        if (!is_string(_r.weapon)) return "the party weapon of " + _r.id + " is not a name";
        if (_r.weapon != "" && !variable_struct_exists(global.pp_data.item_by_id, _r.weapon)) return "the party weapon of " + _r.id + " is not an item this build has";
    }
    return "";
}

/// One row per joined member, from the ledger: hp, will and the weapon they hold now.
function pp_save_snapshot_party(_ledger) {
    var _out = [];
    pp_equip_enforce(_ledger, "", "write fix");
    var _rows = global.pp_data.party.characters;
    for (var i = 0; i < array_length(_rows); i++) {
        var _c = _rows[i];
        var _id = variable_struct_exists(_c, "member") ? string(_c.member) : string(_c.id);
        if (!pp_party_member_joined(_id)) continue;
        var _st = pp_party_state(_ledger, _id);
        var _will = (is_struct(_st) && variable_struct_exists(_st, "will")) ? clamp(_st.will, 0, _c.will_max) : _c.will_max;
        var _w = pp_equip_current(_id);
        array_push(_out, { id: _id, hp: pp_party_member_hp(_ledger, _id, _c.max_hp), max_hp: _c.max_hp,
                           will: _will, will_max: _c.will_max, weapon: is_undefined(_w) ? "" : string(_w.id),
                           effects: (is_struct(_st) && variable_struct_exists(_st, "effects") && is_array(_st.effects)) ? pp_battle_effects_to_record(_st.effects) : [] });
    }
    return _out;
}

/// Migration for a save with no party key (written before this build): the lead takes the old single hp and the weapon the
/// shared equip flags named, every other member starts at full from data with the default weapon.
function pp_save_migrate_party(_ledger, _hp) {
    var _lead = pp_party_lead_id();
    var _c = pp_party_character(_lead);
    _ledger.members = {};
    var _st = { hp: clamp(_hp, 0, _c.max_hp), max_hp: _c.max_hp, will: _c.will_max, will_max: _c.will_max };
    var _w = pp_equip_flag_weapon(_ledger, _lead);
    if (_w != "") _st.weapon = _w;
    _ledger.members[$ _lead] = _st;
    return _ledger;
}

/// The last fight's exit rows, as an id, an exit number and a round (spec 10 rule 6). The fight verdict is not written:
/// it is a function of these rows, so it is recomputed on load rather than kept as a second copy that could disagree.
function pp_save_snapshot_exits(_ledger) {
    var _out = [];
    if (!variable_struct_exists(_ledger, "exits") || !is_array(_ledger.exits)) return _out;
    for (var i = 0; i < array_length(_ledger.exits); i++) {
        var _row = _ledger.exits[i];
        if (!is_struct(_row)) continue;
        array_push(_out, { id: _row.id, exit: _row.exit, round: _row.round });
    }
    return _out;
}

/// Power ids only. The full row is rebuilt from data on load, so a balance change lands on the next load instead of
/// being frozen into every old save.
function pp_save_snapshot_powers(_ledger) {
    var _out = [];
    if (!variable_struct_exists(_ledger, "powers") || !is_array(_ledger.powers)) return _out;
    for (var i = 0; i < array_length(_ledger.powers); i++) {
        var _power = _ledger.powers[i];
        if (is_struct(_power) && variable_struct_exists(_power, "id")) array_push(_out, _power.id);
    }
    return _out;
}

/// Item ids with a count, collapsed from the one record per copy the battle uses. A fresh run records the party's
/// starting items, which is the inventory the player actually has before the first fight.
function pp_save_snapshot_items(_ledger, _party) {
    var _bags = [];
    var _source = [];
    if (variable_struct_exists(_ledger, "items") && is_array(_ledger.items) && array_length(_ledger.items) > 0) {
        _source = _ledger.items;
    } else if (variable_struct_exists(_party, "starting_items")) {
        _source = _party.starting_items;
    }
    for (var i = 0; i < array_length(_source); i++) {
        var _row = _source[i];
        if (!is_struct(_row) || !variable_struct_exists(_row, "id")) continue;
        var _found = -1;
        for (var j = 0; j < array_length(_bags); j++) {
            if (_bags[j].id == _row.id) _found = j;
        }
        if (_found >= 0) {
            _bags[_found].count += variable_struct_exists(_row, "count") ? _row.count : 1;
        } else {
            array_push(_bags, { id: _row.id, count: variable_struct_exists(_row, "count") ? _row.count : 1 });
        }
    }
    return _bags;
}

function pp_save_snapshot_flags(_ledger) {
    var _out = {};
    if (!is_struct(_ledger.flags)) return _out;
    var _names = variable_struct_get_names(_ledger.flags);
    for (var i = 0; i < array_length(_names); i++) {
        // Only the flags that are set are written. A false flag is the absence of a flag, in the ledger and here.
        if (_ledger.flags[$ _names[i]]) _out[$ _names[i]] = true;
    }
    return _out;
}

/// The scene flags written plainly, for a reader of the file. On load the flags are the record and this list is checked
/// against them, so the pair can never drift silently.
function pp_save_snapshot_scenes(_ledger) {
    var _out = [];
    if (!is_struct(_ledger.flags)) return _out;
    var _names = variable_struct_get_names(_ledger.flags);
    for (var i = 0; i < array_length(_names); i++) {
        var _scene = pp_save_scene_flag_id(_names[i]);
        if (_scene != "" && _ledger.flags[$ _names[i]]) array_push(_out, _scene);
    }
    return _out;
}

// ---------------------------------------------------------------------------------------------------------------
// Applying a validated save

/// Put a validated save back into the live game. Nothing is applied until the whole document has passed validation, so
/// a failed load leaves the run, and the file, exactly as they were (spec 11 rule 3).
function pp_save_apply() {
    var _s = global.pp.save;
    if (!pp_save_ready()) return false;
    var _d = _s.data;

    var _ledger = pp_ledger_new();
    _ledger.counters = {
        bosses_killed: _d.counters.bosses_killed,
        bosses_spared: _d.counters.bosses_spared,
        regulars_killed: _d.counters.regulars_killed,
        regulars_spared: _d.counters.regulars_spared
    };
    var _flag_names = variable_struct_get_names(_d.flags);
    for (var i = 0; i < array_length(_flag_names); i++) {
        var _name = _flag_names[i];
        _ledger.flags[$ _name] = (_d.flags[$ _name] != 0);
    }
    _ledger.hp = _d.hp;
    // PARTY-INDEPENDENCE: per member records come back as saved; an older save is migrated from its single hp and flags.
    if (variable_struct_exists(_d, "party")) {
        _ledger.members = {};
        for (var pm = 0; pm < array_length(_d.party); pm++) {
            var _pr = _d.party[pm];
            var _rec = { hp: _pr.hp, max_hp: _pr.max_hp, will: _pr.will, will_max: _pr.will_max };
            if (_pr.weapon != "") _rec.weapon = _pr.weapon;
            // PHASE M: optional; an older save has no effects and starts clean.
            _rec.effects = (variable_struct_exists(_pr, "effects") && is_array(_pr.effects)) ? _pr.effects : [];
            _ledger.members[$ _pr.id] = _rec;
            if (_pr.id == pp_party_lead_id()) _ledger.hp = _pr.hp;
        }
    } else {
        pp_save_migrate_party(_ledger, _d.hp);
    }
    // BUG FIX 2026-12-12 (Percy and Zander both holding dad's good knife): whatever the save recorded, no member holds a weapon
    // they cannot wield and no unique weapon is held twice. The one rule is pp_equip_resolve; a change is logged.
    pp_equip_enforce(_ledger, "", "load slot " + string(_s.io_slot));
    // Old saves have no gold key and start with 0.
    _ledger.gold = variable_struct_exists(_d, "gold") ? _d.gold : 0;

    // The last fight's rows come back, and the verdict is recomputed from them by the ledger's own rule, so a loaded
    // ledger reads exactly like the one that was saved (spec 10 rule 6). A save written before the rows existed has
    // none, which is an empty record and a quiet verdict, not an error.
    _ledger.exits = [];
    _ledger.verdict = PPFightVerdict.quiet;
    if (variable_struct_exists(_d, "fight_exits")) {
        for (var e = 0; e < array_length(_d.fight_exits); e++) {
            var _exit_row = _d.fight_exits[e];
            array_push(_ledger.exits, { id: _exit_row.id, exit: _exit_row.exit, round: _exit_row.round });
        }
        _ledger.verdict = pp_ledger_verdict_of(_ledger.exits);
    }

    var _powers = [];
    for (var p = 0; p < array_length(_d.powers); p++) {
        var _power = global.pp_data.power_by_id[$ _d.powers[p]];
        if (!is_undefined(_power)) array_push(_powers, _power);
    }
    _ledger.powers = _powers;

    var _items = [];
    for (var t = 0; t < array_length(_d.items); t++) {
        var _bag = _d.items[t];
        var _row = global.pp_data.item_by_id[$ _bag.id];
        if (is_undefined(_row)) continue;
        for (var n = 0; n < _bag.count; n++) {
            // The whole data row, as pp_battle_start_items does: the ITEM handler reads kind, use_lines and the effect
            // fields off it, and the shop's non-heal items have no `heal` field to copy.
            array_push(_items, _row);
        }
    }
    _ledger.items = _items;
    global.pp_ledger = _ledger;
    global.pp_heat = { kills: pp_ledger_civilian_kills(_ledger), calm: 0 };

    _s.ticks = _d.play_seconds * PP_STEPS_PER_SECOND;

    // PHASE Q: the calm is a state of the map, not only a flag. Re-derive the latches from the loaded ledger first (a save written one tick
    // before world_calm latched still has all_encounters_killed and Percy resolved), so pp_overworld_new builds the calm quay at once.
    pp_calm_evaluate();
    pp_save_log("load slot " + string(_s.slot) + " saved " + string(_d.saved_at) + " map " + string(_d.map) + " calm " + string(pp_world_calm()));
    var _world = pp_overworld_new(_d.map, _d.spawn);
    if (is_undefined(_world)) {
        pp_save_log("load FAILED: the saved map did not load");
        pp_save_fail("the saved map did not load");
        return false;
    }
    // A load lands on the map the save was taken on, at the state it recorded, so the entry is not written back
    // (spec 11 rule 5). The arm pp_overworld_new set for this entry is dropped here.
    pp_save_autosave_cancel();
    // The saved tile is the save point the player stood on, and the story flags are back by now, so a tile that was
    // gated when the save was written is walkable again here. Anywhere else, the named spawn is the honest fallback.
    if (pp_map_walkable(_world.map, _d.x, _d.y)) {
        _world.hero = pp_overworld_hero(_d.x, _d.y);
    }
    _world.music = _d.music;
    pp_overworld_camera_follow(_world);
    global.pp.world = _world;

    _s.state = PPSaveState.idle;
    _s.data = undefined;
    _s.note = "";
    _s.error = "";
    pp_app_request(PPMode.overworld, { resumed: true });
    return true;
}

// ---------------------------------------------------------------------------------------------------------------
// The panel on screen (spec 11: the panel shows for at least 20 steps, and the game does not freeze)

function pp_save_panel_step() {
    var _s = global.pp.save;
    if (is_undefined(_s)) return false;
    if (_s.panel < 100000) _s.panel += 1;
    // A title scan moves to its next slot (or finishes) on the step after an event put the state at an end.
    pp_save_scan_after();
    return true;
}

function pp_save_panel_text() {
    var _s = global.pp.save;
    if (is_undefined(_s)) return "";
    // A save the player did not ask for shows nothing (spec 11 rule 4, the card's "silent"). A failure is the one
    // exception: a save that did not happen and says nothing is the silence that costs the player.
    if (_s.silent && _s.state != PPSaveState.failed) return "";
    if (_s.state == PPSaveState.reading || _s.state == PPSaveState.retrying) return "Loading";
    if (_s.state == PPSaveState.backing || _s.state == PPSaveState.backing_write || _s.state == PPSaveState.writing) {
        return "Saving";
    }
    // The transfer can finish inside one frame; the panel still holds for the shortest readable time (spec 11 numbers).
    if (_s.state == PPSaveState.saved && _s.panel < PP_SAVE_PANEL_STEPS) return "Saving";
    if (_s.state == PPSaveState.failed && _s.panel < PP_SAVE_ERROR_STEPS) return _s.error;
    if (_s.state == PPSaveState.saved && _s.error != "" && _s.panel < PP_SAVE_ERROR_STEPS) return _s.error;
    return "";
}

function pp_save_draw_panel() {
    // The title has its own plain lines, so the panel belongs to the modes under it, never over the boot card.
    if (pp_app_mode() == PPMode.boot) return false;
    var _text = pp_save_panel_text();
    if (_text == "") return false;
    draw_set_colour(pp_role_colour("paper"));
    draw_rectangle(48, 92, PP_FRAME_W - 49, 148, false);
    draw_set_colour(pp_role_colour("ink"));
    draw_rectangle(48, 92, PP_FRAME_W - 49, 148, true);
    // Card BATTLE-FONT-WIRE: the panel's sentence is the sheet's glyphs, centred and wrapped to the panel's inside.
    // x 48 to x 207 leaves 159 px, so the old draw_text_ext width of PP_FRAME_W - 112 (144 px) is 18 characters, and
    // three rows at the 10 px pitch still end above the panel's bottom edge at y 148.
    pp_font_draw_wrapped_centre(_text, PP_FRAME_W * 0.5, 101, pp_font_cols(PP_FRAME_W - 112), 10, 1);
    return true;
}


// ---------------------------------------------------------------------------------------------------------------
// Diagnostics and repair before write (2026-12-12: a save after Percy read back DAMAGED and the cause was never shown)

/// The ONE name builder for every file this game writes into its save area. GameMaker prefixes the save area itself
/// (%LOCALAPPDATA%\<game id>), so a name must be relative: an absolute path (game_save_id, working_directory or an
/// environment variable plus a name) is prefixed a second time and the file lands in a nested copy of the profile path
/// (seen on the laptop, 2026-12-12). Anything that looks absolute is cut down to its last segment.
function pp_save_area_path(_name) {
    var _n = string_replace_all(string(_name), "\\", "/");
    if (string_pos(":", _n) > 0 || string_char_at(_n, 1) == "/") {
        var _last = string_last_pos("/", _n);
        if (_last > 0) _n = string_copy(_n, _last + 1, string_length(_n) - _last);
        _n = string_replace_all(_n, ":", "");
    }
    return _n;
}

/// Append one line to pp_save_reject.log in the save area. Never throws, never stops play. (The second copy next to
/// the exe was removed: it went through working_directory, an absolute path, and landed in a nested folder.)
function pp_save_reject_log(_where, _reason) {
    var _line = date_datetime_string(date_current_datetime()) + " | " + string(_where) + " | " + string(_reason);
    var _paths = [pp_save_area_path("pp_save_reject.log")];
    for (var i = 0; i < array_length(_paths); i++) {
        try {
            var _f = file_text_open_append(_paths[i]);
            if (_f >= 0) {
                file_text_write_string(_f, _line);
                file_text_writeln(_f);
                file_text_close(_f);
            }
        } catch (_err) {
        }
    }
    show_debug_message("PP: save rejected, " + string(_where) + ": " + string(_reason));
}

/// The short reason a slot was refused, for the slot screen under the DAMAGED label. "" when the slot is not damaged.
function pp_save_slot_reason(_slot) {
    var _s = global.pp.save;
    if (is_undefined(_s) || !is_struct(_s) || _slot < 1 || _slot > PP_SAVE_SLOTS) return "";
    var _e = _s.cache[_slot - 1];
    if (!is_struct(_e) || _e.state == PPSaveState.absent || _e.state == PPSaveState.ready) return "";
    var _r = string(_e.error);
    if (_r == "") _r = "unknown";
    return _r;
}

/// Make the document the validator accepts before it is written, so a stray value can never turn a save into a file the
/// loader refuses. Every change is logged by name. A document that still fails afterwards is logged with the rule.
function pp_save_repair(_d, _why) {
    var _notes = [];
    try {
        var _map = pp_data_find(global.pp_data.maps.maps, _d.map);
        if (is_undefined(_map)) { pp_save_reject_log("write " + _why, "map not in data: " + string(_d.map)); return false; }
        var _num = function(_v, _lo, _hi, _def) {
            if (!is_numeric(_v) || is_nan(_v) || _v == infinity || _v == -infinity) return _def;
            return clamp(floor(_v), _lo, _hi);
        };
        var _checks = [["x", 0, _map.width - 1, 0], ["y", 0, _map.height - 1, 0], ["max_hp", 1, PP_SAVE_MAX_HP, 20],
                       ["play_seconds", 0, PP_SAVE_MAX_PLAY_SECONDS, 0], ["gold", 0, PP_GOLD_MAX, 0]];
        for (var i = 0; i < array_length(_checks); i++) {
            var _c = _checks[i];
            var _fixed = _num(_d[$ _c[0]], _c[1], _c[2], _c[3]);
            if (_fixed != _d[$ _c[0]]) { array_push(_notes, _c[0] + " " + string(_d[$ _c[0]]) + " to " + string(_fixed)); _d[$ _c[0]] = _fixed; }
        }
        var _hp = _num(_d.hp, 0, _d.max_hp, _d.max_hp);
        if (_hp != _d.hp) { array_push(_notes, "hp " + string(_d.hp) + " to " + string(_hp)); _d.hp = _hp; }
        if (!is_string(_d.spawn) || !variable_struct_exists(_map.spawns, _d.spawn)) {
            array_push(_notes, "spawn " + string(_d.spawn));
            var _sn = variable_struct_get_names(_map.spawns);
            _d.spawn = variable_struct_exists(_map.spawns, "start") ? "start" : _sn[0];
        }
        var _ck = pp_save_counter_keys();
        for (var k = 0; k < array_length(_ck); k++) {
            var _cv = _num(_d.counters[$ _ck[k]], 0, PP_SAVE_MAX_COUNTER, 0);
            if (_cv != _d.counters[$ _ck[k]]) { array_push(_notes, "counter " + _ck[k]); _d.counters[$ _ck[k]] = _cv; }
        }
        var _powers = [];
        for (var p = 0; p < array_length(_d.powers); p++) {
            if (is_string(_d.powers[p]) && variable_struct_exists(global.pp_data.power_by_id, _d.powers[p])) array_push(_powers, _d.powers[p]);
            else array_push(_notes, "power " + string(_d.powers[p]));
        }
        _d.powers = _powers;
        var _items = [];
        for (var t = 0; t < array_length(_d.items); t++) {
            var _b = _d.items[t];
            if (is_string(_b.id) && variable_struct_exists(global.pp_data.item_by_id, _b.id)) {
                array_push(_items, { id: _b.id, count: _num(_b.count, 1, PP_SAVE_MAX_ITEM_COUNT, 1) });
            } else array_push(_notes, "item " + string(_b.id));
        }
        _d.items = _items;
        var _flags = {};
        var _scenes = [];
        var _fn = variable_struct_get_names(_d.flags);
        for (var f = 0; f < array_length(_fn); f++) {
            if (!pp_save_flag_allowed(_fn[f]) || !pp_save_boolish(_d.flags[$ _fn[f]])) { array_push(_notes, "flag " + string(_fn[f])); continue; }
            _flags[$ _fn[f]] = _d.flags[$ _fn[f]];
            var _sf = pp_save_scene_flag_id(_fn[f]);
            if (_sf != "") array_push(_scenes, _sf);
        }
        _d.flags = _flags;
        _d.seen_scenes = _scenes;
        var _rows = [];
        for (var e = 0; e < array_length(_d.fight_exits) && e < PP_SAVE_MAX_EXIT_ROWS; e++) {
            var _r = _d.fight_exits[e];
            if (is_struct(_r) && variable_struct_exists(_r, "round") && !is_numeric(_r.round)) _r.round = 0;
            if (pp_save_exit_row_problem(_r) == "") array_push(_rows, _r);
            else array_push(_notes, "exit row " + string(e) + ": " + pp_save_exit_row_problem(_r));
        }
        _d.fight_exits = _rows;
        if (!is_string(_d.music) || (_d.music != "" && (!variable_struct_exists(global.pp_data.audio_by_id, _d.music)
            || audio_kind_not_music(_d.music)))) { array_push(_notes, "music " + string(_d.music)); _d.music = ""; }
        if (variable_struct_exists(_d, "party")) {
            var _prow = [];
            var _pids = pp_save_party_ids();
            var _pseen = [];
            if (is_array(_d.party)) {
                for (var pr = 0; pr < array_length(_d.party) && pr < 8; pr++) {
                    var _x = _d.party[pr];
                    if (!is_struct(_x) || !variable_struct_exists(_x, "id") || !is_string(_x.id) || !pp_save_strings_have(_pids, _x.id)
                        || pp_save_strings_have(_pseen, _x.id)) { array_push(_notes, "party row " + string(pr)); continue; }
                    array_push(_pseen, _x.id);
                    var _pc = pp_party_character(_x.id);
                    var _mx = _num(variable_struct_exists(_x, "max_hp") ? _x.max_hp : undefined, 1, PP_SAVE_MAX_HP, _pc.max_hp);
                    var _wx = _num(variable_struct_exists(_x, "will_max") ? _x.will_max : undefined, 1, 99, _pc.will_max);
                    var _wp = (variable_struct_exists(_x, "weapon") && is_string(_x.weapon) && variable_struct_exists(global.pp_data.item_by_id, _x.weapon)) ? _x.weapon : "";
                    array_push(_prow, { id: _x.id, hp: _num(variable_struct_exists(_x, "hp") ? _x.hp : undefined, 0, _mx, _mx), max_hp: _mx,
                                        will: _num(variable_struct_exists(_x, "will") ? _x.will : undefined, 0, _wx, _wx), will_max: _wx, weapon: _wp });
                }
            } else array_push(_notes, "party list");
            // The same ownership rule as the loader, on the document, so a bad file is repaired before it is written.
            if (is_struct(_d.flags)) {
                var _own_notes = pp_equip_resolve(_prow, _d.flags);
                for (var on = 0; on < array_length(_own_notes); on++) array_push(_notes, "equip ownership: " + string(_own_notes[on]));
            }
            _d.party = _prow;
        }
        // The round trip through text is what the loader sees: numbers come back as reals, so validate that copy.
        var _problem = pp_save_validate(json_parse(json_stringify(_d)));
        if (_problem != "") array_push(_notes, "STILL REJECTED: " + _problem);
    } catch (_err) {
        array_push(_notes, "repair failed: " + string(_err.message));
    }
    if (array_length(_notes) > 0) {
        var _txt = "";
        for (var n = 0; n < array_length(_notes); n++) _txt += (n > 0 ? "; " : "") + string(_notes[n]);
        pp_save_reject_log("write " + _why + " repaired", _txt);
        // A repair means the save document was wrong before the write. It is a safety net, not a normal step.
        show_debug_message("PP: !!! SAVE REPAIR FIRED, this is a bug in whatever built the document: " + _txt);
    }
    return true;
}

function audio_kind_not_music(_id) {
    var _tr = global.pp_data.audio_by_id[$ _id];
    return !is_struct(_tr) || !variable_struct_exists(_tr, "kind") || _tr.kind != "music";
}
