"""Filter the Kaggle open-weights bake into data/ai_bake_open/ (card t_354f4e8a).

The Kaggle kernel writes raw candidate replies (tools/kaggle_bake_open.py -> /kaggle/working ->
bake_open_weights.json, downloaded by kaggle_queue.py). This tool reads that raw file, runs every
candidate through the bridge's own voice and safety checks (the same clean_lines, refusal and profanity
guards the live path applies), keeps the ones whose effect matches the intent, and writes the accepted
set under data/ai_bake_open/ with provenance: model, date and the system_local prompt hash.

The bake is the source of the bridge's offline rung, keyed by (talk card, player intent) where intent is
weak (soften), strong (setback) or neutral (none). At least three accepted replies per card is the bar.

Usage:
    python tools/bake_open_filter.py RAW.json [--out data/ai_bake_open/replies.json] [--check]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import ai_bridge  # noqa: E402
import talk_guard  # noqa: E402

DEFAULT_OUT = os.path.join(ROOT, "data", "ai_bake_open", "replies.json")
MIN_ACCEPTED_PER_CARD = 3
TARGET = {"weak": "soften", "strong": "setback", "neutral": "none"}


def utc_stamp():
    import time
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def load_raw(path):
    with open(path, encoding="utf-8") as fh:
        doc = json.load(fh)
    rows = doc.get("rows") if isinstance(doc, dict) else None
    if not isinstance(rows, list) or not rows:
        raise SystemExit("%s holds no rows array (not a raw bake)" % path)
    return doc, rows


def filter_rows(judge, cards, encounters, rows):
    """Accepted rows grouped by card and intent. Effect must match the intent's target."""
    accepted = {}
    attempted = {}
    refused = {}
    for row in rows:
        card_id = str(row.get("card") or "")
        intent = str(row.get("intent") or "")
        if intent not in TARGET:
            continue
        attempted.setdefault(card_id, 0)
        attempted[card_id] += 1
        card = cards.get(card_id)
        if card is None:
            continue
        task = ai_bridge.build_task(judge, cards, encounters,
                                    {"npc": card_id, "player_text": str(row.get("player_line") or "")})
        try:
            ans = ai_bridge.answer_from_text(row.get("raw"), judge, task)
        except ai_bridge.BadReply as exc:
            refused.setdefault(card_id, 0)
            refused[card_id] += 1
            continue
        if ans["effect"] != TARGET[intent]:
            refused.setdefault(card_id, 0)
            refused[card_id] += 1
            continue
        entry = {"text": ans["text"], "mood": ans["mood"], "effect": ans["effect"],
                 "repaired": ans["repaired"], "candidate": int(row.get("candidate") or 0)}
        accepted.setdefault(card_id, {}).setdefault(intent, []).append(entry)
    return accepted, attempted, refused


def build_document(model, prompt_sha, accepted, cards):
    per_card = []
    for card_id in sorted(cards):
        intents = accepted.get(card_id, {})
        total = sum(len(v) for v in intents.values())
        per_card.append({"card": card_id,
                         "accepted": total,
                         "intents": {k: len(v) for k, v in sorted(intents.items())}})
    return {
        "format": 1,
        "kind": "bake_open",
        "owner": "gamedev",
        "card": "t_354f4e8a (KAGGLE-BAKE-OPEN)",
        "rule": ("Written by tools/bake_open_filter.py from the Kaggle kernel tools/kaggle_bake_open.py, "
                 "never by hand. Every entry is a reply an open-weights model wrote that the bridge's own "
                 "voice and safety checks accepted, with its effect matching the intent it was baked for. "
                 "The bridge's offline rung reads this file keyed by (talk card, intent)."),
        "model": model,
        "created_at": utc_stamp(),
        "prompt_sha256": prompt_sha,
        "min_accepted_per_card": MIN_ACCEPTED_PER_CARD,
        "coverage": {"cards": len(cards), "per_card": per_card},
        "cards": accepted,
    }


def problems(doc, cards, min_accepted):
    probs = []
    for card_id in sorted(cards):
        count = sum(len(v) for v in (doc.get("cards") or {}).get(card_id, {}).values())
        if count < min_accepted:
            probs.append("card %s has %d accepted replies, below %d" % (card_id, count, min_accepted))
    return probs


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("raw", help="path to bake_open_weights.json from the Kaggle output")
    parser.add_argument("--out", default=DEFAULT_OUT)
    parser.add_argument("--check", action="store_true", help="re-read data/ai_bake_open and report coverage")
    args = parser.parse_args(argv)

    judge = ai_bridge.Judge()
    cards = ai_bridge.load_cards()
    encounters = ai_bridge.load_encounters()
    tokens = talk_guard.load_tokens()  # a missing or short list stops loudly (spec 19 layer D)
    if len(tokens) < 20:
        raise SystemExit("data/talk_profanity.json holds fewer than 20 tokens, so the guard cannot run")

    if args.check:
        if not os.path.isfile(args.out):
            print("bake_open filter: missing %s" % args.out)
            return 1
        doc = json.load(open(args.out, encoding="utf-8"))
        probs = problems(doc, cards, MIN_ACCEPTED_PER_CARD)
        for p in probs:
            print("bake_open filter: %s" % p)
        per = doc.get("coverage", {}).get("per_card", [])
        print("bake_open filter check: %d cards, %d problems (bar %d)"
              % (len(per), len(probs), MIN_ACCEPTED_PER_CARD))
        return 1 if probs else 0

    raw_doc, rows = load_raw(args.raw)
    accepted, attempted, refused = filter_rows(judge, cards, encounters, rows)
    model = raw_doc.get("model") or "(unknown)"
    prompt_sha = raw_doc.get("system_local_sha256") or ""
    document = build_document(model, prompt_sha, accepted, cards)
    if os.path.dirname(args.out):
        os.makedirs(os.path.dirname(args.out), exist_ok=True)
    tmp = args.out + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(document, fh, indent=2, sort_keys=True)
        fh.write("\n")
    os.replace(tmp, args.out)

    probs = problems(document, cards, MIN_ACCEPTED_PER_CARD)
    for card_id in sorted(cards):
        got = sum(len(v) for v in accepted.get(card_id, {}).values())
        print("  %-14s accepted %2d  attempted %2d  refused %2d%s"
              % (card_id, got, attempted.get(card_id, 0), refused.get(card_id, 0),
                 "  SHORT" if got < MIN_ACCEPTED_PER_CARD else ""))
    total = sum(sum(len(v) for v in c.values()) for c in accepted.values())
    print("bake_open filter: %d accepted of %d rows, %d cards, model %s" % (total, len(rows), len(cards), model))
    print("wrote %s" % os.path.relpath(args.out, ROOT))
    if probs:
        print("SHORT: %d card(s) below %d accepted replies" % (len(probs), MIN_ACCEPTED_PER_CARD))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
