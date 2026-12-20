"""Fix aimed shots in a checkout of the game. Run it on the real one:

    python bullet-hell-engine/gamemaker/fix_aim.py PATH_TO_GAME           change the files
    python bullet-hell-engine/gamemaker/fix_aim.py PATH_TO_GAME --check   only say what would change

Two faults, both in how a group with aim at_marker picks its direction:
  1. it aimed the hazard's top-left corner at the player, so the shot passed half a bullet to one side. Now its centre.
  2. it threw the group's spread away. Now the fan opens around the line to the player.
The same two lines exist in the game's Python simulators, so those change with it and the data checks stay true.

Every edit must match exactly once, in every file, or nothing is written. Running it twice is harmless.
"""

import sys
from pathlib import Path

GML_FAN = "fan: (_frame.count > 1) ? (_member / (_frame.count - 1) - 0.5) * _frame.spread : 0,"
EDITS = {
    "game/scripts/pp_dodge_recipe/pp_dodge_recipe.gml": [
        ("        aim: _aims,\n",
         f"        aim: _aims,\n        {GML_FAN}   // degrees off the aim line, clockwise on screen\n"),
        ("        _dir = point_direction(_pt.x, _pt.y, _m.x, _m.y);\n",
         "        // Centre to centre, and the fan opens around that line. A GameMaker direction turns the other way, so minus.\n"
         "        _dir = point_direction(_pt.x + _ev.size * 0.5, _pt.y + _ev.size * 0.5, _m.x, _m.y) - _ev.fan;\n"),
    ],
    "tools/check_data.py": [
        ('                "index": member,\n',
         '                "index": member,\n'
         '                "fan": (member / (frame["count"] - 1) - 0.5) * frame["spread"] if frame["count"] > 1 else 0,\n'),
        ('            px, py = origin_point(event["origin"], rng, event["size"])\n',
         '            px, py = origin_point(event["origin"], rng, event["size"])\n'
         '            px, py = fit_spawn(px, py, event["size"], marker_x, marker_y)      # before the aim, as the GML does\n'),
        ('                direction += rng_range(rng, -event["jitter"], event["jitter"])\n'
         '            px, py = fit_spawn(px, py, event["size"], marker_x, marker_y)\n',
         '                direction += rng_range(rng, -event["jitter"], event["jitter"])\n'),
        ("                direction = point_direction(px, py, marker_x, marker_y)\n",
         '                half = event["size"] / 2\n'
         '                direction = point_direction(px + half, py + half, marker_x, marker_y) - event["fan"]\n'),
    ],
    "tools/sim_attack_fairness.py": [
        ('            px, py = cd.origin_point(fr["origin"], rng, fr["size"])\n',
         '            px, py = cd.origin_point(fr["origin"], rng, fr["size"])\n'
         '            px, py = cd.fit_spawn(px, py, fr["size"], mx, my)\n'),
        ('                d += cd.rng_range(rng, -fr["jitter_angle"], fr["jitter_angle"])\n'
         '            px, py = cd.fit_spawn(px, py, fr["size"], mx, my)\n',
         '                d += cd.rng_range(rng, -fr["jitter_angle"], fr["jitter_angle"])\n'),
        ("                d = cd.point_direction(px, py, mx, my)\n",
         '                fan = (e["index"] / (fr["count"] - 1) - 0.5) * fr["spread"] if fr["count"] > 1 else 0\n'
         '                half = fr["size"] / 2\n'
         "                d = cd.point_direction(px + half, py + half, mx, my) - fan\n"),
    ],
}


class FixError(Exception):
    pass


def fixed_text(name, text):
    """The text with its edits made, or the same text when they are already there."""
    done = [new in text for _, new in EDITS[name]]
    # An edit that only deletes a line leaves text an unfixed file also holds, so look at the ones that add something.
    adds = [d for d, (old, new) in zip(done, EDITS[name]) if len(new) > len(old)]
    if all(adds):
        return text
    if any(adds):
        raise FixError(f"{name}: only part of the fix is here")
    for old, new in EDITS[name]:
        if text.count(old) != 1:
            raise FixError(f"{name}: expected exactly one of\n{old}found {text.count(old)}")
        text = text.replace(old, new)
    return text


def fix(root, write=True):
    """Fix the checkout at root. Returns the names of the files that change. Windows line endings are kept."""
    changed = {}
    for name in EDITS:
        path = Path(root) / name
        if not path.is_file():
            raise FixError(f"{path}: not found. Give the folder that holds game/ and tools/")
        raw = path.read_bytes().decode("utf-8")
        ending = "\r\n" if "\r\n" in raw else "\n"
        text = raw.replace("\r\n", "\n")
        new = fixed_text(name, text)
        if new != text:
            changed[path] = new.replace("\n", ending).encode("utf-8")
    if write:
        for path, data in changed.items():
            path.write_bytes(data)
    return [p.relative_to(root).as_posix() for p in changed]


def main():
    args = [a for a in sys.argv[1:] if a != "--check"]
    if len(args) != 1:
        sys.exit(__doc__)
    check = "--check" in sys.argv
    try:
        names = fix(Path(args[0]), write=not check)
    except FixError as err:
        sys.exit(f"nothing was changed. {err}")
    for name in names:
        print(("would fix " if check else "fixed ") + name)
    if not names:
        print("aimed shots are already fixed here")


if __name__ == "__main__":
    main()
