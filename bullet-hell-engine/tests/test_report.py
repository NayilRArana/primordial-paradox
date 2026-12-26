"""report.py --check against temp milestone files."""

import subprocess
import sys
from pathlib import Path

ENGINE = Path(__file__).resolve().parent.parent
REPORT = ENGINE / "report.py"


def correct_text():
    return """# Section 1. Task Description

**Milestone 1: A small correct report**

## 1. Background

The engine needed a clear report shape.
Owners read these reports at milestones.

## 2. What we got done

- Integer maths landed first.
- The recipe loader landed next.
- The arena landed after that.
- Details live in `report.py` today.

## 3. Carried over to the next milestone

- Smarter bullets came next.
- The owner carried the rest over.

# Section 2. How we judged that the task was complete

**Question**

Was the maths exact and whole?

**How we judged it**

Tests covered each stated rule.

**How you can check**

Run the fixed maths test file.

---

**Question**

Did the loader refuse bad fields?

**How we judged it**

Each bad field raised a named refusal.

**How you can check**

Run the recipe test file.

---

**Question**

Did the arena match the port?

**How we judged it**

Parity tests compared both sides.

**How you can check**

Run the parity test file.
"""


def run_check(tmp_path, text, name="MILESTONE-1.md"):
    target = tmp_path / name
    target.write_text(text, encoding="utf-8")
    return subprocess.run(
        [sys.executable, str(REPORT), "--check", str(target)],
        capture_output=True, text=True, cwd=str(ENGINE))


def test_correct_report_passes(tmp_path):
    done = run_check(tmp_path, correct_text())
    assert done.returncode == 0, done.stdout + done.stderr


def test_long_dash_refused(tmp_path):
    text = correct_text().replace("clear report shape.", "clear report shape" + chr(0x2014) + " today.")
    done = run_check(tmp_path, text)
    assert done.returncode == 1
    assert "long dash" in done.stdout + done.stderr


def test_long_sentence_refused(tmp_path):
    long_sentence = " ".join(["word"] * 40) + "."
    text = correct_text().replace("Owners read these reports at milestones.",
                                  "Owners read these reports at milestones. " + long_sentence)
    done = run_check(tmp_path, text)
    assert done.returncode == 1
    assert "sentence" in done.stdout + done.stderr


def test_missing_section_refused(tmp_path):
    text = correct_text().replace("## 1. Background\n", "")
    done = run_check(tmp_path, text)
    assert done.returncode == 1
    assert "Background" in done.stdout + done.stderr


def test_over_word_limit_refused(tmp_path):
    filler = " ".join(["Short filler sentence."] * 320)
    text = correct_text().replace("Owners read these reports at milestones.",
                                  "Owners read these reports at milestones. " + filler)
    done = run_check(tmp_path, text)
    assert done.returncode == 1
    assert "word count" in done.stdout + done.stderr
