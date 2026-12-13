#!/usr/bin/env python3
"""audit_xref.py: every id one data file points at must exist in the file that owns it (2026-12-01).

Chain checked: enemies -> patterns, sprites, dialogue, items (rewards), status effects; roster ->
enemies; encounters -> enemies, dialogue, scenes, flags, music; maps -> maps (and the target spawn),
scenes, dialogue, encounters, flags, music, shops; scenes -> maps, dialogue, flags, encounters,
music, sfx, actors; items -> flags, sprites, status effects; powers -> flags; shop -> items,
enemies; party -> items, powers; talk cards -> enemies; GML string literals handed to the flag and
dialogue functions -> flags and dialogue.

It also lists, as warnings (never a failure), flags that are never set or never read anywhere and
patterns no enemy uses. A flag counts as set or read when it appears in data or as a string literal
in game/scripts.

Usage:
  python tools/audit_xref.py            # errors fail (exit 1), warnings print
  python tools/audit_xref.py --json     # machine readable
  python tools/audit_xref.py --warnings # also print warnings
Library: audit_xref.run() returns (errors, warnings), each a list of strings.
Known gaps are listed in KNOWN (exact message prefixes); a stale entry is itself an error.
"""
from __future__ import annotations

import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")

# Messages that are real gaps but are owned by another agent or by art that is not drawn yet.
KNOWN = [
    # party.json characters[0] still names the pre Zander sprite; no GML reads the field (pp_data only
    # loads the file). Left for the art lane to rename or drop.
    "party hero: sprite 'spr_pp_hero' has no sprite resource and no source sheet",
]


def _load(rel):
    with open(os.path.join(ROOT, rel), "r", encoding="utf-8-sig") as fh:
        return json.load(fh)


def _rows(rel, key):
    try:
        data = _load(rel)
    except (OSError, ValueError):
        return []
    rows = data.get(key) if isinstance(data, dict) else None
    return rows if isinstance(rows, list) else []


def _ids(rows, field="id"):
    return {r.get(field) for r in rows if isinstance(r, dict) and isinstance(r.get(field), str)}


def sprite_names():
    names = set()
    yyp = os.path.join(ROOT, "game", "PrimordialParadox.yyp")
    try:
        with open(yyp, "r", encoding="utf-8-sig") as fh:
            names |= set(re.findall(r"\bspr_[A-Za-z0-9_]+", fh.read()))
    except OSError:
        names = names  # missing .yyp means no sprite names, not an error
    src = os.path.join(ROOT, "game", "sprites_src")
    for dirpath, _dirs, files in os.walk(src):
        for f in files:
            stem, ext = os.path.splitext(f)
            if ext.lower() == ".png" and stem.startswith("spr_"):
                names.add(stem)
            if ext.lower() == ".json":
                names.add(stem)
                try:
                    with open(os.path.join(dirpath, f), "r", encoding="utf-8-sig") as fh:
                        d = json.load(fh)
                    for k in ("sprite", "name"):
                        if isinstance(d, dict) and isinstance(d.get(k), str):
                            names.add(d[k])
                except (OSError, ValueError):
                    stem = stem  # unreadable sheet means no extra names, not an error
    return names


def gml_text():
    out = {}
    base = os.path.join(ROOT, "game", "scripts")
    for dirpath, _dirs, files in os.walk(base):
        for f in files:
            if f.endswith(".gml"):
                p = os.path.join(dirpath, f)
                with open(p, "r", encoding="utf-8-sig", errors="replace") as fh:
                    out[os.path.relpath(p, ROOT).replace("\\", "/")] = fh.read()
    return out


def cond_flags(cond):
    """Flag names in a trigger condition string: words, ignoring ! & | and comparison noise."""
    if not isinstance(cond, str) or not cond.strip():
        return []
    return [w for w in re.findall(r"[A-Za-z_][A-Za-z0-9_]*", cond)
            if w not in ("true", "false", "and", "or", "not")]


def run():
    errors, warnings = [], []

    def err(msg):
        errors.append(msg)

    def warn(msg):
        warnings.append(msg)

    enemies = _rows("data/enemies/all.json", "enemies")
    roster = _rows("data/enemies/roster.json", "enemies")
    patterns = _rows("data/patterns/all.json", "patterns")
    dialogue = _rows("data/dialogue/all.json", "dialogue")
    encounters = _rows("data/encounters/all.json", "encounters")
    scenes = _rows("data/scenes/all.json", "scenes")
    maps = _rows("data/maps/all.json", "maps")
    # the ship room and the sample towns live in their own files, loaded by pp_data (maps/ship_sample.json)
    for fn in sorted(os.listdir(os.path.join(DATA, "maps"))):
        if fn.endswith(".json") and fn not in ("all.json", "all_v1_osm.json", "LEVEL-PROVENANCE.json", "real_places.json"):
            maps = maps + [m for m in _rows("data/maps/" + fn, "maps") if isinstance(m, dict) and m.get("id")
                           not in {x.get("id") for x in maps}]
    items = _rows("data/items.json", "items")
    powers = _rows("data/powers.json", "powers")
    shops = _rows("data/shop.json", "shops")
    cards = _rows("data/talk_cards.json", "cards")
    status = _rows("data/status_effects.json", "status_effects")
    audio = _load("data/audio.json")
    try:
        flags_list = _load("data/flags.json").get("flags", [])
    except (OSError, ValueError):
        flags_list = []
    flags = {f for f in flags_list if isinstance(f, str)}
    if len(flags) != len(flags_list):
        err("flags.json: duplicate or non string flag entries (%d listed, %d unique strings)"
            % (len(flags_list), len(flags)))

    enemy_ids, pattern_ids, dialogue_ids = _ids(enemies), _ids(patterns), _ids(dialogue)
    encounter_ids, scene_ids, map_ids = _ids(encounters), _ids(scenes), _ids(maps)
    item_ids, power_ids, shop_ids = _ids(items), _ids(powers), _ids(shops)
    status_ids = _ids(status)
    cue_ids = _ids(audio.get("cues", [])) | _ids(audio.get("sounds", []))
    sprites = sprite_names()
    art_stems = set()
    for dirpath, _d, files in os.walk(os.path.join(ROOT, "game", "sprites_src")):
        for f in files:
            art_stems.add(os.path.splitext(f)[0])

    def sprite_ok(sprite, owner_id):
        """A sprite name resolves when it is a project sprite or a source sheet carries its short name
        or the owner's id (enemy sprites are built at load time from game/sprites_src/enemies)."""
        if sprite in sprites:
            return True
        short = sprite[len("spr_pp_"):] if isinstance(sprite, str) and sprite.startswith("spr_pp_") else sprite
        return any(c in art_stems for c in (short, short + "_big", str(owner_id), str(owner_id) + "_big",
                                            sprite, "spr_pp_portrait_" + str(owner_id)))
    blips = set()
    try:
        sb = _load("data/sfx_blips.json")
        for k in ("speakers", "feel_sounds", "aliases"):
            for r in sb.get(k, []):
                if isinstance(r, dict):
                    for v in r.values():
                        if isinstance(v, str):
                            blips.add(v)
    except (OSError, ValueError):
        blips = blips  # missing blips file means no blip names, not an error
    sfx_known = cue_ids | blips

    # duplicates
    for label, rows in (("enemies", enemies), ("patterns", patterns), ("dialogue", dialogue),
                        ("encounters", encounters), ("scenes", scenes), ("maps", maps),
                        ("items", items), ("powers", powers), ("shops", shops)):
        seen = set()
        for r in rows:
            i = r.get("id") if isinstance(r, dict) else None
            if i in seen:
                err("%s: duplicate id %r" % (label, i))
            seen.add(i)

    def need(owner, field, value, pool, pool_name):
        if value in (None, ""):
            return
        if isinstance(value, str) and value not in pool:
            err("%s: %s %r is not in %s" % (owner, field, value, pool_name))

    def need_flag(owner, field, value):
        need(owner, field, value, flags, "data/flags.json")

    # enemies
    used_patterns = set()
    for e in enemies:
        o = "enemy %s" % e.get("id")
        pats = e.get("patterns")
        if not isinstance(pats, list) or not pats:
            err("%s: has no patterns" % o)
        for p in pats or []:
            used_patterns.add(p)
            need(o, "patterns", p, pattern_ids, "patterns/all.json")
        if e.get("sprite") and not sprite_ok(e["sprite"], e.get("id")):
            err("%s: sprite %r has no sprite resource and no source sheet" % (o, e["sprite"]))
        need(o, "talk_dialogue", e.get("talk_dialogue"), dialogue_ids, "dialogue/all.json")
        for r in e.get("rewards", []) or []:
            if isinstance(r, dict) and r.get("kind") == "item":
                need(o, "reward item", r.get("id"), item_ids, "items.json")
        for ph in e.get("phases", []) or []:
            if isinstance(ph, dict):
                used_patterns.add(ph.get("pattern_id"))
                need(o, "phase pattern_id", ph.get("pattern_id"), pattern_ids, "patterns/all.json")
                need(o, "phase line_id", ph.get("line_id"), dialogue_ids, "dialogue/all.json")
        for a in e.get("act_responses", []) or []:
            if isinstance(a, dict):
                for p in a.get("pattern_pool", []) or []:
                    used_patterns.add(p)
                    need(o, "act pattern_pool", p, pattern_ids, "patterns/all.json")
        it = e.get("interrupt")
        if isinstance(it, dict):
            need_flag(o, "interrupt.unless_flag", it.get("unless_flag"))
            need(o, "interrupt.scene", it.get("scene"), scene_ids, "scenes/all.json")
        if e.get("inflicts_on_hit"):
            need(o, "inflicts_on_hit", e.get("inflicts_on_hit"), status_ids, "status_effects.json")
        for s in e.get("immune_to", []) or []:
            need(o, "immune_to", s, status_ids, "status_effects.json")
        if not e.get("telegraph_line") and e.get("id") not in ():
            warn("%s: no telegraph_line" % o)
    for r in roster:
        need("roster %s" % r.get("id"), "id", r.get("id"), enemy_ids, "enemies/all.json")
    for p in pattern_ids - used_patterns:
        warn("pattern %s: used by no enemy" % p)

    # encounters
    used_enemies = set()
    for e in encounters:
        o = "encounter %s" % e.get("id")
        if not e.get("enemies"):
            err("%s: has no enemies" % o)
        for en in e.get("enemies", []) or []:
            used_enemies.add(en)
            need(o, "enemies", en, enemy_ids, "enemies/all.json")
        for k in ("intro_dialogue", "win_dialogue_kill", "win_dialogue_spare", "lose_dialogue",
                  "spare_refused_dialogue"):
            need(o, k, e.get(k), dialogue_ids, "dialogue/all.json")
        need(o, "epilogue_scene", e.get("epilogue_scene"), scene_ids, "scenes/all.json")
        need(o, "music", e.get("music"), cue_ids, "audio.json cues")
        for k in ("flags_on_kill", "flags_on_spare"):
            for f in e.get(k, []) or []:
                need_flag(o, k, f)
        t = e.get("talk")
        if isinstance(t, dict):
            need(o, "talk.options_dialogue", t.get("options_dialogue"), dialogue_ids, "dialogue/all.json")
            card = t.get("card")
            if card and cards:
                need(o, "talk.card", card, _ids(cards), "talk_cards.json")
        for r in e.get("spare_refuses_on_route", []) or []:
            pass
    for en in enemy_ids - used_enemies:
        warn("enemy %s: in no encounter" % en)
    for c in cards:
        if c.get("enemy"):
            need("talk card %s" % c.get("id"), "enemy", c.get("enemy"), enemy_ids, "enemies/all.json")

    # maps
    by_map = {m.get("id"): m for m in maps if isinstance(m, dict)}
    for m in maps:
        o = "map %s" % m.get("id")
        need(o, "music", m.get("music"), cue_ids, "audio.json cues")
        need_flag(o, "story_flag", m.get("story_flag"))
        w, h = m.get("width"), m.get("height")
        tiles, coll = m.get("tiles") or [], m.get("collision") or []
        if len(tiles) != h or any(len(r) != w for r in tiles):
            err("%s: tiles grid is not %sx%s" % (o, w, h))
        if len(coll) != h or any(len(r) != w for r in coll):
            err("%s: collision grid is not %sx%s" % (o, w, h))
        legend = m.get("tile_legend") or {}
        for ri, row in enumerate(tiles):
            for ci, ch in enumerate(row):
                if ch not in legend:
                    err("%s: tile %r at col %d row %d is not in tile_legend" % (o, ch, ci, ri))
                    break
        for k, sp in (m.get("spawns") or {}).items():
            if not (0 <= sp.get("x", -1) < (w or 0) and 0 <= sp.get("y", -1) < (h or 0)):
                err("%s: spawn %s is outside the map" % (o, k))
            elif coll[sp["y"]][sp["x"]] != "0":
                err("%s: spawn %s stands on a blocked cell (collision %s)" % (o, k, coll[sp["y"]][sp["x"]]))
        for i, t in enumerate(m.get("triggers", []) or []):
            to = "%s trigger %d (%s %s)" % (o, i, t.get("kind"), t.get("id"))
            if not (0 <= t.get("x", -1) < (w or 0) and 0 <= t.get("y", -1) < (h or 0)):
                err("%s: outside the map" % to)
            kind, tid = t.get("kind"), t.get("id")
            if (0 <= t.get("x", -1) < (w or 0) and 0 <= t.get("y", -1) < (h or 0) and kind in ("map", "scene", "battle", "say")
                    and coll[t["y"]][t["x"]] == "1"):
                # A sign or door text (say) may sit on a wall cell: the confirm key reads the cell the walker faces
                # (pp_overworld_confirm_target), so it only needs an open neighbour to stand on. The other kinds fire on entering.
                _open_nb = any(0 <= t["x"] + dx < (w or 0) and 0 <= t["y"] + dy < (h or 0) and coll[t["y"] + dy][t["x"] + dx] == "0"
                               for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
                if kind != "say" or not _open_nb:
                    err("%s: stands on a wall cell (collision 1), so the walker can never enter it" % to)
            if kind == "map":
                need(to, "id", tid, map_ids, "maps")
                if tid in by_map and t.get("spawn") and t["spawn"] not in (by_map[tid].get("spawns") or {}):
                    err("%s: spawn %r is not a spawn of map %s" % (to, t["spawn"], tid))
            elif kind == "scene":
                need(to, "id", tid, scene_ids, "scenes")
            elif kind == "say":
                need(to, "id", tid, dialogue_ids, "dialogue")
            elif kind == "battle":
                need(to, "id", tid, encounter_ids, "encounters")
            elif kind == "flag":
                need_flag(to, "id", tid)
            for f in cond_flags(t.get("condition")):
                need_flag(to, "condition", f)
        for a in m.get("actors", []) or []:
            ao = "%s actor %s" % (o, a.get("id"))
            need(ao, "dialogue", a.get("dialogue"), dialogue_ids, "dialogue")
            need(ao, "scene", a.get("scene"), scene_ids, "scenes")
            need(ao, "shop", a.get("shop"), shop_ids, "shops")
            need_flag(ao, "done_flag", a.get("done_flag"))
            need_flag(ao, "gone_flag", a.get("gone_flag"))
        for en in (m.get("encounters") if isinstance(m.get("encounters"), list) else []):
            if isinstance(en, str):
                need(o, "encounters", en, encounter_ids, "encounters")
            elif isinstance(en, dict):
                for v in en.values():
                    if isinstance(v, str) and v.startswith(("walk_", "police_", "quay_")):
                        need(o, "encounters", v, encounter_ids, "encounters")

    # scenes
    for s in scenes:
        o = "scene %s" % s.get("id")
        need(o, "map", s.get("map"), map_ids, "maps")
        mp = by_map.get(s.get("map"))
        actors = {a.get("id") for a in (mp or {}).get("actors", [])} | {"hero", "zander", "player", "aeson"}
        spawned = {c.get("actor") for c in s.get("commands", []) if c.get("cmd") == "spawn"}
        st = s.get("start") or {}
        if mp and not (0 <= st.get("x", -1) < mp.get("width", 0) and 0 <= st.get("y", -1) < mp.get("height", 0)):
            err("%s: start %s is outside map %s" % (o, st, s.get("map")))
        cmds = s.get("commands") or []
        if not cmds or cmds[-1].get("cmd") != "end":
            err("%s: the last command is not end" % o)
        for i, c in enumerate(cmds):
            co = "%s cmd %d (%s)" % (o, i, c.get("cmd"))
            cmd = c.get("cmd")
            if cmd == "say":
                need(co, "id", c.get("id"), dialogue_ids, "dialogue")
            elif cmd == "setflag":
                need_flag(co, "name", c.get("name"))
            elif cmd == "branch":
                need_flag(co, "flag", c.get("flag"))
                need(co, "scene", c.get("scene"), scene_ids, "scenes")
            elif cmd == "battle":
                need(co, "id", c.get("id"), encounter_ids, "encounters")
            elif cmd == "music" and c.get("id"):
                need(co, "id", c.get("id"), cue_ids, "audio.json cues")
            elif cmd == "sfx" and c.get("id"):
                need(co, "id", c.get("id"), sfx_known, "audio.json or sfx_blips.json")
            elif cmd in ("face", "move", "destroy") and mp is not None:
                a = c.get("actor")
                if a is not None and a not in actors and a not in spawned:
                    err("%s: actor %r is not on map %s and never spawned" % (co, a, s.get("map")))
            elif cmd == "talk" and c.get("npc") and mp is not None:
                if c["npc"] not in actors and c["npc"] not in spawned:
                    warn("%s: npc %r is not on map %s" % (co, c["npc"], s.get("map")))

    # items, powers, shop, party
    for it in items:
        o = "item %s" % it.get("id")
        if not it.get("name"):
            err("%s: no name" % o)
        if it.get("kind") != "weapon" and not it.get("description") and not it.get("use_lines"):
            warn("%s: no description" % o)
        need_flag(o, "equip_flag", it.get("equip_flag"))
        need_flag(o, "own_flag", it.get("own_flag"))
        if it.get("sprite") and not sprite_ok(it["sprite"], it.get("id")):
            err("%s: sprite %r has no sprite resource and no source sheet" % (o, it["sprite"]))
        for k in ("inflicts", "also_inflicts"):
            v = it.get(k)
            if isinstance(v, str):
                need(o, k, v, status_ids, "status_effects.json")
        cures = it.get("cures") or []
        for s in ([cures] if isinstance(cures, str) else cures):
            need(o, "cures", s, status_ids, "status_effects.json")
    for p in powers:
        o = "power %s" % p.get("id")
        need_flag(o, "unlock_flag", p.get("unlock_flag"))
        need(o, "unlock_weapon", p.get("unlock_weapon"), item_ids, "items.json")
    try:
        shop = _load("data/shop.json")
    except (OSError, ValueError):
        shop = {}
    for sh in shops:
        for row in sh.get("inventory", []) or []:
            need("shop %s" % sh.get("id"), "item", row.get("item"), item_ids, "items.json")
    for k in (shop.get("gold_drops") or {}):
        if k.startswith("default_"):
            continue
        need("shop.gold_drops", "key", k, enemy_ids, "enemies/all.json")
    try:
        party = _load("data/characters/party.json")
    except (OSError, ValueError):
        party = {}
    for c in party.get("characters", []) or []:
        o = "party %s" % c.get("id")
        need(o, "weapon", c.get("weapon"), item_ids, "items.json")
        if c.get("sprite") and not sprite_ok(c["sprite"], c.get("id")):
            err("%s: sprite %r has no sprite resource and no source sheet" % (o, c["sprite"]))
        for r in c.get("starting_items", []) or []:
            need(o, "starting_items", r.get("id"), item_ids, "items.json")
        for p in c.get("starting_powers", []) or []:
            need(o, "starting_powers", p, power_ids, "powers.json")

    # GML literals
    gml = gml_text()
    flag_re = re.compile(r"pp_(?:ledger_flag|ledger_set_flag|ledger_clear_flag|ledger_has_flag)\(\s*\"([A-Za-z0-9_]+)\"")
    gml_flag_refs = set()
    for name, text in gml.items():
        for m_ in flag_re.finditer(text):
            gml_flag_refs.add(m_.group(1))
            if m_.group(1) not in flags:
                line = text.count("\n", 0, m_.start()) + 1
                err("GML %s:%d: flag literal %r is not in data/flags.json" % (name, line, m_.group(1)))

    # flag usage (warnings)
    data_text = ""
    for rel in ("data/encounters/all.json", "data/scenes/all.json", "data/maps/all.json", "data/items.json",
                "data/powers.json", "data/dialogue/all.json", "data/enemies/all.json", "data/characters/party.json",
                "data/credits.json", "data/shop.json", "data/talk_cards.json", "data/slice.json", "data/project.json"):
        try:
            with open(os.path.join(ROOT, rel), "r", encoding="utf-8-sig") as fh:
                data_text += fh.read()
        except OSError:
            data_text = data_text  # missing data file means no flag text, not an error
    all_gml = "\n".join(gml.values())
    # a flag built at run time ("kill_" + encounter id) has no literal; a prefix literal in GML covers it
    prefixes = {m_ for m_ in re.findall(r"\"([a-z0-9_]+_)\"\s*\+", all_gml)}
    for f in sorted(flags):
        if any(f.startswith(px) for px in prefixes):
            continue
        n_data = len(re.findall(r"\"%s\"" % re.escape(f), data_text))
        n_gml = len(re.findall(r"\"%s\"" % re.escape(f), all_gml))
        if n_data + n_gml == 0:
            warn("flag %s: never set or read anywhere (data or GML)" % f)

    known = set(KNOWN)
    live = [e for e in errors if e not in known]
    stale = [k for k in KNOWN if k not in errors]
    for k in stale:
        live.append("KNOWN entry is stale (fixed? remove it): %s" % k)
    return live, warnings


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    errors, warnings = run()
    if "--json" in argv:
        print(json.dumps({"errors": errors, "warnings": warnings}, indent=1))
    else:
        for e in errors:
            print("ERROR  " + e)
        if "--warnings" in argv:
            for w in warnings:
                print("warn   " + w)
        print("audit_xref: %d error(s), %d warning(s)" % (len(errors), len(warnings)))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
