# README refresh 2026-12-09, run 1 tracker

Repo: <repo>
Folder R: knowledge\readme-2026-12-09\
Started: 2026-12-09 (orchestrator run 1)

| id | lane | owner | files owned | acceptance check | status | evidence |
|----|------|-------|-------------|------------------|--------|----------|
| L1 | AUDIT | l1-audit | knowledge/readme-2026-12-09/AUDIT.md | Every README.md line outside README-BADGES block covered with verdict TRUE/STALE/WRONG/UNVERIFIABLE, plus missing features list | done, verified | 493 lines, 443 verdict rows, every line 1-529 covered, badges block exempt; missing features and 14 screenshots listed. Evidence: knowledge/readme-2026-12-09/AUDIT.md |
| L2 | BUILD | l2-build | knowledge/readme-2026-12-09/BUILD.md | Build time and .win timestamp recorded, compile exit code noted | done, verified | BUILD.md: exit 0, 2026-12-09 12:14:06 to 12:14:16 PST, .win 1115596 bytes timestamp 12:14:15 PST, matches output/PrimordialParadox/PrimordialParadox.win on disk. D: 20G free. |
| L3 | CAPTURE | l3-capture | knowledge/readme-2026-12-09/CAPTURES.md, knowledge/readme-2026-12-09/shots/ | Each target shot is a 768x720 crop from current build or NOT PLAYED with reason, save sha256 before/after match | done, verified | 7 saved (title, overworld, police heat, fight menu, deck rat battle, quay dock, percy intro), all file-checked 768x720, from .win 2026-12-09 12:14; 10 NOT PLAYED with reasons. Save sha256 before/after matched per run. Evidence: CAPTURES.md, shots/CAPTIONS.md |
| L4 | CURRENT ART | l4-art | knowledge/readme-2026-12-09/art_current/, knowledge/readme-2026-12-09/ART-LIST.md | Each render from shipped files, no render_battle_visuals party strip, nes_check where applies | done, verified | 28 png in art_current, 28 rows in ART-LIST (5 maps, 8 tile sheets, 4 char sheets, 7 portraits, 3 enemy, 1 bg). nes_check PASS 18 FAIL 10, recorded per file. No party strip used. Evidence: ART-LIST.md |
| L5 | CONSENSUS | l5-consensus | knowledge/readme-2026-12-09/CONSENSUS.md | Each candidate picture and non-TRUE sentence has verdicts from at least 2 independent models, no unresolved objection | pending L3 L6 | brief l5-brief.md |
| L6 | TESTS | l6-tests | knowledge/readme-2026-12-09/TESTS.md | Exact totals from local pytest and one Pine run, with date | done, verified | 2026-12-09: local 4 failed, 3375 passed, 49 skipped, 61 xfailed, 9 xpassed, 617 warnings in 1101.02s; Pine (3 shards) 3194 passed, 2 failed, 186 skipped, 70 xfailed, 5 xpassed, 580 warnings. D: dropped to 2.5G mid run, cleared pytest-of-naran, back to 42G then 49G. Evidence: TESTS.md |
| L7 | README | orchestrator | README.md, docs/screenshots/ | readme_meta rewrite then check prints ok, check_readme prints PASS, re-read vs AUDIT.md | pending | BRIEF.md section L7 |
| FINISH | DONE.md | orchestrator | knowledge/readme-2026-12-09/DONE.md | What changed, every picture with source and date, NOT PLAYED list, node usage/failures, spend estimate | pending | BRIEF.md Finish |

## Node log (detail in NODES.md)
See NODES.md for every node use and failure.

## Capture schedule
L3 first try at start. On exit 4 (busy or codex running), keep retrying every 20 minutes up to 10 hours, log each attempt in CAPTURES.md, run other lanes meanwhile.

## Rules for every lane
No em dashes or en dashes. No commits. No credential files. Guarded drivers only for game windows. Never stop Codex. Never reset/checkout/stash/clean/revert. Back up edited files to .bak-20261209-readme (except README.md and new files). Keep D: above 15 GB free.
