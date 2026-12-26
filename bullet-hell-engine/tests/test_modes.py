from fractions import Fraction

import pytest

from bhe import arena as ar
from bhe import dodge, fixed as fx, recipe, vectors
from bhe.recipe import compile_pattern
from helpers import frame, pattern

PX = fx.PX
FAR = frame(at=290, origin={"x": 0, "y": 0}, speed=0, life=4)


def make(mode=None, seed=1, **over):
    if mode is not None:
        over["mode"] = mode
    return ar.Arena(compile_pattern(pattern(FAR, length=300, **over)), seed)


def after_warning(a):
    for _ in range(ar.WARN_STEPS):
        a.step(0)
    return a


def ticks(a, mask, n=1):
    for _ in range(n):
        a.step(mask)


def park(a, cx_px, cy_px, size=8, age=10, warn=0, fade_solid=0, fade_faint=0, fade_from=0):
    h = ar.Hazard()
    h.x, h.y, h.rx, h.ry = (cx_px - size // 2) * PX, (cy_px - size // 2) * PX, ar.HALF_UNIT, ar.HALF_UNIT
    h.vx = h.vy = 0
    h.ux, h.uy = fx.TRIG_ONE, 0
    h.dx, h.dy = fx.TRIG_ONE, 0
    h.turn, h.curve, h.speed, h.accel = 0, 0, 0, 0
    h.wobble, h.wobble_turn = 0, 0
    h.size, h.life, h.age, h.outside_steps = size, 900, age, 0
    h.warn, h.program, h.next_step, h.mark, h.inside = warn, 0, 0, 0, 1
    h.fade_solid, h.fade_faint, h.fade_from = fade_solid, fade_faint, fade_from
    h.unseen_seen, h.unseen_hidden = 0, 0
    a.hazards = [h]
    return h


def centre(a):
    return (a.x + ar.MARKER_HALF) // PX, (a.y + ar.MARKER_HALF) // PX


def test_mode_defaults_to_free_and_explicit_free_keeps_the_old_fingerprint():
    plain = compile_pattern(pattern(frame()))
    assert plain.mode == 0 and plain.lines is None and plain.shifts == ()
    assert compile_pattern(pattern(frame(), mode="free")).fingerprint == plain.fingerprint


def test_lines_mode_defaults_and_explicit_defaults_share_a_fingerprint():
    defaulted = compile_pattern(pattern(frame(), mode="lines"))
    assert defaulted.mode == 2 and defaulted.lines == (95, 120, 145)
    assert compile_pattern(pattern(frame(), mode="guard")).mode == 1
    assert compile_pattern(pattern(frame(), mode="guard")).lines is None
    explicit = compile_pattern(pattern(frame(), mode="lines", lines=[95, 120, 145]))
    assert explicit.fingerprint == defaulted.fingerprint
    assert defaulted.fingerprint != plain_fingerprint()


def plain_fingerprint():
    return compile_pattern(pattern(frame())).fingerprint


@pytest.mark.parametrize("over, named", [
    ({"mode": "dance"}, "mode"),
    ({"mode": 2}, "mode"),
    ({"mode": "free", "lines": [95, 120, 145]}, "lines"),
    ({"mode": "guard", "lines": [95, 120, 145]}, "lines"),
    ({"mode": "lines", "lines": [95, 120]}, "lines"),
    ({"mode": "lines", "lines": [95, 120, 145, 160]}, "lines"),
    ({"mode": "lines", "lines": [73, 120, 145]}, "lines"),
    ({"mode": "lines", "lines": [95, 120, 167]}, "lines"),
    ({"mode": "lines", "lines": [120, 95, 145]}, "lines"),
    ({"mode": "lines", "lines": [95, 95, 145]}, "lines"),
    ({"mode": "lines", "lines": [95, Fraction(241, 2), 145]}, "lines"),
    ({"mode": "lines", "lines": "95,120,145"}, "lines"),
    ({"mode": "lines", "lines": [95, True, 145]}, "lines"),
])
def test_bad_mode_and_lines_are_refused_by_name(over, named):
    with pytest.raises(recipe.RecipeError, match=named):
        compile_pattern(pattern(frame(), **over))


def test_guard_player_stays_at_the_centre():
    a = after_warning(make(mode="guard"))
    ticks(a, ar.RIGHT | ar.DOWN, 10)
    assert centre(a) == (128, 120)


def test_guard_shield_turns_to_the_key_that_went_down_last():
    a = after_warning(make(mode="guard"))
    assert a.facing == 0
    a.step(ar.RIGHT)
    assert a.facing == 1
    a.step(ar.RIGHT | ar.DOWN)
    assert a.facing == 2
    a.step(0)
    a.step(ar.LEFT | ar.UP)
    assert a.facing == 2
    a.step(ar.LEFT)
    assert a.facing == 3


def test_guard_shield_turns_to_the_only_key_held():
    a = after_warning(make(mode="guard"))
    a.step(ar.RIGHT | ar.DOWN)
    assert a.facing == 0
    a.step(ar.RIGHT)
    assert a.facing == 1


def test_guard_shield_stops_a_facing_bullet_inside_its_reach():
    a = after_warning(make(mode="guard"))
    a.step(ar.RIGHT)
    park(a, 128 + 16, 120)
    a.step(0)
    assert a.hazards == [] and a.stopped == 1
    park(a, 128 + 17, 120)
    a.step(0)
    assert len(a.hazards) == 1 and a.stopped == 1
    park(a, 128 - 16, 120)
    a.step(0)
    assert len(a.hazards) == 1


def test_guard_shield_reach_grows_with_bullet_size():
    a = after_warning(make(mode="guard"))
    a.step(ar.RIGHT)
    park(a, 128 + 20, 120, size=16)
    a.step(0)
    assert a.hazards == []


def test_guard_shield_leaves_harmless_bullets_alone():
    a = after_warning(make(mode="guard"))
    a.step(ar.RIGHT)
    park(a, 128 + 16, 120, warn=30, age=10)
    a.step(0)
    assert len(a.hazards) == 1
    park(a, 128 + 16, 120, fade_solid=12, fade_faint=12, age=20)
    a.step(0)
    assert len(a.hazards) == 1


def test_guard_a_bullet_touching_the_heart_is_removed_after_the_hit():
    a = after_warning(make(mode="guard"))
    park(a, 131, 120)
    assert a.step(0) is True
    assert a.hits == 1 and a.hazards == []


def test_lines_player_starts_on_the_middle_line_and_moves_along_it():
    a = after_warning(make(mode="lines", lines=[90, 110, 140]))
    assert centre(a) == (128, 110)
    assert a.line == 1 and a.lines == (90, 110, 140)
    ticks(a, ar.RIGHT, 5)
    assert centre(a) == (138, 110)


def test_lines_hop_takes_five_ticks_and_a_held_key_does_not_hop_again():
    a = after_warning(make(mode="lines"))
    a.step(ar.DOWN)
    ys = []
    ticks(a, ar.DOWN, 4)
    ys.append(centre(a)[1])
    assert ys == [145]
    ticks(a, ar.DOWN, 10)
    assert centre(a)[1] == 145 and a.line == 2
    a.step(0)
    a.step(ar.UP)
    ticks(a, 0, 4)
    assert centre(a)[1] == 120 and a.line == 1


def test_lines_hop_midpoint_is_even():
    a = after_warning(make(mode="lines"))
    a.step(ar.UP)
    a.step(ar.UP)
    assert centre(a)[1] == 120 - 10
    ticks(a, ar.UP, 3)
    assert centre(a)[1] == 95


def test_lines_no_hop_past_the_first_or_last_line():
    a = after_warning(make(mode="lines"))
    a.step(ar.UP)
    ticks(a, 0, 5)
    assert a.line == 0
    a.step(0)
    a.step(ar.UP)
    ticks(a, 0, 5)
    assert a.line == 0 and centre(a)[1] == 95


def test_lines_a_key_held_through_the_warning_does_not_hop():
    a = make(mode="lines")
    ticks(a, ar.DOWN, ar.WARN_STEPS)
    a.step(ar.DOWN)
    ticks(a, ar.DOWN, 4)
    assert a.line == 1 and centre(a)[1] == 120


def test_mode_section_is_in_the_hash_for_guard():
    a = after_warning(make(mode="guard"))
    a.step(ar.RIGHT)
    base = a.state_hash()
    for name in ("mode", "facing", "line", "hop_left", "hop_from_y", "prev_dir", "stopped"):
        old = getattr(a, name)
        setattr(a, name, old + 1)
        assert a.state_hash() != base, name
        setattr(a, name, old)


def replay_plan(arena, plan):
    for mask, count in plan:
        for _ in range(count):
            arena.step(mask)
    return arena


def test_dodge_finds_a_guard_plan_with_only_cardinal_masks():
    raw = pattern(frame(at=0, origin={"x": 220, "y": 116}, speed=2, angle=180, life=200), length=200, mode="guard")
    pat = compile_pattern(raw)
    plan = dodge.find(pat, 1, 12, 4)
    assert plan is not None
    assert all(mask in (0, 1, 2, 4, 8) for mask, _ in plan)
    done = replay_plan(ar.Arena(pat, 1), plan)
    assert done.ended and done.hits == 0 and done.cleared


def test_dodge_finds_a_lines_plan_and_never_uses_a_power():
    raw = pattern(frame(at=0, origin={"x": 40, "y": 116}, speed=2, angle=0, life=300), length=250, mode="lines")
    pat = compile_pattern(raw)
    plan = dodge.find(pat, 1, 12, 4)
    assert plan is not None
    assert all(mask in (0, 1, 2, 4, 8) for mask, _ in plan)
    assert any(mask in (ar.UP, ar.DOWN) for mask, _ in plan)
    done = replay_plan(ar.Arena(pat, 1), plan)
    assert done.ended and done.hits == 0 and done.cleared


def test_dodge_free_plan_still_uses_nine_directions():
    raw = pattern(frame(at=0, origin={"x": 40, "y": 80}, speed=1, angle=0, life=300), length=200)
    pat = compile_pattern(raw)
    plan = dodge.find(pat, 1, 12, 4)
    assert plan is not None
    assert all(mask in (0, 1, 2, 4, 8, 5, 6, 9, 10) for mask, _ in plan)


def test_vectors_include_guard_and_lines_power_runs_when_those_recipes_exist():
    guard_raw = pattern(frame(at=290, speed=0, life=4), length=300, id="check_guard", mode="guard")
    lines_raw = pattern(frame(at=290, speed=0, life=4), length=300, id="check_lines", mode="lines")
    data = vectors.build([guard_raw, lines_raw], (1,))
    powers = [r.get("power") for r in data["runs"] if "power" in r]
    assert powers == ["flash", "tide", "helm", "slow", "flash", "tide", "helm", "slow"]
    assert all(r["hashes"] for r in data["runs"])


def test_vectors_without_guard_or_lines_recipes_have_no_power_runs():
    data = vectors.build([pattern(frame())], (1,))
    assert all("power" not in r for r in data["runs"])
    assert len(data["runs"]) == 2
