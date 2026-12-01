"""Hard gate (2026-12-01): every id one data file points at exists in the file that owns it.

The chain is enemies -> patterns, sprites, dialogue, items; encounters -> enemies, dialogue, scenes,
flags, music; maps -> maps and spawns, scenes, dialogue, encounters, flags, shops; scenes -> maps,
dialogue, flags, encounters, actors; items, powers, shop, party. See tools/audit_xref.py.
"""

import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))

import audit_xref  # noqa: E402


def test_every_referenced_id_exists():
    errors, _warnings = audit_xref.run()
    assert not errors, "dead references:\n" + "\n".join(errors[:40])


def test_checker_catches_a_dead_reference(monkeypatch):
    """The gate is only worth something if it fails on a planted bad id."""
    real = audit_xref._rows

    def broken(rel, key):
        rows = real(rel, key)
        if rel == "data/encounters/all.json":
            rows = [dict(r) for r in rows]
            rows[0]["enemies"] = ["no_such_enemy_zzz"]
        return rows

    monkeypatch.setattr(audit_xref, "_rows", broken)
    errors, _ = audit_xref.run()
    assert any("no_such_enemy_zzz" in e for e in errors)


def test_every_gml_pp_call_names_a_defined_function_with_a_legal_argument_count():
    import audit_gml_calls
    problems, count = audit_gml_calls.run()
    assert count > 500
    assert not problems, "\n".join(problems[:30])
