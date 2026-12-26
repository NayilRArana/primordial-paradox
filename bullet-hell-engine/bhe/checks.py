"""Which patterns need the fuller engine, and what is wrong with a recipe.

needs_engine takes a recipe dict as read from a patterns file, or a compiled Pattern. It is true when a frame
uses warn, moves, fade, unseen or echo, or when the pattern has an actor, a mode past free, lines or shifts.
problems takes a recipe dict and returns the loader's refusals as a list, empty when it compiles.
"""

from .recipe import RecipeError, compile_pattern


def needs_engine(raw):
    if isinstance(raw, dict):
        if raw.get("actor") is not None or raw.get("shifts"):
            return True
        mode = raw.get("mode", "free")
        if mode != "free" or "lines" in raw:
            return True
        return any(frame.get("warn") or frame.get("moves") or frame.get("fade") or frame.get("unseen")
                   or frame.get("echo") for frame in raw.get("frames", []))
    if getattr(raw, "actor", None) is not None or getattr(raw, "shifts", ()):
        return True
    if getattr(raw, "mode", 0) or getattr(raw, "lines", None) is not None and getattr(raw, "mode", 0) == 2:
        return True
    if getattr(raw, "echo_specs", ()):
        return True
    return any(getattr(ev, "warn", 0) or getattr(ev, "program", ()) or getattr(ev, "fade", ())
               or getattr(ev, "unseen", ()) or getattr(ev, "echo", ()) for ev in getattr(raw, "events", ()))


def problems(raw):
    try:
        compile_pattern(raw)
    except RecipeError as err:
        return [str(err)]
    return []
