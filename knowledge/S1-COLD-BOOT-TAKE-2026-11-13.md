# S1 cold boot: what the delivered cut shows, and the take that fixes it

Card t_c0bd0757 (judge panel 2026-11-14, fix 4). Written 2026-11-13 by the gamedev lane.

The card asks for two things:

1. the title scene rebuilt so a cold boot reaches the menu in 14 seconds with CONTINUE dim,
   "because nothing is saved yet", and
2. the 768x784 60 fps h264 capture with audio present, with a verify file whose picture and sound pass.

This note records what was measured, what was written, and the one step that is left and why it could
not be taken in this session. Every number below came off this machine on 2026-11-13.

## 1. The delivered cut's S1 is not a cold boot, and the verify file said it was

`output/demo/cut-180-2026-11-12.mp4` takes S1 from `output/demo/demo-talk-2026-10-26.mp4` 0.000 to
16.000 s. Measured on that take with `tools/check_title_cold_boot.py`:

| second of S1 | menu window (top border run) | CONTINUE's disabled rule (longest run) |
| --- | --- | --- |
| 10.0 to 11.0 s | up, 426 px | 3 px, so NO rule: CONTINUE was drawn enabled |
| 11.5 s | gone | 0 px |
| 12.5 s and 15.0 s | gone | 0 px |

`demo_2026-11-04/raw_title.mkv` gives the same answer (menu up 4.0 to 6.9 s, rule 3 px). So no take on
disk shows the card's picture, and the reason is on this machine's disk, not in the engine:

- `$LOCALAPPDATA\PrimordialParadox\pp_title_seen.txt` existed (1 byte, 2026-10-21 23:39), so
  `pp_title_enter` took the `prompt` phase and the Big Ben opening shot never played. That is the
  difference between a cold boot and a later launch (`game/scripts/pp_title/pp_title.gml`).
- `$LOCALAPPDATA\PrimordialParadox\default\pp_save_01.json` and its `.bak` existed (507 bytes each,
  2026-11-13 08:37, sha256 `13e62d36498120856851f8799eed5ae471ca536d50fb3d2109112f8f594bcdbc` and
  `186a30fc35282843e924e65ac9a671d1db182a792a10e62622ede5813553793f`), so `pp_save_ready()` was true and
  `pp_title_draw_words` drew CONTINUE with `pp_font_draw_centre` instead of `pp_title_draw_disabled`.
- the operator pressed NEW GAME 1.7 s after the menu opened, so the intro's star field starts at 11.5 s
  and the judge panel's first still (15.0 s of a 180 s file) lands on it.

The engine needs no change for any of this: `pp_save_read` -> `pp_save_read_backup` -> `pp_save_absent`
is the no-save path, and `PPSaveState.absent` leaves `pp_save_ready()` false, which is exactly the
struck-through CONTINUE. The defect was the machine state the take was recorded in.

## 2. What the 768x784 delivery already satisfies

`tools/demo_cut_180.py --verify` on the delivered file, run 2026-11-13 against a copy in the card's
workspace (the repo copy was not rewritten):

    PASS  duration  180.000 s against 180.000 s
    PASS  frames    10800 frames against 10800 (180 x 60)
    PASS  stream    ['h264', 'video', '768', '784', '60/1', 'aac', 'audio', '0/0']  (768x784 is
                    the 768x720 picture plus the 64 px caption band)
    PASS  audio     an audio stream is present
    PASS  not_silent mean volume -18.0 dB
    PASS  picture   black runs [[19,21],[23,24],[26,26],[151,152]], unexplained []
    FAIL  plate_S5_receipts_meta.model_calls / meta.live_rows / meta.live_share_pct
    FAIL  title_card_up_early / title_card_up_late / title_card_gone_after
    PASS  narration_S1 .. narration_S6

So the card's picture-and-sound half is green on the file already delivered. The two failing families
are other cards' work: the S5 receipts are `source: fallback` rows that `demo_overlay.py` refuses to
print, and the title card belongs to fix 1 (`tools/video_builder.py`), which this file predates.

## 3. The take that fixes S1, written and pinned

- `data/demo/run_s1_cold.json`: one 40.0 s launch. Cold boot at 0 s, Enter at step 708 (the S1 table's
  own 0:11.80), nothing pressed until Enter at step 1020 (0:17.00, one second past S1's window), so the
  menu is on screen from 11.80 s to 16.00 s with CONTINUE struck through, the judge's 15.0 s still
  included. The same take then runs the intro (540 steps) and S2's 13.0 s of crawl from 26.00 s.
- `tools/check_title_cold_boot.py`: measures the claim instead of describing it. It finds the menu
  window's top border and the `PP_TITLE_DIM` rule in the CONTINUE row (and requires NEW GAME to be
  plain, so a green background cannot pass as the rule), and with `--log` it reads the game's own
  `PP title: first boot` line. `--selftest` draws a struck and an unstruck menu and fails if it cannot
  tell them apart: `selftest: plain struck=False, struck struck=True, no menu up=False`,
  `selftest PASS`.
- `tools/demo_cut_180.py`: S1 is now chosen by the take's presence. With no take, S1 stays the old row
  and the verify file's provenance says in words that it is not a cold boot and names the take. With
  `output/demo/run_s1_cold.mp4` on disk, S1 is that take's 0.000 to 16.000 s, and the provenance says
  what the picture is. The shot table still sums to 180.00 s in both branches.
- `tests/test_run_s1_cold.py`: nine pins, all green (`9 passed`, and `14 passed` with
  `tests/test_demo_cut_180.py`): the script passes
  `play_demo.validate_script`, the press step equals the step `knowledge/DEMO-SCRIPT.md` carries for
  0:11.80 (708, read from the document), the second press is after S1, the take is long enough for S2
  from the same boot, no environment flag fakes the cold boot, the three files that must be absent are
  named with their hashes, the record is 768x720 at 60 fps, the caption still claims the cold boot,
  and both branches of the cut's S1 row.

## 4. The one step left, and why it was not taken here

The recording needs a game window, and the launch gate refuses one while a desktop automation runs.
Measured in this session:

    $ .venv/Scripts/python.exe tools/play_demo.py --script data/demo/run_s1_cold.json --idle-wait 0
    P: idle gate REFUSED: a desktop automation is running (codex.exe) and it presses keys and moves
    the mouse itself, so the 120 s of quiet cannot happen while it runs. ...  Stop it (codex.exe),
    then run this again.
    exit 4

`codex.exe` (pid 21864) was running for the whole session, and `codex.exe` is the automation that runs
this worker, so the gate cannot pass from inside this run. `--force` is documented as "the override a
person at the keyboard may use on purpose" and was not used.

The recipe, in order, when the desktop is quiet (the game's own sandbox is
`$LOCALAPPDATA\PrimordialParadox`; a run rewrites his slot, so the hashes are the evidence):

    SAVE="$LOCALAPPDATA/PrimordialParadox/default"
    mkdir -p /d/pp-save-backup
    sha256sum "$LOCALAPPDATA/PrimordialParadox/pp_title_seen.txt" "$SAVE/pp_save_01.json" "$SAVE/pp_save_01.json.bak"
    mv "$LOCALAPPDATA/PrimordialParadox/pp_title_seen.txt" /d/pp-save-backup/
    mv "$SAVE/pp_save_01.json" /d/pp-save-backup/
    mv "$SAVE/pp_save_01.json.bak" /d/pp-save-backup/
    .venv/Scripts/python.exe tools/play_demo.py --script data/demo/run_s1_cold.json --sound --idle-wait 600
    .venv/Scripts/python.exe tools/check_title_cold_boot.py --video output/demo/run_s1_cold.mp4 \
        --at 15.0 --log build/demo-game.log
    mv /d/pp-save-backup/pp_title_seen.txt "$LOCALAPPDATA/PrimordialParadox/"
    mv /d/pp-save-backup/pp_save_01.json /d/pp-save-backup/pp_save_01.json.bak "$SAVE/"
    sha256sum "$LOCALAPPDATA/PrimordialParadox/pp_title_seen.txt" "$SAVE/pp_save_01.json" "$SAVE/pp_save_01.json.bak"

`--sound` is removed by `pp_launch` from the child environment only for an audio proof, which this take
is (the card wants audio present, and the verify's `audio` and `not_silent` rows are what carry that).
Then the 768x784 cut:

    .venv/Scripts/python.exe tools/demo_cut_180.py --build --video output/demo/cut-180-2026-11-13.mp4
    .venv/Scripts/python.exe tools/demo_cut_180.py --verify --video output/demo/cut-180-2026-11-13.mp4

The build picks S1 up from the take automatically (section 3), so no edit is needed between the two
commands. If `check_title_cold_boot.py` reports `menu NOT up` at 15.0 s, the take is wrong and the cut
must not be built from it: the tool exits 1 and its three numbers say which of the two facts failed
(the window, the rule, or the log's first boot).

## 4b. Nothing was committed, and the reason is not this card

`lane_commit.py` refused the four paths (the checker, the take script, the pins, this note) on the
pre-commit gate's verdict, twice, with the gate's own temp tree showing this card's pins green
(`45 passed, 1 skipped`) and two rows red that belong to other cards:

    tests/test_project.py::test_project_graph_matches_disk
      PrimordialParadox.yyp: game/datafiles/demo/narration.json is not listed as an Included File
    tests/test_project.py::test_generated_project_files_are_current
      gen_project.main() == 1

`game/datafiles/demo/narration.json` landed with the narration work and `tools/gen_project.py` has not
been re-run since, so the project file HEAD carries does not list it and every lane's commit is refused
until that card lands its yyp update. `tools/demo_cut_180.py`'s S1 row switch was kept out of the claim
on purpose: that file carries about 300 lines of another card's uncommitted title card and voiceover
work (it imports `tools/video_builder.py` and `tools/demo_voiceover.py`, both untracked), so committing
it here would have put their work under this card's name and made the module unimportable in HEAD.

## 5. What a reader should not believe

- The 2026-10-26 take is not a cold boot, and neither is the 2026-11-04 title session: both machines
  had the seen marker. The `PROVENANCE["S1"]` line in any verify file written before this note claims
  "the menu with CONTINUE dim" and that claim was false.
- `output/demo/nightly-2026-11-12_verify.json` is a verify of the cut, not of a cold boot, for the same
  reason.
- The menu's cursor blink and the storm flash were not measured on the frames above; only the window
  border and the disabled rule were, because those are what the card's sentence claims.
