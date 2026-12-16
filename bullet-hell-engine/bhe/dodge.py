"""Find a way through a pattern: a run with no hits that a person could play.

The search steps the real Arena, so what it finds is a recording and the recording is the proof. It only considers play
a hand can do: one of the nine directions, held for at least `hold` ticks, with the hit boxes at least `spare` px apart.
"""

import copy

from . import fixed as fx
from .arena import FULL_RATE, HITBOX_INSET, MARKER_HALF, MARKER_HIT, Arena

MASKS = (0, 1, 2, 4, 8, 5, 6, 9, 10)


def clearance(arena):
    """Position units between the player's hit box and the nearest hazard's, negative when they overlap."""
    mx, my = arena.x + MARKER_HALF, arena.y + MARKER_HALF
    best = 64 * fx.PX
    for hz in arena.hazards:
        half = hz.size * fx.PX // 2
        x, y = hz.place()
        gap = max(abs(x + half - mx), abs(y + half - my)) - (half - HITBOX_INSET * fx.PX + MARKER_HIT)
        best = min(best, gap)
    return best


def _copy(arena):
    out = copy.copy(arena)
    out.hazards = [copy.copy(h) for h in arena.hazards]
    return out


def find(pattern, seed=1, hold=12, spare=4, rate=FULL_RATE, most=4000):
    """Input runs [[mask, ticks], ...] for one clean phase, or None when `most` tries found none."""
    need = spare * fx.PX
    seen = set()
    tries = 0
    # Depth first: always go on from the choice that keeps furthest from every bullet, and back up when it is closed.
    stack = [(Arena(pattern, seed), ())]
    while stack and tries < most:
        arena, path = stack.pop()
        options = []
        for mask in MASKS:
            tries += 1
            a, low, ticks = _copy(arena), 64 * fx.PX, 0
            while ticks < hold and not a.ended:
                a.step(mask, rate)
                ticks += 1
                low = min(low, clearance(a))
                if low < need:
                    break
            if low < need or a.capped:
                continue
            there = (a.tick, a.x // (2 * fx.PX), a.y // (2 * fx.PX))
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
