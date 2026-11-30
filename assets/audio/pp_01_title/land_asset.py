"""land_asset.py: put the winning title theme build where PP-01 expects it, and keep the other.

Card R37 output path is assets/audio/pp_01_title/. This script does the three file operations
the card asks for, and nothing else:

  1. the winning render becomes pp_01_title.wav, .mp3, .ogg and .mid, copied byte for byte
     from the build that was measured (no re-render, so the landed asset is the file the
     comparison scored);
  2. its loop report becomes pp_01_title_loop.json with every path inside it rewritten to the
     landed file names, so nothing in the report points at a build folder;
  3. the losing candidate is kept beside it under its own build name, as
     pp_01_title_alt_<build>.ogg and .mp3, which is the archive name this folder uses: the
     build's own name, not a version number.

Every copy is checked by sha256 against its source before it is reported as done.

    python assets/audio/pp_01_title/land_asset.py
"""

import hashlib
import json
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
AUDIO = os.path.dirname(HERE)
V5 = os.path.join(AUDIO, "title_theme_v5")
V4 = os.path.join(AUDIO, "title_theme_v4")

WINNER = {"wav": "title_theme_v5.wav", "mp3": "title_theme_v5.mp3",
          "ogg": "title_theme_v5.ogg", "mid": "title_theme_v5.mid"}
WINNER_LOOP = "title_theme_v5_loop.json"
LOSER = {"ogg": "title_theme_v4_medium.ogg", "mp3": "title_theme_v4_medium.mp3"}
LOSER_LOOP = "title_theme_v4_medium_loop.json"
LOSER_STEM = "pp_01_title_alt_v4_medium"


def sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def copy_checked(source, target):
    shutil.copyfile(source, target)
    source_hash = sha256(source)
    target_hash = sha256(target)
    if source_hash != target_hash:
        raise SystemExit("copy failed the hash check: %s" % target)
    return {"file": os.path.basename(target), "bytes": os.path.getsize(target),
            "sha256": target_hash, "from": os.path.basename(source)}


def rewrite_loop(source_json, target_json, mapping):
    with open(source_json, "r", encoding="utf-8") as handle:
        loop = json.load(handle)

    def rewrite(value):
        if isinstance(value, dict):
            return {key: rewrite(item) for key, item in value.items()}
        if isinstance(value, list):
            return [rewrite(item) for item in value]
        if isinstance(value, str):
            base = os.path.basename(value.replace("\\", "/"))
            return mapping.get(base, value)
        return value

    loop = rewrite(loop)
    loop["landed_by"] = "assets/audio/pp_01_title/land_asset.py"
    loop["landed_from"] = os.path.basename(source_json)
    with open(target_json, "w", encoding="utf-8", newline="\n") as handle:
        json.dump(loop, handle, indent=2)
        handle.write("\n")
    return target_json


def main():
    landed = []
    for extension, name in WINNER.items():
        landed.append(copy_checked(os.path.join(V5, name),
                                   os.path.join(HERE, "pp_01_title." + extension)))
    loop = rewrite_loop(
        os.path.join(V5, WINNER_LOOP),
        os.path.join(HERE, "pp_01_title_loop.json"),
        {name: "pp_01_title." + extension for extension, name in WINNER.items()},
    )
    print("loop report: %s" % os.path.basename(loop))

    archived = []
    for extension, name in LOSER.items():
        archived.append(copy_checked(os.path.join(V4, name),
                                     os.path.join(HERE, "%s.%s" % (LOSER_STEM, extension))))
    rewrite_loop(
        os.path.join(V4, LOSER_LOOP),
        os.path.join(HERE, "%s_loop.json" % LOSER_STEM),
        {name: "%s.%s" % (LOSER_STEM, extension) for extension, name in LOSER.items()},
    )

    for row in landed:
        print("landed   %-22s %9d bytes  %s" % (row["file"], row["bytes"], row["sha256"][:16]))
    for row in archived:
        print("archive  %-22s %9d bytes  %s" % (row["file"], row["bytes"], row["sha256"][:16]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
