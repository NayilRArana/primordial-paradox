"""Put the bullet engine under the dodge phase of a checkout of the game.

    python bullet-hell-engine/gamemaker/install.py PATH_TO_GAME           install, or update an earlier install
    python bullet-hell-engine/gamemaker/install.py PATH_TO_GAME --check   only say what would change
    python bullet-hell-engine/gamemaker/install.py PATH_TO_GAME --remove  take it out again; the repairs stay

It makes the three repairs of fix_game.py (talk, aim and wobble), adds two scripts, pp_bhe and
pp_bhe_wire, renames pp_arena_new, pp_arena_step and pp_arena_draw in pp_dodge_arena.gml and
pp_battle_draw_enemy_big and pp_battle_draw_band_frame in pp_battle_director.gml so the wire script
can stand in for them, and puts sound/sfx_pp_flash_step.wav in assets/audio/sfx with its cue at the
top of SFX_CUES in tools/sync_art.py, marked from the bullet engine. A checkout with no
pp_battle_director.gml gets only the aim repair and the arena renames, and one with no
tools/sync_art.py gets no cue line. Then game_data.py puts our patterns, fights, schema, check
edits and tools/bhe copies in; a root without data/ skips that whole step. The game's clean-room
gates want a row for every module, so it adds those too: the provenance row says where the code
came from, and the review row says pending, because a review is a person's to sign. Then run
tools/gen_project.py, which lists the new scripts in the .yyp; tools/run.ps1 does that by itself.
--remove undoes all of that but the repairs, and restores the enemy rows, the schema and the
check edits through game_data.py.
"""

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from gamemaker import fix_aim, fix_game, game_data  # noqa: E402

HERE = Path(__file__).resolve().parent
SCRIPTS = {"pp_bhe": HERE / "scripts/pp_bhe/pp_bhe.gml", "pp_bhe_wire": HERE / "wire/pp_bhe_wire.gml"}
ARENA = "game/scripts/pp_dodge_arena/pp_dodge_arena.gml"
DIRECTOR = "game/scripts/pp_battle_director/pp_battle_director.gml"
RENAMED = ("pp_arena_new", "pp_arena_step", "pp_arena_draw")
DIRECTOR_RENAMED = ("pp_battle_draw_enemy_big", "pp_battle_draw_band_frame")
SOUND = HERE.parent / "sound/sfx_pp_flash_step.wav"
SOUND_NAME = "sfx_pp_flash_step"
SOUND_PLACE = "assets/audio/sfx/sfx_pp_flash_step.wav"
SYNC_ART = "tools/sync_art.py"
CUE = '    "sfx_pp_flash_step",  # from the bullet engine\n'
CUE_ANCHOR = "SFX_CUES = (\n"
# Each book, and the row one new script gets. Rows go after the last script row of the first table that has them.
ROWS = {
    "knowledge/PROVENANCE.md": "| game/scripts/{0}/{0}.gml | specs alone, plus this game's own pp_dodge_arena and pp_rng | 08, 09 |",
    "knowledge/CLEANROOM-REVIEW.md": "| game/scripts/{0}/{0}.gml | pending |  |  |",
}


class InstallError(Exception):
    pass


def wired(text, remove=False, names=RENAMED, filename=ARENA):
    """A game file with the named functions renamed to their _float names, or named as they were."""
    for name in names:
        old, new = (f"{name}_float", name) if remove else (name, f"{name}_float")
        if re.search(rf"^function {new}\(", text, re.M):
            continue
        text, count = re.subn(rf"^function {old}\(", f"function {new}(", text, flags=re.M)
        if count != 1:
            raise InstallError(f"{filename}: expected one function {old}, found {count}")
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
        raise InstallError("no table of game/scripts rows to add to")
    last = next((i for i in table if i + 1 not in table), 0)
    return ending.join(lines[:last + 1] + [row.format(name) for name in missing] + lines[last + 1:])


def sound(root, write=True, remove=False):
    """The flash step sound in assets/audio/sfx and its cue at the top of SFX_CUES, or neither."""
    told, writes, deletes = [], {}, []
    place = root / SOUND_PLACE
    if remove:
        if place.is_file():
            deletes.append(place)
            told.append(f"remove {SOUND_PLACE}")
    elif SOUND.is_file():
        data = SOUND.read_bytes()
        if not place.is_file() or place.read_bytes() != data:
            writes[place] = data
            told.append(f"add {SOUND_PLACE}")
    sync = root / SYNC_ART
    if sync.is_file():
        raw = sync.read_bytes().decode("utf-8")
        ending = "\r\n" if "\r\n" in raw else "\n"
        text = raw.replace("\r\n", "\n")
        if remove:
            if CUE in text:
                if text.count(CUE) != 1:
                    raise InstallError(f"{SYNC_ART}: expected one bullet engine cue line")
                text = text.replace(CUE, "")
                told.append(f"remove the {SOUND_NAME} cue from {SYNC_ART}")
        elif CUE not in text:
            if text.count(CUE_ANCHOR) != 1:
                raise InstallError(f"{SYNC_ART}: expected one SFX_CUES opening, found {text.count(CUE_ANCHOR)}")
            text = text.replace(CUE_ANCHOR, CUE_ANCHOR + CUE)
            told.append(f"add the {SOUND_NAME} cue to {SYNC_ART}")
        new = text.replace("\n", ending).encode("utf-8")
        if new != raw.encode("utf-8"):
            writes[sync] = new
    if write:
        for path, data in writes.items():
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
        for path in deletes:
            path.unlink()
    return told


def install(root, write=True, remove=False):
    """Returns what changes, as readable lines. Everything is worked out before anything is written."""
    root = Path(root)
    arena = root / ARENA
    if not arena.is_file():
        raise InstallError(f"{arena}: not found. Give the folder that holds game/ and tools/")
    told, writes, deletes = [], {}, []
    if not remove:
        # Repairs first: the wobble and talk edits touch the same files the renames below rewrite.
        # A checkout with the battle director gets all three repairs; a partial one gets the aim repair alone.
        if (root / DIRECTOR).is_file():
            told += [f"repair in {name}" for name in fix_game.fix(root, write=write)]
        else:
            told += [f"fix aimed shots in {name}" for name in fix_aim.fix(root, write=write)]
    old = arena.read_bytes().decode("utf-8")
    new = wired(old, remove)
    if new != old:
        writes[arena] = new.encode("utf-8") if isinstance(new, str) else new
        verb = "restore" if remove else "rename"
        told.append(f"{verb} pp_arena_new, pp_arena_step and pp_arena_draw in {ARENA}")
    director = root / DIRECTOR
    if director.is_file():
        old = director.read_bytes().decode("utf-8")
        new = wired(old, remove, DIRECTOR_RENAMED, DIRECTOR)
        if new != old:
            writes[director] = new.encode("utf-8")
            verb = "restore" if remove else "rename"
            told.append(f"{verb} pp_battle_draw_enemy_big and pp_battle_draw_band_frame in {DIRECTOR}")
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
            writes[there] = text.encode("utf-8")
    for name, row in ROWS.items():
        book = root / name
        if book.is_file():
            old = book.read_bytes().decode("utf-8")
            new = with_rows(old, row, remove)
            if new != old:
                writes[book] = new.encode("utf-8")
                told.append(f"{'remove' if remove else 'add'} rows for the two scripts in {name}")
    told += sound(root, write=write, remove=remove)
    try:
        told += [f"game data: {line}" for line in game_data.install(root, write=write, remove=remove)]
    except game_data.GameDataError as err:
        raise InstallError(str(err)) from err
    if write:
        for path, data in writes.items():
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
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
    except (InstallError, fix_aim.FixError, fix_game.FixError) as err:
        sys.exit(f"nothing was changed. {err}")
    for line in told:
        print(("would " if check else "") + line)
    print("nothing to do" if not told else "" if check else "done. Now run tools/gen_project.py, or tools/run.ps1 to build")


if __name__ == "__main__":
    main()
