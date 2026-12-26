"""Score helper agent rounds and predict the best waiting choice.

Formula (REBUILD section 1.11):

    score = (elapsed - lost - overheads
             + sum of minutes * passed / checks) / elapsed

One agent alone gives 1: there are no helpers to credit, and lost
and overheads are zero.

Prediction for a choice among waiting jobs:

    total work / (max(lead minutes, longest helper)
                  * max(1, cores / 16))

The lead redoes the share of a helper's work not expected to be right.
That share uses the smoothed pass rate (passed + 1) / (checks + 2),
pooled over all rounds when rounds are given. The lead minutes in the
denominator are the lead's stated minutes plus the redo minutes. The
best choice is the highest prediction, with the fewest helpers on a
tie.

    python teamwork.py
        Print scores and the best prediction from teamwork.json.
    python teamwork.py --check [PATH]
        Fail on a non-example round with score at most 1, or with
        more faults made than found. Exit 1 and print the reasons.

Round fields: elapsed, lost, overheads, helpers (each with minutes,
passed and checks), and faults_made and faults_found. Aliases made
and found, overhead, and agents for helpers are also accepted.
"""

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def _num(mapping, *names, default=0):
    for name in names:
        if name in mapping and mapping[name] is not None:
            return mapping[name]
    return default


def helpers_of(round_data):
    for name in ("helpers", "agents", "workers"):
        if round_data.get(name):
            return round_data[name]
    return []


def faults_made(round_data):
    faults = round_data.get("faults")
    if isinstance(faults, dict):
        return _num(faults, "made", "faults_made", default=0)
    return _num(round_data, "faults_made", "made", default=0)


def faults_found(round_data):
    faults = round_data.get("faults")
    if isinstance(faults, dict):
        return _num(faults, "found", "faults_found", default=0)
    return _num(round_data, "faults_found", "found", default=0)


def score(round_data, lost=None, overheads=None, helpers=None):
    """Score one round exactly as in the formula above."""
    if not isinstance(round_data, dict):
        # Positional form: score(elapsed, lost, overheads, helpers).
        round_data = {"elapsed": round_data, "lost": lost or 0,
                      "overheads": overheads or 0, "helpers": helpers or []}
    elapsed = _num(round_data, "elapsed", "minutes", default=0)
    if not elapsed:
        return 0.0
    lost_value = _num(round_data, "lost", default=0)
    overhead_value = _num(round_data, "overheads", "overhead", default=0)
    gained = 0.0
    for helper in helpers_of(round_data):
        checks = _num(helper, "checks", default=0)
        if checks:
            gained += _num(helper, "minutes", default=0) * _num(helper, "passed", default=0) / checks
    return (elapsed - lost_value - overhead_value + gained) / elapsed


score_round = score


def pooled_pass_rate(rounds):
    """(passed + 1) / (checks + 2) pooled over all given rounds."""
    passed = 0
    checks = 0
    for round_data in rounds or []:
        if isinstance(round_data, dict) and "helpers" in round_data or isinstance(round_data, dict) and "agents" in round_data:
            entries = helpers_of(round_data)
        else:
            entries = [round_data]
        for entry in entries:
            passed += _num(entry, "passed", default=0)
            checks += _num(entry, "checks", default=0)
    return (passed + 1) / (checks + 2)


def pass_rate(passed, checks):
    return (passed + 1) / (checks + 2)


def prediction(choice, cores=16, rounds=None):
    """Predicted value for one choice, as in the formula above."""
    helpers = helpers_of(choice)
    helper_minutes = [_num(h, "minutes", default=0) for h in helpers]
    total_work = None
    for name in ("total_work", "work", "total"):
        if choice.get(name) is not None:
            total_work = choice[name]
            break
    if total_work is None:
        total_work = _num(choice, "lead_minutes", "lead", default=0) + sum(helper_minutes)
    rate_source = rounds if rounds else helpers
    rate = pooled_pass_rate(rate_source)
    redo = sum(minutes * (1 - rate) for minutes in helper_minutes)
    lead_minutes = _num(choice, "lead_minutes", "lead", default=0) + redo
    longest_helper = max(helper_minutes) if helper_minutes else 0
    scale = max(1, cores / 16)
    denominator = max(lead_minutes, longest_helper) * scale
    if not denominator:
        return 0.0
    return total_work / denominator


predict = prediction


def predict_choice(choices, cores=16, rounds=None):
    """Best choice: highest prediction, fewest helpers on a tie."""
    best = None
    best_key = None
    for choice in choices or []:
        value = prediction(choice, cores=cores, rounds=rounds)
        key = (value, -len(helpers_of(choice)))
        if best_key is None or key > best_key:
            best = choice
            best_key = key
    return best


best_choice = predict_choice
choose = predict_choice


def check_rounds(rounds):
    """Failure reasons for rounds, per the --check rule."""
    reasons = []
    for pos, round_data in enumerate(rounds or [], start=1):
        if round_data.get("example"):
            continue
        name = round_data.get("id") or round_data.get("name") or f"round {pos}"
        value = score(round_data)
        if value <= 1:
            reasons.append(f"{name}: score {value:.4f} is at most 1")
        if faults_made(round_data) > faults_found(round_data):
            reasons.append(
                f"{name}: faults made {faults_made(round_data)} "
                f"exceed faults found {faults_found(round_data)}")
    return reasons


def load_rounds(path):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if isinstance(data, dict):
        return data.get("rounds", [])
    return data


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    check = "--check" in argv
    args = [a for a in argv if a != "--check"]
    path = Path(args[0]) if args else HERE / "teamwork.json"
    rounds = load_rounds(path)
    if check:
        reasons = check_rounds(rounds)
        for reason in reasons:
            print(f"refused: {reason}")
        if reasons:
            return 1
        print("ok: teamwork rounds pass")
        return 0
    for round_data in rounds:
        name = round_data.get("id") or round_data.get("name") or "round"
        suffix = " (example)" if round_data.get("example") else ""
        print(f"{name}{suffix}: score {score(round_data):.4f}")
    choices = []
    for round_data in rounds:
        if "total_work" in round_data or "work" in round_data:
            choices.append(round_data)
    if choices:
        best = predict_choice(choices, rounds=rounds)
        if best is not None:
            print(f"best prediction: {prediction(best, rounds=rounds):.4f} "
                  f"for {best.get('id') or best.get('name') or 'choice'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
