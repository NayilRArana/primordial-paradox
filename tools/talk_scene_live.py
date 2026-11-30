#!/usr/bin/env python3
"""talk_scene_live.py: the scene chat's listen -> verdict contract, mirrored for a machine with no GameMaker.

Why a mirror. This repository has no GameMaker on the machine the gate runs on, so a feature whose whole point is an
interactive cutscene still has to be provable. The scene exchange is written twice: once in
game/scripts/pp_talk_persona/pp_talk_persona.gml for the game, and once here, and tests/test_talk_scene_live.py parses
the GML's own constants and strings and fails if the two disagree. The copy cannot drift quietly.

What is mirrored
    the request body (persona, player_text, turn, mood, history in the bridge's shape),
    the answer reader (two rows of 28, the verdict word, the mood, the hint, the source label),
    the verdict row the box draws ("* NYE IS PERSUADED."),
    the visible fallback (two rows, the unmoved verdict, the note) and the clocks that reach it
    (scene_timeout_steps for an answer, hear_timeout_steps for a transcription),
    the reply -> confirm -> finished order.

What is NOT mirrored
    the socket. Nothing here opens one. The live leg is proved in GML by its own branch and in tools/ai_bridge.py by
    its suite; a mirror that could reach the network would be a second client, which this file must never become.
    tools/talk_scene_probe.py is where a real localhost call is made, on purpose, as the card's manual test.

Usage, from another tool or a test:
    from talk_scene_live import SceneBox, load, clean_answer, render
    box = SceneBox(load(), npc="nye", plate="NYE")
    box.open(); box.type_line("my name is nayil"); box.submit()
    box.answer({"reply": ["NAYIL. N A Y I L."], "verdict": "persuaded", "mood": "calm", "source": "open-weights"}, "live")
    box.rows()   # ['* NAYIL. N A Y I L.', '* NYE IS PERSUADED.']
"""

from __future__ import annotations

import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# The scene path's own numbers, all of them read from data/talk_live.json and all of them with the GML's own defaults
# behind them. They are repeated here so a missing data file cannot make this mirror disagree with the game.
DEFAULTS = {
    "cols": 28,
    "chars_max": 120,
    "rows_shown": 2,
    "timeout_steps": 780,
    "scene_timeout_steps": 420,
    "hear_timeout_steps": 180,
    "voice_wait_steps": 60,
    "hold_steps_min": 15,
    "fallback_line_1": "THE LINE DID NOT",
    "fallback_line_2": "CARRY. SAY IT AGAIN.",
    "fallback_note": "NO ANSWER. SAY IT AGAIN.",
    "voice_note": "NO VOICE CAME BACK.",
    "prompt": "SAY IT YOURSELF",
    "hint_voice": "HOLD F5 TO SPEAK",
    "hint_wait": "THE SAILOR CONSIDERS IT",
    "empty_note": "Say something first.",
    "mode_default": "replay",
}

VERDICTS = ("persuaded", "unmoved", "angered")
MOODS = ("calm", "guarded", "rattled", "warm", "angry")
# The verdict words the drawn row may carry, in the sheet's own alphabet. Kept beside the map so a test can hold the row
# to a shape the font can draw rather than to a spelling somebody remembered.
VERDICT_WORDS = {"persuaded": "PERSUADED", "unmoved": "UNMOVED", "angered": "ANGERED"}
EFFECT_VERDICT = {"soften": "persuaded", "nudge": "persuaded", "setback": "angered",
                  "none": "unmoved", "end": "unmoved"}


def _path(rel, root=ROOT):
    return os.path.join(root, *rel.split("/"))


def load(root=ROOT):
    """data/talk_live.json's scene numbers and strings, with this file's defaults behind every missing key."""
    out = dict(DEFAULTS)
    with open(_path("data/talk_live.json", root), "r", encoding="utf-8-sig") as handle:
        doc = json.load(handle)
    limits = doc.get("limits") or {}
    timings = doc.get("timings") or {}
    strings = doc.get("strings") or {}
    voice = doc.get("voice") or {}
    out["cols"] = int(limits.get("cols_per_row", out["cols"]))
    out["chars_max"] = int(limits.get("chars_max", out["chars_max"]))
    out["rows_shown"] = int(limits.get("chars_shown_rows", out["rows_shown"]))
    out["timeout_steps"] = int(timings.get("timeout_steps", out["timeout_steps"]))
    out["scene_timeout_steps"] = int(timings.get("scene_timeout_steps", out["scene_timeout_steps"]))
    out["hear_timeout_steps"] = int(timings.get("hear_timeout_steps", out["hear_timeout_steps"]))
    out["voice_wait_steps"] = int(timings.get("voice_wait_steps", out["voice_wait_steps"]))
    out["hold_steps_min"] = int(voice.get("hold_steps_min", out["hold_steps_min"]))
    out["fallback_line_1"] = strings.get("scene_fallback_1", out["fallback_line_1"])
    out["fallback_line_2"] = strings.get("scene_fallback_2", out["fallback_line_2"])
    out["fallback_note"] = strings.get("scene_fallback_note", out["fallback_note"])
    out["voice_note"] = strings.get("voice_note", out["voice_note"])
    out["prompt"] = strings.get("prompt", out["prompt"])
    out["hint_voice"] = strings.get("hint_voice", out["hint_voice"])
    out["hint_wait"] = strings.get("hint_wait", out["hint_wait"])
    out["empty_note"] = strings.get("empty_note", out["empty_note"])
    out["mode_default"] = (doc.get("mode") or {}).get("default", out["mode_default"])
    out["doc"] = doc
    return out


def glyphs(root=ROOT):
    """The font's alphabet, read out of pp_font_gml's own return string so a test cannot pass against a stale copy."""
    with open(_path("game/scripts/pp_font/pp_font.gml", root), "r", encoding="utf-8-sig") as handle:
        text = handle.read()
    match = re.search(r'function pp_font_glyphs\(\)\s*\{\s*return\s*"((?:[^"\\]|\\.)*)"\s*;', text)
    if not match:
        raise SystemExit("pp_font.gml: pp_font_glyphs() not found, so the alphabet cannot be measured")
    return match.group(1).replace('\\"', '"').replace("\\\\", "\\")


def drawable(text, alphabet=None):
    alphabet = glyphs() if alphabet is None else alphabet
    return bool(text) and all(ch in alphabet for ch in text)


def scrub(text, data, alphabet=None):
    """Everything a line must survive before it is a request: the sheet's alphabet, one space per run, the cap."""
    alphabet = glyphs() if alphabet is None else alphabet
    kept = "".join(ch for ch in str(text) if ch in alphabet)
    kept = " ".join(kept.split())
    return kept[: int(data["chars_max"])]


_CUT = re.compile(r"\s")


def cut(text, cols):
    """pp_talk_cut: cut to a column count at the last space, so a word is never split."""
    if len(text) <= cols:
        return text
    head = text[:cols]
    space = head.rfind(" ")
    return head[:space] if space > 0 else head


def request_body(npc, line, history=None, mood="guarded"):
    """The JSON the scene sends: the persona path's shape, and the player's earlier lines stay home."""
    history = list(history or [])
    return {
        "persona": str(npc),
        "player_text": str(line),
        "turn": max(1, len(history) + 1),
        "mood": mood,
        "history": history,
    }


def verdict_word(value, alphabet=None):
    """A verdict word, from either shape the answer can carry: the bridge's word or the bake's effect name."""
    alphabet = glyphs() if alphabet is None else alphabet
    text = str(value or "").strip().lower()
    if text in VERDICT_WORDS:
        return VERDICT_WORDS[text]
    if text in EFFECT_VERDICT:
        return VERDICT_WORDS[EFFECT_VERDICT[text]]
    return VERDICT_WORDS["unmoved"]


def verdict_line(plate, verdict, alphabet=None):
    """The row the box draws under the reply: '* NYE IS PERSUADED.'"""
    return "* %s IS %s." % (str(plate).upper(), verdict_word(verdict, alphabet))


def clean_answer(doc, data=None, alphabet=None):
    """One answer, checked the way pp_talk_scene_answer_clean checks it. None means the whole answer is refused."""
    data = data or load()
    alphabet = glyphs() if alphabet is None else alphabet
    if not isinstance(doc, dict):
        return None
    cols = int(data["cols"])
    reply = []
    source_lines = doc.get("reply") if isinstance(doc.get("reply"), list) else doc.get("text")
    if not isinstance(source_lines, list):
        source_lines = []
    for line in source_lines:
        if len(reply) >= 2:
            break
        line = str(line).strip()
        if not line:
            continue
        if not drawable(line, alphabet):
            continue
        if len(line) > cols:
            line = cut(line, cols)
        reply.append(line)
    if not reply:
        return None
    verdict = doc.get("verdict")
    if isinstance(verdict, str) and verdict.strip().lower() in VERDICTS:
        verdict = verdict.strip().lower()
    elif isinstance(doc.get("effect"), str):
        verdict = EFFECT_VERDICT.get(doc["effect"].strip().lower(), "unmoved")
    else:
        verdict = "unmoved"
    mood = doc.get("mood") if doc.get("mood") in MOODS else "guarded"
    hint = ""
    if isinstance(doc.get("hint"), str) and doc["hint"].strip():
        hint = cut(scrub(doc["hint"], data, alphabet), cols)
    source = str(doc.get("source") or "unknown")
    return {"reply": reply, "verdict": verdict, "mood": mood, "hint": hint, "source": source}


def fallback(data=None, alphabet=None):
    """The visible fallback: what the box shows when nothing answered or the answer was refused."""
    data = data or load()
    alphabet = glyphs() if alphabet is None else alphabet
    return {
        "reply": [str(data["fallback_line_1"]).upper(), str(data["fallback_line_2"]).upper()],
        "verdict": "unmoved",
        "mood": "guarded",
        "hint": "",
        "source": "fallback",
        "note": str(data["fallback_note"]),
    }


def render(plate, answer, data=None, alphabet=None):
    """The rows the box draws for one answer, in order: the reply rows, the verdict row, then the hint."""
    data = data or load()
    rows = ["* " + line for line in answer["reply"]]
    rows.append(verdict_line(plate, answer["verdict"], alphabet))
    if answer.get("hint"):
        rows.append(answer["hint"])
    return rows


class SceneBox:
    """The scene state, step for step with pp_talk_scene_* in pp_talk_persona.gml."""

    def __init__(self, data=None, npc="nye", plate=None, mode=None, history=None):
        self.data = data or load()
        self.npc = str(npc)
        self.plate = (plate or str(npc).replace("_", " ")).upper()
        self.mode = mode or self.data["mode_default"]
        self.stage = ""
        self.text = ""
        self.pending = ""
        self.steps = 0
        self.hear_steps = 0
        self.voice_wait = 0
        self.reply = []
        self.verdict = "unmoved"
        self.mood = "guarded"
        self.hint = ""
        self.source = ""
        self.note = ""
        self.note_steps = 0
        self.finished = False
        self.said = []
        self.history = list(history or [])
        self.sent = []
        self.would_send = False

    # -- the box ---------------------------------------------------------
    def ready(self):
        return True

    def open(self):
        self.stage = "entry"
        self.text = ""
        self.pending = ""
        self.steps = 0
        self.hear_steps = 0
        self.voice_wait = 0
        self.reply = []
        self.note = ""
        self.finished = False
        return True

    def type_line(self, text):
        alphabet = glyphs()
        for ch in str(text):
            if ch not in alphabet:
                continue
            if len(self.text) >= int(self.data["chars_max"]):
                break
            self.text += ch
        return self.text

    def submit(self):
        line = scrub(self.text, self.data)
        if not line:
            self.note = self.data["empty_note"]
            self.note_steps = 90
            return False
        self.said.append(line)
        self.text = line
        self.pending = "talk"
        self.stage = "wait"
        self.steps = 0
        self.would_send = (self.mode == "live")
        self.sent.append(request_body(self.npc, line, self.history))
        return True

    def record(self, steps):
        """The voice key down, then up: the take has to clear the floor before anything is transcribed."""
        self.stage = "listen"
        self.voice_steps = int(steps)
        return True

    def release(self):
        """Key up. Under the floor nothing is sent; at or over it the samples are awaited, then /hear answers."""
        if self.stage != "listen":
            return False
        steps = getattr(self, "voice_steps", 0)
        self.stage = "entry"
        if steps < int(self.data["hold_steps_min"]):
            self.note = self.data["empty_note"]
            self.note_steps = 90
            return False
        self.voice_wait = 1
        return True

    def transcript(self, text):
        """The /hear answer: it fills the box the player edits. An empty answer says no voice came back."""
        text = scrub(text, self.data) if text else ""
        self.voice_wait = 0
        self.pending = ""
        self.hear_steps = 0
        self.stage = "entry"
        if not text:
            self.note = self.data["voice_note"]
            self.note_steps = 120
            return False
        self.text = text
        return True

    # -- the answer ------------------------------------------------------
    def step(self):
        if self.stage == "":
            return None
        if self.stage == "entry":
            if self.voice_wait > 0:
                self.voice_wait += 1
                if self.voice_wait > int(self.data["voice_wait_steps"]):
                    self.voice_wait = 0
                    self.note = self.data["voice_note"]
                    self.note_steps = 120
                return None
            if self.pending == "hear":
                self.hear_steps += 1
                if self.hear_steps > int(self.data["hear_timeout_steps"]):
                    self.pending = ""
                    self.hear_steps = 0
                    self.note = self.data["voice_note"]
                    self.note_steps = 120
                return None
            return None
        if self.stage == "wait":
            self.steps += 1
            if self.steps >= int(self.data["scene_timeout_steps"]):
                self.note_steps = 150
                return self.answer(None, "timeout")
        return None

    def answer(self, doc, via="live"):
        """pp_talk_scene_answer: every failure path lands on the visible fallback, labelled."""
        if via in ("timeout", "transport_error", "send_failed", "refused"):
            cleaned = None
        else:
            cleaned = clean_answer(doc, self.data)
        if cleaned is None:
            cleaned = fallback(self.data)
            via = "fallback"
        self.history = (self.history + [{"player_text": "", "reply": cleaned["reply"],
                                         "verdict": cleaned["verdict"]}])[-8:]
        self.reply = list(cleaned["reply"])
        self.mood = cleaned["mood"]
        self.hint = cleaned.get("hint", "")
        self.verdict = cleaned["verdict"]
        self.source = cleaned["source"]
        self.stage = ""
        self.pending = ""
        self.steps = 0
        self.via = via
        self.note = ""
        self.note_steps = 0
        if via == "fallback":
            self.note = self.data["fallback_note"]
            self.note_steps = 150
        return cleaned

    def confirm(self):
        """A confirm over the answer ends the exchange, which is what carries S5 on to the boarding."""
        if self.stage == "" and self.reply:
            self.finished = True
            return True
        return False

    def rows(self):
        rows = ["* " + line for line in self.reply]
        if self.stage == "" and self.reply:
            rows.append(verdict_line(self.plate, self.verdict))
        if self.hint:
            rows.append(self.hint)
        return rows


def main(argv=None):
    import argparse

    parser = argparse.ArgumentParser(description="Render one scene answer offline, the way the box draws it")
    parser.add_argument("--line", default="my name is nayil")
    parser.add_argument("--verdict", default="persuaded", choices=list(VERDICTS))
    parser.add_argument("--reply", default="NAYIL. N A Y I L.")
    parser.add_argument("--npc", default="nye")
    parser.add_argument("--plate", default="NYE")
    args = parser.parse_args(argv)
    data = load()
    box = SceneBox(data, npc=args.npc, plate=args.plate)
    box.open()
    box.type_line(args.line)
    box.submit()
    box.answer({"reply": [args.reply], "verdict": args.verdict, "mood": "calm", "source": "replay"}, "replay")
    for row in box.rows():
        print(row)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
