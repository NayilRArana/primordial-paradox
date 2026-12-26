"""Whole fights from the command line (REBUILD 1.12).

    python3 -m fights.run --encounter percy --skill average --policy kill --count 1000

Jobs go to node fights/harness.js, one JSON job a line in and one result a line
out, across --workers harness processes. handled: --pattern (repeatable or
comma separated), --power, --first (the first seed), --workers and --json.
"""

import argparse
import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ENGINE = Path(__file__).resolve().parent.parent
HARNESS = Path(__file__).resolve().parent / "harness.js"
RESULTS = ("won", "spared", "defeat", "interrupted", "stuck", "crashed")


def build_parser():
    parser = argparse.ArgumentParser(prog="python3 -m fights.run",
                                     description="Play whole fights with human limited bots and count the endings.")
    parser.add_argument("--encounter", required=True, help="encounter id, for example percy")
    parser.add_argument("--skill", default="average", choices=("beginner", "average", "expert"))
    parser.add_argument("--policy", default="kill", choices=("kill", "spare"))
    parser.add_argument("--count", type=int, default=1, help="how many fights to play")
    parser.add_argument("--pattern", action="append", default=None,
                        help="pattern id to force; repeat or comma separate. Default: the enemy's own")
    parser.add_argument("--power", default=None, choices=("flash", "tide", "helm", "slow"),
                        help="the dodge power to give the bot. Default: none named")
    parser.add_argument("--first", type=int, default=0, help="seed of the first fight")
    parser.add_argument("--workers", type=int, default=1, help="harness processes to run")
    parser.add_argument("--json", action="store_true", help="print one JSON summary instead of lines")
    parser.add_argument("--game-js", default=None, help="game bundle path (default: out/fights/game.js, built if stale)")
    parser.add_argument("--skip-prepare", action="store_true", help="do not build the bundle first")
    return parser


def patterns_of(args):
    out = []
    for item in args.pattern or []:
        out.extend(p.strip() for p in str(item).split(",") if p.strip())
    return out or None


def jobs_for(args):
    pats = patterns_of(args)
    jobs = []
    for i in range(args.count):
        job = {"encounter": args.encounter, "seed": args.first + i, "skill": args.skill,
               "policy": args.policy, "power": args.power, "patterns": pats}
        jobs.append(job)
    return jobs


def run_worker(jobs, game_js):
    """Feed one shard of jobs to one harness process and read its results back."""
    if not jobs:
        return []
    lines = "\n".join(json.dumps(j) for j in jobs) + "\n"
    cmd = ["node", str(HARNESS), "--game", str(game_js)]
    done = subprocess.run(cmd, input=lines, capture_output=True, text=True, cwd=str(ENGINE))
    if done.returncode not in (0, 2) and not done.stdout.strip():
        raise RuntimeError(f"fights harness failed ({done.returncode}): {done.stderr[-1500:]}")
    results = []
    for line in done.stdout.splitlines():
        line = line.strip()
        if line:
            results.append(json.loads(line))
    if len(results) != len(jobs):
        raise RuntimeError(f"fights harness gave {len(results)} results for {len(jobs)} jobs: {done.stderr[-800:]}")
    return results


def run_fights(args, game_js):
    jobs = jobs_for(args)
    workers = max(1, args.workers)
    shards = [jobs[i::workers] for i in range(workers)]
    with ThreadPoolExecutor(max_workers=workers) as pool:
        parts = list(pool.map(lambda shard: run_worker(shard, game_js), shards))
    by_seed = {r["seed"]: r for part in parts for r in part}
    return [by_seed[j["seed"]] for j in jobs]


def summarize(args, results):
    counts = {name: 0 for name in RESULTS}
    hits = {}
    total_ticks = 0
    for r in results:
        counts[r.get("result", "crashed")] = counts.get(r.get("result", "crashed"), 0) + 1
        for pid, n in (r.get("hits") or {}).items():
            hits[pid] = hits.get(pid, 0) + int(n)
        total_ticks += int(r.get("ticks") or 0)
    played = len(results)
    return {
        "encounter": args.encounter, "skill": args.skill, "policy": args.policy,
        "power": args.power, "patterns": patterns_of(args), "count": played,
        "first": args.first, "workers": max(1, args.workers),
        "results": counts, "hits": hits,
        "total_ticks": total_ticks,
        "fights": results,
    }


def main(argv=None):
    args = build_parser().parse_args(argv)
    if args.count < 0:
        print("fights.run: --count cannot be negative", file=sys.stderr)
        return 2
    if args.game_js:
        game_js = Path(args.game_js)
    elif args.skip_prepare:
        from fights import prepare
        game_js = prepare.GAME_JS
    else:
        from fights import prepare
        game_js = prepare.ensure_game_js()
    if not Path(game_js).exists():
        print(f"fights.run: game bundle missing at {game_js}; run python3 -m fights.prepare", file=sys.stderr)
        return 2
    try:
        results = run_fights(args, game_js)
    except Exception as err:
        print(f"fights.run: {err}", file=sys.stderr)
        return 2
    summary = summarize(args, results)
    if args.json:
        print(json.dumps(summary))
    else:
        for r in results:
            hits = ",".join(f"{p}:{n}" for p, n in sorted((r.get("hits") or {}).items())) or "-"
            line = (f"seed {r.get('seed')} {r.get('result')} ticks {r.get('ticks')} "
                    f"turns {r.get('turns')} hits {hits}")
            if r.get("error"):
                line += f" error {r['error']}"
            print(line)
        c = summary["results"]
        played = summary["count"] or 1
        print(f"{summary['count']} fights: won {c.get('won', 0)} ({c.get('won', 0) / played:.1%}), "
              f"spared {c.get('spared', 0)}, defeat {c.get('defeat', 0)}, "
              f"interrupted {c.get('interrupted', 0)}, stuck {c.get('stuck', 0)}, crashed {c.get('crashed', 0)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
