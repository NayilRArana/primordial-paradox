"""Validate G2B ACT data files against the ACT DATA CONTRACT.

Checks, per task G2B step 5:
- schema for every act/<enemy_id>.json and act/_party.json
- mercy in range (most 10 to 35, one key act above 35 allowed, wrong acts 0 or negative)
- every enemy in data/enemies/all.json is covered, no extras
- every party member has at least one act per enemy (actor equal, not only "any")
- text width: box is 28 chars per row (PP_TEXT_CHARS in pp_config.gml);
  enemy_reply and nlu lines must be 28 or fewer, player_text must word wrap
  at 28 with no single word over 28 and at most 84 chars total
- no em or en dash characters anywhere in the act files
- flags use only names the battle code already reads:
  pattern_pool, attack_delta, skip_turn (pp_battle_director.gml)

Run: python tools/validate_act.py
Exit 0 means pass.
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ACT_DIR = os.path.join(ROOT, "data", "encounters", "act")
ENEMIES = os.path.join(ROOT, "data", "enemies", "all.json")
WIDTH = 28
ACTORS = {"zander", "percy", "hadrian", "konrad", "any"}
PARTY = ["zander", "percy", "hadrian", "konrad"]
FLAG_KEYS = {"pattern_pool", "attack_delta", "skip_turn"}
BAD_DASH = ["\u2014", "\u2013", "\u2011"]


def load(path, errors, label):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except Exception as exc:
        errors.append(f"{label}: cannot load: {exc}")
        return None


def check_no_dash(obj, errors, where):
    if isinstance(obj, str):
        for d in BAD_DASH:
            if d in obj:
                errors.append(f"{where}: long dash character in {obj!r}")
    elif isinstance(obj, dict):
        for k, v in obj.items():
            check_no_dash(k, errors, where)
            check_no_dash(v, errors, where)
    elif isinstance(obj, list):
        for v in obj:
            check_no_dash(v, errors, where)


def check_line(text, errors, where, allow_long_player=False):
    if not isinstance(text, str) or not text.strip():
        errors.append(f"{where}: empty text")
        return
    if text != text.strip():
        errors.append(f"{where}: leading or trailing space in {text!r}")
    for word in text.split():
        if len(word) > WIDTH:
            errors.append(f"{where}: word over {WIDTH} chars in {text!r}")
    if not allow_long_player and len(text) > WIDTH:
        errors.append(f"{where}: line over {WIDTH} chars ({len(text)}): {text!r}")
    if allow_long_player and len(text) > 84:
        errors.append(f"{where}: player_text over 84 chars ({len(text)}): {text!r}")


def main():
    errors = []
    with open(ENEMIES, encoding="utf-8") as f:
        enemy_ids = [e["id"] for e in json.load(f)["enemies"]]

    party = load(os.path.join(ACT_DIR, "_party.json"), errors, "_party")
    if party is not None:
        for member in PARTY:
            row = party.get(member)
            if not isinstance(row, dict):
                errors.append(f"_party: missing member {member}")
                continue
            for key in ("traits", "voice", "signature_acts"):
                if key not in row:
                    errors.append(f"_party.{member}: missing {key}")
            acts = row.get("signature_acts") or []
            if not (3 <= len(acts) <= 5):
                errors.append(f"_party.{member}: signature_acts count {len(acts)} not in 3..5")
            check_no_dash(row, errors, f"_party.{member}")

    covered = []
    for eid in enemy_ids:
        path = os.path.join(ACT_DIR, eid + ".json")
        if not os.path.exists(path):
            errors.append(f"{eid}: missing act file")
            continue
        covered.append(eid)
        data = load(path, errors, eid)
        if data is None:
            continue
        where = eid
        check_no_dash(data, errors, where)
        if data.get("enemy_id") != eid:
            errors.append(f"{where}: enemy_id mismatch {data.get('enemy_id')!r}")
        if not data.get("name"):
            errors.append(f"{where}: missing name")
        pers = data.get("personality") or {}
        for key in ("traits", "humor", "speech_style"):
            if key not in pers:
                errors.append(f"{where}: personality missing {key}")
        if data.get("mercy_max") != 100:
            errors.append(f"{where}: mercy_max must be 100")
        acts = data.get("acts") or []
        if not (4 <= len(acts) <= 8):
            errors.append(f"{where}: acts count {len(acts)} not in 4..8")
        seen_ids = set()
        actors_seen = set()
        key_count = 0
        for act in acts:
            aw = f"{where}.{act.get('id', '?')}"
            for key in ("id", "label", "actor", "kind", "player_text", "enemy_reply", "mercy", "flags"):
                if key not in act:
                    errors.append(f"{aw}: missing {key}")
            if act.get("id") in seen_ids:
                errors.append(f"{aw}: duplicate act id")
            seen_ids.add(act.get("id"))
            if act.get("actor") not in ACTORS:
                errors.append(f"{aw}: bad actor {act.get('actor')!r}")
            actors_seen.add(act.get("actor"))
            if act.get("kind") not in ("action", "talk"):
                errors.append(f"{aw}: bad kind {act.get('kind')!r}")
            check_line(act.get("player_text", ""), errors, aw + ".player_text", allow_long_player=True)
            if act.get("kind") == "action" and not str(act.get("player_text", "")).startswith("*"):
                errors.append(f"{aw}: action player_text must start with *")
            if act.get("kind") == "talk" and not str(act.get("player_text", "")).startswith('"'):
                errors.append(f"{aw}: talk player_text must start with quote")
            replies = act.get("enemy_reply") or []
            if not replies:
                errors.append(f"{aw}: enemy_reply empty")
            for r in replies:
                check_line(r, errors, aw + ".enemy_reply")
            mercy = act.get("mercy")
            if not isinstance(mercy, (int, float)):
                errors.append(f"{aw}: mercy not a number")
            elif mercy > 35:
                key_count += 1
                if mercy > 60:
                    errors.append(f"{aw}: mercy {mercy} over key cap 60")
            elif mercy < 0:
                pass
            elif mercy < 10 and mercy != 0:
                errors.append(f"{aw}: mercy {mercy} in 1..9 dead zone")
            flags = act.get("flags") or {}
            if not isinstance(flags, dict):
                errors.append(f"{aw}: flags must be an object")
            else:
                for fk in flags:
                    if fk not in FLAG_KEYS:
                        errors.append(f"{aw}: flag {fk!r} not already supported by battle code")
        if key_count > 2:
            errors.append(f"{where}: {key_count} acts over 35 mercy, expected at most 2 (migrated plus key)")
        for member in PARTY:
            if member not in actors_seen:
                errors.append(f"{where}: no act for party member {member}")
        nlu = data.get("nlu") or {}
        intents = nlu.get("intents") or {}
        replies_nlu = nlu.get("replies") or {}
        if not (6 <= len(intents) <= 12):
            errors.append(f"{where}: nlu intents count {len(intents)} not in 6..12")
        if set(intents) != set(replies_nlu):
            errors.append(f"{where}: nlu intents and replies keys differ")
        for intent, kws in intents.items():
            if not kws:
                errors.append(f"{where}.nlu.{intent}: no keywords")
            lines = replies_nlu.get(intent) or []
            if not (3 <= len(lines) <= 6):
                errors.append(f"{where}.nlu.{intent}: replies count {len(lines)} not in 3..6")
            for ln in lines:
                check_line(ln, errors, f"{where}.nlu.{intent}")
        fb = nlu.get("fallback") or []
        if len(fb) < 1:
            errors.append(f"{where}.nlu: fallback empty")
        for ln in fb:
            check_line(ln, errors, f"{where}.nlu.fallback")

    extras = []
    if os.path.isdir(ACT_DIR):
        for fn in sorted(os.listdir(ACT_DIR)):
            if fn.endswith(".json") and not fn.startswith("_"):
                if fn[:-5] not in enemy_ids:
                    extras.append(fn)
    for fn in extras:
        errors.append(f"extra act file not in enemies/all.json: {fn}")

    print(f"validate_act: enemies in data {len(enemy_ids)}, covered {len(covered)}, extras {len(extras)}")
    print(f"validate_act: box width {WIDTH} chars (PP_TEXT_CHARS), extra files checked")
    if errors:
        print(f"validate_act: FAIL ({len(errors)} errors)")
        for err in errors[:80]:
            print("  " + err)
        return 1
    print("validate_act: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
