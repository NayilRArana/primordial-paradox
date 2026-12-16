"""Build out/web/game.html: one self-contained page that runs the game. Nothing outside out/ is written.

1. Copy the game beside this folder into out/work, and put back the ordinary words an upload scrubber misspelled.
2. Mirror data and art with the game's own tools/sync_data.py and tools/sync_art.py.
3. Fix aimed shots with gamemaker/fix_aim.py, and wire in the whole-number engine as gamemaker/wire/pp_bhe_wire.gml
   says. The spawn code from before the fix is kept beside it, so the page can play the game as it was.
4. Compile every script and object event, check that runtime.js has every built-in they use, and pack the page.
"""

import base64
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

from bhe.recipe import RecipeError, compile_pattern, read_file

from gamemaker import fix_aim

from .gml import Compiler

ENGINE = Path(__file__).resolve().parent.parent
GAME = ENGINE.parent
OUT = ENGINE / "out" / "web"
WORK = ENGINE / "out" / "work"
PAGE = Path(__file__).resolve().parent / "page"
SCRUBBED = {"def4ult": "default", "k3y": "key", "s33d": "seed", "t0ken": "token", "cred3ntial": "credential",
            "4ccess": "access"}


def repair(text):
    """Undo the scrub. Whole words and word parts, in the three cases it kept. A clean checkout has none of these."""
    for bad, good in SCRUBBED.items():
        text = text.replace(bad, good).replace(bad.capitalize(), good.capitalize()).replace(bad.upper(), good.upper())
    return text


def copy_game():
    shutil.rmtree(WORK, ignore_errors=True)
    for part in ("data", "tools", "game", "assets/tiles"):
        shutil.copytree(GAME / part, WORK / part, ignore=shutil.ignore_patterns("__pycache__"))
    for path in WORK.rglob("*"):
        if path.suffix in (".gml", ".py", ".json", ".yy", ".yyp") and path.is_file():
            old = path.read_bytes()
            new = repair(old.decode("utf-8", "surrogateescape")).encode("utf-8", "surrogateescape")
            if new != old:
                path.write_bytes(new)
    add_patterns(WORK / "data" / "patterns" / "all.json")
    for tool in (["sync_data.py"], ["sync_art.py", "--no-project"]):
        done = subprocess.run([sys.executable, "-B", str(WORK / "tools" / tool[0]), *tool[1:]], cwd=WORK,
                              capture_output=True, text=True)
        if done.returncode:
            raise SystemExit(f"{tool[0]} failed:\n{done.stdout[-1500:]}{done.stderr[-1500:]}")


def add_patterns(path):
    """This engine's own patterns join the game's, so they can be tried in a real fight."""
    data = json.loads(path.read_text(encoding="utf-8"))
    ours = json.loads((ENGINE / "patterns" / "m1.json").read_text(encoding="utf-8"))["patterns"]
    data["patterns"] = [p for p in data["patterns"] if p["id"] not in {o["id"] for o in ours}] + ours
    path.write_text(json.dumps(data), encoding="utf-8")


def fix_aimed_shots():
    recipe = WORK / "game/scripts/pp_dodge_recipe/pp_dodge_recipe.gml"
    old = re.search(r"^function pp_recipe_spawn\(.*?^}", recipe.read_text(encoding="utf-8"), re.M | re.S)[0]
    fix_aim.fix(WORK)
    with recipe.open("a", encoding="utf-8") as f:
        f.write("\n" + old.replace("pp_recipe_spawn(", "pp_recipe_spawn_before(", 1) + "\n")


def wire():
    arena = WORK / "game/scripts/pp_dodge_arena/pp_dodge_arena.gml"
    text = arena.read_text(encoding="utf-8")
    for name in ("pp_arena_new", "pp_arena_step"):
        text, count = re.subn(rf"^function {name}\(", f"function {name}_float(", text, flags=re.M)
        if count != 1:
            raise SystemExit(f"wiring: expected one {name} in pp_dodge_arena.gml, found {count}")
    arena.write_text(text, encoding="utf-8")
    for source in ("scripts/pp_bhe/pp_bhe.gml", "wire/pp_bhe_wire.gml"):
        source = ENGINE / "gamemaker" / source
        folder = WORK / "game/scripts" / source.stem
        folder.mkdir()
        shutil.copy(source, folder)


def compile_game():
    game = WORK / "game"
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


def bundle():
    root = WORK / "game/datafiles"
    files, images = {}, {}
    for path in sorted(root.rglob("*")):
        name = path.relative_to(root).as_posix()
        if path.suffix in (".json", ".txt"):
            files[name] = path.read_text(encoding="utf-8")
        elif path.suffix == ".png":
            images[name] = "data:image/png;base64," + base64.b64encode(path.read_bytes()).decode()
    patterns = read_file(WORK / "data/patterns/all.json")
    prints = {}
    for pid, raw in patterns.items():
        try:
            prints[pid] = compile_pattern(raw).fingerprint
        except RecipeError:
            prints[pid] = None
    return (f"$host.files = {json.dumps(files)};\nconst $png = {json.dumps(images)};\n"
            f"$host.fingerprints = {json.dumps(prints)};")


def build():
    copy_game()
    fix_aimed_shots()
    wire()
    page = (PAGE / "page.html").read_text(encoding="utf-8")
    parts = {"RUNTIME": (PAGE / "runtime.js").read_text(encoding="utf-8"), "GAME": compile_game(), "FILES": bundle(),
             "MAIN": (PAGE / "main.js").read_text(encoding="utf-8")}
    for name, text in parts.items():
        page = page.replace(f"/*{name}*/", text.replace("</script", "<\\/script"))
    OUT.mkdir(parents=True, exist_ok=True)
    out = OUT / "game.html"
    out.write_text(page, encoding="utf-8")
    return out
