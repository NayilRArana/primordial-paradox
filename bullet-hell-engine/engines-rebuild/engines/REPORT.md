# Music engine rebuild, tier 0 (task 3)

Package: `vm-rebuild/engines/music.py`, with `vm-rebuild/engines/__init__.py`,
tests in `vm-rebuild/engines/test_music.py`, and this report.
Written by the task 3 worker (music engine). Nothing outside `vm-rebuild/engines/`,
`vm-rebuild/demo/` (my generated song and result) and `vm-rebuild/STATUS-task3.md`
was touched.

## What the book says the engine does

From REBUILD section 1.50 and the music part of the runbook (as summarised in
`engine-spec/SPEC.md`, items music-001 to music-052):

- One `.wav` goes in. Out come the notes that were heard, where each note came
  from, and the song in 13 chiptune styles.
- Tier 0 is free: no model, no network. Tiers 1 to 3 may ask a small Claude to
  pick; they never ran against a real model in the book and are not available
  here.
- Output files named by the runbook for a run (`python -m engines.music song.wav
  --out result`):
  - `prepared.wav`: the input sound as 44100 a second, 16 bit, two sides
    (stereo). The input file itself is never written over.
  - `heard.json`: the note file as the listener wrote it: `bpm` and `parts`, each
    part an `instrument` and its `notes` (`start`, `dur`, `pitch`, `vel`; `tone`
    only for tom and bongo). Pitched instruments: steel_pan, brass, organ,
    choir, strum, bass. Drums: kick, snare, hat, tom, bongo, cowbell, grater,
    crash.
  - `notes.json`: the same notes with the chosen tempo. Every style is made
    from this.
  - `provenance.json`: for every part and every note, where it came from and
    what supports it. Sources named by the book: network (the two listening
    networks heard it in the input), openings (the search added it because a
    short attack at a note start fitted), leftover (the search added it because
    it was heard after the other notes were taken away). Fields seen in the
    book: `proposed`, `changed`, `moved_ms`, `match`, `energy_share`, `merged`.
  - `styles/<style>.wav`: one file per style, 13 styles: 2a03, mm, castlevania,
    vrc6, vrc7, fds, mmc5, n163, s5b, genesis, snes_mmx, snes_ff6, n64.
  - `manifest.json`: every stage: inputs and their SHA-256, the command, the
    seed, outputs and SHA-256, the choices, and `code_sha256`.
  - `answers.json`: model answers per call (`{"pick": key}` or `{"failed": why}`);
    `{}` at tier 0.
- Flags named by the runbook: `--out DIR` (needed), `--tier 0|1|2|3` (default 0),
  `--seed N` (written into the manifest; nothing draws random numbers from it),
  `--answers FILE` (tier 1 to 3 only; unreadable file or tier 0 stops the run),
  `--styles a,b or all` (default all), `--jobs N` (changes no file), and in the
  arranger `--lead INSTRUMENT` (any pitched instrument but bass).
- The book also says: use a new output folder each run, compute a listen with
  the same bytes every time, one tempo for the whole song, bars of 16 sixteenths
  counted from the start of the file.
- Check: `PYTHONPATH=. python -m engines.music stages check result` prints
  `every file matches the manifest`, or the names that differ.
- Other module names in the book (not recreated one to one at tier 0):
  `engine.py`, `stages.py`, `picks.py`, `arranger/listen.py` with two trained
  jax networks (`listen_pitched.npz`, `listen_drums.npz`), `arranger/band.py`,
  `arranger.house.render`, `expansion.famitracker(song)`.

### Tracker pattern: what the book actually says

The book's engine outputs listed above do **not** include a tracker pattern
file. FamiTracker text in the book is a separate thing: chapter 1.43
`expansion.famitracker(song)` and 1.15.13 "Putting a song into FamiTracker".
The task brief asked for tracker pattern output, so this rebuild adds
`patterns/<style>.txt` for each rendered style as an extra artifact. It is
FamiTracker-like text (header with style, tempo and channels; `PATTERN 00`; one
row per 16th note; cells `NOTE II V` or `--- .. .`), built from the same planned
events the renderer plays. It is not a tested FamiTracker import file and it is
not claimed to load in FamiTracker. The book's own engine outputs are all
produced too.

## What this package runs

From `vm-rebuild/`:

```
python3 -m engines.music demo/song.wav --out demo/result --tier 0 --seed 0
python3 -m engines.music stages check demo/result
python3 -m engines.music check demo/result
python3 -m pytest -q engines/test_music.py
```

CLI flags implemented: `--out DIR` (needed), `--tier 0|1|2|3` (default 0; any
tier other than 0 exits 2 with `tier unavailable`), `--seed N` (default 0,
recorded only), `--styles a,b|all` (default all; unknown names refused), `--jobs
N` (accepted, ignored: rendering is sequential), `--answers FILE` (refused at
tier 0 and refused if unreadable JSON), `--only STAGE` (rebuild addition for
redoing one stage by itself).

Pipeline in `run_full`, in the book's order:

1. `prepare`: read the `.wav` with a stdlib RIFF parser supporting 8/16/24/32 bit
   PCM and 32/64 bit float; refuse under 0.5 s, silent, non-WAV, or an input
   named like an output (`prepared.wav`, `heard.json`, ...). Convert to 44100 Hz
   float stereo, write 16 bit `prepared.wav`.
2. `listen`: STFT spectral-flux onset detection, harmonic-sum pitch candidates
   with greedy harmonic subtraction (up to 3 notes per onset), percussion
   classification from the attack spectrum and high-band decay, and source
   labels. Writes `heard.json` and `provenance.json`. This is a classical DSP
   stand-in for the book's two trained listening networks; it imports only
   numpy and the standard library.
3. `tempo`: estimate BPM from onset intervals plus a least squares fit to the
   16th grid, then keep the free reading and write `notes.json`. The book's
   `tempo` cost and reading options (free, half, double, two thirds, three
   halves; 58 to 250 BPM) and `chroma_distance` cost are implemented in
   `music.py` and tested, but tier 0 always keeps the free reading.
4. `render:<style>`: build roles once per style from `notes.json` (snap starts
   and durations to the 16th grid, loudness in 15 steps, collapse simultaneous
   notes in a line to the higher, fold pitches by octaves into fixed voice
   ranges, pick lead and second line, chords, bass, strum, drums), then
   synthesize the style's channels with numpy. Writes `styles/<style>.wav` and
   the extra `patterns/<style>.txt`.
5. Write `answers.json` (`{}`) and `manifest.json` (each stage's inputs,
   outputs, SHA-256, command, seed, choices; top command; `code_sha256` over
   `engines/__init__.py` and `engines/music.py`; answers hash; tool versions;
   `how_to_redo`).

`engines/__init__.py` sets `OMP_NUM_THREADS`, `OPENBLAS_NUM_THREADS`,
`MKL_NUM_THREADS`, `NUMEXPR_NUM_THREADS`, `VECLIB_MAXIMUM_THREADS` to "1" before
numpy is imported, as the book requires.

Stage redo, as used by the manifest's stage commands (run from the output
folder, with the package importable):

```
python3 -m engines.music prepared.wav --out . --only listen --tier 0 --seed 0
python3 -m engines.music heard.json    --out . --only tempo  --tier 0 --seed 0
python3 -m engines.music notes.json    --out . --only render:vrc6 --tier 0 --seed 0
```

Stages redo byte for byte because the listener runs on the int16 bytes written
to `prepared.wav`, not on the pre-quantised float array.

## Style plans and synthesis (design choices, not book quotes)

Rates and channels (ours; the book does not print a per style table in the OCR
we can rely on beyond 2a03 being the game's own chip):

| styles | rate | channels |
| --- | --- | --- |
| 2a03, mm, castlevania, vrc6, vrc7, fds, mmc5, n163, s5b | 44100 | 1 |
| genesis | 44100 | 2 |
| snes_mmx, snes_ff6, n64 | 32000 | 2 |

Each style has a fixed voice plan: 2a03 two pulses, triangle bass, noise and
sample columns; vrc6 adds saw and echo; vrc7 FM voices; fds wave lead with
vibrato; n163 wave voices and echo; s5b squares; genesis FM plus PSG and stereo
panning; snes_mmx doubled lead, power chords and strums; snes_ff6 strings and
choir; n64 marimba, accordion and soft drums. Chords can be rendered as fast
arpeggios, bass as gallop or octave-jump eighths, lead doubles and echoes are
delayed copies. All sound is simple numpy oscillators and deterministic noise
(fixed table with `random.Random(20261223)`), peak-normalised to 0.85. No node,
no chip emulator, no scipy, no jax, no model, no network.

Voice ranges used for folding: lead 55..91, second 48..84, chords 48..84, bass
28..55, strum 48..84, drums leave pitch null (tom and bongo carry `tone` 0..1).

## Demo run, real numbers

Generated song: `make_band_song('demo/song.wav', bpm=132.0)` writes 8 beats at
132 BPM (16 lead, 8 bass, 12 organ chord, 30 drum events; 66 written notes,
3.636 s, 320772 bytes, SHA-256 starts aaeeae5bb9db4a31).

```
$ time python3 -m engines.music demo/song.wav --out demo/result --tier 0 --seed 0
[prepare] prepared.wav
[listen] heard.json provenance.json
[tempo] notes.json
[render:2a03] styles/2a03.wav patterns/2a03.txt
... (13 render stages)
done: demo\result\manifest.json
real 0m4.093s
$ python3 -m engines.music stages check demo/result
every file matches the manifest
```

Result folder: 32 files (prepared.wav, heard.json, provenance.json, notes.json,
answers.json, manifest.json, 13 style WAVs, 13 pattern texts). Listener output:
bpm 132.133; 43 notes in 8 parts: steel_pan 13, brass 3, bass 16, kick 1,
snare 3, hat 3, grater 1, crash 3. Provenance totals: network 24, leftover 16,
openings 3; median match 0.3344, lowest 0.1358, changed_by_search 0.
Manifest `code_sha256` for the final demo run:
`bef5934b0fc0e0db3005c12083e0024700cb447a9b0f1d840819b35f51ab01b1`
(computed after the last edit to `music.py`; if code changes, this changes).

One second 44100 Hz sine sample from another worker's verifier pattern
(440 Hz then 660 Hz with a gap) also ran: exit 0, 32 files, check passed,
`--tier 1` exited 2 with `tier unavailable`.

## Tests

Command: `python3 -m pytest -q engines/test_music.py` (from `vm-rebuild/`)

```
.....................                                                    [100%]
21 passed in 31.31s
```

21 tests, 0 failed. They cover: style and instrument tables; WAV read/write for
16 bit mono/stereo, 8 bit, 24 bit and float32; `prepare_audio` resampling and
refusals; note names and folding; tempo cost, readings and BPM estimation;
chroma distance; roles snapping, collapsing, folding, lead/second selection and
drum validation; generated song determinism; listener document schema and
provenance schema (including all three sources and `merged`); full run outputs,
manifest hashes and stage ownership; prepared and style audio formats and 13
distinct style hashes; tracker pattern text; `stages check` and `check` passing
and reporting tampered or missing files; determinism across `--seed 5 --jobs 3`
(all files identical except `manifest.json`, whose stage output hashes match);
stage redo byte-identical; `--styles` subset order and leftovers; empty
environment run; refusal cases (missing input, tier 1, tier 4, unknown style,
empty styles, answers at tier 0, broken answers JSON, short, silent, non-WAV,
input named prepared.wav) writing nothing; bad stage name leaving a folder
untouched.

## Gaps and honest differences from the book

1. **Listener accuracy is far below the book's trained networks.** The book
   promises "transcribe music made by the project's own band almost perfectly";
   this rebuild's classical DSP stand-in heard 43 notes for the 66 written notes
   of the generated song, and only 14 of 32 heard pitched notes match a written
   start (within 50 ms) and pitch class; 4 of 11 heard drums match a written
   drum type and start. It finds no organ chord part (called some notes brass)
   and has octave errors (bass written at 36..45 was reported at 30..43), and
   it reports 3 crashes where the score has 1. There are no trained weights,
   no jax, no two networks. `provenance.json` describes this one stand-in
   listener as "network"; the `steps` text says so.
2. **No real chip emulation.** The book renders with node 22 chip emulators and
   lists per-style arrangements in `RUNBOOK.md`; ours is a numpy synth with one
   plan per style, not cycle-accurate audio. Rates 32000 for SNES/N64 styles
   follow the book's note that those renders came from 32000 Hz and were
   resampled; other channel details are our approximations.
3. **No model tiers, no `--lead` CLI flag, no `--answers` path.** Tiers 1 to 3
   are refused (exit 2). Roles support `lead=` in `build_roles` and validate
   it, but the CLI has no `--lead` flag and no `arranger.house` or
   `arranger.listen` subcommands; stages are redone with `--only` instead.
4. **`--only` is an addition.** The book names separate modules/stages; this
   package folds them into one module so `python -m engines.music` works with
   only stdlib and numpy.
5. **`patterns/<style>.txt` is an addition requested by the task brief**, not a
   book output. It is not a FamiTracker import file (see above).
6. **Tempo on the generated song is 132.133, not 132.0**, because onset times
   come from STFT flux peaks with a few milliseconds of jitter. `notes.json`
   equals `heard.json` at tier 0 because the free reading keeps the heard BPM.
7. **Ranges, channel layouts, timbres and the openings heuristic are ours.**
   The OCR text gives the shape of roles and sources but not numeric ranges;
   we chose fixed ranges and documented them above.
8. **Missing pieces from the book's wider arranger:** no `arranger.band`,
   `arranger.gen.song(seed, seconds)` (we have `make_band_song`), no medley
   measurement against `arranger.songs.dramatic_notes`, no `out/medley` bits.
   `chroma_distance` and `tempo_cost` exist as measures but are not used by
   tier 0 picks.
9. **`--answers` at tier 0 is refused** (the book says a tier 0 run with
   `--answers` stops the run; it also says unreadable JSON stops it). A valid
   answers file at tier 0 exits 1 in our CLI. Tier 1 to 3 exit 2 before any
   answers handling.
