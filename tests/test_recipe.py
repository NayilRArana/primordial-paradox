from fractions import Fraction

import pytest

from bhe import fixed as fx
from bhe import recipe
from helpers import GAME_PATTERNS, M1, frame, pattern


def compiled(*frames, **over):
    return recipe.compile_pattern(pattern(*frames, **over))


def test_decimals_are_exact():
    assert recipe.to_fixed(Fraction("1.2"), 256) == 307
    assert recipe.to_fixed(Fraction("1.2"), fx.VEL_PX) == 78643
    assert recipe.read_file(M1)["m1_aimed"]["frames"][0]["speed"] == Fraction("1.6")


def test_spread_is_centred_on_the_angle_and_symmetric():
    ev = compiled(frame(count=5, spread=80, angle=90, speed=2)).events
    assert [e.angle // fx.DEG for e in ev] == [50, 70, 90, 110, 130]
    assert [e.fan // fx.DEG for e in ev] == [-40, -20, 0, 20, 40]
    assert {e.speed for e in ev} == {2 * fx.SPEED_PX}


def test_single_bullet_ignores_spread():
    ev = compiled(frame(count=1, spread=90, angle=180)).events
    assert (ev[0].angle, ev[0].fan) == (180 * fx.DEG, 0)


def test_order_is_time_then_member_then_file_order():
    p = compiled(frame(at=10, count=3, delay=5), frame(at=10, count=2, delay=0, size=16))
    assert [(e.at, e.index, e.size) for e in p.events] == [
        (10, 0, 8), (10, 0, 16), (10, 1, 16), (15, 1, 8), (20, 2, 8)]


def test_mercy_bands_drop_groups_and_scale_speed():
    raw = pattern(frame(speed=Fraction("1.2")), frame(at=5, min_band=1, speed=Fraction("3.8")), frame(at=9, min_band=2))
    assert [e.at for e in recipe.compile_pattern(raw).events] == [0]
    one = recipe.compile_pattern(raw, 1, Fraction("1.15")).events
    assert [e.at for e in one] == [0, 5]
    assert one[0].speed == recipe.to_fixed(Fraction("1.38"), fx.SPEED_PX)
    assert one[1].speed == 4 * fx.SPEED_PX             # the 4 px limit
    assert len(recipe.compile_pattern(raw, 2).events) == 3
    for bad in ((3, 1), (0, 2), (0, Fraction(1, 2))):
        with pytest.raises(recipe.RecipeError):
            recipe.compile_pattern(raw, *bad)


@pytest.mark.skipif(not GAME_PATTERNS.exists(), reason="the parent game checkout is not here")
def test_every_game_pattern_compiles():
    found = recipe.read_file(GAME_PATTERNS)
    assert len(found) >= 73
    for raw in found.values():
        for band in range(3):
            recipe.compile_pattern(raw, band)


@pytest.mark.parametrize("over, named", [
    ({"speed": 9}, "speed"), ({"speed": -1}, "speed"), ({"count": 0}, "count"), ({"count": True}, "count"),
    ({"delay": Fraction(1, 2)}, "delay"), ({"size": 12}, "size"), ({"life": 3}, "life"), ({"at": 900}, "at"),
    ({"origin": "middle"}, "origin"), ({"origin": {"x": 300, "y": 0}}, "origin.x"), ({"speeed": 1}, "speeed"),
    ({"angle": "90"}, "angle"), ({"curve": 7}, "curve"), ({"accel": Fraction(1, 10)}, "accel"), ({"min_band": 3}, "min_band"),
    ({"wobble": {"amp": 9, "period": 60}}, "wobble.amp"), ({"wobble": {"amp": 1, "period": 5}}, "wobble.period"),
    ({"jitter_angle": 200}, "jitter_angle"),
])
def test_bad_values_are_refused_by_name(over, named):
    with pytest.raises(recipe.RecipeError, match=named):
        compiled(frame(**over))


def test_missing_field_and_bad_pattern_level_fields():
    f = frame()
    del f["life"]
    with pytest.raises(recipe.RecipeError, match="life: missing"):
        compiled(f)
    with pytest.raises(recipe.RecipeError, match="aim"):
        compiled(frame(), aim="homing")
    with pytest.raises(recipe.RecipeError, match="frames"):
        compiled()


def test_an_ignored_angle_is_reported_not_silent():
    assert any("angle has no effect" in n for n in compiled(frame(angle=90), aim="at_marker").notes)
    assert compiled(frame(angle=90)).notes == []


def test_fingerprint_follows_behaviour_only():
    a = compiled(frame()).fingerprint
    assert a == compiled(frame(sprite="spr_pp_bul_ball"), name="Other").fingerprint
    assert a != compiled(frame(speed=2)).fingerprint


def test_nan_is_refused(tmp_path):
    p = tmp_path / "p.json"
    p.write_text('{"format": 1, "kind": "patterns", "patterns": [{"id": "a", "length": NaN}]}')
    with pytest.raises(recipe.RecipeError, match="NaN"):
        recipe.read_file(p)
