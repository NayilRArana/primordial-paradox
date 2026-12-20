"""Put the bullet engine under the dodge phase of a checkout of the game.

    python bullet-hell-engine/gamemaker/install.py PATH_TO_GAME           install, or update an earlier install
    python bullet-hell-engine/gamemaker/install.py PATH_TO_GAME --check   only say what would change
    python bullet-hell-engine/gamemaker/install.py PATH_TO_GAME --remove  take it out again; the aim fix stays

It adds two scripts, pp_bhe and pp_bhe_wire, renames pp_arena_new and pp_arena_step in pp_dodge_arena.gml so the new
script can stand in for them, and fixes aimed shots with fix_aim.py. The game's clean-room gates want a row for every
module, so it adds those too: the provenance row says where the code came from, and the review row says pending, because
a review is a person's to sign. Then run tools/gen_project.py, which lists the new
scripts in the .yyp; tools/run.ps1 does that by itself.
"""

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from gamemaker import fix_aim  # noqa: E402

HERE = Path(__file__).resolve().parent
SCRIPTS = {"pp_bhe": HERE / "scripts/pp_bhe/pp_bhe.gml", "pp_bhe_wire": HERE / "wire/pp_bhe_wire.gml"}
ARENA = "game/scripts/pp_dodge_arena/pp_dodge_arena.gml"
RENAMED = ("pp_arena_new", "pp_arena_step")
# Each book, and the row one new script gets. Rows go after the last script row of the first table that has them.
ROWS = {
    "knowledge/PROVENANCE.md": "| game/scripts/{0}/{0}.gml | specs alone, plus this game's own pp_dodge_arena and pp_rng | 08, 09 |",
    "knowledge/CLEANROOM-REVIEW.md": "| game/scripts/{0}/{0}.gml | pending |  |  |",
}


def wired(text, remove=False):
    """pp_dodge_arena.gml with the two functions renamed, or named as they were."""
    for name in RENAMED:
        old, new = (f"{name}_float", name) if remove else (name, f"{name}_float")
        if re.search(rf"^function {new}\(", text, re.M):
            continue
        text, count = re.subn(rf"^function {old}\(", f"function {new}(", text, flags=re.M)
        if count != 1:
            raise fix_aim.FixError(f"{ARENA}: expected one function {old}, found {count}")
    return text


def with_rows(text, row, remove=False):
    """A Markdown book with this row for each script that has none, or without any row for them."""
    ending = "\r\n" if "\r\n" in text else "\n"
    lines = text.split(ending)
    mine = [i for i, line in enumerate(lines) if any(f"/{name}.gml |" in line for name in SCRIPTS)]
    if remove:
        return ending.join(line for i, line in enumerate(lines) if i not in mine)
    missing = [name for name in SCRIPTS if not any(f"/{name}.gml |" in lines[i] for i in mine)]
    table = [i for i, line in enumerate(lines) if line.startswith("| game/scripts/")]
    if missing and not table:
        raise fix_aim.FixError("no table of game/scripts rows to add to")
    last = next((i for i in table if i + 1 not in table), 0)
    return ending.join(lines[:last + 1] + [row.format(name) for name in missing] + lines[last + 1:])


def install(root, write=True, remove=False):
    """Returns what changes, as readable lines. Everything is worked out before anything is written."""
    root = Path(root)
    arena = root / ARENA
    if not arena.is_file():
        raise fix_aim.FixError(f"{arena}: not found. Give the folder that holds game/ and tools/")
    told, writes, deletes = [], {}, []
    old = arena.read_bytes().decode("utf-8")
    new = wired(old, remove)
    if new != old:
        writes[arena] = new
        told.append(f"{'restore' if remove else 'rename'} pp_arena_new and pp_arena_step in {ARENA}")
    for name, source in SCRIPTS.items():
        place = root / "game/scripts" / name
        if remove:
            if place.exists():
                deletes.append(place)
                told.append(f"remove game/scripts/{name}")
            continue
        text = source.read_text(encoding="utf-8")
        there = place / f"{name}.gml"
        if not there.exists() or there.read_text(encoding="utf-8") != text:
            told.append(f"{'update' if there.exists() else 'add'} game/scripts/{name}/{name}.gml")
            writes[there] = text
    for name, row in ROWS.items():
        book = root / name
        if book.is_file():
            old = book.read_bytes().decode("utf-8")
            new = with_rows(old, row, remove)
            if new != old:
                writes[book] = new
                told.append(f"{'remove' if remove else 'add'} rows for the two scripts in {name}")
    if not remove:
        told += [f"fix aimed shots in {name}" for name in fix_aim.fix(root, write=write)]
    if write:
        for path, text in writes.items():
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(text.encode("utf-8"))
        for place in deletes:
            for file in place.iterdir():
                file.unlink()
            place.rmdir()
    return told


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(args) != 1:
        sys.exit(__doc__)
    check = "--check" in sys.argv
    try:
        told = install(args[0], write=not check, remove="--remove" in sys.argv)
    except fix_aim.FixError as err:
        sys.exit(f"nothing was changed. {err}")
    for line in told:
        print(("would " if check else "") + line)
    print("nothing to do" if not told else "" if check else "done. Now run tools/gen_project.py, or tools/run.ps1 to build")


if __name__ == "__main__":
    main()
