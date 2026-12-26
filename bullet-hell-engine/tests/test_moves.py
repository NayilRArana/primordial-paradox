import copy
import json
import math
from fractions import Fraction

import pytest

from bhe import arena as ar
from bhe import bots, checks, fixed as fx, recipe, replay
from bhe.recipe import compile_pattern, read_file
from helpers import ENGINE, M1, M2, burst, frame, moves_frame, pattern, step

PX = fx.PX


def make(*frames, seed=1, **over):
    return ar.Arena(compile_pattern(pattern(*frames, **over)), seed)


def after_warning(a):
    for _ in range(ar.WARN_STEPS):
        a.step(0)
    return a


def run_until(a, done, limit=400, mask=0):
    for _ in range(limit):
        a.step(mask)
        if done(a):
            return a
    raise AssertionError("condition not reached")


def one_hazard(a):
    return a.hazards[0]


# warn

def test_warn_timing_no_hit_until_older_than_warn():
    a = after_warning(make(frame(origin={"x": 124, "y": 116}, speed=0, life=200, warn=20), length=200))
    a.step(0)                                   # spawn tick: pushed 24 px straight up from the player
    h = one_hazard(a)
    assert h.age == 1 and h.warn == 20
    first_hit_age = None
    for tick in range(30):
        hit = a.step(ar.UP if tick < 12 else 0)  # walk up onto it during the warning, then stand on it
        if hit and first_hit_age is None:
            first_hit_age = h.age
    assert first_hit_age == 21                  # age 21 is the first age older than warn 20
    assert a.hits == 1                          # then the usual 30 ticks of safety apply


def test_warn_boundary_in_overlaps():
    a = after_warning(make(frame(speed=0, warn=5, life=200), length=200))
    a.step(0)
    h = one_hazard(a)
    h.x, h.y = a.x, a.y
    h.age = 5
    assert a._overlaps() is False               # no older than its warn
    h.age = 6
    assert a._overlaps() is True


def test_no_warn_hits_at_age_one():
    a = after_warning(make(frame(speed=0, life=200), length=200))
    a.step(0)
    h = one_hazard(a)
    h.x, h.y = a.x, a.y
    assert a._overlaps() is True


# each move kind

def test_move_aim_sets_a_new_starting_direction_at_the_player():
    a = after_warning(make(moves_frame(origin={"x": 60, "y": 80}), length=200))
    run_until(a, lambda arena: one_hazard(arena).next_step >= 1)
    h = one_hazard(a)
    assert h.age == 21 and h.speed == 0
    # Centre to centre at that tick: the hazard centre was (64, 84), the player (128, 120).
    cross = h.ux * 36 - h.uy * 64
    assert abs(cross) <= 512 and h.ux > 0 and h.uy > 0


def test_move_turn_rotates_the_starting_direction():
    a = after_warning(make(frame(speed=1, angle=0, life=200, moves=[step(10, turn=90)]), length=200))
    run_until(a, lambda arena: one_hazard(arena).next_step >= 1)
    h = one_hazard(a)
    assert h.dx == pytest.approx(0, abs=1000) and h.dy == pytest.approx(fx.TRIG_ONE, abs=1000)


def test_move_speed_replaces_speed():
    a = after_warning(make(frame(speed=1, angle=0, life=200, moves=[step(10, speed=2)]), length=200))
    run_until(a, lambda arena: one_hazard(arena).next_step >= 1)
    h = one_hazard(a)
    assert h.speed == 2 * fx.SPEED_PX and h.vx == pytest.approx(2 * fx.VEL_PX, abs=2)


def test_move_accel_and_curve_are_replaced():
    a = after_warning(make(frame(speed=1, angle=90, life=300, moves=[step(10, accel=Fraction(1, 20), curve=3)]), length=300))
    run_until(a, lambda arena: one_hazard(arena).next_step >= 1)
    h = one_hazard(a)
    assert h.accel == recipe.to_fixed(Fraction(1, 20), fx.SPEED_PX)
    assert h.curve == 3 * fx.DEG
    speed_then, turn_then = h.speed, h.turn
    for _ in range(10):
        a.step(0)
    assert h.speed > speed_then and h.turn > turn_then


def test_several_steps_due_on_one_tick_are_all_taken_in_order():
    a = after_warning(make(frame(speed=1, angle=0, life=200,
                                 moves=[step(0, turn=90), step(0, speed=2)]), length=200))
    a.step(0)
    h = one_hazard(a)
    assert h.next_step == 2 and h.dy > h.dx and h.speed == 2 * fx.SPEED_PX


def test_move_burst_around_the_heading_pieces_first_move_next_tick():
    parts = burst(count=3, spread=60, speed=1)
    a = after_warning(make(frame(origin={"x": 60, "y": 80}, speed=0, angle=0, life=200,
                                 moves=[step(10, burst=parts)]), length=200))
    run_until(a, lambda arena: len(arena.hazards) == 3 and arena.hazards[0].age == 0)
    pieces = a.hazards
    assert [p.size for p in pieces] == [8, 8, 8]               # the 8 px parent is gone: no keep
    assert all(p.age == 0 for p in pieces)                     # born this tick, first move next tick
    centres = {(p.x + 4 * PX, p.y + 4 * PX) for p in pieces}
    assert centres == {(64 * PX, 84 * PX)}                     # around the parent centre
    turns = sorted(round(math.degrees(math.atan2(p.vy, p.vx))) for p in pieces)
    assert turns == [-30, 0, 30]
    a.step(0)
    assert all(p.age == 1 for p in a.hazards)


def test_move_burst_aim_and_angle_and_keep():
    aimed = after_warning(make(frame(origin={"x": 60, "y": 80}, speed=0, size=16, life=200,
                                     moves=[step(5, burst=burst(count=1, aim=True, keep=True))]), length=200))
    run_until(aimed, lambda arena: any(h.size == 8 for h in arena.hazards))
    piece = next(h for h in aimed.hazards if h.size == 8)
    assert any(h.size == 16 for h in aimed.hazards)              # keep: the parent lives on
    assert abs(piece.ux * 32 - piece.uy * 60) <= 512                        # aimed at the player

    angled = after_warning(make(frame(origin={"x": 60, "y": 80}, speed=0, size=16, life=200,
                                      moves=[step(5, burst=burst(count=1, angle=270))]), length=200))
    run_until(angled, lambda arena: len(arena.hazards) == 1 and arena.hazards[0].age == 0)
    up = angled.hazards[0]
    assert up.ux == pytest.approx(0, abs=1000) and up.uy == pytest.approx(-fx.TRIG_ONE, abs=1000)


def test_move_edge_puts_the_centre_back_on_the_edge_then_bursts():
    a = after_warning(make(frame(origin={"x": 200, "y": 116}, speed=2, angle=0, life=300,
                                 moves=[step("edge", speed=0),
                                        step(14, burst=burst(count=6, spread=360, speed=1))]), length=300))
    run_until(a, lambda arena: arena.hazards and arena.hazards[0].next_step >= 1)
    h = one_hazard(a)
    assert h.speed == 0 and h.x + h.size * PX // 2 == ar.X2 - 1
    edge_age = h.age
    burst_tick = None
    for tick in range(1, 30):
        a.step(0)
        if len(a.hazards) == 6 and all(p.age == 0 for p in a.hazards):
            burst_tick = tick
            break
    assert burst_tick == 14                       # 14 ticks after the edge step, the bottle breaks
    assert all(p.size == 8 for p in a.hazards)


def test_moves_speeds_are_scaled_and_capped_like_frame_speeds():
    raw = pattern(frame(speed=0, moves=[step(1, speed=Fraction("3.8")),
                                        step(1, burst=burst(count=1, speed=Fraction("3.8")))]), length=100)
    pat = compile_pattern(raw, 0, Fraction("1.3"))
    prog = pat.events[0].program
    assert prog[0][3] == 4 * fx.SPEED_PX
    assert prog[1][6][2] == 4 * fx.SPEED_PX


# refusals, by name

@pytest.mark.parametrize("over, named", [
    ({"warn": 91}, "warn"), ({"warn": -1}, "warn"), ({"warn": Fraction(3, 2)}, "warn"),
    ({"warn": True}, "warn"), ({"moves": []}, "moves"), ({"moves": "soon"}, "moves"),
    ({"moves": [step(1)] * 13}, "moves"),
    ({"moves": [{"speed": 1}]}, "after"), ({"moves": [step("now")]}, "after"),
    ({"moves": [step(901)]}, "after"), ({"moves": [step(Fraction(1, 2))]}, "after"),
    ({"moves": [step(1, speeed=1)]}, "speeed"), ({"moves": [step(1, aim=False)]}, "aim"),
    ({"moves": [step(1, aim="yes")]}, "aim"), ({"moves": [step(1, turn=361)]}, "turn"),
    ({"moves": [step(1, speed=5)]}, "speed"), ({"moves": [step(1, accel=Fraction(1, 10))]}, "accel"),
    ({"moves": [step(1, curve=7)]}, "curve"),
    ({"moves": [step(1, burst={"count": 2, "spread": 10, "speed": 1, "size": 8})]}, "life"),
    ({"moves": [step(1, burst=burst(count=13))]}, "count"),
    ({"moves": [step(1, burst=burst(spread=361))]}, "spread"),
    ({"moves": [step(1, burst=burst(speed=5))]}, "speed"),
    ({"moves": [step(1, burst=burst(size=12))]}, "size"),
    ({"moves": [step(1, burst=burst(aim=True, angle=90))]}, "aim"),
    ({"moves": [step(1, burst=burst(keep="yes"))]}, "keep"),
    ({"moves": [step(1, burst=burst(sprte="x"))]}, "sprte"),
    ({"moves": [{"after": 1, "burst": []}]}, "burst"),
])
def test_bad_warn_and_moves_are_refused_by_name(over, named):
    with pytest.raises(recipe.RecipeError, match=named):
        compile_pattern(pattern(frame(**over)))


def test_bullets_cap_is_24():
    compile_pattern(pattern(frame(count=24), max_concurrent=24))
    with pytest.raises(recipe.RecipeError, match="max_concurrent"):
        compile_pattern(pattern(frame(), max_concurrent=25))


def test_fingerprint_follows_warn_and_moves_not_burst_sprite():
    base = compile_pattern(pattern(frame())).fingerprint
    assert compile_pattern(pattern(frame())).fingerprint == base
    assert compile_pattern(pattern(frame(warn=1))).fingerprint != base
    assert compile_pattern(pattern(frame(moves=[step(1, speed=1)]))).fingerprint != base
    one = compile_pattern(pattern(frame(moves=[step(1, burst=burst(sprite="a"))]))).fingerprint
    two = compile_pattern(pattern(frame(moves=[step(1, burst=burst(sprite="b"))]))).fingerprint
    assert one == two


# wobble sway at the stated period

def test_wobble_turn_is_360_over_the_period():
    ev = compile_pattern(pattern(frame(wobble={"amp": 4, "period": 60}))).events[0]
    assert ev.wobble_turn == 6 * fx.DEG


def test_wobble_swings_sideways_once_per_period():
    a = after_warning(make(frame(speed=0, angle=0, life=300, wobble={"amp": 4, "period": 60}), length=300))
    a.step(0)
    h = one_hazard(a)
    offsets = []
    for age in (0, 15, 30, 45, 60, 75):
        h.age = age
        x, y = h.place()
        offsets.append((x - h.x, y - h.y))
    assert offsets[0] == (0, 0)
    assert offsets[1][1] < -3 * PX and offsets[1][0] == 0      # quarter period: full swing to one side
    assert abs(offsets[2][1]) <= 2                             # half period: back through the middle
    assert offsets[3][1] > 3 * PX                              # three quarters: the other side
    assert abs(offsets[4][1]) <= 2                             # one full period: where it started
    assert offsets[5][1] < -3 * PX                             # and round again at the stated period


# recordings

def test_recording_format_3_round_trip_with_warn_and_moves():
    pat = compile_pattern(pattern(moves_frame(origin={"x": 60, "y": 80}), length=200))
    data = json.loads(json.dumps(replay.record(pat, 7, bots.wander(7))))
    assert data["format"] == 3
    assert replay.play(data, pat).tick == len(data["hashes"])


def test_format_2_is_read_back_with_the_old_hash_and_refused_for_moves():
    golden = replay.load(ENGINE / "golden" / "aimed_clean.json")
    assert golden["format"] == 2
    replay.play(golden, replay.pattern_of(golden, read_file(M1)))

    pat = compile_pattern(pattern(moves_frame(), length=200))
    data = replay.record(pat, 3, bots.still)
    demoted = copy.deepcopy(data)
    demoted["format"] = 2
    with pytest.raises(replay.ReplayError, match="format 2"):
        replay.play(demoted, pat)
    for bad_format in (1, 4):
        bad = copy.deepcopy(data)
        bad["format"] = bad_format
        with pytest.raises(replay.ReplayError, match="format"):
            replay.play(bad, pat)


def test_checks_names_what_needs_the_engine():
    raw = pattern(moves_frame())
    assert checks.needs_engine(raw) and checks.needs_engine(compile_pattern(raw))
    plain = pattern(frame())
    assert not checks.needs_engine(plain) and checks.problems(plain) == []
    assert checks.problems(pattern(frame(warn=91)))


# the Step 1 attacks in patterns/m2.json

def test_m2_trident_timing():
    raw = read_file(M2)["m2_hanging_tridents"]
    assert raw["length"] == 760
    first = raw["frames"][0]
    assert first["warn"] == 20
    assert first["moves"][0] == {"after": 20, "aim": True}
    assert first["moves"][1] == {"after": 42, "speed": Fraction("3.2")}       # aiming to diving: 42 ticks
    assert first["moves"][1]["after"] == 42
    at_130 = [f["at"] for f in raw["frames"][1:4]]
    assert at_130 == [130, 152, 174]                                          # three, 22 ticks apart
    rows = [f for f in raw["frames"] if f["at"] in (278, 344)]
    assert [f["at"] for f in rows] == [278] * 4 + [344] * 4                   # straight rows: 12 ticks sooner
    assert all(f["moves"] == [{"after": 62, "speed": Fraction("2.4")}] for f in rows)   # and they stand 62 ticks
    last_five = [f["moves"][1]["after"] for f in raw["frames"][-5:]]
    assert last_five == [62, 38, 80, 50, 68]                                  # leaves out of order
    compile_pattern(raw)


def test_m2_rum_and_whirl_shapes():
    rum = read_file(M2)["m2_rum_shatter"]
    assert rum["length"] == 500
    assert all(f["moves"][0] == {"after": "edge", "speed": 0} for f in rum["frames"])
    assert [f["moves"][1]["after"] for f in rum["frames"][:-1]] == [14] * 6   # break 14 ticks after the edge
    assert rum["frames"][-1]["moves"][1]["burst"]["count"] == 12
    compile_pattern(rum)

    whirl = read_file(M2)["m2_turning_whirl"]
    assert whirl["length"] == 480
    assert [f["count"] for f in whirl["frames"]] == [7, 7, 7, 9, 9]
    prog = compile_pattern(whirl).programs[1]
    assert [s[0] for s in prog] == [34, 22, 60]                               # curl, slow, curl back, then straight
    assert [s[5] for s in prog] == [0, -2 * fx.DEG, 0]


def test_m2_attacks_play_to_an_end():
    for pid, raw in read_file(M2).items():
        pat = compile_pattern(raw)
        data = replay.record(pat, 11, bots.wander(11))
        assert data["format"] == 3 and data["result"]["ticks"] <= 900, pid
        replay.play(json.loads(json.dumps(data)), pat)
