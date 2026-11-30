"""Tests for tools/readme_badges.py: the block is a measurement, and a stale one is refused.

Card t_4f984c7b (SUB-KIT-FINAL). The tool exists for one property: a badge in the README may not
say something the tree no longer says. So the tests work on the two halves of that property.
What goes in: a run decides both the table and the picture, the region between the markers is the
only thing rewritten, and a missing marker stops the tool instead of appending a second block.
What comes out: `--verify` compares a fresh run against the README by plain equality, and a
README that says PASS where the run says FAIL is a refusal, not a warning.

No test here reruns the four real gates. Two of them take minutes, and a suite that waits on
them teaches the next lane to skip the suite. The last test instead holds the shipped README to
its own badge files, which catches a block and a picture that disagree, and the desktop rerun
happens when the tool is run.
"""

from __future__ import annotations

import json
import os

import pytest

import readme_badges as rb

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def result(slug="check_data", label="check_data", exit_code=0, command=None):
    return {
        "slug": slug,
        "label": label,
        "command": command or "python tools/%s.py" % slug,
        "exit": exit_code,
        "status": rb.status_of(exit_code),
        "seconds": 0.5,
    }


def readme_with_block(block, before="# Title\n\ntext\n\n", after="\n\n## Later\n\nmore prose\n"):
    return before + block + after


# --------------------------------------------------------------------------- the verdict


def test_status_of_reads_the_exit_code():
    assert rb.status_of(0) == "PASS"
    assert rb.status_of(1) == "FAIL"
    assert rb.status_of(3) == "FAIL"
    assert rb.status_of(None) == "TIMEOUT"


def test_the_four_gates_are_the_ones_the_checklist_runs():
    labels = [gate["label"] for gate in rb.GATES]
    assert labels == ["check_data", "check_cleanroom", "nes_audit_all", "play_demo --check"]
    assert rb.command_text(rb.GATES[3]) == "python tools/play_demo.py --check"
    for gate in rb.GATES:
        assert os.path.exists(os.path.join(ROOT, gate["tool"].replace("/", os.sep))), gate["tool"]


# --------------------------------------------------------------------------- the badge picture


def test_a_badge_is_svg_and_says_what_it_was_given():
    good = rb.render_badge("check_data", "PASS")
    bad = rb.render_badge("check_data", "FAIL")
    for svg, status in ((good, "PASS"), (bad, "FAIL")):
        assert svg.startswith("<svg")
        assert svg.rstrip().endswith("</svg>")
        assert "check_data" in svg and status in svg
        assert ROOT not in svg
    assert good != bad
    assert rb.render_badge("check_data", "PASS") == good


def test_a_badge_escapes_text_that_looks_like_markup():
    svg = rb.render_badge("a<b", "PASS")
    assert "&lt;" in svg and "a<b" not in svg


# --------------------------------------------------------------------------- the block


def test_the_block_lists_one_row_per_gate_and_parses_back():
    results = [result("check_data"), result("play_demo_check", "play_demo --check", 1)]
    block = rb.build_block(results)
    assert block.startswith(rb.START) and block.endswith(rb.END)
    rows = rb.parse_block(block)
    assert [row["label"] for row in rows] == ["check_data", "play_demo --check"]
    assert [row["status"] for row in rows] == ["PASS", "FAIL"]
    assert rows[1]["command"] == "python tools/play_demo_check.py"
    for row in rows:
        assert "docs/badges/" in block


def test_the_block_names_a_badge_path_per_gate():
    results = [result("check_data"), result("nes_audit_all", "nes_audit_all", 1)]
    block = rb.build_block(results)
    assert "docs/badges/check_data.svg" in block
    assert "docs/badges/nes_audit_all.svg" in block


def test_no_marker_pair_means_no_block():
    assert rb.find_block("# Title\n\ntext\n") is None
    assert rb.find_block(rb.START + "\nno end here\n") is None
    block = rb.build_block([result()])
    assert rb.find_block(block) == block


def test_replacing_the_block_leaves_the_rest_of_the_readme_alone():
    old = rb.build_block([result(exit_code=0)])
    text = readme_with_block(old)
    new = rb.build_block([result(exit_code=1)])
    updated = rb.replace_block(text, new)
    assert updated.startswith("# Title")
    assert updated.endswith("## Later\n\nmore prose\n")
    assert new in updated and old not in updated
    assert rb.replace_block("# no markers\n", new) is None


# --------------------------------------------------------------------------- the checks


def test_check_badges_finds_a_missing_file(tmp_path):
    block = rb.build_block([result()])
    text = readme_with_block(block)
    (tmp_path / "README.md").write_text(text, encoding="utf-8")
    problems = rb.check_badges([result()], str(tmp_path))
    assert problems and "missing" in problems[0]


def test_check_badges_finds_a_picture_that_disagrees(tmp_path):
    results = [result()]
    rb.write_badges(results, str(tmp_path))
    assert rb.check_badges(results, str(tmp_path)) == []
    rb.write_badges([result(exit_code=1)], str(tmp_path))
    problems = rb.check_badges(results, str(tmp_path))
    assert problems and "does not match" in problems[0]


def test_verify_accepts_a_readme_that_matches_the_run(tmp_path, capsys):
    results = [result()]
    # Built with the root it is verified against: since card t_cd5212b6 the block names the engine
    # modules the limits section is about, so a block built against one tree is not a block about
    # another (a fixture that mixed the two used to pass only because the block never read the tree).
    (tmp_path / "README.md").write_text(readme_with_block(rb.build_block(results, str(tmp_path))), encoding="utf-8")
    rb.write_badges(results, str(tmp_path))
    assert rb.verify(str(tmp_path), results=results) == 0
    assert "match this run" in capsys.readouterr().out


def test_verify_refuses_a_block_that_says_pass_when_the_gate_says_fail(tmp_path, capsys):
    """The negative control for the whole tool: last night's green against this morning's red."""
    claimed = [result()]
    (tmp_path / "README.md").write_text(readme_with_block(rb.build_block(claimed, str(tmp_path))), encoding="utf-8")
    rb.write_badges(claimed, str(tmp_path))
    assert rb.verify(str(tmp_path), results=[result(exit_code=1)]) == 1
    out = capsys.readouterr().out
    assert "stale" in out and "README says PASS, this run says FAIL" in out


def test_verify_refuses_a_readme_with_no_markers(tmp_path, capsys):
    (tmp_path / "README.md").write_text("# Title\n\nno block here\n", encoding="utf-8")
    assert rb.verify(str(tmp_path), results=[result()]) == 1
    assert "nothing to verify" in capsys.readouterr().out


def test_write_rewrites_the_block_and_the_badges(tmp_path, capsys):
    stale = [result(exit_code=1)]
    (tmp_path / "README.md").write_text(readme_with_block(rb.build_block(stale)), encoding="utf-8")
    fresh = [result(exit_code=0)]
    assert rb.write(str(tmp_path), results=fresh) == 0
    text = (tmp_path / "README.md").read_text(encoding="utf-8")
    assert "| PASS |" in text and "| FAIL |" not in text
    assert text.startswith("# Title") and text.endswith("more prose\n")
    for item in fresh:
        assert os.path.exists(os.path.join(str(tmp_path), "docs", "badges", item["slug"] + ".svg"))
    assert "wrote 1 badge file(s)" in capsys.readouterr().out


def test_write_refuses_a_readme_with_no_markers(tmp_path, capsys):
    (tmp_path / "README.md").write_text("# Title\n", encoding="utf-8")
    assert rb.write(str(tmp_path), results=[result()]) == 1
    assert "add the two markers first" in capsys.readouterr().out


def test_main_needs_exactly_one_mode(capsys):
    assert rb.main(["--list"]) == 0
    assert rb.main([]) == 2
    assert rb.main(["--write", "--verify"]) == 2


# --------------------------------------------------------------------------- the shipped README


def test_the_shipped_readme_carries_the_block_and_the_four_gates():
    with open(os.path.join(ROOT, "README.md"), encoding="utf-8") as fh:
        text = fh.read()
    block = rb.find_block(text)
    assert block is not None
    rows = rb.parse_block(block)
    assert [row["label"] for row in rows] == [gate["label"] for gate in rb.GATES]


def test_every_shipped_badge_is_the_picture_the_block_claims():
    """A block and a picture that disagree is the one failure a reader cannot see for himself."""
    with open(os.path.join(ROOT, "README.md"), encoding="utf-8") as fh:
        text = fh.read()
    rows = rb.parse_block(rb.find_block(text))
    assert rows
    for row in rows:
        path = os.path.join(ROOT, "docs", "badges", row["label"].replace(" ", "_") + ".svg")
        if "play_demo" in row["label"]:
            path = os.path.join(ROOT, "docs", "badges", "play_demo_check.svg")
        assert os.path.exists(path), path
        with open(path, encoding="utf-8") as fh:
            svg = fh.read()
        assert row["status"] in svg


# --------------------------------------------------------------------------- the pass lines section
# Card t_ba28318e, judge-panel fix 5: the panel could see a green badge and still had to trust it, so
# the page now carries the two data gates' own last lines. The rule is the same as the badges: the
# line is the run's, never a sentence typed into the page.


def test_the_block_quotes_the_two_data_gates_own_lines():
    results = [result("check_data"), result("check_cleanroom"), result("nes_audit_all", "nes_audit_all")]
    results[0]["tail"] = "check_data: all files pass"
    results[1]["tail"] = "check_cleanroom: no study reference, no foreign name, no foreign phrase, every module reviewed"
    results[2]["tail"] = "nes_audit_all: 412 file(s), 0 gated"
    block = rb.build_block(results)
    assert "## The pass lines, as the gates print them" in block
    assert "```text" in block
    assert "check_data: all files pass" in block
    assert "every module reviewed" in block
    # The other two gates end on a count that moves daily, so their lines stay off the page.
    assert "nes_audit_all: 412 file(s)" not in block


def test_a_failing_gate_puts_its_own_line_on_the_page_not_a_pass_line():
    results = [result(exit_code=1)]
    results[0]["tail"] = "4 problem(s) in 2 file(s)"
    block = rb.build_block(results)
    assert "4 problem(s) in 2 file(s)" in block
    assert "all files pass" not in block


def test_a_gate_that_printed_nothing_says_so_instead_of_reading_as_a_pass():
    results = [result()]
    results[0]["tail"] = ""
    block = rb.build_block(results)
    assert "check_data: printed no line on this run" in block


def test_run_gate_keeps_the_last_line_the_tool_printed(tmp_path):
    script = tmp_path / "loud.py"
    script.write_text("print('first line')\nprint('second line')\n", encoding="utf-8")
    got = rb.run_gate({"slug": "loud", "tool": "loud.py", "args": [], "label": "loud"}, root=str(tmp_path))
    assert got["status"] == "PASS"
    assert got["tail"] == "second line"
    quiet = tmp_path / "quiet.py"
    quiet.write_text("raise SystemExit(1)\n", encoding="utf-8")
    got = rb.run_gate({"slug": "quiet", "tool": "quiet.py", "args": [], "label": "quiet"}, root=str(tmp_path))
    assert got["status"] == "FAIL"
    assert got["tail"] == ""


# --------------------------------------------------------------------------- the receipts picture
# The screenshot the panel asked for is drawn from the ledger, so these tests hold the two things a
# picture can get wrong: never drawn, and drawn for a ledger that has since changed size.


def receipts_root(tmp_path, rows):
    (tmp_path / "data" / "receipts").mkdir(parents=True)
    ledger = tmp_path / "data" / "receipts" / "meta_receipts.jsonl"
    ledger.write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")
    return str(tmp_path)


def test_a_tree_with_no_ledger_draws_no_picture_and_reports_nothing(tmp_path):
    assert rb.write_receipts_shot(str(tmp_path)) is None
    assert rb.check_receipts_shot(str(tmp_path)) == []


def test_write_draws_the_receipts_picture_and_verify_reads_its_size(tmp_path):
    rows = [{"id": "r1", "name": "bake", "label": "measured", "value": 7, "source": "data/x.json:3"}]
    root = receipts_root(tmp_path, rows)
    (tmp_path / "README.md").write_text(readme_with_block(rb.build_block([result()], root)), encoding="utf-8")
    assert rb.write(root, results=[result()]) == 0
    assert os.path.exists(os.path.join(root, "docs", "bake_receipts.png"))
    assert rb.check_receipts_shot(root) == []
    assert rb.verify(root, results=[result()]) == 0


def test_a_missing_or_stale_receipts_picture_is_a_problem_not_a_pass(tmp_path):
    rows = [{"id": "r1", "name": "bake", "label": "measured", "value": 7, "source": "data/x.json:3"}]
    root = receipts_root(tmp_path, rows)
    assert any("missing" in problem for problem in rb.check_receipts_shot(root))
    from PIL import Image
    os.makedirs(os.path.join(root, "docs"), exist_ok=True)
    Image.new("RGB", (32, 32), (255, 255, 255)).save(os.path.join(root, "docs", "bake_receipts.png"))
    assert any("draws" in problem for problem in rb.check_receipts_shot(root))


def test_the_receipts_picture_is_drawn_from_the_rows_the_section_counts(tmp_path):
    rows = [{"id": "r1", "name": "bake", "label": "measured", "value": 7, "source": "data/x.json:3"},
            {"id": "r2", "name": "roll", "label": "inferred", "value": 3, "source": "none"}]
    root = receipts_root(tmp_path, rows)
    with open(rb.write_receipts_shot(root), "rb") as fh:
        head = fh.read(33)
    assert head[:8] == b"\x89PNG\r\n\x1a\n"
    width = int.from_bytes(head[16:20], "big")
    height = int.from_bytes(head[20:24], "big")
    assert (width, height) == rb.receipts_shot_size(2)


def test_the_receipts_section_names_the_ledger_and_the_verifier(tmp_path):
    rows = [{"id": "r1", "name": "bake", "label": "measured", "value": 7, "source": "data/x.json:3"},
            {"id": "r2", "name": "roll", "label": "inferred", "value": 3, "source": "none"}]
    root = receipts_root(tmp_path, rows)
    block = rb.build_block([result()], root)
    assert "## The bake receipts" in block
    assert "`%s`" % rb.RECEIPTS_LEDGER in block
    assert "`%s`" % rb.RECEIPTS_CHECK in block
    assert "2 receipt(s), measured 1, computed 0, inferred 1" in block
    assert "![bake receipts](%s)" % rb.RECEIPTS_SHOT in block


# --------------------------------------------------------------------------- the shipped README


def test_the_shipped_readme_carries_the_pass_lines_and_the_receipts_picture():
    with open(os.path.join(ROOT, "README.md"), encoding="utf-8") as fh:
        text = fh.read()
    block = rb.find_block(text)
    assert block is not None
    assert "## The pass lines, as the gates print them" in block
    assert "check_data: all files pass" in block
    assert "check_cleanroom: no study reference, no foreign name, no foreign phrase, every module reviewed" in block
    assert "## The bake receipts" in block
    assert os.path.exists(os.path.join(ROOT, rb.RECEIPTS_SHOT.replace("/", os.sep))), rb.RECEIPTS_SHOT


# --------------------------------------------------------------------------- the NES limits section
# Card t_cd5212b6, judge-panel fix 5: the page has to show where the hardware limits are enforced in
# code, with the module paths, and how to check the two gates. The section is written by this tool
# because the prose beside it is stamped by tools/readme_meta.py and may not be hand edited, so the
# tests hold it to the same rule as the badges: the page says what the code says, not what it said once.


def test_the_limits_section_names_every_module_that_enforces_a_limit():
    block = rb.build_block([result()])
    assert "## NES limits, enforced in code" in block
    for rel in (rb.ENGINE_LIMITS, rb.ENGINE_ROLE, rb.ENGINE_COLOUR, rb.PALETTE_PPU, rb.PALETTE_MASTER,
                rb.CHECKER_ASSET, rb.CHECKER_FRAME, rb.CHECKER_ALL, rb.CHECKER_RUNTIME,
                rb.CLEANROOM_REVIEW, rb.GEOGRAPHY_CARD):
        assert "`%s`" % rel in block, rel
    for command in ("python tools/check_data.py", "python tools/check_cleanroom.py"):
        assert command in block, command


def test_the_limits_section_carries_the_values_the_code_holds():
    """The frame size and the sprite budget are read, so a change in the module changes the page."""
    block = rb.build_block([result()])
    frame_w = rb.read_macro(ROOT, rb.ENGINE_LIMITS, "PP_FRAME_W")
    frame_h = rb.read_macro(ROOT, rb.ENGINE_LIMITS, "PP_FRAME_H")
    per_line = rb.read_constant(ROOT, rb.CHECKER_FRAME, "MAX_SPRITES_PER_LINE")
    oam = rb.read_constant(ROOT, rb.CHECKER_FRAME, "MAX_SPRITES")
    assert (frame_w, frame_h, per_line, oam) == (256, 240, 8, 64), "the NES frame constants moved"
    assert "PP_FRAME_W %d by PP_FRAME_H %d" % (frame_w, frame_h) in block
    assert "%d sprites on any scanline, %d in OAM" % (per_line, oam) in block


def test_a_missing_module_is_visible_on_the_page_rather_than_silent(tmp_path):
    """The negative control: a tree with no engine and no checkers must not read as a proof."""
    block = rb.build_block([result()], str(tmp_path))
    assert "(MISSING on this tree)" in block
    assert "unread" in block
    assert rb.read_macro(str(tmp_path), rb.ENGINE_LIMITS, "PP_FRAME_W") is None


def test_read_macro_and_read_constant_read_a_file_and_say_none_when_it_is_absent(tmp_path):
    (tmp_path / "m.gml").write_text(
        "// comment\n#macro PP_FRAME_W 256\n#macro PP_FRAME_H 240\n#macro PP_UNTINTED c_white\n",
        encoding="utf-8")
    assert rb.read_macro(str(tmp_path), "m.gml", "PP_FRAME_W") == 256
    assert rb.read_macro(str(tmp_path), "m.gml", "PP_FRAME_H") == 240
    assert rb.read_macro(str(tmp_path), "m.gml", "PP_UNTINTED") is None
    assert rb.read_macro(str(tmp_path), "m.gml", "PP_NOPE") is None
    assert rb.read_macro(str(tmp_path), "gone.gml", "PP_FRAME_W") is None

    (tmp_path / "t.py").write_text("TILE = 8\nAREA = 16\nMAX_COLOURS_ON_SCREEN = 25\n", encoding="utf-8")
    assert rb.read_constant(str(tmp_path), "t.py", "AREA") == 16
    assert rb.read_constant(str(tmp_path), "t.py", "NOPE") is None
    assert rb.read_constant(str(tmp_path), "gone.py", "AREA") is None


def test_the_shipped_readme_carries_the_limits_section():
    with open(os.path.join(ROOT, "README.md"), encoding="utf-8") as fh:
        text = fh.read()
    block = rb.find_block(text)
    assert block is not None
    assert "## NES limits, enforced in code" in block
    assert "`%s`" % rb.ENGINE_LIMITS in block
    assert "`%s`" % rb.CHECKER_ASSET in block
