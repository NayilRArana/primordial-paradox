"""What one tick costs. The clock is read here and nowhere else in the package."""

import platform
import time

from . import bots, replay
from .arena import Arena
from .recipe import compile_pattern, load_pattern


def _stress(groups):
    """`groups` times 24 hazards, parked in the box away from the marker, alive for the whole phase."""
    frames = [{"at": 0, "count": 24, "spread": 0, "origin": {"x": 50 + i % 15, "y": 72 + i % 15}, "speed": 0,
               "angle": 0, "accel": 0, "curve": 0, "life": 900, "size": 8, "delay": 0, "jitter_angle": 0,
               "wobble": {"amp": 0, "period": 60}} for i in range(groups)]
    return compile_pattern({"id": f"stress_{24 * groups}", "name": "Stress", "shape": "wall", "length": 600,
                            "aim": "fixed", "max_concurrent": 4, "frames": frames})


def measure(pattern, repeat):
    """Sorted nanoseconds per tick, after the warning: (step alone, hash alone), and the most hazards alive."""
    steps, hashes, peak = [], [], 0
    clock = time.perf_counter_ns
    for seed in range(repeat):
        arena, source = Arena(pattern, seed), bots.wander(seed)
        while not arena.ended:
            mask, counted = source(arena), arena.warn_steps == 0
            t0 = clock()
            arena.step(mask)
            t1 = clock()
            arena.state_hash()
            t2 = clock()
            if counted:
                steps.append(t1 - t0)
                hashes.append(t2 - t1)
                peak = max(peak, len(arena.hazards))
    return sorted(steps), sorted(hashes), peak


def main(repeat):
    from .__main__ import M1
    print(f"Python {platform.python_version()}, {repeat} runs each, microseconds per tick")
    print(f"{'pattern':<14}{'peak':>5}{'step p50':>10}{'step p99':>10}{'hash p50':>10}{'hash p99':>10}{'both p50':>10}")
    rows = [load_pattern(M1, "m1_aimed"), load_pattern(M1, "m1_spread"), _stress(1), _stress(5), _stress(10)]
    for pattern in rows:
        s, h, peak = measure(pattern, repeat if peak_is_small(pattern) else max(1, repeat // 10))
        mid, high = len(s) // 2, len(s) * 99 // 100
        us = [v / 1000 for v in (s[mid], s[high], h[mid], h[high], s[mid] + h[mid])]
        print(f"{pattern.id:<14}{peak:>5}" + "".join(f"{v:>10.1f}" for v in us))


def peak_is_small(pattern):
    return len(pattern.events) < 100
