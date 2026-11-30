# SFX BLIPS AND FEEL SOUNDS, 2026-10-26

Card `t_c9232c57` (PP-BLIPS), musician. The game side is a separate gamedev card: nothing here edited a
game script, a music cue or a cue row. Every sound below is synthesised from the 2A03 voice set; no
sampled, copied or copyrighted audio is in the set, and `assets/audio/sfx/manifest.json` says so in its
`source` field.

## 1. What a talk box reads: the speaker map

`data/sfx_blips.json` (`format` 1, `kind` sfx_blips) is the map. `tools/sync_data.py` mirrors it to
`game/datafiles/sfx_blips.json`, which is the copy the build carries; `tests/test_sfx_blips.py` fails if
the two ever differ, so a wiring cannot read a map the build does not ship.

| field | value | why |
| --- | --- | --- |
| `letters_per_blip` | 2 | the card's number, recorded here and taken up in section 8 |
| `never_on` | `[" "]` | a space never blips; `pp_text.gml` line 150 already skips it, so this records the rule |
| `default` | `text_blip_narrator` | an unwired speaker prints neutral rather than wrong |
| `speakers` | 5 rows | speaker, blip id, timbre, pitch, voices, length, volume, why |
| `aliases` | 7 rows | the speaker strings the data actually holds, each with a voice and a reason |
| `feel_sounds` | 8 rows | role, id, volume, and the two footsteps naming each other |

The seven speaker strings in `data/dialogue/all.json` today are narrator 51 lines, guard 9, percy 8,
clerk 3, sailor 2, prometheus 1, hound 1. All seven resolve through `aliases`; the test reads that file
and fails on any string the map cannot answer.

## 2. The thirteen sounds, measured from the build

`data/audio.json` carries the row; `assets/audio/sfx/<id>.wav` and `.ogg` carry the sound. Peak is
-3.00 dBFS on every file by design (the generator normalises), so quiet and loud live in the row's
`volume`, never in the file.

| id | role | voices and pitch | length | rms dBFS | volume |
| --- | --- | --- | --- | --- | --- |
| `text_blip_zeus` | Zeus | pulse_25, A4 | 0.070 s | -15.4 | 0.9 |
| `text_blip_kronos` | Kronos | triangle, A2 + 40 ms repeat at 45 percent | 0.200 s | -16.8 | 0.9 |
| `text_blip_percy` | Lt. Percy | noise_short 420 to 1500 cycles + pulse_50 falling 52 to 38 Hz | 0.085 s | -17.2 | 0.9 |
| `text_blip_oldman` | the old man | pulse_50, E6, 6 ms attack | 0.075 s | -9.2 | 0.55 |
| `text_blip_narrator` | narrator | pulse_12.5, E4 | 0.055 s | -19.1 | 0.9 |
| `footstep_a` | footstep left | noise_short 760 to 340 Hz + triangle 37 to 35 Hz | 0.085 s | -15.5 | 0.35 |
| `footstep_b` | footstep right | noise_short 1040 to 470 Hz + triangle 35 to 33 Hz | 0.095 s | -16.2 | 0.35 |
| `menu_move` | menu move | pulse_12.5, C6 | 0.060 s | -18.9 | 0.9 |
| `menu_select` | menu confirm | pulse_25, E5 then E6 | 0.160 s | -13.3 | 0.9 |
| `knife_slash` | knife slash | noise_long sweep 3600 to 620 cycles + noise_short edge + pulse_50 body | 0.220 s | -17.2 | 0.9 |
| `hit_light` | hit | noise_short + pulse_50 | 0.120 s | -14.7 | 0.9 |
| `door_hatch` | door | noise_long + pulse_25 | 0.300 s | -14.0 | 0.9 |
| `item_get` | item pickup | pulse_25 arpeggio + triangle | 0.320 s | -13.6 | 0.9 |

Eight are new (`text_blip_zeus`, `_kronos`, `_percy`, `_oldman`, `_narrator`, `footstep_a`,
`footstep_b`, `knife_slash`). Five already existed on disk from card SFX-1 and had no row, so a scene
command could not name them; this card registered them (`menu_move`, `menu_select`, `hit_light`,
`door_hatch`, `item_get`) and their files were not changed in meaning by the rebuild.

## 3. The five voices, and how they stay apart

One pitch and one timbre each, and no two share a voice family: a 25 percent pulse, a triangle, a noise
burst, a 50 percent pulse, a 12.5 percent pulse. Kronos's "slight delay" is a 40 ms repeat mixed inside
the file at 0.45, not a timing the bus must implement, because a per speaker delay in the data would be
a game script change this card may not make. The old man is soft twice: a 6 ms attack instead of 2, and
0.55 in the row, since a file cannot be quieter than the set's shared peak.

One measured defect is worth recording. Percy's first build had a DC offset of 0.0066 against the
0.006 line the audio gate draws. The cause was measured, not guessed: the short mode LFSR the noise
voice samples is biased (32767 sample mean -0.656 at bit level), so an 85 ms decaying burst is a slow
bump under the master chain's 20 Hz high pass. The fix is a 60 Hz high pass inside that one builder,
which brings it to 0.0039; it costs a sub 60 Hz thump no laptop speaker reproduces.

## 4. How a sound is registered here

`tools/sfx.py` holds the builder table `EFFECTS`; `python tools/sfx.py` writes each `.wav` and `.ogg`,
`manifest.json`, the 3x preview sheet, and mirrors the set to `game/datafiles/sfx/`. Then a row in
`data/audio.json` `sounds` names the id, `kind` (`ui` for a blip, `sfx` for a world sound), the `.ogg`,
`loop`, `volume` and `delivered_file`; `tools/sync_data.py` mirrors that file to
`game/datafiles/audio.json`. `pp_audio_sfx` plays any registered id with loop off and applies the bus
gain, and `pp_audio_blip` applies the 0.5 blip level and priority 4 on top of it (spec 12 rules 2 and 6),
which is why the blip rows carry 0.9 and not 0.45.

## 5. The audio gate, as run

The project's audio gate for effects is `tests/test_sfx.py`: it measures every entry in the manifest
(mono 44100 16 bit, length 0.05 to 1.5 s, peak -3 dBFS within 0.05, DC under 0.006, first and last
sample zero, OGG present, deterministic output, no two effects alike), so a new effect is audited by
being added to the table rather than by a separate tool. Every command below ran from
`projects/primordial-paradox` with `C:/Users/naran/AppData/Local/Python/bin/python.exe`.

```
python tools/sfx.py
  P: text_blip_percy    0.085s  peak -3.00 dBFS  rms -17.22 dBFS  noise_short,pulse_50
  P: 30 effects, 30 wav, 30 ogg

python -m pytest tests/test_sfx.py -q
  17 passed in 8.56s

python -m pytest tests/test_sfx_blips.py -q
  7 passed in 1.11s

python -m pytest tests/test_audio.py tests/test_sfx.py tests/test_sfx_blips.py -q
  49 passed in 16.76s

python tools/check_cues.py
  references walked: 13 from maps, scenes and encounters; slice cues: PP-04, PP-05
  landed 6, pending 11
  check_cues: every cue the slice names resolves to a file or to a pending row with a landed fallback

python -m pytest tests -q -k audio
  ERROR tests/test_move_hold.py: pp_config.gml defines no integer macro PP_HERO_FEET_W
  1953 deselected, 1 error in 2.51s        (collection stops, exit 2)

python -m pytest tests -q -k audio --ignore=tests/test_move_hold.py
  29 passed, 1953 deselected in 39.76s
```

The one red is not this card's: `tests/test_move_hold.py` is untracked in the working tree and its
`PP_HERO_FEET_W` macro is not in `pp_config.gml` on HEAD either, so another lane is mid-landing both
files. It fails collection, not an audio test, and it is the only reason the card's literal command
cannot print a pass here. `check_data.py` also reports 13 fails today, all of them
`data/dialogue/all.json` line lengths from another lane's edit, and zero on `data/audio.json`.

## 6. The ear critic, and what it can and cannot say

`tools/ear_critic.py` ran once per entry, 13 calls, all saved under `assets/audio/ear_reviews/` and
logged in `data/ear_ledger.csv`. The default judge `gemini-3.5-flash` answered 429 for the day at the
first call, so every row is `gemini-3.5-flash-lite`, one judge rather than a mix.

| id | hook | drums | tension | human | variety | structure | total |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `text_blip_zeus` | 6 | 4 | 5 | 3 | 7 | 6 | 31 |
| `text_blip_kronos` | 6 | 4 | 5 | 3 | 7 | 6 | 31 |
| `text_blip_percy` | 6 | 4 | 5 | 3 | 7 | 6 | 31 |
| `text_blip_oldman` | 6 | 4 | 5 | 3 | 8 | 6 | 32 |
| `text_blip_narrator` | 7 | 5 | 4 | 3 | 7 | 6 | 32 |
| `footstep_a` | 7 | 4 | 6 | 3 | 7 | 6 | 33 |
| `footstep_b` | 6 | 4 | 5 | 3 | 7 | 6 | 31 |
| `knife_slash` | 6 | 4 | 5 | 3 | 7 | 6 | 31 |
| `menu_move` | 7 | 4 | 5 | 3 | 6 | 6 | 31 |
| `menu_select` | 8 | 5 | 7 | 3 | 6 | 7 | 36 |
| `hit_light` | 6 | 4 | 5 | 3 | 7 | 5 | 30 |
| `door_hatch` | 7 | 5 | 6 | 4 | 8 | 7 | 37 |
| `item_get` | 6 | 4 | 5 | 3 | 7 | 5 | 30 |

Read the table as an audit trail, not as a measurement of these sounds. The critic is a music rubric
with a six question score and it cannot hear a 55 to 90 ms event: for the 0.070 s Zeus blip it wrote a
section map running to 1:04 with a VRC6 saw channel and a drum kit
(`ear_reviews/text_blip_zeus_20261026T234501Z.md`). Its noise floor is 1 point per criterion, and the
five voices span 31 to 32, so it cannot order them. What separates the voices is the table in section 2
and the gate in section 5: five voice families, five registers, no two files alike. A person still has
to decide whether Percy's burst reads as Percy.

## 7. Handoff to gamedev

One line, pasteable:

```
PP-BLIPS handoff (card t_c9232c57): read data/sfx_blips.json (copy at game/datafiles/sfx_blips.json); map the dialogue speaker string through aliases, fall back to default text_blip_narrator, and play that blip id every letters_per_blip (2) non-space characters while a talk box reveals; then wire footstep_a and footstep_b as the alternating walk (volume 0.35), menu_move, menu_select, knife_slash, hit_light, door_hatch and item_get. Every id is already a row in data/audio.json and a file under assets/audio/sfx, so no asset work remains, and pp_audio_blip_cue still returns text_blip_a, _b and _c for sailor, percy, prometheus and narrator until this lands.
```

## 8. Decisions this card leaves open

- `letters_per_blip` is 2, the card's number. Spec 12 rule 6 and spec 05 rule 3 both say 3. The map
  carries the card's 2 and the two numbers become one when the gamedev card lands; the change to 3 is
  Nayil's to make, and it is a one field edit either way.
- Zeus, Kronos and the old man have no speaker string in the dialogue data today. Their voices are
  built, registered and unassigned. The alias table proposes prometheus to Kronos (a Titan, low
  triangle) and sends guard, clerk, sailor and hound to the neutral tick; which existing string is which
  of the three is a story decision, marked Q in the map's own notes.
- "8-bit" here means the 2A03 voice set, as it does for every effect in this folder: the files are 16
  bit PCM mono at 44100 Hz because the game's loader and `tests/test_sfx.py` are pinned to that. Literal
  8 bit PCM is not a rewrite, it is one flag (`sfx.json` already names `buffer_u8`) plus a rebuild of
  all 30 files; say the word and it happens, but it would put this card's sounds in a different format
  from the 22 beside them.
- `check_data.py` does not read `data/sfx_blips.json`; `tests/test_sfx_blips.py` is what proves it. If
  the map is to be validated as data rather than as a test input, that is a checker change, and a Q on
  this card for the manager rather than an edit here.

## 9. Commit state, 2026-10-26 17:20 UTC

The 41 paths are staged and the commit was attempted once. `lane_commit.py` refused it with exit 8,
the pre-commit hook's verdict, not a path-list mistake: the suite ran 453 s on the tree materialised
from the index and printed `10 failed, 1718 passed`. Every one of the failures reproduces on HEAD
`9f35207b` in a clean worktree with none of this card's files, measured the same hour:
`test_cleanroom.py::test_the_gate_passes_on_this_repository`,
`::test_the_run_line_names_every_exempt_card`,
`test_no_network_in_build.py::test_the_build_holds_no_endpoint_no_key_and_no_live_call`,
`test_project.py::test_project_graph_matches_disk`, `::test_generated_project_files_are_current`,
`::test_cleanroom_passes`, `::test_provenance_covers_every_module`,
`::test_build_inputs_are_committed`, `::test_gml_calls_only_defined_pp_functions`,
`::test_gml_uses_only_defined_macros_and_enums`, so the red is the shared tree's, not this
card's. Two things are needed before the commit lands, and neither is an edit this card may make: the
provenance, cleanroom and no-network rows the gamedev cards own, and a HEAD that is green.

The commit itself is one command: `bash` on
`profiles/musician/cache/scratch/commit_blips.sh`, which copies this card's version of
`data/audio.json` (HEAD's cues plus its 13 sound rows) and its `.yyp` into place, runs
`lane_commit.py --repo "D:/AI Agent Automations/Shared" --lane musician`, and restores the two live
files from a backup afterwards, because the live tree also holds card t_120dc9f2's uncommitted cue
re-points which this card must not land or lose. Both were restored on the failed attempt and
verified by digest.

