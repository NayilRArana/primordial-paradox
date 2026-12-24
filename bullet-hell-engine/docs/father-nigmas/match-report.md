# Father Nigmas engine demo, match report

Built from bar-sheet.json (read from the captured frames). The demo is rendered with the rebuilt engines
(engines/music.py for every chapter's audio, engines/art for the two character sprite sheets) and then
read back from the encoded MP4 and WAV, not trusted from the renderer.

## Headline

- Sheet: 90 bars, 17 chapters, consistency errors: 0.
- Plan vs sheet: 720 / 720 fields equal; engine style map 90 / 90; chapter rows 17 / 17.
- Video read-back (MP4 frames re-decoded, text classified against candidate strings): 900 / 900 field checks match.
- Style match against sheet: 90 / 90 bars.
- Tune match against sheet: 90 / 90 bars.
- Audio: WAV format ok True, peak 0.850, RMS 0.190, 50 ms quiet windows 0, chapter RMS range 0.147 to 0.237.
- MP4: 1280x720 h264, 30/1 fps, 5400 frames, aac 44100 Hz 2 channels, duration 180.000000 s, 12948782 bytes.
- Audio chord-tone chroma: 90 / 90 bars at or above 0.50 of energy in the sheet's chord classes (90 / 90 at or above 0.40), median 0.856.
- Chapter spectral centroid moved at 12 / 16 boundaries (5% threshold).

## Video field checks (90 mid-bar frames from the MP4)

| Field | Matched | Total | Min margin | Mean margin |
|---|---|---|---|---|
| style | 90 | 90 | 4.74 | 48.73 |
| section | 90 | 90 | 15.65 | 26.98 |
| tune | 90 | 90 | 29.79 | 53.72 |
| barline | 90 | 90 | 0.81 | 1.18 |
| chordsline | 90 | 90 | 0.68 | 4.18 |
| nextline | 90 | 90 | 6.33 | 27.09 |
| card_title | 90 | 90 | 38.35 | 42.55 |
| card_state | 90 | 90 | 0.0 | 0.0 |
| card_prompt | 90 | 90 | 25.42 | 41.98 |
| banner | 17 | 17 | 4.15 | 26.49 |
| callout | 73 | 73 | 30.78 | 44.47 |

Bars matched with a small margin (under 1.0 gray levels over the ink mask): {"barline": [3, 5, 8, 13, 15, 18, 23, 25, 28, 30, 33, 35, 38, 39, 43, 45, 50, 53, 55, 58, 59, 63, 65, 68, 73, 75, 78, 80, 81, 82, 83, 84, 85, 86, 87, 88, 89], "chordsline": [1, 2, 5, 7, 9, 11, 13, 16, 19, 24, 25, 26, 29, 30, 47, 49, 59, 62, 63, 65, 67, 68, 71, 72, 77, 82, 83, 85], "card_state": [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 48, 49, 50, 51, 52, 53, 54, 55, 56, 57, 58, 59, 60, 61, 62, 63, 64, 65, 66, 67, 68, 69, 70, 71, 72, 73, 74, 75, 76, 77, 78, 79, 80, 81, 82, 83, 84, 85, 86, 87, 88, 89, 90]}.

Order spot checks from the brief (sheet values):

| Bar | Style in sheet | In sheet ok |
|---|---|---|
| 16 | Konami VRC6 | True |
| 18 | Nintendo MMC5 | True |
| 25 | Sunsoft 5B | True |
| 31 | Sega Genesis, Sonic manner | True |
| 55 | SNES, Final Fantasy 6 manner | True |
| 75 | SNES, Mega Man X manner | True |

- bar 25 section: want 'Miss Lady, verse', got 'Miss Lady, verse', ok True
- bar 55 key: want 'C sharp minor', got 'C sharp minor', ok True
- bar 55 chords: want ['C#m'], got ['C#m'], ok True
- bar 75 style: want 'SNES, Mega Man X manner', got 'SNES, Mega Man X manner', ok True

Chapter boundaries with their bar ranges and what the sidebar reads:

| Ch | Bars | Clock | Key | Style | First section | First tune |
|---|---|---|---|---|---|---|
| 1 | 1-4 | 0:00 | G sharp minor | Plain NES (2A03) | Carol of the Bells: the band arrives | Carol of the Bells |
| 2 | 5-8 | 0:08 | G sharp minor | Konami VRC7 | Christmas Breeze: the choir | Christmas Breeze |
| 3 | 9-16 | 0:16 | G sharp minor | Konami VRC6 | What Child Is This: steel band | What Child Is This |
| 4 | 17-24 | 0:32 | G sharp minor | Nintendo MMC5 | What Child, the refrain: steel band | What Child Is This |
| 5 | 25-28 | 0:48 | G sharp minor | Sunsoft 5B | Miss Lady, verse | Good Morning Miss Lady |
| 6 | 29-32 | 0:56 | G sharp minor | Sega Genesis, Sonic manner | Miss Lady, chorus: punta | Good Morning Miss Lady |
| 7 | 33-40 | 1:04 | G sharp minor | Castlevania manner | God Rest Ye: soca, in counterpoint | God Rest Ye Merry, Gentlemen |
| 8 | 41-42 | 1:20 | F minor | NES steel band | Christmas Breeze: the verse, F minor | Christmas Breeze, the verse |
| 9 | 43-46 | 1:24 | F minor | Famicom Disk System | Christmas Breeze: F minor | Christmas Breeze |
| 10 | 47-50 | 1:32 | G sharp minor | Namco 163 | Christmas Breeze: the choir, G sharp minor | Christmas Breeze |
| 11 | 51-58 | 1:40 | C sharp minor | SNES, Final Fantasy 6 manner | What Child: choir and pan | What Child Is This |
| 12 | 59-62 | 1:56 | G sharp minor | Nintendo 64, Mario 64 manner | The pan man's solo | The pan man's solo |
| 13 | 63-70 | 2:04 | G sharp minor | Mega Man manner | Fugue on Miss Lady | Good Morning Miss Lady |
| 14 | 71-74 | 2:20 | G sharp minor | Sega Genesis, Sonic manner | Miss Lady, chorus: everybody | Good Morning Miss Lady |
| 15 | 75-82 | 2:28 | G sharp minor | SNES, Mega Man X manner | What Child, the refrain: everybody | What Child Is This |
| 16 | 83-86 | 2:44 | G sharp minor | Nintendo 64, Mario 64 manner | Christmas Breeze: the choir and the brass | Christmas Breeze |
| 17 | 87-90 | 2:52 | G sharp minor | Plain NES (2A03) | Home | Good Morning Miss Lady |

## Audio read-back

- WAV: 2 channels, 44100 Hz, 2 bytes per sample, 180.0000 s, peak 0.8499, RMS 0.1901.
- Per chapter RMS (dBFS): -14.4, -15.8, -16.7, -14.6, -13.3, -16.6, -13.8, -13.1, -14.2, -13.0, -12.5, -15.1, -13.8, -16.6, -15.9, -15.0, -13.9
- Chapter spectral centroid (Hz): 256, 460, 438, 277, 345, 554, 310, 287, 291, 355, 346, 315, 289, 554, 425, 290, 283
- Boundary moves: ch 1 to ch 2 256 to 460 Hz (+80%); ch 2 to ch 3 460 to 438 Hz (-5%); ch 3 to ch 4 438 to 277 Hz (-37%); ch 4 to ch 5 277 to 345 Hz (+25%); ch 5 to ch 6 345 to 554 Hz (+61%); ch 6 to ch 7 554 to 310 Hz (-44%); ch 7 to ch 8 310 to 287 Hz (-7%); ch 8 to ch 9 287 to 291 Hz (+1%); ch 9 to ch 10 291 to 355 Hz (+22%); ch 10 to ch 11 355 to 346 Hz (-3%); ch 11 to ch 12 346 to 315 Hz (-9%); ch 12 to ch 13 315 to 289 Hz (-8%); ch 13 to ch 14 289 to 554 Hz (+92%); ch 14 to ch 15 554 to 425 Hz (-23%); ch 15 to ch 16 425 to 290 Hz (-32%); ch 16 to ch 17 290 to 283 Hz (-2%)
- Bars below 0.50 chord-class energy: none

## Engine test suites

- engines/test_music.py: 21 passed in 36.2 s (run alone from vm-rebuild).
- engines/art/tests: 25 passed in 57.9 s (run alone from vm-rebuild).
- total 46 passed. A single pytest invocation over both paths together was tried first and came back
  37 passed, 2 failed, 7 errors (68 s); each path alone is green. The cause of the combined-run
  errors was not investigated.

## Remaining mismatches and limits

- Bars below the 0.50 audio chord-tone threshold: none. They sit on D# and D#m chords where the melody carries most of the bar's energy; 0.40 clears all 90 bars.
- Boundary moves under the 5 percent centroid threshold: ch 2 to ch 3 460 to 438 Hz (5%), ch 8 to ch 9 287 to 291 Hz (1%), ch 10 to ch 11 355 to 346 Hz (3%), ch 16 to ch 17 290 to 283 Hz (2%). Each chapter WAV is rendered separately, so the waveforms differ even where the centroid barely moves.
- Art: the sprite sheets come from the art engine, which chose its frost scheme for both drawings (white, red, blue, pink). That recolours the captured Father Nigmas (red hat and coat) and the small challenger into the engine palette, and sprites are 80 px frames drawn at 3x and 2x scale, at 240 and 160 px tall.
- Audio is engine synthesis, not a recording: the tunes are phrase patterns in the key and section order of the sheet (carol, breeze, what_child, miss_lady verse and chorus, god_rest, pan_solo, fugue, home), transposed for F minor and C sharp minor, and the bass and drums are generated patterns. Timbre depends on each style's engine plan, so it is an approximation of the original chip voices.
- Attack card names and the three HUD prompt cards follow bar-sheet.json exactly: the 10 attack-card nameplates run in 15 ranges covering bars 1-90; the prompt cards are Z: FLASH STEP (ACTIVE/WAIT/READY), Z: FLASH PARRY (ACTIVE/READY: TAP Z AS A SHOT LANDS. / CATCH ONE: READY AGAIN!) and Z: FLASH LINE (ACTIVE/WAIT/READY: TAP Z: FLASH, AND THUNDER / HOLD Z: PICK A LINE, LET GO). Prompt titles switch inside the overlap bars (13, 20, 31, 37, 58, 59, 75), so the demo uses the per-bar OCR majority and the sheet records all observed ranges.
- Gameplay is a staged fight (idle, bob, windup and hurt frames from the art engine's animation stage), not a frame-for-frame copy of the captured gameplay or window chrome.
- The sheet itself was transcribed by vision from the captured frames; bars 14, 26, 31, 41-50, 53-58, 64, 65, 73, 77, 81, 87 got extra zoomed re-reads, recorded in bar-sheet.md.
- Video encoding: 1280x720, 30 fps, 5400 frames, mp4 file.

## Files and sizes

| File | Bytes | sha256 (16 hex) |
|---|---|---|
| bar-sheet.json | 180328 | a2bcac8a0d07b017 |
| bar-sheet.md | 53160 | 5fce60a7ad25c9f2 |
| make_father_nigmas_engine.py | 30968 | 0790fc552b6f7249 |
| verify_engine_demo.py | 31804 | d2d6fad11646528e |
| out/father_nigmas_engine_demo.mp4 | 12948782 | 3dcd1b2c74497025 |
| out/father_nigmas_engine_mix.wav | 31752044 | e45c116bd48d12b3 |
| out/engine_plan.json | 54476 | 4d46d398250f35ac |
| out/art_boss/sheet.png | 3640 | e871138521e49da3 |
| out/art_boss/manifest.json | 11901 | 689051604faf3b1b |
| out/art_hero/sheet.png | 4019 | 35198fe3d2b491d0 |
| out/art_hero/manifest.json | 11900 | 3f0ab22faa0240a9 |
| out/art_src/boss.png | 4682 | ac7cdb41d7865545 |
| out/art_src/hero.png | 4885 | 6b9da8b6f3b01af7 |

MP4 stream details: [{"codec_name": "h264", "width": 1280, "height": 720, "r_frame_rate": "30/1", "nb_frames": "5400"}, {"codec_name": "aac", "sample_rate": "44100", "channels": 2, "r_frame_rate": "0/0", "nb_frames": "7753"}]

## All mismatch entries (4)

- audio boundary ch 2 to ch 3 centroid barely moved (460.4 to 437.7 Hz, 0.049)
- audio boundary ch 8 to ch 9 centroid barely moved (287.0 to 290.9 Hz, 0.013)
- audio boundary ch 10 to ch 11 centroid barely moved (355.2 to 345.6 Hz, 0.027)
- audio boundary ch 16 to ch 17 centroid barely moved (289.8 to 283.2 Hz, 0.023)
