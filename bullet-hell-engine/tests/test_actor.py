from fractions import Fraction

import pytest

from bhe import arena as ar
from bhe import checks, fixed as fx, recipe
from bhe.recipe import compile_pattern
from helpers import burst, frame, pattern

PX = fx.PX


def poses(**over):
    out = {
        "idle": {"hand": {"x": 20, "y": -20}, "frames": 2},
        "strike": {"hand": {"x": 28, "y": 0}, "frames": 1},
    }
    out.update(over)
    return out


def actor_of(*acts, **over):
    out = {
        "at": {"x": 60, "y": 150},
        "face": "right",
        "pose": "idle",
        "poses": poses(),
        "length": 76,
        "acts": list(acts),
    }
    out.update(over)
    return out


def actor_pattern(*acts, **over):
    act_over = {}
    for key in ("at", "face", "pose", "poses", "length", "sprite", "foot", "weapon", "vanish"):
        if key in over:
            act_over[key] = over.pop(key)
    raw = pattern(frame(at=290, speed=0, life=4), length=300, actor=actor_of(*acts, **act_over))
    raw.update(over)
    return raw


def make_actor(*acts, seed=1, **over):
    return ar.Arena(compile_pattern(actor_pattern(*acts, **over)), seed)


def after_warning(a):
    for _ in range(ar.WARN_STEPS):
        a.step(0)
    return a


def fist(a):
    e = a.enemy
    hx, hy = a.pattern.actor_hands[e.pose]
    if not e.face:
        hx = -hx
    return e.x + hx, e.y + hy


def centre(a):
    return a.x + ar.MARKER_HALF, a.y + ar.MARKER_HALF


def test_actor_compiles_poses_in_alphabetical_order():
    pat = compile_pattern(actor_pattern({"after": 0}, pose="strike"))
    assert pat.actor is not None
    assert pat.actor_pose == 1
    assert pat.actor_hands == ((20 * PX, -20 * PX), (28 * PX, 0))
    assert pat.actor_at == (60 * PX, 150 * PX)
    assert pat.actor_face == 1
    assert pat.actor_length == 76 * PX


def test_actor_gains_fingerprint_only_when_present_and_drawing_fields_do_not_move_it():
    plain = compile_pattern(pattern(frame())).fingerprint
    with_actor = compile_pattern(actor_pattern({"after": 0})).fingerprint
    assert with_actor != plain
    same = compile_pattern(actor_pattern(
        {"after": 0}, sprite="other_sprite", foot={"x": 1, "y": 2}, weapon="bident", vanish="spr_pp_x_vanish")).fingerprint
    assert same == with_actor


def test_actor_weapon_length_moves_the_fingerprint():
    one = compile_pattern(actor_pattern({"after": 0}, length=76)).fingerprint
    two = compile_pattern(actor_pattern({"after": 0}, length=77)).fingerprint
    assert one != two


def test_act_body_enters_the_fingerprint_only_when_it_says_one():
    absent = compile_pattern(actor_pattern({"after": 0})).fingerprint
    off = compile_pattern(actor_pattern({"after": 0, "body": False})).fingerprint
    on = compile_pattern(actor_pattern({"after": 0, "body": True})).fingerprint
    assert len({absent, off, on}) == 3


def test_checks_counts_actor_as_needing_the_engine():
    raw = actor_pattern({"after": 0})
    assert checks.needs_engine(raw)
    assert checks.needs_engine(compile_pattern(raw))
    assert not checks.needs_engine(pattern(frame()))


def test_first_act_sets_pose_and_face_and_initial_weapon():
    a = after_warning(make_actor({"after": 0, "pose": "strike", "face": "left"}))
    assert a.enemy.pose == 0 and a.enemy.face == 1
    assert a.enemy.x == 60 * PX and a.enemy.y == 150 * PX
    assert a.enemy.reach == 38 * PX
    assert (a.enemy.ux, a.enemy.uy) == (0, -fx.TRIG_ONE)
    a.step(0)
    assert a.enemy.pose == 1 and a.enemy.face == 0
    assert fist(a) == (60 * PX - 28 * PX, 150 * PX)


def test_walk_to_moves_evenly_and_arc_lifts_the_middle():
    a = after_warning(make_actor({"after": 0, "to": {"x": 110, "y": 150}, "over": 10, "arc": 10}))
    for _ in range(5):
        a.step(0)
    assert a.enemy.x == 85 * PX
    assert a.enemy.y == 150 * PX - 10 * PX
    for _ in range(5):
        a.step(0)
    assert (a.enemy.x, a.enemy.y) == (110 * PX, 150 * PX)


def test_walk_over_is_the_strike_of_the_walk_not_a_second_field():
    a = after_warning(make_actor({"after": 0, "to": {"x": 80, "y": 150}, "over": 4}))
    for _ in range(2):
        a.step(0)
    assert a.enemy.x == 70 * PX


def test_to_player_brings_the_fist_to_the_player_centre():
    a = after_warning(make_actor(
        {"after": 0, "pose": "strike", "face": "right", "to": "player", "over": 1},
        at={"x": 60, "y": 120}))
    a.step(0)
    assert fist(a) == centre(a)


def test_to_player_mirrors_the_hand_when_facing_left():
    a = after_warning(make_actor(
        {"after": 0, "pose": "strike", "face": "left", "to": "player", "over": 1},
        at={"x": 200, "y": 120}))
    a.step(0)
    assert fist(a) == centre(a)


def test_to_one_player_coordinate_and_one_here_coordinate():
    a = after_warning(make_actor(
        {"after": 0, "pose": "strike", "to": {"x": "player", "y": "here"}, "over": 1},
        at={"x": 60, "y": 130}))
    a.step(0)
    fx_pos, fy_pos = fist(a)
    assert fx_pos == centre(a)[0]
    assert fy_pos == 130 * PX


def test_angle_sets_the_weapon_direction_and_clears_its_turn():
    a = after_warning(make_actor({"after": 0, "angle": 0}))
    a.enemy.turn = 45 * fx.DEG
    a.step(0)
    assert a.enemy.turn == 0
    assert a.enemy.ux == pytest.approx(fx.TRIG_ONE, abs=1000)
    assert a.enemy.uy == pytest.approx(0, abs=1000)


def test_aim_points_the_weapon_at_the_player_from_the_fist():
    a = after_warning(make_actor({"after": 0, "aim": True}, at={"x": 60, "y": 120},
                                 poses={"idle": {"hand": {"x": 28, "y": 0}, "frames": 1}}))
    a.step(0)
    e = a.enemy
    hx, hy = fist(a)
    mx, my = centre(a)
    # direction fist to centre is straight right: 88 to 128 on x, same y
    assert e.ux > 0 and abs(e.uy) < 1000 and hy == my and hx == 88 * PX


def test_turn_and_reach_strike_interpolates_in_a_straight_line():
    a = after_warning(make_actor({"after": 0, "turn": 90, "reach": 152, "strike": 10}))
    for _ in range(5):
        a.step(0)
    assert a.enemy.turn == 45 * fx.DEG
    assert a.enemy.reach == (38 + (152 - 38) // 2) * PX
    for _ in range(5):
        a.step(0)
    assert a.enemy.turn == 90 * fx.DEG
    assert a.enemy.reach == 152 * PX


def test_strike_ticks_are_divided_by_the_speed_multiplier():
    raw = actor_pattern({"after": 0, "reach": 100, "strike": 26})
    pat = compile_pattern(raw, 0, Fraction("1.3"))
    act = pat.actor_acts[0]
    # compiled act layout: after, pose, face, to, over, arc, aim, angle, turn, reach, strike, live, body, unseen, fire, shake
    assert act[10] == 20


def test_live_weapon_hits_and_a_dead_one_does_not():
    live = after_warning(make_actor(
        {"after": 0, "pose": "strike", "angle": 0, "reach": 40, "strike": 1, "live": True},
        at={"x": 60, "y": 120}))
    live.step(0)
    assert live.hits == 1

    dead = after_warning(make_actor(
        {"after": 0, "pose": "strike", "angle": 0, "reach": 40, "strike": 1},
        at={"x": 60, "y": 120}))
    dead.step(0)
    assert dead.hits == 0


def test_weapon_head_squares_reach_further_than_the_tail_squares():
    # Head square lands 10 px right of the player centre on x: outside the 7 px head rule on x alone is a miss,
    # so instead put a tail square 2 px from the centre while the head is 18 px past it along the shaft.
    a = after_warning(make_actor(
        {"after": 0, "pose": "strike", "angle": 0, "reach": 58, "strike": 1, "live": True},
        at={"x": 60, "y": 120}, length=100))
    # fist at 88, head at 146, squares every 4 px going back: 146, 142, ... 126 is 2 px from centre 128
    a.step(0)
    assert a.hits == 1


def test_body_hits_only_while_an_act_has_set_it():
    on = after_warning(make_actor({"after": 0, "body": True}, at={"x": 128, "y": 140}))
    on.step(0)
    assert on.hits == 1

    off = after_warning(make_actor({"after": 0, "body": False}, at={"x": 128, "y": 140}))
    off.step(0)
    assert off.hits == 0

    absent = after_warning(make_actor({"after": 0}, at={"x": 128, "y": 140}))
    absent.step(0)
    assert absent.hits == 0


def test_body_can_be_turned_off_by_a_later_act():
    a = after_warning(make_actor({"after": 0, "body": True}, {"after": 5, "body": False}, at={"x": 128, "y": 140}))
    a.step(0)
    assert a.hits == 1
    for _ in range(5):
        a.step(0)
    assert not a.enemy.body
    a.inv = 0
    a.step(0)
    assert a.hits == 1


def test_fire_from_the_hand_makes_pieces_that_first_move_next_tick():
    parts = burst(count=1, spread=0, speed=0, life=100)
    a = after_warning(make_actor({"after": 0, "pose": "strike", "fire": dict(parts, **{"from": "hand"})},
                                 at={"x": 60, "y": 120}))
    a.step(0)
    pieces = [h for h in a.hazards if h.age == 0 and h.size == 8]
    assert pieces
    p = pieces[0]
    assert (p.x + 4 * PX, p.y + 4 * PX) == (88 * PX, 120 * PX)
    a.step(0)
    assert p.age == 1


def test_fire_from_the_tip_starts_at_the_weapon_head():
    parts = burst(count=1, spread=0, speed=0, life=100)
    raw = actor_pattern({"after": 0, "pose": "strike", "angle": 0, "reach": 48, "strike": 1,
                         "fire": dict(parts, **{"from": "tip"})}, at={"x": 60, "y": 120})
    a = after_warning(ar.Arena(compile_pattern(raw), 1))
    a.step(0)
    # fire is taken before the strike tick of that tick, so the tip is at the reach before this strike:
    # half the length starts the weapon, and the strike begins from there on the same tick.
    pieces = [h for h in a.hazards if h.age == 0]
    assert pieces
    p = pieces[0]
    assert (p.x + 4 * PX, p.y + 4 * PX) == (88 * PX + 38 * PX, 120 * PX)


def test_unseen_act_only_changes_whether_the_enemy_is_drawn():
    a = after_warning(make_actor({"after": 0, "unseen": True}, {"after": 10, "unseen": False}))
    a.step(0)
    assert a.enemy.unseen is True
    for _ in range(10):
        a.step(0)
    assert a.enemy.unseen is False
    b = after_warning(make_actor({"after": 0, "unseen": True, "body": True}, at={"x": 128, "y": 140}))
    b.step(0)
    assert b.hits == 1 and b.enemy.unseen is True


def test_arena_does_not_end_while_the_enemy_still_has_a_walk_to_finish():
    raw = pattern(frame(at=25, speed=0, life=4), length=30,
                  actor=actor_of({"after": 0, "to": {"x": 110, "y": 150}, "over": 20}))
    a = after_warning(ar.Arena(compile_pattern(raw), 1))
    for _ in range(10):
        a.step(0)
        assert not a.ended
    for _ in range(40):
        a.step(0)
        if a.ended:
            break
    assert a.ended


def test_enemy_state_is_in_the_hash_after_the_hazards():
    a = after_warning(make_actor({"after": 0, "body": True}))
    a.step(0)
    base = a.state_hash()
    e = a.enemy
    for name in ar.Enemy.__slots__:
        if name in ("unseen", "shake"):
            continue
        old = getattr(e, name)
        setattr(e, name, old + 1)
        assert a.state_hash() != base, name
        setattr(e, name, old)


@pytest.mark.parametrize("actor, named", [
    (actor_of({"after": 0}, bogus=1), "bogus"),
    (actor_of({"after": 0}, at={"x": -101, "y": 150}), "at.x"),
    (actor_of({"after": 0}, at={"x": 60, "y": 341}), "at.y"),
    (actor_of({"after": 0}, at="here"), "at"),
    (actor_of({"after": 0}, face="up"), "face"),
    (actor_of({"after": 0}, pose="nope"), "pose"),
    (actor_of({"after": 0}, poses={}), "poses"),
    (actor_of({"after": 0}, poses={"idle": {"frames": 1}}), "hand"),
    (actor_of({"after": 0}, poses={"idle": {"hand": {"x": 1, "y": 2}, "bogus": 1}}), "bogus"),
    (actor_of({"after": 0}, poses={"idle": {"hand": {"x": 999, "y": 0}}}), "hand.x"),
    (actor_of({"after": 0}, length=0), "length"),
    (actor_of({"after": 0}, length=641), "length"),
    (actor_of([], length=76), "acts"),
    (actor_of([{"after": 0}] * 121), "acts"),
    (actor_of({"pose": "idle"}), "after"),
    (actor_of({"after": 0, "bogus": 1}), "bogus"),
    (actor_of({"after": 0, "pose": "nope"}), "pose"),
    (actor_of({"after": 0, "face": "up"}), "face"),
    (actor_of({"after": 0, "to": {"x": 357, "y": 0}, "over": 1}), "to.x"),
    (actor_of({"after": 0, "to": {"x": 0, "y": 341}, "over": 1}), "to.y"),
    (actor_of({"after": 0, "to": {"x": "nowhere", "y": 0}, "over": 1}), "to.x"),
    (actor_of({"after": 0, "to": {"x": 0, "y": 0}, "over": 0}), "over"),
    (actor_of({"after": 0, "to": {"x": 0, "y": 0}, "over": 181}), "over"),
    (actor_of({"after": 0, "to": {"x": 0, "y": 0}, "over": 1, "arc": 161}), "arc"),
    (actor_of({"after": 0, "over": 5}), "over"),
    (actor_of({"after": 0, "arc": 5}), "arc"),
    (actor_of({"after": 0, "aim": True, "angle": 90}), "aim"),
    (actor_of({"after": 0, "angle": 360}), "angle"),
    (actor_of({"after": 0, "turn": 361}), "turn"),
    (actor_of({"after": 0, "reach": 321}), "reach"),
    (actor_of({"after": 0, "reach": 10, "strike": 0}), "strike"),
    (actor_of({"after": 0, "reach": 10, "strike": 181}), "strike"),
    (actor_of({"after": 0, "live": "yes"}), "live"),
    (actor_of({"after": 0, "body": "yes"}), "body"),
    (actor_of({"after": 0, "unseen": "yes"}), "unseen"),
    (actor_of({"after": 0, "shake": "yes"}), "shake"),
    (actor_of({"after": 0}, weapon="sword"), "weapon"),
    (actor_of({"after": 0, "fire": {"count": 1, "spread": 0, "speed": 0, "life": 10, "size": 8, "bogus": 1}}), "bogus"),
])
def test_bad_actor_is_refused_by_name(actor, named):
    raw = pattern(frame(), actor=actor)
    with pytest.raises(recipe.RecipeError, match=named):
        compile_pattern(raw)


def test_fire_from_field_is_checked():
    bad_parts = burst(count=1)
    bad_parts["from"] = "middle"
    with pytest.raises(recipe.RecipeError, match="from"):
        compile_pattern(actor_pattern({"after": 0, "fire": bad_parts}))
    good = burst(count=1)
    good["from"] = "tip"
    compile_pattern(actor_pattern({"after": 0, "fire": good}))


def test_actor_coordinates_player_and_here_compile_to_the_sentinels():
    pat = compile_pattern(actor_pattern({"after": 0, "to": {"x": "player", "y": "here"}, "over": 1}))
    to = pat.actor_acts[0][3]
    assert to == (2 ** 30, 2 ** 29)
    pat2 = compile_pattern(actor_pattern({"after": 0, "to": "player", "over": 1}))
    assert pat2.actor_acts[0][3] == (2 ** 30, 2 ** 30)
