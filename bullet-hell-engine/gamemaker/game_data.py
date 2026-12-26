"""Put our patterns and their data rules into a checkout of the game. Called by install.py.

    python bullet-hell-engine/gamemaker/game_data.py PATH_TO_GAME           change the files
    python bullet-hell-engine/gamemaker/game_data.py PATH_TO_GAME --check   only say what would change
    python bullet-hell-engine/gamemaker/game_data.py PATH_TO_GAME --remove  take it out again

What it does, all worked out before anything is written:
  - our patterns (patterns/m1.json, m2.json, m3.json, hadrian.json, star.json and ferryman.json, in
    that order; check.json is for tests only) go at the end of data/patterns/all.json, skipping ids
    already there.
  - the fights of patterns/fights.json go into their enemy rows in data/enemies/all.json. A row must
    hold exactly its `before` list (or already hold the new list), and its attack_names comes out,
    so each pattern shows its own name. The attack_names taken out are kept in
    tools/bhe/game_data_manifest.json so --remove can put them back.
  - data/schemas/patterns.schema.json gains an engine_pattern definition (and the engine frame it
    needs) for patterns with our fields, and the patterns items accept either definition.
  - tools/check_data.py gains four edits: the engine constants, the frame fade and unseen checks,
    the pattern mode, lines, shifts, echo and actor checks, and warn and fade carried through its
    simulate() events.
  - fixed.py, recipe.py, arena.py and checks.py are copied to tools/bhe (with an __init__.py, so
    their relative imports hold), and verified before anything is written: loaded from the engine
    copies, they compile every one of our patterns and play it at three speeds.

A JSON file is written only if it can be written back byte for byte: the file is parsed, dumped in
the same style (indent, line ending, trailing newline), and refused when that is not the file as it
stands. --remove restores the patterns, the enemy rows, the schema, the check edits and takes the
tools/bhe copies away. A root without data/ skips this whole step.
"""

import copy
import importlib.util
import json
import sys
from fractions import Fraction
from pathlib import Path

ENGINE_DIR = Path(__file__).resolve().parent.parent
PATTERN_FILES = ("m1.json", "m2.json", "m3.json", "hadrian.json", "star.json", "ferryman.json")
FIGHTS_FILE = ENGINE_DIR / "patterns" / "fights.json"
COPIES = ("fixed.py", "recipe.py", "arena.py", "checks.py")
SPEEDS = (Fraction(1), Fraction(115, 100), Fraction(13, 10))

CHECK_EDITS = [
    ('ORIGIN_NAMES = {"top", "bottom", "left", "right", "centre", "corner"}\n',
     'ORIGIN_NAMES = {"top", "bottom", "left", "right", "centre", "corner"}\n'
     '# from the bullet engine: the extra pattern fields the whole-number engine plays.\n'
     'ENGINE_MODES = ("free", "guard", "lines")\n'
     'ENGINE_WEAPONS = ("trident", "boathook", "bident")\n'
     'ENGINE_SIZES = (8, 16, 32)\n'),
    ("                # A spawn must sit inside the pattern's own length.\n",
     '                # from the bullet engine: a fade alternates solid and faint stretches, and an\n'
     '                # unseen frame is drawn for seen ticks, then hidden ticks, over and over.\n'
     '                fade = frame.get("fade")\n'
     '                if fade is not None:\n'
     '                    if not isinstance(fade, dict):\n'
     '                        self.error(filename, frame_path + ".fade", "must be an object")\n'
     '                    else:\n'
     '                        solid = self.want(fade, "solid", "int", filename, frame_path + ".fade")\n'
     '                        faint = self.want(fade, "faint", "int", filename, frame_path + ".fade")\n'
     '                        if solid is not None:\n'
     '                            self.in_range(solid, 12, 240, filename, frame_path + ".fade.solid")\n'
     '                        if faint is not None:\n'
     '                            self.in_range(faint, 12, 240, filename, frame_path + ".fade.faint")\n'
     '                        if isinstance(solid, int) and isinstance(faint, int) and "from" in fade:\n'
     '                            self.in_range(fade["from"], 0, solid + faint - 1, filename, frame_path + ".fade.from")\n'
     '                unseen = frame.get("unseen")\n'
     '                if unseen is not None:\n'
     '                    if not isinstance(unseen, dict):\n'
     '                        self.error(filename, frame_path + ".unseen", "must be an object")\n'
     '                    else:\n'
     '                        seen = self.want(unseen, "seen", "int", filename, frame_path + ".unseen")\n'
     '                        hidden = self.want(unseen, "hidden", "int", filename, frame_path + ".unseen")\n'
     '                        if seen is not None:\n'
     '                            self.in_range(seen, 8, 900, filename, frame_path + ".unseen.seen")\n'
     '                        if hidden is not None:\n'
     '                            self.in_range(hidden, 0, 45, filename, frame_path + ".unseen.hidden")\n'
     "                # A spawn must sit inside the pattern's own length.\n"),
    ('            fx_rows = row.get("fx", [])\n',
     '            # from the bullet engine: mode, lines, shifts, echo and actor on a pattern.\n'
     '            mode = row.get("mode")\n'
     '            if mode is not None and mode not in ENGINE_MODES:\n'
     '                self.error(filename, path + ".mode", "must be one of %s" % (sorted(ENGINE_MODES),))\n'
     '            lines = row.get("lines")\n'
     '            if lines is not None:\n'
     '                if not isinstance(lines, list) or len(lines) != 3 or not all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in lines):\n'
     '                    self.error(filename, path + ".lines", "must be three heights")\n'
     '                else:\n'
     '                    for line_index, line_value in enumerate(lines):\n'
     '                        self.in_range(line_value, 74, 166, filename, "%s.lines[%d]" % (path, line_index))\n'
     '            shifts = row.get("shifts")\n'
     '            if shifts is not None:\n'
     '                if not isinstance(shifts, list) or not 1 <= len(shifts) <= 6:\n'
     '                    self.error(filename, path + ".shifts", "must be a list of 1 to 6 shifts")\n'
     '                else:\n'
     '                    for shift_index, shift in enumerate(shifts):\n'
     '                        shift_path = "%s.shifts[%d]" % (path, shift_index)\n'
     '                        if not isinstance(shift, dict):\n'
     '                            self.error(filename, shift_path, "must be an object")\n'
     '                            continue\n'
     '                        self.require(shift, "at", "int", filename, shift_path)\n'
     '                        shift_mode = self.require(shift, "mode", "str", filename, shift_path)\n'
     '                        if shift_mode is not None and shift_mode not in ENGINE_MODES:\n'
     '                            self.error(filename, shift_path + ".mode", "must be one of %s" % (sorted(ENGINE_MODES),))\n'
     '            echo = row.get("echo")\n'
     '            if echo is not None:\n'
     '                if not isinstance(echo, dict):\n'
     '                    self.error(filename, path + ".echo", "must be an object")\n'
     '                else:\n'
     '                    for field_name, (low, high) in {"delay": (30, 600), "every": (6, 120), "warn": (0, 90), "life": (12, 120)}.items():\n'
     '                        value = self.want(echo, field_name, "int", filename, path + ".echo")\n'
     '                        if value is not None:\n'
     '                            self.in_range(value, low, high, filename, "%s.echo.%s" % (path, field_name))\n'
     '                    if echo.get("size") not in ENGINE_SIZES:\n'
     '                        self.error(filename, path + ".echo.size", "must be one of %s" % (ENGINE_SIZES,))\n'
     '            actor = row.get("actor")\n'
     '            if actor is not None:\n'
     '                if not isinstance(actor, dict):\n'
     '                    self.error(filename, path + ".actor", "must be an object")\n'
     '                elif actor.get("weapon", "trident") not in ENGINE_WEAPONS:\n'
     '                    self.error(filename, path + ".actor.weapon", "must be one of %s" % (sorted(ENGINE_WEAPONS),))\n'
     '            fx_rows = row.get("fx", [])\n'),
    ('                "wobble_period": frame["wobble"]["period"],\n',
     '                "wobble_period": frame["wobble"]["period"],\n'
     '                "warn": frame.get("warn", 0), "fade": frame.get("fade"),   # from the bullet engine: carried through\n'),
]


class GameDataError(Exception):
    pass


def _dump(data, style):
    ending, trailing, ascii_only = style
    text = json.dumps(data, indent=2, ensure_ascii=ascii_only)
    if trailing:
        text += "\n"
    if ending == "\r\n":
        text = text.replace("\n", "\r\n")
    return text


def _json_exact(path):
    """(data, style, text) for a JSON file, or a refusal when it cannot be written back byte for byte."""
    raw = Path(path).read_bytes()
    text = raw.decode("utf-8")
    ending = "\r\n" if b"\r\n" in raw else "\n"
    data = json.loads(text)
    for ascii_only in (False, True):
        for trailing in (True, False):
            style = (ending, trailing, ascii_only)
            if _dump(data, style) == text:
                return data, style, text
    raise GameDataError(f"{path}: cannot be written back byte for byte, so nothing is changed")


def _engine_patterns():
    """Our playable patterns, raw, in file order. check.json is for tests only and stays out."""
    out, seen = [], set()
    for name in PATTERN_FILES:
        path = ENGINE_DIR / "patterns" / name
        if not path.is_file():
            continue
        data = json.loads(path.read_text(encoding="utf-8"))
        for pattern in data.get("patterns", []):
            if pattern["id"] not in seen:
                seen.add(pattern["id"])
                out.append(pattern)
    return out


def _fights():
    """{enemy id: {patterns, before, attack_names_before}} from patterns/fights.json, when it is there."""
    if not FIGHTS_FILE.is_file():
        return {}
    data = json.loads(FIGHTS_FILE.read_text(encoding="utf-8"))
    fights = data.get("fights", data) if isinstance(data, dict) else {}
    if not isinstance(fights, dict):
        raise GameDataError(f"{FIGHTS_FILE}: expected an object of fights")
    out = {}
    for enemy_id, entry in fights.items():
        if isinstance(entry, list):
            out[enemy_id] = {"patterns": list(entry), "before": None, "attack_names_before": None}
            continue
        if not isinstance(entry, dict):
            raise GameDataError(f"{FIGHTS_FILE}: fight {enemy_id}: expected a list or an object")
        new = None
        for key in ("patterns", "ids", "list", "attacks"):
            if isinstance(entry.get(key), list):
                new = list(entry[key])
                break
        if new is None:
            for key, value in entry.items():
                if key != "before" and isinstance(value, list):
                    new = list(value)
                    break
        if new is None:
            raise GameDataError(f"{FIGHTS_FILE}: fight {enemy_id}: no pattern list in it")
        out[enemy_id] = {"patterns": new, "before": entry.get("before"),
                         "attack_names_before": entry.get("attack_names_before", entry.get("before_attack_names"))}
    return out


def _lines_schema():
    return {"type": "array", "minItems": 3, "maxItems": 3,
            "items": {"type": "number", "minimum": 74, "maximum": 166}}


def _schema(data, remove=False):
    """patterns.schema.json data with, or without, the engine_pattern definition."""
    defs = data.setdefault("$defs", {})
    if remove:
        defs.pop("engine_pattern", None)
        defs.pop("engine_frame", None)
        data["properties"]["patterns"]["items"] = {"$ref": "#/$defs/pattern"}
        return data
    if "engine_pattern" in defs:
        return data
    pattern_def = defs.get("pattern")
    frame_def = defs.get("frame")
    if not isinstance(pattern_def, dict) or not isinstance(frame_def, dict):
        raise GameDataError("patterns.schema.json: no pattern or frame definition to extend")
    engine_frame = copy.deepcopy(frame_def)
    frame_props = engine_frame.setdefault("properties", {})
    frame_props["fade"] = {
        "type": "object", "required": ["solid", "faint"], "additionalProperties": False,
        "properties": {"solid": {"type": "integer", "minimum": 12, "maximum": 240},
                       "faint": {"type": "integer", "minimum": 12, "maximum": 240},
                       "from": {"type": "integer", "minimum": 0, "maximum": 479}}}
    frame_props["unseen"] = {
        "type": "object", "required": ["seen", "hidden"], "additionalProperties": False,
        "properties": {"seen": {"type": "integer", "minimum": 8},
                       "hidden": {"type": "integer", "minimum": 0, "maximum": 45}}}
    engine = copy.deepcopy(pattern_def)
    props = engine.setdefault("properties", {})
    props["mode"] = {"enum": ["free", "guard", "lines"]}
    props["lines"] = _lines_schema()
    props["shifts"] = {
        "type": "array", "minItems": 1, "maxItems": 6,
        "items": {"type": "object", "required": ["at", "mode"], "additionalProperties": False,
                  "properties": {"at": {"type": "integer", "minimum": 60, "maximum": 899},
                                 "mode": {"enum": ["free", "guard", "lines"]},
                                 "lines": _lines_schema()}}}
    props["echo"] = {
        "type": "object", "required": ["delay", "every", "size", "warn", "life"], "additionalProperties": False,
        "properties": {"delay": {"type": "integer", "minimum": 30, "maximum": 600},
                       "every": {"type": "integer", "minimum": 6, "maximum": 120},
                       "size": {"enum": [8, 16, 32]},
                       "warn": {"type": "integer", "minimum": 0, "maximum": 90},
                       "life": {"type": "integer", "minimum": 12, "maximum": 120}}}
    props["actor"] = {
        "type": "object",
        "description": "The drawn enemy: at, face, pose, poses and acts, a weapon length and a weapon name.",
        "properties": {
            "at": {"type": "object", "required": ["x", "y"],
                   "properties": {"x": {"type": "number"}, "y": {"type": "number"}}},
            "face": {}, "pose": {}, "length": {"type": "number"},
            "weapon": {"enum": ["trident", "boathook", "bident"]},
            "sprite": {"type": "string"}, "vanish": {"type": "string"},
            "poses": {}, "acts": {"type": "array", "items": {"type": "object"}},
            "foot": {}}}
    frames = props.get("frames")
    if isinstance(frames, dict):
        frames["items"] = {"$ref": "#/$defs/engine_frame"}
    defs["engine_frame"] = engine_frame
    defs["engine_pattern"] = engine
    data["properties"]["patterns"]["items"] = {
        "oneOf": [{"$ref": "#/$defs/pattern"}, {"$ref": "#/$defs/engine_pattern"}]}
    return data


def _check_edits(text, remove=False):
    for old, new in CHECK_EDITS:
        if remove:
            if old in text and new not in text:
                continue
            if text.count(new) != 1:
                raise GameDataError(f"tools/check_data.py: expected exactly one made edit, found {text.count(new)}")
            text = text.replace(new, old)
        else:
            if new in text:
                continue
            if text.count(old) != 1:
                raise GameDataError(f"tools/check_data.py: expected exactly one anchor, found {text.count(old)}:\n{old}")
            text = text.replace(old, new)
    return text


def _verify_copies():
    """Load the engine modules we are about to copy, as their own package, and play every pattern at three speeds."""
    names = ["bhe_copy", "bhe_copy.fixed", "bhe_copy.recipe", "bhe_copy.arena", "bhe_copy.checks"]
    saved = {name: sys.modules.get(name) for name in names}
    try:
        spec = importlib.util.spec_from_file_location(
            "bhe_copy", ENGINE_DIR / "bhe" / "__init__.py", submodule_search_locations=[str(ENGINE_DIR / "bhe")])
        package = importlib.util.module_from_spec(spec)
        sys.modules["bhe_copy"] = package
        spec.loader.exec_module(package)
        mods = {}
        for name in ("fixed", "recipe", "arena", "checks"):
            module_spec = importlib.util.spec_from_file_location(f"bhe_copy.{name}", ENGINE_DIR / "bhe" / f"{name}.py")
            module = importlib.util.module_from_spec(module_spec)
            sys.modules[f"bhe_copy.{name}"] = module
            module_spec.loader.exec_module(module)
            mods[name] = module
        recipe, arena = mods["recipe"], mods["arena"]
        for name in PATTERN_FILES:
            path = ENGINE_DIR / "patterns" / name
            if not path.is_file():
                continue
            for raw in recipe.read_file(path).values():
                for speed in SPEEDS:
                    played = arena.Arena(recipe.compile_pattern(raw, 0, speed), 1)
                    steps = 0
                    while not played.ended and steps < 950:
                        played.step(0)
                        steps += 1
    except GameDataError:
        raise
    except Exception as err:
        raise GameDataError(f"the tools/bhe copies do not compile and play our patterns: {err}") from err
    finally:
        for name in names:
            if saved[name] is None:
                sys.modules.pop(name, None)
            else:
                sys.modules[name] = saved[name]


def install(root, write=True, remove=False):
    """Returns what changes, as readable lines. Everything is worked out before anything is written."""
    root = Path(root)
    if not (root / "data").is_dir():
        return []
    told, writes, deletes = [], {}, []
    patterns = _engine_patterns()
    fights = _fights()
    if not remove:
        _verify_copies()

    pfile = root / "data/patterns/all.json"
    if pfile.is_file():
        data, style, text = _json_exact(pfile)
        rows = data.setdefault("patterns", [])
        if remove:
            ours = {p["id"] for p in patterns}
            kept = [row for row in rows if row.get("id") not in ours]
            if len(kept) != len(rows):
                data["patterns"] = kept
                told.append(f"remove {len(rows) - len(kept)} engine patterns from data/patterns/all.json")
        else:
            have = {row.get("id") for row in rows}
            adding = [p for p in patterns if p["id"] not in have]
            if adding:
                rows.extend(adding)
                told.append(f"add {len(adding)} engine patterns to data/patterns/all.json")
        new = _dump(data, style)
        if new != text:
            writes[pfile] = new.encode("utf-8")

    manifest = {}
    mfile = root / "tools/bhe/game_data_manifest.json"
    efile = root / "data/enemies/all.json"
    if fights and efile.is_file():
        data, style, text = _json_exact(efile)
        rows = {row.get("id"): row for row in data.get("enemies", [])}
        saved_names = {}
        if remove and mfile.is_file():
            try:
                saved_names = json.loads(mfile.read_text(encoding="utf-8"))
            except ValueError:
                saved_names = {}
        for enemy_id, entry in fights.items():
            row = rows.get(enemy_id)
            if row is None:
                raise GameDataError(f"{efile}: no enemy row {enemy_id}")
            if remove:
                changed = False
                if entry["before"] is not None and row.get("patterns") != entry["before"]:
                    row["patterns"] = list(entry["before"])
                    changed = True
                names = saved_names.get(enemy_id, entry["attack_names_before"])
                if names is not None and row.get("attack_names") != names:
                    row["attack_names"] = names
                    changed = True
                if changed:
                    told.append(f"restore enemy row {enemy_id} in data/enemies/all.json")
            else:
                before = entry["before"]
                if before is not None and row.get("patterns") != before and row.get("patterns") != entry["patterns"]:
                    raise GameDataError(
                        f"{efile}: enemy {enemy_id} patterns are {row.get('patterns')}, not its before {before}")
                changed = False
                if row.get("patterns") != entry["patterns"]:
                    row["patterns"] = list(entry["patterns"])
                    changed = True
                if "attack_names" in row:
                    manifest[enemy_id] = row.pop("attack_names")
                    changed = True
                if changed:
                    told.append(f"give enemy {enemy_id} its engine patterns in data/enemies/all.json")
        new = _dump(data, style)
        if new != text:
            writes[efile] = new.encode("utf-8")

    sfile = root / "data/schemas/patterns.schema.json"
    if sfile.is_file():
        data, style, text = _json_exact(sfile)
        if isinstance(data.get("$defs"), dict) and "pattern" in data["$defs"]:
            _schema(data, remove)
            new = _dump(data, style)
            if new != text:
                writes[sfile] = new.encode("utf-8")
                told.append(f"{'remove' if remove else 'add'} engine_pattern in data/schemas/patterns.schema.json")

    cfile = root / "tools/check_data.py"
    if cfile.is_file():
        raw = cfile.read_bytes().decode("utf-8")
        ending = "\r\n" if "\r\n" in raw else "\n"
        text = raw.replace("\r\n", "\n")
        new = _check_edits(text, remove)
        if new != text:
            writes[cfile] = new.replace("\n", ending).encode("utf-8")
            told.append(f"{'remove' if remove else 'make'} the four engine edits in tools/check_data.py")

    bdir = root / "tools/bhe"
    wanted = {"__init__.py": b""}
    for name in COPIES:
        source = ENGINE_DIR / "bhe" / name
        if source.is_file():
            wanted[name] = source.read_bytes()
    if manifest:
        wanted["game_data_manifest.json"] = (json.dumps(manifest, indent=2) + "\n").encode("utf-8")
    if remove:
        for name in list(COPIES) + ["__init__.py", "game_data_manifest.json"]:
            place = bdir / name
            if place.is_file():
                deletes.append(place)
        if deletes:
            told.append("remove the tools/bhe copies")
    else:
        changed_copies = [name for name, content in wanted.items()
                          if not (bdir / name).is_file() or (bdir / name).read_bytes() != content]
        if changed_copies:
            for name in changed_copies:
                writes[bdir / name] = wanted[name]
            told.append("copy fixed.py, recipe.py, arena.py and checks.py to tools/bhe")

    if write:
        for path, content in writes.items():
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(content)
        for place in deletes:
            place.unlink()
        if remove:
            for folder in (bdir,):
                try:
                    folder.rmdir()
                except OSError:
                    pass
    return told


apply = install


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(args) != 1:
        sys.exit(__doc__)
    check = "--check" in sys.argv
    try:
        told = install(args[0], write=not check, remove="--remove" in sys.argv)
    except GameDataError as err:
        sys.exit(f"nothing was changed. {err}")
    for line in told:
        print(("would " if check else "") + line)
    print("nothing to do" if not told else "" if check else "done")


if __name__ == "__main__":
    main()
