"""Tests for the rebuilt gate.py, book.py, share.py and pre-commit hook.

Every test that touches git builds its own repository under tmp_path.
"""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

TOOLS_DIR = Path(__file__).resolve().parents[1] / "tools"


def git(repo, *args, check=True):
    proc = subprocess.run(
        ["git", *args],
        cwd=str(repo),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if check and proc.returncode != 0:
        raise AssertionError(
            "git " + " ".join(args) + " failed:\n" + proc.stdout + proc.stderr
        )
    return proc


def rev_parse(repo, rev="HEAD"):
    return git(repo, "rev-parse", rev).stdout.strip()


def run_gate(repo, *args, env=None):
    return subprocess.run(
        [sys.executable, str(Path(repo) / "tools" / "gate.py"), *args],
        cwd=str(repo),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        env=env,
    )


def run_tool(repo, name, *args):
    return subprocess.run(
        [sys.executable, str(Path(repo) / "tools" / name), *args],
        cwd=str(repo),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )


def sha256_of(path):
    data = Path(path).read_bytes()
    if not str(path).lower().endswith(
        (".png", ".gif", ".jpg", ".jpeg", ".ogg", ".wav", ".mp3", ".mp4", ".webm", ".zip", ".gz")
    ):
        data = data.replace(b"\r\n", b"\n")
    return hashlib.sha256(data).hexdigest()


def approve(repo, *files, words="yes, it is right"):
    proc = run_gate(repo, "yes", words, *files)
    assert proc.returncode == 0, proc.stdout + proc.stderr
    return proc


def bump_rebuild(repo, text="\nA new line about the change.\n"):
    path = Path(repo) / "REBUILD.md"
    path.write_text(path.read_text(encoding="utf-8") + text, encoding="utf-8")
    git(repo, "add", "REBUILD.md")


def write_message(repo, subject="save: one change", body="Body line."):
    path = Path(repo).parent / "message.txt"
    path.write_text(subject + "\n\n" + body + "\n", encoding="utf-8")
    return str(path)


def install_hook(repo, script, root_hooks=True):
    if root_hooks:
        hook = Path(repo) / ".git" / "hooks" / "pre-commit"
    else:
        hook = Path(repo) / "hooks" / "pre-commit"
    hook.parent.mkdir(parents=True, exist_ok=True)
    hook.write_text(script, encoding="utf-8")
    os.chmod(hook, 0o755)
    return hook


def gate_lines(output):
    return [line for line in output.splitlines() if line.strip()]


def assert_stage_order(output, stages):
    positions = []
    for stage in stages:
        marker = stage + " ok "
        index = output.find(marker)
        assert index != -1, "missing " + marker + " in:\n" + output
        positions.append(index)
    assert positions == sorted(positions), "stages out of order:\n" + output


@pytest.fixture
def repo(tmp_path):
    root = tmp_path / "proj"
    root.mkdir()
    git(root, "init", "-q")
    git(root, "config", "user.name", "Test User")
    git(root, "config", "user.email", "test@example.com")
    git(root, "config", "commit.gpgsign", "false")

    shutil.copytree(TOOLS_DIR, root / "tools")
    os.chmod(root / "tools" / "hooks" / "pre-commit", 0o755)

    (root / "REBUILD.md").write_text(
        "# How to rebuild this project from words\n\nIt started as one line.\n",
        encoding="utf-8",
    )
    (root / "signoff.json").write_text("[]\n", encoding="utf-8")
    (root / "audit.json").write_text(
        json.dumps({"unaudited_since": None, "audits": []}, indent=2) + "\n",
        encoding="utf-8",
    )
    (root / "patterns").mkdir()
    (root / "patterns" / "demo.json").write_text('{"step": 1}\n', encoding="utf-8")

    tests = root / "tests"
    tests.mkdir()
    (tests / "test_unit_smoke.py").write_text(
        "def test_unit_smoke():\n    assert 1 + 1 == 2\n", encoding="utf-8"
    )
    (tests / "test_web.py").write_text(
        "def test_web_smoke():\n    assert True\n", encoding="utf-8"
    )
    (tests / "test_proofs.py").write_text(
        "def test_proofs_smoke():\n    assert True\n", encoding="utf-8"
    )

    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "init")
    first = rev_parse(root, "HEAD")
    (root / "audit.json").write_text(
        json.dumps({"unaudited_since": first, "audits": []}, indent=2) + "\n",
        encoding="utf-8",
    )
    git(root, "add", "audit.json")
    git(root, "commit", "-q", "-m", "record the debt mark")
    return root


# ------------------------------------------------------------------ status


def test_status_initial(repo):
    proc = run_gate(repo, "status")
    assert proc.returncode == 0, proc.stdout + proc.stderr
    assert "gate status" in proc.stdout
    assert "debt: 0 / 1500 lines" in proc.stdout
    assert "signoffs: 0" in proc.stdout
    assert "audits: 0" in proc.stdout


def test_status_counts_committed_debt(repo):
    code = repo / "tools" / "extra.py"
    code.write_text("a = 1\nb = 2\nc = 3\nd = 4\n", encoding="utf-8")
    git(repo, "add", "tools/extra.py")
    git(repo, "commit", "-q", "-m", "four lines of code")
    proc = run_gate(repo, "status")
    assert proc.returncode == 0
    assert "debt: 4 / 1500 lines" in proc.stdout
    assert "tools/extra.py 4" in proc.stdout


# ------------------------------------------------------------------ yes


def test_yes_records_hash_and_stages_signoff(repo):
    pattern = repo / "patterns" / "demo.json"
    proc = approve(repo, "patterns/demo.json", words="yes, this pattern is good")
    assert "yes ok 1 file(s)" in proc.stdout
    entries = json.loads((repo / "signoff.json").read_text(encoding="utf-8"))
    assert len(entries) == 1
    entry = entries[0]
    assert entry["words"] == "yes, this pattern is good"
    assert entry["files"]["patterns/demo.json"] == sha256_of(pattern)
    assert set(entry) == {"date", "words", "files"}
    staged = git(repo, "diff", "--cached", "--name-only").stdout.splitlines()
    assert "signoff.json" in staged

    pattern.unlink()
    proc = approve(repo, "patterns/demo.json", words="remove that pattern")
    entries = json.loads((repo / "signoff.json").read_text(encoding="utf-8"))
    assert len(entries) == 2
    assert entries[1]["files"]["patterns/demo.json"] == "gone"


# ------------------------------------------------------------------ audit


def test_audit_rules_move_mark_only_when_valid(repo):
    root_mark = json.loads((repo / "audit.json").read_text(encoding="utf-8"))[
        "unaudited_since"
    ]
    work = repo / "tools" / "work.py"
    work.write_text("a = 1\nb = 2\n", encoding="utf-8")
    git(repo, "add", "tools/work.py")
    git(repo, "commit", "-q", "-m", "two lines of work")
    head = rev_parse(repo, "HEAD")

    bad = {
        "date": "2026-12-23",
        "by": "reviewer",
        "since": root_mark,
        "commit": head,
        "reviewed": 2,
        "planted": 0,
        "planted_found": 0,
        "found": 0,
        "fixed": "nothing",
    }
    proc = run_gate(repo, "audit", json.dumps(bad))
    assert proc.returncode == 0, proc.stdout + proc.stderr
    assert "mark unchanged" in proc.stdout
    state = json.loads((repo / "audit.json").read_text(encoding="utf-8"))
    assert state["unaudited_since"] == root_mark
    assert len(state["audits"]) == 1

    half_planted = dict(bad, planted=5, planted_found=2)
    proc = run_gate(repo, "audit", json.dumps(half_planted))
    assert proc.returncode == 0
    assert "mark unchanged" in proc.stdout
    state = json.loads((repo / "audit.json").read_text(encoding="utf-8"))
    assert state["unaudited_since"] == root_mark
    assert len(state["audits"]) == 2

    good = dict(bad, planted=5, planted_found=3, found=2, fixed="mended two")
    proc = run_gate(repo, "audit", json.dumps(good))
    assert proc.returncode == 0, proc.stdout + proc.stderr
    assert "audit ok mark " + root_mark[:12] + " -> " + head[:12] in proc.stdout
    state = json.loads((repo / "audit.json").read_text(encoding="utf-8"))
    assert state["unaudited_since"] == head
    assert len(state["audits"]) == 3
    assert state["audits"][-1]["fixed"] == "mended two"

    proc = run_gate(repo, "status")
    assert "debt: 0 / 1500 lines" in proc.stdout

    proc = run_gate(repo, "audit", "{not json")
    assert proc.returncode == 1
    assert "audit JSON is invalid" in proc.stdout


def test_audit_record_from_file_and_refuses_bad_counts(repo):
    root_mark = json.loads((repo / "audit.json").read_text(encoding="utf-8"))[
        "unaudited_since"
    ]
    record = {
        "date": "2026-12-23",
        "by": "reviewer",
        "since": root_mark,
        "commit": rev_parse(repo, "HEAD"),
        "reviewed": 1,
        "planted": 2,
        "planted_found": 3,
        "found": 1,
        "fixed": "",
    }
    path = Path(repo).parent / "audit-record.json"
    path.write_text(json.dumps(record), encoding="utf-8")
    proc = run_gate(repo, "audit", str(path))
    assert proc.returncode == 1
    assert "planted_found cannot exceed planted" in proc.stdout
    state = json.loads((repo / "audit.json").read_text(encoding="utf-8"))
    assert state["audits"] == []


# ------------------------------------------------------------------ save


def test_save_success_runs_all_stages_and_commits(repo):
    before = rev_parse(repo, "HEAD")

    (repo / "patterns" / "demo.json").write_text('{"step": 2}\n', encoding="utf-8")
    git(repo, "add", "patterns/demo.json")
    approve(repo, "patterns/demo.json", words="yes, that change is good")

    helper = repo / "tools" / "helper.py"
    helper.write_text("VALUE = 1\nOTHER = 2\n", encoding="utf-8")
    git(repo, "add", "tools/helper.py")

    bump_rebuild(repo, "\nStep 2 was saved after the owner said yes.\n")
    message = write_message(
        repo, "save: step two of the demo", "The owner approved the new pattern."
    )

    proc = run_gate(repo, "save", message)
    out = proc.stdout
    assert proc.returncode == 0, out + proc.stderr
    assert_stage_order(
        out,
        [
            "manual",
            "audit",
            "records",
            "unit",
            "integration",
            "proof",
            "commit",
        ],
    )
    assert "manual ok 1 seen file(s) approved" in out
    assert "audit ok debt 2 / 1500 lines" in out
    assert "records ok book ok" in out
    assert "unit ok 1 passed in 1 file(s)" in out
    assert "integration ok 1 passed in 1 file(s)" in out
    assert "proof ok 1 passed in 1 file(s)" in out
    assert "commit ok " in out
    assert "SAVED commit ok" not in out
    assert "SAVED " in out and "NOT SAVED" not in out

    after = rev_parse(repo, "HEAD")
    assert after != before
    subjects = git(repo, "log", "--format=%s", "-1").stdout.strip()
    assert subjects == "save: step two of the demo"
    bodies = git(repo, "log", "--format=%b", "-1").stdout
    assert "The owner approved the new pattern." in bodies
    files = git(repo, "show", "--name-only", "--format=", "HEAD").stdout.splitlines()
    assert "patterns/demo.json" in files
    assert "signoff.json" in files
    assert "REBUILD.md" in files
    assert "tools/helper.py" in files
    assert git(repo, "diff", "--cached", "--name-only").stdout.strip() == ""

    assert "log: " in out
    log_path = Path(out.split("log: ", 1)[1].splitlines()[0].strip())
    assert log_path.is_file()
    log_text = log_path.read_text(encoding="utf-8")
    assert "unit ok 1 passed" in log_text
    assert "SAVED " in log_text

    status = run_gate(repo, "status")
    assert status.returncode == 0
    assert "debt: 2 / 1500 lines" in status.stdout


def test_save_fails_when_seen_file_is_unapproved(repo):
    before = rev_parse(repo, "HEAD")
    (repo / "patterns" / "demo.json").write_text('{"step": 3}\n', encoding="utf-8")
    git(repo, "add", "patterns/demo.json")
    bump_rebuild(repo)
    message = write_message(repo)

    proc = run_gate(repo, "save", message)
    assert proc.returncode == 1
    assert "manual FAILED: unapproved seen files" in proc.stdout
    assert "NOT SAVED" in proc.stdout
    assert "audit ok" not in proc.stdout
    log_path = Path(proc.stdout.split("log: ", 1)[1].splitlines()[0].strip())
    assert log_path.is_file()
    assert rev_parse(repo, "HEAD") == before


def test_save_fails_when_debt_exceeds_limit(repo):
    before = rev_parse(repo, "HEAD")
    big = repo / "tools" / "big.py"
    big.write_text("x = 1\n" * 1501, encoding="utf-8")
    git(repo, "add", "tools/big.py")
    bump_rebuild(repo)
    message = write_message(repo)

    proc = run_gate(repo, "save", message)
    assert proc.returncode == 1
    assert "manual ok 0 seen file(s) approved" in proc.stdout
    assert "audit FAILED: debt 1501 lines exceeds limit 1500" in proc.stdout
    assert "NOT SAVED" in proc.stdout
    assert "records ok" not in proc.stdout
    log_path = Path(proc.stdout.split("log: ", 1)[1].splitlines()[0].strip())
    assert log_path.is_file()
    assert rev_parse(repo, "HEAD") == before


def test_save_fails_when_book_check_fails(repo):
    before = rev_parse(repo, "HEAD")
    (repo / "patterns" / "demo.json").write_text('{"step": 4}\n', encoding="utf-8")
    git(repo, "add", "patterns/demo.json")
    approve(repo, "patterns/demo.json")
    bump_rebuild(repo)
    (repo / "tools" / "book.py").write_text(
        "import sys\nprint('book check failed: broken on purpose', file=sys.stderr)\nsys.exit(1)\n",
        encoding="utf-8",
    )
    message = write_message(repo)

    proc = run_gate(repo, "save", message)
    assert proc.returncode == 1
    assert "manual ok" in proc.stdout
    assert "audit ok" in proc.stdout
    assert "records FAILED: book.py --check failed" in proc.stdout
    assert "broken on purpose" in proc.stdout
    assert "NOT SAVED" in proc.stdout
    assert "unit ok" not in proc.stdout
    log_path = Path(proc.stdout.split("log: ", 1)[1].splitlines()[0].strip())
    assert log_path.is_file()
    assert rev_parse(repo, "HEAD") == before


def test_save_records_requires_rebuild_md_to_gain_lines(repo):
    (repo / "patterns" / "demo.json").write_text('{"step": 5}\n', encoding="utf-8")
    git(repo, "add", "patterns/demo.json")
    approve(repo, "patterns/demo.json")
    message = write_message(repo)

    proc = run_gate(repo, "save", message)
    assert proc.returncode == 1
    assert "manual ok" in proc.stdout
    assert "audit ok" in proc.stdout
    assert "records FAILED" in proc.stdout
    assert "REBUILD.md" in proc.stdout
    assert "NOT SAVED" in proc.stdout
    assert "unit ok" not in proc.stdout


def test_save_records_requires_signoff_only_to_grow(repo):
    old_entry = {"date": "2026-01-01", "words": "old words", "files": {}}
    (repo / "signoff.json").write_text(
        json.dumps([old_entry], indent=2) + "\n", encoding="utf-8"
    )
    git(repo, "add", "signoff.json")
    git(repo, "commit", "-q", "-m", "earlier signoff")

    rewritten = {"date": "2026-01-01", "words": "rewritten words", "files": {}}
    (repo / "signoff.json").write_text(
        json.dumps([rewritten], indent=2) + "\n", encoding="utf-8"
    )
    git(repo, "add", "signoff.json")
    bump_rebuild(repo)
    message = write_message(repo)

    proc = run_gate(repo, "save", message)
    assert proc.returncode == 1
    assert "manual ok" in proc.stdout
    assert "audit ok" in proc.stdout
    assert "records FAILED: signoff.json only grew: earlier entries changed" in proc.stdout
    assert "NOT SAVED" in proc.stdout


def test_save_fails_at_unit(repo):
    before = rev_parse(repo, "HEAD")
    (repo / "patterns" / "demo.json").write_text('{"step": 6}\n', encoding="utf-8")
    git(repo, "add", "patterns/demo.json")
    approve(repo, "patterns/demo.json")
    bump_rebuild(repo)
    (repo / "tests" / "test_unit_smoke.py").write_text(
        "def test_unit_smoke():\n    assert False\n", encoding="utf-8"
    )
    git(repo, "add", "tests/test_unit_smoke.py")
    message = write_message(repo)

    proc = run_gate(repo, "save", message)
    assert proc.returncode == 1
    assert "records ok" in proc.stdout
    assert "unit FAILED: pytest exit 1" in proc.stdout
    assert "integration ok" not in proc.stdout
    assert "NOT SAVED" in proc.stdout
    log_path = Path(proc.stdout.split("log: ", 1)[1].splitlines()[0].strip())
    assert log_path.is_file()
    assert "assert False" in log_path.read_text(encoding="utf-8") or "failed" in log_path.read_text(encoding="utf-8")
    assert rev_parse(repo, "HEAD") == before


def test_save_fails_at_integration(repo):
    before = rev_parse(repo, "HEAD")
    (repo / "patterns" / "demo.json").write_text('{"step": 7}\n', encoding="utf-8")
    git(repo, "add", "patterns/demo.json")
    approve(repo, "patterns/demo.json")
    bump_rebuild(repo)
    (repo / "tests" / "test_web.py").write_text(
        "def test_web_smoke():\n    assert False\n", encoding="utf-8"
    )
    git(repo, "add", "tests/test_web.py")
    message = write_message(repo)

    proc = run_gate(repo, "save", message)
    assert proc.returncode == 1
    assert "unit ok" in proc.stdout
    assert "integration FAILED: pytest exit 1" in proc.stdout
    assert "proof ok" not in proc.stdout
    assert "NOT SAVED" in proc.stdout
    assert rev_parse(repo, "HEAD") == before


def test_save_fails_at_proof(repo):
    before = rev_parse(repo, "HEAD")
    (repo / "patterns" / "demo.json").write_text('{"step": 8}\n', encoding="utf-8")
    git(repo, "add", "patterns/demo.json")
    approve(repo, "patterns/demo.json")
    bump_rebuild(repo)
    (repo / "tests" / "test_proofs.py").write_text(
        "def test_proofs_smoke():\n    assert False\n", encoding="utf-8"
    )
    git(repo, "add", "tests/test_proofs.py")
    message = write_message(repo)

    proc = run_gate(repo, "save", message)
    assert proc.returncode == 1
    assert "unit ok" in proc.stdout
    assert "integration ok" in proc.stdout
    assert "proof FAILED: pytest exit 1" in proc.stdout
    assert "commit ok" not in proc.stdout
    assert "NOT SAVED" in proc.stdout
    assert rev_parse(repo, "HEAD") == before


def test_save_fails_at_commit(repo):
    before = rev_parse(repo, "HEAD")
    (repo / "patterns" / "demo.json").write_text('{"step": 9}\n', encoding="utf-8")
    git(repo, "add", "patterns/demo.json")
    approve(repo, "patterns/demo.json")
    bump_rebuild(repo)
    lock = repo / ".git" / "index.lock"
    lock.write_text("", encoding="utf-8")
    message = write_message(repo)
    try:
        proc = run_gate(repo, "save", message)
    finally:
        if lock.exists():
            lock.unlink()
    assert proc.returncode == 1
    assert "proof ok" in proc.stdout
    assert "commit FAILED" in proc.stdout
    assert "NOT SAVED" in proc.stdout
    log_path = Path(proc.stdout.split("log: ", 1)[1].splitlines()[0].strip())
    assert log_path.is_file()
    assert rev_parse(repo, "HEAD") == before


def test_save_refuses_nothing_staged(repo):
    before = rev_parse(repo, "HEAD")
    message = write_message(repo)
    proc = run_gate(repo, "save", message)
    assert proc.returncode == 1
    assert "start FAILED: nothing staged" in proc.stdout
    assert "NOT SAVED" in proc.stdout
    log_path = Path(proc.stdout.split("log: ", 1)[1].splitlines()[0].strip())
    assert log_path.is_file()
    assert rev_parse(repo, "HEAD") == before


def test_save_refuses_wrong_pp_home(repo):
    before = rev_parse(repo, "HEAD")
    git(repo, "config", "pp.home", str(Path(repo).parent / "somewhere-else"))
    (repo / "patterns" / "demo.json").write_text('{"step": 10}\n', encoding="utf-8")
    git(repo, "add", "patterns/demo.json")
    approve(repo, "patterns/demo.json")
    bump_rebuild(repo)
    message = write_message(repo)

    proc = run_gate(repo, "save", message)
    assert proc.returncode == 1
    assert "refused: this is not the folder the backups belong to" in proc.stdout
    assert "NOT SAVED" in proc.stdout
    log_path = Path(proc.stdout.split("log: ", 1)[1].splitlines()[0].strip())
    assert log_path.is_file()
    assert rev_parse(repo, "HEAD") == before


def test_save_refuses_missing_message_file(repo):
    (repo / "patterns" / "demo.json").write_text('{"step": 11}\n', encoding="utf-8")
    git(repo, "add", "patterns/demo.json")
    proc = run_gate(repo, "save", str(Path(repo).parent / "no-such-message.txt"))
    assert proc.returncode == 1
    assert "start FAILED: message file not found" in proc.stdout
    assert "NOT SAVED" in proc.stdout
    log_path = Path(proc.stdout.split("log: ", 1)[1].splitlines()[0].strip())
    assert log_path.is_file()


# ---------------------------------------------------------------- other tools


def test_book_check_standalone(repo):
    proc = run_tool(repo, "book.py", "--check")
    assert proc.returncode == 0, proc.stdout + proc.stderr
    assert "book ok:" in proc.stdout
    (repo / "audit.json").write_text("{broken", encoding="utf-8")
    proc = run_tool(repo, "book.py", "--check")
    assert proc.returncode == 1
    assert "audit.json is not valid JSON" in proc.stderr


def test_share_stub_runs(repo):
    proc = run_tool(repo, "share.py")
    assert proc.returncode == 0
    assert "share.py stub" in proc.stdout
    assert "Tests: 0 passed" in proc.stdout


def test_precommit_refuses_when_gate_is_missing(tmp_path):
    root = tmp_path / "hookrepo"
    root.mkdir()
    git(root, "init", "-q")
    git(root, "config", "user.name", "Test User")
    git(root, "config", "user.email", "test@example.com")
    hooks = root / "hooks"
    hooks.mkdir()
    shutil.copy(TOOLS_DIR / "hooks" / "pre-commit", hooks / "pre-commit")
    os.chmod(hooks / "pre-commit", 0o755)
    git(root, "config", "core.hooksPath", "hooks")

    (root / "notes.txt").write_text("first\n", encoding="utf-8")
    git(root, "add", "notes.txt")
    proc = git(root, "commit", "-m", "try without gate", check=False)
    assert proc.returncode != 0
    assert "pre-commit refused" in (proc.stdout + proc.stderr)
    assert "gate.py is missing" in (proc.stdout + proc.stderr)
    assert git(root, "rev-parse", "--verify", "HEAD", check=False).returncode != 0

    (root / "gate.py").write_text("# placeholder gate\n", encoding="utf-8")
    proc = git(root, "commit", "-m", "commit with gate present", check=False)
    assert proc.returncode == 0, proc.stdout + proc.stderr
    assert git(root, "log", "-1", "--format=%s").stdout.strip() == "commit with gate present"


def test_precommit_accepts_gate_in_tools(tmp_path):
    root = tmp_path / "hookrepo2"
    root.mkdir()
    git(root, "init", "-q")
    git(root, "config", "user.name", "Test User")
    git(root, "config", "user.email", "test@example.com")
    hooks = root / "hooks"
    hooks.mkdir()
    shutil.copy(TOOLS_DIR / "hooks" / "pre-commit", hooks / "pre-commit")
    os.chmod(hooks / "pre-commit", 0o755)
    git(root, "config", "core.hooksPath", "hooks")
    (root / "tools").mkdir()
    (root / "tools" / "gate.py").write_text("# placeholder gate\n", encoding="utf-8")
    (root / "notes.txt").write_text("first\n", encoding="utf-8")
    git(root, "add", "notes.txt")
    proc = git(root, "commit", "-m", "commit with tools/gate.py", check=False)
    assert proc.returncode == 0, proc.stdout + proc.stderr
