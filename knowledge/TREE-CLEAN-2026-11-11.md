# TREE-CLEAN 2026-11-11

Fix 5 of 5 from JUDGE-PANEL 2026-11-12, card t_cd5212b6, audit lane. The panel asked for two things:
a README section that documents where the NES limits are enforced in code, with engine module paths
and how to check `check_data` and `check_cleanroom`; and a repo cleaned from HEAD 402643c7 with 881
dirty paths to a reviewable tree, exempting only generated geography cards
(`knowledge/JUDGE-PANEL-2026-11-12.md`, `output/judge_cards/2026-11-12/fix-05.md`).

The section is written and verified. The tree is not clean, and this page says exactly what it would
take. Nothing here was deleted, reset, committed or pushed: the dirty paths are other lanes' in-flight
work (`README.md` line 42 to 86 carries the section; the two files below carry the tool and its tests).

The panel that produced this card is stale by its own account: it judged `output/demo/nightly-2026-10-26.mp4`,
a capture 16 days old, because the 2026-11-11 take was never recorded (`output/demo/nightly-2026-11-11.mp4`
is absent; `tools/play_demo.py --check` fails on a missing `output/demo/run_002.mp4`).

## 1. What the README now says, and where the claim comes from

The README body is written by a Meta model through `tools/readme_meta.py` and stamped with a body hash,
so a hand edit fails `tools/readme_meta.py check` and `tests/test_readme_meta.py`. The one region a tool
may write without that stamp is the block between `<!-- README-BADGES:START -->` and
`<!-- README-BADGES:END -->`, which `tools/readme_meta.py` masks out of the hash (card t_f3399639).

So the limits section is generated, not typed. `tools/readme_badges.py` now emits `## NES limits,
enforced in code` inside that block, and every number in it is read from the file that enforces it:

| the page says | read from |
|---|---|
| frame 256 by 240, arena 160 by 100, marker 8, cap 900 | `game/scripts/pp_config/pp_config.gml`, `#macro PP_FRAME_W` and its neighbours |
| tiles 8 by 8, attribute areas 16 by 16, 25 colours | `tools/nes_check.py`, `TILE`, `AREA`, `MAX_COLOURS_ON_SCREEN` |
| 4 background and 4 sprite palettes, 8 sprites a scanline, 64 in OAM | `tools/nes_composite_check.py`, `MAX_BG_PALETTES` and its neighbours |
| the engine module paths, the checker paths, the review record | resolved against this checkout; a path that is gone prints `(MISSING on this tree)` |

The section names what runs at run time (`game/scripts/pp_config/pp_config.gml`,
`game/scripts/pp_look/pp_look.gml`, `game/scripts/pp_data/pp_data.gml`), what measures the pixels
(`tools/nes_check.py`, `tools/nes_composite_check.py`, `tools/nes_audit_all.py`,
`tools/check_runtime_palette.py`), and the four commands to run, with what exit 0 means for each.

## 2. What was run, and what it returned

All from `D:\AI Agent Automations\Shared\projects\primordial-paradox`, with `.venv\Scripts\python.exe`.

| command | exit | result |
|---|---|---|
| `python tools/check_data.py` | 0 | `check_data: all files pass`, 1.0 s |
| `python tools/check_cleanroom.py` | 0 | 898 files scanned, 48 GML modules, 0 awaiting review, 6 map files skipped, 242 OSM names exempt in 2 generated geography cards, 2.6 s |
| `python tools/nes_audit_all.py --quiet` | 0 | 111.1 s, no gated failure |
| `python tools/play_demo.py --check` | 1 | `FAIL the file is missing or empty` for `output/demo/run_002.mp4` |
| `python tools/readme_badges.py --verify` | 0 | `the README block and every badge match this run` |
| `python tools/readme_meta.py check README.md` | 0 | `ok, written by a Meta model` |
| `python tools/check_readme.py` | 0 | `PASS`, 23 paths, 7 commands, 0 problems, 0 long dashes |
| `python -m pytest -q tests/test_readme_badges.py tests/test_check_readme.py tests/test_readme_meta.py` | 0 | 66 passed |
| `python -m pytest -q tests/test_bake_meta.py tests/test_window_ledger.py` | 0 | 48 passed |

The four gate rows in the README (PASS, PASS, PASS, FAIL) are the verdicts of that same run, and the
badge SVGs under `docs/badges/` are byte identical to the committed ones, so the red `play_demo --check`
row is a fact about the tree on 2026-11-11, not a regression I introduced.

## 3. The dirty tree, measured

From `D:\AI Agent Automations\Shared` (the only git repository here; the project folders under
`projects\` carry no git metadata of their own).

Snapshot at 22:02 PST: `git status --porcelain | wc -l` = **884 entries**, of which 178 tracked and 706
untracked entries; `git status --porcelain -uall | wc -l` = 7654 files on disk behind those entries;
`git status --porcelain --ignored=matching` = 4571 ignored entries. HEAD is `abb10196` on `master`, not
the `402643c7` the panel names: three commits landed between the panel's measurement and this page
(`15709f8e`, `292047ac`, `8499cb0a`), and `abb10196` landed while this card was running.

The number moves between runs, and that is the first finding: 893 entries at 21:47, 884 at 22:02, and
881 at 22:04 (that last one is the panel's own 881, by coincidence rather than by any repair), with HEAD
moving from `8499cb0a` to `abb10196` to `f767caf5` across the same half hour. Under
`projects/primordial-paradox` the count read 258 entries at 22:02 and 252 at 22:10. Each number is a
measurement of one instant and no two runs agree.

| where | entries |
|---|---|
| `projects/arananet` | 534 |
| `projects/primordial-paradox` | 252 to 260, measured three times |
| `projects/remote-client` | 28 |
| `projects/musikage` | 19 |
| `projects/jacklabs-site` | 19 |
| `projects/job-search-system` | 10 |
| `projects/cybersec` | 5 |
| `projects/clipforge`, `projects/assistant`, two `projects/_q*.diff` files | 1 each |
| repo root: `MANUAL-ACCEPT`, `architecture`, `money`, `arananet`, `output`, `.builder_index`, `tmp` | 1 to 2 each |

Two corrections to any naive listing, both measured with `git check-ignore -v`:

* the 111 `*.bak-*` files and the 108 root `_*.log` run logs under the project are **already ignored**
  by the Shared root `.gitignore` (lines 185 to 187, `*.bak`, `*.bak-*`, `**/*.log`), so they are not
  dirty paths and do not need cleaning;
* `docs/badges/*.svg` is tracked and clean, which is how the badge regeneration proves it wrote the same
  verdicts the commit already carried.

## 4. The project's dirty entries, by group

`git status --porcelain -- projects/primordial-paradox`, 22:10 PST, 252 entries, 572 untracked files
expanded. Class key on the 2026-10-27 backlog's terms (`knowledge/COMMIT-BACKLOG-2026-10-27.md`):
(a) generated or scratch, (b) finished work that belongs to a named card, (c) unknown or in flight.

| group | entries | codes | class | what it would take |
|---|---|---|---|---|
| `assets/audio` | 120 | all untracked | a | musician lane intermediate renders; ignore or move out of the tree |
| `knowledge` | 52 | 43 untracked, 9 modified | b and c | evidence pages per card; commit in gated groups, or decide one ignore rule for dated pages |
| `tools` | 20 | 17 untracked, 3 modified | b and c | each tool belongs to a card; `readme_badges.py` and `readme_meta.py` are this card's and the badge card's |
| `tests` | 14 | 10 untracked, 3 modified, 1 deleted | b | the deletion is `tests/test_battle_hud.py`, staged, and an untracked copy of the same path sits beside it at 22:04, so one of the two is stale and only a person knows which |
| `game/sprites_src` | 11 | 5 untracked, 6 modified | b | art lane sheets, judged by `tools/nes_audit_all.py`; commit with the art card |
| project root files | 8 | 4 untracked, 3 modified, 1 modified twice | b | `README.md`, `DEVLOG.md`, `EVENT-LOG.md`, `HACKATHON.md` and this tree's own pages |
| `tools/art`, `tools/counterpoint` | 8 | 5 untracked, 3 modified | c | blocked cards (M1a counterpoint, art passes); not ready |
| `data` | 4 | 2 modified twice | b | `data/ear_calibration.csv`, `data/ear_ledger.csv`, `data/eye_ledger.csv`, `data/receipts/meta_receipts.jsonl` |
| `data/ai_cache`, `data/ai_bake_open` | 3 | all untracked | a | baked Meta answers, the offline replay cache; ignore |
| `specs` | 2 | modified | b | `specs/06-cutscene-runner.md` and `specs/16-talk-command.md`; at 22:02 a third, `specs/20-demo-route.md`, was a staged deletion, and it was gone from the status by 22:04 because another lane committed it |
| `.tmp-test`, `formal/states`, `out`, `nes-port`, `authoring` | 5 | all untracked | a | run state and scratch folders |

## 5. What must not be discarded

The 42 tracked changes under the project are not leftovers. They are the working state of cards that
were running today: the README badge and Meta machinery (`tools/readme_badges.py`,
`tools/readme_meta.py`, `tests/test_readme_meta.py`), the art sheets the NES audit gates, the ear and
eye ledgers the musician lane appends to, and seven knowledge pages carrying gate evidence. A `git
checkout -- .` or a `git clean` here would throw away a day of other lanes' work, including the very
files the README proof points at.

Across the repository the same holds at a larger scale: `projects/arananet/manager/ledger/`,
`inbox/`, `guard/gate-log/` and `continuity/lanes/` are written continuously by the manager and the
lanes. 136 of the 178 tracked changes in the snapshot are those files. That is the structural reason
this tree cannot be made clean by hand: a clean tree requires a commit cadence or an ignore policy for
state that changes hourly, and that is Nayil's call, not a worker's.

## 6. What a clean tree would take, in order

1. Decide the policy for the 572 untracked files under the project: ignore the generated ones
   (`assets/audio` renders, `data/ai_cache`, `data/ai_bake_open`, `formal/states`, `.tmp-test`, `out`,
   `nes-port`) and commit the evidence pages and the tools and tests that belong to finished cards.
2. Have each owning lane commit its own tracked group in a gated commit: specs and tests and tools for
   the README machinery, the art sheets with their card, the ledgers with the data owner. The audit
   lane does not commit another lane's work.
3. Decide the ignore or commit policy for `projects/arananet/manager/` state files, which change every
   hour by design. Without that decision, step 2 goes dirty again before a judge opens the page.
4. Carry or revert the staged deletion of `tests/test_battle_hud.py` explicitly, since a staged deletion
   is the one entry that survives every partial commit, and decide which of the two copies of that path
   is the real one: git holds a staged deletion and the working tree holds an untracked file of the same
   name (measured 22:04 PST).
5. Re-run `python tools/check_readme.py` and `python tools/readme_badges.py --verify` after the commit,
   because the README names 23 paths and every one of them has to exist in the committed tree.

Until step 1 is decided, the honest statement about the tree is the one above: 884 entries, 7654 files,
measured at 22:02 PST on 2026-11-11, and moving.

## 7. What this card changed, and its backups

| file | change | backup |
|---|---|---|
| `README.md` | NES limits section inside the generated block, from a rerun of the four gates | `README.md.bak-20261111-t_cd5212b6` |
| `tools/readme_badges.py` | `limits_section`, `read_macro`, `read_constant`, `named`; the block now reads the tree it is built against | `tools/readme_badges.py.bak-20261111-t_cd5212b6` |
| `tests/test_readme_badges.py` | 5 tests for the section, including the missing module negative control; 2 fixtures now build the block with the root they verify | `tests/test_readme_badges.py.bak-20261111-t_cd5212b6` |
| `knowledge/NES-AUDIT.md` | rewritten by the gate run; byte identical to before, proven by diff against the backup | `knowledge/NES-AUDIT.md.bak-20261111-t_cd5212b6` |
| `knowledge/TREE-CLEAN-2026-11-11.md` | this page | none, it is new and untracked |

What was not done, on purpose: no commit, no push, no `git clean`, no `git checkout` of another lane's
paths, no history rewrite, no `.gitignore` change, no Meta API call and no other spend, no scheduled
task, and no change to another lane's model, cron jobs or permissions.
