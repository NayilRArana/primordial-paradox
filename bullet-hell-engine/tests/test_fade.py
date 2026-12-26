import pytest

from bhe import arena as ar
from bhe import checks, fixed as fx, recipe
from bhe.recipe import compile_pattern
from helpers import burst, frame, pattern, step

PX = fx.PX
FAR = frame(at=99, origin={"x": 0, "y": 0}, speed=0, life=4)


def make(*frames, seed=1, **over):
    return ar.Arena(compile_pattern(pattern(*frames, **over)), seed)


def after_warning(a):
    for _ in range(ar.WARN_STEPS):
        a.step(0)
    return a


def fade_frame(**over):
    out = frame(speed=0, life=300, fade={"solid": 12, "faint": 12})
    out.update(over)
    return out


def test_fade_compiles_to_solid_faint_from_and_defaults_from_to_zero():
    ev = compile_pattern(pattern(fade_frame())).events[0]
    assert ev.fade == (12, 12, 0)
    assert ev.values()[-3:] == [12, 12, 0]


def test_fade_from_offset_is_kept():
    ev = compile_pattern(pattern(fade_frame(fade={"solid": 12, "faint": 20, "from": 25}))).events[0]
    assert ev.fade == (12, 20, 25)


def test_no_fade_gains_no_event_values():
    ev = compile_pattern(pattern(frame())).events[0]
    assert ev.fade == ()
    assert len(ev.values()) == 16


def test_fade_moves_the_fingerprint_but_sprite_does_not():
    plain = compile_pattern(pattern(frame())).fingerprint
    faded = compile_pattern(pattern(fade_frame())).fingerprint
    assert faded != plain
    assert compile_pattern(pattern(fade_frame(sprite="spr_pp_bul_other"))).fingerprint == faded
    assert compile_pattern(pattern(frame(sprite="spr_pp_bul_other"))).fingerprint == plain


def test_fade_is_not_scaled_by_speed_multiplier():
    from fractions import Fraction
    fast = compile_pattern(pattern(fade_frame()), 0, Fraction("1.3"))
    assert fast.events[0].fade == (12, 12, 0)


def test_faint_phase_cannot_hit_and_solid_phase_can():
    a = after_warning(make(fade_frame(), length=200))
    a.step(0)
    h = a.hazards[0]
    h.x, h.y = a.x, a.y
    for age, want in ((11, True), (12, False), (23, False), (24, True), (35, True), (36, False)):
        h.age = age
        assert a._overlaps() is want, age


def test_fade_from_shifts_the_phase():
    a = after_warning(make(fade_frame(fade={"solid": 12, "faint": 12, "from": 12}), length=200))
    a.step(0)
    h = a.hazards[0]
    h.x, h.y = a.x, a.y
    h.age = 1
    assert a._overlaps() is False
    h.age = 13
    assert a._overlaps() is True


def test_warn_beats_a_solid_fade_phase():
    a = after_warning(make(fade_frame(warn=20), length=200))
    a.step(0)
    h = a.hazards[0]
    h.x, h.y = a.x, a.y
    h.age = 5
    assert a._overlaps() is False
    h.age = 25
    assert a._overlaps() is True


def test_burst_pieces_never_fade():
    parts = burst(count=2, spread=0, speed=0)
    a = after_warning(make(frame(speed=0, life=200, fade={"solid": 12, "faint": 12},
                                 moves=[step(5, burst=parts)]), length=200))
    for _ in range(20):
        a.step(0)
        if len(a.hazards) == 2 and all(p.age == 0 for p in a.hazards):
            break
    assert len(a.hazards) == 2
    assert all(p.fade_solid == 0 and p.fade_faint == 0 and p.fade_from == 0 for p in a.hazards)


def test_fade_hazard_hash_fields_are_followed_only_when_present():
    a = after_warning(make(fade_frame(), length=200))
    a.step(0)
    base = a.state_hash()
    h = a.hazards[0]
    for name in ("fade_solid", "fade_faint", "fade_from"):
        old = getattr(h, name)
        setattr(h, name, old + 1)
        assert a.state_hash() != base, name
        setattr(h, name, old)
    plain = after_warning(make(frame(speed=0, life=300), length=200))
    plain.step(0)
    pbase = plain.state_hash()
    ph = plain.hazards[0]
    for name in ("fade_solid", "fade_faint", "fade_from", "unseen_seen", "unseen_hidden"):
        setattr(ph, name, 1)
        assert plain.state_hash() != pbase, name
        setattr(ph, name, 0)


@pytest.mark.parametrize("fade, named", [
    ({"solid": 11, "faint": 12}, "solid"),
    ({"solid": 241, "faint": 12}, "solid"),
    ({"solid": 12, "faint": 11}, "faint"),
    ({"solid": 12, "faint": 241}, "faint"),
    ({"solid": 12}, "faint"),
    ({"faint": 12}, "solid"),
    ({"solid": 12, "faint": 12, "from": 24}, "from"),
    ({"solid": 12, "faint": 12, "from": -1}, "from"),
    ({"solid": 12, "faint": 12, "from": 1, "extra": 1}, "extra"),
    ({"solid": "12", "faint": 12}, "solid"),
    ({"solid": True, "faint": 12}, "solid"),
    ({"solid": 12, "faint": 12, "from": True}, "from"),
    ("solid", "fade"),
    ([12, 12], "fade"),
])
def test_bad_fade_is_refused_by_name(fade, named):
    with pytest.raises(recipe.RecipeError, match=named):
        compile_pattern(pattern(fade_frame(fade=fade)))


def test_checks_counts_fade_as_needing_the_engine():
    raw = pattern(fade_frame())
    assert checks.needs_engine(raw)
    assert checks.needs_engine(compile_pattern(raw))
    assert not checks.needs_engine(pattern(frame()))


def test_unseen_frame_compiles_and_gains_no_fingerprint_without_it():
    ev = compile_pattern(pattern(frame(unseen={"seen": 8, "hidden": 8}))).events[0]
    assert ev.unseen == (8, 8)
    assert compile_pattern(pattern(frame())).events[0].unseen == ()
    assert len(compile_pattern(pattern(frame())).events[0].values()) == 16


def test_unseen_cycle_is_visible_then_hidden_by_age():
    a = after_warning(make(frame(speed=0, life=300, unseen={"seen": 8, "hidden": 8}), length=300))
    a.step(0)
    h = a.hazards[0]
    got = []
    for age in range(20):
        h.age = age
        got.append(a.hazard_seen(h))
    assert got == [True] * 8 + [False] * 8 + [True] * 4


def test_unseen_hazard_still_hits_while_hidden():
    a = after_warning(make(frame(speed=0, life=300, unseen={"seen": 8, "hidden": 45}), length=300))
    a.step(0)
    h = a.hazards[0]
    h.x, h.y = a.x, a.y
    h.age = 20
    assert not a.hazard_seen(h)
    assert a._overlaps() is True


@pytest.mark.parametrize("unseen, named", [
    ({"seen": 7, "hidden": 8}, "seen"),
    ({"seen": 8, "hidden": 46}, "hidden"),
    ({"seen": 8, "hidden": 0}, "hidden"),
    ({"seen": 8}, "hidden"),
    ({"hidden": 8}, "seen"),
    ({"seen": 8, "hidden": 8, "extra": 1}, "extra"),
    ({"seen": "8", "hidden": 8}, "seen"),
    (True, "unseen"),
])
def test_bad_unseen_is_refused_by_name(unseen, named):
    with pytest.raises(recipe.RecipeError, match=named):
        compile_pattern(pattern(frame(unseen=unseen)))


def test_no_moves_step_may_come_while_unseen():
    ok = frame(speed=0, unseen={"seen": 8, "hidden": 8}, moves=[step(7, speed=1), step(9, speed=2)])
    compile_pattern(pattern(ok))
    bad = frame(speed=0, unseen={"seen": 8, "hidden": 8}, moves=[step(8, speed=1)])
    with pytest.raises(recipe.RecipeError, match="unseen"):
        compile_pattern(pattern(bad))
    bad_late = frame(speed=0, unseen={"seen": 8, "hidden": 8}, moves=[step(7, speed=1), step(9, speed=2), step(8, speed=3)])
    with pytest.raises(recipe.RecipeError, match="unseen"):
        compile_pattern(pattern(bad_late))


def test_no_edge_step_on_an_unseen_frame():
    bad = frame(speed=1, unseen={"seen": 8, "hidden": 8}, moves=[step("edge", speed=0)])
    with pytest.raises(recipe.RecipeError, match="unseen"):
        compile_pattern(pattern(bad))


def test_checks_counts_unseen_as_needing_the_engine():
    raw = pattern(frame(unseen={"seen": 8, "hidden": 8}))
    assert checks.needs_engine(raw)
    assert checks.needs_engine(compile_pattern(raw))
