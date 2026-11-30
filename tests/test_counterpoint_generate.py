"""Tests for card t_944ef2b6 (M1b): the counterpoint generator.

Each form gets a test that builds it and asserts the M1a checker reports zero
hard violations, that the voices stay inside their NES ranges, and that the
piece writes a readable MIDI plus a recipe. A determinism test proves the same
seed gives the same notes, and a round-trip test reads the MIDI back to confirm
it is a valid Standard MIDI File.
"""

from __future__ import annotations

import json
import os
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
TOOLS = os.path.join(ROOT, "tools")
COUNTERPOINT = os.path.join(TOOLS, "counterpoint")
for path in (COUNTERPOINT, TOOLS):
    if path not in sys.path:
        sys.path.insert(0, path)

import hook_score  # noqa: E402
import rules  # noqa: E402

import corpus_stats  # noqa: E402
import generate  # noqa: E402


def build(form, key="C major", seed=1):
    gen = generate.Generator(seed, key)
    lines, result, notes = generate.build_clean(gen, generate.BUILDERS[form])
    hard = generate.hard_count(result)
    assert hard == 0, "form %s: %d hard findings" % (form, hard)
    return gen, lines, result, notes


def assert_ranges(lines):
    for voice, notes in lines.items():
        lo, hi = rules.NES_RANGES[voice]
        for entry in notes:
            _slot, _dur, pitch = entry[0], entry[1], entry[2]
            assert lo <= pitch <= hi, "%s pitch %d outside %s" % (voice, pitch, (lo, hi))


def test_countermelody():
    _gen, lines, _result, _notes = build("countermelody")
    assert_ranges(lines)
    assert set(lines) == {"pulse 1", "pulse 2"}
    assert lines["pulse 1"], "countermelody needs a melody"


def test_countermelody_to_given_melody():
    """The countermelody form must accept a supplied melody, not only generate one."""
    gen = generate.Generator(1, "C major")
    melody = [(0, 2, 72), (2, 2, 74), (4, 2, 76), (6, 2, 79)]
    lines, result, _notes = generate.build_clean(
        gen, lambda g: generate.build_countermelody(g, melody_line=melody))
    assert generate.hard_count(result) == 0
    assert lines["pulse 1"] == melody


def test_canon():
    _gen, lines, _result, _notes = build("canon")
    assert_ranges(lines)
    assert set(lines) == {"pulse 1", "pulse 2"}


def test_canon_invertible():
    """The canon is built consonant at every shared instant, the invertible property."""
    gen = generate.Generator(1, "C major")
    lines, result, _notes = generate.build_clean(gen, generate.BUILDERS["canon"])
    assert generate.hard_count(result) == 0
    # Invertible counterpoint: swap the register of the two voices, so the
    # answer sits on top and the subject below, and the vertical intervals must
    # stay consonant. Transpose each line to the voice it now occupies.
    inverted = {
        "pulse 1": [(s, d, p + 12) for s, d, p in lines["pulse 2"]],
        "pulse 2": [(s, d, p - 12) for s, d, p in lines["pulse 1"]],
    }
    notes = {v: generate.to_notes(line) for v, line in inverted.items()}
    score = rules.Score.from_notes(notes, division=generate.DIVISION,
                                   time_sig=generate.TIME_SIG)
    inv_result = rules.analyse(score, profile="free")
    assert generate.hard_count(inv_result) == 0


def test_invention():
    _gen, lines, _result, _notes = build("invention")
    assert_ranges(lines)
    assert set(lines) == {"pulse 1", "pulse 2"}


def test_fugue():
    _gen, lines, _result, _notes = build("fugue")
    assert_ranges(lines)
    assert set(lines) == {"pulse 1", "pulse 2", "triangle"}


def test_continuo():
    _gen, lines, _result, _notes = build("continuo")
    assert_ranges(lines)
    assert set(lines) == {"pulse 1", "triangle"}
    # The bass walks: quarter notes, more than one pitch across the bars.
    bass_pitches = [p for _s, _d, p in lines["triangle"]]
    assert len(set(bass_pitches)) > 1


def test_deterministic():
    a = generate.Generator(3, "C major")
    b = generate.Generator(3, "C major")
    la, _ra, _na = generate.build_clean(a, generate.BUILDERS["fugue"])
    lb, _rb, _nb = generate.build_clean(b, generate.BUILDERS["fugue"])
    assert la == lb


def test_write_midi_and_recipe_round_trip(tmp_path):
    _gen, lines, result, notes = build("fugue")
    midi = str(tmp_path / "fugue.mid")
    recipe = str(tmp_path / "fugue.json")
    generate.write_midi(notes, midi)
    generate.write_recipe(notes, recipe, "fugue", "C major", 1, result)
    parsed = hook_score.read_smf(midi)
    assert parsed["division"] == generate.DIVISION
    assert len(parsed["tracks"]) == 3
    assert any(track["notes"] for track in parsed["tracks"])
    with open(recipe, "r", encoding="utf-8") as handle:
        payload = json.load(handle)
    assert payload["meta"]["form"] == "fugue"
    assert payload["meta"]["card"] == "t_944ef2b6"
    assert payload["sections"]


@pytest.mark.parametrize("key", ["C major", "A minor", "G major", "D minor"])
def test_keys(key):
    for form in generate.FORMS:
        build(form, key=key)


def test_no_long_dashes():
    """No em dash, en dash or similar long dash anywhere in the generator source."""
    src = os.path.join(COUNTERPOINT, "generate.py")
    with open(src, "r", encoding="utf-8") as handle:
        text = handle.read()
    for dash in ("\u2014", "\u2013", "\u2015", "\u2212"):
        assert dash not in text


def test_style_metrics_within_corpus_band():
    """The generated melody's step share lands inside the corpus target band.

    The generator weights its interval choices from M2's corpus statistics
    (data/counterpoint_targets.json), so the step share of a subject built from
    those weights should sit within the band the corpus measured for Bach. The
    countermelody form carries such a subject on pulse 1.
    """
    _gen, lines, _result, notes = build("countermelody")
    score = rules.Score.from_notes(notes, division=generate.DIVISION,
                                   time_sig=generate.TIME_SIG)
    measured = corpus_stats.melodic(score)["step_share"]
    targets = generate.Corpus().data
    band = targets["targets"]["melody"]["step_share"]
    assert band["min"] <= measured <= band["max"], (
        "step share %.3f outside corpus band %.3f..%.3f"
        % (measured, band["min"], band["max"]))
