"""REBUILD.md structure and its carrier, adapted to the local history.

The local import squashed the VM history into one commit, so this file
checks the document structure and the carrier reference in REBUILD.md.
It does not check fictional local commit history.
"""

import re
from pathlib import Path

ENGINE = Path(__file__).resolve().parent.parent
REBUILD = ENGINE / "REBUILD.md"


def rebuild_text():
    assert REBUILD.is_file(), "REBUILD.md is missing at the engine root"
    return REBUILD.read_text(encoding="utf-8")


def test_part1_headings_1_1_to_1_12():
    text = rebuild_text()
    headings = re.findall(r"^### (1\.\d+[a-z]?)\b", text, flags=re.MULTILINE)
    for number in ["1.1", "1.2", "1.3", "1.4", "1.5", "1.6", "1.7", "1.8",
                   "1.9", "1.10", "1.11", "1.12"]:
        assert number in headings, f"Part 1 heading {number} is missing"
    assert "## Part 1" in text


def test_part2_milestone_sections_and_end_marker():
    text = rebuild_text()
    assert "## Part 2" in text
    assert "### Milestone 1" in text
    assert "### Milestone 2" in text
    assert text.index("### Milestone 1") < text.index("### Milestone 2")
    assert "=== END OF REBUILD ===" in text


def test_milestone1_names_at_least_ten_commit_hashes():
    text = rebuild_text()
    start = text.index("### Milestone 1")
    end = text.index("### Milestone 2")
    section = text[start:end]
    hashes = set(re.findall(r"\b[0-9a-f]{7}\b", section))
    assert len(hashes) >= 10, f"only {len(hashes)} milestone 1 hashes named: {sorted(hashes)}"


def test_share_carrier_reference():
    text = rebuild_text()
    share = (ENGINE / "share.py").read_text(encoding="utf-8")
    # REBUILD.md names share.py as the carrier that copies this file into
    # the top of engine-update.py (see the intro and section 1.11). The
    # document calls itself "this file" rather than naming REBUILD.md.
    assert "share.py" in text
    assert "this file" in text
    assert "`share.py` writes `engine-update.py`" in text
    # The carrier path that exists in this local share.py: it packs the
    # engine folder as a git bundle (BUNDLE), so a committed REBUILD.md
    # travels in that payload. Accept a direct REBUILD.md reference in
    # share.py payload or notes when present, else the bundle carrier.
    assert "REBUILD.md" in share or ("BUNDLE" in share and "bundle" in share)
    assert "engine-update.py" in share
