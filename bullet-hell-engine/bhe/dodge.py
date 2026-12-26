"""Find a way through a pattern: a run with no hits that a person could play.

The search steps the real Arena, so what it finds is a recording and the recording is the proof. It only considers play
a hand can do: one of the nine directions, held for at least `hold` ticks, with the hit boxes at least `spare` px apart.
In guard and on lines only the four directions and none are tried, and no plan ever uses a power.
"""

import copy

from . import fixed as fx
from .arena import FULL_RATE, HITBOX_INSET, MARKER_HALF, MARKER_HIT, Arena

MASKS = (0, 1, 2, 4, 8, 5, 6, 9, 10)
CARDINAL_MASKS = (0, 1, 2, 4, 8)
READY_TICKS = 6


def clearance(arena):
    """Position units between the player's hit box and the nearest hazard's, negative when they overlap."""
    mx, my = arena.x + MARKER_HALF, arena.y + MARKER_HALF
    best = 64 * fx.PX
    for hz in arena.hazards:
        if arena._harmless(hz):
            continue
        half = hz.size * fx.PX // 2
        x, y = hz.place()
        gap = max(abs(x + half - mx), abs(y + half - my)) - (half - HITBOX_INSET * fx.PX + MARKER_HIT)
        best = min(best, gap)
    return best


def trail_digest(arena):
    """A whole number digest of the recorded centres, for telling echo trails apart in the visited set."""
    d = 0
    for cx, cy in getattr(arena, "trail", ()):
        d = (d * 1664525 + (cx & 0xFFFFFFFF) + 97 * (cy & 0xFFFF) + 1) % 4294967296
        d = (d * 1664525 + (cy & 0xFFFFFFFF) + 193 * (cx & 0xFFFF) + 7) % 4294967296
    return d


def _copy(arena):
    out = copy.copy(arena)
    out.hazards = [copy.copy(h) for h in arena.hazards]
    out.trail = list(getattr(arena, "trail", ()))
    if getattr(arena, "enemy", None) is not None:
        out.enemy = copy.copy(arena.enemy)
    return out


def _visited_key(a, pattern):
    key = [a.tick, a.x // (2 * fx.PX), a.y // (2 * fx.PX)]
    if a.mode == 1 or getattr(pattern, "shifts", ()):
        key.append(a.facing)
        key.append(min(READY_TICKS, a.tick - getattr(a, "face_stamp", -1000000)))
    if a.mode == 2:
        key.append(a.prev_dir)
        key.append(getattr(a, "hop_left", 0))
    if getattr(pattern, "echo_specs", ()):
        key.append(trail_digest(a))
    return tuple(key)


def _weapon_blocked_by_shield(a):
    """True when a live weapon touches now but the fist was on the shield side, so the arena let it pass."""
    if a.mode != 1 or a.enemy is None or not a.enemy.live:
        return False
    if not a._weapon_touch():
        return False
    fx0, fy0 = a._fist(a.enemy)
    side = a._side_of(fx0 - (a.x + MARKER_HALF), fy0 - (a.y + MARKER_HALF))
    return side in a._shield_sides()


def find(pattern, seed=1, hold=12, spare=4, rate=FULL_RATE, most=4000):
    """Input runs [[mask, ticks], ...] for one clean phase, or None when `most` tries found none."""
    need = spare * fx.PX
    seen = set()
    tries = 0
    # Depth first: always go on from the choice that keeps furthest from every bullet, and back up when it is closed.
    stack = [(Arena(pattern, seed), ())]
    while stack and tries < most:
        arena, path = stack.pop()
        masks = CARDINAL_MASKS if arena.mode in (1, 2) else MASKS
        options = []
        for mask in masks:
            tries += 1
            a, low, ticks = _copy(arena), 64 * fx.PX, 0
            hits0 = a.hits
            ok = True
            while ticks < hold and not a.ended:
                stopped0 = getattr(a, "stopped", 0)
                a.step(mask, rate)
                ticks += 1
                if a.hits > hits0:
                    ok = False
                    break
                if a.mode == 1:
                    if getattr(a, "stopped", 0) > stopped0 and getattr(a, "last_stop_gap", 99) < READY_TICKS:
                        ok = False
                        break
                    if _weapon_blocked_by_shield(a) and a.tick - getattr(a, "face_stamp", -1000000) < READY_TICKS:
                        ok = False
                        break
                else:
                    low = min(low, clearance(a))
                    if low < need:
                        ok = False
                        break
            if not ok or a.capped:
                continue
            there = _visited_key(a, pattern)
            if there in seen:
                continue
            seen.add(there)
            step = path + ((mask, ticks),)
            if a.ended:
                return _join(step)
            turn = 0 if path and path[-1][0] == mask else 2 * fx.PX         # keep going the same way when it is as good
            options.append((low - turn, len(options), a, step))
        options.sort(key=lambda o: o[:2])
        stack += [(a, step) for _, _, a, step in options]
    return None


def _join(steps):
    out = []
    for mask, ticks in steps:
        if out and out[-1][0] == mask:
            out[-1][1] += ticks
        else:
            out.append([mask, ticks])
    return out
