# Summary for Nayil (2026-10-19, written while you were away)

You asked for the engine to move as far as it can without you touching the machine. This is what that produced, in
plain words, with the honest split between "text that passes its checks" and "a game I saw run".

## What is true right now

- There is a real GameMaker project as text: 16 GML modules, 2 objects, 1 room, and every .yy generated from what is on
  disk by tools\gen_project.py, so the resource graph cannot drift from the folders.
- There is one playable slice in data: the small ship, the sailor tutorial fight, the Percy fight, four bullet recipes,
  ten dialogue entries and one opening scene. Data-driven, so you edit content, not code.
- 51 tests pass in about 4 seconds, and the data, project, provenance and clean-room checkers all pass. Everything that
  can be checked without GameMaker is checked.
- Nothing has compiled and nothing has drawn a frame. There is no GameMaker install on this PC, so any sentence
  claiming the slice runs would be a lie. It is text-valid, not runtime-proven.

## What I decided for you, so nothing waited

1. Scope is the vertical slice (small ship plus Percy), as the plan recommends. No work went into later maps.
2. Every name you have not decided is written as TODO_NAME_ in data and listed for you, never invented quietly.
3. The clean-room order is now mechanical, not a promise: `python tools/check_spec_review.py --strict` refuses while any
   spec lacks a named reviewer's verdict, and no implementation card may write code before it passes. That is the
   direct answer to the breach the manager found.

## Running work (cards on the board, in order)

- Two gate cards for code-review: a verdict on specs 01 to 13, and re-deriving the two knowledge files that were
  improved by reading the quarantined decompilation.
- Four implementation cards, each parented to the gate so they cannot start early: save and resume; audio bus with the
  musician's cue ids; the 8-bit look (integer scale, point sampling, 16 colour rooms); Percy phases plus the Prometheus
  interruption scene and both endings.
- Each implementation has a testing card and a code-review card behind it, which is how the slots run: implementation
  in gamedev, tests in testing, review in code-review, at most three workers at once.

Progress lives in PROGRESS.md, and each card appends to DEVLOG.md.

## What needs you, and only you

1. Install GameMaker Studio (free tier is enough) and log in once, then open game\PrimordialParadox.yyp. That single
   step proves or corrects the whole file format our skeleton assumes, and it is the first time any of this can run.
2. Sign MANUAL-ACCEPT\primordial-paradox\CHECKLIST.md when you have seen a frame; nothing was signed on your behalf.
3. Decide the open names when you feel like it (Kronos family name and the rest). They are marked, not guessed.

## What is still missing from the slice, stated plainly

- Font and sprites: no art exists yet. The rules for it (palette, outline, no anti-aliasing) are written and enforced,
  but the assets need an art pass and the IDE to import.
- Music: the cue registry will name your musician's PP ids and mark every sound as a placeholder until his OGG files
  land. No audio was generated or downloaded.
- Nothing is pushed: the manual gate refuses a push until the checklist is signed, by design.
