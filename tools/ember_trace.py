"""Build knowledge/EMBER-USAGE-TRACE.md from real logs (hackathon trace: calls, tokens, USD).

Sources, all read-only, no key is read and no network is used:
  1. data/ai_cache/*.json            live entries (network true) with the API's own usage object.
     The cache is overwritten when a request repeats in record mode, so it can under-count.
  2. knowledge/ember_sweep_2026-11-25/ember_usage_ledger.jsonl   the 2026-11-25 sweep, per call.
  3. knowledge/ember_usage.jsonl     append-only exact log written by tools/meta_client.py
     (added 2026-12-01); calls that also sit in the cache are reported from this file only.
Prices: https://dev.meta.ai/docs/pricing-rate-limits (see META-SPEND.md section 1).

    python tools/ember_trace.py            # rewrites knowledge/EMBER-USAGE-TRACE.md
    python tools/ember_trace.py --json     # prints totals only
"""
import json
import os
import sys
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import meta_spend_ledger as L  # noqa: E402

CACHE = os.path.join(ROOT, "data", "ai_cache")
SWEEP = os.path.join(ROOT, "knowledge", "ember_sweep_2026-11-25", "ember_usage_ledger.jsonl")
LIVE = os.path.join(ROOT, "knowledge", "ember_usage.jsonl")
OUT = os.path.join(ROOT, "knowledge", "EMBER-USAGE-TRACE.md")
BUDGET = 10.0
STOP = 9.0


def purpose_of(entry):
    req = entry.get("request") or {}
    msgs = req.get("messages") or []
    text = ""
    for m in msgs:
        c = m.get("content")
        if isinstance(c, list):
            c = " ".join(str(p.get("text", "")) for p in c if isinstance(p, dict))
        if m.get("role") == "user":
            text = str(c or "")
    if not text:
        text = str(req.get("prompt") or "")
    text = " ".join(text.split())[:70].replace("|", "/")
    return text


def cache_rows():
    rows = []
    for name in sorted(os.listdir(CACHE)):
        if not name.endswith(".json"):
            continue
        with open(os.path.join(CACHE, name), "r", encoding="utf-8") as h:
            e = json.load(h)
        if not e.get("network"):
            continue
        u = (e.get("response") or {}).get("usage") or {}
        p = int(u.get("prompt_tokens") or 0)
        c = int((u.get("prompt_tokens_details") or {}).get("cached_tokens") or 0)
        o = int(u.get("completion_tokens") or 0)
        kind, model = e.get("kind"), e.get("model")
        if model == L.EMBER_MODEL:
            usd = L.ember_cost(p, c, o)
        else:
            imgs = 1 if kind in ("image", "edit") else 0
            seg = 1 if kind == "segment" else 0
            usd = ((p - c) * L.FRESH_IN + c * L.CACHED_IN + o * L.OUTPUT
                   + imgs * L.PER_IMAGE + seg * L.PER_SEGMENT)
        rows.append({"ts": e.get("recorded_at", ""), "kind": kind, "model": model,
                     "p": p, "c": c, "o": o, "usd": usd, "purpose": purpose_of(e),
                     "key": str(e.get("key", ""))[:12], "src": "cache"})
    return rows


def live_rows():
    rows = []
    if not os.path.exists(LIVE):
        return rows
    with open(LIVE, "r", encoding="utf-8") as h:
        for line in h:
            line = line.strip()
            if not line:
                continue
            d = json.loads(line)
            usd = d.get("usd")
            if usd is None:
                p, c, o = d["prompt_tokens"], d["cached_tokens"], d["completion_tokens"]
                usd = (p - c) * L.FRESH_IN + c * L.CACHED_IN + o * L.OUTPUT
            rows.append({"ts": d["ts"], "kind": d["kind"], "model": d["model"],
                         "p": d["prompt_tokens"], "c": d["cached_tokens"],
                         "o": d["completion_tokens"], "usd": usd,
                         "purpose": d.get("purpose") or "", "key": d.get("request", ""),
                         "src": "ember_usage.jsonl"})
    return rows


def sweep_summary():
    by = defaultdict(lambda: {"n": 0, "p": 0, "c": 0, "o": 0, "usd": 0.0})
    if not os.path.exists(SWEEP):
        return by
    with open(SWEEP, "r", encoding="utf-8") as h:
        for line in h:
            d = json.loads(line)
            s = by[d["tag"].split(":")[0]]
            s["n"] += 1
            s["p"] += d.get("prompt") or 0
            s["c"] += d.get("cached") or 0
            s["o"] += d.get("out") or 0
            s["usd"] += d.get("usd") or 0.0
    return by


def totals():
    cache = cache_rows()
    live = live_rows()
    live_keys = {r["key"] for r in live}
    cache = [r for r in cache if r["key"] not in live_keys]
    sweep = sweep_summary()
    return cache, live, sweep


SUMMARY = os.path.join(ROOT, "knowledge", "EMBER-TRACE-SUMMARY.md")
# The 10 USD rule applies to Muse Ember only, from the competition start. No log records the credit grant, the
# project's polish plan and credit notes start on 2026-11-28 (knowledge/POLISH-PLAN-2026-11-28.md,
# data/credits.json.bak-20261130-credits), so that date is used (UTC calendar date of each call).
COMP_START = "2026-11-28"


def split(cache, live, sweep):
    """Section A rows (Ember, on or after COMP_START) and section B rows (everything else, with the sweep)."""
    allrows = cache + live
    a = [r for r in allrows if r["model"] == L.EMBER_MODEL and r["ts"][:10] >= COMP_START]
    b = [r for r in allrows if r not in a]
    return a, b


def competition_ember_usd():
    """Muse Ember USD since COMP_START: the number the 10 USD cap is checked against."""
    cache, live, sweep = totals()
    a, _b = split(cache, live, sweep)
    return sum(r["usd"] for r in a)


def agg(rows):
    by = defaultdict(lambda: {"n": 0, "p": 0, "c": 0, "o": 0, "usd": 0.0})
    for r in rows:
        s = by[r["model"]]
        s["n"] += 1
        s["p"] += r["p"]
        s["c"] += r["c"]
        s["o"] += r["o"]
        s["usd"] += r["usd"]
    return by


def money(x):
    return "%.4f" % x


def table(by, w):
    w("| model | calls | prompt tokens | of which cached | completion tokens | USD at list price |")
    w("| --- | --- | --- | --- | --- | --- |")
    for model, v in sorted(by.items()):
        w("| %s | %d | %d | %d | %d | %s |" % (model, v["n"], v["p"], v["c"], v["o"], money(v["usd"])))


PRICES = ("Prices (https://dev.meta.ai/docs/pricing-rate-limits, recorded in `knowledge/META-SPEND.md` section 1): "
          "Muse Ember 0.10 USD per 1M fresh input tokens, 0.004 per 1M cached input, 0.50 per 1M output (reasoning "
          "bills as output). Other models: Spark 1.25 / 0.15 / 4.25 per 1M, Image 0.01 per image, sam-3.1 0.0025 per call.")
CAVEAT = ("Caveat: the remaining balance must be read from the Meta dashboard. The client has no balance endpoint; "
          "these numbers are logged tokens times list price. The cache is overwritten when an identical request "
          "repeats and failed calls are not logged, so the true figure can only be higher than the older entries show.")


def main(argv=None):
    argv = argv if argv is not None else sys.argv[1:]
    cache, live, sweep = totals()
    a, b = split(cache, live, sweep)
    a_usd = sum(r["usd"] for r in a)
    sweep_usd = sum(s["usd"] for s in sweep.values())
    sweep_n = sum(s["n"] for s in sweep.values())
    b_usd = sum(r["usd"] for r in b) + sweep_usd
    data = {"A_ember_since_competition_usd": a_usd, "A_calls": len(a), "A_remaining_of_10": BUDGET - a_usd,
            "A_headroom_to_9": STOP - a_usd, "B_other_and_pre_competition_usd": b_usd, "competition_start": COMP_START}
    if "--json" in argv:
        print(json.dumps(data, indent=2))
        return 0
    out = []
    w = out.append
    w("# Muse Ember usage trace (hackathon, built from real logs)")
    w("")
    w("Generated by `tools/ember_trace.py`; rerun it after any batch. No key is read; every number is the API's "
      "own `usage` object (cache entries and `knowledge/ember_usage.jsonl`), priced at list price.")
    w("")
    w("## A. Muse Ember since the competition start, against the 10 USD cap (rule relevant)")
    w("")
    w("Competition start used: **%s** (UTC calendar date). No log records the credit grant itself; the polish plan "
      "and credit notes begin on 2026-11-28, and the user set that date. Only Muse Ember calls on or after it count." % COMP_START)
    w("")
    w("| item | calls | USD |")
    w("| --- | --- | --- |")
    w("| Muse Ember since %s | %d | **%s** |" % (COMP_START, len(a), money(a_usd)))
    w("| Cap | | 10.0000 |")
    w("| **Remaining of the 10 USD** | | **%s** |" % money(BUDGET - a_usd))
    w("| Remaining before the 9.0 USD stop line | | %s |" % money(STOP - a_usd))
    w("")
    table(agg(a), w)
    w("")
    w(PRICES)
    w("")
    w(CAVEAT)
    w("")
    w("## B. For information only: other Meta spend and Ember before the competition")
    w("")
    w("Not counted against the cap.")
    w("")
    w("| item | calls | USD |")
    w("| --- | --- | --- |")
    pre = [r for r in b if r["model"] == L.EMBER_MODEL]
    oth = [r for r in b if r["model"] != L.EMBER_MODEL]
    w("| Muse Ember before %s (cache, 2026-11-26 and 27) | %d | %s |" % (COMP_START, len(pre), money(sum(r["usd"] for r in pre))))
    w("| Muse Ember 2026-11-25 sweep ledger (talk stress and dialogue sweep) | %d | %s |" % (sweep_n, money(sweep_usd)))
    w("| Other Meta models (spark, image, sam-3.1) | %d | %s |" % (len(oth), money(sum(r["usd"] for r in oth))))
    w("| **Total of section B** | %d | **%s** |" % (len(pre) + len(oth) + sweep_n, money(b_usd)))
    w("")
    table(agg(b), w)
    w("")
    w("2026-11-25 sweep ledger by batch (`knowledge/ember_sweep_2026-11-25/ember_usage_ledger.jsonl`):")
    w("")
    w("| batch tag | calls | prompt tokens | cached | completion tokens | USD |")
    w("| --- | --- | --- | --- | --- | --- |")
    for tag, s in sorted(sweep.items()):
        w("| %s | %d | %d | %d | %d | %s |" % (tag, s["n"], s["p"], s["c"], s["o"], money(s["usd"])))
    w("")
    w("## Method")
    w("")
    w("- Cache entries (`data/ai_cache`) carry the real usage object. In record mode a repeated identical request "
      "overwrites its entry, so repeats are under-counted.")
    w("- From 2026-12-01 `tools/meta_client.py` appends every live call to `knowledge/ember_usage.jsonl` (timestamp, "
      "purpose via PP_TRACE_PURPOSE, model, prompt, cached and completion tokens, USD); it is preferred over the cache.")
    w("- `polish_ember_log_*.md` hold prompts and answers, not tokens; their calls are the cache entries, not extra spend.")
    w("")
    w("## Per day, section A")
    w("")
    day = defaultdict(lambda: {"n": 0, "p": 0, "o": 0, "usd": 0.0})
    for r in a:
        k = (r["ts"][:10], r["kind"])
        day[k]["n"] += 1
        day[k]["p"] += r["p"]
        day[k]["o"] += r["o"]
        day[k]["usd"] += r["usd"]
    w("| date | kind | calls | prompt tok | completion tok | USD |")
    w("| --- | --- | --- | --- | --- | --- |")
    for k, s in sorted(day.items()):
        w("| %s | %s | %d | %d | %d | %s |" % (k[0], k[1], s["n"], s["p"], s["o"], money(s["usd"])))
    w("")
    w("## Per call, section A (Muse Ember since %s)" % COMP_START)
    w("")
    w("| timestamp UTC | kind | purpose (first 70 chars) | prompt | cached | completion | USD |")
    w("| --- | --- | --- | --- | --- | --- | --- |")
    for r in sorted(a, key=lambda r: r["ts"]):
        w("| %s | %s | %s | %d | %d | %d | %.6f |" % (r["ts"], r["kind"], r["purpose"], r["p"], r["c"], r["o"], r["usd"]))
    with open(OUT, "w", encoding="utf-8", newline="\n") as h:
        h.write("\n".join(out) + "\n")

    s = []
    sw = s.append
    sw("# Muse Ember trace summary")
    sw("")
    sw("Full per call detail: `knowledge/EMBER-USAGE-TRACE.md` (rebuilt by `python tools/ember_trace.py`); from "
       "2026-12-01 every live call is appended with its token counts to `knowledge/ember_usage.jsonl`. Prompts and "
       "answers are in `knowledge/polish_ember_log_*.md` and the call cache `data/ai_cache`.")
    sw("")
    sw("## A. Muse Ember since the competition start (cap: 10 USD)")
    sw("")
    stamps = sorted(r["ts"] for r in a if r["ts"])
    sw("Competition start used: %s, because no log records the credit grant and the polish and credit notes begin "
       "that day. Window of calls: %s to %s (UTC)." % (COMP_START, stamps[0][:10] if stamps else "-", stamps[-1][:10] if stamps else "-"))
    sw("")
    table(agg(a), sw)
    sw("")
    sw("Spent: **%s USD**. Remaining of 10.00 USD: **%s USD**." % (money(a_usd), money(BUDGET - a_usd)))
    sw("")
    sw(PRICES)
    sw("")
    sw(CAVEAT)
    sw("")
    sw("## B. For information only (not counted against the cap)")
    sw("")
    sw("Muse Ember before %s (including the 2026-11-25 sweep ledger of %d calls) and other Meta models:" % (COMP_START, sweep_n))
    sw("")
    byb = agg(b)
    byb[L.EMBER_MODEL + " (2026-11-25 sweep)"] = {"n": sweep_n, "p": sum(t["p"] for t in sweep.values()),
                                                  "c": sum(t["c"] for t in sweep.values()),
                                                  "o": sum(t["o"] for t in sweep.values()), "usd": sweep_usd}
    table(byb, sw)
    sw("")
    sw("Total section B: %s USD." % money(b_usd))
    with open(SUMMARY, "w", encoding="utf-8", newline="\n") as h:
        h.write("\n".join(s) + "\n")
    print(json.dumps(data, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
