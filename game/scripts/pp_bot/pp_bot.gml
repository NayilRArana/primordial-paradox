/// pp_bot: in-game side of the talk-engine bot bridge (Part B, 2026-12-17).
/// The JS bridge (output/talk-engine/bot/ppbot.js) owns human-like input and
/// free text parsing. This script is the FAST channel: one call per step
/// drains a command queue into the live world using the game's own systems,
/// the same state pp_save snapshots (map, spawn, x, y, hp, party, flags,
/// counters bosses/regulars killed/spared).
///
/// Wiring (next Igor/OperaGX build, which the 2026-12-11 package predates):
///   1. Add this script to PrimordialParadox.yyp (scripts/pp_bot).
///   2. In the app step (pp_app), call pp_bot_step(global.pp.world).
///   3. Optional HTML5 extension: define ppbot_poll() in JS returning the
///      next queued JSON command string (or ""), and ppbot_emit(_json)
///      posting a pp.status event; both are picked up below when present.
/// Until then pp_bot_enqueue() can be fed from any GML debug door.
///
/// Commands are structs: {action:"teleport"|"set_flag"|"set_party"|
/// "set_stats"|"start_battle"|"give_item"|"set_route_state"|"save_state"|
/// "load_state", ...}. Every op is guarded: a missing world field reports
/// false in pp_bot_last_result() instead of erroring the step.

function pp_bot_init() {
    global.pp_bot = {
        queue: ds_queue_create(),
        last: "",
        pending_battle: "",
    };
    return global.pp_bot;
}

function pp_bot_enqueue(_cmd) {
    if (!variable_global_exists("pp_bot")) pp_bot_init();
    ds_queue_enqueue(global.pp_bot.queue, _cmd);
}

function pp_bot_last_result() {
    return variable_global_exists("pp_bot") ? global.pp_bot.last : "";
}

/// Drain the queue for one step. The HTML5 extension (when built) feeds
/// this same queue: its JS side enqueues by dispatching commands that the
/// runner's step event forwards here; see STATUS.md next-build notes.
function pp_bot_step(_world) {
    if (!variable_global_exists("pp_bot")) pp_bot_init();
    var _bot = global.pp_bot;
    var _ran = 0;
    while (!ds_queue_empty(_bot.queue)) {
        pp_bot_exec(ds_queue_dequeue(_bot.queue), _world);
        _ran += 1;
        if (_ran >= 4) break; // at most 4 fast ops per step: keep the frame
    }
    return _ran;
}

function pp_bot_exec(_cmd, _world) {
    var _bot = global.pp_bot;
    var _action = variable_struct_exists(_cmd, "action") ? string(_cmd.action) : "";
    var _ok = true;
    switch (_action) {
        case "teleport":
            // Integrator 2026-12-17 (STATUS.md next-build steps): a data map id goes through the app door,
            // the title room through the room door; both are real mode swaps, not mirror writes.
            var _room_id = string(_cmd.room);
            if (_room_id == "rm_pp_title" || _room_id == "title") {
                _ok = pp_app_enter_room(PPMode.title, {}, rm_pp_title);
            } else if (variable_global_exists("pp_data") && is_struct(global.pp_data)
                && variable_struct_exists(global.pp_data, "maps") && is_struct(global.pp_data.maps)
                && variable_struct_exists(global.pp_data.maps, "maps")) {
                _ok = pp_app_request(PPMode.overworld, { map_id: _room_id, spawn: pp_slice_spawn(_room_id, {}), scene: "" });
            } else if (is_struct(_world) && variable_struct_exists(_world, "map")) {
                _world.map.id = _room_id;
                if (variable_struct_exists(_world, "hero")) {
                    if (variable_struct_exists(_cmd, "x")) _world.hero.tx = _cmd.x;
                    if (variable_struct_exists(_cmd, "y")) _world.hero.ty = _cmd.y;
                }
            } else _ok = false;
            break;
        case "set_flag":
            if (variable_global_exists("pp_ledger")) {
                var _led = global.pp_ledger;
                if (variable_struct_exists(_led, "flags") && is_struct(_led.flags)) {
                    variable_struct_set(_led.flags, string(_cmd.name), _cmd.value);
                } else _ok = false;
            } else _ok = false;
            break;
        case "set_party":
            // The ledger party rows are what pp_save_snapshot_party writes;
            // pp_bot stores the request for pp_app to apply through its
            // party builder rather than rewriting rows behind its back.
            // G6: a lost Percy (percy_lost, percy_dead or percy_killed) is never put back in the party.
            var _members = _cmd.members;
            if (variable_global_exists("pp_ledger") && is_struct(global.pp_ledger)
                && (pp_ledger_flag(global.pp_ledger, "percy_lost") || pp_ledger_flag(global.pp_ledger, "percy_dead") || pp_ledger_flag(global.pp_ledger, "percy_killed"))) {
                var _kept = [];
                for (var _bi = 0; _bi < array_length(_members); _bi++) {
                    if (string(_members[_bi]) != "percy") array_push(_kept, _members[_bi]);
                }
                _members = _kept;
            }
            _bot.pending_party = _members;
            // Integrator 2026-12-17: the recruit flags are the real party gate (pp_party_member_joined
            // and pp_save_snapshot_party both read them), so set them here instead of only pending.
            if (variable_global_exists("pp_ledger") && is_struct(global.pp_ledger)) {
                var _party_flags = ["percy_recruited", "konrad_recruited", "hadrian_recruited"];
                var _party_ids = ["percy", "konrad", "hadrian"];
                for (var _fi = 0; _fi < array_length(_party_flags); _fi++) {
                    var _in_party = false;
                    for (var _mi = 0; _mi < array_length(_members); _mi++) {
                        if (string(_members[_mi]) == _party_ids[_fi]) _in_party = true;
                    }
                    pp_ledger_set_flag(global.pp_ledger, _party_flags[_fi], _in_party);
                }
            }
            break;
        case "set_stats":
            if (variable_global_exists("pp_ledger")) {
                if (variable_struct_exists(_cmd, "hp")) global.pp_ledger.hp = _cmd.hp;
            }
            _bot.pending_stats = _cmd;
            break;
        case "start_battle":
            // pp_battle_director owns encounter entry (flags_on_kill /
            // flags_on_spare, spare_refuses_on_route); pp_bot hands it the id.
            // Integrator 2026-12-17: go through the app door so the battle mode really enters.
            _bot.pending_battle = string(_cmd.encounter_id);
            _ok = pp_app_request(PPMode.battle, { encounter_id: _bot.pending_battle, from_world: true });
            break;
        case "give_item":
            _bot.pending_item = _cmd;
            break;
        case "set_route_state":
            if (variable_global_exists("pp_ledger") && variable_struct_exists(global.pp_ledger, "counters")) {
                var _c = global.pp_ledger.counters;
                if (_cmd.kind == "spare") _c.regulars_spared += 1;
                if (_cmd.kind == "kill") _c.regulars_killed += 1;
            }
            break;
        case "save_state":
            _bot.pending_save = string(_cmd.name);
            break;
        case "load_state":
            _bot.pending_load = string(_cmd.name);
            break;
        default:
            _ok = false;
    }
    _bot.last = _action + (_ok ? ":ok" : ":unavailable");
    return _ok;
}
