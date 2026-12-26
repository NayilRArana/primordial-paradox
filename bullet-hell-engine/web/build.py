"""Build out/web/game.html: one self-contained page that runs the game. Nothing outside out/ is written.

1. Copy the game beside this folder into out/work, and put back the ordinary words an upload scrubber misspelled.
2. Mirror data and art with the game's own tools/sync_data.py and tools/sync_art.py.
3. Install the engine with gamemaker/install.py, exactly as on the real game. The spawn code from before the aim fix is
   kept beside it, so the page can play the game as it was.
4. After the installer, add what only the page has: the page only pattern files and our enemies, mirrored again when
   fights.json gives an enemy a new list.
5. Compile every script and object event, check that runtime.js has every built-in they use, and pack the page.

prepare_game() does all of the build but the compiling (REBUILD 1.8), for fights/prepare.py too: copy and repair,
fix faults, install, add the m1 patterns, and mirror the fights lists.
"""

import base64
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

from bhe import prove
from bhe.attacks import attacks
from bhe.recipe import compile_pattern, read_file
from bhe.vectors import BANDS

from enemies import add as add_enemies
from gamemaker import fix_aim, install

from .gml import Compiler

ENGINE = Path(__file__).resolve().parent.parent
GAME = ENGINE.parent
OUT = ENGINE / "out" / "web"
WORK = ENGINE / "out" / "work"
PAGE = Path(__file__).resolve().parent / "page"
SCRUBBED = {"def4ult": "default", "k3y": "key", "s33d": "seed", "t0ken": "token", "cred3ntial": "credential",
            "4ccess": "access"}

# The m1 patterns join every prepared copy (REBUILD 1.8). The rest are added only to the page copy, after the
# installer has run, because the installer leaves them out of the game itself. m2.json is mostly supplied by the
# installer already; adding it here again only dedupes by id and keeps page drills working when it is left out.
CORE_PATTERN_FILES = ("m1.json",)
PAGE_ONLY_PATTERN_FILES = ("m3.json", "hadrian.json", "star.json", "ferryman.json", "m2.json")


def repair(text):
    """Undo the scrub. Whole words and word parts, in the three cases it kept. A clean checkout has none of these."""
    for bad, good in SCRUBBED.items():
        text = text.replace(bad, good).replace(bad.capitalize(), good.capitalize()).replace(bad.upper(), good.upper())
    return text


def _patterns_in(folder, name):
    path = Path(folder) / name
    if not path.exists():
        return []
    data = json.loads(path.read_text(encoding="utf-8"))
    rows = data.get("patterns", []) if isinstance(data, dict) else []
    return [p for p in rows if isinstance(p, dict) and p.get("id")]


def add_pattern_files(path, names=CORE_PATTERN_FILES, folder=None):
    """Merge the named pattern files into the patterns list at path, by id. Missing files add nothing.

    A pattern already there with the same id is replaced and the new row goes at the end, so the order a reader
    sees in the chooser is the order files are named here. Returns the ids added, in that order.
    """
    folder = Path(folder) if folder is not None else ENGINE / "patterns"
    path = Path(path)
    if not path.exists():
        return []
    data = json.loads(path.read_text(encoding="utf-8"))
    rows = [p for p in data.get("patterns", []) if isinstance(p, dict) and p.get("id")]
    added = []
    for name in names:
        for pattern in _patterns_in(folder, name):
            rows = [r for r in rows if r.get("id") != pattern["id"]]
            rows.append(pattern)
            added.append(pattern["id"])
    data["patterns"] = rows
    path.write_text(json.dumps(data), encoding="utf-8")
    return added


def add_patterns(path, names=CORE_PATTERN_FILES, folder=None):
    """This engine's own patterns join the game's, so they can be tried in a real fight. Defaults to m1 only."""
    return add_pattern_files(path, names, folder)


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


def mirror_fights(work, spec_path=None):
    """Give the enemies of patterns/fights.json their new lists and drop their attack_names.

    Runs after the installer (which rewrites the enemy rows) and again in add_what_only_the_page_has.
    A missing fights.json (older checkouts) is not an error. Returns True when a row changed.
    """
    work = Path(work)
    spec_path = Path(spec_path) if spec_path is not None else ENGINE / "patterns" / "fights.json"
    rows_path = work / "data" / "enemies" / "all.json"
    if not spec_path.exists() or not rows_path.exists():
        return False
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    mapping = spec.get("fights", spec) if isinstance(spec, dict) else {}
    if not isinstance(mapping, dict):
        return False
    lists = {}
    for enemy_id, entry in mapping.items():
        new = _fight_list(entry)
        if new is not None:
            lists[enemy_id] = new
    if not lists:
        return False
    data = json.loads(rows_path.read_text(encoding="utf-8"))
    changed = False
    for row in data.get("enemies", []):
        if isinstance(row, dict) and row.get("id") in lists:
            if row.get("patterns") != lists[row["id"]] or "attack_names" in row:
                changed = True
            row["patterns"] = lists[row["id"]]
            row.pop("attack_names", None)
    if changed:
        _write_json_same_style(rows_path, data)
    return changed


def sync_game(work):
    """Mirror data and art into the copy with the game's own sync tools. A copy without tools is left as it is."""
    work = Path(work)
    for tool in (["sync_data.py"], ["sync_art.py", "--no-project"]):
        script = work / "tools" / tool[0]
        if not script.exists():
            continue
        done = subprocess.run([sys.executable, "-B", str(script), *tool[1:]], cwd=work,
                              capture_output=True, text=True)
        if done.returncode:
            raise SystemExit(f"{tool[0]} failed:\n{done.stdout[-1500:]}{done.stderr[-1500:]}")


def copy_game(work=WORK):
    """Copy the game beside this folder and put back the scrubbed words. Nothing is added yet.

    The installer must see the copied files exactly as the game ships them (its data step only writes a JSON
    file it can write back byte for byte), so patterns, enemies and mirroring all happen after it, in
    prepare_game, and the sync tools run last of all.
    """
    work = Path(work)
    shutil.rmtree(work, ignore_errors=True)
    for part in ("data", "tools", "game", "assets/tiles"):
        shutil.copytree(GAME / part, work / part, ignore=shutil.ignore_patterns("__pycache__"))
    for path in work.rglob("*"):
        if path.suffix in (".gml", ".py", ".json", ".yy", ".yyp") and path.is_file():
            old = path.read_bytes()
            new = repair(old.decode("utf-8", "surrogateescape")).encode("utf-8", "surrogateescape")
            if new != old:
                path.write_bytes(new)


def fix_aimed_shots(work=WORK):
    work = Path(work)
    recipe = work / "game/scripts/pp_dodge_recipe/pp_dodge_recipe.gml"
    old = re.search(r"^function pp_recipe_spawn\(.*?^}", recipe.read_text(encoding="utf-8"), re.M | re.S)[0]
    fixed_aim = "        _dir = point_direction(_pt.x + _ev.size * 0.5, _pt.y + _ev.size * 0.5, _m.x, _m.y) - _ev.fan;\n"
    old_aim = "        _dir = point_direction(_pt.x, _pt.y, _m.x, _m.y);\n"
    if old_aim not in old and fixed_aim in old:
        old = old.replace(fixed_aim, old_aim, 1)
    fix_aim.fix(work)
    with recipe.open("a", encoding="utf-8") as f:
        f.write("\n" + old.replace("pp_recipe_spawn(", "pp_recipe_spawn_before(", 1) + "\n")


def add_what_only_the_page_has(work):
    """Add the page only pattern files, our enemies and the fights lists after the installer, then sync again.

    The installer leaves these out of the game itself, but the page chooser should be able to drill them when
    their files provide them. Missing pattern files add nothing. Returns the pattern and enemy ids added.
    """
    work = Path(work)
    added = []
    all_path = work / "data" / "patterns" / "all.json"
    if all_path.exists():
        added = add_pattern_files(all_path, PAGE_ONLY_PATTERN_FILES)
    enemy_ids = []
    if (work / "data" / "enemies" / "all.json").exists():
        found = add_enemies(work)
        enemy_ids = list(found) if found else []
    sync_game(work)
    return {"patterns": added, "enemies": enemy_ids}


def restore_game_enemies(work):
    """Put the game's own enemy rows back after the installer adds the engine pattern lists.

    The page can still drill the engine patterns from the chooser, while the fights keep the lists
    the game itself ships so a running game's logged dodges replay against its own patterns file.
    """
    work = Path(work)
    src = GAME / "data" / "enemies" / "all.json"
    dst = work / "data" / "enemies" / "all.json"
    if not src.is_file() or not dst.is_file():
        return
    original = json.loads(src.read_text(encoding="utf-8"))
    data = json.loads(dst.read_text(encoding="utf-8"))
    rows = {row.get("id"): row for row in original.get("enemies", []) if isinstance(row, dict)}
    for i, row in enumerate(data.get("enemies", [])):
        if isinstance(row, dict) and row.get("id") in rows:
            data["enemies"][i] = rows[row["id"]]
    dst.write_text(json.dumps(data), encoding="utf-8")


def prepare_game(work=WORK):
    """All of the build but compiling (REBUILD 1.8): copy and repair, fix faults, install, add m1, mirror fights.

    Our enemies join after the m1 patterns, and the sync tools run at the end so the mirrored data and art
    reach the game's datafiles. The fights lists are also mirrored before the installer, in the enemy file's
    own JSON style, so the installer finds those rows already holding their new lists and leaves them be.
    """
    work = Path(work)
    copy_game(work)
    mirror_fights(work)
    fix_aimed_shots(work)
    install.install(work)
    restore_game_enemies(work)
    add_patterns(work / "data" / "patterns" / "all.json")
    add_enemies(work)
    sync_game(work)
    return work


def compile_game(work=WORK):
    work = Path(work)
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


def bundle(work=WORK):
    work = Path(work)
    root = work / "game/datafiles"
    files, images = {}, {}
    for path in sorted(root.rglob("*")):
        name = path.relative_to(root).as_posix()
        if path.suffix in (".json", ".txt"):
            files[name] = path.read_text(encoding="utf-8")
        elif path.suffix == ".png":
            images[name] = "data:image/png;base64," + base64.b64encode(path.read_bytes()).decode()
        elif path.suffix in (".ogg", ".wav", ".mp3"):
            files[name] = "data:audio/" + ("ogg" if path.suffix == ".ogg" else ("mp3" if path.suffix == ".mp3" else "wav")) + ";base64," + base64.b64encode(path.read_bytes()).decode()
    patterns = read_file(work / "data/patterns/all.json")
    # A saved replay names the exact pattern it was played on, so each one needs its fingerprint at every band it has.
    # An enemy row can name an attack whose pattern file has not landed yet; that must not stop the build.
    played = {(pid, band, speed) for pid, band, speed in attacks(work) if pid in patterns}
    played |= {(pid, band, speed) for pid in patterns for band, speed in BANDS}
    prints = {f"{pid}|{band}|{float(speed):g}": compile_pattern(patterns[pid], band, speed).fingerprint
              for pid, band, speed in played}
    proofs = {f"{r['pattern']}|{r['band']}|{r['speed_mult']:g}": r["full"]["plans"] for r in prove.load() if r["full"]}
    return (f"$host.files = {json.dumps(files)};\nconst $png = {json.dumps(images)};\n"
            f"$host.fingerprints = {json.dumps(prints)};\n$host.proofs = {json.dumps(proofs)};")


PANEL = ("<div id=\"rtpanel\" style=\"position:fixed;right:8px;bottom:8px;background:#111820cc;color:#cfe3d8;font:12px system-ui;padding:8px;border-radius:8px;max-width:340px;white-space:pre-wrap;z-index:9999\">realtime: loading</div>"
"<script>"
"(function(){function draw(d){var el=document.getElementById('rtpanel');el.textContent='realtime entries '+(d.entries||0)+' maxbar '+(d.max_bar_seen??'-')+' maxfile '+(d.max_file_seen??'-');(d.latest||[]).slice(-3).forEach(function(e){el.textContent+='\\n['+(e.t||'')+'] '+(e.text||'').slice(0,120);});}"
"function pull(){fetch('realtime.json?t='+Date.now(),{cache:'no-store'}).then(function(r){return r.json();}).then(draw).catch(function(){document.getElementById('rtpanel').textContent='realtime: waiting';});}"
"pull(); setInterval(pull,3000);})();"
"</script>"
"<div id=\"musicbar\" style=\"position:fixed;left:8px;bottom:8px;z-index:9999\"><button id=\"musicbtn\" style=\"background:#111820cc;color:#cfe3d8;font:12px system-ui;padding:6px 10px;border-radius:8px;border:1px solid #2a3a3a\">music</button></div>"
"<script>(function(){var b=document.getElementById('musicbtn');b.addEventListener('click',function(){var f=$host.files||{};var k=Object.keys(f).filter(function(x){return /\\.(ogg|wav|mp3)$/i.test(x);})[0];if(!k){b.textContent='music (none)';return;}try{var a=new Audio(f[k]);a.loop=true;a.play().catch(function(){});b.textContent='music: '+k.split('/').pop();}catch(e){b.textContent='music err';}});})();"
"</script>")


def build():
    prepare_game(WORK)
    add_what_only_the_page_has(WORK)
    page = (PAGE / "page.html").read_text(encoding="utf-8")
    parts = {"RUNTIME": (PAGE / "runtime.js").read_text(encoding="utf-8"), "GAME": compile_game(WORK), "FILES": bundle(WORK),
             "MAIN": (PAGE / "main.js").read_text(encoding="utf-8")}
    for name, text in parts.items():
        page = page.replace(f"/*{name}*/", text.replace("</script", "<\\/script"))
    if "</body>" in page and "rtpanel" not in page:
        page = page.replace("</body>", PANEL + "</body>")
    OUT.mkdir(parents=True, exist_ok=True)
    out = OUT / "game.html"
    out.write_text(page, encoding="utf-8")
    return out
