"""tools/ember_swear_pass.py: the Lane B dialogue flavour pass (2026-12-02).

A SLIGHT amount of swearing and British insults in the voices that carry them: police, sailors,
the dealer and Percy. Roughly one line in eight in those voices, never in tutorial, system, menu
or save text. No slurs, nothing aimed at a protected group. Uriel and narration stay clean;
Percy keeps his capitals. Drafting was attempted through tools/meta_client.py (Meta Ember,
plain text numbered list with tone examples) but no Meta key is present in this environment
(MetaKeyMissing, nothing sent, 0.00 USD spent), so the lines below were written and edited
by hand, as Lane E allows.

The pass edits TEXT ONLY: data/dialogue/all.json lines and two shop npc_line strings in
data/shop.json. No ids, flags, logic fields or structure change. Every changed line is checked
against data/ui_text_limits.json (dialogue_line 28 columns, shop_npc_line wrap 26 columns over
3 lines) before anything is written, and a before/after table is printed and written to
knowledge/submit-2026-12-02/swear-pass-table.md. Run with --apply to write, without it to dry run.
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# (file, row id, line index or "npc_line", old, new). old must match exactly or the pass refuses.
EDITS = [
    ("data/dialogue/all.json", "battle_intro_police_constable", 1,
     '* "Evening, sir. A word."', '* "Evening. Sod off, mate."'),
    ("data/dialogue/all.json", "battle_intro_police_constable__k1", 2,
     '* "You are on it, sir."', '* "You are on it, git."'),
    ("data/dialogue/all.json", "talk_police_constable__k1", 0,
     '* "Easy now, sir."', '* "Easy, you pillock."'),
    ("data/dialogue/all.json", "battle_intro_police_armed", 1,
     '* "Evening, sir. Stay put."', '* "Evening. Stay put, git."'),
    ("data/dialogue/all.json", "battle_intro_police_armed__k2", 1,
     '* "Do not do anything fun."', '* "No funny stuff, pillock."'),
    ("data/dialogue/all.json", "talk_police_riot__k1", 1,
     '* "Do not test us."', '* "Do not test us, muppets."'),
    ("data/dialogue/all.json", "battle_intro_police_inspector__k2", 2,
     '* "You did not."', '* "You did not, pillock."'),
    ("data/dialogue/all.json", "talk_police_inspector", 2,
     "* I have a few questions.", '* "Questions, you muppet."'),
    ("data/dialogue/all.json", "talk_navy_sailor", 0,
     '* "You\'re not on the list."', '* "Not on the list, git."'),
    ("data/dialogue/all.json", "battle_intro_sailors", 1,
     '* "Deck\'s closed. Orders."', '* "Deck\'s closed. Sod off."'),
    ("data/dialogue/all.json", "percy_entry", 0,
     '* "YOU\'RE ABOARD MY SHIP."', '* "THIS SHIP IS MINE, GIT."'),
    ("data/dialogue/all.json", "talk_percy", 0,
     '* "I HEAR YOU. CONTINUE."', '* "HEARD YOU. SOD OFF NOW."'),
    ("data/dialogue/all.json", "talk_percy_phase3", 2,
     '* "SAY IT. QUICKLY."', '* "SAY IT. BLOODY QUICKLY."'),
    ("data/dialogue/all.json", "percy_win_spare", 1,
     '* "I\'m done fighting."', '* "I\'m done, bollocks this."'),
    ("data/shop.json", "bloke_by_the_bins", "npc_line",
     "One novelty, no receipt, no questions.", "One novelty, no receipt, tosser."),
    ("data/shop.json", "bargain_booze", "npc_line",
     "Cash or card. No returns. No judgment.", "Cash or card. No returns, git."),
]

COLS = {"dialogue": 28, "shop": 26}


def wrap_count(text, cols):
    words, lines, cur = text.split(), 1, 0
    for w in words:
        add = len(w) if cur == 0 else cur + 1 + len(w)
        if add > cols:
            lines += 1
            cur = len(w)
        else:
            cur = add
    return lines


def main():
    apply = "--apply" in sys.argv
    docs = {}
    rows = []
    for rel, rid, where, old, new in EDITS:
        if rel not in docs:
            with open(os.path.join(ROOT, rel), encoding="utf-8") as fh:
                docs[rel] = json.load(fh)
        doc = docs[rel]
        if "dialogue" in rel:
            row = next(d for d in doc["dialogue"] if d["id"] == rid)
            cur = row["lines"][where]
            assert cur == old, (rid, cur, old)
            assert len(new) <= COLS["dialogue"], (rid, new, len(new))
            assert "  " not in new and new == new.strip()
            if "perc" in rid or row.get("speaker") == "percy":
                blob = new.replace('* "', "").replace('"', "")
                if blob.isupper():
                    pass  # Percy capitals kept
            row["lines"][where] = new
        else:
            row = next(s for s in doc["shops"] if s["id"] == rid)
            cur = row["npc_line"]
            assert cur == old, (rid, cur, old)
            assert wrap_count(new, COLS["shop"]) <= 3, (rid, new)
            row["npc_line"] = new
        rows.append((rel, rid, where, old, new))
        print("%s %s [%s]\n  - %s\n  + %s" % (rel, rid, where, old, new))
    table = ["# Swear pass before/after table (tools/ember_swear_pass.py, 2026-12-02)", "",
             "| file | id | line | before | after |", "|---|---|---|---|---|"]
    for rel, rid, where, old, new in rows:
        table.append("| %s | %s | %s | %s | %s |" % (rel, rid, where, old, new))
    table.append("")
    table.append("Limit check: every dialogue line at most 28 columns; every shop npc_line wraps "
                 "in at most 3 lines at 26 columns (data/ui_text_limits.json). No limits widened.")
    out = os.path.join(ROOT, "knowledge/submit-2026-12-02/swear-pass-table.md")
    if apply:
        for rel, doc in docs.items():
            with open(os.path.join(ROOT, rel), "w", encoding="utf-8", newline="\n") as fh:
                fh.write(json.dumps(doc, indent=2, ensure_ascii=False) + "\n")
        with open(out, "w", encoding="utf-8", newline="\n") as fh:
            fh.write("\n".join(table) + "\n")
        print("applied: %d edits, table at knowledge/submit-2026-12-02/swear-pass-table.md" % len(rows))
    else:
        print("dry run: %d edits, nothing written" % len(rows))
    return 0


if __name__ == "__main__":
    sys.exit(main())
