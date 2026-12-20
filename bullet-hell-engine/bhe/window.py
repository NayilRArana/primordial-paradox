"""A plain window to play a pattern or watch a replay. It only draws: every tick is Arena.step with an input mask, and
the clock decides when a tick happens, never what it does."""

import os
import time
import tkinter as tk

from . import arena as ar
from . import replay
from .fixed import PX, TRIG_ONE

SCALE = 3
TICK_SECONDS = 1 / 60
KEYS = {"Left": ar.LEFT, "a": ar.LEFT, "Right": ar.RIGHT, "d": ar.RIGHT,
        "Up": ar.UP, "w": ar.UP, "Down": ar.DOWN, "s": ar.DOWN}


class Window:
    """Steps run.step(mask) sixty times a second until run.arena ends, then calls finished() for the closing line."""

    def __init__(self, title, new_run, next_mask, finished):
        self.new_run, self.next_mask, self.finished = new_run, next_mask, finished
        self.held, self.releasing = set(), {}
        self.root = tk.Tk()
        self.root.title(title)
        self.root.resizable(False, False)
        self.canvas = tk.Canvas(self.root, width=256 * SCALE, height=240 * SCALE, bg="#101018", highlightthickness=0)
        self.canvas.pack()
        self.root.bind("<KeyPress>", self.press)
        self.root.bind("<KeyRelease>", self.release)
        self.restart()
        self.loop()
        self.root.mainloop()

    def restart(self):
        self.run, self.message = self.new_run(), ""
        self.due = time.perf_counter() + TICK_SECONDS

    def press(self, event):
        key = event.keysym if len(event.keysym) > 1 else event.keysym.lower()
        if key == "Escape":
            self.root.destroy()
        elif key == "r":
            self.restart()
        elif key in KEYS:
            if key in self.releasing:
                self.root.after_cancel(self.releasing.pop(key))
            self.held.add(key)

    def release(self, event):
        """X11 repeats a held key as release then press, so a release counts only if no press follows at once."""
        key = event.keysym if len(event.keysym) > 1 else event.keysym.lower()
        if key in self.held and key not in self.releasing:
            self.releasing[key] = self.root.after(8, self.let_go, key)

    def let_go(self, key):
        self.releasing.pop(key, None)
        self.held.discard(key)

    def keyboard(self):
        mask = 0
        for key in self.held:
            mask |= KEYS[key]
        return mask

    def loop(self):
        now = time.perf_counter()
        self.due = max(self.due, now - 5 * TICK_SECONDS)        # after a stall, slow down rather than jump
        while self.due <= now and not self.message:
            self.due += TICK_SECONDS
            try:
                self.run.step(self.next_mask(self))
                if self.run.arena.ended:
                    self.message = self.finished(self.run)
            except (replay.ReplayMismatch, replay.ReplayError) as err:
                self.message = f"MISMATCH: {err}"
        self.draw()
        self.root.after(4, self.loop)

    def box(self, x, y, size, **look):
        """A square given in position units, inset and outline included by the caller."""
        self.canvas.create_rectangle(x * SCALE / PX, y * SCALE / PX, (x + size) * SCALE / PX, (y + size) * SCALE / PX,
                                     **look)

    def draw(self):
        a, c, inset = self.run.arena, self.canvas, ar.HITBOX_INSET * PX
        c.delete("all")
        edge = "#ffffff" if a.warn_steps // 3 % 2 else "#5a6a9a"
        c.create_rectangle(ar.X1 * SCALE / PX - 2, ar.Y1 * SCALE / PX - 2, ar.X2 * SCALE / PX + 2,
                           ar.Y2 * SCALE / PX + 2, outline=edge, width=2)
        for h in a.hazards:
            size = h.size * PX
            x, y = h.place()
            self.box(x, y, size, fill="#4a5878", outline="")
            self.box(x + inset, y + inset, size - 2 * inset, fill="#9fb4e8", outline="")
            if getattr(h, "warn", 0) and h.age <= h.warn:
                # Still in its warning: it cannot hit yet, so draw the closing outline instead of a live hit box.
                grow = (h.warn - h.age) * PX // 2
                self.box(x - grow, y - grow, size + 2 * grow, outline="#ffd75e", width=2)
            if h.speed == 0 and getattr(h, "program", 0) and h.age > getattr(h, "warn", 0):
                # A waiting bullet with its direction chosen: dotted line along where it will fly.
                cx, cy = (x + size // 2) * SCALE / PX, (y + size // 2) * SCALE / PX
                reach = 48 * SCALE
                c.create_line(cx, cy, cx + h.dx * reach / TRIG_ONE, cy + h.dy * reach / TRIG_ONE,
                              fill="#ffd75e", dash=(3, 3), width=2)
        for t in a.telegraphs():
            if t["kind"] == "spawn":
                grow = t["spawn_in"] * PX // 8
                self.box(t["x"] - grow, t["y"] - grow, t["size"] + 2 * grow, outline="#5a6a9a", width=1)
        if a.inv // 4 % 2 == 0:
            size = ar.MARKER_SIZE * PX
            self.box(a.x, a.y, size, fill="#7a3038", outline="")
            self.box(a.x + inset, a.y + inset, size - 2 * inset, fill="#ff6b6b", outline="")
        self.text(12, f"{a.pattern.id}   tick {a.tick}   hits {a.hits}   bullets {len(a.hazards)}")
        self.text(28, f"state hash {a.state_hash()}")
        self.text(196, self.message or "The light squares are the hit boxes")
        self.text(212, "Arrows or WASD move    R restart    Esc close")

    def text(self, y, words):
        self.canvas.create_text(128 * SCALE, y * SCALE, text=words, fill="#e8ecf8", font=("TkFixedFont", 12),
                                width=250 * SCALE, justify="center")


def play(pattern, seed, out):
    def finished(run):
        data = run.data()
        os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
        replay.save(data, out)
        replay.play(replay.load(out), pattern)          # from the file, from tick 1
        line = f"{'CLEAR' if run.arena.cleared else f'HITS: {run.arena.hits}'}. Saved, and all {run.arena.tick} hashes replay"
        print(f"{out}: {line}")
        return line
    Window(f"Play {pattern.id}", lambda: replay.Recorder(pattern, seed), Window.keyboard, finished)


class _Watched:
    """Feeds a replay back one tick at a time and stops at the first hash that differs."""

    def __init__(self, data, pattern):
        self.arena = ar.Arena(pattern, data["seed"])
        self.legacy = data.get("format") == replay.LEGACY_FORMAT
        self.arena.legacy = 1 if self.legacy else 0
        self.steps = [(mask, *rate) for mask, ticks, *rate in data["inputs"] for _ in range(ticks)]
        self.hashes = data["hashes"]

    def step(self, _mask):
        i = self.arena.tick
        if i >= len(self.steps):
            raise replay.ReplayMismatch(i + 1, "the run ended", "still going")
        self.arena.step(*self.steps[i])
        got = self.arena.state_hash(legacy=self.legacy)
        if got != self.hashes[i]:
            raise replay.ReplayMismatch(i + 1, self.hashes[i], got)


def watch(data, pattern):
    try:
        replay.play(data, pattern)
    except replay.ReplayMismatch as err:
        print(f"this replay does not match, the window will stop there: {err}")
    Window(f"Watch {pattern.id}", lambda: _Watched(data, pattern), lambda _window: 0,
           lambda run: f"MATCH: all {run.arena.tick} tick hashes")
