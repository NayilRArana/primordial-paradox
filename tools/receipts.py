#!/usr/bin/env python3
"""receipts.py: every Meta number in a take's record, labelled and receipted.

Why this file exists
    Card t_7450df91 (RECEIPTS-LABELS). The submission's Technical depth and Demo trust rest on one
    promise: no mystery numbers (Quetzal's practice, relayed by Xava in #build-for-your-world on
    2026-10-26) and "a verifier that fails the build if any quote or number can't be found"
    (Operacija Dvina, relayed by Mario Vilnius the same day). A visitor, a judge and the judge panel
    all read `output/..._verify.json` beside a capture, so that is the file where a Meta number has
    to say where it came from. This module is the one place that decides which of the three labels a
    Meta number carries, and the one place that writes the receipt for it.

The three labels, and nothing else
    measured  the value is read out of a committed file, or counted from that file's own rows, and
              the receipt names the file, the locator inside it and the file's sha256. Anyone can
              re-read the same bytes and get the same number.
    computed  the value is arithmetic over numbers measured in this same ledger, and the receipt
              carries the formula as well as the source, so the sum can be checked by hand.
    inferred  no file records the value. It is read off a plan or a shot table, which is a reading
              and not a measurement, and the receipt says so in words.

    A number that is none of the three is not a number this project may print. tools\\check_receipts.py
    is the verifier: it re-reads every receipt in a verify file against the ledger, re-hashes each
    source, and exits 1 on the first number that cannot be found.

What is written, and where
    data\\receipts\\meta_receipts.jsonl   append only, one JSON object per line, one line per distinct
                                        (name, label, value, source, sha256). A second run over the
                                        same inputs appends nothing, so the file is a ledger and not
                                        a log of how often someone ran the tool.

Usage
    python tools\\receipts.py                     print the labelled numbers and the ledger state
    python tools\\receipts.py --write PATH        log the receipts, then add the `meta_numbers` block
                                                 to an existing verify file at PATH
    python tools\\receipts.py --ledger PATH       read and append to another ledger
    python tools\\receipts.py --json              print the labelled numbers as JSON

Exit codes
    0  the numbers were read (and logged, and written when asked)
    1  a source is missing or unreadable, so a receipt would have been invented
    2  bad argument
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LEDGER_PATH = os.path.join(ROOT, "data", "receipts", "meta_receipts.jsonl")
BAKE_PATH = os.path.join(ROOT, "data", "meta_bake.json")
SCRIPT_PATH = os.path.join(ROOT, "knowledge", "DEMO-SCRIPT.md")
BRIDGE_DIR = os.path.join(ROOT, "data", "ai_cache", "bridge")
JUDGE_PATH = os.path.join(ROOT, "data", "talk", "sailor_judge.json")
# Card t_770c838e: the TALK fight the S6 shot is cut from, and the log the game wrote while that take ran. The number of
# turns a capture showed was the one Meta number with no file behind it; the game now writes one line per reply board
# (`PP: talk shown`, pp_talk_turn_shown), and this log is where that line lands.
CAPTURE_LOG_PATH = os.path.join(ROOT, "build", "first_fight_talk_game.log")
TALK_SHOWN_PREFIX = "PP: talk shown"
TALK_PICK_PREFIX = "PP: talk pick"

LABELS = ("measured", "computed", "inferred")

# The bake file's path inside the repository. A receipt's id is a hash of this string, so the three
# counts keep one id whichever tool reads them: tools/bake_meta.py writes it into the bake header,
# tools/receipts.py logs it, and tools/demo_overlay.py prints it on the S5 plate.
BAKE_SOURCE = "data/meta_bake.json"


class ReceiptError(Exception):
    """A number that could not be labelled from a real source, so nothing was written for it."""


def _sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def sha256_file(path):
    """The sha256 of a file's bytes, or None when it cannot be read."""
    try:
        with open(path, "rb") as handle:
            return _sha256_bytes(handle.read())
    except OSError:
        return None


def sha256_tree(directory):
    """The sha256 of a directory's own manifest: one line per file, sorted, path then hash.

    A directory is not a file, so its receipt hashes a manifest of its contents instead. The manifest is
    built from sorted relative paths and each file's own sha256, so adding, removing or editing any one
    file changes the number and the receipt stops matching.
    """
    if not os.path.isdir(directory):
        return None
    rows = []
    for base, _dirs, names in os.walk(directory):
        for name in names:
            path = os.path.join(base, name)
            digest = sha256_file(path)
            if digest is None:
                return None
            rows.append("%s\t%s" % (os.path.relpath(path, directory).replace("\\", "/"), digest))
    if not rows:
        return None
    return _sha256_bytes(("\n".join(sorted(rows)) + "\n").encode("utf-8"))


def _rel(path):
    """A path relative to the repository, or the path itself when it lives on another drive.

    Card t_b9173f05: this host keeps the tree on D: and pytest's temporary directories on C:, and
    os.path.relpath raises ValueError across drives instead of returning something odd. That made three
    tests/test_receipts.py rows fail in the commit gate, where the suite is measured in a copy of the tree
    under D:\\Temp and the temp files are on C:. The value is only ever printed or written into a receipt's
    `source`, so the absolute path is the honest answer on another drive and not a failure.
    """
    try:
        return os.path.relpath(path, ROOT).replace("\\", "/")
    except ValueError:
        return str(path).replace("\\", "/")


def _read_json(path):
    try:
        with open(path, "r", encoding="utf-8") as handle:
            return json.load(handle)
    except (OSError, ValueError) as exc:
        raise ReceiptError("cannot read %s as JSON: %s" % (_rel(path), exc))


def _receipt_id(name, label, value, source, locator):
    """A stable id: the same number from the same place keeps the same receipt forever."""
    seed = "%s|%s|%s|%s|%s" % (name, label, value, source, locator)
    return "rcpt-" + _sha256_bytes(seed.encode("utf-8"))[:16]


def _number(name, value, label, source, locator, why, formula=None, sha=None):
    if label not in LABELS:
        raise ReceiptError("%s is labelled %r, and the three labels are %s"
                           % (name, label, ", ".join(LABELS)))
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ReceiptError("%s carries %r, and a Meta number is a number" % (name, value))
    if not sha:
        raise ReceiptError("%s has no sha256 for %s, so its receipt would be an assertion" % (name, source))
    row = {"name": name, "value": value, "label": label, "source": source,
           "locator": locator, "why": why, "sha256": sha,
           "receipt": _receipt_id(name, label, value, source, locator)}
    if formula:
        row["formula"] = formula
    return row


def _from_entry(entry, sha, formula=None):
    """One labelled number from a count_entries() record, so the ledger and the bake file cannot drift."""
    return _number(entry["name"], entry["value"], entry["label"], entry["source"], entry["locator"],
                   entry["why"], formula=formula, sha=sha)


def _bake_block(bake, key):
    block = bake.get("bake") or {}
    if key not in block:
        raise ReceiptError("data/meta_bake.json has no bake.%s, so no receipt can be written for it" % key)
    return block[key]


def count_entries(calls, live, source=BAKE_SOURCE):
    """The three counts the S5 plate prints, in the one place all three readers can agree on them.

    Card t_a4c5dd4f (judge panel 2026-11-17, fix 4): a judge reads the counts on screen, in README and
    in the take's verify file during the Morgan shot, so the three readings have to be one record and
    not three retypings. `tools/bake_meta.py` writes this block into the bake header, this module logs
    the same three entries as ledger receipts, and `tools/demo_overlay.py` prints them with the ids
    below. Each entry carries its own label: the call count and the live row count are read straight
    out of the bake file and are measured, the share is arithmetic over those two and is computed.
    """
    try:
        calls, live = int(calls), int(live)
    except (TypeError, ValueError):
        raise ReceiptError("a count is %r, and a Meta number is a number" % (calls,))
    if calls < 0:
        raise ReceiptError("the bake says %d calls attempted, and a call count is not negative" % calls)
    # A bake that attempted no calls (an --offline run) still gets a header and a counts block; the
    # share of no calls is recorded as 0.0 the same way tools/receipts.py always has, and the S5 plate
    # refuses to draw a share from a bake with no calls at all (tools/demo_overlay.py).
    share = round(100.0 * float(live) / float(calls), 1) if calls else 0.0
    entries = {}
    for short, name, value, label, locator, why in (
        ("model_calls", "meta.model_calls", calls, "measured", "bake.calls_attempted",
         "read straight out of the bake's own header, which tools/bake_meta.py writes"),
        ("live_rows", "meta.live_rows", live, "measured", "bake.live",
         "the rows the bake records as answered from the recorded cache"),
        ("live_share_pct", "meta.live_share_pct", share, "computed", "bake.live / bake.calls_attempted",
         "the share of the build's Meta answers that came back from a recorded call, as a percentage"),
    ):
        entries[short] = {"name": name, "value": value, "label": label, "source": source,
                          "locator": locator, "why": why,
                          "receipt": _receipt_id(name, label, value, source, locator)}
    return entries


def meta_numbers(ledger_path=LEDGER_PATH, bake_path=BAKE_PATH, script_path=SCRIPT_PATH,
                 bridge_dir=BRIDGE_DIR, capture_log=CAPTURE_LOG_PATH):
    """Every Meta number this build can vouch for, each with a label and one logged receipt.

    The first seven describe the shipped build's Meta work and are answered from data/meta_bake.json and
    the bridge's own receipt files. The last two describe the demo's TALK turns: the count a finished capture
    showed, measured off that capture's own game log (card t_770c838e), and the count the shot table plans,
    which is inferred because a plan is not a video.
    """
    bake = _read_json(bake_path)
    bake_sha = sha256_file(bake_path)
    if not bake_sha:
        raise ReceiptError("cannot hash data/meta_bake.json, so no receipt can be written")
    bake_src = _rel(bake_path)

    calls = _bake_block(bake, "calls_attempted")
    rows = _bake_block(bake, "rows")
    live = _bake_block(bake, "live")
    fallback_stated = _bake_block(bake, "fallback")
    system_chars = _bake_block(bake, "system_chars")
    fallback_sum = int(calls) - int(live)
    if fallback_sum != int(fallback_stated):
        raise ReceiptError("data/meta_bake.json says %d fallback rows, and calls_attempted minus live is %d"
                           % (int(fallback_stated), fallback_sum))

    entries = count_entries(calls, live, source=bake_src)

    numbers = [
        _from_entry(entries["model_calls"], bake_sha),
        _number("meta.rows", int(rows), "measured", bake_src, "bake.rows",
                "the count of answer rows the bake file carries", sha=bake_sha),
        _from_entry(entries["live_rows"], bake_sha),
        _number("meta.fallback_rows", fallback_sum, "computed", bake_src,
                "bake.calls_attempted - bake.live, cross-checked against bake.fallback",
                "the calls that returned no live answer, so the hand written fallback stood in",
                formula="bake.calls_attempted - bake.live", sha=bake_sha),
        _number("meta.system_chars", int(system_chars), "measured", bake_src, "bake.system_chars",
                "the length of the system prompt the bake sent, counted by the baker", sha=bake_sha),
        _from_entry(entries["live_share_pct"], bake_sha, formula="bake.live / bake.calls_attempted * 100"),
    ]

    bridge_sha = sha256_tree(bridge_dir)
    if not bridge_sha:
        raise ReceiptError("no readable receipt file under data/ai_cache/bridge, so the call count has no source")
    bridge_files = 0
    for _base, _dirs, names in os.walk(bridge_dir):
        bridge_files += len(names)
    numbers.append(
        _number("meta.bridge_receipts", bridge_files, "measured", _rel(bridge_dir) + "/",
                "one file per logged bridge call, counted, and the manifest hashed",
                "how many model calls the local bridge kept a receipt for, which is what a receipt is",
                sha=bridge_sha))

    script_sha = sha256_file(script_path)
    if not script_sha:
        raise ReceiptError("cannot read knowledge/DEMO-SCRIPT.md, so the turn count has no source")

    # Card t_770c838e: the measured half. The log is the take's own output, so the count is what the recording showed.
    log_sha = sha256_file(capture_log)
    if not log_sha:
        raise ReceiptError("cannot read %s, the recorded TALK take's own log, so no turn count can be measured"
                           % _rel(capture_log))
    try:
        with open(capture_log, "r", encoding="utf-8", errors="replace") as handle:
            capture_lines = handle.read().splitlines()
    except OSError as exc:
        raise ReceiptError("cannot read %s: %s" % (_rel(capture_log), exc))
    shown = [line.strip() for line in capture_lines if line.strip().startswith(TALK_SHOWN_PREFIX)]
    picked = [line.strip() for line in capture_lines if line.strip().startswith(TALK_PICK_PREFIX)]
    turns = shown or picked
    needle = TALK_SHOWN_PREFIX if shown else TALK_PICK_PREFIX
    numbers.append(
        _number("meta.talk_turns_onscreen", len(turns), "measured", _rel(capture_log),
                "the %d %s lines the recorded take wrote" % (len(turns), needle),
                "one line per reply board the captured TALK fight handed to the screen, counted in the recording's "
                "own log: the live box and the authored picks both write it, so a turn spoken into the box is counted "
                "and not missed. A recording older than that line is counted by its %s lines, which name the turn "
                "count a reader can check, and the needle the count used is written into this locator rather than "
                "assumed" % TALK_PICK_PREFIX,
                sha=log_sha))

    # The plan, kept as its own number: the shot table says how many talk replies the S6 rows show, and a plan that
    # disagrees with the capture is information, not an error to hide by relabelling the measurement.
    planned = []
    in_s6 = False
    with open(script_path, "r", encoding="utf-8") as handle:
        for line in handle:
            stripped = line.rstrip("\n")
            if stripped.startswith("### S6"):
                in_s6 = True
                continue
            # The S6 table ends at the next heading of any level, or at the rule that closes the section.
            if in_s6 and (stripped.startswith("#") or stripped.strip() == "---"):
                break
            if not in_s6 or not stripped.startswith("| "):
                continue
            cells = [cell.strip() for cell in stripped.strip().strip("|").split("|")]
            if len(cells) < 3:
                continue
            if "reply" in cells[2].lower():
                planned.append(cells[0])
    if not planned:
        raise ReceiptError("knowledge/DEMO-SCRIPT.md section 3 has no S6 row naming a talk reply, so the plan's "
                           "turn count has no source")
    numbers.append(
        _number("meta.talk_turns_planned", len(planned), "inferred", _rel(script_path),
                "section 3, the S6 rows at %s" % ", ".join(planned),
                "the shot table's own plan for how many talk replies S6 shows. It is a plan about a video that does "
                "not exist yet and is never measured, which is why it is labelled inferred while the capture's count "
                "beside it is labelled measured",
                sha=script_sha))

    _log(numbers, ledger_path)
    return numbers


def row_numbers(row_ids, bake_path=BAKE_PATH, judge_path=JUDGE_PATH):
    """One receipt per bake row: the verdict the judge map puts on the effect that row records.

    Card t_2ef3aa6f. The S5 NES box prints a receipt id beside the verdict, so the id it prints has to
    be a receipt this ledger really holds; this function is the only thing that writes one for a row.

    The number receipted is the WILL the verdict map assigns (data/talk/sailor_judge.json "verdicts"),
    labelled computed and never measured, because the model picks an effect and the map, not the model,
    decides what the bar moves by (the map's own `verdict_source`). The locator names the row and the
    map key, so a different row is a different number and therefore a different receipt id.
    """
    bake = _read_json(bake_path)
    bake_sha = sha256_file(bake_path)
    if not bake_sha:
        raise ReceiptError("cannot hash %s, so no row receipt can be written" % _rel(bake_path))
    rows = {}
    for row in bake.get("rows") or []:
        if isinstance(row, dict) and row.get("id"):
            rows[row["id"]] = row
    judge = _read_json(judge_path)
    verdicts = judge.get("verdicts")
    if not isinstance(verdicts, dict) or not verdicts:
        raise ReceiptError("%s has no verdicts block, so no row verdict can be receipted" % _rel(judge_path))

    out = []
    for row_id in row_ids:
        if row_id not in rows:
            raise ReceiptError("%s holds no row %r, so there is no receipt to write for it"
                               % (_rel(bake_path), row_id))
        effect = rows[row_id].get("effect")
        entry = verdicts.get(effect) if isinstance(effect, str) else None
        if not isinstance(entry, dict) or "verdict" not in entry or "will_delta" not in entry:
            raise ReceiptError("row %r carries effect %r, and %s has no verdict and will_delta for it"
                               % (row_id, effect, _rel(judge_path)))
        delta = entry["will_delta"]
        if isinstance(delta, bool) or not isinstance(delta, (int, float)):
            raise ReceiptError("the verdict for effect %r carries %r, and a receipted number is a number"
                               % (effect, delta))
        out.append(_number(
            name="meta.row_verdict_will_delta",
            value=delta,
            label="computed",
            source=_rel(bake_path),
            locator="bake.rows[id=%s].effect %r through data/talk/sailor_judge.json verdicts[%r].will_delta "
                    "(verdict %r)" % (row_id, effect, effect, entry["verdict"]),
            why="the WILL bar movement the verdict map assigns to the effect this bake row records; "
                "the model picks the effect, the map decides the number",
            formula="data/talk/sailor_judge.json verdicts[rows[id=%s].effect].will_delta" % row_id,
            sha=bake_sha,
        ))
    return out


def read_ledger(ledger_path=LEDGER_PATH):
    """Every receipt row already logged, in file order, keyed by id."""
    rows = {}
    if not os.path.exists(ledger_path):
        return rows
    with open(ledger_path, "r", encoding="utf-8") as handle:
        for number, line in enumerate(handle, 1):
            line = line.strip()
            if not line:
                continue
            try:
                row = json.loads(line)
            except ValueError as exc:
                raise ReceiptError("%s line %d is not JSON: %s" % (_rel(ledger_path), number, exc))
            if not isinstance(row, dict) or not row.get("id"):
                raise ReceiptError("%s line %d carries no receipt id" % (_rel(ledger_path), number))
            rows[row["id"]] = row
    return rows


def _log(numbers, ledger_path=LEDGER_PATH):
    """Append one line per number whose receipt is new, or whose source has moved since it was logged.

    Card t_b9173f05, found while a still was being verified against the 2026-11-03 rebake. The id is a
    hash of (name, label, value, source, locator), so a rebake that keeps every value but rewrites the
    file keeps every id: the first version of this function skipped such a row, the ledger went on naming
    the sha256 of the file it no longer hash-matches, and tools\\check_receipts.py failed every verify file
    that quoted one. The docstring's own promise ("tools\\receipts.py re-issues on the next run by
    itself") is now what the code does: same id and same sha256 is skipped, same id with a new sha256 is
    appended, and read_ledger keeps the newest line for an id.
    """
    existing = read_ledger(ledger_path)
    fresh = []
    for row in numbers:
        seen = existing.get(row["receipt"])
        if seen is not None and seen.get("sha256") == row["sha256"]:
            continue
        fresh.append({"id": row["receipt"], "logged_at": _utc_now(), "name": row["name"],
                      "label": row["label"], "value": row["value"], "source": row["source"],
                      "locator": row["locator"], "sha256": row["sha256"],
                      "why": row["why"], "formula": row.get("formula")})
    if not fresh:
        return []
    os.makedirs(os.path.dirname(ledger_path), exist_ok=True)
    with open(ledger_path, "a", encoding="utf-8", newline="\n") as handle:
        for row in fresh:
            handle.write(json.dumps(row, sort_keys=True) + "\n")
    return [row["id"] for row in fresh]


def _utc_now():
    import datetime
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def write_into(verify_path, numbers=None, ledger_path=LEDGER_PATH):
    """Add the labelled numbers to an existing verify file. Returns the payload written.

    The block is replaced, never merged, so a stale number cannot survive beside a fresh one.
    """
    try:
        with open(verify_path, "r", encoding="utf-8") as handle:
            payload = json.load(handle)
    except (OSError, ValueError) as exc:
        raise ReceiptError("cannot read %s as JSON: %s" % (_rel(verify_path), exc))
    if numbers is None:
        numbers = meta_numbers(ledger_path=ledger_path)
    payload["meta_numbers"] = numbers
    with open(verify_path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(json.dumps(payload, indent=2, sort_keys=True) + "\n")
    return payload


def summary_lines(numbers, ledger_path=LEDGER_PATH):
    """One readable line per number, for a tool's own print and for tools/check_receipts.py."""
    lines = []
    for row in numbers:
        lines.append("%s = %s (%s, receipt %s) from %s %s"
                     % (row["name"], row["value"], row["label"], row["receipt"], row["source"],
                        row["locator"]))
    return lines


def main(argv=None):
    parser = argparse.ArgumentParser(description="Label every Meta number and log its receipt.")
    parser.add_argument("--write", default=None, metavar="VERIFY",
                        help="also write the meta_numbers block into this verify file")
    parser.add_argument("--ledger", default=LEDGER_PATH)
    parser.add_argument("--row", action="append", default=None, metavar="ROW_ID",
                        help="also log the verdict receipt for this bake row (the S5 NES box prints its id)")
    parser.add_argument("--json", action="store_true", help="print the numbers as JSON")
    args = parser.parse_args(argv)

    try:
        numbers = meta_numbers(ledger_path=args.ledger)
        if args.write:
            write_into(args.write, numbers=numbers, ledger_path=args.ledger)
        row_receipts = row_numbers(args.row) if args.row else []
        if row_receipts:
            _log(row_receipts, ledger_path=args.ledger)
    except ReceiptError as exc:
        print("FAIL %s" % exc)
        return 1

    if args.json:
        print(json.dumps(numbers, indent=2, sort_keys=True))
    else:
        for line in summary_lines(numbers):
            print(line)
    logged = read_ledger(args.ledger)
    if row_receipts:
        for row in row_receipts:
            print("row verdict receipt %s: %s = %s, %s"
                  % (row["receipt"], row["name"], row["value"], row["locator"]))
    labels = {}
    for row in numbers:
        labels[row["label"]] = labels.get(row["label"], 0) + 1
    print("ledger %s: %d receipt%s logged; this build labels %s"
          % (_rel(args.ledger), len(logged), "" if len(logged) == 1 else "s",
             ", ".join("%d %s" % (labels[key], key) for key in LABELS if key in labels)))
    if args.write:
        print("wrote the meta_numbers block into %s" % _rel(args.write))
    return 0


if __name__ == "__main__":
    sys.exit(main())
