# Parity report: Primordial Paradox / Father Nigmas

Date: 2026-12-25

## Behavioural parity (green)
- non-web tests: 441 passed, 6 skipped, 0 failed
- web tests: 25 passed, 0 failed
- engines-rebuild: 68 passed, 0 failed
- `bhe prove --check`: PASS, 144 attacks
- demo verify: plan 720/720, video 900/900, chord>=0.5 90/90
- audit (vm-rebuild/AUDIT.md): 62 PASS, 0 FAIL
- music bench (loop-demo-2035.wav): 66.64% match (up from 40.35)
- art parity: 25 passed

## Byte-level 1:1 (not met)
- manifest check: 22 entries, 0 match, 12 mismatch, 10 missing; 6 digests have an unreadable hex char
- audio: captured lead vs rebuilt 7.12% exact, 13.83% pitch class vs chance 8.19%/15.44%
- capture loop: audio repeats every 181.5 s vs visual 180.0 s
- chapter starts: 2 of 16 within 1.5 s
- bar rebuild: 90/90 bars, mean_corr 0.017
- transcription: 3,433 notes, mean_corr 0.104, 7 bars >0.3
- trailer recon: worst gap 8.99 s, 122 gaps >0.5 s

## Missing inputs
- note-level score document (VM-side)
- TRAILER-FULL.md and the 3,391-file game backup (VM-side)

## Release read
The build is releasable as a behavioural reconstruction: all gates pass and the demo verifies.
It is not a byte-identical copy. A release that claims 1:1 is not supported by this evidence.
The single input that would close the gap is the VM note-level score plus the file manifest.