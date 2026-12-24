#!/usr/bin/env python3
"""gate.py: the one way to save work, rebuilt from the rebuild book.

Subcommands:
  save MESSAGE_FILE   run the checks in order, then commit
  status              show debt, the audit mark, signoffs and audits
  audit JSON          record an audit (a JSON file path or inline JSON)
  yes WORDS FILE...   approve files as the owner

The save checks run in this order and print one "X ok ..." line each:
  manual, audit, records, unit, integration, proof, commit
On any failure save prints the failing stage, NOT SAVED, and a log path.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import traceback
from datetime import date, datetime
from pathlib import Path

DEBT_LIMIT = 1500

CODE_SUFFIXES = (".py", ".gml", ".js", ".html")

SEEN_PREFIXES = (
    "patterns/",
    "enemies/",
    "art/",
    "gamemaker/art/",
    "sound/",
    "web/",
    "fights/",
)
SEEN_NAMES = ("bhe_vectors.json",)
SEEN_SUFFIXES = (".png", ".ogg", ".wav")

BINARY_SUFFIXES = (
    ".png",
    ".gif",
    ".jpg",
    ".jpeg",
    ".ogg",
    ".wav",
    ".mp3",
    ".mp4",
    ".webm",
    ".zip",
    ".gz",
)

INTEGRATION_TESTS = {
    "test_web.py",
    "test_fights.py",
    "test_show.py",
    "test_book.py",
    "test_share.py",
    "test_reproduce.py",
    "test_game_data.py",
    "test_sound.py",
    "test_music.py",
    "test_pad.py",
}
PROOF_TESTS = {
    "test_proofs.py",
    "test_replay.py",
    "test_portability.py",
}


class GateError(Exception):
    """A condition that stops the command."""


class StageFail(Exception):
    """A save check that failed."""


def run(cmd, cwd=None, env=None, input_text=None, timeout=None):
    return subprocess.run(
        cmd,
        cwd=str(cwd) if cwd is not None else None,
        env=env,
        input=input_text,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=timeout,
    )


def git(repo, *args, check=True, env=None, input_text=None):
    proc = run(["git", *args], cwd=repo, env=env, input_text=input_text)
    if check and proc.returncode != 0:
        detail = (proc.stderr.strip() or proc.stdout.strip() or "no output")
        raise GateError("git " + " ".join(args) + ": " + detail)
    return proc


def git_bytes(repo, args):
    proc = subprocess.run(["git", *args], cwd=str(repo), capture_output=True)
    if proc.returncode != 0:
        return None
    return proc.stdout


def find_repo(start=None):
    start = Path(start) if start is not None else Path.cwd()
    proc = run(["git", "rev-parse", "--show-toplevel"], cwd=start)
    if proc.returncode != 0:
        return None
    text = proc.stdout.strip()
    if not text:
        return None
    return Path(text).resolve()


def find_tool(repo, name):
    here = Path(__file__).resolve().parent / name
    if here.is_file():
        return here
    for candidate in (repo / name, repo / "tools" / name):
        if candidate.is_file():
            return candidate
    return None


def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def sha256_file(path):
    return sha256_bytes(Path(path).read_bytes())


def is_binary_path(path):
    return str(path).lower().endswith(BINARY_SUFFIXES)


def content_sha256(data, path):
    """Hash content as the repository stores it: text uses LF line endings."""
    if not is_binary_path(path):
        data = data.replace(b"\r\n", b"\n")
    return sha256_bytes(data)


def is_code_path(path):
    p = path.replace("\\", "/")
    return p.lower().endswith(CODE_SUFFIXES) or p.startswith("hooks/")


def is_seen_path(path):
    p = path.replace("\\", "/")
    return (
        p.startswith(SEEN_PREFIXES)
        or p in SEEN_NAMES
        or p.lower().endswith(SEEN_SUFFIXES)
    )


def index_bytes(repo, path):
    proc = subprocess.run(
        ["git", "show", ":" + path], cwd=str(repo), capture_output=True
    )
    if proc.returncode != 0:
        return None
    return proc.stdout


def rev_bytes(repo, rev, path):
    proc = subprocess.run(
        ["git", "show", rev + ":" + path], cwd=str(repo), capture_output=True
    )
    if proc.returncode != 0:
        return None
    return proc.stdout


def staged_paths(repo):
    out = git(
        repo,
        "diff",
        "--cached",
        "--name-only",
        "-z",
        "--no-renames",
        "--diff-filter=ACMRD",
    ).stdout
    return [p for p in out.split("\0") if p]


def read_json_worktree(repo, name, default=None):
    path = repo / name
    if not path.is_file():
        return default
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (ValueError, OSError) as exc:
        raise GateError(name + ": invalid JSON: " + str(exc))


def read_json_head(repo, name, default=None):
    data = rev_bytes(repo, "HEAD", name)
    if data is None:
        return default
    try:
        return json.loads(data.decode("utf-8"))
    except ValueError as exc:
        raise GateError("HEAD:" + name + ": invalid JSON: " + str(exc))


def read_json_index_or_worktree(repo, name, default=None):
    data = index_bytes(repo, name)
    if data is not None:
        try:
            return json.loads(data.decode("utf-8"))
        except ValueError as exc:
            raise GateError("staged " + name + ": invalid JSON: " + str(exc))
    return read_json_worktree(repo, name, default)


def first_commit(repo):
    proc = git(repo, "rev-list", "--max-parents=0", "HEAD", check=False)
    if proc.returncode != 0 or not proc.stdout.strip():
        raise GateError("repository has no commits")
    return proc.stdout.strip().splitlines()[0].strip()


def resolve_commit(repo, ref):
    if not isinstance(ref, str) or not ref.strip():
        return None
    proc = git(repo, "rev-parse", "--verify", ref + "^{commit}", check=False)
    if proc.returncode != 0:
        return None
    return proc.stdout.strip()


def audit_mark(repo, audit):
    mark = audit.get("unaudited_since") if isinstance(audit, dict) else None
    if mark:
        resolved = resolve_commit(repo, mark)
        if resolved:
            return resolved
        raise GateError("audit.json: unaudited_since is not a commit: " + str(mark))
    return first_commit(repo)


def numstat_lines(repo, args):
    out = git(repo, "diff", "--numstat", "-z", "--no-renames", *args).stdout
    total = 0
    files = []
    for record in out.split("\0"):
        if not record:
            continue
        parts = record.split("\t")
        if len(parts) < 3:
            continue
        added, deleted, path = parts[0], parts[1], parts[2]
        if added == "-" or deleted == "-":
            continue
        if not is_code_path(path):
            continue
        n = int(added) + int(deleted)
        total += n
        files.append((path, n))
    return total, files


def committed_debt(repo, mark):
    return numstat_lines(repo, [mark, "HEAD"])


def staged_debt(repo, mark):
    return numstat_lines(repo, ["--cached", mark])


def load_signoffs(repo):
    data = read_json_worktree(repo, "signoff.json", default=[])
    if data is None:
        return []
    if not isinstance(data, list):
        raise GateError("signoff.json: expected a list of yes entries")
    return data


def approvals_from_signoffs(entries):
    approvals = {}
    for entry in entries:
        if not isinstance(entry, dict):
            continue
        files = entry.get("files")
        if not isinstance(files, dict):
            continue
        for path, value in files.items():
            approvals[path.replace("\\", "/")] = value
    return approvals


# ---------------------------------------------------------------- save checks


def check_manual(repo, log):
    entries = read_json_index_or_worktree(repo, "signoff.json", default=[])
    if not isinstance(entries, list):
        raise StageFail("signoff.json is not a list of yes entries")
    approvals = approvals_from_signoffs(entries)
    seen = []
    problems = []
    for path in staged_paths(repo):
        if not is_seen_path(path):
            continue
        seen.append(path)
        content = index_bytes(repo, path)
        approved = approvals.get(path)
        if content is None:
            if approved != "gone":
                problems.append(path + ": staged deletion has no yes (gone)")
            continue
        actual = content_sha256(content, path)
        if approved != actual:
            problems.append(
                path + ": staged content has no matching yes (" + actual[:12] + ")"
            )
    if problems:
        raise StageFail("unapproved seen files: " + "; ".join(problems))
    log("seen staged files: " + (", ".join(seen) if seen else "none"))
    return str(len(seen)) + " seen file(s) approved"


def check_audit(repo, log):
    audit = read_json_index_or_worktree(repo, "audit.json", default={})
    if not isinstance(audit, dict):
        raise StageFail("audit.json is not an object")
    audits = audit.get("audits", [])
    if not isinstance(audits, list):
        raise StageFail("audit.json: audits is not a list")

    old = read_json_head(repo, "audit.json", default=None)
    new_staged = index_bytes(repo, "audit.json") is not None
    if old is not None and new_staged:
        old_audits = old.get("audits", []) if isinstance(old, dict) else []
        if not isinstance(old_audits, list) or audits[: len(old_audits)] != old_audits:
            raise StageFail("audit.json was rewritten: audits are append only")

    mark = audit_mark(repo, audit)
    debt, files = staged_debt(repo, mark)
    for path, n in files:
        log("debt file: " + path + " " + str(n))
    log("debt from " + mark[:12] + ": " + str(debt) + " / " + str(DEBT_LIMIT))

    code_in_change = any(is_code_path(p) for p in staged_paths(repo))
    if not code_in_change:
        return "no code in this change (debt " + str(debt) + " / " + str(DEBT_LIMIT) + ")"
    if debt > DEBT_LIMIT:
        raise StageFail(
            "debt " + str(debt) + " lines exceeds limit " + str(DEBT_LIMIT)
        )
    return "debt " + str(debt) + " / " + str(DEBT_LIMIT) + " lines"


def check_records(repo, log):
    book = find_tool(repo, "book.py")
    if book is None:
        raise StageFail("book.py not found")
    proc = run([sys.executable, str(book), "--check"], cwd=repo)
    log("book.py --check output:\n" + (proc.stdout or "") + (proc.stderr or ""))
    if proc.returncode != 0:
        tail = (proc.stderr.strip() or proc.stdout.strip()).splitlines()
        detail = tail[-1] if tail else "exit " + str(proc.returncode)
        raise StageFail("book.py --check failed: " + detail)

    if index_bytes(repo, "REBUILD.md") is None:
        raise StageFail("REBUILD.md is not staged")
    proc = git(
        repo,
        "diff",
        "--cached",
        "--numstat",
        "--no-renames",
        "HEAD",
        "--",
        "REBUILD.md",
    )
    added = 0
    for line in proc.stdout.splitlines():
        parts = line.split("\t")
        if len(parts) >= 3 and parts[0].isdigit():
            added += int(parts[0])
    log("REBUILD.md added lines: " + str(added))
    if added < 1:
        raise StageFail("REBUILD.md gains no lines")

    old_signoff = read_json_head(repo, "signoff.json", default=[])
    if old_signoff is None:
        old_signoff = []
    new_signoff = read_json_index_or_worktree(repo, "signoff.json", default=[])
    if not isinstance(old_signoff, list) or not isinstance(new_signoff, list):
        raise StageFail("signoff.json is not a list of yes entries")
    if len(new_signoff) < len(old_signoff):
        raise StageFail("signoff.json only grew: entries were removed")
    if new_signoff[: len(old_signoff)] != old_signoff:
        raise StageFail("signoff.json only grew: earlier entries changed")
    grew = len(new_signoff) - len(old_signoff)
    log("signoff.json grew by " + str(grew) + " entry(ies)")
    return "book ok, REBUILD.md +" + str(added) + " line(s), signoff +" + str(grew)


def list_test_names(repo):
    tests_dir = repo / "tests"
    if not tests_dir.is_dir():
        return []
    return sorted(p.name for p in tests_dir.glob("test_*.py") if p.is_file())


def run_pytest_stage(repo, names, label, log):
    if not names:
        raise StageFail("no " + label + " test files found under tests/")
    paths = ["tests/" + name for name in names]
    env = os.environ.copy()
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    cmd = [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", *paths]
    log("pytest " + label + ": " + " ".join(paths))
    try:
        proc = run(cmd, cwd=repo, env=env, timeout=900)
    except subprocess.TimeoutExpired:
        raise StageFail("pytest timed out after 900 seconds")
    output = (proc.stdout or "") + (proc.stderr or "")
    log(output)
    summary = ""
    for line in reversed(output.strip().splitlines()):
        if line.strip():
            summary = line.strip()
            break
    if proc.returncode != 0:
        raise StageFail("pytest exit " + str(proc.returncode) + ": " + summary)
    if re.search(r"\d+ skipped", output) or re.search(r"\d+ deselected", output):
        raise StageFail("tests were skipped or deselected: " + summary)
    match = re.search(r"(\d+) passed", output)
    passed = int(match.group(1)) if match else 0
    if passed < 1:
        raise StageFail("no tests passed: " + summary)
    return str(passed) + " passed in " + str(len(names)) + " file(s)"


def check_unit(repo, log):
    all_names = list_test_names(repo)
    names = [
        n for n in all_names if n not in INTEGRATION_TESTS and n not in PROOF_TESTS
    ]
    return run_pytest_stage(repo, names, "unit", log)


def check_integration(repo, log):
    names = [n for n in list_test_names(repo) if n in INTEGRATION_TESTS]
    return run_pytest_stage(repo, names, "integration", log)


def check_proof(repo, log):
    names = [n for n in list_test_names(repo) if n in PROOF_TESTS]
    summary = run_pytest_stage(repo, names, "proof", log)
    bhe_main = repo / "bhe" / "__main__.py"
    bhe_prove = repo / "bhe" / "prove.py"
    if bhe_main.is_file() or bhe_prove.is_file():
        proc = run([sys.executable, "-m", "bhe", "prove", "--check"], cwd=repo)
        log("bhe prove --check:\n" + (proc.stdout or "") + (proc.stderr or ""))
        if proc.returncode != 0:
            raise StageFail("bhe prove --check exit " + str(proc.returncode))
        summary += ", bhe prove ok"
    else:
        log("bhe prove --check skipped: no bhe engine in this repository")
    return summary


def check_commit(repo, message_path, log):
    env = os.environ.copy()
    env["PP_GATE_INNER"] = "1"
    env["GIT_EDITOR"] = "true"
    log("git commit -F " + str(message_path))
    proc = run(["git", "commit", "-F", str(message_path)], cwd=repo, env=env)
    log((proc.stdout or "") + (proc.stderr or ""))
    if proc.returncode != 0:
        tail = (proc.stderr.strip() or proc.stdout.strip()).splitlines()
        detail = tail[-1] if tail else "exit " + str(proc.returncode)
        raise StageFail("git commit failed: " + detail)
    sha = git(repo, "rev-parse", "HEAD").stdout.strip()
    subject = git(repo, "log", "-1", "--format=%s").stdout.strip()
    return sha[:12] + " " + subject


# ------------------------------------------------------------------ commands


def cmd_save(args):
    cwd = Path.cwd()
    repo = find_repo(cwd)
    base = repo if repo is not None else cwd
    log_dir = base / "pp-gate-log"
    log_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    log_path = log_dir / ("save-" + stamp + ".log")
    lines = []

    def log(text):
        lines.append(str(text))
        log_path.write_text("\n".join(lines) + "\n", encoding="utf-8")

    log("gate.py save started " + datetime.now().isoformat(timespec="seconds"))
    log("repo: " + str(base))

    def fail(stage, message):
        log(stage + " FAILED: " + message)
        print(stage + " FAILED: " + message)
        print("NOT SAVED")
        print("log: " + str(log_path))
        return 1

    if repo is None:
        return fail("start", "not a git repository")

    home_proc = git(repo, "config", "--get", "pp.home", check=False)
    home = home_proc.stdout.strip()
    if home:
        try:
            same = Path(home).expanduser().resolve() == repo
        except OSError:
            same = False
        if not same:
            log("pp.home is " + home)
            return fail(
                "start",
                "refused: this is not the folder the backups belong to "
                "(pp.home is " + home + ")",
            )

    staged = staged_paths(repo)
    log("staged files: " + (", ".join(staged) if staged else "none"))
    if not staged:
        return fail("start", "nothing staged; git add the files first")

    message_path = Path(args.message_file)
    if not message_path.is_absolute():
        message_path = (cwd / message_path).resolve()
    if not message_path.is_file():
        return fail("start", "message file not found: " + str(message_path))
    try:
        message_text = message_path.read_text(encoding="utf-8")
    except OSError as exc:
        return fail("start", "message file cannot be read: " + str(exc))
    if not message_text.strip():
        return fail("start", "message file is empty: " + str(message_path))
    subject = message_text.strip().splitlines()[0].strip()
    log("message subject: " + subject)

    stages = [
        ("manual", lambda: check_manual(repo, log)),
        ("audit", lambda: check_audit(repo, log)),
        ("records", lambda: check_records(repo, log)),
        ("unit", lambda: check_unit(repo, log)),
        ("integration", lambda: check_integration(repo, log)),
        ("proof", lambda: check_proof(repo, log)),
        ("commit", lambda: check_commit(repo, message_path, log)),
    ]
    commit_summary = ""
    for name, fn in stages:
        try:
            summary = fn()
        except StageFail as exc:
            return fail(name, str(exc))
        except Exception as exc:  # noqa: BLE001 - report any unexpected failure
            log(traceback.format_exc())
            return fail(name, "error: " + str(exc))
        log(name + " ok " + summary)
        print(name + " ok " + summary)
        if name == "commit":
            commit_summary = summary

    log("SAVED " + commit_summary)
    print("SAVED " + commit_summary)
    print("log: " + str(log_path))
    return 0


def cmd_status(args):
    repo = find_repo()
    if repo is None:
        print("gate status: not a git repository")
        return 1
    audit = read_json_worktree(repo, "audit.json", default={})
    if not isinstance(audit, dict):
        audit = {}
    mark = audit_mark(repo, audit)
    debt, files = committed_debt(repo, mark)
    staged, _ = staged_debt(repo, mark)
    head = git(repo, "rev-parse", "HEAD").stdout.strip()
    subject = git(repo, "log", "-1", "--format=%s").stdout.strip()
    signoffs = load_signoffs(repo)
    audits = audit.get("audits", [])
    if not isinstance(audits, list):
        audits = []
    print("gate status")
    print("repo: " + str(repo))
    print("head: " + head[:12] + " " + subject)
    print("debt: " + str(debt) + " / " + str(DEBT_LIMIT) + " lines since " + mark[:12])
    print("staged debt: " + str(staged) + " lines")
    for path, n in files:
        print("  " + path + " " + str(n))
    print("signoffs: " + str(len(signoffs)))
    print("audits: " + str(len(audits)))
    if debt >= DEBT_LIMIT:
        print("review due: debt is at or over the limit")
    return 0


def _read_audit_argument(raw):
    path = Path(raw)
    if path.is_file():
        text = path.read_text(encoding="utf-8")
    else:
        text = raw
    try:
        record = json.loads(text)
    except ValueError as exc:
        raise GateError("audit JSON is invalid: " + str(exc))
    if not isinstance(record, dict):
        raise GateError("audit JSON must be an object")
    return record


def cmd_audit(args):
    repo = find_repo()
    if repo is None:
        print("gate audit: not a git repository")
        return 1
    record = _read_audit_argument(args.json)

    for key in ("date", "by", "since", "commit", "reviewed", "planted", "planted_found", "found"):
        if key not in record:
            print("audit refused: missing key " + key)
            return 1
    for key in ("date", "by"):
        if not isinstance(record[key], str) or not record[key].strip():
            print("audit refused: " + key + " must be a non-empty string")
            return 1
    since = resolve_commit(repo, record["since"])
    if since is None:
        print("audit refused: since is not a commit: " + str(record["since"]))
        return 1
    commit = resolve_commit(repo, record["commit"])
    if commit is None:
        print("audit refused: commit is not a commit: " + str(record["commit"]))
        return 1
    try:
        reviewed = int(record["reviewed"])
        planted = int(record["planted"])
        planted_found = int(record["planted_found"])
        found = int(record["found"])
    except (TypeError, ValueError):
        print("audit refused: reviewed, planted, planted_found and found must be integers")
        return 1
    if reviewed < 0 or planted < 0 or found < 0 or planted_found < 0:
        print("audit refused: counts cannot be negative")
        return 1
    if planted_found > planted:
        print("audit refused: planted_found cannot exceed planted")
        return 1

    audit = read_json_worktree(repo, "audit.json", default={})
    if not isinstance(audit, dict):
        print("audit refused: audit.json is not an object")
        return 1
    audits = audit.get("audits", [])
    if not isinstance(audits, list):
        print("audit refused: audit.json audits is not a list")
        return 1
    mark = audit_mark(repo, audit)

    entry = {
        "date": record["date"],
        "by": record["by"],
        "since": since,
        "commit": commit,
        "reviewed": reviewed,
        "planted": planted,
        "planted_found": planted_found,
        "found": found,
        "fixed": record.get("fixed", ""),
    }
    audits.append(entry)
    audit["audits"] = audits
    if not audit.get("unaudited_since"):
        audit["unaudited_since"] = mark

    reasons = []
    since_ok = git(repo, "merge-base", "--is-ancestor", since, mark, check=False).returncode == 0
    if not since_ok:
        reasons.append("since is after the mark")
    planted_ok = planted >= 1 and planted_found * 2 >= planted
    if not planted_ok:
        reasons.append("planted faults missing or fewer than half found")
    commit_ok = git(repo, "merge-base", "--is-ancestor", commit, "HEAD", check=False).returncode == 0
    if not commit_ok:
        reasons.append("commit is not in history")
    order_ok = git(repo, "merge-base", "--is-ancestor", since, commit, check=False).returncode == 0
    if not order_ok:
        reasons.append("commit is before since")

    moved = False
    if not reasons:
        audit["unaudited_since"] = commit
        moved = True
    (repo / "audit.json").write_text(
        json.dumps(audit, indent=2) + "\n", encoding="utf-8"
    )
    git(repo, "add", "audit.json", check=False)
    if moved:
        print("audit ok mark " + mark[:12] + " -> " + commit[:12])
    else:
        print("audit ok recorded; mark unchanged (" + "; ".join(reasons) + ")")
    return 0


def cmd_yes(args):
    if not args.words or not args.words.strip():
        print("yes refused: words are empty")
        return 1
    repo = find_repo() or Path.cwd().resolve()
    entries = read_json_worktree(repo, "signoff.json", default=[])
    if not isinstance(entries, list):
        print("yes refused: signoff.json is not a list of yes entries")
        return 1
    files = {}
    for raw in args.files:
        path = Path(raw)
        if not path.is_absolute():
            path = (Path.cwd() / path).resolve()
        try:
            rel = path.relative_to(repo).as_posix()
        except ValueError:
            rel = raw.replace("\\", "/")
        if path.is_file():
            files[rel] = content_sha256(path.read_bytes(), rel)
        else:
            files[rel] = "gone"
    entries.append(
        {"date": date.today().isoformat(), "words": args.words, "files": files}
    )
    (repo / "signoff.json").write_text(
        json.dumps(entries, indent=2) + "\n", encoding="utf-8"
    )
    if find_repo() is not None:
        git(repo, "add", "signoff.json", check=False)
    print("yes ok " + str(len(files)) + " file(s)")
    for path, value in files.items():
        shown = value if value == "gone" else value[:12]
        print("  " + path + " " + shown)
    return 0


def build_parser():
    parser = argparse.ArgumentParser(prog="gate.py", description="the project gate")
    sub = parser.add_subparsers(dest="command", required=True)

    p_save = sub.add_parser("save", help="run the checks and commit")
    p_save.add_argument("message_file", help="file holding the commit message")
    p_save.set_defaults(func=cmd_save)

    p_status = sub.add_parser("status", help="show debt and records")
    p_status.set_defaults(func=cmd_status)

    p_audit = sub.add_parser("audit", help="record an audit")
    p_audit.add_argument("json", help="path to a JSON record or inline JSON")
    p_audit.set_defaults(func=cmd_audit)

    p_yes = sub.add_parser("yes", help="approve files as the owner")
    p_yes.add_argument("words", help="the owner's words of approval")
    p_yes.add_argument("files", nargs="+", help="files being approved")
    p_yes.set_defaults(func=cmd_yes)
    return parser


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return args.func(args)
    except GateError as exc:
        print("gate.py: " + str(exc))
        return 1


if __name__ == "__main__":
    sys.exit(main())
