"""python -m bhe list | play | watch | record | replay | prove | vectors | bench"""

import argparse
import sys
from pathlib import Path

from . import bots, replay
from .recipe import RecipeError, compile_pattern, load_pattern, read_file

M1 = Path(__file__).resolve().parent.parent / "patterns" / "m1.json"


def cmd_list(args):
    found = read_file(args.patterns)
    ok = 0
    for pid, raw in found.items():
        try:
            compile_pattern(raw)
            ok += 1
            print(f"ok       {pid}")
        except RecipeError as err:
            print(f"refused  {err}")
    print(f"{ok} of {len(found)} patterns can be simulated")


def cmd_record(args):
    pattern = load_pattern(args.patterns, args.pattern)
    for note in pattern.notes:
        print(f"note: {note}")
    source = {"still": lambda: bots.still, "wander": lambda: bots.wander(args.seed)}.get(
        args.inputs, lambda: bots.script(args.inputs))()
    data = replay.record(pattern, args.seed, source)
    replay.save(data, args.out)
    print(f"{args.out}: {data['result']}, last hash {data['hashes'][-1]}")


def cmd_play(args):
    from . import window
    window.play(load_pattern(args.patterns, args.pattern), args.seed, args.out)


def cmd_watch(args):
    from . import window
    data = replay.load(args.file)
    window.watch(data, replay.pattern_of(data, read_file(args.patterns)))


def cmd_replay(args):
    data = replay.load(args.file)
    pattern = replay.pattern_of(data, read_file(args.patterns))
    arena = replay.play(data, pattern, args.tick)
    if args.tick is None:
        print(f"match: all {arena.tick} tick hashes, {replay.result_of(arena)}")
    else:
        print(f"tick {arena.tick} hash {arena.state_hash()}")
        print(" ".join(map(str, arena.state_values())))


def cmd_prove(args):
    from . import prove
    if not args.check:
        stuck = prove.prove(args.game)
        if stuck:
            sys.exit(f"NO WAY THROUGH FOUND: {stuck}")
    prove.check(args.game, every_seed=args.every_seed)


def cmd_vectors(_args):
    from . import vectors
    vectors.OUT.write_text(vectors.text(), encoding="utf-8", newline="\n")
    print(vectors.OUT)


def cmd_logs(args):
    """Check what a running game wrote with PP_BHE_LOG=1."""
    files = sorted(Path(args.folder).glob("bhe_dodge_*.json"), key=lambda p: (len(p.name), p.name))
    if not files:
        sys.exit(f"no bhe_dodge_*.json in {args.folder}")
    recipes, wrong, ticks = read_file(args.patterns), 0, 0
    for path in files:
        try:
            data = replay.load(path)
            arena = replay.play(data, replay.pattern_of(data, recipes))
            ticks += arena.tick
            print(f"match     {path.name}  {data['pattern']} band {data['band']}  {arena.tick} ticks, {arena.hits} hits")
        except (ValueError, AssertionError) as err:
            wrong += 1
            print(f"MISMATCH  {path.name}  {err}")
    print(f"{len(files) - wrong} of {len(files)} dodges match, {ticks} tick hashes")
    sys.exit(1 if wrong else 0)


def cmd_bench(args):
    from .bench import main
    main(args.repeat)


def main():
    p = argparse.ArgumentParser(prog="bhe", description=__doc__)
    sub = p.add_subparsers(required=True)

    def command(name, run, text):
        c = sub.add_parser(name, help=text)
        c.set_defaults(run=run)
        return c

    c = command("list", cmd_list, "which patterns in a file this milestone can simulate")
    c.add_argument("patterns", nargs="?", default=M1)
    c = command("play", cmd_play, "play one pattern yourself in a window and save the replay")
    c.add_argument("pattern")
    c.add_argument("--patterns", default=M1)
    c.add_argument("--seed", type=int, default=1)
    c.add_argument("-o", "--out", default="out/last.json")
    c = command("watch", cmd_watch, "watch a replay in a window, every tick checked")
    c.add_argument("file")
    c.add_argument("--patterns", default=M1)
    c = command("record", cmd_record, "play one pattern and save the replay")
    c.add_argument("pattern")
    c.add_argument("--patterns", default=M1)
    c.add_argument("--seed", type=int, default=1)
    c.add_argument("--inputs", default="still", help='still, wander, or a script such as "N12 R30 DL15"')
    c.add_argument("-o", "--out", required=True)
    c = command("replay", cmd_replay, "re-run a replay and compare every tick hash")
    c.add_argument("file")
    c.add_argument("--patterns", default=M1)
    c.add_argument("--tick", type=int, help="stop after this tick and print the state the hash covers")
    c = command("prove", cmd_prove, "prove that every attack the game can play can be dodged")
    c.add_argument("--game", default=M1.parent.parent.parent, help="the game folder, which holds data/")
    c.add_argument("--check", action="store_true", help="only replay the stored proofs")
    c.add_argument("--every-seed", action="store_true", help="repeat the check of all 2**32 seeds")
    c = command("logs", cmd_logs, "check the dodges a running game recorded with PP_BHE_LOG=1")
    c.add_argument("folder", help="the game's save folder")
    c.add_argument("--patterns", default=M1.parent.parent.parent / "data" / "patterns" / "all.json")
    command("vectors", cmd_vectors, "rewrite the recorded runs the GameMaker check plays")
    c = command("bench", cmd_bench, "measure the cost of one tick")
    c.add_argument("--repeat", type=int, default=30)
    args = p.parse_args()
    try:
        args.run(args)
    except (ValueError, OSError, AssertionError) as err:
        sys.exit(f"error: {err}")


if __name__ == "__main__":
    main()
