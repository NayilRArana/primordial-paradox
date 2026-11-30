"""Regenerate tools/kaggle_bake_open.py from the current talk data (card t_354f4e8a).

The Kaggle kernel must be self-contained: it cannot read data/talk_cards.json on the desktop, so this
script reads the ten talk cards and the judge's open-weights prompt (system_local) and injects them into
the kernel template as JSON literals. Run it whenever the cards or the judge prompt change and the bake
needs to be redone.

    python tools/make_bake_open_kernel.py

It replaces the __CARDS_JSON__ and __SYSTEM_LOCAL_JSON__ markers in tools/kaggle_bake_open.py.
"""
import hashlib
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CARDS_PATH = os.path.join(ROOT, "data", "talk_cards.json")
JUDGE_PATH = os.path.join(ROOT, "data", "talk", "sailor_judge.json")
KERNEL_PATH = os.path.join(ROOT, "tools", "kaggle_bake_open.py")


def compact_cards(doc):
    out = []
    for card in doc.get("cards") or []:
        cid = card.get("id")
        weak_topics = []
        weak_examples = []
        strong_topics = []
        strong_examples = []
        for t in card.get("weak_topics") or []:
            weak_topics.append(t.get("topic", ""))
            weak_examples.append([str(e).strip() for e in (t.get("examples") or []) if str(e).strip()])
        for t in card.get("strong_topics") or []:
            strong_topics.append(t.get("topic", ""))
            strong_examples.append([str(e).strip() for e in (t.get("examples") or []) if str(e).strip()])
        out.append({
            "id": cid,
            "name": str(cid).replace("_", " ").title(),
            "voice": card.get("voice", ""),
            "wants": list(card.get("wants") or []),
            "fears": list(card.get("fears") or []),
            "weak_topics": weak_topics,
            "strong_topics": strong_topics,
            "weak_examples": weak_examples,
            "strong_examples": strong_examples,
            "phase_note": "",
        })
    return out


def main():
    cards_doc = json.load(open(CARDS_PATH, encoding="utf-8"))
    judge_doc = json.load(open(JUDGE_PATH, encoding="utf-8"))
    cards = compact_cards(cards_doc)
    system_local = judge_doc.get("system_local") or judge_doc.get("system") or ""
    if not cards:
        raise SystemExit("data/talk_cards.json holds no cards")
    if len(system_local) < 200:
        raise SystemExit("the judge file's system_local is missing or too short")

    tmpl = open(KERNEL_PATH, encoding="utf-8").read()
    if "__CARDS_JSON__" not in tmpl or "__SYSTEM_LOCAL_JSON__" not in tmpl:
        raise SystemExit("%s is missing its injection markers" % os.path.relpath(KERNEL_PATH, ROOT))
    out = tmpl.replace("__CARDS_JSON__", json.dumps(cards, indent=2, ensure_ascii=False))
    out = out.replace("__SYSTEM_LOCAL_JSON__", json.dumps(system_local, ensure_ascii=False))
    with open(KERNEL_PATH, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(out)

    print("cards: %d %s" % (len(cards), [c["id"] for c in cards]))
    print("system_local chars: %d, sha256 %s"
          % (len(system_local), hashlib.sha256(system_local.encode("utf-8")).hexdigest()))
    print("total candidates: %d (10 cards x 3 intents x 5)" % (len(cards) * 3 * 5))
    print("wrote %s" % os.path.relpath(KERNEL_PATH, ROOT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
