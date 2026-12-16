from fractions import Fraction

import pytest

from bhe import fixed as fx
from bhe import recipe
from helpers import M1, frame, pattern


def compiled(*frames, **over):
    return recipe.compile_pattern(pattern(*frames, **over))


def test_decimals_are_exact():
    assert recipe.to_fixed(Fraction("1.2"), 256) == 307
    assert recipe.to_fixed(Fraction("1.2"), fx.VEL_PX) == 78643
    assert recipe.read_file(M1)["m1_aimed"]["frames"][0]["speed"] == Fraction("1.6")


def test_spread_is_centred_on_the_angle_and_symmetric():
    ev = compiled(frame(count=5, spread=80, angle=90, speed=2)).events
    v = [(e.vx, e.vy) for e in ev]
    assert v[2] == (0, 2 * fx.VEL_PX)
    assert v[0] == (-v[4][0], v[4][1]) and v[1] == (-v[3][0], v[3][1])
    assert v[0][0] > 0          # first member is at 50 degrees: right and down


def test_single_bullet_ignores_spread():
    ev = compiled(frame(count=1, spread=90, angle=180)).events
    assert (ev[0].vx, ev[0].vy) == (-fx.VEL_PX, 0)


def test_order_is_time_then_member_then_file_order():
    p = compiled(frame(at=10, count=3, delay=5), frame(at=10, count=2, delay=0, size=16))
    assert [(e.at, e.index, e.size) for e in p.events] == [
        (10, 0, 8), (10, 0, 16), (10, 1, 16), (15, 1, 8), (20, 2, 8)]


@pytest.mark.parametrize("over, named", [
    ({"curve": 1}, "curve"), ({"accel": Fraction(1, 100)}, "accel"), ({"jitter_angle": 6}, "jitter_angle"),
    ({"wobble": {"amp": 2, "period": 60}}, "wobble.amp"), ({"min_band": 1}, "min_band"),
])
def test_features_outside_milestone_1_are_refused_by_name(over, named):
    with pytest.raises(recipe.RecipeError, match=rf"frames\[0\]\.{named}.*not supported"):
        compiled(frame(**over))


@pytest.mark.parametrize("over, named", [
    ({"speed": 9}, "speed"), ({"speed": -1}, "speed"), ({"count": 0}, "count"), ({"count": True}, "count"),
    ({"delay": Fraction(1, 2)}, "delay"), ({"size": 12}, "size"), ({"life": 3}, "life"), ({"at": 900}, "at"),
    ({"origin": "middle"}, "origin"), ({"origin": {"x": 300, "y": 0}}, "origin.x"), ({"speeed": 1}, "speeed"),
    ({"angle": "90"}, "angle"),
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


def test_aimed_spread_is_reported_not_silent():
    assert any("spread has no effect" in n for n in compiled(frame(count=3, spread=16), aim="at_marker").notes)
    assert not any("spread" in n for n in compiled(frame(count=3, spread=16)).notes)


def test_fingerprint_follows_behaviour_only():
    a = compiled(frame()).fingerprint
    assert a == compiled(frame(sprite="spr_pp_bul_ball"), name="Other").fingerprint
    assert a != compiled(frame(speed=2)).fingerprint


def test_nan_is_refused(tmp_path):
    p = tmp_path / "p.json"
    p.write_text('{"format": 1, "kind": "patterns", "patterns": [{"id": "a", "length": NaN}]}')
    with pytest.raises(recipe.RecipeError, match="NaN"):
        recipe.read_file(p)
