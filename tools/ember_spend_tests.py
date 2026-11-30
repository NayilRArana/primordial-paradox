"""Ember writes runtime-style reference model tests for the two QA gaps. Output goes to a scratch file; a person fixes and
installs it as tests/test_runtime_reference_models.py."""
import os
import re
import sys

os.environ["PP_META_REASONING"] = "medium"
os.environ["PP_TRACE_PURPOSE"] = "reference model tests 2026-12-01"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import meta_client as m  # noqa: E402


def lines(path, a, b):
    with open(os.path.join(ROOT, path), encoding="utf-8") as h:
        return "".join(h.readlines()[a - 1:b])


GML = lines("game/scripts/pp_ledger/pp_ledger.gml", 217, 335) + "\n" + lines("game/scripts/pp_save/pp_save.gml", 786, 801)
PROMPT = f"""Write ONE Python 3 pytest file, tests/test_runtime_reference_models.py, for a GameMaker game repository. It must
EXECUTE logic (a pure Python reference model of GML functions) against the REAL data files, not grep GML text.

Repo facts: ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))). data/encounters/all.json is
{{"encounters": [rows]}}; a row has "id" and optionally "forced_defeat": true and "unlock_exempt": true. data/flags.json is
{{"flags": [names]}}; it holds names like kill_morgan_gate, kill_quay_rats. Scene ids come from data/scenes/*.json or
data/scenes/all.json if present (a flag "scene_<id>" is allowed when <id> is a real scene; look for ids by loading every
json under data/scenes and collecting values of keys "id"). The real counted encounters (not exempt, not forced_defeat) are
morgan_gate, quay_gull, quay_rats, quay_knot, quay_officer, quay_wave, each with a declared flag kill_<id> in data/flags.json.

GML source being modelled (translate faithfully to Python, same semantics):
{GML}

Write these tests (clear names, no network, no GameMaker, fast):
1. A reference model: encounter_kill_flag, counts_for_unlock, first_missing(ledger, encounters), all_killed, calm_condition,
   credit_story_kills(ledger) (pairs morgan_killed->kill_morgan_gate, sailor_killed->kill_tutorial_sailors), evaluate(ledger,
   encounters) latching all_encounters_killed then world_calm. A ledger is a dict {{"flags": {{name: bool}}, "counters":
   {{"bosses_spared":0,"regulars_spared":0,"bosses_killed":0,"regulars_killed":0}}}}.
2. Against the real data/encounters/all.json with synthetic ledgers: empty ledger names the first counted encounter; every
   counted kill flag set but no percy gives all_killed True and calm False; plus percy_killed gives calm True; one spare
   makes first_missing "spared"; the kill COUNTER alone (regulars_killed=99) never credits a missing flag; story flag
   morgan_killed credits kill_morgan_gate; evaluate latches once and returns True only the first time; Percy, walk_* and
   police_* encounters never count.
3. Save flag allow-list round trip against the real data/flags.json: reference of pp_save_flag_allowed (listed flag, scene_<real
   scene id>, trig_ prefix, rejects empty, spaces, over 64 chars, unknown). Then assert every kill_<counted id> flag and
   world_calm, all_encounters_killed, percy_killed, morgan_killed, sailor_killed, are allowed (so a save written after
   those kills would validate); and that every counted encounter id has its kill flag declared in data/flags.json.
4. A save document round trip using the real flags: build a synthetic ledger with all counted kills + percy_killed + world_calm,
   snapshot flags (only true flags are written), JSON dump and load, check every flag is allowed and set again.

Reply with ONLY the Python source, no markdown fences, no explanations. No em or en dashes anywhere, ASCII only."""


def main():
    text = m.chat([{"role": "user", "content": PROMPT}], model="muse-ember-1.0")
    text = re.sub(r"^```(?:python)?\n|\n```\s*$", "", text.strip())
    out = os.path.join(ROOT, "knowledge", "ember_spend_tests_draft.py")
    open(out, "w", encoding="utf-8", newline="\n").write(text + "\n")
    print(len(text))


if __name__ == "__main__":
    main()
