#!/usr/bin/env python3
"""Offline trainer for the free type ACT engine (team G3, 2026-12-17).

Trains a TF-IDF (word 1-2 grams plus character 3-5 grams) logistic regression
intent classifier with scikit-learn when available, else a multinomial naive
Bayes fallback with the same exported shape. Exports weights to
game/datafiles/encounters/act/_nlu_weights.json (and data/encounters/act/)
so the GML runtime (scripts/pp_act_freetype) can score with a plain dot
product and softmax. No network, no LLM anywhere.

Input act files: the real ones at <encounters>/act/<enemy_id>.json when they
exist (team G2B), otherwise tools/act_nlu/sample_acts/. The generic template
corpus below always contributes. Held out split is stratified and seeded.
"""
import json
import math
import random
import re
import sys
import zlib
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
PP = HERE.parents[1]
GAME_ACT_DIR = PP / "game" / "datafiles" / "encounters" / "act"
DATA_ACT_DIR = PP / "data" / "encounters" / "act"
SAMPLE_DIR = HERE / "sample_acts"
EVAL_INPUTS = HERE / "eval_inputs.json"
REPORT = HERE / "eval_report.json"
SEED = 20261217
CONF_THRESHOLD = 0.45

PARTY = ["zander", "percy", "hadrian", "konrad"]
ITEMS = ["biscuit", "chip", "chips", "crumb", "sandwich", "tea", "coin", "key", "rope", "flower", "shell", "pastie"]
FOODS = ["chip", "chips", "biscuit", "sandwich", "pastie", "crumb", "tea"]
ENEMY_SLOTS = ["gull", "rat", "sailor", "crab", "knot", "wave", "slime", "Percy", "Morgan"]

# Generic templates per intent. Slots: {enemy} {item} {food} {actor}.
TEMPLATES = {
    "greet": [
        "hello", "hello there", "hi", "hey there", "good morning", "good evening",
        "hello {enemy}", "hi {enemy}", "hey {enemy}, hello", "greetings",
        "hello, sorry to bother you", "hello. nice day for it", "hi there",
        "good day to you", "hello friend", "hello, I mean no harm",
        "hi, can we talk", "hello, mind if I say hello",
        "wave at the {enemy}", "{actor} waves hello", "waves at the {enemy}",
    ],
    "compliment": [
        "you have lovely feathers", "nice feathers", "you look great",
        "well done you", "good job", "you are beautiful", "lovely work",
        "nice whiskers", "beautiful wings", "you are very quick",
        "smart little {enemy}", "what a splendid {enemy}", "your voice is lovely",
        "great singing voice", "you are doing brilliantly", "nice one",
        "lovely smile", "you smell nice actually", "thoroughly splendid",
        "that was brilliant work",
    ],
    "insult": [
        "you are stupid", "you idiot", "dumb {enemy}", "stupid bird",
        "you smell awful", "shut up", "you are useless", "hate you",
        "go away you clown", "pathetic", "you are the worst",
        "ugly brute", "you silly fool", "get lost, idiot",
        "you are hopeless", "terrible creature", "shut your beak",
        "i hate you", "you are a nuisance",
    ],
    "apologise": [
        "sorry", "sorry about that", "I apologise", "I am sorry",
        "forgive me please", "my fault, sorry", "sorry, my mistake",
        "please forgive me", "I said sorry", "sorry for shouting",
        "apologies, that was rude", "sorry {enemy}", "my bad, sorry",
        "sorry about before", "please accept my apology",
        "{actor} apologising softly", "apologising to the {enemy}",
        "apologising quietly",
    ],
    "ask_name": [
        "what is your name", "who are you", "what are you called",
        "what should I call you", "your name please", "may I ask your name",
        "who goes there, what is your name", "tell me your name",
        "what is a {enemy} like you called", "name yourself please",
    ],
    "ask_help": [
        "can you help me", "could you help me please", "please help",
        "help me please", "I need help", "will you help me",
        "help, I am stuck", "could you help with this", "help please {enemy}",
        "I could use your help", "can you help us",
    ],
    "offer_food": [
        "have a {food}", "I offer you a {food}", "take this {food} please",
        "would you like a {food}", "here, a {food} for you",
        "I brought a {food}", "{actor} offers the {enemy} a {food}",
        "eat this {food}", "a {food} for you, friend",
        "please have some {food}", "I have a {food} if you want it",
        "share my {food} with me",
    ],
    "offer_item": [
        "I offer you this {item}", "take this {item}", "here is a {item} for you",
        "would you like this {item}", "I give you the {item}",
        "please take the {item}", "{actor} hands the {enemy} a {item}",
        "a {item}, as a gift", "have this {item}, it is yours",
        "I brought you a {item}",
    ],
    "joke": [
        "why did the {enemy} cross the quay", "tell you a joke",
        "here is a joke", "why did the chicken cross the road",
        "knock knock", "want to hear a joke", "a funny joke for you",
        "why do gulls fly over the sea", "make me laugh please",
        "I have a joke", "what do you call a {enemy} on holiday",
        "joke time", "let me tell you something funny",
    ],
    "music": [
        "sing a song", "I will sing for you", "let us sing together",
        "sing sing sing", "play some music", "I sing a little tune",
        "{actor} sings softly", "hum a tune with me",
        "sing a shanty", "music, yes, let us sing",
    ],
    "dance": [
        "dance with me", "I dance a little jig", "let us dance",
        "{actor} does a silly dance", "dance dance dance",
        "a little dance for you", "I spin around and dance",
        "join my dance, {enemy}",
    ],
    "pet": [
        "*pats the {enemy}*", "pat pat", "I pat the {enemy} gently",
        "*{actor} pats the {enemy} on the head*", "gentle pat for you",
        "stroke your feathers", "I pet the {enemy}",
        "*give the {enemy} a friendly pat*",
    ],
    "mercy_ask": [
        "please spare me", "I beg you, let me go", "spare me please",
        "no need to fight", "can we stop fighting", "please do not hurt me",
        "mercy please", "I surrender, no fighting",
        "let us be friends instead of fighting", "please, mercy",
        "I do not want to fight you", "spare us, please",
    ],
    "leave": [
        "I will go now goodbye", "let me leave please",
        "goodbye then", "I am leaving sorry", "time for me to go",
        "farewell {enemy}", "I will be off now", "goodbye for now",
        "see you later", "I must go, goodbye",
    ],
    "thanks": [
        "thank you", "thanks very much", "thank you kindly",
        "thanks a lot", "thank you for that", "many thanks {enemy}",
        "thanks, that helps", "thank you so much",
        "cheers, thanks", "I appreciate it, thank you",
    ],
    "question": [
        "what do you want", "why are you here", "what happened",
        "where are we going", "do you know the way", "what is this place",
        "how did you get here", "why is the tide out",
        "what are you doing", "where is the ferry",
        "how do you feel", "are you alright",
    ],
    "listen": [
        "I will listen", "go on, I am listening", "tell me more",
        "I hear you", "say it plainly, I listen", "go on then",
        "I am listening, talk", "speak, I hear you",
        "tell me everything", "I will just listen",
    ],
    "chat": [
        "nice weather today", "the tide is turning", "lovely quay this morning",
        "I like this harbour", "quiet today, is it not",
        "the sea sounds nice", "I walked here from the station",
        "funny old day for a storm", "the gulls are loud today",
        "I like standing on wood", "the watch is long, is it not",
        "soup weather out there",
    ],
}

SENTIMENT = {
    "lovely": 1.0, "beautiful": 1.0, "nice": 0.8, "great": 0.8, "brilliant": 1.0,
    "splendid": 1.0, "good": 0.6, "happy": 0.8, "glad": 0.8, "friendly": 0.8,
    "thank": 0.7, "thanks": 0.7, "please": 0.4, "sorry": 0.5, "love": 0.9,
    "wonderful": 1.0, "clever": 0.8, "kind": 0.8, "help": 0.5, "helpful": 0.8,
    "stupid": -1.0, "idiot": -1.0, "dumb": -0.9, "hate": -1.0, "awful": -0.9,
    "useless": -0.9, "pathetic": -1.0, "ugly": -0.9, "worst": -1.0,
    "shut": -0.7, "clown": -0.6, "fool": -0.8, "hopeless": -0.9,
    "terrible": -0.9, "nuisance": -0.7, "smell": -0.3, "angry": -0.7,
    "bad": -0.6, "silly": -0.4, "shouting": -0.5,
}
MERCY_BASE = {
    "greet": 4, "compliment": 8, "insult": -8, "apologise": 6, "ask_name": 3,
    "ask_help": 4, "offer_food": 10, "offer_item": 9, "joke": 5, "music": 6,
    "dance": 5, "pet": 8, "mercy_ask": 6, "leave": 1, "thanks": 5,
    "question": 2, "listen": 4, "chat": 2,
}
ACTION_VERBS = ["pat", "give", "offer", "hand", "wave", "dance", "sing", "hug", "kick",
                "poke", "feed", "throw", "spin", "jump", "bow", "salute", "tickle", "boop"]
TOKEN_RE = re.compile(r"[a-z0-9']+")


def norm_tokens(text):
    """Mirror of the GML normaliser: strip greentext/asterisk markers, lower, tokenise."""
    t = text.strip().lower()
    if t.startswith(">"):
        t = t[1:].strip()
    t = t.strip("*").strip()
    return TOKEN_RE.findall(t)


def features_for(text):
    """Word 1-2 grams plus character 3-5 grams per token. Mirror in GML.
    A leading greentext frame ("be Zander ...") is story framing, not intent,
    so those two tokens are dropped before featurising (kind and echo keep them)."""
    toks = norm_tokens(text)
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


def levenshtein(a, b):
    if a == b:
        return 0
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (0 if ca == cb else 1)))
        prev = cur
    return prev[-1]


def spell_correct(tokens, lexicon):
    out = []
    for tok in tokens:
        if tok in lexicon or len(tok) < 4:
            out.append(tok)
            continue
        best, bestd = tok, 3
        for cand in lexicon:
            if abs(len(cand) - len(tok)) > 2:
                continue
            d = levenshtein(tok, cand)
            if d < bestd or (d == bestd and cand < best):
                best, bestd = cand, d
                if d == 1 and bestd == 1:
                    pass
        limit = 1 if len(tok) <= 5 else 2
        out.append(best if bestd <= limit else tok)
    return out


def fill(template, rng):
    return (template.replace("{enemy}", rng.choice(ENEMY_SLOTS))
                    .replace("{actor}", rng.choice(PARTY))
                    .replace("{food}", rng.choice(FOODS))
                    .replace("{item}", rng.choice(ITEMS)))


def typo(text, rng):
    toks = text.split(" ")
    idx = [i for i, t in enumerate(toks) if len(t) >= 4]
    if not idx:
        return text
    i = rng.choice(idx)
    t = toks[i]
    op = rng.randrange(3)
    if op == 0 and len(t) > 3:
        j = rng.randrange(len(t))
        t = t[:j] + t[j + 1:]
    elif op == 1 and len(t) > 2:
        j = rng.randrange(len(t) - 1)
        t = t[:j] + t[j + 1] + t[j] + t[j + 2:]
    else:
        j = rng.randrange(len(t))
        t = t[:j] + t[j] + t[j:]
    toks[i] = t
    return " ".join(toks)


def load_act_files():
    files = []
    if GAME_ACT_DIR.is_dir():
        files = sorted(p for p in GAME_ACT_DIR.glob("*.json") if not p.name.startswith("_"))
    source = "real"
    if not files:
        files = sorted(p for p in SAMPLE_DIR.glob("*.json") if not p.name.startswith("_"))
        source = "sample"
    acts = []
    for p in files:
        try:
            acts.append(json.loads(p.read_text(encoding="utf-8")))
        except Exception as exc:
            print(f"WARN cannot read {p}: {exc}")
    return acts, source


def build_corpus(act_docs):
    examples = []  # (text, intent)
    for intent, templates in TEMPLATES.items():
        for t in templates:
            for k in range(4):
                rng = random.Random(SEED + zlib.crc32(f"{intent}|{t}|{k}".encode()))
                txt = fill(t, rng)
                examples.append((txt, intent))
                if k == 0:
                    examples.append((typo(txt, rng), intent))
    for doc in act_docs:
        # Act ids are per-enemy labels, not classifier classes. An act contributes training text only
        # through the generic intent its own keywords point at; the GML runtime matches acts by overlap.
        nlu0 = doc.get("nlu", {})
        for act in doc.get("acts", []):
            hay = " ".join(norm_tokens(str(act.get("player_text", "")) + " " + str(act.get("label", ""))))
            for intent, kws in nlu0.get("intents", {}).items():
                if intent in TEMPLATES and any(" ".join(norm_tokens(kw)) in hay for kw in kws):
                    examples.append((str(act.get("player_text", "")), intent))
                    break
        nlu = doc.get("nlu", {})
        for intent, kws in nlu.get("intents", {}).items():
            for kw in kws:
                examples.append((kw, intent))
                examples.append(("please " + kw, intent))
                examples.append((kw + " please", intent))
    return examples


def build_lexicon(act_docs, examples):
    words = set()
    for text, _ in examples:
        words.update(t for t in norm_tokens(text) if len(t) >= 3)
    for doc in act_docs:
        words.update(norm_tokens(doc.get("name", "") + " " + doc.get("enemy_id", "")))
        for act in doc.get("acts", []):
            words.update(t for t in norm_tokens(str(act.get("player_text", "")) + " " + str(act.get("label", ""))) if len(t) >= 3)
        words.update(PARTY)
    words.update(SENTIMENT)
    words.update(ACTION_VERBS)
    return sorted(words)


def main():
    act_docs, source = load_act_files()
    print(f"act source: {source} ({len(act_docs)} files)")
    examples = build_corpus(act_docs)
    lexicon = build_lexicon(act_docs, examples)
    lexset = set(lexicon)
    # Spell-correct corpus exactly as runtime will (mostly a no-op plus typo repair).
    fixed = [(" ".join(spell_correct(norm_tokens(t), lexset)), y) for t, y in examples]
    classes = sorted(set(y for _, y in fixed))
    print(f"examples: {len(fixed)} classes: {len(classes)}")

    # Stratified held out split, seeded.
    by_class = defaultdict(list)
    for idx, (t, y) in enumerate(fixed):
        by_class[y].append(idx)
    rng = random.Random(SEED)
    test_idx = set()
    for y, idxs in by_class.items():
        rng.shuffle(idxs)
        test_idx.update(idxs[:max(1, len(idxs) // 5)])
    train = [e for i, e in enumerate(fixed) if i not in test_idx]
    test = [e for i, e in enumerate(fixed) if i in test_idx]
    print(f"train {len(train)} heldout {len(test)}")

    # Vocabulary with df >= 2, capped deterministically.
    feat_counts = [features_for(t) for t, _ in train]
    df = Counter()
    for fc in feat_counts:
        df.update(fc.keys())
    vocab = sorted([f for f, c in df.items() if c >= 2], key=lambda f: (-df[f], f))[:2200]
    vocab = sorted(vocab)
    vindex = {f: i for i, f in enumerate(vocab)}
    n = len(train)
    idf = [1.0 + math.log((n + 1) / (df[f] + 1)) for f in vocab]

    def vectorise(text):
        fc = features_for(text)
        vec = {}
        for f, c in fc.items():
            j = vindex.get(f)
            if j is not None:
                vec[j] = (1.0 + math.log(c)) * idf[j]
        norm = math.sqrt(sum(v * v for v in vec.values())) or 1.0
        return {j: v / norm for j, v in vec.items()}

    weights = bias = None
    model_name = ""
    try:
        import numpy as np  # noqa
        from scipy import sparse
        from sklearn.linear_model import LogisticRegression
        rows, cols, data = [], [], []
        for r, (t, _) in enumerate(train):
            for j, v in vectorise(t).items():
                rows.append(r); cols.append(j); data.append(v)
        X = sparse.csr_matrix((data, (rows, cols)), shape=(len(train), len(vocab)))
        y_train = [y for _, y in train]
        clf = LogisticRegression(C=4.0, max_iter=1000, solver="lbfgs")
        clf.fit(X, y_train)
        model_name = "logistic_regression"
        cls_index = {c: i for i, c in enumerate(clf.classes_)}
        weights = [[0.0] * len(vocab) for _ in clf.classes_]
        for ci in range(len(clf.classes_)):
            for j in range(len(vocab)):
                weights[ci][j] = float(clf.coef_[ci][j])
        bias = [float(v) for v in clf.intercept_]
        classes = list(clf.classes_)
        print(f"trained {model_name} (sklearn) classes={len(classes)} vocab={len(vocab)}")

        def predict(text):
            vec = vectorise(text)
            best, best_score, scores = None, -1e18, []
            for ci in range(len(classes)):
                s = bias[ci] + sum(weights[ci][j] * v for j, v in vec.items())
                scores.append(s)
                if s > best_score:
                    best, best_score = classes[ci], s
            m = max(scores)
            exps = [math.exp(s - m) for s in scores]
            conf = exps[classes.index(best)] / sum(exps)
            return best, conf
    except Exception as exc:
        print(f"WARN sklearn unavailable ({exc}); falling back to multinomial naive Bayes")
        model_name = "naive_bayes_fallback"
        alpha = 0.5
        class_sum = {c: Counter() for c in classes}
        class_tot = Counter()
        for t, y in train:
            for j, v in vectorise(t).items():
                class_sum[y][j] += v
                class_tot[y] += v
        counts = Counter(y for _, y in train)
        weights, bias = [], []
        for c in classes:
            denom = class_tot[c] + alpha * len(vocab)
            weights.append([math.log((class_sum[c].get(j, 0.0) + alpha) / denom) for j in range(len(vocab))])
            bias.append(math.log(counts[c] / len(train)))
        print(f"trained {model_name} classes={len(classes)} vocab={len(vocab)}")

        def predict(text):
            vec = vectorise(text)
            best, best_score, scores = None, -1e18, []
            for ci in range(len(classes)):
                s = bias[ci] + sum(weights[ci][j] * v for j, v in vec.items())
                scores.append(s)
                if s > best_score:
                    best, best_score = classes[ci], s
            m = max(scores)
            exps = [math.exp(s - m) for s in scores]
            return best, exps[classes.index(best)] / sum(exps)

    # Held out evaluation with confusion pairs.
    correct = 0
    confusion = Counter()
    for t, y in test:
        pred, _ = predict(" ".join(spell_correct(norm_tokens(t), lexset)))
        if pred == y:
            correct += 1
        else:
            confusion[(y, pred)] += 1
    acc = correct / max(1, len(test))
    print(f"heldout accuracy: {acc:.3f} ({correct}/{len(test)})")
    for (y, p), c in confusion.most_common(15):
        print(f"  confusion true={y} pred={p} n={c}")

    # Entities for runtime matching: party, act enemies, items file names.
    entities = [{"name": p.title(), "kind": "party", "id": p} for p in PARTY]
    for doc in act_docs:
        entities.append({"name": doc.get("name", ""), "kind": "enemy", "id": doc.get("enemy_id", "")})
    items_path = PP / "game" / "datafiles" / "items.json"
    if items_path.exists():
        try:
            items_doc = json.loads(items_path.read_text(encoding="utf-8"))
            for it in items_doc.get("items", []):
                if it.get("name"):
                    entities.append({"name": it["name"], "kind": "item", "id": it.get("id", "")})
        except Exception as exc:
            print(f"WARN items.json unreadable: {exc}")

    payload = {
        "format": 1,
        "kind": "act_nlu_weights",
        "model": model_name,
        "trained_from": source,
        "classes": classes,
        "vocab": vocab,
        "idf": [round(v, 6) for v in idf],
        "weights": [[round(v, 6) for v in row] for row in weights],
        "bias": [round(v, 6) for v in bias],
        "confidence_threshold": CONF_THRESHOLD,
        "lexicon": lexicon,
        "sentiment": SENTIMENT,
        "mercy_base": MERCY_BASE,
        "action_verbs": ACTION_VERBS,
        "entities": entities,
        "heldout_accuracy": round(acc, 4),
        "heldout_n": len(test),
    }
    for outdir in (GAME_ACT_DIR, DATA_ACT_DIR):
        outdir.mkdir(parents=True, exist_ok=True)
        out = outdir / "_nlu_weights.json"
        out.write_text(json.dumps(payload), encoding="utf-8")
        print(f"wrote {out} ({out.stat().st_size} bytes)")

    # The 100 realistic typed inputs, scored through the exported weights.
    eval_results = []
    if EVAL_INPUTS.exists():
        cases = json.loads(EVAL_INPUTS.read_text(encoding="utf-8"))
        ok = 0
        for case in cases:
            pred, conf = predict(" ".join(spell_correct(norm_tokens(case["text"]), lexset)))
            good = (pred == case["intent"])
            ok += good
            eval_results.append({**case, "predicted": pred, "confidence": round(conf, 4), "ok": good})
            print(f"{'OK ' if good else 'MISS'} expect={case['intent']} pred={pred} conf={conf:.2f} kind={case.get('kind','')} text={case['text']!r}")
        print(f"eval100 intent accuracy: {ok}/{len(cases)} = {ok / max(1, len(cases)):.3f}")
    report = {
        "model": model_name, "trained_from": source,
        "heldout_accuracy": round(acc, 4), "heldout_n": len(test),
        "confusion_top": [{"true": y, "pred": p, "n": c} for (y, p), c in confusion.most_common(20)],
        "eval100": eval_results,
    }
    REPORT.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"report: {REPORT}")


if __name__ == "__main__":
    main()
