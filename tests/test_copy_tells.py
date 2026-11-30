"""The humanizer pass, held down: the write-up and the six captions flag zero of the channel tells.

What this holds
    tools/check_copy_tells.py turns the four tells named in the Build for Your World channel on
    2026-10-26 (glowing dots, filler wording, no story to the CTA, a distracting cursor) into rules on
    the delivered text. This test asserts the two artifacts the judges read, the one page write-up and
    the six captions, come back with no flags at all, and that the checker still recognises the four
    tell phrases in a sample written to carry them. A checker that flags nothing is not a checker.

Run: python -m pytest tests/test_copy_tells.py -q
"""

from __future__ import annotations

import importlib.util
import os

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOL = os.path.join(ROOT, "tools", "check_copy_tells.py")


def load_tool():
    spec = importlib.util.spec_from_file_location("check_copy_tells", TOOL)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope="module")
def checker():
    return load_tool()


def test_write_up_flags_nothing(checker):
    result = checker.report()["write-up"]
    assert result["words"] > 0
    assert result["flags"] == [], "the write-up still carries: %r" % result["flags"]


def test_captions_flag_nothing(checker):
    result = checker.report()["captions"]
    assert result["words"] > 0
    assert result["flags"] == [], "a caption still carries: %r" % result["flags"]


def test_the_four_tells_are_recognised(checker):
    """A sample carrying one instance of each tell must raise all four rules, or the pass is blind."""
    sample = (
        "In today's fast moving world our glowing dot pattern is a seamless way to elevate your brand. "
        "Move the custom cursor and everything feels alive. It looks good, and users leave."
    )
    rules = {flag["rule"] for flag in checker.check_text(sample)}
    assert rules == set(checker.CHANNEL_TELLS), "the checker missed a tell: %r" % sorted(rules)


def test_a_long_dash_and_a_question_are_flags(checker):
    for bad in ("A gate that says yes\u2014and nothing else.", "Ever wondered what a gate does?"):
        rules = {flag["rule"] for flag in checker.check_text(bad)}
        assert "filler" in rules, "%r was not flagged" % bad
