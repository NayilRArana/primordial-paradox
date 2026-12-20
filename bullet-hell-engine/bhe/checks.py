"""Which patterns need the warn and moves engine, and what is wrong with a recipe.

needs_engine takes a recipe dict as read from a patterns file, or a compiled Pattern. It is true when any frame
uses warn or moves. problems takes a recipe dict and returns the loader's refusals as a list, empty when it compiles.
"""

from .recipe import RecipeError, compile_pattern


def needs_engine(raw):
    if isinstance(raw, dict):
        return any(frame.get("warn") or frame.get("moves") for frame in raw.get("frames", []))
    return any(getattr(ev, "warn", 0) or getattr(ev, "program", ()) for ev in getattr(raw, "events", ()))


def problems(raw):
    try:
        compile_pattern(raw)
    except RecipeError as err:
        return [str(err)]
    return []
