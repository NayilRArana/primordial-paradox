"""Prove that a pattern with random spawns can be dodged on every one of the 2**32 seeds.

A short book of plans is enough: for any seed, at least one plan in it is never touched. all_seeds.c checks that for
every seed. When it finds one the book does not cover, dodge.find plays that seed, the new plan joins the book, and the
seeds that failed are tried again. The finished book is the proof, and the check can be repeated by anyone with a C
compiler.
"""

import os
import shutil
import subprocess
import tempfile
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from pathlib import Path

from . import dodge
from . import fixed as fx
from .arena import CAP_STEPS, CX, CY, FULL_RATE, MARKER_HALF, WARN_STEPS, Arena

SEEDS = 1 << 32
KINDS = {"point": 0, "top": 1, "bottom": 2, "left": 3, "right": 4}
SOURCE = Path(__file__).with_name("all_seeds.c")


def is_random(pattern):
    return any(e.jitter > 0 or e.origin not in ("point", "centre") for e in pattern.events)


class Checker:
    """all_seeds.c, compiled, for one pattern."""

    def __init__(self, pattern, spare):
        for e in pattern.events:
            if e.aim or e.curve or e.wobble or e.origin not in KINDS:
                raise ValueError(f"{pattern.id}: all_seeds only models unaimed hazards that fly straight")
        compiler = shutil.which("cc") or shutil.which("gcc") or shutil.which("clang")
        if not compiler:
            raise RuntimeError("all_seeds needs a C compiler")
        self.pattern, self.spare, self.paths = pattern, spare, {}
        self.ticks = min(CAP_STEPS, max(WARN_STEPS + 1 + e.at + e.life for e in pattern.events))
        self.folder = tempfile.TemporaryDirectory()
        self.program = str(Path(self.folder.name) / "all_seeds.exe")        # Windows wants the ending, Linux ignores it
        subprocess.run([compiler, "-O3", "-march=native", "-o", self.program, str(SOURCE)], check=True)

    def path(self, plan):
        """The player's centre after every tick of a plan, then standing still, as text."""
        key = str(plan)
        if key not in self.paths:
            self.paths[key] = " ".join(f"{x} {y}" for x, y in self._walk(plan))
        return self.paths[key]

    def _walk(self, plan):
        a = Arena(self.pattern, 0)
        a.pattern = _Empty
        masks = [mask for mask, ticks in plan for _ in range(ticks)]
        out = [(CX, CY)]
        for t in range(self.ticks):
            a.step(masks[t] if t < len(masks) else 0)
            out.append((a.x + MARKER_HALF, a.y + MARKER_HALF))
        return out

    def text(self, plans):
        rows = [[len(self.pattern.events), len(plans), self.ticks, self.spare * fx.PX]]
        rows += [[WARN_STEPS + 1 + e.at, KINDS[e.origin], e.ox, e.oy, e.angle, e.jitter, e.speed, e.accel,
                  e.size * fx.PX // 2, e.life] for e in self.pattern.events]
        rows += [[self.path(plan)] for plan in plans]
        return "\n".join(" ".join(map(str, row)) for row in rows) + "\n"

    def run(self, text, first, last):
        """(seeds that failed, at most 200 of them, and how many failed in all)."""
        return self._call(text, str(first), str(last))

    def left(self, plans, seeds):
        """Those of these seeds that no plan covers."""
        return self._call(f"{self.text(plans)}{len(seeds)} {' '.join(map(str, seeds))}\n", "list")[0]

    def _call(self, text, *args):
        done = subprocess.run([self.program, *args], input=text, capture_output=True, text=True, check=True)
        *fails, last_line = done.stdout.splitlines()
        return [int(line.split()[1]) for line in fails], int(last_line.split()[2])


class _Empty:
    """No hazards and no end, so an arena only moves its player."""
    events, length = (), CAP_STEPS + 1


def _candidate(job):
    return dodge.find(*job, most=1500)


def learn(checker, plans, failed, pool):
    """Add plans until every one of these seeds is covered, each time the plan that covers the most of them.

    Candidates come from several of the seeds at once, some with room to spare, because a plan that keeps well clear on
    one seed tends to survive many.
    """
    while failed:
        jobs = [(checker.pattern, seed, hold, checker.spare + room)
                for seed in failed[:6] for room in (6, 3, 1, 0) for hold in (12, 15)]
        best, left = None, failed
        for plan in filter(None, pool.map(_candidate, jobs)):
            rest = checker.left([plan], failed)
            if len(rest) < len(left):
                best, left = plan, rest
        if best is None:
            raise RuntimeError(f"{checker.pattern.id}: no way through seed {failed[0]} was found")
        plans.append(best)
        failed = left


def prove(pattern, spare, seeds=SEEDS, say=lambda text: None):
    """The book of plans that covers seeds 0 to seeds - 1."""
    checker, plans = Checker(pattern, spare), []
    workers = os.cpu_count() or 1
    with ProcessPoolExecutor(min(workers, 61)) as finders, \
            ThreadPoolExecutor(workers) as checkers:          # 61 processes is the most Windows allows
        def sweep(parts):
            """Check these ranges together. Returns the ranges that had failures, after learning from them."""
            text = checker.text(plans)
            results = list(zip(parts, checkers.map(lambda part: checker.run(text, *part), parts)))
            learn(checker, plans, [seed for _, (failed, _) in results for seed in failed], finders)
            return [part for part, (_, count) in results if count]

        # Learn on small samples first, then put the plans that cover most at the front, where the table finds them.
        step = max(1, seeds // 64)
        plans.append(dodge.find(pattern, 0, 12, spare) or [[0, 12]])
        for size in (2000, 40000, 400000):
            parts = [(at, min(seeds, at + size // 16)) for at in range(0, seeds, step)][:64]
            while sweep(parts):
                pass
        plans.sort(key=lambda plan: checker.run(checker.text([plan]), 0, min(seeds, 4000))[1])
        say(f"{pattern.id}: learned {len(plans)} plans")

        size = max(1, seeds // 1024)
        todo = [(at, min(seeds, at + size)) for at in range(0, seeds, size)]
        while todo:
            todo = todo[workers * 4:] + sweep(todo[:workers * 4])       # what passed stays passed: plans are only added
            say(f"{pattern.id}: {len(todo)} of 1024 parts left, {len(plans)} plans")
    return plans


def count_failures(pattern, spare, plans):
    """How many of all the seeds no plan covers. Learns nothing: it only checks the book it is given."""
    checker = Checker(pattern, spare)
    text, size = checker.text(plans), SEEDS // 1024
    with ThreadPoolExecutor(os.cpu_count() or 1) as pool:
        return sum(pool.map(lambda at: checker.run(text, at, at + size)[1], range(0, SEEDS, size)))
