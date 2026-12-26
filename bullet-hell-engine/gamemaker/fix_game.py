"""Make three repairs in a checkout of the game. Run it on the real one:

    python bullet-hell-engine/gamemaker/fix_game.py PATH_TO_GAME           change the files
    python bullet-hell-engine/gamemaker/fix_game.py PATH_TO_GAME --check   only say what would change

The repairs, each an exact replacement that must match once in every file, or nothing is written:
  Talk.  pp_battle_act_apply gives the fight variable_clone(_r.pattern_pool), because an hp phase
         adds to that list and Morgan's grew in the data with every fight.
  Aim.   The aimed shot pair from fix_aim.py: pp_recipe_event gains its fan, pp_recipe_spawn aims
         centre to centre minus the fan, and tools/check_data.py and tools/sim_attack_fairness.py
         change the same way and push a spawn out before aiming.
  Wobble. In pp_arena_hazard_pos, sin becomes dsin, because the angle is in degrees.

Every edit must match exactly once, in every file, or nothing is written. Running it twice is harmless.
Line endings are kept, as in fix_aim.py, whose aim edits are reused here whole.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from gamemaker import fix_aim  # noqa: E402

EDITS = {name: list(edits) for name, edits in fix_aim.EDITS.items()}
EDITS["game/scripts/pp_battle_director/pp_battle_director.gml"] = [
    ('        if (variable_struct_exists(_r, "pattern_pool")) _battle.pattern_pool = _r.pattern_pool;\n',
     '        if (variable_struct_exists(_r, "pattern_pool")) _battle.pattern_pool = variable_clone(_r.pattern_pool);   // a clone: an hp phase adds to its pool\n'),
]
EDITS["game/scripts/pp_dodge_arena/pp_dodge_arena.gml"] = [
    ("    var _wob = sin(_hz.age * 360 / _hz.wobble_period) * _hz.wobble_amp;\n",
     "    var _wob = dsin(_hz.age * 360 / _hz.wobble_period) * _hz.wobble_amp;   // degrees, so dsin\n"),
]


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
        print("the three repairs are already here")


if __name__ == "__main__":
    main()
