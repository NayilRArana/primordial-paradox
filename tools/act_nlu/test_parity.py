#!/usr/bin/env python3
"""Parity port for the GML free type ACT scoring (team G3).

Re-implements, from the exported _nlu_weights.json alone, exactly what
scripts/pp_act_freetype/pp_act_freetype.gml does at runtime: normalise,
spell correct by edit distance, drop a leading greentext "be <party>"
frame for features, word/char n gram TF-IDF, dot product plus bias,
softmax confidence, kind detection, sentiment. Compares its answers with
tools/act_nlu/eval_report.json (the trainer's in-process predictions) so
any drift between the exported weights and the GML mirror fails loudly.
Bot behaviour (reply banks, memory, mercy bounds) has no python mirror;
the mercy arithmetic rules are mirrored below for the record and checked
for bounds only.
"""
import json
import math
import re
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
PP = HERE.parents[1]
WEIGHTS = PP / "game" / "datafiles" / "encounters" / "act" / "_nlu_weights.json"
REPORT = HERE / "eval_report.json"
TOKEN_RE = re.compile(r"[a-z0-9']+")
PARTY = ["zander", "percy", "hadrian", "konrad"]


def levenshtein(a, b):
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (0 if ca == cb else 1)))
        prev = cur
    return prev[-1]


class Scoring:
    def __init__(self, model):
        self.m = model
        self.lexicon = set(model["lexicon"])
        self.vocab = {f: i for i, f in enumerate(model["vocab"])}

    def tokens(self, text):
        t = text.strip().lower()
        greentext = t.startswith(">")
        if greentext:
            t = t[1:].strip()
        asterisks = t.startswith("*")
        t = t.strip("*").strip().strip("\"'")
        return TOKEN_RE.findall(t), greentext, asterisks

    def spell(self, tokens):
        out = []
        for tok in tokens:
            if tok in self.lexicon or len(tok) < 4:
                out.append(tok)
                continue
            best, bestd = tok, 3
            for cand in self.lexicon:
                if abs(len(cand) - len(tok)) > 2:
                    continue
                d = levenshtein(tok, cand)
                if d < bestd or (d == bestd and cand < best):
                    best, bestd = cand, d
            limit = 1 if len(tok) <= 5 else 2
            out.append(best if bestd <= limit else tok)
        return out

    def features(self, tokens):
        toks = list(tokens)
        if len(toks) >= 2 and toks[0] == "be" and toks[1] in PARTY:
            toks = toks[2:]
        feats = Counter()
        for tok in toks:
            feats["w:" + tok] += 1
        for a, b in zip(toks, toks[1:]):
            feats["b:" + a + " " + b] += 1
        for tok in toks:
            padded = "<" + tok + ">"
            for n in (3, 4, 5):
                for i in range(len(padded) - n + 1):
                    feats["c:" + padded[i:i + n]] += 1
        return feats

    def classify(self, text):
        raw_tokens, greentext, asterisks = self.tokens(text)
        corrected = self.spell(raw_tokens)
        feats = self.features(corrected)
        vec = {}
        for f, c in feats.items():
            j = self.vocab.get(f)
            if j is not None:
                vec[j] = (1.0 + math.log(c)) * self.m["idf"][j]
        norm = math.sqrt(sum(v * v for v in vec.values())) or 1.0
        scores = []
        for ci in range(len(self.m["classes"])):
            s = self.m["bias"][ci] + sum(self.m["weights"][ci][j] * v / norm for j, v in vec.items())
            scores.append(s)
        best_i = max(range(len(scores)), key=lambda i: scores[i])
        mx = max(scores)
        exps = [math.exp(s - mx) for s in scores]
        intent = self.m["classes"][best_i]
        conf = exps[best_i] / sum(exps)
        kind = self.kind(corrected, greentext, asterisks, intent)
        sentiment = max(-1.0, min(1.0, sum(self.m["sentiment"].get(t, 0.0) for t in corrected) / 2.0))
        return {"intent": intent, "confidence": round(conf, 4), "kind": kind,
                "sentiment": round(sentiment, 4), "corrected": " ".join(corrected)}

    def kind(self, corrected, greentext, asterisks, intent):
        if asterisks or greentext:
            return "action"
        if not corrected:
            return "talk"
        verbs = set(self.m["action_verbs"])
        first = corrected[0]
        subjects = set(PARTY) | {"he", "she", "it", "the", "i"}
        verb = corrected[1] if len(corrected) > 1 and first in subjects else first
        if verb in verbs:
            return "action"
        if first == "i" and any(t in verbs for t in corrected[1:4]):
            return "action"
        if intent in ("offer_food", "offer_item", "music", "dance", "pet"):
            return "action"
        return "talk"


def mercy_delta(base, sentiment, is_repeat, apology_after_insult):
    """Mirror of the GML mercy clamp, bounds check only."""
    d = base + round(sentiment * 6)
    if is_repeat and d > 0:
        d //= 2
    if apology_after_insult:
        d += 4
    return max(-15, min(15, d))


def main():
    model = json.loads(WEIGHTS.read_text(encoding="utf-8"))
    report = json.loads(REPORT.read_text(encoding="utf-8"))
    scorer = Scoring(model)
    intent_ok = kind_ok = parity = 0
    cases = report["eval100"]
    for case in cases:
        got = scorer.classify(case["text"])
        if got["intent"] == case["predicted"]:
            parity += 1
        else:
            print(f"PARITY MISS trainer={case['predicted']} port={got['intent']} text={case['text']!r}")
        if got["intent"] == case["intent"]:
            intent_ok += 1
        if got["kind"] == case.get("kind", "talk"):
            kind_ok += 1
        else:
            print(f"KIND MISS expect={case.get('kind')} got={got['kind']} text={case['text']!r}")
    n = len(cases)
    print(f"cases: {n}")
    print(f"parity with trainer predictions: {parity}/{n}")
    print(f"intent accuracy vs expected: {intent_ok}/{n} = {intent_ok / n:.3f}")
    print(f"kind accuracy vs expected: {kind_ok}/{n} = {kind_ok / n:.3f}")
    assert mercy_delta(80, 1.0, False, True) == 15
    assert mercy_delta(-80, -1.0, False, False) == -15
    print("mercy clamp checks: OK")
    ok = parity == n and intent_ok / n >= 0.90 and kind_ok / n >= 0.90
    print("RESULT:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
