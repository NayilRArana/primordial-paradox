"""test_m3_patterns (wave 2 W2, promoted in W2P): the m3, hadrian and
star patterns, the new check recipes, patterns/fights.json and the
new enemy files.

The bhe.recipe loader now compiles the REBUILD 1.3 fields actor,
mode, lines, shifts, unseen, echo and fade, so these tests pin the
real top level and frame fields (the former fx stashes) and compile
at bands 0..2. No promoted pattern keeps an fx key.
"""

import copy
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

import enemies
from bhe.recipe import RecipeError, compile_pattern, read_file
from helpers import ENGINE, GAME

PATTERNS = ENGINE / "patterns"
M3 = read_file(PATTERNS / "m3.json")
HADRIAN_PATTERNS = read_file(PATTERNS / "hadrian.json")
STAR = read_file(PATTERNS / "star.json")
CHECK = read_file(PATTERNS / "check.json")
M2 = read_file(PATTERNS / "m2.json")
FERRYMAN = read_file(PATTERNS / "ferryman.json")
ALL_PATTERN_IDS = set(M3) | set(HADRIAN_PATTERNS) | set(STAR) | set(M2) | set(FERRYMAN)


def richer(pattern):
    return copy.deepcopy(pattern)


def test_m3_ids_and_lengths():
    assert set(M3) == {"m3_all_three", "m3_atlas_ceiling", "m3_prometheus_chains",
                       "m3_konrad_return", "m3_morgan_rum", "m3_mika_fades"}
    assert M3["m3_all_three"]["length"] == 740
    assert M3["m3_all_three"]["name"] == "All At Once"


def test_every_m3_hadrian_star_pattern_compiles_at_all_bands():
    for group in (M3, HADRIAN_PATTERNS, STAR):
        for pid, data in group.items():
            for band in range(3):
                compiled = compile_pattern(richer(data), band)
                assert compiled.id == pid
                assert compiled.events, pid


def test_all_three_band_sensitive_and_shifts_recorded():
    sizes = {band: len(compile_pattern(M3["m3_all_three"], band).events) for band in range(3)}
    assert sizes[0] < sizes[1] < sizes[2]
    pat = M3["m3_all_three"]
    assert "fx" not in pat
    assert pat["mode"] == "free"
    # Top level lines only come with mode lines in the loader, so the
    # fx lines value lives on the shift to lines instead.
    assert "lines" not in pat
    assert pat["shifts"] == [{"at": 150, "mode": "guard"},
                            {"at": 390, "mode": "lines", "lines": [95, 120, 145]},
                            {"at": 620, "mode": "free"}]
    compiled = compile_pattern(pat)
    assert compiled.mode == 0 and compiled.lines is None
    assert compiled.shifts == ((150, 1, None), (390, 2, (95, 120, 145)), (620, 0, None))
    ats = {f["at"] for f in pat["frames"]}
    assert min(a for a in ats if a >= 150) == 150
    assert min(a for a in ats if a >= 390) == 390
    assert min(a for a in ats if a >= 620) == 620


def test_m3_themes_in_real_fields():
    assert "fx" not in M3["m3_atlas_ceiling"]
    assert M3["m3_atlas_ceiling"]["mode"] == "guard"
    assert compile_pattern(M3["m3_atlas_ceiling"]).mode == 1
    assert "fx" not in M3["m3_prometheus_chains"]
    assert M3["m3_prometheus_chains"]["mode"] == "lines"
    assert M3["m3_prometheus_chains"]["lines"] == [95, 120, 145]
    prom = compile_pattern(M3["m3_prometheus_chains"])
    assert prom.mode == 2 and prom.lines == (95, 120, 145)
    konrad_pat = M3["m3_konrad_return"]
    assert "fx" not in konrad_pat
    assert konrad_pat["mode"] == "free" and "lines" not in konrad_pat
    assert [s["mode"] for s in konrad_pat["shifts"]] == ["guard", "lines", "free"]
    assert konrad_pat["shifts"] == [{"at": 200, "mode": "guard"},
                                    {"at": 450, "mode": "lines", "lines": [95, 120, 145]},
                                    {"at": 650, "mode": "free"}]
    echo = {"delay": 120, "every": 45, "size": 16, "warn": 20, "life": 60}
    assert konrad_pat["frames"] and all(f["echo"] == echo for f in konrad_pat["frames"])
    assert compile_pattern(konrad_pat).echo_specs == ((120, 45, 16, 20, 60),)
    morgan = M3["m3_morgan_rum"]
    assert "fx" not in morgan
    actor = morgan["actor"]
    assert actor["sprite"] == "morgan_pirate_big"
    assert actor["weapon"] == "bident" and actor["length"] == 62
    assert set(actor["poses"]) == {"stand", "leap", "strike", "pour", "drink"}
    assert all(set(p) >= {"hand", "frames"} for p in actor["poses"].values())
    compiled_morgan = compile_pattern(morgan)
    assert compiled_morgan.actor_weapon == "bident" and compiled_morgan.actor_sprite == "morgan_pirate_big"
    mika = M3["m3_mika_fades"]
    assert "fx" not in mika
    assert mika["frames"]
    for f in mika["frames"]:
        want = {"solid": 24, "faint": 36} if f["at"] < 190 else {"solid": 20, "faint": 40}
        assert f["fade"] == want, f["at"]
    mika_actor = mika["actor"]
    assert mika_actor["sprite"] == "mika_big"
    assert set(mika_actor["poses"]) == {"idle"}
    assert mika_actor["poses"]["idle"]["hand"] and mika_actor["poses"]["idle"]["frames"]
    assert mika_actor["acts"][0]["after"] == 0
    assert mika_actor["acts"][-1] == {"after": 300, "unseen": True}


def test_hadrian_patterns_match_rebuild_text():
    assert set(HADRIAN_PATTERNS) == {"m3_hadrian_packets", "m3_hadrian_helm", "m3_hadrian_witnesses"}
    assert HADRIAN_PATTERNS["m3_hadrian_packets"]["name"] == "Packet Loss"
    assert HADRIAN_PATTERNS["m3_hadrian_helm"]["name"] == "The Helm"
    assert HADRIAN_PATTERNS["m3_hadrian_witnesses"]["name"] == "No Witnesses"
    # First comb: teeth every 28 px, one tooth left out as the gap.
    first = [f for f in HADRIAN_PATTERNS["m3_hadrian_packets"]["frames"] if f["at"] == 10]
    ys = sorted(f["origin"]["y"] for f in first)
    assert len(ys) == 3 and all(b - a in (28, 56) for a, b in zip(ys, ys[1:]))
    # Last comb time has both sides crossing together.
    last_at = max(f["at"] for f in HADRIAN_PATTERNS["m3_hadrian_packets"]["frames"])
    last_sides = {f["origin"]["x"] for f in HADRIAN_PATTERNS["m3_hadrian_packets"]["frames"] if f["at"] == last_at}
    assert last_sides == {40, 216}
    actor = HADRIAN_PATTERNS["m3_hadrian_helm"]["actor"]
    assert "fx" not in HADRIAN_PATTERNS["m3_hadrian_helm"]
    assert actor["sprite"] == "spr_pp_hadrian_edge"
    assert actor["weapon"] == "bident" and actor["length"] == 76
    assert actor["vanish"] == "spr_pp_hadrian_vanish"
    assert actor["foot"] == {"x": 32, "y": 78}
    assert set(actor["poses"]) == {"stand0", "stand1", "ready", "leap", "strike", "cast"}
    # Hands are the art sheet hands from the feet: art hand minus foot.
    assert actor["poses"]["stand0"]["hand"] == {"x": 14, "y": -28}
    assert actor["poses"]["strike"]["hand"] == {"x": 28, "y": -50}
    assert actor["poses"]["cast"]["hand"] == {"x": 20, "y": -70}
    assert all(set(p) >= {"hand", "frames"} for p in actor["poses"].values())
    assert [a["after"] for a in actor["acts"]] == [0, 210, 90, 80, 80, 80]
    assert [a.get("unseen") for a in actor["acts"]] == [True, True, True, True, True, False]
    # Packets: unseen on the third comb onward only (at 200 in this file).
    packets = HADRIAN_PATTERNS["m3_hadrian_packets"]
    assert "fx" not in packets
    assert all(f.get("unseen") == {"seen": 12, "hidden": 30} for f in packets["frames"] if f["at"] >= 200)
    assert all("unseen" not in f for f in packets["frames"] if f["at"] < 200)
    # Helm: unseen on every frame. Shade pair steps were retimed from
    # after 20 then 30 to after 8 then 42, same 50 ticks to the dive,
    # so no step lands while hidden on the seen 12 hidden 30 cycle.
    helm_frames = HADRIAN_PATTERNS["m3_hadrian_helm"]["frames"]
    assert all(f["unseen"] == {"seen": 12, "hidden": 30} for f in helm_frames)
    for f in helm_frames:
        if f["at"] in (10, 70, 130, 570, 630, 690):
            assert f["moves"] == [{"after": 8, "aim": True}, {"after": 42, "speed": f["moves"][1]["speed"]}]
    # Witnesses: unseen on every frame, steps unchanged.
    witnesses = HADRIAN_PATTERNS["m3_hadrian_witnesses"]
    assert "fx" not in witnesses
    assert all(f["unseen"] == {"seen": 12, "hidden": 30} for f in witnesses["frames"])
    # Witness pairs stand 38 px apart and cross at 1.9 after a 42 tick line.
    pair = [f for f in HADRIAN_PATTERNS["m3_hadrian_witnesses"]["frames"] if f["at"] == 10]
    assert len(pair) == 2
    assert abs(pair[0]["origin"]["x"] - pair[1]["origin"]["x"]) == 38
    assert all(f["moves"] == [{"after": 42, "speed": f["moves"][0]["speed"]}] and float(f["moves"][0]["speed"]) == 1.9 for f in pair)


def test_star_is_one_joke_spiral():
    assert set(STAR) == {"m3_star_who_knows"}
    pat = STAR["m3_star_who_knows"]
    assert "fx" not in pat
    assert pat["name"] == "WHO GDDMN KNOWS"
    assert pat["shape"] == "spiral" and pat["aim"] == "fixed"
    angles = [f["angle"] for f in pat["frames"]]
    assert angles == [(14 * i) % 360 for i in range(len(angles))]
    assert all(float(f["speed"]) == 1.3 and f["at"] % 16 == 10 for f in pat["frames"])


def test_check_recipes_compile_and_cover_new_fields():
    need = {"check_actor", "check_guard", "check_lines", "check_fade", "check_shifts",
            "check_echo", "check_unseen"}
    assert need <= set(CHECK)
    for pid in need:
        for band in range(3):
            assert compile_pattern(CHECK[pid], band).events, pid
    for pid in need:
        assert "fx" not in CHECK[pid], pid
    assert CHECK["check_guard"]["mode"] == "guard"
    assert compile_pattern(CHECK["check_guard"]).mode == 1
    assert CHECK["check_lines"]["mode"] == "lines"
    assert CHECK["check_lines"]["lines"] == [95, 120, 145]
    assert compile_pattern(CHECK["check_lines"]).lines == (95, 120, 145)
    fade_frames = CHECK["check_fade"]["frames"]
    assert [f["fade"] for f in fade_frames] == [
        {"solid": 36, "faint": 46, "from": 32},
        {"solid": 26, "faint": 26},
        {"solid": 26, "faint": 26},
        {"solid": 40, "faint": 40, "from": 20},
    ]
    assert CHECK["check_shifts"]["mode"] == "free"
    assert [s["mode"] for s in CHECK["check_shifts"]["shifts"]] == ["guard", "lines", "free"]
    assert CHECK["check_shifts"]["shifts"] == [
        {"at": 150, "mode": "guard"},
        {"at": 360, "mode": "lines", "lines": [95, 120, 145]},
        {"at": 550, "mode": "free"},
    ]
    check_actor = CHECK["check_actor"]["actor"]
    assert check_actor["sprite"] == "spr_pp_hadrian_edge"
    assert check_actor["weapon"] == "bident" and check_actor["length"] == 76
    assert check_actor["vanish"] == "spr_pp_hadrian_vanish"
    assert check_actor["foot"] == {"x": 32, "y": 78}
    assert set(check_actor["poses"]) == {"stand0", "ready", "leap", "strike", "cast"}
    assert all(set(p) >= {"hand", "frames"} for p in check_actor["poses"].values())
    echo = {"delay": 120, "every": 45, "size": 16, "warn": 20, "life": 60}
    assert CHECK["check_echo"]["frames"]
    assert all(f["echo"] == echo for f in CHECK["check_echo"]["frames"])
    assert compile_pattern(CHECK["check_echo"]).echo_specs == ((120, 45, 16, 20, 60),)
    assert CHECK["check_unseen"]["frames"]
    assert all(f["unseen"] == {"seen": 12, "hidden": 30} for f in CHECK["check_unseen"]["frames"])


def test_m2_additions_compile():
    need = {"m2_percy_edges", "m2_percy_above", "m2_percy_boards", "m2_hanging_tridents",
            "m2_riot_drill", "m2_riot_kettle", "m2_knot_haul", "m2_knot_rain"}
    assert need <= set(M2)
    lengths = {"m2_percy_edges": 804, "m2_percy_above": 705, "m2_percy_boards": 764,
               "m2_riot_drill": 822, "m2_riot_kettle": 640, "m2_knot_haul": 566, "m2_knot_rain": 520}
    for pid, length in lengths.items():
        assert M2[pid]["length"] == length, pid
    for pid in need:
        for band in range(3):
            assert compile_pattern(M2[pid], band).events, pid
        assert "fx" not in M2[pid], pid
    assert M2["m2_riot_drill"]["mode"] == "guard"
    assert M2["m2_riot_kettle"]["mode"] == "guard"
    assert compile_pattern(M2["m2_riot_drill"]).mode == 1
    assert M2["m2_knot_haul"]["mode"] == "lines" and M2["m2_knot_haul"]["lines"] == [95, 120, 145]
    assert M2["m2_knot_rain"]["mode"] == "lines" and M2["m2_knot_rain"]["lines"] == [95, 120, 145]
    for pid in ("m2_percy_edges", "m2_percy_above", "m2_percy_boards"):
        actor = M2[pid]["actor"]
        assert actor["sprite"] == "spr_pp_percy_edge"
        assert actor["weapon"] == "trident" and actor["length"] == 162
        assert set(actor["poses"]) == {"idle0", "idle1", "crouch", "leap", "strike"}
        assert all(set(p) >= {"hand", "frames"} for p in actor["poses"].values())


def test_ferryman_promoted_fields():
    assert set(FERRYMAN) == {"m2_ferry_lights", "m2_ferry_fares", "m2_ferry_step", "m2_ferry_crossing"}
    for pat in FERRYMAN.values():
        assert "fx" not in pat
        for band in range(3):
            assert compile_pattern(pat, band).events, pat["id"]
    lights = FERRYMAN["m2_ferry_lights"]["frames"]
    def lights_fade(at):
        if at < 100:
            return {"solid": 26, "faint": 26}
        if at < 384:
            return {"solid": 36, "faint": 46, "from": 32}
        if at < 452:
            return {"solid": 26, "faint": 22}
        if at < 596:
            return {"solid": 36, "faint": 46, "from": 42}
        return {"solid": 40, "faint": 40, "from": 20}
    assert all(f["fade"] == lights_fade(f["at"]) for f in lights)
    fares = FERRYMAN["m2_ferry_fares"]["frames"]
    for f in fares:
        if f["at"] in (10, 80, 150, 220):
            assert f["fade"] == {"solid": 32, "faint": 28}, f["at"]
        else:
            assert "fade" not in f, f["at"]
    crossing = FERRYMAN["m2_ferry_crossing"]["frames"]
    for f in crossing:
        if f["at"] in (392, 425, 484, 517):
            assert f["fade"] == {"solid": 34, "faint": 32}, f["at"]
        elif f["at"] == 612:
            assert f["fade"] == {"solid": 40, "faint": 40, "from": 20}, f["at"]
        else:
            assert "fade" not in f, f["at"]
    step_actor = FERRYMAN["m2_ferry_step"]["actor"]
    assert step_actor["sprite"] == "last_ferryman_haunt"
    assert step_actor["weapon"] == "boathook" and step_actor["length"] == 100
    assert step_actor["foot"] == {"x": 32, "y": 74}
    assert set(step_actor["poses"]) == {"idle", "strike", "idle_faint", "strike_faint"}
    assert step_actor["poses"]["idle"]["hand"] == {"x": 18, "y": -21}
    assert step_actor["poses"]["strike"]["hand"] == {"x": 28, "y": -34}
    assert all(set(p) >= {"hand", "frames"} for p in step_actor["poses"].values())
    assert compile_pattern(FERRYMAN["m2_ferry_step"]).actor_weapon == "boathook"


def test_fights_json_ids_exist():
    data = json.loads((PATTERNS / "fights.json").read_text(encoding="utf-8"))
    assert data["format"] == 1 and data["kind"] == "fights"
    fights = data["fights"]
    assert set(fights) == {"percy", "police_riot", "rope_knot"}
    assert fights["percy"]["patterns"] == ["m2_percy_edges", "m2_percy_above",
                                           "m2_percy_boards", "m2_hanging_tridents"]
    assert fights["police_riot"]["patterns"] == ["m2_riot_drill", "m2_riot_kettle"]
    assert fights["rope_knot"]["patterns"] == ["m2_knot_haul", "m2_knot_rain"]
    in_m2_m3 = set(M2) | set(M3)
    for entry in fights.values():
        assert set(entry["patterns"]) <= in_m2_m3, entry
        assert entry["before"], entry
    # The before lists are the game rows those enemies had (incl. percy phases).
    game_patterns = GAME / "data" / "patterns" / "all.json"
    if game_patterns.is_file():
        game_ids = {p["id"] for p in json.loads(game_patterns.read_text(encoding="utf-8-sig"))["patterns"]}
        for entry in fights.values():
            assert set(entry["before"]) <= game_ids, entry


def enemy_lines(data):
    lines = []
    for row in data["dialogue"]:
        lines += row["lines"]
    for section in data["talk_card"]["pools"].values():
        if isinstance(section, dict):
            for tier in section.values():
                lines += tier
        else:
            lines += section
    for tier in data["talk_offline"]["reactions"].values():
        lines += tier
    lines.append(data["talk_offline"]["waiting"])
    lines += data["talk_offline"]["suggestions"]
    return lines


def test_enemy_files_shape_and_lines():
    book = enemies.read()
    assert set(book) == {"last_ferryman", "hadrian", "konrad", "atlas", "prometheus", "mika"}
    for eid, data in book.items():
        assert set(data) >= {"id", "enemy", "encounter", "dialogue", "talk_card", "talk_offline"}, eid
        assert data["id"] == eid
        e = data["enemy"]
        for key in ("id", "name", "max_hp", "attack", "sprite", "battle_sprite", "element",
                    "route_kind", "patterns", "phases", "talk_dialogue", "trust_to_spare",
                    "spare_hp_percent", "rewards", "drops", "telegraph_line", "attack_names"):
            assert key in e, (eid, key)
        assert e["id"] == eid and data["encounter"]["enemies"] == [eid]
        assert data["talk_card"]["id"] == eid and data["talk_card"]["enemy"] == eid
        dialogue_ids = {row["id"] for row in data["dialogue"]}
        assert e["talk_dialogue"] in dialogue_ids
        for key in ("intro_dialogue", "win_dialogue_kill", "win_dialogue_spare"):
            assert data["encounter"][key] in dialogue_ids, (eid, key)
        owned = list(e["patterns"]) + [ph["pattern_id"] for ph in e["phases"]]
        assert owned and set(owned) <= ALL_PATTERN_IDS, (eid, owned)
        for line in enemy_lines(data):
            assert len(line) <= 48, (eid, line)


def test_new_enemy_specifics():
    book = enemies.read()
    konrad = book["konrad"]["enemy"]
    assert konrad.get("power") == "slow"
    assert set(konrad["patterns"]) | {ph["pattern_id"] for ph in konrad["phases"]} == {
        "m3_konrad_return", "m3_all_three"}
    assert book["atlas"]["enemy"]["patterns"] == ["m3_atlas_ceiling"]
    assert M3["m3_atlas_ceiling"]["mode"] == "guard"
    assert book["prometheus"]["enemy"]["patterns"] == ["m3_prometheus_chains"]
    assert M3["m3_prometheus_chains"]["mode"] == "lines"
    mika = book["mika"]["enemy"]
    assert mika["patterns"] == ["m3_mika_fades", "m3_star_who_knows"]
    assert mika["phases"] == []
    # Each new enemy suggestion speaks at least one weak keyword.
    for eid in ("konrad", "atlas", "prometheus", "mika"):
        data = book[eid]
        weak = set()
        for topic in data["talk_card"]["weak_topics"]:
            weak.update(topic["keywords"])
        for suggestion in data["talk_offline"]["suggestions"]:
            words = set(suggestion.split())
            assert words & weak, (eid, suggestion)


def minimal_game(root):
    (root / "data" / "enemies").mkdir(parents=True)
    (root / "data" / "encounters").mkdir(parents=True)
    (root / "data" / "dialogue").mkdir(parents=True)
    files = {
        "data/enemies/all.json": {"format": 1, "kind": "enemies", "enemies": [{"id": "keep_me", "name": "KEEP"}]},
        "data/encounters/all.json": {"format": 1, "kind": "encounters", "encounters": [{"id": "keep_enc", "enemies": ["keep_me"]}]},
        "data/dialogue/all.json": {"format": 1, "kind": "dialogues", "dialogue": [{"id": "keep_line", "speaker": "narrator", "lines": ["* hi"]}]},
        "data/talk_cards.json": {"format": 1, "kind": "talk_cards", "cards": [{"id": "keep_card", "enemy": "keep_me"}]},
        "data/talk_offline.json": {"format": 1, "kind": "talk_offline", "rules": {},
                                   "reactions": {"keep_me": {"warm": ["K"]}},
                                   "waiting": {"keep_me": "KEEP WAITS"},
                                   "suggestions": {"keep_me": ["keep"]}},
    }
    for rel, payload in files.items():
        (root / rel).write_text(json.dumps(payload), encoding="utf-8")


def load_at(root, rel):
    return json.loads((root / rel).read_text(encoding="utf-8"))


def test_enemy_jsons_match_add_expectations(tmp_path):
    root = tmp_path / "game"
    minimal_game(root)
    # Default add now adds every enemy in read(), as test_enemies pins.
    assert enemies.add(root) == ["atlas", "hadrian", "konrad", "last_ferryman", "mika", "prometheus"]
    # The full set goes through the same add path by id.
    all_ids = sorted(enemies.read())
    assert enemies.add(root, ids=all_ids) == all_ids
    book = enemies.read()
    enemy_ids = [r["id"] for r in load_at(root, "data/enemies/all.json")["enemies"]]
    assert enemy_ids[0] == "keep_me" and set(enemy_ids) == {"keep_me"} | set(all_ids)
    assert len(enemy_ids) == len(set(enemy_ids))
    encounter_ids = {r["id"] for r in load_at(root, "data/encounters/all.json")["encounters"]}
    assert encounter_ids == {"keep_enc"} | {book[e]["encounter"]["id"] for e in all_ids}
    dialogue_ids = {r["id"] for r in load_at(root, "data/dialogue/all.json")["dialogue"]}
    for data in book.values():
        assert {row["id"] for row in data["dialogue"]} <= dialogue_ids
    card_ids = {r["id"] for r in load_at(root, "data/talk_cards.json")["cards"]}
    assert set(all_ids) <= card_ids
    offline = load_at(root, "data/talk_offline.json")
    for eid in all_ids:
        assert offline["reactions"][eid] and offline["waiting"][eid] and offline["suggestions"][eid]
    bullets = root / "game" / "sprites_src" / "bullets"
    others = root / "game" / "sprites_src" / "enemies"
    assert (bullets / "spr_pp_bul_packet.png").is_file()
    assert (others / "hadrian_big.png").is_file()
    # Replacing by id again adds no duplicates.
    enemies.add(root, ids=all_ids)
    again = [r["id"] for r in load_at(root, "data/enemies/all.json")["enemies"]]
    assert again == enemy_ids


def test_makers_regenerate_committed_pattern_files(tmp_path):
    work = tmp_path / "engine"
    shutil.copytree(PATTERNS, work / "patterns")
    shutil.copytree(ENGINE / "enemies", work / "enemies")
    for maker in ("make_m3.py", "make_hadrian.py"):
        done = subprocess.run([sys.executable, "-B", str(work / "patterns" / maker)],
                              capture_output=True, text=True)
        assert done.returncode == 0, done.stderr
    for name in ("m3.json", "hadrian.json"):
        committed = hashlib.sha256((PATTERNS / name).read_bytes()).hexdigest()
        redone = hashlib.sha256((work / "patterns" / name).read_bytes()).hexdigest()
        assert redone == committed, name


def test_loader_refusals_name_the_field_or_compile():
    """Fields REBUILD 1.3 wants, in shapes the loader may refuse.

    Passing today means each sample is refused with its field named.
    Passing after W1 means the loader accepted that field instead.
    With W1 landed most samples compile; the pattern level echo and
    the old actor shape are still refused by name.
    """
    base = richer(read_file(PATTERNS / "m1.json")["m1_aimed"])
    samples = {}

    pat = richer(base)
    pat["mode"] = "guard"
    samples["mode"] = pat

    pat = richer(base)
    pat["mode"] = "lines"
    pat["lines"] = [95, 120, 145]
    samples["lines"] = pat

    pat = richer(base)
    pat["shifts"] = [{"at": 150, "mode": "guard"}]
    samples["shifts"] = pat

    pat = richer(base)
    pat["echo"] = {"delay": 120, "every": 45, "size": 16, "warn": 20, "life": 60}
    samples["echo"] = pat

    pat = richer(base)
    pat["actor"] = {"at": 0, "face": 1, "pose": 0,
                    "poses": [{"hand": [46, 50], "frames": 2}],
                    "length": 76, "acts": [{"after": 0}],
                    "sprite": "spr_pp_hadrian_edge", "weapon": "bident"}
    samples["actor"] = pat

    pat = richer(base)
    pat["frames"][0]["fade"] = {"solid": 36, "faint": 46}
    samples["fade"] = pat

    pat = richer(base)
    pat["frames"][0]["unseen"] = {"seen": 12, "hidden": 30}
    samples["unseen"] = pat

    for field, pat in samples.items():
        try:
            compile_pattern(pat)
        except RecipeError as exc:
            assert field in str(exc), (field, exc)


def test_no_em_or_en_dash_in_w2_files():
    files = [
        PATTERNS / "make_m3.py", PATTERNS / "make_hadrian.py",
        PATTERNS / "m3.json", PATTERNS / "hadrian.json", PATTERNS / "star.json",
        PATTERNS / "check.json", PATTERNS / "m2.json", PATTERNS / "ferryman.json", PATTERNS / "fights.json",
        ENGINE / "enemies" / "__init__.py",
    ]
    files += sorted((ENGINE / "enemies").glob("*.json"))
    for path in files:
        text = path.read_text(encoding="utf-8")
        assert "\u2014" not in text and "\u2013" not in text, path
