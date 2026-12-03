"""Calm world patch (2026-11-30): maps, schema and GML hooks. Idempotent by assertion: run once on the .bak-20261130-calm
state (it refuses to double apply)."""
import json
G = 'game/scripts/'


def edit(p, pairs):
    b = open(p, 'rb').read().decode(); nl = '\r\n' if '\r\n' in b else '\n'
    t = b.replace('\r\n', '\n')
    for o, n in pairs:
        assert t.count(o) == 1, (p, o[:60], t.count(o)); t = t.replace(o, n)
    open(p, 'wb').write(t.replace('\n', nl).encode())


p = 'data/maps/all.json'; b = open(p, 'rb').read().decode(); nl = '\r\n' if '\r\n' in b else '\n'
m = json.loads(b)
q = [x for x in m['maps'] if x['id'] == 'southampton_town_quay'][0]
for t in q['triggers']:
    if t['id'] == 'quay_bridge_wind': t['calm'] = 'off'
for a in q['actors']:
    if a['id'] in ('morgan', 'percy'): a['calm_hide'] = True
q['triggers'] = [t for t in q['triggers'] if t.get('marker_kind') != 'pedestrian']
spots = [(10, 9), (36, 9), (8, 18), (34, 18), (14, 20), (30, 20), (10, 29), (20, 17)]
for i, (x, y) in enumerate(spots):
    assert q['collision'][y][x] == '0' and q['tile_legend'][q['tiles'][y][x]] == 'floor', (x, y)
    q['triggers'].append({"x": x, "y": y, "kind": "marker", "id": "walk_soton_student", "once": False, "condition": "", "marker_kind": "pedestrian", "calm": "only", "look": i % 7})
q['actors'] = [a for a in q['actors'] if a['id'] != 'bloke_bins']
dx, dy = 41, 18
assert q['collision'][dy][dx] == '0' and q['tile_legend'][q['tiles'][dy][dx]] == 'floor'
q['actors'].append({"id": "bloke_bins", "x": dx, "y": dy, "facing": "left", "kind": "dealer", "dialogue": "quay_bloke_idle", "calm_only": True, "shop": "bloke_by_the_bins"})
open(p, 'wb').write((json.dumps(m, indent=2) + '\n').replace('\n', nl).encode())
p = 'data/schemas/maps.schema.json'; b = open(p, 'rb').read().decode(); nl = '\r\n' if '\r\n' in b else '\n'
old = '"calm_hide": {'
assert b.count(old) >= 1 and '"calm_only"' not in b
b = b.replace(old, '"calm_only": { "type": "boolean", "description": "True: the actor is placed only once all_encounters_killed is set (the dealer)." },' + nl + '        "shop": { "type": "string", "minLength": 1, "description": "A shop id in data/shop.json this actor opens on confirm (location may be empty)." },' + nl + '        ' + old, 1)
open(p, 'wb').write(b.encode())
edit(G + 'pp_ledger/pp_ledger.gml', [("/// A power row is usable when it names no unlock_flag", """/// The calm quay (Nayil 2026-11-30): true once the player has killed every counted encounter (flag all_encounters_killed).
/// No storm, no navy hurricane dressing; random pedestrians become the encounters. Not set when only Percy dies.
function pp_world_calm() {
    if (!variable_global_exists("pp_ledger") || !is_struct(global.pp_ledger)) return false;
    return pp_ledger_flag(global.pp_ledger, "all_encounters_killed");
}

/// Content switch (data\\project.json substances_enabled, default true): false hides the substance items and the dealer.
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
        if (variable_struct_exists(_list[i], "pedestrian") && _list[i].pedestrian) array_push(_ids, _list[i].id);
    }
    if (array_length(_ids) == 0) return _tr.id;
    if (!variable_global_exists("pp_ped_count")) global.pp_ped_count = 0;
    global.pp_ped_count += 1;
    var _k = (_world.steps * 31 + _tr.x * 7 + _tr.y * 13 + global.pp_ped_count * 17) mod array_length(_ids);
    return _ids[_k];
}

/// A power row is usable when it names no unlock_flag""")])
edit(G + 'pp_storm/pp_storm.gml', [
("    return is_struct(_world) && is_struct(_world.map) && _world.map.id == PP_STORM_ROOM;", "    // Calm quay (2026-11-30): once every encounter is killed there is no storm: no flash, HUD, gate or wind sound.\n    if (pp_world_calm()) return false;\n    return is_struct(_world) && is_struct(_world.map) && _world.map.id == PP_STORM_ROOM;"),
("function pp_storm_gate_open() {\n", "function pp_storm_gate_open() {\n    if (pp_world_calm()) return true;\n"),
("function pp_storm_wind() {\n", "function pp_storm_wind() {\n    if (pp_world_calm()) return 0;\n")])
edit(G + 'pp_config/pp_config.gml', [("#macro PP_MARKER_RESPAWN_STEPS 30", "#macro PP_MARKER_RESPAWN_STEPS 30\n// Calm quay: a pedestrian marker comes back after this many steps (about 15 seconds).\n#macro PP_PED_RESPAWN_STEPS 900\n#macro PP_PED_SHEET \"ped_ow_v1\"")])
edit(G + 'pp_shop/pp_shop.gml', [("/// True when this overworld actor is the shop's keeper.", """/// A shop row by its id (the dealer's shop has no map location), or undefined.
function pp_shop_by_id(_id) {
    if (!variable_global_exists("pp_data") || !is_struct(global.pp_data) || !variable_struct_exists(global.pp_data, "shop")) return undefined;
    var _shops = global.pp_data.shop.shops;
    for (var i = 0; i < array_length(_shops); i++) {
        if (string(_shops[i].id) == string(_id)) return _shops[i];
    }
    return undefined;
}

/// True when this overworld actor is the shop's keeper.""")])
edit(G + 'pp_overworld/pp_overworld.gml', [
("""    if (_trigger.condition != "") {
        // Card FLOW""", """    // Calm quay (2026-11-30): calm only triggers exist after all_encounters_killed; calm off ones (the bridge wind) stop.
    if (variable_struct_exists(_trigger, "calm")) {
        if (string(_trigger.calm) == "only" && !pp_world_calm()) return;
        if (string(_trigger.calm) == "off" && pp_world_calm()) return;
    }
    if (_trigger.condition != "") {
        // Card FLOW"""),
("""        case "marker":
            pp_overworld_start_encounter(_world, _trigger.id);""", """        case "marker":
            if (variable_struct_exists(_trigger, "marker_kind") && string(_trigger.marker_kind) == "pedestrian") {
                pp_overworld_start_encounter(_world, pp_pedestrian_pick(_world, _trigger));
                break;
            }
            pp_overworld_start_encounter(_world, _trigger.id);"""),
("                _world.marker_off[$ _mkey] = PP_MARKER_RESPAWN_STEPS;", "                _world.marker_off[$ _mkey] = (variable_struct_exists(_here, \"marker_kind\") && string(_trigger.marker_kind) == \"pedestrian\") ? PP_PED_RESPAWN_STEPS : PP_MARKER_RESPAWN_STEPS;"),
("""        if (_tr.kind == "marker") {
            var _key = string(_tr.x) + "_" + string(_tr.y);""", """        if (_tr.kind == "marker" && pp_overworld_marker_hidden(_tr)) {
            // Calm gated: a calm only marker is not there yet, a calm off one is gone.
        } else if (_tr.kind == "marker" && pp_overworld_ped_draw(_world, _tr, _ox, _oy)) {
            // A pedestrian drawn from ped_ow_v1 (or hidden while it respawns).
        } else if (_tr.kind == "marker") {
            var _key = string(_tr.x) + "_" + string(_tr.y);"""),
("/// Fire one trigger. Unknown kinds are reported and skipped rather than silently ignored.", """/// True when the calm gate hides this marker: calm only before calm, calm off after it.
function pp_overworld_marker_hidden(_tr) {
    if (!variable_struct_exists(_tr, "calm")) return false;
    if (string(_tr.calm) == "only") return !pp_world_calm();
    if (string(_tr.calm) == "off") return pp_world_calm();
    return false;
}

/// Draw a pedestrian marker from the generic pedestrian sheet. Returns true when it handled the marker (drawn, or
/// respawning), false for any other marker or when the sheet is missing (the plain block then draws).
function pp_overworld_ped_draw(_world, _tr, _ox, _oy) {
    if (!variable_struct_exists(_tr, "marker_kind") || string(_tr.marker_kind) != "pedestrian") return false;
    if (!pp_art_has(PP_PED_SHEET)) return false;
    if (variable_struct_exists(_world.marker_off, string(_tr.x) + "_" + string(_tr.y))) return true;
    var _look = variable_struct_exists(_tr, "look") ? _tr.look : 0;
    pp_art_draw(PP_PED_SHEET, _look, _tr.x * PP_TILE - floor(_world.cam_x) + _ox, _tr.y * PP_TILE - floor(_world.cam_y) + _oy, PP_UNTINTED, 1);
    return true;
}

/// Fire one trigger. Unknown kinds are reported and skipped rather than silently ignored."""),
("""    if (variable_struct_exists(_a, "gone_flag") && string(_a.gone_flag) != ""
        && pp_ledger_flag(global.pp_ledger, string(_a.gone_flag))) return undefined;
    return {""", """    if (variable_struct_exists(_a, "gone_flag") && string(_a.gone_flag) != ""
        && pp_ledger_flag(global.pp_ledger, string(_a.gone_flag))) return undefined;
    // Calm quay (2026-11-30): the navy of the storm is not placed once calm; the dealer exists only when calm and only
    // while data\\project.json substances_enabled is true.
    if (variable_struct_exists(_a, "calm_hide") && _a.calm_hide && pp_world_calm()) return undefined;
    if (variable_struct_exists(_a, "calm_only") && _a.calm_only && !pp_world_calm()) return undefined;
    if (string(_a.kind) == "dealer" && !pp_substances_enabled()) return undefined;
    return {
        shop: (variable_struct_exists(_a, "shop") ? string(_a.shop) : ""),"""),
("    return PP_SAILOR_SHEET;\n}", "    if (variable_struct_exists(_actor, \"kind\") && string(_actor.kind) == \"dealer\" && pp_art_has(PP_PED_SHEET)) return PP_PED_SHEET;\n    return PP_SAILOR_SHEET;\n}"),
("        if (_sheet == PP_SAVE_STAR_SHEET) _frame = pp_art_frame_at(_sheet, _world.steps);", "        if (_sheet == PP_SAVE_STAR_SHEET) _frame = pp_art_frame_at(_sheet, _world.steps);\n        if (_sheet == PP_PED_SHEET) _frame = 7;"),
("""            // The shopkeeper opens the shop instead of a dialogue box""", """            // The dealer (calm quay) opens his own shop by id; a map actor row carries shop.
            if (variable_struct_exists(_talk, "shop") && string(_talk.shop) != "") {
                var _dshop = pp_shop_by_id(string(_talk.shop));
                if (!is_undefined(_dshop) && !is_undefined(pp_shop_open(_world, _dshop))) {
                    pp_overworld_clock_step(_world);
                    return;
                }
            }
            // The shopkeeper opens the shop instead of a dialogue box"""),
])
print('ok')
