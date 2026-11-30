# Third party inventory: every asset, font, tool and model this tree touches

Card t_2f0b1f93, written 2026-10-26 by the security-organization-audit lane on node CitadelArana
(desktop). Subject: `D:\AI Agent Automations\Shared\projects\primordial-paradox`.

Why this file exists: `SUBMISSION-CHECKLIST.md` item 2 needs a public repository and a licence a judge
can read, and the choice of that licence is Nayil's. This file does not choose it. It lists what the
tree already carries from other people, under what terms, where that licence text was read, and
whether anything stands in the way of publishing the repository. `LICENCE` and `knowledge/LICENSES.md`
were read and not edited by this card.

Every row names a file, package or script that exists in this tree or on this host, checked on
2026-10-26. A row never states a licence whose text was not read: where the text was not read, the
licence cell says UNKNOWN and the note says what would settle it. The measurements, with the commands,
are in section 5.

## 1. How to read the flag column

- OK: nothing is owed today, either because the item is not distributed with the repository or the
  build, or because its obligation is already met inside this tree and the met copy was checked.
- CHECK: a reading or a decision is still owed before a claim is made, or the obligation arrives only
  if one named thing changes (a frame adopted into art, a live model answer committed, a binary
  vendored, a folder copied instead of cloned).
- BLOCKS PUBLIC REPO: as it sits on disk today this item cannot be published.

Counts: 23 rows, 1 BLOCKS, 6 CHECK, 16 OK. The command that counts them is in section 5, check 6.

## 2. The inventory

| # | Name | Path or package | What it is used for | Licence | Where that licence was read | Flag |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Press Start 2P, by The Press Start 2P Project Authors (cody@zone38.net) | `assets/fonts/PressStart2P-Regular.ttf`, licence at `knowledge/licences/PressStart2P-OFL.txt` | Read by `tools/art/pressstart2p_font.py` and rasterised into `spr_pp_font8` plus the title wordmark; the sheet ships in the game | SIL Open Font License 1.1, Reserved Font Name "Press Start 2P" | `knowledge/licences/PressStart2P-OFL.txt`, read: 4,413 bytes, sha256 `705960c3281a5765ecc0b59bd4ed7ca59eed165748076bc2fc3e8fdbfeb944b0` | OK |
| 2 | OpenStreetMap data and its contributors | `data/maps/southampton_sample.json`, `westminster_sample.json`, `winchester_sample.json`, `data/maps/osm/*.json`, `data/osm_cache/*.json` | Street geometry for the exterior maps; the tile grids are rasterised from these extracts | ODbL 1.0, with the attribution line "(c) OpenStreetMap contributors, Open Database Licence (ODbL) 1.0, https://www.openstreetmap.org/copyright" | `osm3s.copyright` inside `data/osm_cache/southampton_town_quay.json`, and https://www.openstreetmap.org/copyright read 2026-10-26 | CHECK |
| 3 | GameMaker LTS2026 engine and IDE, by YoYo Games Ltd | `game/PrimordialParadox.yyp` and `game/**/*.yy` (the project file only, no engine file is tracked) | The engine and toolchain that builds and runs the game | Proprietary runtime licence plus YoYo Games' Terms of Service; not open source and not in this repository | Vendor pricing and terms FAQ at https://gamemaker.io/en/help/articles/november-2023-pricing-terms-change-faq read 2026-10-26. The Runtime License text itself was NOT read | CHECK |
| 4 | Decompiled copies of two commercial games | `knowledge/study/` (present on disk; `.gitignore` line 1; 0 files tracked by git) | Architectural study only; never shipped, and `tools/check_cleanroom.py` fails the build if anything in `game/` or `data/` names it | None. Their owners' rights; no licence permits redistribution | The path, `.gitignore` and `knowledge/PROVENANCE.md`. The contents were not opened for this card | BLOCKS PUBLIC REPO |
| 5 | CPython 3.14.7 | `C:\Users\naran\AppData\Local\Python\pythoncore-3.14-64\python.exe` | Runs every checker, generator and test in `tools/` and `tests/` | PSF License Agreement | `pythoncore-3.14-64\LICENSE.txt`, read (section A, history of the software) | OK |
| 6 | Pillow 13.0.0 | `PIL` imported by 125 files under `tools/` and `tests/` | Drawing, quantising and measuring every PNG in the tree | MIT-CMU | `pillow-13.0.0.dist-info/METADATA` (`License-Expression: MIT-CMU`) and `.../licenses/LICENSE`, read: "Pillow is licensed under the open source MIT-CMU License" | OK |
| 7 | numpy 2.5.3 | `numpy`, imported by 17 files | Palette and colour arithmetic, image arrays in the checkers | BSD-3-Clause AND 0BSD AND MIT AND Zlib AND CC0-1.0 | `numpy-2.5.3.dist-info/METADATA` (`License-Expression`) and `.../licenses/LICENSE.txt`, read: "Copyright (c) 2005-2025, NumPy Developers. All rights reserved." plus the three BSD conditions | OK |
| 8 | PyYAML 6.0.3 | `yaml`, imported by 7 test and tool files | Reading YAML fixtures and build inputs | MIT | `pyyaml-6.0.3.dist-info/METADATA` (`License: MIT`) and `.../licenses/LICENSE`, read: "Copyright (c) 2017-2021 Ingy döt Net" | OK |
| 9 | jsonschema 4.26.0 | `jsonschema`, imported by `tools/check_data.py` and 2 others; the one package pinned in `tools/requirements.txt` | Enforces every JSON Schema in `data/schemas/`; the data gate fails closed without it | MIT | `jsonschema-4.26.0.dist-info/METADATA` (`License-Expression: MIT`) and `.../licenses/COPYING`, read: "Copyright (c) 2013 Julian Berman" | OK |
| 10 | pytest 9.1.1 | `pytest`, imported by 61 test files | Runs the project's test suite | MIT | `pytest-9.1.1.dist-info/METADATA` (`License-Expression: MIT`) and `.../licenses/LICENSE`, read: "The MIT License (MIT) Copyright (c) 2004 Holger Krekel and others" | OK |
| 11 | requests 2.34.2 | `requests`, imported by `tools/osm_to_map.py` | Fetches Overpass extracts from `overpass-api.de` and `overpass.kumi.systems` | Apache-2.0 | `requests-2.34.2.dist-info/METADATA` (`License: Apache-2.0`) and `.../licenses/LICENSE`, plus a `NOTICE` file in the same folder | OK |
| 12 | kaggle 2.2.4 (Kaggle API client) | `kaggle`, imported by `tools/kaggle_r7.py` and `tools/kaggle_r7_gpu.py` | Pushes and polls the kernel that generated the concept frames | Apache-2.0 | `kaggle-2.2.4.dist-info/METADATA` (`License: Apache License`) and `.../licenses/LICENSE.txt`, read: "Apache License Version 2.0, January 2004" | OK |
| 13 | ffmpeg 9.0.2, gyan.dev full build | `C:\Users\naran\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_...\bin\ffmpeg.exe`; called through `play_demo.ffmpeg_path()` | Screen recording for the demo captures and audio/video encoding (the `.mp3` and `.ogg` renders) | GPL, with version 3 code enabled: the binary's own `-version` line reports `--enable-gpl --enable-version3` | The binary's own `-version` output, read on this host, including its `configuration:` line | CHECK |
| 14 | stabilityai/stable-diffusion-xl-base-1.0 | Referenced at `tools/kaggle/r7_concepts/script.py` line 147 (rung 1 and rung 2 of the model ladder). No weights in this tree (0 `*.safetensors` or `*.ckpt` measured) | Generated the four R7 concept frames on a Kaggle GPU; no such frame is committed (0 hash matches, section 5 check 3) | CreativeML Open RAIL++-M, dated July 26, 2023, Copyright (c) 2023 Stability AI | https://huggingface.co/stabilityai/stable-diffusion-xl-base-1.0/resolve/main/LICENSE.md read 2026-10-26 | OK |
| 15 | nerijs/pixel-art-xl (LoRA) | Referenced at the same script, `"lora": "nerijs/pixel-art-xl"` on all four subjects; effective on two per `output/kaggle_r7/concepts_gpu/r7_manifest.json` | Pixel style adapter applied to the SDXL frames above | CreativeML Open RAIL-M (declared `license: creativeml-openrail-m` in the model card front matter) | The model card at https://huggingface.co/nerijs/pixel-art-xl/raw/main/README.md (front matter) and the RAIL-M text at https://huggingface.co/spaces/CompVis/stable-diffusion-license/raw/main/license.txt, both read 2026-10-26 | OK |
| 16 | stabilityai/sdxl-turbo | Referenced at the same script line 151 (rung 3, the last fallback) | Never loaded in the recorded run; the manifest names only the base model | Stability AI Community License Agreement, last updated July 5, 2024 | https://huggingface.co/stabilityai/sdxl-turbo/raw/main/LICENSE.md read 2026-10-26 | OK |
| 17 | keras/sam3, the SAM 3 promptable concept segmenter (Meta weights, Keras port) | Referenced at `tools/kaggle/r7_concepts/script.py` line 328 and `kernel-metadata.json` line 16; mounted read only on the kernel, never downloaded here | Silhouette segmentation of the concept frames; the masks were a measurement, no mask is committed | SAM License (Meta), and the Kaggle model page itself shows no licence line that could be read | The SAM 3 licence text at https://raw.githubusercontent.com/facebookresearch/sam3/main/LICENSE, "SAM License, Last Updated: November 19, 2025", read 2026-10-26. https://www.kaggle.com/models/keras/sam3 was read and carries no licence section | CHECK |
| 18 | diffusers, accelerate, keras-hub | Installed inside the Kaggle kernel by `ensure()` calls at `tools/kaggle/r7_concepts/script.py` lines 38 to 40; not installed on this host | Load the SDXL pipeline and the SAM 3 preset in the kernel | Apache License 2.0 for all three | https://raw.githubusercontent.com/huggingface/diffusers/main/LICENSE, .../huggingface/accelerate/main/LICENSE and .../keras-team/keras-hub/master/LICENSE, all read 2026-10-26 (Apache 2.0 text, keras-hub adding "Copyright 2024, KerasHub authors") | OK |
| 19 | torch 2.14.0, transformers 5.5.4, safetensors 0.8.0 | Installed on this host under `pythoncore-3.11-64\Lib\site-packages`; `torch` is imported only by the Kaggle script | Inference runtime and weight loading in the kernel; the 3.11 environment is not the one the project's checks use | torch: Apache-2.0 AND Apache-2.0 WITH LLVM-exception AND BSD-2-Clause AND BSD-3-Clause AND BSL-1.0 AND MIT. transformers: Apache 2.0. safetensors: Apache License 2.0 | `torch-2.14.0.dist-info/licenses/LICENSE` (starts "From PyTorch:"), `transformers-5.5.4.dist-info/licenses/LICENSE`, `safetensors-0.8.0.dist-info/licenses/LICENSE` (starts "Apache License Version 2.0"), all read | OK |
| 20 | Meta Model API models: `muse-spark-1.3` (chat and vision) and `muse-image-1.0` (image) | `tools/meta_client.py` is the only file with the HTTP shapes; the recorded answers are `data/ai_cache/*.json` (6 entries) and `data/meta_bake.json` (18 rows) | The talk judge, the eye critic, and the concept and diagram image path | UNKNOWN. The service terms were not read for this card | Nothing read. Would be settled by reading the API's own terms page for `api.meta.ai` and the model card for each model id | CHECK |
| 21 | Google Gemini API models, `gemini-3.5-flash` family | `tools/eye_critic.py`, `tools/eye_drive.py`, `tools/ear_critic.py`; hosts `generativelanguage.googleapis.com` and `ai.google.dev` | Vision and audio review of captured frames and renders, as a second opinion beside the project's own checkers | UNKNOWN. The API terms were not read for this card | Nothing read. The model ids are recorded in `knowledge/GEMINI-EYE-DRIVE-2026-10-24.md`, which also records that no model answered in that run | OK |
| 22 | Meta open weights: Muse Glimmer 30B | Named in `tools/meta_client.py` and in `arananet/meta-hackathon/BONUS-PLAN-2026-10-26.md` section 3.1. No weights in this tree (0 `*.gguf` measured) | Nothing yet. It is the model the bonus prize route would name | Apache License 2.0, quoted from the model page (P4) in BONUS-PLAN section 3.2 | `BONUS-PLAN-2026-10-26.md` section 3.2, which quotes the page read 2026-10-26 09:55 PDT. The page itself was not re-read for this card | OK |
| 23 | Meta open weights: Muse Spark Open 816B (BF16 and NVFP4) | Named in the same BONUS-PLAN section 3.1 | Nothing yet, and nothing may be, without a sign in and a licence acceptance | UNKNOWN. BONUS-PLAN records that `LICENSE.md` and `USE_POLICY.md` in the Hugging Face repository were not read | Nothing read. Would be settled by reading `LICENSE.md` and `USE_POLICY.md` in `meta-models/Muse-Spark-Open-816B-A42B` | CHECK |

## 3. The rows that constrain the choice

Only the rows that change what an outbound licence may say, or what may be published at all.

1. **Row 2, OpenStreetMap, is the one that binds the LICENCE text.** The map geometry and the tile
   grids rasterised from it are a derived database under ODbL 1.0, which is share alike. An MIT or
   Apache 2.0 grant written over the whole repository would be wrong about those files: a
   redistributor of them inherits ODbL, and cannot be told otherwise by a grant made here. The
   existing `LICENCE` already carves this out in section 3, and `CREDITS.md` section 3 carries the
   line byte for byte. Any new licence file must keep that carve-out, and the two ways to keep it are
   a scope sentence in the new file or a separate notice beside it. This is a drafting question for
   Nayil, not a choice this card makes.
2. **Row 1, the font, cannot be relicensed either**, and its notice already travels correctly. The
   copy inside the build at `data/credits.json` was compared with the file on disk and is identical
   (4,413 bytes, same sha256). Nothing to do here except not to lose it: the notice lives in `data/`,
   which is the folder that gets mirrored into the game bundle, and `knowledge/` does not ship.
3. **Row 3, GameMaker, splits the repository from the build.** The repository holds `.yyp` and `.yy`
   text files that are Nayil's own, so a permissive source licence is possible. An exported executable
   embeds the YoYo runtime, and what may be done with that executable is set by the Runtime License,
   not by any licence in this tree. The Runtime License text was not read, so the honest position
   today is: the source repository and the exported game are two different distributions, and the
   second one's terms are still UNKNOWN.
4. **Row 4 is the only hard block.** `knowledge/study/` sits inside the project folder and holds
   decompiled copies of two commercial games. Git already excludes it (`.gitignore` line 1, 0 tracked
   files measured), so a public repository cloned from git never contains it. Anything that publishes
   the folder rather than the repository (a zip, a drive share, a copied tree) publishes it. The check
   is one command before publishing: `git ls-files knowledge/study | wc -l` must print 0, and the
   publish step must be `git push`, never a folder copy.
5. **Rows 14 to 16 are the ones that would bite if a model frame were ever adopted into the art.**
   Today none is: 0 of the 267 tracked media files match any of the 5,755 files in the model lane's
   own output directories, by sha256 (section 5, check 3). The recorded R7 run used
   `stable-diffusion-xl-base-1.0` with the `nerijs/pixel-art-xl` LoRA, so if that changes, two
   obligations arrive with it: the RAIL use based restrictions travel with the output and a
   redistributor inherits them, and if the ladder ever falls to `sdxl-turbo` instead, the Stability
   Community License asks for registration at stability.ai/community-license for commercial use and
   for the line "Powered by Stability AI". Neither of those can be satisfied by an MIT or Apache grant.
   The cheaper answer is to keep the arm's length that exists today: concept frames stay in
   `output/`, the art stays generated by `tools/art/*`.
6. **Rows 20, 21 and 23 are a write-up risk, not a file risk.** Nothing from the Meta Model API is in the
   tree as a model answer: all 6 `data/ai_cache` entries are `backend: mock` and `network: false`, and
   all 18 rows of `data/meta_bake.json` are `source: fallback` with 0 live calls. So the game's talk
   lines that are shown are the author's own fallback lines. The Google review lane is in the same
   position from the other side: the reports that quote it (`knowledge/GEMINI-*.md`) are untracked, so
   a clone from git carries none of that text either. A submission that claims it runs Meta open
   weights, or that quotes a Meta or Gemini model's words as shipped content, would be claiming
   something the repository does not support today. Muse Glimmer is Apache 2.0 and Muse Spark Open is
   UNKNOWN, so even a future run has to be described as "open weights under the Muse Model License"
   only after that licence has been read.
7. **Row 13, ffmpeg, is a packaging rule.** The binary on this host enables GPL code and version 3
   (`--enable-gpl --enable-version3`). Video and audio that it encodes are not thereby GPL, and
   nothing about the current tree is affected. What would be affected is any attempt to vendor the
   binary into the repository to make the build reproducible: that would put GPLv3 code in a
   repository whose licence is being chosen for something else.
8. **Rows 5 to 12 and 18 to 19 are tools, not shipped parts.** None of them is vendored, none is in
   the build, and the repository redistributes none of their code, so no notice is owed. `tools/requirements.txt`
   names only `jsonschema>=4.20`, and there is no `.venv` in the tree (measured: absent). If the
   repository ever ships a wheel, a lock file or a bundled executable, this row group changes from OK
   to a notice obligation.

## 4. What a reader of the repository would conclude today

Three third party things travel with the game: one font under the OFL, OpenStreetMap data under ODbL,
and the GameMaker runtime under YoYo's licence for the exported build only. Everything else the game
draws, plays, reads and shows was made in this project. `CREDITS.md` already states that, and this
inventory adds nothing to what the build owes; what it adds is the measured proof that the statement
is still true on 2026-10-26, and the list of places where it would stop being true.

The ten GML libraries recorded in `knowledge/LICENSES.md` are not in this table on purpose. None of
them, nor any other vendored library, is in this tree: `game/scripts/` holds 25 modules, every one of
them named `pp_*`, with 40 tracked `.gml` files in total and no third party folder beside them. Those
rows in `LICENSES.md` are pre approved options, and a library becomes a row of this table the day its
first file lands in `game/`.

Reference material that was read and not reproduced (Wikipedia under CC BY-SA 4.0, the NESdev wiki on
PPU behaviour, the official GameMaker manual) is recorded in `CREDITS.md` section 7 and owes no notice
here, because no text of it is in the repository and the facts it supplied are not copyrightable
expression. That claim is theirs to make and was not re-measured by this card.

## 5. The measurements

All run 2026-10-26 on node CitadelArana, read only, with
`C:/Users/naran/AppData/Local/Python/pythoncore-3.14-64/python.exe`.

1. **Which packages the tree actually imports** (`classify_imports.py`, this card's workspace):
   parsed every `.py` under `tools/` and `tests/` with `ast` and sorted each top level import into
   stdlib, local module, or third party. Result: 10 third party names. Six run on this host
   (`PIL`, `jsonschema`, `numpy`, `pytest`, `requests`, `yaml`), one is the host's Kaggle client
   (`kaggle`), and three belong to the Kaggle kernel (`diffusers`, `keras_hub`, `torch`).
   `cue_cut_v3` is a project file at `assets/audio/pp_drive/cue_cut_v3.py` and not a package, and
   `kaggle` resolves to the pip package rather than to the `tools/kaggle/` folder beside it.
2. **Installed versions** (`pip list` in the pinned interpreter): pillow 13.0.0, numpy 2.5.3,
   PyYAML 6.0.3, jsonschema 4.26.0, pytest 9.1.1, requests 2.34.2, kaggle 2.2.4.
3. **Are any model outputs committed?** (`compare_model_output.py`, then `compare_wide.py`): hashed
   all 267 tracked media files (243 distinct hashes) against 5,755 images and audio files under the
   model lane's own roots (`arananet/compute-2026-10-20/kaggle-concept-art`, `output/kaggle_r7`,
   quantised `_nes` variants included): 0 matches. Widened to 7,783 files under
   `projects/arananet` and `output/`: 215 matches, and every one of them is a copy of this project's
   own file inside its own built tree (`output/PrimordialParadox/...`), with 0 paths under
   `projects/arananet`.
4. **The font notice inside the build** (`verify_credits_notice.py`): `data/credits.json`
   `licences[0].text` is 4,413 bytes, sha256 `705960c3...944b0`, identical to
   `knowledge/licences/PressStart2P-OFL.txt`, and the declared `sha256` and `bytes` fields match the
   file on disk. The ODbL row carries the attribution line (105 bytes) and no full legal code, which
   is what ODbL asks for.
5. **Attribution that travels inside the data**: `data/maps/southampton_sample.json` carries
   `source.attribution` with the ODbL line, and `data/osm_cache/southampton_town_quay.json` carries
   `generator: Overpass API 0.7.62.11` and `osm3s.copyright: "The data included in this document is
   from www.openstreetmap.org. The data is made available under ODbL."`
6. **Row counts** (`count_rows.py`, this card's workspace): parses the table in section 2 and prints
   the row total and the flag totals. Output on this version of the file: 23 rows, 16 OK, 6 CHECK,
   1 BLOCKS.

No file was moved, renamed, deleted or edited outside the creation of this document. `LICENCE`,
`knowledge/LICENSES.md` and `data/sprite_redraw_queue.json` were read and left alone. Nothing was
posted, pushed, uploaded or spent, and no secret, token or login file was opened.
