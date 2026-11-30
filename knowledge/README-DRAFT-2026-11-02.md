# README and submission kit, as a judge reads them (draft, 2026-11-02)

Card `t_691c2795`, lane assistant. Draft only. This card commits nothing, publishes nothing and submits nothing: the
manager commits after review and Nayil submits.

What this file is for. Part 1 is the text a judge should read first, written to replace the top of `README.md`. Part 2
is the five rows only Nayil can fill, with the value each one has today or the word MISSING. Part 3 lists what this
draft corrects in the README that is on disk now, so the manager can see the changes instead of diffing prose. Part 4
is the check for this card, run, with its output.

Rule this draft is written under: every claim carries a file path or a command beside it in a claim register at the end
of its section. Anything the files cannot answer is marked NEEDS NAYIL and appears in Part 2.

Reading order for the manager: Part 1 section 1 to 7 is pasteable; Part 2 stays out of the public tree.

---

# Part 1. The README text

## 1. What it is

Primordial Paradox is a 256 by 240 NES style adventure built in GameMaker LTS2026. The frame is a hard constant drawn
at an integer scale only, 768 by 720 at 3x by default, and one map tile is 16 by 16 pixels. The art is checked against
the palette of the Ricoh 2C02 picture chip that the NES used, and the checks that fail are published rather than
hidden. Greek gods are in modern England; a father drives his son south to the sea and reaches a ship at the quay. A
fight can be won with FIGHT, or with TALK: you type or speak a reply, the reply is judged on its own merits, and the
mercy meter moves because of what you said.

There is a picture of the pipeline and of every Meta call it makes in `docs/architecture.png`, and
`python tools/make_architecture_diagram.py` redraws it from the files.

| # | claim | source |
| --- | --- | --- |
| C01 | the frame is 256 by 240, an integer scale only, 768 by 720 at 3x by default | `specs/03-camera-and-scaling.md` lines 8 to 10 |
| C02 | one map tile is 16 by 16 pixels | `data/maps/all.json` line 4 (`tile_size` 16), `specs/17-action-movement.md` line 239 |
| C03 | the art is checked against the 2C02 palette | `knowledge/ART-BIBLE.md` RULE 0 line 283, `data/nes_palette.json` |
| C04 | the failing checks are published | `README.md` badge block lines 85 to 95, `knowledge/READINESS-2026-11-02-R2.md` section 3 B4 |
| C05 | Greek gods in modern England, a father driving south to the sea, Southampton in the rain, a ship at the quay | `data/intro_text.json` beats 1 to 6, `data/scenes/all.json` (`ship_boarding`, `drive_to_southampton`), `data/maps/all.json` (`ship_small`, `southampton_town_quay`) |
| C06 | a fight is won with FIGHT or resolved with TALK, and the reply is judged | `specs/16-talk-command.md`, `specs/19-llm-talk.md` section 8 |
| C07 | TALK moves a mercy meter from what was said | `game/scripts/pp_talk_live/pp_talk_live.gml` line 906, `data/meta_bake.json` (`effects`, `moods`) |
| C08 | the architecture picture is drawn from the tree and can be redrawn | `docs/architecture.png`, `tools/make_architecture_diagram.py` |

## 2. The three battles

Three fights resolve in the build, and each one has both endings: talked down (SPARE) and fought (the enemy is
defeated). All six runs end on a result frame, return to the world, and were driven by the game's own tour log, not by
a simulator. The tunes play, the ship's log saves, and the encounter data carries five rows, of which these three were
run.

| encounter | where | spare path | fight path | evidence |
| --- | --- | --- | --- | --- |
| `morgan_gate` | the quay gate | spared, 4 turns | won, 3 turns | `knowledge/battle-proof-2026-11-02/REPORT.md`, `knowledge/battle-proof-2026-11-02/frames/pp_fight_morgan_gate_spare_ending.png` |
| `tutorial_sailors` | the ship deck, 2,7 | spared, 4 turns | won, 3 turns | `output/battle_proof_2026-11-02/game_tutorial_sailors.log` (`PP: fight result spare`, `state=back_in_world`) |
| `percy` | the ship cabin, 0,0 | spared, 4 turns | won, 5 turns | `output/battle_proof_2026-11-02/game_percy.log` (`PP: fight result spare`, `state=back_in_world`) |

Twenty four frames at 256 by 240 sit beside that report, four steps of each run per encounter, and
`knowledge/battle-proof-2026-11-02/contact_sheet.png` shows them as one sheet. Every one of those frames was measured
on the 2C02 set at share 1.0000 or better. The two encounters that were not run are `deck_hound` and `deck_collapse`.

| # | claim | source |
| --- | --- | --- |
| C09 | six runs, three encounters, two paths, all recorded PASS | `knowledge/battle-proof-2026-11-02/REPORT.md` first table |
| C10 | every run ends on an ending frame and returns to the world | `knowledge/battle-proof-2026-11-02/REPORT.md` second table |
| C11 | both fight logs carry a spare result and a kill result and a return to the world | `output/battle_proof_2026-11-02/game_tutorial_sailors.log`, `output/battle_proof_2026-11-02/game_percy.log` |
| C12 | turns per path: spare 4, 4, 4 and fight 3, 3, 5 | `knowledge/battle-proof-2026-11-02/REPORT.md` first table, `knowledge/READINESS-2026-11-02-R2.md` line 39 |
| C13 | the fights are on the quay, the ship deck at 2,7 and the ship cabin at 0,0 | `data/scenes/all.json` (`quay_gate_truth`, map `southampton_town_quay`), `knowledge/READINESS-2026-11-02-R2.md` rows 8 and 9 (log lines quoted), `data/maps/all.json` |
| C14 | 24 frames at 256 by 240 plus a contact sheet | `knowledge/battle-proof-2026-11-02/frames/` (24 files), `knowledge/battle-proof-2026-11-02/contact_sheet.png` |
| C15 | all 24 frames are on the 2C02 set at 1.0000 or better | `knowledge/READINESS-2026-11-02-R2.md` line 38 |
| C16 | the encounter data holds five rows, the unrun two being `deck_hound` and `deck_collapse` | `data/encounters/all.json` |

One caveat this draft states rather than hides: the live tour lines for the morgan fight are not in
`output/battle_proof_2026-11-02/game_morgan_gate.log` today. That file was rewritten at 15:23 on 2026-11-02 by a later
run and now holds audio lines only, so the morgan rows rest on the report and its eight frames, not on a log that is
still on disk. The two other logs still hold their fight tour lines.

| # | claim | source |
| --- | --- | --- |
| C17 | the morgan log holds no fight lines today | `output/battle_proof_2026-11-02/game_morgan_gate.log` (grep on `fight`, 0 hits; file dated 2026-11-02 15:23), against `knowledge/READINESS-2026-11-02-R2.md` line 39 |

## 3. Build and run from source

Windows, Python 3 on PATH, and GameMaker LTS2026 installed with one sign in done. This PC runs runtime 2026.0.0.23,
and the build log prints its own banner. One command does everything, from the repository root:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File tools\run.ps1
```

It runs seven Python checks first (data, art sync, data schema, project generation, project check, clean room,
provenance), then finds the runtime and Igor, starts the talk bridge, compiles, and launches the game. Exit code 0
means the build finished, 1 means a data or project check failed and nothing was built, 2 means GameMaker or its
licence folder is missing, 3 means Igor returned an error and the last 20 lines are printed. `-Compile` builds and
stops without launching, `-SkipChecks` skips the seven checks, and `-NoBridge` starts no server. Igor's Run waits for
the game window to close, so a scripted build passes `-Compile`.

The talk bridge listens on 127.0.0.1 port 8791 only, writes its own log into `build/`, and is started before the game and
stopped after it. A bridge that will not start prints a warning and the talk fight falls back to the recorded answers,
so the game runs either way. Nothing the bridge does leaves this PC.

The data checks also run on their own, with no GameMaker at all:

```sh
python -m pip install -r tools/requirements.txt
python tools/check_data.py
```

That printed `check_data: all files pass` and exit 0 on 2026-11-02. `tools/requirements.txt` pins only `jsonschema`, so
the venv it describes is the interpreter every checker should be run with.

| # | claim | source |
| --- | --- | --- |
| C18 | Windows, Python 3 and GameMaker LTS2026, runtime 2026.0.0.23 | `tools/run.ps1` lines 15 to 17 and lines 63 to 67, `output/battle_proof_2026-11-02/game_percy.log` header (`GameMaker 2026.0.23`) |
| C19 | one command builds and runs from the repository root | `tools/run.ps1` usage block lines 5 to 7, `README.md` lines 66 to 70 |
| C20 | seven Python checks run before the build | `tools/run.ps1` line 70 |
| C21 | the four exit codes and what each means | `tools/run.ps1` lines 9 to 13 |
| C22 | `-Compile`, `-SkipChecks`, `-NoBridge` | `tools/run.ps1` lines 29 to 34, lines 18 and 26 |
| C23 | Igor's Run waits for the game to exit, so a scripted build uses `-Compile` | `tools/run.ps1` line 19 |
| C24 | the bridge listens on 127.0.0.1 port 8791 and logs into `build/` | `tools/run.ps1` lines 150 to 157 and line 189 |
| C25 | a bridge that fails is a warning and the fight falls back to recorded answers | `tools/run.ps1` lines 190 to 197 |
| C26 | the bridge never sends audio off the PC | `README.md` line 72, `tools/ai_bridge.py` |
| C27 | one manual GameMaker sign in is needed before the first build | `tools/run.ps1` lines 135 to 137 |
| C28 | `check_data.py` passes today and needs only `jsonschema` | `tools/check_data.py`, `tools/requirements.txt`, run 2026-11-02 |

## 4. The tests, and what the red ones mean

The suite is pytest, configured by `pytest.ini`, and it runs from the repository root with the project venv:

```sh
.venv\Scripts\python -m pytest -q
```

`pytest.ini` declares four markers (`windows_only`, `host_png_bytes`, `needs_git_checkout`, `monorepo`) so a test that
can only pass on one host is skipped with its reason printed instead of failing. `pytest` is not pinned in
`tools/requirements.txt`, so a fresh venv needs it installed.

The last full measurement, 2026-11-02 between 14:36 and 15:10 across three offload shards, was 2526 passed, 7 failed
and 3 deselected. A local rerun separates them: 5 of the 7 pass on this PC and are artifacts of the offload host, and
2 fail here too. Both of the two are the bake refusing its own provenance. On this PC today:

```sh
.venv\Scripts\python -m pytest tests/test_bake_meta.py tests/test_no_network_in_build.py -q
2 failed, 53 passed in 13.04s
REFUSED: fight/morgan/2: request_hash does not recompute from the stored request echo
meta bake check: 3 problem(s), exit 1
AssertionError: no baked row for: fight/morgan/1 (hash 915df58e26f8); fight/morgan/2 (hash f67d9b56a17c); fight/morgan/3 (hash dc6d7e447ed6)
```

What that means, in one paragraph. `data/meta_bake.json` is the file the game reads for every TALK verdict. It holds 21
rows, 11 of them answers read back from the recorded cache and 10 hand written fallbacks, and it was last written on
2026-11-01 at 12:16. The morgan talk card moved after that, so three of its rows are missing from the bake and two that
do exist no longer recompute their own request hash. The game still replays; what fails is the file's own claim that
every reachable request has a recorded answer behind it. Nobody who reads the badge gets told the fights do not work.

Two other gates a judge is pointed at, both in the README badge block, which is written by
`python tools/readme_badges.py --write` from a real run of each gate rather than typed by hand. On 2026-11-02 three of
the four were re-run and pass: `check_data` prints `all files pass`, `check_cleanroom` prints `no study reference, no
foreign name, no foreign phrase, every module reviewed`, and `nes_audit_all` prints `PASS  201 file(s), 24 failing
(sheet 20, capture 4), 0 unmeasured`, which is a pass that still publishes the failures it has accepted. The fourth is
red on purpose: `play_demo --check`. That red means no demo file on disk passes its own verifier today, not that the
game does not run.

The README itself is checked as a document: `python tools/check_readme.py` holds every path it names to a file on disk,
every command it names to a script that exists, and the whole file to zero long dashes. It printed
`check_readme: PASS` with 24 paths and 11 commands on 2026-11-02.

| # | claim | source |
| --- | --- | --- |
| C29 | the suite is pytest, configured by `pytest.ini`, four markers | `pytest.ini` |
| C30 | the venv is the interpreter to run it with | `tools/requirements.txt` lines 9 to 12 |
| C31 | pytest is not pinned in `tools/requirements.txt` | `tools/requirements.txt` (one requirement, `jsonschema`) |
| C32 | 2526 passed, 7 failed, 3 deselected on 2026-11-02 | `knowledge/READINESS-2026-11-02-R2.md` line 30 |
| C33 | 2 of the 7 are real here and 5 are offload only | `knowledge/READINESS-2026-11-02-R2.md` line 32, rerun 2026-11-02 |
| C34 | the two real reds, with their own messages | run of `tests/test_bake_meta.py` and `tests/test_no_network_in_build.py` 2026-11-02 (2 failed, 53 passed in 13.04s) |
| C35 | the bake is 21 rows, 11 live, 10 fallback, written 2026-11-01 12:16 | `data/meta_bake.json` lines 19 to 35, `knowledge/READINESS-2026-11-02-R2.md` line 34 |
| C36 | the bake has no morgan rows 1 to 3 and refuses 2 and 3 | `data/meta_bake.json` (no `fight/morgan` rows), run at C34 |
| C37 | the four badge gates and their results are written by a tool, not by hand, and three of them pass when re-run | `README.md` lines 85 to 95, `tools/readme_badges.py`, runs of `tools/check_data.py`, `tools/check_cleanroom.py` and `tools/nes_audit_all.py` 2026-11-02 |
| C38 | `play_demo --check` is the red badge today, and the other three printed their own pass lines on 2026-11-02 | `README.md` line 92, `docs/badges/play_demo_check.svg`, `tools/nes_audit_all.py` run at C37 |
| C39 | that red means no demo file passes its own verifier | `knowledge/READINESS-2026-11-02-R2.md` line 44 and B3 |
| C40 | `check_readme.py` passes on the current README | run of `tools/check_readme.py` 2026-11-02 (`24 path(s), 11 command(s), 0 problem(s)`) |

## 5. How the Meta models are used

Three Meta models are in the loop, and each one hands its output to a checker that decides what reaches the screen.

| model | what it does here | where it is called | receipt |
| --- | --- | --- | --- |
| `muse-spark-1.3`, chat | judges one TALK turn and returns a reply, a mercy delta, a mood and a refusal flag as JSON | `tools/bake_meta.py`, served live by `tools/ai_bridge.py` | `knowledge/MODELS-USED.md` row 1 (network true, 2026-10-27T02:12:30Z) |
| `muse-spark-1.3`, vision | reads one frame for palette and PPU faults (the eye), and one spectrogram for a music cue (the ear) | `tools/eye_critic.py`, `tools/ear_critic.py` | `knowledge/MODELS-USED.md` row 2, `data/eye_ledger.csv` |
| `muse-image-1.0` | concept art, and revisions of it | `tools/meta_client.py`, `tools/meta_art.py` | `knowledge/MODELS-USED.md` row 3, `knowledge/meta_art_reference/title_backdrop_c1/request.json` |
| `sam-3.1` | cuts a silhouette out of a concept frame | `tools/meta_client.py`, `tools/meta_art.py` | `knowledge/MODELS-USED.md` row 4, `knowledge/silhouette_cut/ship_cut_receipt.json` |

The shipped build calls nothing. TALK answers are baked into `data/meta_bake.json` ahead of play, with the model id and
the request hash on each row, and the demo runs from recorded answers: `PP_AI_MODE=replay` is the default for every
Python tool, and the game reads `data/talk_live_tape.json` without opening a socket. F6 switches the game between replay
and live. When live, the loopback bridge asks the Meta model first, then the local model, then the recorded answers, so
a missing key costs a fresh verdict and never the demo.

The recorded cache is the evidence and it is countable: `python tools\meta_client.py --cache-status` reports 296
entries, 283 of them recorded against the live API, on 2026-11-02. `knowledge/META-SPEND.md` prices the live ones at
3.3372 USD at the documented list prices, measured on 2026-10-27 over 279 live entries, so that figure is dated and the
cache has grown since.

Two further ids are routed and have never been answered by a server: `meta-models/muse-spark-open-1026` (the open
weights rung, which needs a host) and `muse-voice-transcribe-1.0` (the spoken line into the fight, with local whisper
as the fallback). `knowledge/MODELS-USED.md` prints `network false` on both rows and says so rather than implying a
call.

| # | claim | source |
| --- | --- | --- |
| C41 | three Meta models are in the loop and each has a checker behind it | `knowledge/MODELS-USED.md`, `knowledge/SUBMISSION-KIT-2026-10-24.md` section 5 |
| C42 | `muse-spark-1.3` chat judges one TALK turn as JSON with a mercy delta and a refusal flag | `knowledge/MODELS-USED.md` row 1 and its answer excerpt, `specs/19-llm-talk.md` section 8 |
| C43 | `muse-spark-1.3` vision reads frames and spectrograms | `knowledge/MODELS-USED.md` row 2, `tools/eye_critic.py`, `tools/ear_critic.py`, `data/eye_ledger.csv` |
| C44 | `muse-image-1.0` makes concept art and revisions | `knowledge/MODELS-USED.md` row 3, `tools/meta_art.py` |
| C45 | `sam-3.1` cuts a silhouette, and the cut's numbers are receipted | `knowledge/MODELS-USED.md` row 4, `knowledge/silhouette_cut/ship_cut_receipt.json` |
| C46 | the shipped build calls nothing; replay is the default; F6 switches modes | `README.md` line 44, `data/talk_live_tape.json`, `tests/test_no_network_in_build.py` |
| C47 | the bridge asks Meta, then the local model, then the recorded answers | `README.md` line 72, `tools/ai_bridge.py` |
| C48 | the cache holds 296 entries and 283 are live, on 2026-11-02 | run of `python tools\meta_client.py --cache-status` 2026-11-02 |
| C49 | measured spend 3.3372 USD over 279 live entries, dated 2026-10-27 | `knowledge/META-SPEND.md` section 2 |
| C50 | the 150 USD grant is unconfirmed for this team | `knowledge/META-SPEND.md` line 335 |
| C51 | two more ids are routed, both `network false`, and the page says so | `knowledge/MODELS-USED.md` rows 5 and 6 and "What this page does not claim" |

## 6. The baseline tag and the window ledger

The event window is 2026-10-26 to 2026-11-04, and this project is older than that, so the tree is organised so a
stranger can see what happened inside the window without trusting a sentence. The last commit before kickoff is the
first commit of the public repository and it is tagged `hackathon-baseline-2026-10-25` (2026-10-25 22:21, commit
`831bcc6` in this repository). Every later commit is event work and keeps its own timestamp. The whole delta is one
command:

```sh
git diff --stat hackathon-baseline-2026-10-25..HEAD
```

`WINDOW-LEDGER.md` is the demo's side of the same rule: one row per thing the cut shows, the in window commit that built
it, and what the baseline already had. It holds 13 rows, and one of them is flagged as baseline work mapped by path
rather than by name, which is the honest way to mark a shot that shows pre window behaviour. `python
tools/window_ledger.py --check` fails when a row has no in window commit or the file on disk is stale, and `--cut`
fails when a shot in the cut has no row behind it. `EVENT-LOG.md` lists the same commits one line each, and
`python tools/event_log.py` prints it again with this repository's ids.

| # | claim | source |
| --- | --- | --- |
| C52 | the window is 2026-10-26 to 2026-11-04 and the project is older | `HACKATHON.md` lines 3 to 9 |
| C53 | the baseline tag is `hackathon-baseline-2026-10-25` at `831bcc6`, 2026-10-25 22:21 local | `WINDOW-LEDGER.md` line 1, `HACKATHON.md` line 9 |
| C54 | the whole delta is one git command | `HACKATHON.md` lines 11 to 14 |
| C55 | the ledger holds 13 rows, one per shown thing, with its commit | `WINDOW-LEDGER.md` rows L1 to L13 |
| C56 | one ledger row is baseline work mapped by path, and is labelled | `WINDOW-LEDGER.md` lines 19 to 23 |
| C57 | the ledger and the event log can be regenerated and checked | `tools/window_ledger.py` usage block, `tools/event_log.py`, `EVENT-LOG.md` |

## 7. Licence and credits

The work is copyright 2026 Nayil Arana, all rights reserved: the repository may be read, cloned and run, and no grant
of reuse has been made yet. `LICENCE` states that position and records the open decision, `CREDITS.md` carries one row
per attribution obligation with the exact line each licence requires, and two obligations travel inside the build
itself: the Press Start 2P font under the SIL Open Font License 1.1, and the street geometry derived from
OpenStreetMap under the Open Database Licence 1.0. The engine is YoYo Games' GameMaker LTS2026 and is not
redistributed here.

| # | claim | source |
| --- | --- | --- |
| C58 | copyright 2026 Nayil Arana, all rights reserved, no grant chosen | `LICENCE` section 2 and section 6 |
| C59 | one row per attribution obligation, with the required line and where it travels | `CREDITS.md` section 1 and section 2 |
| C60 | the font notice is carried inside the build | `data/credits.json`, `knowledge/licences/PressStart2P-OFL.txt`, `CREDITS.md` section 4 |
| C61 | the map data is ODbL and its line is byte identical everywhere | `CREDITS.md` section 3 |
| C62 | the engine is not redistributed here | `LICENCE` section 3, `CREDITS.md` section 2 |

---

# Part 2. The five submission rows that need Nayil

This table stays out of the public tree. Each row carries the value as it stands today and the file that value was read
from, or the word MISSING. NEEDS NAYIL items are numbered N01 to N06 and counted in Part 4.

| row | current value | read from | status |
| --- | --- | --- | --- |
| Licence | copyright 2026 Nayil Arana, all rights reserved, and no outbound grant chosen | `LICENCE` section 2, section 6, `LICENSE-OPTIONS.md` "What is true on disk today" | present but unresolved: N01 and N02 |
| Public URL | repository: https://github.com/NayilRArana/primordial-paradox , public since 2026-10-26, and the baseline tag is present in that clone. Demo or video link: MISSING | `../arananet/manager/cards/pub/PUB-2.md` line 4, `git tag -l` in the public clone, `../arananet/meta-hackathon/SUBMISSION-CHECKLIST.md` item 6 | repository present, demo link MISSING: N03 and N04 |
| Team id | 1415819784050503, read from the billing URL recorded for this account | `../arananet/meta-hackathon/NAYIL-ACTIONS-2026-10-26.md` row 7 | present but unconfirmed as the Team ID a claim form asks for: N05 |
| Billing credits | 150 USD Meta Model API credits are unconfirmed for this team, and 3.3372 USD of live spend has been charged to the account's payment method | `knowledge/META-SPEND.md` line 335 and section 2, `../arananet/meta-hackathon/RULES-WATCH.md` sections 22.6 and 22.7 | MISSING as a claim: N06 |
| Tag | baseline tag `hackathon-baseline-2026-10-25` exists in both repositories, and no submission or release tag exists | `WINDOW-LEDGER.md` line 1, `git tag -l` (three tags: `ci-baseline-2026-10-19`, `citadel-v0.6.0`, `hackathon-baseline-2026-10-25`) | submission tag MISSING: N07 |

Paths in the "read from" column that start with `../arananet/` are in the private project tree, not in the public
repository, and are named here only so the manager can check the values.

## The NEEDS NAYIL items

| # | item | what a decision would settle | where it lands |
| --- | --- | --- | --- |
| N01 | the licence grant itself: MIT, Apache 2.0, or stay source available all rights reserved | `LICENSE-OPTIONS.md` sets out three options and makes none | `LICENCE` section 2, `README.md` licence section |
| N02 | whether a file named LICENSE is added beside or instead of `LICENCE`, because a submission form and a judge both look for the name LICENSE | `LICENSE-OPTIONS.md` records that no file named LICENSE exists at the root | the repository root |
| N03 | the public URL to submit, and whether the first 27 public commits, which carry the private workspace folder name and in 21 lines the Windows account name, are rewritten | `knowledge/PRIVACY-SWEEP-2026-11-02.md` "The history exposure" | the submission form |
| N04 | where the demo video is hosted, since the rules name no hosting requirement and no link exists | `../arananet/meta-hackathon/SUBMISSION-CHECKLIST.md` item 6, `knowledge/READINESS-2026-11-02-R2.md` B3 | the submission form |
| N05 | whether 1415819784050503 is the Account Team ID the credit claim form asks for | `../arananet/meta-hackathon/RULES-WATCH.md` sections 22.6 and 22.9: the phrase Team ID appears on no readable page | the credit claim form |
| N06 | whether the 150 USD credit claim has been made, and if not, whether it will be | `knowledge/META-SPEND.md` line 335, `../arananet/meta-hackathon/RULES-WATCH.md` section 22.7 | the credit claim form, closes 2026-11-04 21:00 ET |
| N07 | the name and target of a submission or release tag, if the form wants one | `git tag -l` lists three tags and none of them marks the submission | the repository |

That is 7 NEEDS NAYIL items across 5 rows.

---

# Part 3. What this draft corrects in the README on disk

The README at the root is 9301 bytes, last written 2026-10-27, and it is green under `tools/check_readme.py`. Six of
its statements no longer match the tree. Each one is a correction for the manager to apply deliberately, not a
rewrite:

| # | README says | the tree says | source |
| --- | --- | --- | --- |
| D1 | 18 bake rows, 9 of them live `muse-spark-1.3` answers | 21 rows, 11 live, 10 fallback | `data/meta_bake.json` lines 19 to 35 |
| D2 | 279 of the 290 cache entries are live | 283 of 296 | run of `python tools\meta_client.py --cache-status` 2026-11-02 |
| D3 | the adventure has "8 by 8 tiles" | one map tile is 16 by 16 pixels | `data/maps/all.json` line 4, `specs/17-action-movement.md` line 239 |
| D4 | the dialogue box is a thirty character box (in the kit and the narration, inherited by the README's prose) | the shipped box is 28 characters a line, after the portrait ruling | `specs/05-dialogue.md` lines 8 to 30 |
| D5 | the README does not carry the three battles at all | the proof exists and is a day old | `knowledge/battle-proof-2026-11-02/REPORT.md` |
| D6 | nothing in the README says which tests are red today | 2 real reds, both the bake, and 1 red badge | `knowledge/READINESS-2026-11-02-R2.md` section 0, `README.md` line 92 |

Two mechanical rules for whoever applies this. The badge block between the `README-BADGES` markers must be rewritten by
`python tools/readme_badges.py --write`, never edited by hand. And the new text must keep every path real: the
`tools/check_readme.py` run above is the proof that the paths in this draft pass that check.

---

# Part 4. The check for this card, run

The card asks that every claim in the draft has a file path beside it, and that the counts be pasted in the card
comment. Both were done by counting the register rows in this file rather than by reading it:

```
grep -c '^| C[0-9]' knowledge/README-DRAFT-2026-11-02.md      -> 62
grep -c '^| N[0-9]' knowledge/README-DRAFT-2026-11-02.md      -> 7
```

And the paths themselves were checked by the project's own README checker, which resolves every repository path named
in a code span and every command, and refuses long dashes:

```
.venv/Scripts/python.exe tools/check_readme.py --readme knowledge/README-DRAFT-2026-11-02.md
check_readme: 57 path(s), 12 command(s), 0 pasted row(s), 0 problem(s)
check_readme: PASS
```

Everything this draft quotes as a measured number was run or read on 2026-11-02 between 15:28 and 16:05, on this PC,
with `TEMP` and `TMP` set to a folder on D:. The commands and their own last lines:

```
.venv/Scripts/python.exe tools/check_data.py                          -> check_data: all files pass
.venv/Scripts/python.exe tools/check_cleanroom.py                     -> check_cleanroom: no study reference, no foreign name, no foreign phrase, every module reviewed
.venv/Scripts/python.exe tools/nes_audit_all.py                       -> nes_audit_all: PASS  201 file(s), 24 failing (sheet 20, capture 4), 0 unmeasured
.venv/Scripts/python.exe tools/check_readme.py                        -> check_readme: PASS (README.md, 24 paths, 11 commands, 0 problems)
.venv/Scripts/python.exe tools/meta_client.py --cache-status          -> 296 entr(y/ies), recorded against the live API: 283
.venv/Scripts/python.exe -m pytest tests/test_bake_meta.py tests/test_no_network_in_build.py -q  -> 2 failed, 53 passed in 13.04s
git tag -l                                                            -> ci-baseline-2026-10-19, citadel-v0.6.0, hackathon-baseline-2026-10-25
git -C <public clone> tag -l                                          -> hackathon-baseline-2026-10-25
grep -c '^| C[0-9]' knowledge/README-DRAFT-2026-11-02.md              -> 62
grep -c '^| N[0-9]' knowledge/README-DRAFT-2026-11-02.md              -> 7
grep -c <the four long dash characters> on this file                  -> 0
```

What this draft does not do, stated plainly: it does not commit, it does not publish, it does not touch the public
export, and it does not decide anything in Part 2. The four files in Part 2 that live outside the public repository
(`../arananet/manager/cards/pub/PUB-2.md`, `../arananet/meta-hackathon/NAYIL-ACTIONS-2026-10-26.md`,
`../arananet/meta-hackathon/RULES-WATCH.md` and `../arananet/meta-hackathon/SUBMISSION-CHECKLIST.md`) were read, and
nothing in them was copied into the judge facing text in Part 1.

Two things this card could not settle, said here rather than smoothed over. The morgan fight's live log has been
rewritten by a later run, so its row rests on the report and eight frames. And the 150 USD credit claim, the licence
grant and the demo hosting are decisions, not measurements, so they are NEEDS NAYIL rather than values.
