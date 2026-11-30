# HUMANIZE-KIT 2026-10-29: the write-up and the six captions, checked against the channel's own tells

Card t_b0a9aa6f. Three people in #build-for-your-world read a submitted page on 2026-10-26 and named the
defects in it, in their own words, so those words are the bar this card is measured by:

- MisterFesk, 3:42 AM: "there are some dots that glows on and off (common Ai pattern)", "Wordings like
  'Partners, not an agency' felt more like a random phrase with no story (Ai filler)", "the site is not
  engaging users into a story ... Not proper story that guides toward the CTA".
- YASHH, 3:43 AM: "also, the cursor pointer is a psychological distraction".
- whinhosa, 12:22 PM: "Just write like a human, your AI should remain within it's chat interface".

The card's check is "humanizer pass flags zero of the channel tells", so the tells are code, not taste:
`tools/check_copy_tells.py` holds the four rules and `tests/test_copy_tells.py` asserts the two artifacts
come back clean and that a sample written to carry all four still raises all four.

## The four rules, and what each one measures

| rule | what the channel named | what the checker reads |
| --- | --- | --- |
| filler | a random phrase with no story | AI vocabulary, marketing cliches, signposting, chatbot artifacts, negative parallelism, a sentence that asks and answers itself, long dashes, exclamation marks, non-ASCII |
| glow-dot | dots that glow on and off | glowing dot, dot pattern, particles, animated gradient, glow effect, aurora |
| cursor | a cursor pointer used as decoration | custom cursor, cursor trail, cursor dot, cursor follower, sparkle |
| story-cta | no story that guides toward the CTA | the first sentence must carry a number or a proper noun, and the last sentence must name an action the reader can take |

The captions are one narration in six pieces, so story-cta is measured on the set: S1 opens concrete and
S6 carries the action.

## What changed

- `tools/check_copy_tells.py`, new. Reads the write-up with the LaTeX stripped and the six captions through
  `tools/demo_overlay.py`'s own reader, so the words checked are the words burned.
- `knowledge/submission-kit-2026-10-24-writeup.tex`, rewritten. Same seven paragraphs, same facts, same
  numbers; the closing sentence now sends the judge to the recording and to `tools/nes_audit_all.py` instead
  of ending on a plan for the next nine days.
- `knowledge/SUBMISSION-KIT-2026-10-24.md`, section 1.1 kept byte for byte with the .tex (checked word by
  word: `same words: True`), the word count corrected from 515 to 530, and section 2's six caption rows and
  its read-time sentence brought to the new text.
- `knowledge/DEMO-SCRIPT.md`, six `Caption, verbatim:` lines. The facts stay (14 seconds, 1,238 steps,
  twelve drive shots, three replies, one page and one flag, FIGHT then TALK) and the last caption carries the
  call to action.
- `tests/test_copy_tells.py`, new, 4 tests.
- `output/demo/caption_S1.png` to `caption_S6.png` re-rendered by `tools/video_builder.py --captions
  output/demo`, so the burned band PNGs hold the new words.

## The measurement

    write-up: knowledge/submission-kit-2026-10-24-writeup.tex, 542 words
      PASS  0 flag(s)
    captions: knowledge/DEMO-SCRIPT.md, 113 words
      PASS  0 flag(s)
    TOTAL 0 flag(s) across the four channel tells

- Write-up body: 530 words by script, identical in the .tex and in section 1.1 of the kit.
- One page still proven, not assumed: `pdflatex` then `pdfinfo` returns `Pages: 1`, `Page size: 612 x 792
  pts (letter)`.
- Caption lengths: 79 to 113 characters, 2.6 to 3.8 seconds of reading at 30 characters a second, and every
  one of the six still wraps to two lines at the band's caption size, so no font shrank and nothing clipped.
- The overlay still draws both receipt shots on real frames: S6 plate `(24, 246, 744, 492)`, 11 lines; S5
  plate `(24, 12, 744, 172)`, 7 lines.
- Tests: `tests/test_video_builder.py`, `tests/test_demo_overlay.py`, `tests/test_demo_shots.py` and
  `tests/test_copy_tells.py` together are 44 passed. The full suite is 2389 passed, 11 failed, and none of
  the 11 is in a file this card touched: six in `tests/test_build_inputs.py` and one in `tests/test_project.py`
  (untracked resources in the GameMaker project, `git ls-files` does not carry them), three in
  `tests/test_walk_ship_aboard.py` (the quay map carries two `ship_aboard` say triggers, expected one), and one
  in `tests/test_test_inputs.py` (two `pytest.skip` calls guarded by a path existence test). Those are other
  cards' business; this card did not change a map, a `.yyp` or a skip guard.

## What this does not touch

- `arananet/meta-hackathon/kit/WRITEUP-V1.md` is a separate, longer submission draft and its own card's
  business. It was not rewritten here.
- `DEMO-CUT-V3.srt` and the cut built from it carry their own caption table inside
  `DEMO-CUT-V3-generator.py`, not the six DEMO-SCRIPT captions, so this rewrite does not make them stale.
- No outward action: nothing was posted, uploaded or sent.

## Reproduce

    "C:/Users/naran/AppData/Local/Python/bin/python.exe" tools/check_copy_tells.py
    "C:/Users/naran/AppData/Local/Python/bin/python.exe" -m pytest -q tests/test_copy_tells.py tests/test_video_builder.py
    cd knowledge && pdflatex submission-kit-2026-10-24-writeup.tex && pdfinfo submission-kit-2026-10-24-writeup.pdf
