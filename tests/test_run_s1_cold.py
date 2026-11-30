"""Pins for the S1 cold boot take (card t_c0bd0757, judge panel fix 4).

Why this file exists: the card's claim is a picture, and a picture cannot be pinned by a test. What CAN be
pinned is the take that produces it and the words it is captioned with, so that the next person to record
S1 cannot quietly record the old shape again:

  1. data/demo/run_s1_cold.json passes tools/play_demo.py's own validator, which is what the recorder reads;
  2. the menu press is at the step knowledge/DEMO-SCRIPT.md's S1 table carries for 0:11.80, read from the
     document rather than typed here, so the take and the script cannot drift;
  3. the NEW GAME press is AFTER S1's window closes, which is the whole change: the menu is what S1's last
     second shows, so the judge panel's first still is the menu and not the intro's star field;
  4. the take is long enough for S2 as well (the intro's 540 step pan and fades plus S2's 13.00 s of crawl),
     because the two shots come from one cold boot and a second launch would have no first boot to show;
  5. the take is a real cold boot and not a faked one: the script sets no environment flag to hide the save,
     and the three files that make a first boot are named in it, because the machine this runs on has all
     three (measured 2026-11-13, recorded in the script's own cold_boot block);
  6. the caption the shot carries is the script's own words and still says what the picture has to prove;
  7. tools/check_title_cold_boot.py, which measures that picture, can tell a struck CONTINUE from a plain one:
     its selftest draws both frames and fails if it cannot.

Run: python -m pytest tests/test_run_s1_cold.py -q
"""

from __future__ import annotations

import importlib.util
import json
import os
import re
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLS = os.path.join(ROOT, "tools")
SCRIPT = os.path.join(ROOT, "data", "demo", "run_s1_cold.json")
DEMO_SCRIPT = os.path.join(ROOT, "knowledge", "DEMO-SCRIPT.md")
SLICE = os.path.join(ROOT, "data", "slice.json")
TITLE_GML = os.path.join(ROOT, "game", "scripts", "pp_title", "pp_title.gml")
PLAY_DEMO = os.path.join(TOOLS, "play_demo.py")
CHECKER = os.path.join(TOOLS, "check_title_cold_boot.py")

S1_STEPS = 960
S2_STEPS = 780


def load_module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope="module")
def script():
    with open(SCRIPT, "r", encoding="utf-8") as handle:
        return json.load(handle)


def key_steps(script):
    return [event["step"] for event in script["events"] if event.get("kind") == "key"]


def test_the_take_passes_the_recorders_own_validator(script):
    play_demo = load_module(PLAY_DEMO, "pp_play_demo_for_s1")
    problems = play_demo.validate_script(script)
    assert problems == [], "run_s1_cold.json is not playable: %s" % problems
    assert play_demo.planned_seconds(script) == pytest.approx(40.0, abs=0.01)


def test_the_menu_press_is_the_scripts_own_clock(script):
    """The S1 table in DEMO-SCRIPT.md is the authority for 0:11.80; the take reads it, it does not repeat it."""
    with open(DEMO_SCRIPT, "r", encoding="utf-8") as handle:
        text = handle.read()
    match = re.search(r"\|\s*0:11\.80\s*\|\s*(\d+)\s*\|", text)
    assert match, "DEMO-SCRIPT.md's S1 table no longer carries the 0:11.80 row"
    documented = int(match.group(1))
    assert documented == 708, "the script's own step for 0:11.80 moved to %d" % documented
    presses = key_steps(script)
    assert presses, "the take presses no key, so no menu can open"
    assert presses[0] == documented, (
        "the menu press is at step %d and the S1 table says %d" % (presses[0], documented))


def test_the_menu_holds_through_the_end_of_s1(script):
    presses = key_steps(script)
    assert len(presses) == 2, "the take needs exactly two presses: the menu, then NEW GAME"
    menu, new_game = presses
    assert menu < S1_STEPS, "the menu must open inside S1"
    assert new_game > S1_STEPS, (
        "NEW GAME at step %d is inside S1 (%d), which would put the star field back at the shot's end"
        % (new_game, S1_STEPS))
    # 15.0 s is the judge panel's first still on a 180 s file (count * (0 + 0.5) / count)
    still_step = int(round(15.0 * 60))
    assert menu < still_step < new_game, (
        "the panel's 15.0 s still lands outside the menu window %d..%d" % (menu, new_game))


def test_the_take_is_long_enough_for_s2_from_the_same_boot(script):
    with open(TITLE_GML, "r", encoding="utf-8") as handle:
        gml = handle.read()
    intro_text = re.search(r"#macro\s+PP_TITLE_INTRO_TEXT\s+(\d+)", gml)
    assert intro_text, "pp_title.gml no longer defines PP_TITLE_INTRO_TEXT"
    crawl_start = key_steps(script)[1] + int(intro_text.group(1))
    end_step = script["checks"]["end_step"]
    assert end_step - crawl_start >= S2_STEPS, (
        "the take has %d crawl steps after the intro (from %d) and S2 needs %d"
        % (end_step - crawl_start, crawl_start, S2_STEPS))
    assert script["clock"]["max_steps"] >= end_step


def test_the_cold_boot_is_made_by_absence_and_not_by_a_flag(script):
    assert script["game"].get("env", {}) == {}, (
        "the take sets an environment flag: a cold boot has to be the files being absent, or the picture "
        "shows a launch no player can make")
    block = json.dumps(script["cold_boot"])
    for name in ("pp_title_seen.txt", "pp_save_01.json", "pp_save_01.json.bak"):
        assert name in block, "the recipe does not name %s, so it is not a cold boot" % name
    assert "sha256" in block, "the recipe does not print the hashes, so the restore is an intent and not evidence"


def test_the_record_is_the_delivered_frame(script):
    record = script["record"]
    assert (record["width"], record["height"], record["scale"], record["fps"]) == (768, 720, 3, 60)
    assert record["min_seconds"] >= 30
    assert record["out"].startswith("output/demo/")


def test_the_demo_script_still_carries_the_caption_and_the_clock():
    """The caption is the document's claim, so it is pinned in the document and nowhere else.

    The shot table also lives in data/slice.json when that card has landed, but this pin reads only
    knowledge/DEMO-SCRIPT.md: a pin that needs a file another card has not committed yet turns the commit
    gate red against a clean tree, which is what happened to the first version of this test.
    """
    with open(DEMO_SCRIPT, "r", encoding="utf-8") as handle:
        text = handle.read()
    caption = "Cold boot to menu takes 14 seconds. CONTINUE is dim, because nothing is saved yet."
    assert caption in text, "the demo script no longer claims the cold boot to menu"
    assert "### S1, the title, 0:00.00 to 0:16.00 (960 steps)" in text


def test_the_checker_can_tell_a_struck_continue_from_a_plain_one():
    checker = load_module(CHECKER, "pp_check_title_cold_boot")
    assert checker.main(["--selftest"]) == 0


def test_the_cut_takes_s1_from_this_take_the_moment_it_exists():
    """The cut is the other half of the card: S1's row is chosen by the take's presence, and both branches
    keep the shot table's 180.00 s and say in the verify file what S1 really is.

    The switch lives in tools/demo_cut_180.py, and that file carried another card's uncommitted title card
    and voiceover work when this pin was written (2026-11-13), so the pin skips while the tree's copy does
    not carry the switch yet. A missing function is the only reason to skip; a function that is present and
    wrong fails.
    """
    try:
        cut = load_module(os.path.join(TOOLS, "demo_cut_180.py"), "pp_demo_cut_for_s1")
    except ImportError as error:
        pytest.skip("tools/demo_cut_180.py does not import in this tree yet: %s" % error)
    if not hasattr(cut, "cold_boot_present"):
        pytest.skip("tools/demo_cut_180.py in this tree does not carry the S1 row switch yet")

    without = cut.segments(cold_boot=False)
    s1 = [row for row in without if row[0] == "S1"]
    assert [row[1] for row in s1] == ["output/demo/demo-talk-2026-10-26.mp4"], (
        "with no cold boot take, S1 must still be the old row and not a missing file")
    assert sum(row[3] for row in s1) == pytest.approx(16.0)
    assert sum(row[3] for row in without) == pytest.approx(180.0)
    prov = cut.provenance(cold_boot=False)
    assert "not the card's cold boot" in prov["S1"][1], (
        "the verify file must not claim the cold boot when the picture is the old take")
    assert cut.COLD_BOOT_SCRIPT in prov["S1"][1], (
        "the provenance has to name the take that replaces it")

    with_it = cut.segments(cold_boot=True)
    s1 = [row for row in with_it if row[0] == "S1"]
    assert [row[1] for row in s1] == [cut.COLD_BOOT_TAKE]
    assert (s1[0][2], s1[0][3]) == (0.0, 16.0), "S1 is the take's first 16.000 s"
    assert sum(row[3] for row in with_it) == pytest.approx(180.0), (
        "swapping S1's source must not move the shot table")
    prov = cut.provenance(cold_boot=True)
    assert prov["S1"] == cut.COLD_BOOT_S1_PROVENANCE
    assert "struck through" in prov["S1"][1]
    assert all(shot in prov for shot in ("S1", "S2", "S3", "S4", "S5", "S6"))
