"""Phase H 2026-12-13: a trailing officer must start the fight. Python mirror of pp_police_contact, pp_police_chase_factor,
pp_police_fires and pp_police_stale plus pins on the GML."""
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parents[1]
GML = (ROOT / "game/scripts/pp_police/pp_police.gml").read_text(encoding="utf-8")
M = {k: int(v) for k, v in re.findall(r"#macro (PP_POLICE_[A-Z_]+) (\d+)", GML)}
TILE = 16


def contact(dx, dy, near):
    d = max(abs(dx), abs(dy))
    return d <= M["PP_POLICE_REACH_PX"] or (d <= M["PP_POLICE_NEAR_PX"] and near >= M["PP_POLICE_NEAR_STEPS"])


def factor(base, dist):
    return max(base, 1.0) if dist <= TILE * 3 else base


def fires(c, was, age, moving, grace, req):
    if not c or grace or req:
        return False
    return (not was) or (moving and age >= M["PP_POLICE_LATCH_STEPS"])


def stale(last, now):
    return last >= 0 and now - last > M["PP_POLICE_STALE_MS"]


def test_contact_is_about_one_tile_not_strict_overlap():
    assert contact(15, 0, 0) and contact(0, -16, 0) and contact(10, 12, 0)
    assert not contact(17, 0, 0) and not contact(30, 0, 0)
    assert contact(30, 5, 45) and not contact(30, 5, 44) and not contact(40, 0, 999)


def test_a_trailing_officer_closes_in_and_fires():
    # the hero walks at 1.0; an officer inside three tiles is lifted to 1.0, so the gap holds. Inside two tiles the near counter
    # reaches 45 and the contact fires; inside one tile it fires at once.
    for gap, expect in ((14, 0), (30, 44)):
        near, fired_at = 0, None
        for step in range(200):
            near = near + 1 if gap <= 32 else 0
            if fires(contact(gap, 0, near), False, 0, True, False, False):
                fired_at = step
                break
        assert fired_at == expect, (gap, fired_at)
    assert factor(0.7, 30) == 1.0


def test_a_latched_touch_no_longer_blocks_forever_but_grace_and_battle_still_do():
    assert not fires(True, True, 10, True, False, False)
    assert fires(True, True, 45, True, False, False)
    assert not fires(True, True, 500, False, False, False)      # a stationary hero keeps the old no repeat rule
    assert not fires(True, False, 0, True, True, False)         # grace
    assert not fires(True, False, 0, True, False, True)         # a battle already requested
    assert fires(True, False, 0, False, False, False)


def test_chase_ends_when_the_overworld_did_not_run():
    assert not stale(-1, 10**6) and not stale(1000, 1100) and stale(1000, 1300)
    for needle in ("function pp_police_stale(_last_ms, _now_ms)", "if (pp_police_stale(_last, _now))",
                   "_world.police[s].state = \"patrol\"", "if (array_length(_world.police) > 0) _world.police = [];",
                   "pp_police_chase_factor(_o.type.chase", "pp_police_fires(_overlap, _was_touch, _age, _hero_moving, _grace"):
        assert needle in GML, needle
    assert factor(0.7, 100) == 0.7 and factor(0.7, 40) == 1.0 and factor(0.95, 10) == 1.0


def test_battle_end_and_heat_zero_rules_remain():
    assert "_world.police[i].state = \"patrol\";" in GML and "_world.police = [];" in GML
    assert "never above 1.0" in (ROOT / "data/project.json").read_text(encoding="utf-8")
