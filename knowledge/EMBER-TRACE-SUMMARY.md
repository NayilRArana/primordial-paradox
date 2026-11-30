# Muse Ember trace summary

Full per call detail: `knowledge/EMBER-USAGE-TRACE.md` (rebuilt by `python tools/ember_trace.py`); from 2026-12-01 every live call is appended with its token counts to `knowledge/ember_usage.jsonl`. Prompts and answers are in `knowledge/polish_ember_log_*.md` and the call cache `data/ai_cache`.

## A. Muse Ember since the competition start (cap: 10 USD)

Competition start used: 2026-11-28, because no log records the credit grant and the polish and credit notes begin that day. Window of calls: 2026-11-28 to 2026-11-30 (UTC).

| model | calls | prompt tokens | of which cached | completion tokens | USD at list price |
| --- | --- | --- | --- | --- | --- |
| muse-ember-1.0 | 2777 | 1192899 | 74892 | 2214969 | 1.2196 |

Spent: **1.2196 USD**. Remaining of 10.00 USD: **8.7804 USD**.

Prices (https://dev.meta.ai/docs/pricing-rate-limits, recorded in `knowledge/META-SPEND.md` section 1): Muse Ember 0.10 USD per 1M fresh input tokens, 0.004 per 1M cached input, 0.50 per 1M output (reasoning bills as output). Other models: Spark 1.25 / 0.15 / 4.25 per 1M, Image 0.01 per image, sam-3.1 0.0025 per call.

Caveat: the remaining balance must be read from the Meta dashboard. The client has no balance endpoint; these numbers are logged tokens times list price. The cache is overwritten when an identical request repeats and failed calls are not logged, so the true figure can only be higher than the older entries show.

## B. For information only (not counted against the cap)

Muse Ember before 2026-11-28 (including the 2026-11-25 sweep ledger of 3879 calls) and other Meta models:

| model | calls | prompt tokens | of which cached | completion tokens | USD at list price |
| --- | --- | --- | --- | --- | --- |
| muse-ember-1.0 | 182 | 176842 | 38182 | 68064 | 0.0481 |
| muse-ember-1.0 (2026-11-25 sweep) | 3879 | 3848215 | 3266740 | 930867 | 0.5366 |
| muse-image-1.0 | 41 | 0 | 0 | 0 | 0.3100 |
| muse-spark-1.3 | 286 | 365081 | 103230 | 777447 | 3.6469 |
| muse-voice-transcribe-1.0 | 2 | 208 | 0 | 12 | 0.0003 |
| sam-3.1 | 10 | 0 | 0 | 0 | 0.0100 |

Total section B: 4.5520 USD.
