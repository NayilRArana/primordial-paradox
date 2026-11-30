# DEMO NARRATOR, 2026-11-16 (card t_2514df86, fix 1 of JUDGE-PANEL-2026-11-16)

## What the panel asked

Fix 1, criterion Demo: "add a recorded human voice explaining the talk input and the model verdict", so that "a
judge will hear the explanation and see the cursor choose TALK then SPARE during the Morgan and Percy fights in
the 3 minute video".

The picture half of that sentence was already in the cut and is not touched here: S5 is Morgan's own TALK capture
(three written replies, the enemy turn, SPARE, then the quay pages) and S6 is Percy's fight (two TALK turns, SPARE,
PERCY JOINS THE PARTY). What was missing is the input being said out loud. The old S5 paragraph started at the
verdict and never told a listener what the player had done to earn it.

## What this machine can and cannot record, stated before anything is claimed

There is no human voice anywhere in this repository (`output/demo/narration` holds six SAPI5 clips and nothing
else), and an unattended run has nobody to speak into a microphone. So this card does what the build's own offline
rule allows: it rewrites the words, re-speaks them with the same offline voice the track has always used
(`Microsoft Zira Desktop - English (United States)`, SAPI5, rate 0), and re-mixes them under the game's audio.

The verification says exactly that and no more: `output/demo/nightly-2026-11-16-voiceover_verify.json` labels the
voiceover `"synthesized on this machine with the Windows SAPI5 voice above, not a human recording"`. A judge
hearing it hears an explanation of the input and the verdict. A judge reading the verify file learns the voice is
synthesized, which is the honest description of the artifact.

A real booth take is still open work and it is Nayil's to record. The tool that consumes one needs no change: any
16 bit wav dropped at `output/demo/narration/S5.wav` under the same words is what the cut mixes, and
`tools/demo_voiceover.py --check` measures it against the window either way.

## What changed

`data/demo/narration.json` S5 and `knowledge/DEMO-SCRIPT.md` section 12 S5, one identical string in both
(`tests/test_demo_narration.py` fails if they drift):

- before: "This is the claim the hackathon is about. Each reply is sent to a Meta model, {judge}, and the verdict
  comes back and is drawn inside the game's own NES text box. The WILL bar only goes up. Three separate calls,
  three rows of the bake file, and the quay saves on its own entry."
- after: "You pick TALK, then one of three written replies. That line, with Morgan's card and the fight's state,
  goes to a Meta model, {judge}, and one verdict comes back, drawn in the game's own NES text box. Each verdict
  raises the meter under his name, and with it full the same cursor picks SPARE instead of FIGHT. Three replies,
  three rows of the bake file, and the quay saves on its own entry."

Why the wording is what it is:

- "one of three written replies" is `data/dialogue` id `talk_morgan`, whose three lines are the TALK options;
  `data/talk_cards.json` has no morgan card, so the replies are the authored options and not free text.
- "Morgan's card and the fight's state" is the request shape in `data/meta_bake.json` row `fight/morgan/1`: the
  character block, the scene block (turn, HP bands, mercy, mood, the allowed effects) and the player line.
- "the meter under his name" is the enemy MERCY meter (`pp_battle_director.gml` line 1737), not the party's WILL
  row at y 156, and it is described rather than named so the S5 caption's own "WILL bar" wording is not
  contradicted on the same frame.
- "three rows of the bake file" is unchanged from the old paragraph and is still `fight/morgan/1` to `3`. Those
  three rows are `source: fallback`, so the paragraph says what the mechanism does and does not claim a live
  answer was recorded for these three replies.

The other five paragraphs, all six windows and every caption are unchanged. S1's window still opens at 4.2 s, so
the new title card's lines are not talked over.

## What was measured

| measure | value |
| --- | --- |
| S5 clip, re-spoken | 27.767 s (was 18.78 s), inside a 30.60 s window, `demo_voiceover --check` PASS |
| narration test | `python -m pytest tests/test_demo_narration.py -q`, 7 passed |
| cut build | `demo_cut_180.py --build --video output/demo/nightly-2026-11-16-voiceover.mp4`, every row PASS |
| caption rows in the delivered file | caption_S1 to S6 PASS, 3,635 to 5,375 ink pixels in the band |
| narration rows in the delivered file | narration_S1 to S6 PASS, S5 mean -18.8 dB against -27.9 dB for the ducked game track |
| the new words are in the film | S5 clip correlated back out of the delivered audio: r=0.824 at a lag of 5 ms, start 78.60 s |
| S6 and S4 clips, same test | r=0.825 and r=0.801, both at 5 ms |
| music bed summed under it | `demo_music_bed.py --verify` every row PASS, picture packet MD5 identical before and after |
| whole film | 180.000 s, 10,800 frames, 768x784 at 60 fps, h264 plus aac, mean -18.6 dB |

## A collision this card walked into

Four cards were running at once against the same three files (`data/slice.json`, `tools/video_builder.py`,
`tools/demo_cut_180.py`) and the same cut. Two things happened during this run:

1. The first build composed the title card with the 5.00 s value and the checks read 16.00 s a minute later, so
   `title_card_up_late` failed on a film that had nothing wrong with its narration. The second build, on a settled
   tree, passed every row.
2. `knowledge/DEMO-SCRIPT.md` was reverted to HEAD at 21:24 by another lane (section 12 was uncommitted work), which
   broke `tests/test_demo_narration.py` and took this card's S5 words with it. Section 12 is restored here with the
   new S5 paragraph, and the test is green again.

Both are contention on `knowledge/DEMO-SCRIPT.md` and `data/slice.json`, not defects in the narration.

## Files

- `output/demo/nightly-2026-11-16-voiceover.mp4`, the delivered take: the cut's own narration over the game's
  audio with the game's own cues summed under it.
- `output/demo/nightly-2026-11-16-voiceover_verify.json`, every row of the cut's own check.
- `output/demo/nightly-2026-11-16-voiceover_music_verify.json`, the bed rows and the picture MD5 equality.
- `output/demo/nightly-2026-11-16-voiceover_prebed.mp4` and its verify copy, the same cut before the bed, kept as
  the level comparison the music check needs.
- `output/demo/narration/S1.wav` to `S6.wav`, re-spoken, S5 carrying the new paragraph.

The nightly name `output/demo/nightly-2026-11-16.mp4` is left to the testing lane's card (t_93a0b8d6). Any build
of it that runs `demo_cut_180.py --build` speaks these clips, so it inherits this paragraph with no further change.
