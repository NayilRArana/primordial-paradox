import json
import os

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PP_SAVE_MAX_FLAG_CHARS = 64


def _load_json(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def load_encounters():
    data = _load_json(os.path.join(ROOT, "data", "encounters", "all.json"))
    return data["encounters"]


def load_flags():
    data = _load_json(os.path.join(ROOT, "data", "flags.json"))
    return list(data["flags"])


def load_scene_ids():
    scene_dir = os.path.join(ROOT, "data", "scenes")
    ids = set()
    if not os.path.isdir(scene_dir):
        return ids
    for name in sorted(os.listdir(scene_dir)):
        if not name.endswith(".json"):
            continue
        try:
            data = _load_json(os.path.join(scene_dir, name))
        except (OSError, ValueError):
            continue
        stack = [data]
        while stack:
            item = stack.pop()
            if isinstance(item, dict):
                if "id" in item and isinstance(item["id"], str):
                    ids.add(item["id"])
                stack.extend(item.values())
            elif isinstance(item, list):
                stack.extend(item)
    return ids


def counted_encounters(encounters):
    return [row for row in encounters if counts_for_unlock(row)]


def make_ledger(flags=None, counters=None):
    ledger = {
        "flags": dict(flags or {}),
        "counters": {"bosses_spared": 0, "regulars_spared": 0, "bosses_killed": 0, "regulars_killed": 0},
    }
    if counters:
        ledger["counters"].update(counters)
    return ledger


def ledger_flag(ledger, name):
    if not isinstance(ledger, dict):
        return False
    return bool(ledger.get("flags", {}).get(name, False))


def ledger_set_flag(ledger, name, value=True):
    ledger.setdefault("flags", {})[name] = bool(value)


def encounter_kill_flag(encounter_id):
    return "kill_" + str(encounter_id)


def counts_for_unlock(enc):
    if enc.get("forced_defeat"):
        return False
    if enc.get("unlock_exempt"):
        return False
    return True


def first_missing(ledger, encounters):
    if ledger is None or not isinstance(ledger, dict):
        return "ledger"
    if encounters is None:
        return "data"
    counters = ledger.get("counters", {})
    if counters.get("bosses_spared", 0) + counters.get("regulars_spared", 0) > 0:
        return "spared"
    counted = 0
    for row in encounters:
        if not counts_for_unlock(row):
            continue
        counted += 1
        if not ledger_flag(ledger, encounter_kill_flag(row["id"])):
            return str(row["id"])
    if counted <= 0:
        return "data"
    return ""


def all_killed(ledger, encounters):
    return first_missing(ledger, encounters) == ""


def calm_condition(ledger, encounters):
    if not all_killed(ledger, encounters):
        return False
    return ledger_flag(ledger, "percy_killed") or ledger_flag(ledger, "kill_percy")


def credit_story_kills(ledger):
    if ledger is None or not isinstance(ledger, dict):
        return
    pairs = [("morgan_killed", "kill_morgan_gate"), ("sailor_killed", "kill_tutorial_sailors")]
    for story_flag, kill_flag in pairs:
        if ledger_flag(ledger, story_flag) and not ledger_flag(ledger, kill_flag):
            ledger_set_flag(ledger, kill_flag, True)


def all_encounters_killed_latch(ledger, encounters):
    if ledger_flag(ledger, "all_encounters_killed"):
        return False
    if not all_killed(ledger, encounters):
        return False
    ledger_set_flag(ledger, "all_encounters_killed", True)
    return True


def evaluate(ledger, encounters):
    if ledger is None or not isinstance(ledger, dict):
        return False
    if encounters is None:
        return False
    credit_story_kills(ledger)
    all_encounters_killed_latch(ledger, encounters)
    if ledger_flag(ledger, "world_calm"):
        return False
    if not calm_condition(ledger, encounters):
        return False
    ledger_set_flag(ledger, "world_calm", True)
    return True


def save_scene_flag_id(name):
    if isinstance(name, str) and name.startswith("scene_") and len(name) > len("scene_"):
        return name[len("scene_"):]
    return ""


def save_flag_allowed(name, known_flags, scene_ids):
    if not isinstance(name, str) or name == "":
        return False
    if len(name) > PP_SAVE_MAX_FLAG_CHARS:
        return False
    if " " in name:
        return False
    if name in known_flags:
        return True
    scene = save_scene_flag_id(name)
    if scene != "":
        return scene in scene_ids
    if name[:5] == "trig_":
        return True
    return False


@pytest.fixture(scope="module")
def encounters():
    return load_encounters()


@pytest.fixture(scope="module")
def known_flags():
    return load_flags()


@pytest.fixture(scope="module")
def scene_ids():
    return load_scene_ids()


@pytest.fixture(scope="module")
def counted(encounters):
    return counted_encounters(encounters)


def test_reference_kill_flag_and_counts_for_unlock():
    assert encounter_kill_flag("quay_rats") == "kill_quay_rats"
    assert encounter_kill_flag(7) == "kill_7"
    assert counts_for_unlock({"id": "morgan_gate"}) is True
    assert counts_for_unlock({"id": "x", "forced_defeat": True}) is False
    assert counts_for_unlock({"id": "percy", "unlock_exempt": True}) is False
    assert counts_for_unlock({"id": "x", "forced_defeat": False, "unlock_exempt": False}) is True


def test_reference_first_missing_all_killed_calm_condition_synthetic():
    rows = [{"id": "a"}, {"id": "b", "unlock_exempt": True}, {"id": "c"}]
    ledger = make_ledger()
    assert first_missing(ledger, rows) == "a"
    ledger_set_flag(ledger, "kill_a", True)
    assert first_missing(ledger, rows) == "c"
    ledger_set_flag(ledger, "kill_c", True)
    assert first_missing(ledger, rows) == ""
    assert all_killed(ledger, rows) is True
    assert calm_condition(ledger, rows) is False
    ledger_set_flag(ledger, "kill_percy", True)
    assert calm_condition(ledger, rows) is True
    assert first_missing(None, rows) == "ledger"
    assert first_missing(ledger, None) == "data"
    assert first_missing(ledger, []) == "data"


def test_reference_credit_story_kills_pairs():
    ledger = make_ledger({"morgan_killed": True})
    credit_story_kills(ledger)
    assert ledger_flag(ledger, "kill_morgan_gate") is True
    assert ledger_flag(ledger, "kill_tutorial_sailors") is False
    ledger2 = make_ledger({"sailor_killed": True})
    credit_story_kills(ledger2)
    assert ledger_flag(ledger2, "kill_tutorial_sailors") is True
    ledger3 = make_ledger({"morgan_killed": False, "sailor_killed": False})
    credit_story_kills(ledger3)
    assert ledger_flag(ledger3, "kill_morgan_gate") is False


def test_real_counted_set_matches_declared_scope(encounters, counted):
    ids = [row["id"] for row in counted]
    # the six quay fights are the core of the unlock; new counted rows may be added, none of these may drop out
    assert {"morgan_gate", "quay_gull", "quay_rats", "quay_knot", "quay_officer", "quay_wave"} <= set(ids)
    for row in counted:
        assert not row.get("forced_defeat")
        assert not row.get("unlock_exempt")


def test_real_empty_ledger_names_first_counted(encounters, counted):
    ledger = make_ledger()
    assert first_missing(ledger, encounters) == counted[0]["id"]
    assert all_killed(ledger, encounters) is False
    assert calm_condition(ledger, encounters) is False


def test_real_all_counted_kills_without_percy(encounters, counted):
    ledger = make_ledger({encounter_kill_flag(row["id"]): True for row in counted})
    assert first_missing(ledger, encounters) == ""
    assert all_killed(ledger, encounters) is True
    assert calm_condition(ledger, encounters) is False
    assert evaluate(ledger, encounters) is False
    assert ledger_flag(ledger, "all_encounters_killed") is True
    assert ledger_flag(ledger, "world_calm") is False


def test_real_all_counted_kills_plus_percy_gives_calm(encounters, counted):
    flags = {encounter_kill_flag(row["id"]): True for row in counted}
    flags["percy_killed"] = True
    ledger = make_ledger(flags)
    assert calm_condition(ledger, encounters) is True
    ledger2 = make_ledger({encounter_kill_flag(row["id"]): True for row in counted})
    ledger2["flags"]["kill_percy"] = True
    assert calm_condition(ledger2, encounters) is True


def test_real_one_spare_makes_first_missing_spared(encounters, counted):
    flags = {encounter_kill_flag(row["id"]): True for row in counted}
    flags["percy_killed"] = True
    ledger = make_ledger(flags, {"regulars_spared": 1})
    assert first_missing(ledger, encounters) == "spared"
    assert all_killed(ledger, encounters) is False
    assert calm_condition(ledger, encounters) is False
    ledger_boss = make_ledger(flags, {"bosses_spared": 1})
    assert first_missing(ledger_boss, encounters) == "spared"


def test_real_kill_counter_alone_never_credits_missing_flag(encounters, counted):
    ledger = make_ledger({}, {"regulars_killed": 99, "bosses_killed": 99})
    assert first_missing(ledger, encounters) == counted[0]["id"]
    assert all_killed(ledger, encounters) is False
    flags = {encounter_kill_flag(row["id"]): True for row in counted[1:]}
    ledger_partial = make_ledger(flags, {"regulars_killed": 99})
    assert first_missing(ledger_partial, encounters) == counted[0]["id"]
    assert all_killed(ledger_partial, encounters) is False


def test_real_story_flag_morgan_killed_credits_kill_morgan_gate(encounters, counted):
    flags = {encounter_kill_flag(row["id"]): True for row in counted if row["id"] != "morgan_gate"}
    flags["morgan_killed"] = True
    ledger = make_ledger(flags)
    assert ledger_flag(ledger, "kill_morgan_gate") is False
    credit_story_kills(ledger)
    assert ledger_flag(ledger, "kill_morgan_gate") is True
    assert all_killed(ledger, encounters) is True


def test_real_evaluate_latches_once_and_returns_true_only_first_time(encounters, counted):
    flags = {encounter_kill_flag(row["id"]): True for row in counted}
    flags["percy_killed"] = True
    ledger = make_ledger(flags)
    assert evaluate(ledger, encounters) is True
    assert ledger_flag(ledger, "all_encounters_killed") is True
    assert ledger_flag(ledger, "world_calm") is True
    assert evaluate(ledger, encounters) is False
    assert evaluate(ledger, encounters) is False


def test_percy_walk_and_police_encounters_never_count(encounters):
    for row in encounters:
        eid = str(row["id"])
        if eid == "percy" or eid.startswith("walk_") or eid.startswith("police_") or "percy" in eid:
            assert counts_for_unlock(row) is False
    synthetic = [
        {"id": "percy", "unlock_exempt": True},
        {"id": "walk_patrol", "forced_defeat": True},
        {"id": "police_stop", "unlock_exempt": True},
        {"id": "percy_rematch", "forced_defeat": True},
    ]
    for row in synthetic:
        assert counts_for_unlock(row) is False
    # in the real data, percy and every walk_ and police_ row is excluded from the unlock set
    counted_ids = {str(row["id"]) for row in encounters if counts_for_unlock(row)}
    assert "percy" not in counted_ids
    assert not any(i.startswith("walk_") or i.startswith("police_") for i in counted_ids)


def test_save_flag_allowed_reference_rules(known_flags, scene_ids):
    assert known_flags
    assert save_flag_allowed(known_flags[0], known_flags, scene_ids) is True
    assert save_flag_allowed("trig_anything_here", known_flags, scene_ids) is True
    assert save_flag_allowed("trig_", known_flags, scene_ids) is True
    assert save_flag_allowed("", known_flags, scene_ids) is False
    assert save_flag_allowed("has space", known_flags, scene_ids) is False
    assert save_flag_allowed("x" * 65, known_flags, scene_ids) is False
    assert save_flag_allowed("x" * 64 + " ", known_flags, scene_ids) is False
    assert save_flag_allowed("unknown_flag_not_declared", known_flags, scene_ids) is False
    assert save_flag_allowed(None, known_flags, scene_ids) is False
    assert save_flag_allowed("scene_no_such_scene_xyz", known_flags, scene_ids) is False
    if scene_ids:
        real_scene = sorted(scene_ids)[0]
        assert save_flag_allowed("scene_" + real_scene, known_flags, scene_ids) is True


def test_every_counted_kill_flag_is_declared_and_allowed(encounters, counted, known_flags, scene_ids):
    for row in counted:
        flag = encounter_kill_flag(row["id"])
        assert flag in known_flags
        assert save_flag_allowed(flag, known_flags, scene_ids) is True


def test_calm_and_story_flags_are_allowed(known_flags, scene_ids):
    for flag in ["world_calm", "all_encounters_killed", "percy_killed", "morgan_killed", "sailor_killed"]:
        assert save_flag_allowed(flag, known_flags, scene_ids) is True


def test_save_document_round_trip_with_real_flags(encounters, counted, known_flags, scene_ids):
    flags = {encounter_kill_flag(row["id"]): True for row in counted}
    flags["percy_killed"] = True
    flags["world_calm"] = True
    flags["all_encounters_killed"] = True
    flags["morgan_killed"] = True
    flags["sailor_killed"] = True
    ledger = make_ledger(flags)
    snapshot = {name: value for name, value in ledger["flags"].items() if value is True}
    text = json.dumps({"flags": snapshot}, sort_keys=True)
    loaded = json.loads(text)
    assert loaded["flags"] == snapshot
    restored = make_ledger(loaded["flags"])
    for name in loaded["flags"]:
        assert save_flag_allowed(name, known_flags, scene_ids) is True
        assert ledger_flag(restored, name) is True
    assert all_killed(restored, encounters) is True
    assert calm_condition(restored, encounters) is True
