"""Input sources for recording without a keyboard."""

import re

from . import fixed as fx
from .arena import DOWN, KEY, LEFT, RIGHT, UP

KEYS = {"L": LEFT, "R": RIGHT, "U": UP, "D": DOWN}


def still(_arena):
    return 0


def wander(seed, hold=8):
    """A new direction every `hold` ticks, from its own random stream, so it never disturbs the pattern's.

    With a power (the arena has one), the power key is pressed for 2 ticks of every 37, in any mode.
    """
    state = fx.rng_seed(seed ^ 0x5EED)
    mask = 0

    def next_input(arena):
        nonlocal state, mask
        if arena.tick % hold == 0:
            state = fx.rng_next(state)
            mask = fx.rng_int(state, 0, 15)
        out = mask
        if getattr(arena, "power_kind", 0) and arena.tick % 37 in (0, 1):
            out = mask | KEY
        return out
    return next_input


def slowed(source, rate):
    """Another source, with the player's speed changed, as a status effect does."""
    return lambda arena: (source(arena), rate)


def script(text):
    """Keys and ticks, such as "N12 R30 DL15": wait 12, right for 30, down-left for 15, then stand still.

    A Z in front of a direction, or alone, adds the power key: "Z3 ZR2 N1 R1".
    """
    masks = []
    for word in text.split():
        m = re.fullmatch(r"(Z)?(N|[LRUD]{1,2})?([1-9]\d{0,2})", word)
        if not m or (m.group(1) is None and m.group(2) is None):
            raise ValueError(f"input script: cannot read {word!r}")
        mask = sum(KEYS[k] for k in set(m.group(2) or "") if k in KEYS)
        if m.group(1):
            mask |= KEY
        masks += [mask] * int(m.group(3))
    return lambda arena: masks[arena.tick] if arena.tick < len(masks) else 0
