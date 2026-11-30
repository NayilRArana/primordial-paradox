#!/usr/bin/env python3
"""check_copy_tells.py: the humanizer pass for the write-up and the six captions.

Why this file exists
    Three people in the Build for Your World channel read a submitted page on 2026-10-26 and named the
    same four defects in a stranger's site, in their own words:

        MisterFesk, 3:42 AM: "there are some dots that glows on and off (common Ai pattern)", "Wordings
        like 'Partners, not an agency' felt more like a random phrase with no story (Ai filler)", "the
        site is not engaging users into a story ... Not proper story that guides toward the CTA".
        YASHH, 3:43 AM: "the cursor pointer is a psychological distraction".
        whinhosa, 12:22 PM: "Just write like a human".

    Those four are the channel tells this project is judged by, so they are the four rules here, and
    they are checked on the delivered text rather than trusted to an editor's ear. Two of them are
    visual tells; on text they reduce to a phrase ban, which is the honest form: the copy may not use
    a glowing dot or a custom cursor as its idea, and it may not spend words on decoration.

The four rules
    1. filler      AI vocabulary, marketing cliches, signposting, chatbot artifacts, negative
                   parallelism, rhetorical questions, long dashes, exclamation marks, non-ASCII.
    2. glow-dot    a glowing dot pattern offered as the visual idea.
    3. cursor      a custom cursor offered as a feature.
    4. story-cta   the text opens on something concrete (a number or a proper noun) and its last
                   sentence names what the reader does next. For the captions, which are six pieces of
                   one narration, the rule is applied to the set: the first caption opens concrete and
                   the last one carries the call to action.

What is checked
    write-up   knowledge/submission-kit-2026-10-24-writeup.tex, LaTeX stripped
    captions   the six "Caption, verbatim:" lines in knowledge/DEMO-SCRIPT.md, read by
               tools/demo_overlay.py's own reader so the checked words are the burned words

Usage
    python tools/check_copy_tells.py
    python tools/check_copy_tells.py --json
    python tools/check_copy_tells.py --text "some copy to check"

Exit codes
    0  every artifact is clean: zero flags
    1  at least one flag, or a caption could not be read
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WRITEUP = os.path.join(ROOT, "knowledge", "submission-kit-2026-10-24-writeup.tex")
SCRIPT = os.path.join(ROOT, "knowledge", "DEMO-SCRIPT.md")
SHOTS = ("S1", "S2", "S3", "S4", "S5", "S6")

CHANNEL_TELLS = ("filler", "glow-dot", "cursor", "story-cta")

LONG_DASHES = ("\u2012", "\u2013", "\u2014", "\u2015")

# Rule 1: filler. Two shapes, both literal: words and phrases that carry no information, and the
# punctuation that gives a machine's "punchy" register away.
FILLER_PHRASES = (
    # AI vocabulary, humanizer pattern 7
    "delve", "delving", "tapestry", "testament to", "underscore", "underscores", "underscoring",
    "pivotal", "intricate", "intricacies", "showcase", "showcases", "showcasing", "fostering",
    "garner", "garnering", "enduring", "vibrant", "nestled", "in the heart of", "interplay",
    "evolving landscape", "groundbreaking", "revolutionary", "world-class", "best-in-class",
    "cutting-edge", "game-changer", "game changer", "seamless", "seamlessly", "elevate", "elevates",
    "unlock", "unlocks", "empower", "empowers", "leverage", "leveraging", "robust", "holistic",
    "synergy", "synergies", "stakeholder", "paradigm", "bespoke", "curated", "frictionless",
    # marketing cliches
    "at the end of the day", "when it comes to", "in a world where", "in today's", "moving forward",
    "circle back", "deep dive", "double down", "take a step back", "make no mistake", "it turns out",
    "let me be clear", "lean into", "unpack", "journey toward", "your journey",
    # persuasive authority tropes, pattern 27
    "at its core", "the real question", "what really matters", "the deeper issue",
    "the heart of the matter", "in reality,", "fundamentally",
    # signposting, pattern 28
    "let's dive", "let us dive", "let's explore", "let's break this down", "let's look at",
    "here's what you need to know", "without further ado",
    # chatbot artifacts, pattern 20
    "i hope this helps", "let me know", "great question", "you're absolutely right",
    "certainly!", "of course!",
    # hedging and vagueness, patterns 5, 23, 24
    "it is important to note", "it could be argued", "could potentially", "might possibly",
    "industry observers", "experts believe", "experts argue", "some critics argue",
    "as previously mentioned", "as mentioned above",
    # filler connectives, pattern 23
    "in order to", "due to the fact that", "at this point in time", "in the event that",
    "has the ability to",
)

# Negative parallelism and its clipped tail, pattern 9.
FILLER_PATTERNS = (
    re.compile(r"\bnot just\b", re.I),
    re.compile(r"\bnot merely\b", re.I),
    re.compile(r"\bmore than just\b", re.I),
    re.compile(r"\bisn'?t just\b", re.I),
    re.compile(r"\bit'?s not about\b", re.I),
    re.compile(r"\bno guessing\b", re.I),
    re.compile(r"\bno wasted motion\b", re.I),
    # A sentence that asks and answers itself, pattern 32.
    re.compile(r"\?", re.I),
    re.compile(r"!(?=\s|$)"),
    re.compile(r"--"),
    re.compile(r"\s,|\s\."),
    re.compile(r"\b(very|really|truly|incredibly|extremely)\b", re.I),
)

# Rule 2 and rule 3: the two visual tells, as the words a copywriter would use to sell them.
GLOW_DOT_PHRASES = (
    "glowing dot", "glowing dots", "dots that glow", "dot pattern", "particles", "particle effect",
    "animated gradient", "glow effect", "glowing border", "neon glow", "aurora effect", "shimmering dots",
)
CURSOR_PHRASES = (
    "custom cursor", "cursor trail", "cursor dot", "cursor follower", "cursor sparkle",
    "animated cursor", "cursor effect", "dot cursor",
)

# Rule 4: the call to action, as the verbs a reader can act on.
CTA_VERBS = (
    "watch", "play", "run", "open", "read", "check", "try", "start", "download", "click",
    "follow", "look at", "visit", "grab", "install", "clone", "pull", "judge", "press",
)


class CopyError(Exception):
    """The copy cannot be read, so it cannot be cleared."""


def strip_latex(text):
    """The write-up's own words, with the LaTeX around them removed.

    A checker that reads \\textbf{...} as prose would flag the markup, not the writing, so the
    commands, the braces and the escaped underscores come out before any rule runs.
    """
    text = text.replace("\\_", "_").replace("\\%", "%").replace("\\&", "&").replace("~", " ")
    # The document environment's own lines carry no words, and leaving "document" behind would make
    # the last sentence of the write-up the word "document".
    text = text.replace("\\begin{document}", "").replace("\\end{document}", "")
    text = re.sub(r"\\[a-zA-Z]+\*?(\[[^\]]*\])?", "", text)
    text = text.replace("{", "").replace("}", "")
    return "\n".join(line.strip() for line in text.splitlines())


def sentences(text):
    """The text's sentences, split on the full stop, which is the only terminator this copy uses."""
    parts = re.split(r"(?<=[.?!])\s+", " ".join(text.split()))
    return [part for part in parts if part]


def _has_proper_noun(sentence):
    """A capitalised word that is not the sentence's first token: a name, a place or a product."""
    tokens = re.findall(r"[A-Za-z][A-Za-z'\-]+", sentence)
    return any(token[0].isupper() for token in tokens[1:])


def flag_filler(text):
    """Rule 1. Every filler hit, as (rule, phrase, offset)."""
    flags = []
    lower = text.lower()
    for phrase in FILLER_PHRASES:
        start = lower.find(phrase)
        while start >= 0:
            flags.append(("filler", phrase, start))
            start = lower.find(phrase, start + 1)
    for pattern in FILLER_PATTERNS:
        for match in pattern.finditer(text):
            flags.append(("filler", match.group(0), match.start()))
    for dash in LONG_DASHES:
        if dash in text:
            flags.append(("filler", "long dash U+%04X" % ord(dash), text.index(dash)))
    for index, char in enumerate(text):
        if ord(char) > 0x7E and char not in "\u2019\u2018\u201c\u201d":
            flags.append(("filler", "non-ASCII U+%04X %r" % (ord(char), char), index))
    return flags


def flag_phrase_rule(text, rule, phrases):
    lower = text.lower()
    return [(rule, phrase, lower.find(phrase)) for phrase in phrases if phrase in lower]


def flag_story_cta(sentences_in, opening_index=0, closing_index=-1):
    """Rule 4. The opening sentence must be concrete; the closing one must name the next action.

    A story that opens on an abstraction and ends on "it looks good" is the tell the channel named:
    the reader leaves. So the two ends are measured, not the middle.
    """
    flags = []
    if not sentences_in:
        return [("story-cta", "no sentence to check", 0)]
    opening = sentences_in[opening_index]
    closing = sentences_in[closing_index]
    if not re.search(r"\d", opening) and not _has_proper_noun(opening):
        flags.append(("story-cta", "opening names nothing concrete: %r" % opening[:60], 0))
    if not any(verb in closing.lower() for verb in CTA_VERBS):
        flags.append(("story-cta", "closing names no next action: %r" % closing[:60], 0))
    return flags


def check_text(text, story=True):
    """Every flag on one piece of copy, deduplicated by (rule, phrase) with the first offset kept."""
    flags = flag_filler(text) + flag_phrase_rule(text, "glow-dot", GLOW_DOT_PHRASES)
    flags += flag_phrase_rule(text, "cursor", CURSOR_PHRASES)
    if story:
        flags += flag_story_cta(sentences(text))
    seen, out = set(), []
    for rule, phrase, offset in flags:
        key = (rule, phrase.lower())
        if key not in seen:
            seen.add(key)
            out.append({"rule": rule, "phrase": phrase, "offset": offset})
    return out


def _load_overlay():
    path = os.path.join(ROOT, "tools", "demo_overlay.py")
    spec = importlib.util.spec_from_file_location("demo_overlay", path)
    if spec is None or spec.loader is None:
        raise CopyError("tools/demo_overlay.py cannot be loaded, so the captions cannot be read")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def captions(path=SCRIPT):
    """The six captions, read by the overlay's own reader, in shot order."""
    overlay = _load_overlay()
    out = []
    for shot in SHOTS:
        try:
            out.append((shot, overlay.shot_caption(shot, path=path)))
        except Exception as error:
            raise CopyError("%s caption cannot be read: %s" % (shot, error))
    return out


def check_captions(pairs):
    """The captions as one narration: filler per caption, story-to-cta on the set."""
    flags = []
    for shot, caption in pairs:
        for flag in check_text(caption, story=False):
            flags.append(dict(flag, shot=shot))
    joined = [caption for _, caption in pairs]
    set_flags = flag_story_cta(joined, opening_index=0, closing_index=-1)
    for flag in set_flags:
        flags.append({"rule": flag[0], "phrase": flag[1], "offset": flag[2], "shot": "S1..S6"})
    return flags


def report():
    """The two artifacts, each with its flags and its word count."""
    with open(WRITEUP, "r", encoding="utf-8") as handle:
        writeup_text = strip_latex(handle.read())
    pairs = captions()
    return {
        "write-up": {
            "path": WRITEUP,
            "words": len(writeup_text.split()),
            "flags": check_text(writeup_text),
        },
        "captions": {
            "path": SCRIPT,
            "words": sum(len(caption.split()) for _, caption in pairs),
            "flags": check_captions(pairs),
        },
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description="the humanizer pass on the write-up and the captions")
    parser.add_argument("--json", action="store_true", help="print the whole result as JSON")
    parser.add_argument("--text", help="check one piece of copy instead of the two artifacts")
    args = parser.parse_args(argv)

    if args.text:
        flags = check_text(args.text)
        for flag in flags:
            print("FLAG  %-10s %s" % (flag["rule"], flag["phrase"]))
        print("%s  %d flag(s) in %d words" % ("PASS" if not flags else "FAIL", len(flags), len(args.text.split())))
        return 0 if not flags else 1

    result = report()
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        for name, block in result.items():
            print("%s: %s, %d words" % (name, block["path"], block["words"]))
            for flag in block["flags"]:
                print("  FLAG  %-10s %s" % (flag["rule"], flag["phrase"]))
            print("  %s  %d flag(s)" % ("PASS" if not block["flags"] else "FAIL", len(block["flags"])))
    total = sum(len(block["flags"]) for block in result.values())
    print("TOTAL %d flag(s) across the four channel tells" % total)
    return 0 if total == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
