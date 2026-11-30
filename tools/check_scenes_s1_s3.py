"""Audit the dormant PP-SCENES-1 content without registering it in the route.

Usage: python tools/check_scenes_s1_s3.py
The wiring rehearsal uses in-memory copies and temporary map stubs, never project maps,
the live registries, or the generated game mirror.
"""

from __future__ import annotations

import ast
from collections import Counter
import copy
import json
from pathlib import Path
import re
import sys

import jsonschema

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import check_data  # noqa: E402

SCENES = {
    "s1": ("s1_move_in", 140, 6, 3, "s1_goodbye"),
    "s2": ("s2_high_street", 60, 4, 2, "s2_sincere"),
    "s3": ("s3_hurricane", 90, 0, 2, "s3_sincere"),
}
REQUIRED_CHECKS = {
    "s1": {"moving_box", "bed", "kettle", "poster", "bin"},
    "s2": {"shop_window", "street_sign", "bus_timetable"},
}
ALLOWED_SPEAKERS = {"narrator", "konrad", "zander", "old_man", "percy", "sailor"}
TREATMENT_IDS = [
    "s1_arrival", "s1_improvement", "s1_reply_thanks", "s1_reply_average",
    "s1_reply_snacks", "s1_knife", "s1_departure", "s1_goodbye",
]
TREATMENT_OBJECTS = ("moving_box", "bed", "snack_bag", "knife_case")


def read_json(relative: str):
    with (ROOT / relative).open(encoding="utf-8") as handle:
        return json.load(handle)


def source_pages(row):
    if "pages" in row:
        return row["pages"]
    return [{"speaker": row["speaker"], "lines": row["lines"]}]


def plain(line):
    return line[2:] if line.startswith("* ") else line


def line_words(row):
    return sum(
        len(plain(line).split())
        for page in source_pages(row)
        for line in page["lines"]
    )


def choice_words(row):
    return sum(len(choice["label"].split()) for choice in row.get("choices", []))


def load_inputs():
    inputs = {}
    for key, (stem, budget, minimum, choice_count, last_say) in SCENES.items():
        scene_path = f"authoring/scenes/{stem}.json"
        dialogue_path = f"authoring/dialogue/{stem}.json"
        scene = read_json(scene_path)
        dialogue = read_json(dialogue_path)
        for schema_name, relative, document in (
            ("cutscenes.schema.json", scene_path, scene),
            ("dialogue.schema.json", dialogue_path, dialogue),
        ):
            schema = read_json(f"data/schemas/{schema_name}")
            jsonschema.Draft202012Validator(schema).validate(document)
            print(f"SCHEMA PASS: {relative} against {schema_name}")
        assert len(scene["scenes"]) == 1
        inputs[key] = {
            "stem": stem,
            "budget": budget,
            "minimum": minimum,
            "choice_count": choice_count,
            "last_say": last_say,
            "scene_path": scene_path,
            "dialogue_path": dialogue_path,
            "scene": scene,
            "dialogue": dialogue,
        }
    return inputs


def route_and_budgets(inputs):
    for key, item in inputs.items():
        rows = item["dialogue"]["dialogue"]
        by_id = {row["id"]: row for row in rows}
        assert len(by_id) == len(rows), f"duplicate dialogue id in {key}"
        scene_row = item["scene"]["scenes"][0]
        commands = scene_row["commands"]
        assert commands[-1] == {"cmd": "end"}, f"{key} does not end with end"
        roots = [command["id"] for command in commands if command["cmd"] == "say"]
        assert roots[-1] == item["last_say"], f"{key} sincere beat is not last"
        for root in roots:
            assert root in by_id, f"missing dialogue {root}"

        reached = set()

        def reach(name):
            if name in reached:
                return
            reached.add(name)
            for choice in by_id[name].get("choices", []):
                reach(choice["goto"])

        for root in roots:
            reach(root)
        non_checks = {name for name in by_id if not name.startswith(f"{key}_check_")}
        assert reached == non_checks, f"orphan or missing route rows in {key}: {reached ^ non_checks}"

        objects = [name for name in by_id if name.startswith(f"{key}_check_")]
        assert len(objects) >= item["minimum"], f"{key} has too few checkable objects"
        missing = REQUIRED_CHECKS.get(key, set()) - {
            name[len(f"{key}_check_"):] for name in objects
        }
        assert not missing, f"{key} misses checkable objects {sorted(missing)}"
        for name in objects:
            row = by_id[name]
            assert "lines" in row and len(row["lines"]) == 1, f"{name} is not a one-line object joke"
            assert len(source_pages(row)) == 1, f"{name} is not a one-page object joke"
            count = line_words(row)
            assert count <= 15, f"{name} object flavour has {count} words, over 15"
            print(f"OBJECT PASS: {name}: {count}/15 words")

        choice_rows = [row for row in by_id.values() if row.get("choices")]
        assert len(choice_rows) == 1, f"{key} must have one reply point"
        prompt = choice_rows[0]
        assert len(prompt["choices"]) == item["choice_count"], f"{key} reply count is wrong"
        target_texts = []
        for choice in prompt["choices"]:
            target = by_id[choice["goto"]]
            target_text = " ".join(
                plain(line) for page in source_pages(target) for line in page["lines"]
            )
            prompt_text = " ".join(
                plain(line) for page in source_pages(prompt) for line in page["lines"]
            )
            assert target_text != prompt_text, f"{choice['goto']} repeats its prompt"
            target_texts.append(target_text)
        assert len(set(target_texts)) == len(target_texts), f"{key} replies do not change the next line"
        if key == "s1":
            for choice in prompt["choices"]:
                target = by_id[choice["goto"]]
                assert source_pages(target)[0].get("speaker", target["speaker"]) == "konrad"

        def longest_entry_path(name):
            row = by_id[name]
            if not row.get("choices"):
                return line_words(row)
            return line_words(row) + max(
                len(choice["label"].split()) + longest_entry_path(choice["goto"])
                for choice in row["choices"]
            )

        longest = sum(longest_entry_path(root) for root in roots)
        all_branches = sum(line_words(by_id[name]) + choice_words(by_id[name]) for name in reached)
        assert longest <= item["budget"], f"{key} longest path exceeds budget: {longest}"
        assert all_branches <= item["budget"], f"{key} all branches exceed budget: {all_branches}"
        print(
            f"DIALOGUE {key}: longest play path {longest}/{item['budget']} words, PASS; "
            f"all reply branches {all_branches}/{item['budget']} words, PASS; "
            f"{len(objects)} object entries excluded; choice labels counted"
        )
        item.update({
            "reached": reached,
            "longest": longest,
            "all_branches": all_branches,
            "by_id": by_id,
            "objects": objects,
            "roots": roots,
        })

        for row in rows:
            assert row["speaker"] in ALLOWED_SPEAKERS
            for page in source_pages(row):
                assert page.get("speaker", row["speaker"]) in ALLOWED_SPEAKERS
        running_gag = sum(
            "One last improvement." in plain(line)
            for row in rows for page in source_pages(row) for line in page["lines"]
        )
        assert running_gag == 1, f"{key} running gag beat count is {running_gag}"

    s2_text = json.dumps(inputs["s2"]["dialogue"], ensure_ascii=False).lower()
    for forbidden in ("villain", "evil", "ouranos", "reincarnation"):
        assert forbidden not in s2_text, f"S2 openly reveals the old man: {forbidden}"
    assert "so was mine." in s2_text
    assert inputs["s1"]["by_id"]["s1_departure"]["pages"][1]["lines"] == [
        "* You swallow your anger.", "* Your cloud darkens."
    ]
    assert inputs["s3"]["by_id"]["s3_denial"]["pages"][0]["lines"] == ["* \"I did not do that.\""]
    assert len(inputs["s3"]["objects"]) == 3, "S3 needs its three post-handoff wonder checks"


def wiring_rehearsal(inputs):
    """Run the repository's real cross-reference checks on a disposable merged copy."""
    flags = read_json("data/flags.json")
    handoff = read_json("authoring/flags_s1_s3.json")
    assert set(handoff) == {"format", "kind", "flags"}, "flag handoff must use the existing flags shape"
    merged_flags = copy.deepcopy(flags)
    assert not set(handoff["flags"]) & set(merged_flags["flags"]), "flag handoff collides with live flags"
    merged_flags["flags"].extend(handoff["flags"])
    maps = read_json("data/maps/all.json")
    map_ids = {row["id"] for row in maps["maps"]}
    live_scenes = read_json("data/scenes/all.json")
    live_dialogue = read_json("data/dialogue/all.json")
    existing_scene_ids = {row["id"] for row in live_scenes["scenes"]}
    existing_dialogue_ids = {row["id"] for row in live_dialogue["dialogue"]}
    new_scenes = {"format": 1, "kind": "scenes", "scenes": []}
    new_dialogue = {"format": 1, "kind": "dialogues", "dialogue": []}

    checker = check_data.Checker(str(ROOT))
    checker.files["flags.json"] = merged_flags
    ids = {
        name: {} for name in (
            "enemy", "encounter", "pattern", "map", "scene", "dialogue", "item", "power", "sound", "cue"
        )
    }
    ids["flag"] = set()  # type: ignore[assignment]
    checker.register_ids(ids)
    used_flags = set()
    for item in inputs.values():
        for row in item["scene"]["scenes"]:
            assert row["id"] not in existing_scene_ids, f"scene id collision: {row['id']}"
            new_scenes["scenes"].append(row)
            ids["scene"][row["id"]] = row
            if row["map"] not in map_ids:
                stub = {"id": row["map"], "name": "unwired map stub", "room_palette": None}
                ids["map"][row["map"]] = stub
            for command in row["commands"]:
                if command["cmd"] == "setflag":
                    used_flags.add(command["name"])
        for row in item["dialogue"]["dialogue"]:
            assert row["id"] not in existing_dialogue_ids, f"dialogue id collision: {row['id']}"
            new_dialogue["dialogue"].append(row)
            ids["dialogue"][row["id"]] = row
            used_flags.update(row.get("sets", []))
            for choice in row.get("choices", []):
                used_flags.update(choice["sets"])
    assert used_flags == set(handoff["flags"]), f"flag handoff mismatch: {used_flags ^ set(handoff['flags'])}"

    checker.check_flags(merged_flags, ids)
    checker.check_dialogue(new_dialogue, ids)
    checker.check_scenes(new_scenes, ids)
    assert not checker.errors, "wiring rehearsal failed:\n" + "\n".join(checker.errors)
    print(
        f"WIRING REHEARSAL PASS: real check_data checks on only the new rows, "
        f"{len(new_scenes['scenes'])} scenes, {len(new_dialogue['dialogue'])} dialogue rows, "
        f"{len(merged_flags['flags'])}/200 flags; temporary map stubs only; live ID collisions refused"
    )


def treatment_lines(inputs):
    by_id = inputs["s1"]["by_id"]
    result = []
    for name in TREATMENT_IDS:
        row = by_id[name]
        for page in source_pages(row):
            result.extend(plain(line) for line in page["lines"])
        for choice in row.get("choices", []):
            result.append(f"ZANDER REPLY OPTION: {choice['label']}")
    for name in TREATMENT_OBJECTS:
        result.append(plain(by_id[f"s1_check_{name}"]["lines"][0]))
    return result


def screenplay_match(inputs):
    path = ROOT / "knowledge/SCENES-S1-S3.md"
    text = path.read_text(encoding="utf-8")
    expected_lines = Counter()
    expected_choices = Counter()
    for item in inputs.values():
        for row in item["dialogue"]["dialogue"]:
            for page in source_pages(row):
                for line in page["lines"]:
                    expected_lines[f"    {line}\n"] += 1
            for choice in row.get("choices", []):
                expected_choices[f"  CHOICE: {choice['label']} -> {choice['goto']}\n"] += 1
    for needle, count in expected_lines.items():
        assert text.count(needle) == count, (
            f"screenplay copy count for {needle.strip()!r}: expected {count}, got {text.count(needle)}"
        )
    for needle, count in expected_choices.items():
        assert text.count(needle) == count, f"screenplay choice mismatch for {needle.strip()!r}"
    for key, item in inputs.items():
        scene_text = text.split(f"## {item['scene']['scenes'][0]['name']}", 1)[1]
        scene_text = scene_text.split("\n## ", 1)[0]
        for heading in ("LOCATION:", "CAST:", "WANT:", "STOPS:", "CHANGE:", "BUTTON:", "SINCERE BEAT:"):
            assert heading in scene_text, f"{key} screenplay lacks {heading}"
    assert "### Gameplay wonder checks, after control returns" in text
    best = text.split("### Ten best lines", 1)[1].split("### Three knife names", 1)[0]
    assert len(re.findall(r"(?m)^\d+\. ", best)) == 10, "review sheet must have ten best lines"
    knives = text.split("### Three knife names, pick one", 1)[1].split("### Kronos's treatment", 1)[0]
    assert len(re.findall(r"(?m)^\d+\. ", knives)) == 3, "review sheet must have three knife names"
    for name in ("Dad's Good Knife", "The Sandwich Sickle", "Old Family Recipe"):
        assert name in knives
    review = text.split("### Kronos's treatment of Zeus, every line for veto", 1)[1]
    review = review.split("## Data and wiring contract", 1)[0]
    actual_treatment = [re.sub(r"^K\d+: ", "", line) for line in review.splitlines() if re.match(r"^K\d+: ", line)]
    assert actual_treatment == treatment_lines(inputs), "Kronos veto list is incomplete or out of date"
    assert "CONTEXT-COMPRESSION" not in text
    print(
        "SCREENPLAY MATCH PASS: every game-data line and choice occurs with matching multiplicity; "
        "10 best lines, 3 knife names and the complete Kronos veto list"
    )


def parse_and_dashes(inputs):
    json_paths = [ROOT / "authoring/flags_s1_s3.json"]
    for item in inputs.values():
        json_paths.extend([ROOT / item["scene_path"], ROOT / item["dialogue_path"]])
    for path in json_paths:
        with path.open(encoding="utf-8") as handle:
            json.load(handle)
        print(f"PARSE PASS: {path.relative_to(ROOT).as_posix()}")
    python_paths = [
        ROOT / "tools/check_scenes_s1_s3.py",
        ROOT / "tests/test_scenes_s1_s3.py",
    ]
    for path in python_paths:
        ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        print(f"PARSE PASS: {path.relative_to(ROOT).as_posix()}")

    content_paths = json_paths + [
        ROOT / "knowledge/SCENES-S1-S3.md",
        ROOT / "tools/check_scenes_s1_s3.py",
        ROOT / "tests/test_scenes_s1_s3.py",
    ]
    for path in content_paths:
        text = path.read_text(encoding="utf-8")
        assert "\u2013" not in text and "\u2014" not in text, f"forbidden dash in {path}"
        if path.name != "check_scenes_s1_s3.py":
            assert "CONTEXT" + "-COMPRESSION" not in text, f"compression marker in {path}"
    print(f"DASH PASS: 0 em dashes and 0 en dashes in {len(content_paths)} new content and audit files")


def dormant_route_and_loader():
    """Prove the drafts are content-only without depending on another lane's mirror helper."""
    live_scenes = read_json("data/scenes/all.json")
    live_dialogue = read_json("data/dialogue/all.json")
    live_scene_ids = {row["id"] for row in live_scenes["scenes"]}
    live_dialogue_ids = {row["id"] for row in live_dialogue["dialogue"]}
    new_scene_ids = set()
    new_dialogue_ids = set()
    for stem, _budget, _minimum, _choices, _last in SCENES.values():
        scene = read_json(f"authoring/scenes/{stem}.json")
        dialogue = read_json(f"authoring/dialogue/{stem}.json")
        new_scene_ids.update(row["id"] for row in scene["scenes"])
        new_dialogue_ids.update(row["id"] for row in dialogue["dialogue"])
    assert not new_scene_ids & live_scene_ids
    assert not new_dialogue_ids & live_dialogue_ids
    loader = (ROOT / "game/scripts/pp_data/pp_data.gml").read_text(encoding="utf-8")
    assert 'pp_data_json("scenes/all.json")' in loader
    assert 'pp_data_json("dialogue/all.json")' in loader
    assert "authoring/" not in loader and "authoring\\" not in loader
    print("DORMANT ROUTE PASS: 3 scenes and 45 dialogue rows are absent from live registries")
    print("DORMANT LOADER PASS: pp_data loads only scenes/all.json and dialogue/all.json")


def main() -> int:
    inputs = load_inputs()
    flags = read_json("authoring/flags_s1_s3.json")
    jsonschema.Draft202012Validator({
        "type": "object",
        "required": ["format", "kind", "flags"],
        "additionalProperties": False,
        "properties": {
            "format": {"const": 1},
            "kind": {"const": "flags"},
            "flags": {
                "type": "array",
                "items": {"type": "string", "pattern": "^[a-z][a-z0-9_]*$"},
            },
        },
    }).validate(flags)
    print("SCHEMA PASS: authoring/flags_s1_s3.json against the existing flags shape")
    route_and_budgets(inputs)
    wiring_rehearsal(inputs)
    screenplay_match(inputs)
    dormant_route_and_loader()
    parse_and_dashes(inputs)
    print(
        f"PASS: PP-SCENES-1 audit; S1 {inputs['s1']['longest']}/140, "
        f"S2 {inputs['s2']['longest']}/60, S3 {inputs['s3']['longest']}/90 longest-path words"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
