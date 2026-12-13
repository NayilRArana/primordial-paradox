"""Round 8: Morgan teleport back, bridge invisible wall, dealer findable after Morgan.

Nayil, 2026-12-03, after playing the build: after defeating Morgan at the bridge
the player was teleported back to Morgan's old spot (7,9), there was an invisible
wall at the bridge, and the dealer could not be found.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load(rel):
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


def quay_map():
    for m in load("data/maps/all.json")["maps"]:
        if m["id"] == "southampton_town_quay":
            return m
    raise AssertionError("quay map missing")


def scene(scene_id):
    for s in load("data/scenes/all.json")["scenes"]:
        if s["id"] == scene_id:
            return s
    raise AssertionError("scene missing: " + scene_id)


def actor(actor_id):
    for a in quay_map()["actors"]:
        if a["id"] == actor_id:
            return a
    raise AssertionError("actor missing: " + actor_id)


def test_morgan_spare_and_kill_scenes_start_where_the_fight_happened():
    # Bug 1: both outcome scenes started at (7,9), Morgan's old spot before the
    # round 3 move, so pp_scene_world_place teleported the hero back there.
    enc = scene("quay_morgan_encounter")["start"]
    assert (enc["x"], enc["y"]) == (23, 30)
    for sid in ("quay_morgan_spare", "quay_morgan_kill"):
        st = scene(sid)["start"]
        assert (st["x"], st["y"]) == (enc["x"], enc["y"]), (
            "%s starts at %r, the fight started at %r" % (sid, st, enc))


def test_no_morgan_scene_still_uses_the_old_spot():
    for s in load("data/scenes/all.json")["scenes"]:
        if "morgan" in s["id"]:
            st = s.get("start", {})
            assert (st.get("x"), st.get("y")) != (7, 9), s["id"]
            assert (st.get("x"), st.get("y")) != (6, 9), s["id"]


def test_morgan_leaves_the_bridge_once_resolved_by_kill_or_spare():
    # Bug 2 (actor half): Morgan is spared as well as killed (morgan_resolved is
    # set by both outcomes in data/encounters/all.json), and the bridge is
    # ahead afterwards, so he must not be placed on the bridge tile again.
    enc = next(e for e in load("data/encounters/all.json")["encounters"]
               if e["id"] == "morgan_gate")
    assert "morgan_resolved" in enc["flags_on_kill"]
    assert "morgan_resolved" in enc["flags_on_spare"]
    # 2026-12-12 (laptop playtest): Morgan is gone after ANY resolution, killed or spared (morgan_resolved).
    assert actor("morgan")["gone_flag"] == "morgan_resolved"


def test_bridge_deck_tiles_are_walkable_and_not_solid_triggers():
    # Bug 2 (wall half): the bridge deck is x 22 to 24, y 32 to 34. Every deck
    # tile must be walkable in the collision grid, and no non-touch (solid)
    # trigger may sit on a deck tile, or the hero would stop against an
    # invisible wall there.
    m = quay_map()
    for y in (32, 33, 34):
        for x in (22, 23, 24):
            assert m["collision"][y][x] == "0", (x, y)
    for t in m["triggers"]:
        if t["x"] in (22, 23, 24) and t["y"] in (32, 33, 34) and t["kind"] != "marker":
            # Wild markers stay walkable in pp_world_blocked; only pedestrian
            # markers and non-touch triggers are solid, so markers are excluded.
            assert t.get("touch") is True, t


def test_pier_save_is_touch_so_it_is_not_an_invisible_wall_on_the_bridge():
    # Bug 2 (wall half): quay_rest_pier sat at (23,35) on the pier approach as
    # a confirm trigger, and pp_world_blocked makes every non-touch trigger
    # solid, so the centre column of the bridge was blocked by a tile with
    # nothing visible on it. Chance to cross must not depend on sidestepping it.
    trig = next(t for t in quay_map()["triggers"] if t["id"] == "quay_rest_pier")
    assert trig.get("touch") is True


def test_wind_gate_opens_on_morgan_resolved_with_dialogue_before_it():
    # The intended block before Morgan is visible: the wind gate dialogue.
    m = quay_map()
    wind = [t for t in m["triggers"] if t["id"] == "quay_bridge_wind"]
    assert len(wind) == 3
    for t in wind:
        assert t["condition"] == "!morgan_resolved"
        assert t.get("touch") is True
    dlg = load("data/dialogue/all.json")
    rows = dlg["dialogue"] if isinstance(dlg, dict) else dlg
    pages = []
    for row in rows:
        if isinstance(row, dict) and row.get("id") == "quay_bridge_wind":
            pages = row["pages"]
    assert pages, "wind dialogue missing"
    text = " ".join(l for p in pages for l in p.get("lines", []))
    assert "Morgan" in text


def test_dealer_is_findable_on_the_quay_after_morgan_not_only_when_calm():
    # Bug 3: the dealer was calm_only, i.e. placed only once all_encounters_
    # killed, which a normal run never reaches before the quay is done. He now
    # carries the morgan_resolved condition, on the quay, with a shop.
    d = actor("bloke_bins")
    assert d["kind"] == "dealer"
    assert d.get("condition") == "morgan_resolved"
    assert not d.get("calm_only")
    assert d["shop"] == "bloke_by_the_bins"
    assert (d["x"], d["y"]) == (41, 18)
    assert quay_map()["collision"][d["y"]][d["x"]] == "0"


def test_actor_placement_reads_a_condition_flag_and_refresh_removes_gone_actors():
    # The GML half of bugs 2 and 3: pp_overworld_actor_new honours a condition
    # flag, and the live refresh removes any actor the rule now refuses, so
    # Morgan leaves and the dealer arrives in the same session, not only on a
    # map reload.
    src = (ROOT / "game/scripts/pp_overworld/pp_overworld.gml").read_text(encoding="utf-8")
    assert 'variable_struct_exists(_a, "condition")' in src
    refresh = src.split("function pp_overworld_actors_refresh", 1)[1].split("\nfunction ", 1)[0]
    assert "variable_struct_remove(_world.actors, _key)" in refresh
    assert "calm_hide" not in refresh.split("variable_struct_remove")[0].splitlines()[-1]
    sync = src.split("function pp_calm_world_sync", 1)[1].split("\nfunction ", 1)[0]
    assert "pp_overworld_actors_refresh(_world)" in sync


def test_dealer_condition_is_in_the_actor_schema():
    schema = load("data/schemas/maps.schema.json")
    props = schema["$defs"]["actor"]["properties"]
    assert "condition" in props


def test_boss_intro_uses_the_percy_intro_dialogue_and_stance_art():
    # The screen Nayil asked to see exists and is wired: the Percy encounter
    # carries the intro dialogue, and the battle field draws the stance image
    # while that intro runs.
    enc = next(e for e in load("data/encounters/all.json")["encounters"] if e["id"] == "percy")
    assert enc["intro_dialogue"] == "quay_percy_intro"
    battle = (ROOT / "game/scripts/pp_battle_director/pp_battle_director.gml").read_text(encoding="utf-8")
    assert 'pp_art_draw("boss_stance_r3"' in battle
    assert "quay_percy_intro" in battle
    # R8: the stance stays behind the intro dialogue (message phase), not only
    # for the 18 intro steps, and it leaves when that board closes.
    assert "_battle.intro_stance = true" in battle
    assert "intro_stance" in battle
    assert "_battle.intro_stance = false" in battle
    # And the battle sprites do not draw over the stance during the intro.
    assert "_intro_stance_on" in battle


def test_every_percy_intro_variant_opens_with_the_title():
    # R8: the title only lived in the base row, and pp_morality_dialogue_id
    # replaces it with a __k variant in every normal run (Morgan must be
    # killed or spared first), so the PERCY SKYE title never showed.
    dlg = load("data/dialogue/all.json")
    rows = {r["id"]: r for r in dlg["dialogue"]}
    for vid in ("quay_percy_intro", "quay_percy_intro__k0", "quay_percy_intro__k1",
                "quay_percy_intro__k2", "quay_percy_intro__k3"):
        assert vid in rows, vid
        text = json.dumps(rows[vid])
        # 2026-12-12: the banner owns the title; the dialogue must not repeat it.
        assert "PERCY SKYE" not in text, vid
        assert "Reincarnation of Poseidon" not in text, vid


def test_save_and_flag_triggers_are_walk_onto_not_invisible_walls():
    # R8 audit (same class as quay_rest_pier): a save or flag trigger without
    # touch is solid in pp_world_blocked, so a plain floor tile would stop
    # the hero with nothing visible on it. Doors (map) and talk targets
    # (scene, persona, say, battle) are meant to be faced from in front.
    for m in load("data/maps/all.json")["maps"]:
        for t in m.get("triggers", []):
            if t.get("kind") in ("save", "flag"):
                assert t.get("touch") is True, (m["id"], t)
