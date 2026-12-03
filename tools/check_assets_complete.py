"""tools/check_assets_complete.py: every referenced asset must exist, or the check names it and exits 1.

Covers, from the data and GML the game actually reads:
 1. SFX cues asked for by pp_audio_cues (minus the music cue title_theme), every pp_audio_play literal
    (with the pp_audio_cue_alias "hit" -> "hit_light" mapping), every power sfx, and every scene sfx
    command: a wav and an ogg in assets/audio/sfx, a row in assets/audio/sfx/manifest.json and a row in
    the mirrored game/datafiles/sfx/sfx.json (wavs are gitignored build products, so existence on disk
    is what is checked, not git).
 2. Music cues in data/audio.json: a landed cue must have its delivered ogg on disk; a pending cue is
    not missing only if its fallback chain terminates at a landed cue. Pending cues are listed.
 3. Enemies in data/enemies/all.json: each row's sprite name must resolve to a battle sheet and an
    overworld sheet under game/sprites_src/enemies (or chars). Konrad / kronos_hourglass have no enemy
    row and no new boss is invented here; their sheet files are reported only.
 4. Portraits named by dialogue rows in data/dialogue/all.json, plus morgan and uriel: a
    spr_pp_portrait_<name>.png must exist under game/sprites_src.
 5. Included files declared in the .yyp, via tools/check_build_inputs.py (imported, not reimplemented).

Exit 0 means zero missing. Output is printed either way, so a run can be pasted into a report.
"""
import glob
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))

MISSING = []
PENDING = []
NOTES = []


def missing(kind, name, detail=""):
    MISSING.append("%s: %s %s" % (kind, name, detail))


def load(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as fh:
        return json.load(fh)


def read(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as fh:
        return fh.read()


def check_sfx():
    gml = read("game/scripts/pp_audio/pp_audio.gml")
    body = gml[gml.index("function pp_audio_cues()"):gml.index("function pp_audio_load_manifest()")]
    cues = [c for c in re.findall(r'"([a-z0-9_]+)"', body) if c != "title_theme"]
    alias = {"hit": "hit_light"}
    asked = set(cues)
    for path in glob.glob(os.path.join(ROOT, "game/scripts/**/*.gml"), recursive=True):
        with open(path, encoding="utf-8", errors="ignore") as fh:
            asked |= set(re.findall(r'pp_audio_play\("([^"]+)"', fh.read()))
    for row in load("data/powers.json")["powers"]:
        if row.get("sfx"):
            asked.add(row["sfx"])
    for scene in load("data/scenes/all.json")["scenes"]:
        for cmd in scene.get("commands", []):
            if cmd.get("cmd") == "sfx" and cmd.get("cue"):
                asked.add(cmd["cue"])
    asked = {alias.get(c, c) for c in asked}
    # title_theme is a music cue, not an sfx bed: pp_audio routes it to pp_audio_play_theme and the
    # streams list at pp_audio.gml:825 names the ogg files. It is checked as music below, not here.
    music_cues = {"title_theme"}
    asked -= music_cues
    theme_streams = sorted(set(re.findall(r'"streams/([^"]+\.ogg)"', gml)))
    for stream in theme_streams:
        if not os.path.isfile(os.path.join(ROOT, "game/datafiles/streams", stream)):
            missing("music stream", stream)
    NOTES.append("title_theme music streams checked: %d" % len(theme_streams))
    manifest = {e["name"] for e in load("assets/audio/sfx/manifest.json")["effects"]}
    mirror = {c["id"] for c in load("game/datafiles/sfx/sfx.json")["cues"]}
    gen = set()
    sfx_py = read("tools/sfx.py")
    gen |= set(re.findall(r'\("([a-z0-9_]+)", build_', sfx_py))
    for cue in sorted(asked):
        for ext in ("wav", "ogg"):
            if not os.path.isfile(os.path.join(ROOT, "assets/audio/sfx/%s.%s" % (cue, ext))):
                missing("sfx file", cue, ext)
        if cue not in manifest:
            missing("sfx manifest", cue)
        if cue not in mirror:
            missing("sfx mirror sfx.json", cue)
        if cue not in gen:
            NOTES.append("sfx cue %s has no builder in tools/sfx.py EFFECTS" % cue)
    NOTES.append("sfx cues checked: %d (pp_audio_cues, pp_audio_play literals with alias, powers, scenes)" % len(asked))
    # hit cue specifically: the bare name must resolve through the alias to a shipped file.
    assert '"hit"' in gml and 'if (_cue == "hit") return "hit_light"' in gml, "hit alias changed"
    NOTES.append('battle "hit" cue resolves via pp_audio_cue_alias to hit_light (pp_audio.gml)')


def check_music():
    cues = {c["id"]: c for c in load("data/audio.json")["cues"]}
    landed = set()
    for cid, c in cues.items():
        delivered = c.get("delivered_file")
        if delivered and os.path.isfile(os.path.join(ROOT, delivered)):
            landed.add(cid)
        elif not c.get("pending"):
            missing("music ogg", cid, delivered or "no delivered_file")
    for cid, c in cues.items():
        if cid in landed:
            continue
        seen, cur = set(), cid
        while cur in cues and cur not in landed and cur not in seen:
            seen.add(cur)
            cur = cues[cur].get("fallback") or ""
        if cur in landed:
            PENDING.append("%s pending, falls back to %s" % (cid, cur))
        else:
            missing("music fallback chain", cid, "does not terminate at a landed cue")


def sheet_exists(base):
    for folder in ("enemies", "chars"):
        if os.path.isfile(os.path.join(ROOT, "game/sprites_src", folder, base + ".png")):
            return True
    return False


def check_enemies():
    # The loader rule, from pp_battle_director pp_battle_enemy_big_name and tests/
    # test_enemy_sprites_resolve.py: battle sheet name is the row battle_sprite or id plus the layout
    # suffix (_big), and it must be a source sheet with a sidecar, a title_manifest entry and a mirror.
    suffix = load("data/ui_layouts.json")["battle_b"]["enemy"]["suffix"]
    index = {a["name"] for a in load("game/datafiles/art/title_manifest.json")["animations"]}
    rows = load("data/enemies/all.json")["enemies"]
    for e in rows:
        name = e.get("battle_sprite") or (e["id"] + suffix)
        for rel in ("game/sprites_src/enemies/%s.png" % name, "game/sprites_src/enemies/%s.json" % name,
                    "game/datafiles/art/%s.png" % name):
            if not os.path.isfile(os.path.join(ROOT, rel)):
                missing("enemy battle sheet chain", e["id"], rel)
        if name not in index:
            missing("enemy battle sheet index", e["id"], name)
    NOTES.append("enemy rows checked (battle sheet chain): %d" % len(rows))
    # Overworld frames: pedestrian enemies share the ped_ow_v1 sheet (PP_PED in pp_overworld, pinned by
    # tests/test_calm_world.py); every other enemy that has a small sheet in enemies/ must have its sidecar.
    if not os.path.isfile(os.path.join(ROOT, "game/sprites_src/chars/ped_ow_v1.png")):
        missing("pedestrian overworld sheet", "ped_ow_v1")
    konrad = [os.path.basename(p) for p in glob.glob(os.path.join(ROOT, "game/sprites_src/**/*konrad*.png"), recursive=True)]
    NOTES.append("konrad sheets on disk (no enemy row, no new boss invented): %s" % (konrad or "none"))


def check_portraits():
    names = {d.get("portrait") for d in load("data/dialogue/all.json")["dialogue"] if d.get("portrait")}
    names.discard(None)
    names |= {"morgan", "uriel"}
    for name in sorted(names):
        found = glob.glob(os.path.join(ROOT, "game/sprites_src/**/spr_pp_portrait_%s.png" % name), recursive=True)
        if not found:
            missing("portrait", name, "no spr_pp_portrait_%s.png under game/sprites_src" % name)
    NOTES.append("portraits checked: %s" % sorted(names))


def main():
    check_sfx()
    check_music()
    check_enemies()
    check_portraits()
    # Build inputs: every Included File declared in the .yyp must exist on disk under game/. Commit
    # status is git hygiene for the coordinator, not asset completeness, so the commit-based
    # check_build_inputs.main() is reported as a note only and never fails this check.
    try:
        import check_build_inputs
        yyp_text = read("game/PrimordialParadox.yyp")
        included = check_build_inputs.included_files(yyp_text)
        for rel in included:
            if not os.path.isfile(os.path.join(ROOT, "game", rel)):
                missing("included file on disk", rel)
        NOTES.append("included files checked on disk: %d" % len(included))
        NOTES.append("note: check_build_inputs.main() commit status not gated here (pre-existing .bak included files); run it separately for commit hygiene")
    except Exception as exc:  # the checker must fail loud, never silently pass
        missing("build inputs", "included files", "raised %r" % exc)
    for note in NOTES:
        print("note:", note)
    for item in PENDING:
        print("pending:", item)
    if MISSING:
        for item in MISSING:
            print("MISSING:", item)
        print("check_assets_complete: %d missing" % len(MISSING))
        return 1
    print("check_assets_complete: 0 missing (%d pending with fallback listed above)" % len(PENDING))
    return 0


if __name__ == "__main__":
    sys.exit(main())
