"""ear_run.py: score one audio file with the first live Gemini model in the rotation.

Uses the repo's own tools: tools/ear_loop.py owns the key plumbing (process env, then the
Windows user environment, never printed) and tools/ear_critic.py owns the rubric, the
ledger rows and the review file. This script only picks the model and prints the scores.

Usage: ear_run.py FILE [--models a,b,c] [--label TEXT]
"""
import argparse
import json
import os
import sys

ROOT = r"D:\AI Agent Automations\Shared\projects\primordial-paradox"
sys.path.insert(0, os.path.join(ROOT, "tools"))
os.chdir(ROOT)
import ear_critic  # noqa: E402
import ear_loop  # noqa: E402

DEFAULT_MODELS = ["gemini-3.5-flash", "gemini-3.5-flash-lite", "gemini-3.7-flash", "gemini-3.8-flash"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("file")
    ap.add_argument("--models", default=",".join(DEFAULT_MODELS))
    ap.add_argument("--label", default="")
    args = ap.parse_args()

    source = ear_loop.ensure_key()
    print("key source:", source or "ABSENT", flush=True)
    if not source:
        print("RESULT: no key, nothing sent")
        return 2

    path = os.path.abspath(args.file)
    gate = ear_critic.RateGate()
    for model in [m.strip() for m in args.models.split(",") if m.strip()]:
        try:
            result = ear_critic.review_file(path, model=model, gate=gate, save=True)
        except Exception as exc:  # noqa: BLE001
            print("model %-22s refused: %s" % (model, ear_critic.redact(str(exc))[:220]), flush=True)
            continue
        scores = result.get("scores") or {}
        total = sum(v for v in scores.values() if isinstance(v, int))
        print(json.dumps({"file": os.path.basename(path), "label": args.label, "model": model,
                          "scores": scores, "total": total,
                          "review": result.get("review"), "calls": result.get("calls")}, indent=2))
        return 0
    print("RESULT: every model refused")
    return 3


if __name__ == "__main__":
    raise SystemExit(main())
