"""The command line: python -m engines.art all DRAWING.png --out DIR.

Stages: lines, concept, sprites, animation, video. Also verify DIR, and
examples to redraw the three example drawings. Tier 0 only, no network.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import animation, common, concept, lines, sprites, video

STAGES = [
    ("lines", lines, None),
    ("concept", concept, "lines.png"),
    ("sprites", sprites, "concept.json"),
    ("animation", animation, "sprite.json"),
    ("video", video, "sheet.json"),
]
STAGE_BY_NAME = {name: (module, previous) for name, module, previous in STAGES}
STAGE_FILES = {
    "lines": ["lines.png", "lines.json"],
    "concept": ["colored.png", "parts.png", "concept.png", "concept.json"],
    "sprites": ["sprite.png", "sprite_parts.png", "sprite_sheet.png", "sprite.json"],
    "animation": ["sheet.png", "sheet.json"],
    "video": ["video.gif", "video.json"],
}
MAIN_FILE = {"concept": "lines.png", "sprites": "concept.json",
             "animation": "sprite.json", "video": "sheet.json"}


class CliError(Exception):
    pass


def _command_for(name, input_arg, out_arg, seed, size):
    command = ["python", "-m", "engines.art", name, "--in", input_arg]
    command += ["--out", out_arg, "--seed", str(seed), "--size", str(size), "--tier", "0"]
    return command


def _record(name, input_arg, out_arg, result, seed, size, tier):
    outputs = {}
    for _key, path in result["outputs"].items():
        outputs[Path(path).name] = common.sha256_file(path)
    inputs = {}
    for path in result["inputs"]:
        if Path(path).exists():
            inputs[str(path)] = common.sha256_file(path)
    return {
        "name": name,
        "command": _command_for(name, input_arg, out_arg, seed, size),
        "seed": int(seed),
        "tier": int(tier),
        "choices": result.get("choices", []),
        "warnings": result.get("warnings", []),
        "inputs": inputs,
        "outputs": outputs,
    }


def update_manifest(out_dir, record, seed, tier, size):
    out_dir = Path(out_dir)
    manifest_path = out_dir / "manifest.json"
    manifest = {"seed": int(seed), "tier": int(tier), "size": int(size)}
    if manifest_path.exists():
        try:
            old = common.read_json(manifest_path)
            if isinstance(old, dict) and isinstance(old.get("stages"), dict):
                manifest = old
        except Exception:
            pass
    manifest["seed"] = int(seed)
    manifest["tier"] = int(tier)
    manifest["size"] = int(size)
    manifest.setdefault("stages", {})[record["name"]] = record
    outputs = {}
    inputs = {}
    for name in [s[0] for s in STAGES]:
        if name in manifest["stages"]:
            outputs.update(manifest["stages"][name]["outputs"])
            inputs.update(manifest["stages"][name]["inputs"])
    manifest["outputs"] = outputs
    manifest["inputs"] = inputs
    common.write_json(manifest_path, manifest)
    return manifest_path


def check_not_overwriting(input_path, out_dir, stages=None):
    """A run never writes over its own input.

    stages: the stage names this run will write; None means every stage.
    """
    source = Path(input_path).resolve()
    out = Path(out_dir)
    planned = set()
    names = STAGE_FILES if stages is None else {n: STAGE_FILES[n] for n in stages}
    for files in names.values():
        for name in files:
            planned.add((out / name).resolve())
    planned.add((out / "manifest.json").resolve())
    planned.add((out / "answers.json").resolve())
    if source in planned:
        raise CliError("%s would be written by this run; choose another name or output folder" % input_path)


def run_stage(name, input_arg, out_arg, seed=0, size=48):
    module, _previous = STAGE_BY_NAME[name]
    check_not_overwriting(input_arg, out_arg, stages=[name])
    result = module.run(input_arg, out_arg, seed=seed, size=size)
    record = _record(name, input_arg, out_arg, result, seed, size, 0)
    manifest = update_manifest(out_arg, record, seed, 0, size)
    answers = Path(out_arg) / "answers.json"
    if not answers.exists():
        common.write_json(answers, {})
    return record, manifest


def run_all(input_png, out_arg, seed=0, size=48):
    if not Path(input_png).exists():
        raise CliError("input not found: %s" % input_png)
    check_not_overwriting(input_png, out_arg)
    out = Path(out_arg)
    out.mkdir(parents=True, exist_ok=True)
    manifest_path = out / "manifest.json"
    if manifest_path.exists():
        # a fresh all run replaces the old manifest
        try:
            manifest_path.unlink()
        except OSError:
            pass
    records = []
    input_arg = str(input_png)
    for index, (name, module, previous) in enumerate(STAGES):
        if index > 0:
            input_arg = str(out / previous)
        res = module.run(input_arg, out, seed=seed, size=size)
        record = _record(name, input_arg, out_arg, res, seed, size, 0)
        update_manifest(out, record, seed, 0, size)
        records.append(record)
    common.write_json(out / "answers.json", {})
    return records


def _check_dir(dir_arg, include_stages=False):
    out = Path(dir_arg)
    manifest_path = out / "manifest.json"
    if not manifest_path.exists():
        raise CliError("no manifest.json in %s" % out)
    manifest = common.read_json(manifest_path)
    targets = dict(manifest.get("outputs", {}))
    if include_stages:
        for record in manifest.get("stages", {}).values():
            if isinstance(record, dict):
                for name, digest in record.get("outputs", {}).items():
                    targets.setdefault(name, digest)
    bad = 0
    checked = 0
    for name, digest in sorted(targets.items()):
        path = out / name
        checked += 1
        if not path.exists():
            print("MISSING %s" % name)
            bad += 1
            continue
        actual = common.sha256_file(path)
        if actual != digest:
            print("MISMATCH %s" % name)
            bad += 1
    if checked == 0 and bad == 0:
        print("no outputs recorded")
        return 1
    if bad:
        print("%d of %d outputs do not match" % (bad, checked))
        return 1
    return 0


def verify(dir_arg):
    code = _check_dir(dir_arg, include_stages=False)
    if code == 0:
        print("every output matches its hash")
    return code


def stages_check(dir_arg):
    """python -m engines.art stages check DIR.

    Checks every stage's recorded output against the SHA-256 in manifest.json.
    """
    code = _check_dir(dir_arg, include_stages=True)
    if code == 0:
        print("every file matches the manifest")
        print("every output matches its hash")
    return code


def build_parser():
    parser = argparse.ArgumentParser(
        prog="python -m engines.art",
        description="The art engine: line drawing in; concept, sprites, animation and video out.")
    sub = parser.add_subparsers(dest="command")

    def add_common(p):
        p.add_argument("--out", required=True, help="output folder")
        p.add_argument("--seed", type=int, default=0)
        p.add_argument("--size", type=int, default=48, help="sprite size, 16 to 128 in steps of 8")
        p.add_argument("--tier", type=int, default=0, help="tier 0 only in this rebuild")
        p.add_argument("--answers", default=None, help="answers file (tier 0 asks nothing)")

    p = sub.add_parser("all", help="run all five stages from one drawing")
    p.add_argument("input", help="drawing PNG")
    add_common(p)
    for name in ("lines", "concept", "sprites", "animation", "video"):
        p = sub.add_parser(name, help="run the %s stage alone" % name)
        p.add_argument("--in", dest="in_file", default=None, help="input file for this stage")
        if name == "lines":
            p.add_argument("input_pos", nargs="?", default=None,
                           help="drawing PNG (same as --in for lines)")
        add_common(p)
    p = sub.add_parser("verify", help="check every output in a manifest by hash")
    p.add_argument("dir")
    p = sub.add_parser("stages", help="check every stage's files against manifest.json")
    p.add_argument("action", choices=["check"])
    p.add_argument("dir")
    p = sub.add_parser("check", help="same as stages check DIR")
    p.add_argument("dir")
    p = sub.add_parser("examples", help="draw the three example drawings")
    p.add_argument("--out", default=str(Path(__file__).resolve().parent / "examples"))
    return parser


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    if not getattr(args, "command", None):
        parser.print_help()
        return 1
    try:
        if args.command == "verify":
            return verify(args.dir)
        if args.command == "stages":
            return stages_check(args.dir)
        if args.command == "check":
            return stages_check(args.dir)
        if args.command == "examples":
            from .examples import draw_examples
            for name, path in draw_examples.draw_all(args.out).items():
                print(name, path)
            return 0
        if args.tier != 0:
            print("tier %d needs a model and a key; this rebuild ships tier 0 only" % args.tier,
                  file=sys.stderr)
            return 2
        if args.answers is not None:
            answers_path = Path(args.answers)
            if not answers_path.is_file():
                print("error: --answers file not found: %s" % args.answers, file=sys.stderr)
                return 1
            try:
                answers = json.loads(answers_path.read_text(encoding="utf-8"))
            except Exception as exc:
                print("error: --answers is not JSON: %s" % exc, file=sys.stderr)
                return 1
            if not isinstance(answers, dict):
                print("error: --answers must be a JSON object", file=sys.stderr)
                return 1
            print("error: --answers is for tiers 1 to 3; tier 0 asks no model",
                  file=sys.stderr)
            return 1
        try:
            size = common.parse_size(args.size)
        except ValueError as exc:
            print("error: %s" % exc, file=sys.stderr)
            return 2
        if args.command == "all":
            records = run_all(args.input, args.out, seed=args.seed, size=size)
            for record in records:
                print("%s ok, %d outputs" % (record["name"], len(record["outputs"])))
            print("manifest", Path(args.out) / "manifest.json")
            return 0
        input_arg = args.in_file if args.in_file is not None else getattr(args, "input_pos", None)
        if not input_arg:
            print("error: %s needs --in FILE (or your drawing for lines)" % args.command,
                  file=sys.stderr)
            return 1
        record, _manifest = run_stage(args.command, input_arg, args.out, seed=args.seed, size=size)
        print("%s ok, %d outputs" % (record["name"], len(record["outputs"])))
        return 0
    except (CliError, lines.LinesError, concept.ConceptError, sprites.SpritesError,
            animation.AnimationError, video.VideoError) as exc:
        print("error: %s" % exc, file=sys.stderr)
        return 1
    except FileNotFoundError as exc:
        print("error: %s" % exc, file=sys.stderr)
        return 1
