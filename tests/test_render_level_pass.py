"""render_level_pass: the renderer names the real place on every frame (source text check, no image work)."""
import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def test_renderer_captions_carry_the_osm_credit():
    src = open(os.path.join(ROOT, "tools", "render_level_pass.py"), encoding="utf-8").read()
    assert "OpenStreetMap contributors ODbL" in src and "Town Quay" in src
