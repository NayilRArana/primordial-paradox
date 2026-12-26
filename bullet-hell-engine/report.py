"""Print the newest milestone report, and check its layout with --check.

Usage:
    python report.py
        Print the newest MILESTONE-<number>.md at the engine root.
    python report.py --check
        Check that newest report. Exit 1 and print reasons on failure.
    python report.py [--check] PATH
        Print or check PATH instead. PATH may be a file or a folder
        holding MILESTONE-<number>.md reports (newest by mtime wins).

Checked layout (REBUILD section 1.11):
    # Section 1. Task Description, then a bold title line.
    ## 1. Background
    ## 2. What we got done          (or, looking ahead,
    ## 2. What we will get done       "What we will get done")
    ## 3. Carried over to the next milestone
                                     (or "Left for a later milestone")
    # Section 2. How we judged that the task was complete
    Three to six questions separated by ---, each with the bold labels
    Question, How we judged it and How you can check. A looking ahead
    report may add the fourth bold label Where we are now.

Also refused: the long dash characters U+2013 and U+2014, over 750
words (1100 for a looking ahead report), a sentence over 32 words or
over 14 words on average, a backticked path that is not there, and a
clearly stated attack count that differs from bhe.attacks. A stated
test count is not checked here; a skip note is printed instead.
"""

import re
import sys
from pathlib import Path

ENGINE = Path(__file__).resolve().parent
MILESTONE_NAME = re.compile(r"^MILESTONE-\d+\.md$")
SECTION1 = "# Section 1. Task Description"
SECTION2 = "# Section 2. How we judged that the task was complete"
BACKGROUND = "## 1. Background"
GOT_DONE = "## 2. What we got done"
WILL_DO = "## 2. What we will get done"
CARRIED = "## 3. Carried over to the next milestone"
LEFT_LATER = "Left for a later milestone"
LABELS = ["Question", "How we judged it", "How you can check"]
LOOKAHEAD_LABEL = "Where we are now"
LONG_DASHES = (chr(0x2013), chr(0x2014))
WORD_LIMIT = 750
WORD_LIMIT_LOOKAHEAD = 1100
SENTENCE_MAX = 32
SENTENCE_AVERAGE_MAX = 14


def newest_milestone(folder):
    folder = Path(folder)
    files = [p for p in folder.glob("MILESTONE-*.md") if MILESTONE_NAME.match(p.name)]
    if not files:
        return None
    return max(files, key=lambda p: p.stat().st_mtime)


def resolve_target(arg):
    if arg:
        path = Path(arg)
        if path.is_dir():
            return newest_milestone(path)
        return path
    found = newest_milestone(ENGINE)
    if found is not None:
        return found
    return newest_milestone(Path.cwd())


def label_lines(text, label):
    pattern = re.compile(r"^\*\*" + re.escape(label) + r"(?::\*\*|\*\*:|\*\*)", re.MULTILINE)
    return list(pattern.finditer(text))


def backticked_paths(text):
    out = []
    for token in re.findall(r"`([^`]+)`", text):
        token = token.strip()
        if not token or " " in token or "*" in token:
            continue
        if token.startswith(("http://", "https://")):
            continue
        path_like = ("/" in token or "\\" in token or
                     re.match(r"^[\w.\-]+\.(py|md|json|js|gml|txt|png|wav|html)$", token))
        # A dotted module name such as bhe.attacks is not a file path.
        if token.count(".") >= 1 and "/" not in token and "\\" not in token:
            suffix = token.rsplit(".", 1)[-1]
            if suffix not in {"py", "md", "json", "js", "gml", "txt", "png", "wav", "html"}:
                path_like = False
        if path_like:
            out.append(token)
    return out


def path_exists(token, report_path):
    candidate = Path(token)
    if candidate.is_absolute():
        return candidate.exists()
    roots = [report_path.parent, ENGINE, Path.cwd()]
    parts = token.replace("\\", "/").split("/")
    for root in roots:
        if (root / Path(*parts)).exists():
            return True
    return False


def sentences(text):
    kept = []
    for line in text.splitlines():
        stripped = line.strip()
        if stripped.startswith("#"):
            continue
        if stripped == "---":
            continue
        kept.append(line)
    body = " ".join(kept)
    found = re.findall(r"[^.!?]+[.!?]", body)
    out = []
    for chunk in found:
        cleaned = re.sub(r"[*`#>-]", " ", chunk)
        words = cleaned.split()
        if words:
            out.append(words)
    return out


def present_attack_count():
    """Count attacks with bhe.attacks when the game data is beside us."""
    game = ENGINE.parent
    if not (game / "data" / "project.json").is_file():
        return None
    try:
        sys.path.insert(0, str(ENGINE))
        from bhe.attacks import attacks
        return len(attacks(game))
    except Exception:
        return None


def check_text(text, report_path):
    """Return (reasons, notes). Reasons empty means the layout passes."""
    reasons = []
    notes = []
    lines = text.splitlines()
    stripped = [ln.strip() for ln in lines]
    lookahead = "What we will get done" in text

    for dash in LONG_DASHES:
        if dash in text:
            reasons.append(f"long dash character U+{ord(dash):04X} is present")

    if SECTION1 not in stripped:
        reasons.append(f"missing '{SECTION1}'")
    else:
        index = stripped.index(SECTION1)
        title = ""
        for following in stripped[index + 1:]:
            if following:
                title = following
                break
        if not re.match(r"^\*\*.+\*\*$", title):
            reasons.append("missing bold title line after '# Section 1. Task Description'")

    if BACKGROUND not in stripped:
        reasons.append(f"missing '{BACKGROUND}'")

    if lookahead:
        if WILL_DO not in stripped and "What we will get done" not in text:
            reasons.append(f"missing '{WILL_DO}'")
        if CARRIED not in stripped and LEFT_LATER not in text:
            reasons.append(f"missing '{CARRIED}' or '{LEFT_LATER}'")
    else:
        if GOT_DONE not in stripped:
            reasons.append(f"missing '{GOT_DONE}'")
        if CARRIED not in stripped:
            reasons.append(f"missing '{CARRIED}'")

    if SECTION2 not in stripped:
        reasons.append(f"missing '{SECTION2}'")
        section2_text = ""
    else:
        start = text.index(SECTION2)
        section2_text = text[start + len(SECTION2):]

    if section2_text:
        questions = label_lines(section2_text, "Question")
        if not 3 <= len(questions) <= 6:
            reasons.append(f"expected 3 to 6 questions, found {len(questions)}")
        for pos, match in enumerate(questions):
            end = questions[pos + 1].start() if pos + 1 < len(questions) else len(section2_text)
            block = section2_text[match.start():end]
            for label in LABELS[1:]:
                if not label_lines(block, label):
                    reasons.append(f"question {pos + 1} is missing bold label '{label}'")
        if len(questions) > 1 and section2_text.count("\n---") < len(questions) - 1:
            reasons.append("questions are not separated by ---")

    words = len(text.split())
    limit = WORD_LIMIT_LOOKAHEAD if lookahead else WORD_LIMIT
    if words > limit:
        reasons.append(f"word count {words} is over {limit}")

    found_sentences = sentences(text)
    if found_sentences:
        longest = max(len(s) for s in found_sentences)
        average = sum(len(s) for s in found_sentences) / len(found_sentences)
        if longest > SENTENCE_MAX:
            reasons.append(f"a sentence has {longest} words, over {SENTENCE_MAX}")
        if average > SENTENCE_AVERAGE_MAX:
            reasons.append(f"sentences average {average:.1f} words, over {SENTENCE_AVERAGE_MAX}")

    for token in backticked_paths(text):
        if not path_exists(token, report_path):
            reasons.append(f"backticked path is not there: {token}")

    attack_numbers = [int(n.replace(",", "")) for n in
                      re.findall(r"(\d[\d,]*)\s+attacks\b", text)]
    if attack_numbers:
        present = present_attack_count()
        if present is None:
            notes.append("skip: attack count not checked, bhe.attacks could not be read here")
        else:
            for number in attack_numbers:
                if number != present:
                    reasons.append(f"attack count {number} is not the present one, {present}")
    else:
        notes.append("skip: no clearly stated attack count to check")

    if re.search(r"\d[\d,]*\s+tests\b", text):
        notes.append("skip: test count not checked by report.py")

    return reasons, notes


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    check = "--check" in argv
    args = [a for a in argv if a != "--check"]
    target = resolve_target(args[0] if args else None)
    if target is None or not Path(target).is_file():
        print("no milestone report found", file=sys.stderr)
        return 1
    text = Path(target).read_text(encoding="utf-8")
    if not check:
        print(text, end="" if text.endswith("\n") else "\n")
        return 0
    reasons, notes = check_text(text, Path(target))
    for note in notes:
        print(note)
    if reasons:
        for reason in reasons:
            print(f"refused: {reason}")
        return 1
    print(f"ok: {target}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
