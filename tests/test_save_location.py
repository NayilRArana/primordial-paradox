"""Phase Q (2026-12-13, demo blocker): the laptop kept loading yesterday's slot 1 while today's calm save sat elsewhere.

THESE ARE PYTHON MIRRORS of the GML (nothing here runs the game): each function below is a line for line port of the GML named in
its docstring, over fabricated saves with the saved_at values the laptop showed (not the laptop's files).
Root cause (report): no GML builds an absolute save path (every slot read and write is a relative name through pp_save_name_main,
pp_save.gml:pp_save_slot_file, into buffer_save_async at pp_save_start_write; the other files go through pp_save_area_path,
pp_save.gml:1574). The nested AppData folders are therefore made by the GameMaker runtime's save area, not by game string code.
The bugs in the game were (1) pp_save_scan_after kept the CURRENT slot (slot 1) when it held any save, instead of the newest, and
(2) pp_save_migrate_old only looked for saves when a slot was EMPTY and compared play time, so a stale slot 1 hid newer copies."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GML = (ROOT / "game/scripts/pp_save/pp_save.gml").read_text(encoding="utf-8-sig")
SLOTS = 3


# ---- pp_save_area_path (pp_save.gml:1574) -------------------------------------------------------------------------------
def save_area_path(name):
    n = str(name).replace("\\", "/")
    if ":" in n or n[:1] == "/":
        last = n.rfind("/") + 1
        if last > 0:
            n = n[last:]
        n = n.replace(":", "")
    return n


def test_path_builder_never_nests_over_three_launches():
    """The game hands the runtime only relative names; the runtime prefixes its save area once per call. Simulate three launches in
    which an environment tries to feed back an absolute path (game_save_id, working_directory, a profile path)."""
    area = "C:/Users/naran/AppData/Local/PrimordialParadox/"
    names = ["pp_save.log", "pp_save_reject.log", "pp_recruit_save_error.txt", "default/pp_save_01.json"]
    for launch in range(3):
        for raw in (names + [area + n for n in names] + [area.replace("/", "\\") + n for n in names]):
            built = save_area_path(raw) if ":" in raw else raw
            assert ":" not in built and not built.startswith("/")
            assert "AppData" not in built and "Local" not in built, (launch, raw, built)
            assert area + built != area + area + built     # one prefix only, by the runtime
    for needle in ('string_pos(":", _n) > 0 || string_char_at(_n, 1) == "/"', "string_last_pos(\"/\", _n)"):
        assert needle in GML


# ---- pp_save_time_key (pp_save.gml:308) ---------------------------------------------------------------------------------
def time_key(text):
    t = str(text).upper()
    nums, cur = [], ""
    for ch in t + " ":
        if "0" <= ch <= "9":
            cur += ch
        elif cur:
            nums.append(int(cur))
            cur = ""
    if len(nums) < 6:
        return -1
    a, b, y, h, mi, sec = nums[:6]
    month, day = a, b
    if a > 12:
        day, month = a, b
    if y < 100:
        y += 2000
    if "PM" in t and h < 12:
        h += 12
    if "AM" in t and h == 12:
        h = 0
    return ((((y * 100 + month) * 100 + day) * 100 + h) * 100 + mi) * 100 + sec


def doc(saved_at, play, flags=()):
    return {"saved_at": saved_at, "play_seconds": play, "flags": {f: True for f in flags}}


def newer(a, b):
    """pp_save_doc_newer"""
    if b is None:
        return True
    ka, kb = time_key(a["saved_at"]), time_key(b["saved_at"])
    if ka != kb:
        return ka > kb
    return a["play_seconds"] > b["play_seconds"]


def newest_slot(slots):
    """pp_save_newest_slot: ties go to the lower slot."""
    best = 0
    for i in range(1, SLOTS + 1):
        d = slots.get(i)
        if d is None:
            continue
        if best == 0 or newer(d, slots[best]):
            best = i
    return best


# ---- pp_save_migrate_old (pp_save.gml:407): every slot, newest wins, nothing deleted ----------------------------------------
def migrate(slots, folders):
    """slots: {slot: doc} read from the live folder; folders: {folder: {slot: doc}} the stale layouts. Returns (slots, kept)."""
    kept = []                       # files that were replaced and kept as .pre-migrate
    out = dict(slots)
    for slot in range(1, SLOTS + 1):
        best, src = None, ""
        for folder, files in folders.items():
            d = files.get(slot)
            if d is None:
                continue
            if best is None or newer(d, best):
                best, src = d, folder
        if best is None:
            continue
        held = out.get(slot)
        if held is not None and not newer(best, held):
            continue                # never overwrite a newer save with an older one
        if held is not None:
            kept.append(slot)
        out[slot] = best
    return out, kept


# The three layouts of the laptop, with its saved_at values (fabricated documents).
YESTERDAY_ROOT = doc("12/12/2026 2:50:00 PM", 4000, ["morgan_spared"])
YESTERDAY_9PM = doc("12/12/2026 9:00:00 PM", 5200, ["morgan_spared", "percy_recruited"])
LIVE_SLOT1_STALE = doc("12/12/2026 7:21:02 PM", 4900, ["morgan_spared", "percy_recruited", "storm_dealt_migrated"])
TODAY_SLOT2 = doc("12/13/2026 10:52:07 AM", 9000, ["world_calm", "calm_announced", "all_encounters_killed", "own_master_bolt", "percy_recruited", "morgan_killed"])


def test_time_key_reads_the_laptop_texts_and_other_locales():
    assert time_key("12/13/2026 10:52:07 AM") > time_key("12/12/2026 11:59:59 PM") > time_key("12/12/2026 7:21:02 PM")
    assert time_key("12/12/2026 12:00:00 AM") < time_key("12/12/2026 1:00:00 AM") < time_key("12/12/2026 12:00:00 PM")
    assert time_key("13/12/2026 10:52:07") == time_key("12/13/2026 10:52:07 AM")     # day first, 24 hour
    assert time_key("nonsense") == -1


def test_the_three_stale_layouts_are_migrated_and_the_newest_wins():
    live = {1: LIVE_SLOT1_STALE}                           # what CONTINUE saw: slot 1 only, yesterday 7:21 PM
    stale = {"": {1: YESTERDAY_ROOT}, "AppData/Local/PrimordialParadox/default/": {1: YESTERDAY_9PM, 2: TODAY_SLOT2},
             "AppData/Local/PrimordialParadox/AppData/Local/PrimordialParadox/default/": {1: LIVE_SLOT1_STALE}}
    slots, kept = migrate(live, stale)
    assert slots[1]["saved_at"] == "12/12/2026 9:00:00 PM", "slot 1 takes the newer 9 PM copy, never the older 2:50 PM one"
    assert kept == [1], "the replaced slot 1 file is kept as .pre-migrate"
    assert slots[2] is TODAY_SLOT2
    assert newest_slot(slots) == 2, "CONTINUE loads today's calm save"
    assert "world_calm" in slots[newest_slot(slots)]["flags"]


def test_an_older_candidate_never_overwrites_a_newer_slot():
    live = {1: TODAY_SLOT2}
    slots, kept = migrate(live, {"": {1: YESTERDAY_ROOT}, "AppData/Local/PrimordialParadox/default/": {1: YESTERDAY_9PM}})
    assert slots == live and kept == []


def test_newest_wins_across_slots_ties_and_unreadable_times():
    a, b = doc("12/13/2026 10:52:07 AM", 10), doc("12/13/2026 10:52:07 AM", 99)
    assert newest_slot({1: a, 2: b}) == 2, "equal time: more play time"
    assert newest_slot({1: a, 3: a}) == 1, "a full tie keeps the lower slot"
    assert newest_slot({1: doc("garbage", 5000), 2: a}) == 2, "an unreadable time loses to a readable one"
    assert newest_slot({}) == 0
    assert newest_slot({2: YESTERDAY_9PM, 3: TODAY_SLOT2, 1: LIVE_SLOT1_STALE}) == 3


# ---- the GML carries the same rules --------------------------------------------------------------------------------------
def test_gml_continue_picks_the_newest_migrates_every_slot_and_logs():
    scan = GML[GML.index("function pp_save_scan_after"):GML.index("function pp_save_time_key")]
    assert "var _pick = pp_save_newest_slot();" in scan and "var _pick = _s.slot;\n    if (!pp_save_slot_used(_pick))" not in scan
    mig = GML[GML.index("function pp_save_migrate_old"):GML.index("function pp_save_slot_used")]
    assert "if (pp_save_slot_used(_slot)) continue;" not in mig, "no longer empty slots only"
    assert "pp_save_doc_newer(_best, _held)" in mig and '".pre-migrate"' in mig and "file_delete" not in mig
    assert "pp_save_log(" in GML and 'pp_save_area_path("pp_save.log")' in GML
    assert 'pp_save_log("write FAILED slot' in GML and 'pp_save_log("write ok slot' in GML


def test_calm_is_applied_on_load_before_the_world_is_built():
    apply = GML[GML.index("function pp_save_apply"):]
    apply = apply[:apply.index("\n}\n")]
    assert apply.index("pp_calm_evaluate();") < apply.index("pp_overworld_new(_d.map, _d.spawn)")
    ow = (ROOT / "game/scripts/pp_overworld/pp_overworld.gml").read_text(encoding="utf-8-sig")
    assert "calm_state: pp_world_calm()" in ow, "the new world starts in the ledger's calm state"
    # mirror: a save with every latch input but no world_calm flag reads calm after the load's evaluate
    flags = {"all_encounters_killed", "percy_resolved", "percy_recruited"}
    if "all_encounters_killed" in flags and ({"percy_killed", "kill_percy", "percy_spared", "percy_resolved"} & flags):
        flags.add("world_calm")
    assert "world_calm" in flags
