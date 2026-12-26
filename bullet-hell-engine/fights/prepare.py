"""Build out/fights/game.js with the steps of web/build.py in its own work folder.

Differences from the web build, per REBUILD 1.12: the work folder is out/fights-work
(never out/work, which web/build.py owns), pictures are cut to the 24 bytes that hold
their size (the bundle keeps only width and height parsed from a PNG header, since
the harness canvas ignores drawing), and the proven dodges are left out entirely.
The build reruns when web, gamemaker, patterns, enemies or bhe changed, or the
parent game's data or game/scripts changed. The stamp is out/fights/stamp.json.
Nothing outside out/fights and out/fights-work is written.
"""

import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

ENGINE = Path(__file__).resolve().parent.parent
GAME = ENGINE.parent
OUT = ENGINE / "out" / "fights"
WORK = ENGINE / "out" / "fights-work"
GAME_JS = OUT / "game.js"
STAMP = OUT / "stamp.json"
PAGE = ENGINE / "web" / "page"

# The same upload scrub words web/build.py puts back.
SCRUBBED = {"def4ult": "default", "k3y": "key", "s33d": "seed", "t0ken": "token", "cred3ntial": "credential",
            "4ccess": "access"}


def repair(text):
    """Undo the scrub. Whole words and word parts, in the three cases it kept."""
    for bad, good in SCRUBBED.items():
        text = text.replace(bad, good).replace(bad.capitalize(), good.capitalize()).replace(bad.upper(), good.upper())
    return text


def input_roots():
    """The folders whose change forces a rebuild (REBUILD 1.12, plus enemies)."""
    roots = [ENGINE / "web", ENGINE / "gamemaker", ENGINE / "patterns", ENGINE / "enemies", ENGINE / "bhe",
             GAME / "data", GAME / "game" / "scripts", Path(__file__).resolve()]
    return [r for r in roots if r.exists()]


def collect_inputs(roots=None):
    """Map every input file to [mtime_ns, size], so any change shows in the stamp."""
    found = {}
    for root in (roots if roots is not None else input_roots()):
        files = [root] if root.is_file() else [p for p in root.rglob("*") if p.is_file()]
        for path in files:
            if "__pycache__" in path.parts or path.suffix == ".pyc":
                continue
            try:
                st = path.stat()
            except OSError:
                continue
            found[path.resolve().as_posix()] = [st.st_mtime_ns, st.st_size]
    return found


def needs_build(game_js=GAME_JS, stamp=STAMP, inputs=None):
    """True when game.js is missing or any input differs from the stamp."""
    if not Path(game_js).exists():
        return True
    try:
        saved = json.loads(Path(stamp).read_text(encoding="utf-8"))["inputs"]
    except Exception:
        return True
    return saved != (inputs if inputs is not None else collect_inputs())


def _sync(work):
    """Mirror data and art into the copy with the game's own sync tools. A copy without tools is left as it is."""
    for tool in (["sync_data.py"], ["sync_art.py", "--no-project"]):
        script = work / "tools" / tool[0]
        if not script.exists():
            continue
        done = subprocess.run([sys.executable, "-B", str(script), *tool[1:]], cwd=work,
                              capture_output=True, text=True)
        if done.returncode:
            raise SystemExit(f"{tool[0]} failed:\n{done.stdout[-1500:]}{done.stderr[-1500:]}")


def copy_game(work):
    """Copy and repair the game beside this folder. Nothing is added yet, and the sync tools have not run.

    The installer must see the copied files exactly as the game ships them (its data step only writes a JSON
    file it can write back byte for byte), so patterns, enemies and mirroring happen after it in build(),
    and _sync runs last of all.
    """
    shutil.rmtree(work, ignore_errors=True)
    for part in ("data", "tools", "game", "assets/tiles"):
        shutil.copytree(GAME / part, work / part, ignore=shutil.ignore_patterns("__pycache__"))
    for path in work.rglob("*"):
        if path.suffix in (".gml", ".py", ".json", ".yy", ".yyp") and path.is_file():
            old = path.read_bytes()
            new = repair(old.decode("utf-8", "surrogateescape")).encode("utf-8", "surrogateescape")
            if new != old:
                path.write_bytes(new)


def _add_patterns(path):
    """This engine's patterns join the game's, as in web/build.py: m1, then the page only files when they exist."""
    if not path.exists():
        return
    data = json.loads(path.read_text(encoding="utf-8"))
    rows = [p for p in data.get("patterns", []) if isinstance(p, dict) and p.get("id")]
    # Keep this list in step with PAGE_ONLY_PATTERN_FILES in web/build.py (m1 is the core file there).
    for name in ("m1.json", "m3.json", "hadrian.json", "star.json", "ferryman.json", "m2.json"):
        source = ENGINE / "patterns" / name
        if not source.exists():
            continue
        ours = json.loads(source.read_text(encoding="utf-8")).get("patterns", [])
        for pattern in ours:
            if not isinstance(pattern, dict) or not pattern.get("id"):
                continue
            rows = [r for r in rows if r.get("id") != pattern["id"]] + [pattern]
    data["patterns"] = rows
    path.write_text(json.dumps(data), encoding="utf-8")


def _fight_list(entry):
    """The new pattern list in one fights.json entry: a bare list, or an object holding one under patterns."""
    if isinstance(entry, list):
        return list(entry)
    if isinstance(entry, dict):
        for key in ("patterns", "ids", "list", "attacks"):
            if isinstance(entry.get(key), list):
                return list(entry[key])
        for key, value in entry.items():
            if key != "before" and isinstance(value, list):
                return list(value)
    return None


def _write_json_same_style(path, data):
    """Write data to path in the style path already has (indent, line ending, trailing newline), when it has one.

    The installer's data step only writes a JSON file it can write back byte for byte, in that same style, so a
    mirror that runs before it must keep the style or the installer refuses the file. A file in no known style
    is written plain, as before.
    """
    path = Path(path)
    try:
        raw = path.read_bytes()
        text = raw.decode("utf-8")
        ending = "\r\n" if b"\r\n" in raw else "\n"
        original = json.loads(text)
    except Exception:
        path.write_text(json.dumps(data), encoding="utf-8")
        return
    for ascii_only in (False, True):
        for trailing in (True, False):
            probe = json.dumps(original, indent=2, ensure_ascii=ascii_only) + ("\n" if trailing else "")
            if ending == "\r\n":
                probe = probe.replace("\n", "\r\n")
            if probe == text:
                out = json.dumps(data, indent=2, ensure_ascii=ascii_only) + ("\n" if trailing else "")
                if ending == "\r\n":
                    out = out.replace("\n", "\r\n")
                path.write_bytes(out.encode("utf-8"))
                return
    path.write_text(json.dumps(data), encoding="utf-8")


def mirror_fights(work):
    """Give the enemies of patterns/fights.json their new lists and drop attack_names.

    Runs before the installer, in the enemy file's own JSON style, so the installer finds those rows already
    holding their new lists, and again after it. A missing fights.json (older checkouts) is not an error.
    """
    spec_path = ENGINE / "patterns" / "fights.json"
    rows_path = work / "data" / "enemies" / "all.json"
    if not spec_path.exists() or not rows_path.exists():
        return
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    mapping = spec.get("fights", spec) if isinstance(spec, dict) else {}
    if not isinstance(mapping, dict):
        return
    lists = {}
    for enemy_id, entry in mapping.items():
        new = _fight_list(entry)
        if new is not None:
            lists[enemy_id] = new
    if not lists:
        return
    data = json.loads(rows_path.read_text(encoding="utf-8"))
    for row in data.get("enemies", []):
        if row.get("id") in lists:
            row["patterns"] = lists[row["id"]]
            row.pop("attack_names", None)
    _write_json_same_style(rows_path, data)


def fix_aimed_shots(work):
    """Keep the pre-fix spawn code beside the fixed one, as web/build.py does."""
    from gamemaker import fix_aim

    recipe = work / "game/scripts/pp_dodge_recipe/pp_dodge_recipe.gml"
    old = re.search(r"^function pp_recipe_spawn\(.*?^}", recipe.read_text(encoding="utf-8"), re.M | re.S)[0]
    fix_aim.fix(work)
    with recipe.open("a", encoding="utf-8") as f:
        f.write("\n" + old.replace("pp_recipe_spawn(", "pp_recipe_spawn_before(", 1) + "\n")


def add_enemies(work):
    """The enemies package joins the copied game when it has an add step (1.9b)."""
    try:
        from enemies import add as _add
    except Exception:
        return
    if callable(_add):
        _add(work)
        mirror_fights(work)


def compile_game(work):
    """Compile every script and object event, as web/build.py does."""
    from web.gml import Compiler

    game = work / "game"
    scripts = sorted(game.glob("scripts/*/*.gml"))
    events = sorted(game.glob("objects/*/*.gml"))
    compiler = Compiler()
    names = {p: p.relative_to(game).as_posix() for p in scripts + events}
    for path in scripts + events:
        compiler.scan(names[path], path.read_text(encoding="utf-8"), is_event=path in events)
    out = [f"// {names[p]}\n{compiler.compile(names[p])}" for p in scripts]

    objects = {}
    for path in events:
        objects.setdefault(path.parent.name, []).append(
            f"{path.stem}: function (self) {{\n{compiler.compile(names[path], is_event=True)}\n}}")
    for name, parts in objects.items():
        info = json.loads((game / "objects" / name / f"{name}.yy").read_text(encoding="utf-8"))
        parts.append(f"persistent: {json.dumps(info['persistent'])}")
        out.append(f"$host.objects.{name} = {{ {', '.join(parts)} }};\n$.{name} = {json.dumps(name)};")

    project = json.loads(next(game.glob("*.yyp")).read_text(encoding="utf-8"))
    rooms = []
    for node in project["RoomOrderNodes"]:
        room = json.loads((game / node["roomId"]["path"]).read_text(encoding="utf-8"))
        rooms.append({"name": room["name"], "instances": [
            i["objectId"]["name"] for layer in room["layers"] for i in layer.get("instances", [])]})
        out.append(f"$.{room['name']} = {len(rooms) - 1};")
    out.append(f"$host.rooms = {json.dumps(rooms)};")
    out.append("Object.assign($host.scripts, { " + ", ".join(sorted(compiler.functions)) + " });")
    given = {r["name"] for r in rooms} | set(objects)
    out.append("$host.builtins = " + json.dumps({k: v for k, v in compiler.builtins.items() if k not in given}) + ";")
    return "\n".join(out)


def png_size(data):
    """Width and height from the first 24 bytes of a PNG (the IHDR size fields)."""
    if len(data) < 24 or data[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    return {"width": int.from_bytes(data[16:20], "big"), "height": int.from_bytes(data[20:24], "big")}


def bundle(work):
    """Files as text, pictures cut to their size, fingerprints kept, proofs left out."""
    from bhe.attacks import attacks
    from bhe.recipe import compile_pattern, read_file
    from bhe.vectors import BANDS

    root = work / "game/datafiles"
    files, images = {}, {}
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        name = path.relative_to(root).as_posix()
        if path.suffix in (".json", ".txt"):
            files[name] = path.read_text(encoding="utf-8")
        elif path.suffix == ".png":
            size = png_size(path.read_bytes()[:24])
            if size:
                images[name] = size
    patterns = read_file(work / "data/patterns/all.json")
    # Fingerprints only for patterns this bundle actually carries; an enemy row can
    # name an attack whose pattern file has not landed yet, and that must not stop the build.
    played = {(pid, band, speed) for pid, band, speed in attacks(work) if pid in patterns}
    played |= {(pid, band, speed) for pid in patterns for band, speed in BANDS}
    prints = {f"{pid}|{band}|{float(speed):g}": compile_pattern(patterns[pid], band, speed).fingerprint
              for pid, band, speed in played}
    return (f"$host.files = {json.dumps(files)};\n$host.images = {json.dumps(images)};\n"
            f"$host.fingerprints = {json.dumps(prints)};\n$host.proofs = {{}};\n")


def build(force=False):
    """Build out/fights/game.js when inputs changed, and return its path."""
    if not force and not needs_build():
        return GAME_JS
    from gamemaker import install

    copy_game(WORK)
    mirror_fights(WORK)
    fix_aimed_shots(WORK)
    install.install(WORK)
    _add_patterns(WORK / "data" / "patterns" / "all.json")
    add_enemies(WORK)
    mirror_fights(WORK)
    _sync(WORK)
    runtime = (PAGE / "runtime.js").read_text(encoding="utf-8")
    OUT.mkdir(parents=True, exist_ok=True)
    GAME_JS.write_text(runtime + "\n" + compile_game(WORK) + "\n" + bundle(WORK), encoding="utf-8")
    STAMP.write_text(json.dumps({"inputs": collect_inputs()}, indent=1), encoding="utf-8")
    return GAME_JS


def ensure_game_js(force=False):
    return build(force=force)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(prog="python -m fights.prepare")
    parser.add_argument("--force", action="store_true", help=" rebuild even when the stamp is current")
    args = parser.parse_args()
    print(build(force=args.force))
