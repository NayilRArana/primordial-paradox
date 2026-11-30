# PALETTE PASS LIST, run 27 (first feed), 2026-11-17

## R27. Run 27, the first feed of 17 November, full pass

Full pass and not a delta: `grep -i autochecks data/pine_ledger.csv` in `arananet/pine` ended at `po-autochecks-v26b-0`,
`2026-11-16T08:45:49-0800`, before this card's job at `2026-11-17T00:06:24-0800`. No `autochecks` job had run on
17 November.

Card `t_c679f42d`, job window 00:06 to 00:08 Pacific on 17 November 2026. HEAD was `f6722305` at 00:04 and still
`f6722305` at 00:14 (`git rev-parse --short HEAD`), four commits on from run 26's `390e9dc7`. Uncommitted paths read
1153 before the job and 1153 after (`git status --porcelain | wc -l`), and `find . -newermt "2026-11-17 00:00" -type f
-not -path "./.git/*"` printed nothing, so no tracked file moved while the job ran.

Rule served, `knowledge/ART-BIBLE.md` RULE 0 (Nayil, 2026-10-22): palette first, synergy between background and sprites.

Rulers, `sha256sum` on this disk at 00:04, first 16 hex characters, against run 26's reading:

| Ruler | sha256, first 16 hex | Run 26 | Moved by |
| --- | --- | --- | --- |
| `knowledge/ART-BIBLE.md` | `3b73d28ec30fa8a2` | `3b73d28ec30fa8a2` | did not move |
| `data/scene_palettes.json` | `1ed0185b8ad4a4f5` | `1ed0185b8ad4a4f5` | did not move |
| `tools/palette_synergy.py` | `bdcb0b6e5066004e` | `bdcb0b6e5066004e` | did not move |
| `tools/nes_audit_all.py` | `8e384e067150f5d8` | `8e384e067150f5d8` | did not move |
| `data/nes_palette.json` | `2fba4fddd1bc7416` | `2fba4fddd1bc7416` | did not move |

All five are the same bytes run 26 measured, on a HEAD four commits newer, so the four commits touched neither tool and
neither data file. A row that moved below would be a row about the art, not about the ruler.

### R27.1 What ran, and one disclosed gap

`--help` was read for both tools at 00:03. `palette_synergy.py` still offers no `--all`, so the card's `--all` is
carried as `--gate --out output/ps_auto27.json`, the substitution runs 21 to 26 made; `nes_audit_all.py` ran
`--no-write` so the audit writes no page into the repo. Both checks travelled in one zip and one job:

```
python pine_offload.py --shards 1 --name autochecks-r27  --cmd 'cd projects/primordial-paradox && python tools/palette_synergy.py --gate --out output/ps_auto27.json ; python tools/nes_audit_all.py --no-write'
python pine_offload.py --shards 1 --name autochecks-r27b --cmd 'cd projects/primordial-paradox && python tools/palette_synergy.py --gate --out output/ps_auto27.json ; python tools/nes_audit_all.py --no-write'
```

| Job | Result file | Window | Wall | Turns | Turn id | LLM cost | Sandbox cost |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `autochecks-r27` | `offload-autochecks-r27-0.json`, 432 bytes | 00:03 | 0 s | 0 | none, status error | not recorded | not recorded |
| `autochecks-r27b` | `offload-autochecks-r27b-0.json`, 2,527 bytes | 00:06:09 to 00:08:27 | 111.1 s | 22 | `turn_a1e9eb8b03e76903d346312562a04e32_1` | $0.10231 | $0.0056 |

The first attempt died at upload, not in the tools: `upload attempt 1 for autochecks-r27-0 failed (TimeoutError)`,
`attempt 2 (TimeoutError)`, `attempt 3 (TimeoutError)`, `done autochecks-r27-0 error`, on a zip of 45,415,405 bytes.
It was re-run once as `autochecks-r27b`, which completed first try (`upload_attempts: 1` in its JSON). No credential
file was opened.

Disclosed gap, and it is this run's own doing: chaining the two tools with `;` in one `--cmd` left `results_txt` holding
only the second tool's text, so `offload-autochecks-r27b-0.json` carries the NES page verbatim and the palette verdict
only as the audit's own synergy line, `synergy: 10 pair(s), 0 gated failure(s), 2 advisory (report
output/palette_synergy.json)`. The palette tool's own `10 entry(ies) ... 2 advisory failure(s)` line is therefore not
in the artifact this run, and the per-entry table in R27.2 is sourced from `output/palette_synergy.json` at 21:52 on
16 November (223,205 bytes, sha256 `6ac328abe49e1abce83a15b0776fa7a8ee6bef49457f3c1d3df81ca3f268e9f0`), written by a
local run after run 26 with the same five rulers, plus `output/ps_auto27.json` staying in the sandbox as run 25's and
run 26's did. Its aggregate agrees with the Pine line: same 10 pairs, 0 gated, 2 advisory. Next feed should run the
two tools as two jobs, as runs 21 to 26 did, so each verdict line lands in its own JSON.

### R27.2 Palette, every entry, pass or fail (run 27)

| Entry | Scene | Ground | State, run 27 | Findings | Failing rules (rule counts from the report) | Delta vs run 26 | Owner card |
| --- | --- | --- | --- | --- | --- | --- | --- |
| E0 | battle_corridor | `output/bg_battle_corridor_frame.png` | PASS | 0 | - | none | none needed |
| E1 | battle_corridor | `output/bg_battle_corridor_frame.png` against `output/sprites_v2_sheet.png` | NOT MEASURED by the tool's verdict, `by_product` true | 220 | `sprite_tile` 206, `set_member` 14 | none | none, ruling `t_c93a983f` (done) says advisory |
| E2 | battle_deck_night | `output/bg_battle_deck_night_frame.png` | PASS | 0 | - | none | none needed |
| E3 | ship | `game/sprites_src/env/ts_ship.png` | PASS | 0 | - | none | `t_4d5984b4` (done) |
| E4 | ship | `output/nes_title_frame.png` | FAIL | 245 | `palette_count` 213, `set_member` 16, `white_blob` 8, `body_ground` 8 | none | none, open since run 12 |
| E5 | southampton | `output/southampton_sample_frame.png` | PASS | 0 | - | none | `t_dec4e92c` (done) |
| E6 | title | `output/nes_title_frame.png` | FAIL | 135 | `palette_count` 116, `overlay_contrast` 10, `set_member` 9 | none | `t_758934a8` and `t_4f18c0ac` (both done) |
| E7 | westminster | `output/westminster_sample_frame.png` | PASS | 0 | - | none | none needed |
| E8 | westminster | `output/westminster_sample_frame.png` | PASS | 0 | - | none | `t_b01c88ff` (done) |
| E9 | winchester | `output/winchester_sample_frame.png` | PASS | 0 | - | none | none needed |

Trend versus the last run: flat, row for row and rule for rule. Seven PASS, two FAIL, one not measured, at run 27
exactly as at runs 21 through 26. The sum over the whole report is 600 rule hits, split `palette_count` 329,
`sprite_tile` 206, `set_member` 39, `overlay_contrast` 10, `white_blob` 8, `body_ground` 8
(`grep -o '"rule": "[a-z_]*"' output/palette_synergy.json | sort | uniq -c`), which is run 26's per-entry split added
up to the digit. Nought of the ten is gated: `grep -c '"gate": true' data/scene_palettes.json` still returns 0.

What is red, named rather than re-audited: E4 carries 245 advisory findings and no owner card for the sixteenth pass
running, first flagged at run 12, so it cannot go green until gamedev or Nayil names an owner; E6 carries 135 and its
two owner cards read done without the count moving; E1 is unmeasured by product by ruling `t_c93a983f`. The first
failing sentence of both reds is unchanged from run 26, which quoted it from the sandbox: `background area 0,16 needs
colours $0C $12, which no single background palette carries, so the frame needs a fifth background palette`.

### R27.3 NES, every file the audit measures (run 27)

Verdict line, `results_txt` of `autochecks-r27b`: `nes_audit_all: PASS  170 file(s), 5 failing (sheet 5), 0
unmeasured`, exit 0, the same line run 26 read.

| Class | Files | Pass | Fail | Gate | vs run 26 |
| --- | --- | --- | --- | --- | --- |
| frame | 9 | 9 | 0 | GATED | same |
| asset | 155 | 155 | 0 | GATED | same |
| sheet | 6 | 1 | 5 | advisory | same |

All 9 frames and all 155 sprites and background sources pass, which is the part of this card that gates. The five
sheet reds, the same five paths as runs 25 and 26, with the same size, pixel count and rule counts, each read out of
`results_txt` of `autochecks-r27b`:

| Path | Size | Pixels | Rules measured | Owner card |
| --- | --- | --- | --- | --- |
| `output/render2_demo_preview.png` | 1920x2026 | 3,889,920 px | background_area x186, grid x1, palette x538, screen_colours x1 | demo render, no open card |
| `output/title_ui_preview.png` | 1920x784 | 1,488,817 px | background_area x301, palette x7 | `t_758934a8` (done) |
| `output/sfx_preview_3x.png` | 520x864 | 449,280 px | background_area x408, palette x215, screen_colours x1 | music lane, no open card |
| `output/bg_battle_preview.png` | 520x232 | 4,099 px | background_area x183 | no open card |
| `output/env_ship_preview.png` | 996x1092 | 2,258 px | background_area x131, grid x2 | no open card |

Scope gaps, reported and not scored as passes: 148 output file(s) named by this repository's data are not in the
sandbox tree, the same 148 as runs 24, 25 and 26, and 11 of the 26 PNGs in `output/` were skipped by name.

### R27.4 What this run cost

One Pine job, one zip, one blocking wait. `data/pine_ledger.csv` row `po-autochecks-r27b-0`, `2026-11-17T00:06:24-0800`:
22 turns, 111.1 s wall, $0.0056 sandbox, $0.1023 LLM. The failed upload cost no sandbox time; it is the second feed in
three to lose attempt 1 to `TimeoutError` (run 26 lost the same way), so the 45 MB zip on a cold connection is the
recurring risk on this card.

## R26. Run 26, the second feed of 16 November, delta against run 25

This card was fed twice on 16 November, so this section is a delta and not a second full pass: it reads run 25's
result artifact, `arananet/pine/data/results/offload-autochecks-v25a2-0.json` (4,041 bytes on this disk), and prints
only the rows that moved. No row moved. All ten palette entries and the whole NES verdict read exactly as run 25.

Card `t_9048287a`, jobs 08:43 to 08:48 Pacific on 16 November 2026. HEAD was `390e9dc7` at 08:41 and still `390e9dc7`
at 08:49 (`git rev-parse --short HEAD`). Uncommitted paths read 1111 before the jobs and 1112 after
(`git status --porcelain | wc -l`); the one added path is audio work under `assets/audio/pp_15b_credits_spare_v5/`
written by another lane while these jobs ran (`find . -type f -newermt "2026-11-16 08:40"`), not these jobs.
Neither job touched a tracked file. `output/ps_auto26.json` stayed in the sandbox and was not fetched, the same as
run 25's `output/ps_auto25.json`; nothing below is quoted from it.

Rule served, `knowledge/ART-BIBLE.md` RULE 0 (Nayil, 2026-10-22): palette first, synergy between background and sprites.

Rulers, `sha256sum` on this disk at 08:41, first 16 hex characters, against run 25's reading:

| Ruler | sha256, first 16 hex | Run 25 | Moved by |
| --- | --- | --- | --- |
| `knowledge/ART-BIBLE.md` | `3b73d28ec30fa8a2` | `3b73d28ec30fa8a2` | did not move |
| `data/scene_palettes.json` | `1ed0185b8ad4a4f5` | `1ed0185b8ad4a4f5` | did not move |
| `tools/palette_synergy.py` | `bdcb0b6e5066004e` | `bdcb0b6e5066004e` | did not move |
| `tools/nes_audit_all.py` | `8e384e067150f5d8` | `8e384e067150f5d8` | did not move |
| `data/nes_palette.json` | `2fba4fddd1bc7416` | `2fba4fddd1bc7416` | did not move |

So both tools and both data files are the same bytes run 25 measured. A row that moved would be a row about the art,
not about the ruler.

### R26.1 What ran

```
python pine_offload.py --shards 1 --name autochecks-v26a  --cmd 'cd projects/primordial-paradox && python tools/palette_synergy.py --gate --out output/ps_auto26.json'
python pine_offload.py --shards 1 --name autochecks-v26a2 --cmd 'cd projects/primordial-paradox && python tools/palette_synergy.py --gate --out output/ps_auto26.json'
python pine_offload.py --shards 1 --name autochecks-v26b  --cmd 'cd projects/primordial-paradox && python tools/nes_audit_all.py --no-write'
```

Both `--help` pages were read at 08:41. `palette_synergy.py` still offers no `--all`; the card's `--all` is carried
as `--gate --out`, the substitution runs 21 to 25 made. `nes_audit_all.py` ran `--no-write` so the audit writes no
page into the repo, as at run 25.

| Job | Result file | Window | Wall | Turns | Turn id | LLM cost |
| --- | --- | --- | --- | --- | --- | --- |
| `autochecks-v26a` | `offload-autochecks-v26a-0.json` | 08:43 | 0 s | 0 | none, status error | not recorded |
| `autochecks-v26a2` | `offload-autochecks-v26a2-0.json` | 08:43:34 to 08:45:08 | 64.3 s | 13 | `turn_454c251a4bbe0dcd899af9bb88816cbe_1` | $0.07415 |
| `autochecks-v26b` | `offload-autochecks-v26b-0.json` | 08:45:29 to 08:48:20 | 138.0 s | 27 | `turn_9ea93ab533467bda90b235c2eb64221c_1` | $0.24338 |

The first attempt failed at upload, not in the tool: `upload attempt 1 for autochecks-v26a-0 failed (ConnectionError)`,
`attempt 2 (TimeoutError)`, `attempt 3 (ConnectionError)`, `done autochecks-v26a-0 error`, with the zip built at
44,994,642 bytes. The job was re-run once as `autochecks-v26a2` and completed; no credential file was opened.

### R26.2 Palette, every entry, pass or fail (run 26)

Verdict line, `results_txt` of `v26a2`: `palette_synergy: 10 entry(ies), 0 gated failure(s), 2 advisory failure(s), 1
not measured; report output/ps_auto26.json`, exit 0. Identical in every number to run 25's verdict line.

The byte proof is `output/palette_synergy.json`, pulled back from the sandbox by the NES job at 08:46: 223,205 bytes,
sha256 `b2fbeb2ddb0a3373e2835020c363bbabe51dc67e0b6d29429b49520ea890b8bd`, which is run 25's size and run 25's hash
character for character. So the per-rule split below is that same file's count, not a claim carried by hand.

| Entry | Scene | Ground | State, run 26 | Findings | Failing rules (from the identical report) | Delta vs run 25 | Owner card |
| --- | --- | --- | --- | --- | --- | --- | --- |
| E0 | battle_corridor | `output/bg_battle_corridor_frame.png` | PASS | 0 | - | none | none needed |
| E1 | battle_corridor | `output/bg_battle_corridor_frame.png` against `output/sprites_v2_sheet.png` | NOT MEASURED by the tool's verdict, `by_product` true | 220 | `sprite_tile` 206, `set_member` 14 | none | none, ruling `t_c93a983f` (done) says advisory |
| E2 | battle_deck_night | `output/bg_battle_deck_night_frame.png` | PASS | 0 | - | none | none needed |
| E3 | ship | `game/sprites_src/env/ts_ship.png` | PASS | 0 | - | none | `t_4d5984b4` (done) |
| E4 | ship | `output/nes_title_frame.png` | FAIL | 245 | `palette_count` 213, `set_member` 16, `white_blob` 8, `body_ground` 8 | none | none, open since run 12 |
| E5 | southampton | `output/southampton_sample_frame.png` | PASS | 0 | - | none | `t_dec4e92c` (done) |
| E6 | title | `output/nes_title_frame.png` | FAIL | 135 | `palette_count` 116, `overlay_contrast` 10, `set_member` 9 | none | `t_758934a8` and `t_4f18c0ac` (both done) |
| E7 | westminster | `output/westminster_sample_frame.png` | PASS | 0 | - | none | none needed |
| E8 | westminster | `output/westminster_sample_frame.png` | PASS | 0 | - | none | `t_b01c88ff` (done) |
| E9 | winchester | `output/winchester_sample_frame.png` | PASS | 0 | - | none | none needed |

Trend versus the last run: flat, row for row. Seven entries PASS, two FAIL, one not measured, at run 26 exactly as at
runs 21, 22, 23, 24 and 25. The first failing sentence of both reds is unchanged and quoted from `v26a2`'s
`results_txt`: `background area 0,16 needs colours $0C $12, which no single background palette carries, so the frame
needs a fifth background palette`.

What is red, named rather than re-audited: E4 carries 245 advisory findings and has no owner card for the fifteenth
run running, first flagged at run 12, so it cannot go green by anyone's hand until gamedev or Nayil names an owner;
E6 carries 135 and its two owner cards read done without the count moving; E1 is unmeasured by product by ruling
`t_c93a983f`. Nought of the ten is gated, `grep -c '"gate": true' data/scene_palettes.json` still returns 0.

### R26.3 NES, every file the audit measures (run 26)

Verdict line, `results_txt` of `v26b`: `nes_audit_all: PASS  170 file(s), 5 failing (sheet 5), 0 unmeasured`, exit 0,
the same line run 25 read.

| Class | Files | Pass | Fail | Gate | vs run 25 |
| --- | --- | --- | --- | --- | --- |
| frame | 9 | 9 | 0 | GATED | same |
| asset | 155 | 155 | 0 | GATED | same |
| sheet | 6 | 1 | 5 | advisory | same |

All 9 frames and all 155 sprites and background sources pass, which is the part of this card that gates. The five
sheet reds, same five paths at run 25 and run 26, with the same rule counts and the owner each carried at run 25:

| Path | Size | Pixels | Rules measured | Owner card |
| --- | --- | --- | --- | --- |
| `output/render2_demo_preview.png` | 1920x2026 | 3,889,920 px | background_area x186, grid x1, palette x538, screen_colours x1 | demo render, no open card |
| `output/title_ui_preview.png` | 1920x784 | 1,488,817 px | background_area x301, palette x7 | `t_758934a8` (done) |
| `output/sfx_preview_3x.png` | 520x864 | 449,280 px | background_area x408, palette x215, screen_colours x1 | music lane, no open card |
| `output/bg_battle_preview.png` | 520x232 | 4,099 px | background_area x183 | no open card |
| `output/env_ship_preview.png` | 996x1092 | 2,258 px | background_area x131, grid x2 | no open card |

Scope gaps, reported and not scored as passes: 148 output file(s) named by this repository's data are not in the
sandbox tree, the same 148 as runs 24 and 25, and 11 of the 26 PNGs in `output/` were skipped by name. The audit's
own synergy line agrees with the palette job: `synergy: 10 pair(s), 0 gated failure(s), 2 advisory`.

## R25. Run 25, the first feed of 16 November, full pass

Newest first. The sections below keep the labels earlier runs gave them (`## 0.` run 24, `## 0a.` run 23 and so on),
so the lettering below does not shift again. This section is a full pass, not a delta, because no `autochecks` job ran
on 16 November before this card: `grep -i autochecks data/pine_ledger.csv` in `arananet/pine` ends at `po-autochecks-v24b-0`,
2026-11-15T16:32:27-0800.

Card `t_da9f5966`, jobs run 00:30 to 00:35 Pacific on 16 November 2026. HEAD on this disk was `c793a529` at 00:29
(`git rev-parse --short HEAD`) and `dbe708af` at 00:37; two commits landed in that window, `57e00729` at 00:35:51
(`t_6c8bc626`, README prose) and `dbe708af` at 00:37:09 (`t_1aaac90d`, a balancer body). Uncommitted paths read 1113
before the jobs and 1112 after (`git status --porcelain | wc -l`).

Rule served, `knowledge/ART-BIBLE.md` RULE 0 (Nayil, 2026-10-22): palette first, synergy between background and sprites.

Rulers, `sha256sum` on this disk at 00:29 and again at 00:37, against run 24's hashes:

| Ruler | sha256, 00:29 and 00:37 | Run 24 | Moved by |
| --- | --- | --- | --- |
| `knowledge/ART-BIBLE.md` | `3b73d28ec30fa8a2895206c35bedd2f653a65c37b07794835c93d6354d99030a` | `3b73d28ec30fa8a2...` | did not move |
| `data/scene_palettes.json` | `1ed0185b8ad4a4f58b30eee34a6fc4b9a1148b32a44612c939bb73208bdbd30a` | `1ed0185b8ad4a4f5...` | did not move |
| `tools/palette_synergy.py` | `bdcb0b6e5066004e41523010e347ac12cf635eaf5ce11d597cbc1b83acdb8722` | `bdcb0b6e5066004e...` | did not move |
| `tools/nes_audit_all.py` | `8e384e067150f5d817e5f4607e7a770ec6248286284e7edffcbc456836402c4f` | `8e384e067150f5d8...` | did not move |
| `data/nes_palette.json` | `2fba4fddd1bc74160ca58521fd6079e3d044f418358ad1de87a9841cc5003609` | `2fba4fddd1bc7416...` | did not move |

All five are byte identical to run 24, run 23 and run 22, and identical before and after the two jobs, so the two
commits that landed mid-run touched none of them.

### R25.1 What ran, the jobs, and one repair

```
python pine_offload.py --shards 1 --name autochecks-v25a2 --cmd 'cd projects/primordial-paradox && python tools/palette_synergy.py --gate --out output/ps_auto25.json'
python pine_offload.py --shards 1 --name autochecks-v25b  --cmd 'cd projects/primordial-paradox && python tools/nes_audit_all.py --no-write'
```

Both `--help` pages were re-read at 00:29 before the jobs. `palette_synergy.py` offers `--scene`, `--background`,
`--sprite`, `--at`, `--frame-w`, `--frame-h`, `--json`, `--gate`, `--out`, `--selftest`, `--quiet`, `--root`, and still
no `--all`; `nes_audit_all.py` offers `--only`, `--no-write`, `--quiet`, `--list`. The card's `--all` is therefore
carried out as `--gate --out`, the same substitution runs 21 to 24 made.

| Job | Result file | Window | Wall | Turns | Turn id | LLM cost |
| --- | --- | --- | --- | --- | --- | --- |
| `autochecks-v25a` | `offload-autochecks-v25a-0.json` | 00:30:23 | 0 s | 0 | none, status error | not recorded |
| `autochecks-v25a2` | `offload-autochecks-v25a2-0.json` | 00:31:49 to 00:33:24 | 65.8 s | 13 | `turn_ebfc2bfc14256fcd3126ee9514878ee6_1` | $0.0767 |
| `autochecks-v25b` | `offload-autochecks-v25b-0.json` | 00:33:35 to 00:35:48 | 107.2 s | 21 | `turn_742617027fd9d23ef7b545daa0d0699e_1` | $0.0850 |

The first attempt died in zero seconds, `status: error`, `PineConfigError: the pinesandbox SDK is not importable in
this process (ModuleNotFoundError)`. The remedy the error names was applied once: `python -m pip install
./vendor/pinesandbox-python-sdk-0.3.2/pinesandbox-0.3.2-py3-none-any.whl` into the interpreter running the offload,
which then reported `pinesandbox 0.3.2`. The job was re-run as `v25a2` and completed. No credential file was opened;
the SDK reads `PINE_SANDBOX_API_KEY` from the environment.

### R25.2 Palette, every entry, pass or fail (run 25)

Verdict line, `results_txt` of `v25a2`: `palette_synergy: 10 entry(ies), 0 gated failure(s), 2 advisory failure(s), 1
not measured; report output/ps_auto25.json`, exit 0. The per-rule split below is counted from
`output/palette_synergy.json` on this disk, 223,205 bytes, mtime 2026-11-16 00:36, sha256
`b2fbeb2ddb0a3373e2835020c363bbabe51dc67e0b6d29429b49520ea890b8bd`, pulled back from the sandbox run by the offload
and ignored by git (`.gitignore:28: output/*`). It has the same size as run 24's copy of that name, 223,205 bytes, and
the same ten entries with the same splits.

| Entry | Scene | Ground | State, run 25 | Findings | Failing rules (counted this run) | Owner card |
| --- | --- | --- | --- | --- | --- | --- |
| E0 | battle_corridor | `output/bg_battle_corridor_frame.png` | PASS | 0 | - | none needed |
| E1 | battle_corridor | `output/bg_battle_corridor_frame.png` against `output/sprites_v2_sheet.png` | NOT MEASURED by the tool's verdict, `by_product` true | 220 in the JSON | `sprite_tile` 206, `set_member` 14 | none, ruling `t_c93a983f` (done) says advisory, Q in R25.5 |
| E2 | battle_deck_night | `output/bg_battle_deck_night_frame.png` | PASS | 0 | - | none needed |
| E3 | ship | `game/sprites_src/env/ts_ship.png` | PASS | 0 | - | `t_4d5984b4` (done, verified 00:44) |
| E4 | ship | `output/nes_title_frame.png` | FAIL | 245 | `palette_count` 213, `set_member` 16, `white_blob` 8, `body_ground` 8 | none, Q in R25.5, open since run 12 |
| E5 | southampton | `output/southampton_sample_frame.png` | PASS | 0 | - | `t_dec4e92c` (done, verified 00:44) |
| E6 | title | `output/nes_title_frame.png` | FAIL | 135 | `palette_count` 116, `overlay_contrast` 10, `set_member` 9 | `t_758934a8` and `t_4f18c0ac` (both done, verified 00:44) |
| E7 | westminster | `output/westminster_sample_frame.png` | PASS | 0 | - | none needed |
| E8 | westminster | `output/westminster_sample_frame.png` | PASS | 0 | - | `t_b01c88ff` (done, verified 00:44) |
| E9 | winchester | `output/winchester_sample_frame.png` | PASS | 0 | - | none needed |

Nought of the ten is gated: `grep -c '"gate": true' data/scene_palettes.json` returns 0 at 00:37, so the palette half
gates nothing today, exactly as at runs 21 to 24. Both reds split identically to run 24, 213 + 16 + 8 + 8 = 245 and
116 + 10 + 9 = 135, so the failing rules of the two reds have not changed in four runs. The first failing sentence on
both is identical, quoted from `v25a2`'s `results_txt`: `background area 0,16 needs colours $0C $12, which no single
background palette carries, so the frame needs a fifth background palette`.

E1 stays the row to read carefully: the text line says `NOT MEASURED (by product, not in this tree:
output/sprites_v2_sheet.png)`, the summary counts it as 1 not measured, and the JSON for the same entry carries
`measured` true, `by_product` true and 220 findings, the same 220 as run 24 and 3 fewer than run 21's 223. Its bytes,
`output/sprites_v2_sheet.png`, are 102,640 bytes and sha256 `c8640c31407654a3...`, identical to run 24's reading; the
mtime moved to 00:37 because the audit's synergy call rewrote the sheet with the same content. Advisory either way.

### R25.3 NES, every file the audit measures (run 25)

Verdict line, `results_txt` of `v25b`: `nes_audit_all: PASS  170 file(s), 5 failing (sheet 5), 0 unmeasured`, exit 0.

| Class | Files | Pass | Fail | Gate | Note |
| --- | --- | --- | --- | --- | --- |
| frame | 9 | 9 | 0 | GATED | a finished 256x240 screen |
| asset | 155 | 155 | 0 | GATED | a shipped art source under `game/sprites_src` |
| sheet | 6 | 1 | 5 | advisory | a contact sheet built to be looked at |

Zero gated failures on either hand: all 9 frames and all 155 sprites and background sources pass. The five sheet
reds, from the run's own `results_txt`, with the owner each carried at run 21 and re-checked against `kanban.db` at
00:44:

| Path | Size | Pixels | Rules measured | Owner card |
| --- | --- | --- | --- | --- |
| `output/render2_demo_preview.png` | 1920x2026 | 3,889,920 px | background_area x186, grid x1, palette x538, screen_colours x1 | demo render, no open card |
| `output/title_ui_preview.png` | 1920x784 | 1,488,817 px | background_area x301, palette x7 | `t_758934a8` (done) |
| `output/sfx_preview_3x.png` | 520x864 | 449,280 px | background_area x408, palette x215, screen_colours x1 | music lane, no open card |
| `output/bg_battle_preview.png` | 520x232 | 4,099 px | background_area x183 | no open card |
| `output/env_ship_preview.png` | 996x1092 | 2,258 px | background_area x131, grid x2 | no open card |

The tool prints passing files only as class totals, so the per-file pass listing for those 164 files stays the run 21
listing in section 0c, and it is still exact for the ASSET and FRAME classes because the totals did not move: 155
assets and 9 frames at runs 21, 23, 24 and 25. Appendix A below enumerates all 206 candidate paths the tool's own
`--list` prints, with class and byte size, so the inventory behind those totals can be audited path by path.

Scope gaps, reported and not scored as passes: 148 output file(s) named by this repository's data are not in the
sandbox tree, the same 148 as run 24, and the run lists only the first six before eliding 142; and 11 of the 26 PNGs
in `output/` were skipped by name because they are neither a preview nor a `title_run_` capture.

Lab note, second sighting of this: `nes_audit_all.py --no-write` still wrote `output/palette_synergy.json` inside the
extracted repository in the sandbox. It dirtied nothing tracked (`.gitignore:28: output/*`) and the offload reported
all 3,421 archived files unchanged, but the flag does not yet mean "write nothing".

### R25.4 Trend versus run 24: one measured row moved, no verdict moved

Diffed line by line: `v24a-0.txt` against `v25a2-0.txt` and `v24b-0.txt` against `v25b-0.txt`, both pulled from the
result JSONs.

- Palette, 26 lines each: 23 identical, 3 changed, and all 3 are the report filename in the text (`ps_auto24.json` to
  `ps_auto25.json`) on the two elision lines and the verdict line. No entry, count or failing sentence moved.
- NES, 15 lines each: 14 identical. The one real move is `output/sfx_preview_3x.png`, which fell from 1560x2430 and
  3,790,800 px with `background_area x1766, grid x1, palette x547, screen_colours x1` to 520x864 and 449,280 px with
  `background_area x408, palette x215, screen_colours x1`. Findings fell 2,315 to 624 and the `grid` rule cleared.
  That is a by-product regenerated on this disk at 21:31 on 15 November (212,700 bytes, sha256
  `e55a03cb7e43c91389b8648ccb1d3fd02c23734b39edbeeb1f38cc29d7f7972b`), not a hand-drawn asset, and run 24 measured
  the sheet before the regeneration.
- Class totals, gated counts and the 148 absent names did not move.

So: 0 of 10 palette verdicts changed, 0 of 3 class verdicts changed, 1 of 5 red rows changed and it got smaller.

### R25.5 Owners, the question, and what this run did not do

Every named owner card was checked against `kanban.db` on this desk at 00:44 rather than carried forward:
`t_c93a983f`, `t_4d5984b4`, `t_dec4e92c`, `t_758934a8`, `t_4f18c0ac`, `t_b01c88ff` all read `done`. E0, E2, E7, E9
need none. Five of the seven red rows have no owner card: E4's 245, first flagged at run 12, and four of the five
sheet reds.

Q: for gamedev. First, the card text still asks for `tools/palette_synergy.py --all`, and `--help` at 00:29 shows no
such flag, so this run used `--gate --out` again; either the card should name `--gate` or gamedev should add an `--all`
alias. Second, `nes_audit_all.py --no-write` writes `output/palette_synergy.json` anyway; should the flag be honoured
or the doc line corrected? Third, open since run 12: E4, the ship-scene `nes_title_frame` with 245 advisory findings,
has no owner card, so it cannot go green by anyone's hand, and this is the fourteenth run to leave it unowned.

Not done, and not claimed: no second pass over the same files, per the card's stop rule; the gate's own
`output/ps_auto25.json` stayed in the sandbox and was not fetched, so the per-rule split comes from the report the
audit's synergy call left on this disk; the 148 absent output names were not measured; passing file names were not
re-enumerated by hand, Appendix A lists candidates not verdicts.

### Appendix A. Every candidate path the audit's `--list` prints, 206 rows

`python tools/nes_audit_all.py --list` on this disk at 00:41, one row per path, size read with `os.path.getsize`
against the same tree. All 206 paths exist on disk. The tool's measured scope is narrower than this list: its 170
files are all 155 asset rows here plus 15 of the output rows, and the class column is the tool's own label, not a
verdict.

| # | Path | Class | Kind | Bytes |
| --- | --- | --- | --- | --- |
| 1 | `game/sprites_src/bg/bg_battle_corridor.png` | asset | background | 1,547 |
| 2 | `game/sprites_src/bg/bg_battle_deck_night.png` | asset | background | 1,298 |
| 3 | `game/sprites_src/bg/bg_battle_hud.png` | asset | background | 192 |
| 4 | `game/sprites_src/bg/bg_battle_quay_dusk.png` | asset | background | 1,331 |
| 5 | `game/sprites_src/bg/bg_battle_quay_town.png` | asset | background | 3,732 |
| 6 | `game/sprites_src/bg/bg_battle_ship_deck.png` | asset | background | 2,940 |
| 7 | `game/sprites_src/bg/bg_battle_ship_office.png` | asset | background | 2,306 |
| 8 | `game/sprites_src/bg/bg_battle_wardroom.png` | asset | background | 1,675 |
| 9 | `game/sprites_src/chars/hadrian_battle.png` | asset | sprite | 1,254 |
| 10 | `game/sprites_src/chars/hadrian_god_battle.png` | asset | sprite | 973 |
| 11 | `game/sprites_src/chars/hadrian_ow.png` | asset | sprite | 441 |
| 12 | `game/sprites_src/chars/hadrian_ow_v2.png` | asset | sprite | 447 |
| 13 | `game/sprites_src/chars/konrad_battle.png` | asset | sprite | 1,118 |
| 14 | `game/sprites_src/chars/konrad_god_battle.png` | asset | sprite | 1,292 |
| 15 | `game/sprites_src/chars/konrad_ow.png` | asset | sprite | 522 |
| 16 | `game/sprites_src/chars/konrad_ow_v2.png` | asset | sprite | 522 |
| 17 | `game/sprites_src/chars/kronos_ow24.png` | asset | sprite | 247 |
| 18 | `game/sprites_src/chars/ouranos_ow24.png` | asset | sprite | 245 |
| 19 | `game/sprites_src/chars/percy_battle.png` | asset | sprite | 1,064 |
| 20 | `game/sprites_src/chars/percy_god_battle.png` | asset | sprite | 1,298 |
| 21 | `game/sprites_src/chars/percy_man_1_ow24.png` | asset | sprite | 242 |
| 22 | `game/sprites_src/chars/percy_man_2_ow24.png` | asset | sprite | 252 |
| 23 | `game/sprites_src/chars/percy_man_3_ow24.png` | asset | sprite | 245 |
| 24 | `game/sprites_src/chars/percy_ow.png` | asset | sprite | 447 |
| 25 | `game/sprites_src/chars/percy_ow24.png` | asset | sprite | 245 |
| 26 | `game/sprites_src/chars/percy_ow_v2.png` | asset | sprite | 607 |
| 27 | `game/sprites_src/chars/sailor_ow.png` | asset | sprite | 317 |
| 28 | `game/sprites_src/chars/sailor_ow_v2.png` | asset | sprite | 479 |
| 29 | `game/sprites_src/chars/spr_pp_portrait_guard.png` | asset | sprite | 475 |
| 30 | `game/sprites_src/chars/spr_pp_portrait_percy.png` | asset | sprite | 562 |
| 31 | `game/sprites_src/chars/spr_pp_portrait_prometheus.png` | asset | sprite | 482 |
| 32 | `game/sprites_src/chars/zander_battle.png` | asset | sprite | 1,159 |
| 33 | `game/sprites_src/chars/zander_god_battle.png` | asset | sprite | 1,430 |
| 34 | `game/sprites_src/chars/zander_ow.png` | asset | sprite | 451 |
| 35 | `game/sprites_src/chars/zander_ow_v2.png` | asset | sprite | 480 |
| 36 | `game/sprites_src/chars/zeus_ow_walk8.png` | asset | sprite | 692 |
| 37 | `game/sprites_src/enemies/bilge_slime.png` | asset | sprite | 533 |
| 38 | `game/sprites_src/enemies/deck_rat.png` | asset | sprite | 625 |
| 39 | `game/sprites_src/enemies/gull.png` | asset | sprite | 579 |
| 40 | `game/sprites_src/enemies/morgan_big.png` | asset | sprite | 1,517 |
| 41 | `game/sprites_src/enemies/navy_sailor.png` | asset | sprite | 544 |
| 42 | `game/sprites_src/enemies/navy_sailor_big.png` | asset | sprite | 1,694 |
| 43 | `game/sprites_src/enemies/percy_big.png` | asset | sprite | 1,746 |
| 44 | `game/sprites_src/enemies/petty_officer.png` | asset | sprite | 549 |
| 45 | `game/sprites_src/enemies/rogue_wave.png` | asset | sprite | 682 |
| 46 | `game/sprites_src/enemies/rope_knot.png` | asset | sprite | 689 |
| 47 | `game/sprites_src/env/ship_interior_tiles.png` | asset | background | 2,665 |
| 48 | `game/sprites_src/env/ts_exterior.png` | asset | background | 2,787 |
| 49 | `game/sprites_src/env/ts_ship.png` | asset | background | 2,058 |
| 50 | `game/sprites_src/env/halls/halls_tiles.png` | asset | background | 1,867 |
| 51 | `game/sprites_src/env/quay/quay_tiles.png` | asset | background | 1,385 |
| 52 | `game/sprites_src/env/quay/quay_v2_tiles.png` | asset | background | 3,708 |
| 53 | `game/sprites_src/env/quay_storm/quay_storm_tiles.png` | asset | background | 1,766 |
| 54 | `game/sprites_src/env/street/street_tiles.png` | asset | background | 1,608 |
| 55 | `game/sprites_src/icons/spr_pp_icon_cursor_16.png` | asset | sprite | 220 |
| 56 | `game/sprites_src/icons/spr_pp_icon_cursor_8.png` | asset | sprite | 160 |
| 57 | `game/sprites_src/icons/spr_pp_icon_items_16.png` | asset | sprite | 1,318 |
| 58 | `game/sprites_src/icons/spr_pp_icon_items_8.png` | asset | sprite | 665 |
| 59 | `game/sprites_src/icons/spr_pp_icon_status_16.png` | asset | sprite | 415 |
| 60 | `game/sprites_src/icons/spr_pp_icon_status_8.png` | asset | sprite | 244 |
| 61 | `game/sprites_src/title/spr_pp_dither.png` | asset | mask | 95 |
| 62 | `game/sprites_src/title/spr_pp_dither25.png` | asset | mask | 93 |
| 63 | `game/sprites_src/title/spr_pp_font8.png` | asset | sprite | 984 |
| 64 | `game/sprites_src/title/spr_pp_menu_cursor.png` | asset | sprite | 171 |
| 65 | `game/sprites_src/title/spr_pp_title_logo.png` | asset | sprite | 1,975 |
| 66 | `game/sprites_src/title/spr_pp_window.png` | asset | sprite | 154 |
| 67 | `game/sprites_src/title/spr_title_bubble.png` | asset | sprite | 208 |
| 68 | `game/sprites_src/title/spr_title_car.png` | asset | sprite | 563 |
| 69 | `game/sprites_src/title/spr_title_car_fade1.png` | asset | sprite | 471 |
| 70 | `game/sprites_src/title/spr_title_car_fade2.png` | asset | sprite | 471 |
| 71 | `game/sprites_src/title/spr_title_car_fade3.png` | asset | sprite | 318 |
| 72 | `game/sprites_src/title/spr_title_car_fade4.png` | asset | sprite | 318 |
| 73 | `game/sprites_src/title/spr_title_cloud.png` | asset | sprite | 282 |
| 74 | `game/sprites_src/title/spr_title_cloud_fade1.png` | asset | sprite | 321 |
| 75 | `game/sprites_src/title/spr_title_cloud_fade2.png` | asset | sprite | 278 |
| 76 | `game/sprites_src/title/spr_title_cloud_fade3.png` | asset | sprite | 193 |
| 77 | `game/sprites_src/title/spr_title_cloud_fade4.png` | asset | sprite | 193 |
| 78 | `game/sprites_src/title/spr_title_cone.png` | asset | sprite | 295 |
| 79 | `game/sprites_src/title/spr_title_cone_fade1.png` | asset | sprite | 258 |
| 80 | `game/sprites_src/title/spr_title_cone_fade2.png` | asset | sprite | 257 |
| 81 | `game/sprites_src/title/spr_title_cone_fade3.png` | asset | sprite | 251 |
| 82 | `game/sprites_src/title/spr_title_cone_fade4.png` | asset | sprite | 251 |
| 83 | `game/sprites_src/title/spr_title_cone_flash.png` | asset | sprite | 343 |
| 84 | `game/sprites_src/title/spr_title_exhaust.png` | asset | sprite | 245 |
| 85 | `game/sprites_src/title/spr_title_exhaust_fade1.png` | asset | sprite | 267 |
| 86 | `game/sprites_src/title/spr_title_exhaust_fade2.png` | asset | sprite | 214 |
| 87 | `game/sprites_src/title/spr_title_exhaust_fade3.png` | asset | sprite | 183 |
| 88 | `game/sprites_src/title/spr_title_exhaust_fade4.png` | asset | sprite | 183 |
| 89 | `game/sprites_src/title/spr_title_konrad.png` | asset | sprite | 380 |
| 90 | `game/sprites_src/title/spr_title_sign.png` | asset | sprite | 848 |
| 91 | `game/sprites_src/title/spr_title_sign_fade1.png` | asset | sprite | 839 |
| 92 | `game/sprites_src/title/spr_title_sign_fade2.png` | asset | sprite | 838 |
| 93 | `game/sprites_src/title/spr_title_sign_fade3.png` | asset | sprite | 171 |
| 94 | `game/sprites_src/title/spr_title_sign_fade4.png` | asset | sprite | 171 |
| 95 | `game/sprites_src/title/spr_title_sign_flash.png` | asset | sprite | 849 |
| 96 | `game/sprites_src/title/spr_title_star.png` | asset | sprite | 130 |
| 97 | `game/sprites_src/title/spr_title_wheel.png` | asset | sprite | 241 |
| 98 | `game/sprites_src/title/spr_title_zander.png` | asset | sprite | 361 |
| 99 | `game/sprites_src/title/title_BG_bigben.png` | asset | background | 1,699 |
| 100 | `game/sprites_src/title/title_BG_bigben_flash.png` | asset | background | 1,618 |
| 101 | `game/sprites_src/title/title_L1_sky.png` | asset | background | 3,392 |
| 102 | `game/sprites_src/title/title_L1_sky_fade1.png` | asset | background | 2,748 |
| 103 | `game/sprites_src/title/title_L1_sky_fade2.png` | asset | background | 838 |
| 104 | `game/sprites_src/title/title_L1_sky_fade3.png` | asset | background | 838 |
| 105 | `game/sprites_src/title/title_L1_sky_fade4.png` | asset | background | 838 |
| 106 | `game/sprites_src/title/title_L1_sky_flash.png` | asset | background | 3,378 |
| 107 | `game/sprites_src/title/title_L2_clouds.png` | asset | background | 673 |
| 108 | `game/sprites_src/title/title_L2_clouds_fade1.png` | asset | background | 673 |
| 109 | `game/sprites_src/title/title_L2_clouds_fade2.png` | asset | background | 581 |
| 110 | `game/sprites_src/title/title_L2_clouds_fade3.png` | asset | background | 581 |
| 111 | `game/sprites_src/title/title_L2_clouds_fade4.png` | asset | background | 581 |
| 112 | `game/sprites_src/title/title_L2_clouds_flash.png` | asset | background | 659 |
| 113 | `game/sprites_src/title/title_L3_downs.png` | asset | background | 881 |
| 114 | `game/sprites_src/title/title_L3_downs_fade1.png` | asset | background | 726 |
| 115 | `game/sprites_src/title/title_L3_downs_fade2.png` | asset | background | 449 |
| 116 | `game/sprites_src/title/title_L3_downs_fade3.png` | asset | background | 372 |
| 117 | `game/sprites_src/title/title_L3_downs_fade4.png` | asset | background | 372 |
| 118 | `game/sprites_src/title/title_L3_downs_flash.png` | asset | background | 821 |
| 119 | `game/sprites_src/title/title_L4_fields.png` | asset | background | 1,631 |
| 120 | `game/sprites_src/title/title_L4_fields_fade1.png` | asset | background | 318 |
| 121 | `game/sprites_src/title/title_L4_fields_fade2.png` | asset | background | 318 |
| 122 | `game/sprites_src/title/title_L4_fields_fade3.png` | asset | background | 318 |
| 123 | `game/sprites_src/title/title_L4_fields_fade4.png` | asset | background | 318 |
| 124 | `game/sprites_src/title/title_L4_fields_flash.png` | asset | background | 1,658 |
| 125 | `game/sprites_src/title/title_L5_verge.png` | asset | background | 1,057 |
| 126 | `game/sprites_src/title/title_L5_verge_fade1.png` | asset | background | 620 |
| 127 | `game/sprites_src/title/title_L5_verge_fade2.png` | asset | background | 620 |
| 128 | `game/sprites_src/title/title_L5_verge_fade3.png` | asset | background | 620 |
| 129 | `game/sprites_src/title/title_L5_verge_fade4.png` | asset | background | 620 |
| 130 | `game/sprites_src/title/title_L5_verge_flash.png` | asset | background | 1,054 |
| 131 | `game/sprites_src/title/title_L6_road.png` | asset | background | 1,064 |
| 132 | `game/sprites_src/title/title_L6_road_fade1.png` | asset | background | 333 |
| 133 | `game/sprites_src/title/title_L6_road_fade2.png` | asset | background | 333 |
| 134 | `game/sprites_src/title/title_L6_road_fade3.png` | asset | background | 284 |
| 135 | `game/sprites_src/title/title_L6_road_fade4.png` | asset | background | 284 |
| 136 | `game/sprites_src/title/title_L6_road_flash.png` | asset | background | 1,034 |
| 137 | `game/sprites_src/title/title_L7_fg.png` | asset | background | 711 |
| 138 | `game/sprites_src/title/title_L7_fg_fade1.png` | asset | background | 643 |
| 139 | `game/sprites_src/title/title_L7_fg_fade2.png` | asset | background | 643 |
| 140 | `game/sprites_src/title/title_L7_fg_fade3.png` | asset | background | 643 |
| 141 | `game/sprites_src/title/title_L7_fg_fade4.png` | asset | background | 643 |
| 142 | `game/sprites_src/title/title_L7_fg_flash.png` | asset | background | 722 |
| 143 | `game/sprites_src/ui/spr_pp_ui_cursor.png` | asset | sprite | 117 |
| 144 | `game/sprites_src/ui/spr_pp_ui_enemy.png` | asset | sprite | 142 |
| 145 | `game/sprites_src/ui/spr_pp_ui_party.png` | asset | sprite | 132 |
| 146 | `game/sprites_src/ui/spr_pp_ui_tab.png` | asset | sprite | 142 |
| 147 | `game/sprites_src/ui/spr_pp_ui_window.png` | asset | sprite | 142 |
| 148 | `game/sprites_src/ui/screens/ui_battle.png` | asset | background | 2,861 |
| 149 | `game/sprites_src/ui/screens/ui_dialogue.png` | asset | background | 1,671 |
| 150 | `game/sprites_src/ui/screens/ui_menu.png` | asset | background | 2,729 |
| 151 | `game/sprites_src/weapons/spr_pp_adamantine_scythe.png` | asset | sprite | 570 |
| 152 | `game/sprites_src/weapons/spr_pp_bident.png` | asset | sprite | 566 |
| 153 | `game/sprites_src/weapons/spr_pp_knife.png` | asset | sprite | 311 |
| 154 | `game/sprites_src/weapons/spr_pp_master_bolt.png` | asset | sprite | 545 |
| 155 | `game/sprites_src/weapons/spr_pp_trident.png` | asset | sprite | 584 |
| 156 | `output/art_plates_r17_deck_night_plate_preview.png` | frame | frame | 2,020 |
| 157 | `output/art_plates_r17_quay_dusk_plate_preview.png` | frame | frame | 2,455 |
| 158 | `output/art_plates_r17_ship_corridor_preview.png` | frame | frame | 2,857 |
| 159 | `output/art_plates_r17_ship_wardroom_preview.png` | frame | frame | 2,427 |
| 160 | `output/art_plates_r17_title_attract_preview.png` | frame | frame | 3,634 |
| 161 | `output/bg_battle_corridor_field_preview.png` | frame | frame | 1,297 |
| 162 | `output/bg_battle_deck_night_field_preview.png` | frame | frame | 1,091 |
| 163 | `output/bg_battle_preview.png` | sheet | background | 13,781 |
| 164 | `output/bg_battle_quay_dusk_field_preview.png` | frame | frame | 1,284 |
| 165 | `output/bg_battle_wardroom_field_preview.png` | frame | frame | 1,448 |
| 166 | `output/chars_preview_3x.png` | sheet | background | 29,934 |
| 167 | `output/drive_corridor_preview.png` | frame | frame | 2,732 |
| 168 | `output/drive_gantry_preview.png` | frame | frame | 2,708 |
| 169 | `output/enemies_preview.png` | sheet | background | 10,506 |
| 170 | `output/enemies_preview_3x.png` | sheet | background | 8,837 |
| 171 | `output/env_ship_preview.png` | sheet | background | 18,085 |
| 172 | `output/gate_textbox_preview.png` | frame | frame | 1,564 |
| 173 | `output/icons_preview.png` | sheet | background | 47,369 |
| 174 | `output/music_style_bible_preview.png` | sheet | background | 746,716 |
| 175 | `output/nes_palette_preview.png` | sheet | background | 9,686 |
| 176 | `output/nes_ui_preview.png` | sheet | background | 7,768 |
| 177 | `output/percy_theme_preview_3x.png` | sheet | background | 135,781 |
| 178 | `output/quay_block_preview.png` | frame | frame | 3,183 |
| 179 | `output/quay_office_preview.png` | frame | frame | 2,745 |
| 180 | `output/quay_storm_block_preview.png` | frame | frame | 3,993 |
| 181 | `output/quay_tile_frame_preview.png` | frame | frame | 3,367 |
| 182 | `output/render2_demo_preview.png` | sheet | background | 53,476 |
| 183 | `output/sfx_preview_3x.png` | sheet | background | 212,700 |
| 184 | `output/ship_deck_preview.png` | frame | frame | 3,559 |
| 185 | `output/southampton_sample_preview_2x.png` | sheet | background | 32,267 |
| 186 | `output/title_car_preview.png` | sheet | background | 8,423 |
| 187 | `output/title_preview_3x.png` | sheet | background | 19,778 |
| 188 | `output/title_run_1.png` | capture | frame | 80,512 |
| 189 | `output/title_run_1_marks_overlay.png` | capture | frame | 12,719 |
| 190 | `output/title_run_1_nes.png` | capture | frame | 5,553 |
| 191 | `output/title_run_1_nes_3x.png` | capture | frame | 8,896 |
| 192 | `output/title_run_1_nes_3x_preview.png` | capture | frame | 9,158 |
| 193 | `output/title_run_1_nes_diff.png` | capture | frame | 28,435 |
| 194 | `output/title_run_2.png` | capture | frame | 77,208 |
| 195 | `output/title_run_reference_3x.png` | capture | frame | 12,119 |
| 196 | `output/title_theme_v2_preview_3x.png` | sheet | background | 51,958 |
| 197 | `output/title_ui_preview.png` | sheet | background | 19,345 |
| 198 | `output/ts2_art_a_preview.png` | sheet | background | 4,839 |
| 199 | `output/ts2_bigben_preview.png` | frame | frame | 6,717 |
| 200 | `output/ts2_world_preview.png` | frame | frame | 8,843 |
| 201 | `output/ts_exterior_preview_3x.png` | sheet | background | 4,775 |
| 202 | `output/ui_battle_preview.png` | frame | frame | 6,419 |
| 203 | `output/ui_dialogue_preview.png` | frame | frame | 4,914 |
| 204 | `output/ui_menu_preview.png` | frame | frame | 6,524 |
| 205 | `output/westminster_sample_preview_2x.png` | sheet | background | 33,149 |
| 206 | `output/winchester_sample_preview_2x.png` | sheet | background | 35,540 |


## 0. Run 24, the second feed of 15 November, delta only

Card `t_38247291`, jobs run 16:29 to 16:34 Pacific on 15 November 2026, on this disk's HEAD `7540e885` (run 23 sat on
`1eebb06d`, one commit back: `t_2c64890e`, the idle-gate change). Uncommitted paths read 1109 before the jobs
(`git status --porcelain | wc -l`, 16:28) and 1118 after them at 16:36. Run 23, 16:14 to 16:18 the same afternoon, was
the first feed of the day, so the card's twice-a-day clause applies: this section prints only the rows that changed
against run 23, and section 0a keeps run 23's full pass. Source for every row below: the two result JSONs
`arananet/pine/data/results/offload-autochecks-v24a-0.json` and `offload-autochecks-v24b-0.json`, diffed line by line
against `offload-autochecks-v23a-0.json` and `offload-autochecks-v23b-0.json`.

Rule served, `knowledge/ART-BIBLE.md` line 283, verbatim: "RULE 0 (Nayil, 2026-10-22): palette first, synergy between
background and sprites".

Rulers, `sha256sum` at 16:28, against run 23's hashes:

| Ruler | Run 23 | Run 24 | Moved by |
| --- | --- | --- | --- |
| `knowledge/ART-BIBLE.md` | `3b73d28ec30fa8a2...` | `3b73d28ec30fa8a2...` | did not move |
| `data/scene_palettes.json` | `1ed0185b8ad4a4f5...` | `1ed0185b8ad4a4f5...` | did not move |
| `tools/palette_synergy.py` | `bdcb0b6e5066004e...` | `bdcb0b6e5066004e...` | did not move |
| `tools/nes_audit_all.py` | `8e384e067150f5d8...` | `8e384e067150f5d8...` | did not move |
| `data/nes_palette.json` | `2fba4fddd1bc7416...` | `2fba4fddd1bc7416...` | did not move |

All five are byte identical to run 23 and to run 22. HEAD moved `1eebb06d` to `7540e885` between the two feeds and 9
more paths went uncommitted, so one commit landed in that window and it touched none of the five files this list
measures. The nine extra `git status` names sit in the other lanes' work in the same window (`assets/audio`,
`build/*.log`, `cache/`, `.pytest_cache/`, `game/PrimordialParadox.yyp`), not in this card's output.

### 0.1 What ran, the jobs, and the cost

```
python pine_offload.py --shards 1 --name autochecks-v24a --cmd 'cd projects/primordial-paradox && python tools/palette_synergy.py --gate --out output/ps_auto24.json'
python pine_offload.py --shards 1 --name autochecks-v24b --cmd 'cd projects/primordial-paradox && python tools/nes_audit_all.py --no-write'
```

Both `--help` pages were re-read on this desk at 16:28 before the jobs. `palette_synergy.py` offers `--scene`,
`--background`, `--sprite`, `--at`, `--frame-w`, `--frame-h`, `--json`, `--gate`, `--out`, `--selftest`, `--quiet`,
`--root` and still no `--all`; `nes_audit_all.py` offers `--only`, `--no-write`, `--quiet`, `--list`. The card's
literal `--all` is not a flag for the fourth run running, so `--gate` stands in for it. Interpreter
`C:/Users/naran/AppData/Local/Python/bin/python.exe`, the one that carries `pinesandbox 0.3.2`.

| Job | Started | Finished | Wall, turns | Upload attempts | Turn | Evidence |
| --- | --- | --- | --- | --- | --- | --- |
| `autochecks-v24a-0`, palette sweep, 10 entries | 16:29:10 | 16:31:59 | 55.9 s, 11 turns | 3, two `TimeoutError` on `PUT /v1/sessions/main/files` at 16:29:46 and 16:30:19, carried by attempt 3 | `turn_80bb64600cf96752cbb333d7aca99719_1` | `palette_synergy: 10 entry(ies), 0 gated failure(s), 2 advisory failure(s), 1 not measured; report output/ps_auto24.json`; `EXIT=0` |
| `autochecks-v24b-0`, every art file, audit | 16:32:10 | 16:34:12 | 91.8 s, 18 turns | 1 | `turn_3257554c02f92155e5fd9a457f552fee_1` | `nes_audit_all: PASS  170 file(s), 5 failing (sheet 5), 0 unmeasured`; `EXIT=0` |

Metered cost as the result JSONs record it: `llm_usd` 0.07319124 and 0.108342, `est_computer_usd` 0.0028 and 0.0046,
so this feed cost 0.1889 USD against run 23's 0.1998. Both jobs completed on their own; the first job's two upload
timeouts are the only retries of the feed and neither cost the result.

### 0.2 The delta versus run 23: three lines moved, no verdict moved

- Palette hand: 10 entries, 0 measured rows changed. Both `results_txt` blobs are 26 lines and exactly 3 differ, all
  three the report filename, `output/ps_auto23.json` replaced by `output/ps_auto24.json`. The heads are still
  `FAIL, 245 fail(s)` at `nes_title_frame.png` under scene `ship` and `FAIL, 135 fail(s)` at the same file under
  scene `title`, the truncation lines still read `... 239 more` and `... 129 more`, and all six PASS rows are
  byte identical. `results_txt` sha256 v23a `15d31770c6ea46db49a98bd553865b23b2479081432a1c541dbfe29921386235` to
  v24a `52c59099adc64acf1db5182e38841823ce21e6e97d82661d24785b5217bf0e8a`.
- NES hand: 170 files, 0 file verdicts changed. Both blobs are 15 lines and one line differs: the absent-name count
  `147 output file(s) ... 141 more` became `148 output file(s) ... 142 more`. The verdict line is byte identical,
  the five sheet reds keep their five finding counts, and the class totals are unchanged.
  sha256 v23b `8e21c998da1adafd5ab63a2e277680bdbc68b702ceab44d57d4a1de4a95a352f` to v24b
  `ca27ab3634ec8ade40aad301618764158ad32a8bdeaecaa8ee2123dfcc4563f4`.
- The one number that moved in substance is E1's by-product sheet, 220 findings this run against run 21's 223, and
  it is printed for the first time because this run can read the report (section 0.3).

Zero changed verdicts is the expected answer and not a stuck one: five rulers unmoved, one commit that touched none of
them, and 170 of 170 NES files still pass on both gated classes. Nothing that ships is red on either hand, so this
run raises no fix card and closes no card.

### 0.3 Palette, every entry, pass or fail (run 24)

The split is read on this disk rather than carried forward this time: `output/palette_synergy.json` exists here at
16:34:05, 223,205 bytes, written by job v24b's own synergy call, and `.gitignore:28: output/*` covers it
(`git check-ignore -v output/palette_synergy.json`), so the write dirtied no tracked content. Every figure in the
findings column is counted from that file's 10 `results` entries.

| Entry | Scene | Ground | State, run 24 | Findings | Failing rules (counted this run) | Owner card |
| --- | --- | --- | --- | --- | --- | --- |
| E0 | battle_corridor | `output/bg_battle_corridor_frame.png` | PASS | 0 | - | none needed |
| E1 | battle_corridor | `output/bg_battle_corridor_frame.png` against `output/sprites_v2_sheet.png` | NOT MEASURED by the tool's verdict, `by_product` true | 220 in the JSON | `sprite_tile` 206, `set_member` 14 | none, ruling `t_c93a983f` says advisory, Q in section 0.5 |
| E2 | battle_deck_night | `output/bg_battle_deck_night_frame.png` | PASS | 0 | - | none needed |
| E3 | ship | `game/sprites_src/env/ts_ship.png` | PASS | 0 | - | `t_4d5984b4` (done, 0 on both hands) |
| E4 | ship | `output/nes_title_frame.png` | FAIL | 245 | `palette_count` 213, `set_member` 16, `white_blob` 8, `body_ground` 8 | none, Q in section 0.5, open since run 12 |
| E5 | southampton | `output/southampton_sample_frame.png` | PASS | 0 | - | `t_dec4e92c` (done) |
| E6 | title | `output/nes_title_frame.png` | FAIL | 135 | `palette_count` 116, `overlay_contrast` 10, `set_member` 9 | `t_758934a8` and `t_4f18c0ac` (both done) |
| E7 | westminster | `output/westminster_sample_frame.png` | PASS | 0 | - | none needed |
| E8 | westminster | `output/westminster_sample_frame.png` | PASS | 0 | - | `t_b01c88ff` (done) |
| E9 | winchester | `output/winchester_sample_frame.png` | PASS | 0 | - | none needed |

Both reds remain advisory, not gated: `grep -c '"gate": true'` over `data/scene_palettes.json` returns 0 at 16:36, so
the palette half gates nothing today. Both splits are identical to run 21's carried figures, 213 + 16 + 8 + 8 = 245
and 116 + 10 + 9 = 135, so the failing rules of the two reds have not changed in three runs. The first failing
sentence on both is unchanged too: "background area 0,16 needs colours $0C $12, which no single background palette
carries, so the frame needs a fifth background palette".

E1 is the row to read carefully: the tool's text line says `NOT MEASURED (by product, not in this tree:
output/sprites_v2_sheet.png)` and the summary counts it as 1 not measured, yet the JSON for the same entry carries
`measured` true, `by_product` true and 220 findings. Run 21 read 223 on that sheet, `set_member` 14 and
`sprite_tile` 209. The bytes here are `output/sprites_v2_sheet.png`, 102,640 bytes, mtime 16:23 today, sha256
`c8640c31407654a3...`, written by run 23's own audit, so the 3-finding drift sits on a sheet the audit regenerates,
not on a hand-drawn asset. It stays advisory and outside the gate either way.

### 0.4 NES classes, every file (run 24)

| Class | Files | Pass | Fail | Gate | Note |
| --- | --- | --- | --- | --- | --- |
| frame | 9 | 9 | 0 | GATED | a finished 256x240 screen |
| asset | 155 | 155 | 0 | GATED | a shipped art source under `game/sprites_src` |
| sheet | 6 | 1 | 5 | advisory | a contact sheet built to be looked at |

Verdict `PASS  170 file(s), 5 failing (sheet 5), 0 unmeasured`, exit 0, so zero gated failures on either hand. The
five sheet reds, from the run's own `results_txt`, are `output/render2_demo_preview.png` (`background_area x186,
grid x1, palette x538, screen_colours x1`), `output/sfx_preview_3x.png` (`background_area x1766, grid x1, palette
x547, screen_colours x1`), `output/title_ui_preview.png` (`background_area x301, palette x7`),
`output/bg_battle_preview.png` (`background_area x183`), `output/env_ship_preview.png` (`background_area x131, grid
x2`). One of the six sheets passes.

Every sprite and background source and every finished frame this audit can see is a pass: 155 of 155 assets and 9 of
9 frames, all gated. The tool prints passing files only as class totals, so the per-file pass listing for those 164
files is the run 21 listing in section 0c, and it is still exact because no file entered, left, or changed class this
run.

Scope gap, reported and not scored as a pass: 148 output file(s) named by this repository's data are not in the
sandbox tree, up from 147 at run 23, so one more referenced output name is missing from the archive. The run lists the
first six (`output/_eye_r10_sheet_a.png` to `output/_eye_r11_sheet_a.png`) and elides the other 142.

### 0.5 Owners, the question, and what this run did not do

Owners unchanged: E0, E2, E7, E9 need none; E3, E5, E6, E8 belong to cards that are done; E1 has the advisory ruling
`t_c93a983f`; E4's 245 has no owner and has been open since run 12.

Q: for gamedev. The card text still asks for `tools/palette_synergy.py --all`, and `--help` at 16:28 shows no such
flag, so this run used `--gate --out output/ps_auto24.json` again. Either the card text should name `--gate`, or
gamedev should add an `--all` alias; this desk keeps running `--gate` until gamedev rules. Second question, open since
run 12: E4, the ship-scene `nes_title_frame` with 245 advisory findings, has no owner card, so it cannot go green by
anyone's hand.

Not done, and not claimed: no second pass over the same files, per the card's stop rule; the gate's own
`output/ps_auto24.json` stayed in the sandbox and was not fetched, so the per-rule split here comes from the audit's
report `output/palette_synergy.json` instead; the 148 absent output names were not measured; the frame pass listing
was not re-enumerated because the tool does not print passing file names.

## 0a. Run 23, the first feed of 15 November, full pass

Card `t_fc86a503`, measured 16:14 to 16:18 Pacific on 15 November 2026, on this disk's HEAD `1eebb06d` with 1106
uncommitted paths (`git status --porcelain | wc -l`, 1106 at 16:19, after both jobs). This is the first feed of the
day: the card's last green run was run 22 at 08:24 on 14 November and the 23 attempts between that and this one all
died rate limited with no result, so there is no earlier run 23 JSON to diff against and this section prints the full
pass. Every figure below is read from the two result JSONs `arananet/pine/data/results/offload-autochecks-v23a-0.json`
and `offload-autochecks-v23b-0.json`; the delta in section 0.5 is a line diff of those against run 22's
`offload-autochecks-v22a-0.json` and `offload-autochecks-v22b-0.json`.

Rulers, `sha256sum` at 16:19, against run 22's hashes:

| Ruler | Run 22 | Run 23 | Moved by |
| --- | --- | --- | --- |
| `knowledge/ART-BIBLE.md` | `3b73d28ec30fa8a2...` | `3b73d28ec30fa8a2...` | did not move |
| `data/scene_palettes.json` | `1ed0185b8ad4a4f5...` | `1ed0185b8ad4a4f5...` | did not move |
| `tools/palette_synergy.py` | `bdcb0b6e5066004e...` | `bdcb0b6e5066004e...` | did not move |
| `tools/nes_audit_all.py` | `8e384e067150f5d8...` | `8e384e067150f5d8...` | did not move |
| `data/nes_palette.json` | `2fba4fddd1bc7416...` | `2fba4fddd1bc7416...` | did not move |

All five are byte identical to run 22 while HEAD moved `0030dd7d` to `1eebb06d` and the uncommitted set grew from
1053 to 1106 paths, so whatever landed in that commit touched none of the five files this list measures. The rule this
list serves is `knowledge/ART-BIBLE.md` RULE 0, quoted from line 283 of that file: "palette first, synergy between
background and sprites".

### 0.1 What ran, and the jobs

```
python pine_offload.py --shards 1 --name autochecks-v23a --cmd 'cd projects/primordial-paradox && python tools/palette_synergy.py --gate --out output/ps_auto23.json'
python pine_offload.py --shards 1 --name autochecks-v23b --cmd 'cd projects/primordial-paradox && python tools/nes_audit_all.py --no-write'
```

Both `--help` pages were re-read on this desk at 16:14 before the jobs: `palette_synergy.py` offers `--scene`,
`--background`, `--sprite`, `--json`, `--gate`, `--out`, `--selftest`, `--root` and no `--all`; `nes_audit_all.py`
offers `--only`, `--no-write`, `--quiet`, `--list`. The card's literal `--all` is still not a flag, so `--gate` stands
in for it, now the third run running to record that. Interpreter
`C:/Users/naran/AppData/Local/Python/bin/python.exe`, the one that carries `pinesandbox 0.3.2`.

| Job | Started | Finished | Wall | Upload attempts | Turn | Evidence |
| --- | --- | --- | --- | --- | --- | --- |
| `autochecks-v23a-0`, palette sweep, 10 entries | 16:14:37 | 16:16:13 | 63.9 s, 12 turns | 1 | `turn_e1f7c8ff4cd2e0564f67ff44fd5b665e_1` | `palette_synergy: 10 entry(ies), 0 gated failure(s), 2 advisory failure(s), 1 not measured; report output/ps_auto23.json`; `EXIT=0` |
| `autochecks-v23b-0`, every art file, audit | 16:16:25 | 16:18:37 | 104.6 s, 21 turns | 1 | `turn_08d16c86e950878cf66f61d863f4fdd1_1` | `nes_audit_all: PASS  170 file(s), 5 failing (sheet 5), 0 unmeasured`; `EXIT=0` |

Metered cost as the result JSONs record it: `llm_usd` 0.07791666 and 0.12190128, `est_computer_usd` 0.0032 and
0.0052, so this feed cost 0.1998 USD against run 22's 0.1737. Neither job reported an upload retry.

### 0.2 Palette, every entry, pass or fail (run 23)

| Entry | Scene | Ground | State, run 23 | Problems | Failing rules | Owner card |
| --- | --- | --- | --- | --- | --- | --- |
| E0 | battle_corridor | `output/bg_battle_corridor_frame.png` | PASS | 0 | - | none needed |
| E1 | battle_corridor | `output/sprites_v2_sheet.png` | NOT MEASURED (by product, not in this tree) | - | - | none, ruling `t_c93a983f` says advisory, Q in section 6 |
| E2 | battle_deck_night | `output/bg_battle_deck_night_frame.png` | PASS | 0 | - | none needed |
| E3 | ship | `game/sprites_src/env/ts_ship.png` | PASS | 0 | - | `t_4d5984b4` (done, 0 on both hands) |
| E4 | ship | `output/nes_title_frame.png` | FAIL | 245 | `palette_count`, `set_member`, `white_blob`, `body_ground` (split last measured run 21: 213 + 16 + 8 + 8) | none, Q in section 6, open since run 12 |
| E5 | southampton | `output/southampton_sample_frame.png` | PASS | 0 | - | `t_dec4e92c` (done) |
| E6 | title | `output/nes_title_frame.png` | FAIL | 135 | `palette_count`, `overlay_contrast`, `set_member` (split last measured run 21: 116 + 10 + 9) | `t_758934a8` and `t_4f18c0ac` (both done) |
| E7 | westminster | `output/westminster_sample_frame.png` | PASS | 0 | - | none needed |
| E8 | westminster | `output/westminster_sample_frame.png` | PASS | 0 | - | `t_b01c88ff` (done) |
| E9 | winchester | `output/winchester_sample_frame.png` | PASS | 0 | - | none needed |

Both reds are advisory, not gated: `grep -c '"gate": true'` over `data/scene_palettes.json` returns 0 at 16:19, so the
palette half gates nothing today. Run 23 prints only the `palette_count` head of each red and defers the rest to
`output/ps_auto23.json` (`... 239 more`, `... 129 more`), so the per-rule split above is carried from run 21, where
the four E4 counts add to 245 and the three E6 counts add to 135 exactly. The first failing sentence on both reds is
unchanged from run 21 and 22: "background area 0,16 needs colours $0C $12, which no single background palette carries,
so the frame needs a fifth background palette".

### 0.3 NES classes, every file (run 23)

| Class | Files | Pass | Fail | Gate | Note |
| --- | --- | --- | --- | --- | --- |
| frame | 9 | 9 | 0 | GATED | a finished 256x240 screen |
| asset | 155 | 155 | 0 | GATED | a shipped art source under `game/sprites_src` |
| sheet | 6 | 1 | 5 | advisory | a contact sheet built to be looked at |

Verdict `PASS  170 file(s), 5 failing (sheet 5), 0 unmeasured`, exit 0, so zero gated failures on either hand. The
five sheet reds, copied from the run's own `results_txt`, are `output/render2_demo_preview.png` (`background_area
x186, grid x1, palette x538, screen_colours x1`), `output/sfx_preview_3x.png` (`background_area x1766, grid x1,
palette x547, screen_colours x1`), `output/title_ui_preview.png` (`background_area x301, palette x7`),
`output/bg_battle_preview.png` (`background_area x183`), `output/env_ship_preview.png` (`background_area x131, grid
x2`). One of the six sheets, 1 of 6, passes.

Every sprite and background source and every finished frame that this audit can see is a pass: 155 of 155 assets and
9 of 9 frames, all gated. The tool prints passing files only as these class totals, so the per-file pass list for
those 164 files is the run 21 listing in section 0c, and it is still exact, because the NES `results_txt` moved by a
single line this run (section 0.5) and that line is the count of absent names, not a file verdict.

Scope gap, reported and not scored as a pass: 147 output file(s) named by this repository's data are not in the
sandbox tree, up from 146 at run 22, so one more referenced output name is missing from the archive. The run lists
the first six (`output/_eye_r10_sheet_a.png` to `output/_eye_r11_sheet_a.png`) and elides the other 141.

### 0.4 Trend versus run 22: zero measured rows changed

- Palette hand: 10 entries, 0 rows changed. Both `results_txt` blobs are 27 lines; exactly 3 lines differ and all
  three are the report filename, `output/ps_auto22.json` replaced by `output/ps_auto23.json`. The count lines, the
  245 and the 135, and every PASS row are identical.
- NES hand: 170 files, 0 rows changed. Both `results_txt` blobs are 16 lines and one line differs: the absent-name
  count `146 ... 140 more` became `147 ... 141 more`. No file entered, left, or changed class, and the five sheet
  reds carry the same five finding counts.
- Identifiers for the next run, `sha256` of the raw `results_txt` strings: v23a `15d31770c6ea46db49a98bd553865b23b2479081432a1c541dbfe29921386235`,
  v23b `8e21c998da1adafd5ab63a2e277680bdbc68b702ceab44d57d4a1de4a95a352f`. Run 22's note recorded a normalised
  hash, so the comparison here is the line diff, not a hash comparison.

Zero is the expected answer and not a stuck one, because the five rulers did not move across a HEAD change and 53 more
uncommitted paths. Nothing that ships is red on either hand, so this run raises no fix card.

### 0.5 Lab note: a synergy report written inside a run that asks for no write

The v23b summary says the unintended synergy-report write was redirected to preserve the repository, the same note
run 22 recorded in section 0b. Checked on this desk at 16:19: `output/ps_auto23.json` does not exist here, and
`git status --porcelain` reads 1106 lines, the same 1106 counted after both jobs, so the sandbox write did not reach
this tree and the repository was not dirtied by the run.

### 0.6 Owners, the one question, and what this run did not do

Owners: E0, E2, E7, E9 need none; E3, E5, E6, E8 belong to cards that are done; E1 has an advisory ruling; E4's red
has no owner and has been open since run 12.

Q: for gamedev. The card text still asks for `tools/palette_synergy.py --all`, and `--help` at 16:14 shows no such
flag, so this run used `--gate --out output/ps_auto23.json` again. Either the card text should name `--gate`, or
gamedev should add an `--all` alias; this desk will keep running `--gate` until gamedev rules. Second question, open
since run 12: E4, the ship-scene `nes_title_frame` with 245 advisory findings, has no owner card, so it cannot go
green by anyone's hand.

Not done, and not claimed: no second pass over the same files, per the card's stop rule; `output/ps_auto23.json`
stayed in the sandbox and was not fetched, so run 23's per-rule split is carried from run 21 rather than read from the
report; the 147 absent output names were not measured; the frame pass list was not re-enumerated because the tool does
not print passing file names.

## 0b. Run 22, the second feed of 14 November, delta only

Card `t_b8bfd0ac`, measured 08:24 to 08:28 Pacific on 14 November 2026, on this disk's HEAD `0030dd7d` with 1053
uncommitted paths (`git status --porcelain | wc -l`, 1053 at 08:23 before the run and 1053 at 08:29 after it). Run 21
at 00:13 was the first feed of the day, so the card's twice-a-day clause applies: this section prints only the rows
that changed against run 21, and section 0c keeps run 21's full table. Source for every row below: the two result
JSONs `arananet/pine/data/results/offload-autochecks-v22a-0.json` and `offload-autochecks-v22b-0.json`, diffed line
by line against `offload-autochecks-v21a-0.json` and `offload-autochecks-v21b-0.json`.

Rulers, `sha256sum` at 08:23 and again at 08:29, against run 21's hashes:

| Ruler | Run 21 | Run 22 | Moved by |
| --- | --- | --- | --- |
| `knowledge/ART-BIBLE.md` | `3b73d28ec30fa8a2...` | `3b73d28ec30fa8a2...` | did not move |
| `data/scene_palettes.json` | `1ed0185b8ad4a4f5...` | `1ed0185b8ad4a4f5...` | did not move |
| `tools/palette_synergy.py` | `bdcb0b6e5066004e...` | `bdcb0b6e5066004e...` | did not move |
| `tools/nes_audit_all.py` | `8e384e067150f5d8...` | `8e384e067150f5d8...` | did not move |
| `data/nes_palette.json` | `2fba4fddd1bc7416...` | `2fba4fddd1bc7416...` | did not move |

HEAD moved `473604b7` to `0030dd7d` and the uncommitted set grew from 1029 to 1053 paths between the two feeds, yet
all five rulers are byte identical, so whatever landed in that commit touched none of the five files this list
measures. The HEADS' rule this list serves is `knowledge/ART-BIBLE.md` RULE 0, palette first.

### 0.1 What ran, and the jobs

```
python pine_offload.py --shards 1 --name autochecks-v22a --cmd 'cd projects/primordial-paradox && python tools/palette_synergy.py --gate --out output/ps_auto22.json'
python pine_offload.py --shards 1 --name autochecks-v22b --cmd 'cd projects/primordial-paradox && python tools/nes_audit_all.py --no-write'
```

The card's literal `--all` flag still does not exist; `--gate` and `--out` are the real flags, as run 21 recorded.
Interpreter `C:/Users/naran/AppData/Local/Python/bin/python.exe`, the one that carries `pinesandbox 0.3.2`.

| Job | Started | Finished | Wall | Upload attempts | Turn | Evidence |
| --- | --- | --- | --- | --- | --- | --- |
| `autochecks-v22a-0`, palette sweep, 10 entries | 08:24:35 | 08:26:15 | 62.6 s, 12 turns | 1 | `turn_d337069368b4c2211264ae075262e447_1` | `palette_synergy: 10 entry(ies), 0 gated failure(s), 2 advisory failure(s), 1 not measured; report output/ps_auto22.json`; `EXIT=0` |
| `autochecks-v22b-0`, every art file, audit | 08:26:18 | 08:28:49 | 117.2 s, 23 turns | 1 | `turn_5154d39582f4fdd20d4397bded25bfc0_1` | `nes_audit_all: PASS  170 file(s), 5 failing (sheet 5), 0 unmeasured`; `EXIT=0` |

Metered cost as the result JSONs record it: `llm_usd` 0.0781878 and 0.0955227, `est_computer_usd` 0.0031 and 0.0059,
against run 21's 0.0804897 + 0.11727444 and 0.0032 + 0.0055, so the second feed cost 0.174 USD and run 21 cost 0.206.

### 0.2 Rows that changed since run 21: zero

- Palette hand: 10 entries, 0 rows changed. Both `results_txt` blobs are 26 lines; exactly 3 lines differ and all
  three are the report filename, `output/ps_auto21.json` replaced by `output/ps_auto22.json`. The blob sha256 moved
  `362acbea676512bb...` to `88942beed5d694ec...`, which is that rename alone and no measurement.
- NES hand: 170 files, 0 rows changed. The `results_txt` blob is byte identical between the two runs, sha256
  `946b1df2f2d22a3998f7f11424b1fed6` on both, so no file entered, left, or changed class.

### 0.3 Palette, every entry, pass or fail (run 22)

| Entry | Scene | Ground | State, run 22 | Problems | Failing rules | Owner card |
| --- | --- | --- | --- | --- | --- | --- |
| E0 | battle_corridor | `output/bg_battle_corridor_frame.png` | PASS | 0 | - | none needed |
| E1 | battle_corridor | `output/sprites_v2_sheet.png` | NOT MEASURED (by-product, not in the Pine archive) | - | - | none, ruling `t_c93a983f` says advisory, Q in section 6 |
| E2 | battle_deck_night | `output/bg_battle_deck_night_frame.png` | PASS | 0 | - | none needed |
| E3 | ship | `game/sprites_src/env/ts_ship.png` | PASS | 0 | - | `t_4d5984b4` (done, 0 on both hands) |
| E4 | ship | `output/nes_title_frame.png` | FAIL | 245 | `palette_count`, `set_member`, `white_blob`, `body_ground` (split last measured run 21: 213 + 16 + 8 + 8) | none, Q in section 6, open since run 12 |
| E5 | southampton | `output/southampton_sample_frame.png` | PASS | 0 | - | `t_dec4e92c` (done) |
| E6 | title | `output/nes_title_frame.png` | FAIL | 135 | `palette_count`, `overlay_contrast`, `set_member` (split last measured run 21: 116 + 10 + 9) | `t_758934a8` and `t_4f18c0ac` (both done) |
| E7 | westminster | `output/westminster_sample_frame.png` | PASS | 0 | - | none needed |
| E8 | westminster | `output/westminster_sample_frame.png` | PASS | 0 | - | `t_b01c88ff` (done) |
| E9 | winchester | `output/winchester_sample_frame.png` | PASS | 0 | - | none needed |

Both reds are advisory: `grep -c '"gate": true'` over `data/scene_palettes.json` returns 0, so the palette half
gates nothing today. Run 22 prints only the `palette_count` head of each red and defers the rest to
`output/ps_auto22.json` (`... 239 more`, `... 129 more`), so the per-rule split above is carried from run 21, where
the four E4 counts add to 245 and the three E6 counts add to 135 exactly. The first failing sentence on both reds is
unchanged: `background area 0,16 needs colours $0C $12, which no single background palette carries, so the frame
needs a fifth background palette`.

### 0.4 NES classes, every file (run 22)

| Class | Files | Pass | Fail | Gate | Note |
| --- | --- | --- | --- | --- | --- |
| frame | 9 | 9 | 0 | GATED | a finished 256x240 screen |
| asset | 155 | 155 | 0 | GATED | a shipped art source under `game/sprites_src` |
| sheet | 6 | 1 | 5 | advisory | a contact sheet built to be looked at |

Verdict `PASS  170 file(s), 5 failing (sheet 5), 0 unmeasured`, exit 0, so 0 gated failures. The five sheet reds are
`render2_demo_preview` (`background_area x186, grid x1, palette x538, screen_colours x1`), `sfx_preview_3x`
(`background_area x1766, grid x1, palette x547, screen_colours x1`), `title_ui_preview` (`background_area x301,
palette x7`), `bg_battle_preview` (`background_area x183`), `env_ship_preview` (`background_area x131, grid x2`), all
in `output/`. Scope gap unchanged: the sandbox carries 170 of the files this desk's data names, and the other 146
output names are reported absent, not printed as passes.

### 0.5 Trend

Flat, and flat for the second feed in a row: run 21 read zero changed rows against run 20, run 22 reads zero against
run 21. Zero is the expected answer and not a stuck one, because the five rulers are byte identical across a HEAD
change from `473604b7` to `0030dd7d` and 24 more uncommitted paths, so no file this measurement reads was edited
today. Nothing that ships is red on either hand, so this run raises no fix card.

### 0.6 Lab note: a report written despite `--no-write`

The v22b summary reports that a secondary checker briefly created a report despite `--no-write` and that the sandbox
agent removed it. Checked on this desk after the run: `git status --porcelain` still 1053 lines, the five rulers still
byte identical, this file still 61605 bytes at 08:29 before the edit below. No stray file landed in the repository,
so the `--no-write` flag held where it matters, but the writer should learn to honour it.

### 0.7 Open questions, and what this run did not do

Section 6 carries five open Q lines for gamedev and this delta run adds none; the E4 question (245 on the title ground
with no owner) is now open for its seventh run. Sections 1 to 8 below are held text from earlier runs, not this one
(section 4's trend names run 16 and section 8's check list names run 19): this section re-measures their rows rather
than rewriting them, per the card's delta clause. Nothing was written outside this file
and the two Pine result JSONs, nothing in `output/` was regenerated, and no fix card was raised.

## 0c. Run 21, the first feed of 14 November, full pass

Card `t_7387e610`, measured 00:13 to 00:18 Pacific on 14 November 2026, on this disk's HEAD `473604b7` with 1029
uncommitted paths (`git status --porcelain | wc -l`, read at 00:13). This is the first feed of 14 November, so the full
pass runs and the twice-a-day delta clause does not apply; the comparison against run 20 is still printed in 0.6
because the card asks for the trend. Source for every row below: the two result JSONs
`arananet/pine/data/results/offload-autochecks-v21a-0.json` and `offload-autochecks-v21b-0.json`.

Rulers, `sha256sum` at 00:13, against the hashes run 20 recorded at 08:17 on 13 November:

| Ruler | Run 20 | Run 21 | Moved by |
| --- | --- | --- | --- |
| `knowledge/ART-BIBLE.md` | `3b73d28ec30fa8a2...` | `3b73d28ec30fa8a2...` | did not move |
| `data/scene_palettes.json` | `1ed0185b8ad4a4f5...` | `1ed0185b8ad4a4f5...` | did not move |
| `tools/palette_synergy.py` | `bdcb0b6e5066004e...` | `bdcb0b6e5066004e...` | did not move |
| `tools/nes_audit_all.py` | `8e384e067150f5d8...` | `8e384e067150f5d8...` | did not move |
| `data/nes_palette.json` | `2fba4fddd1bc7416...` | `2fba4fddd1bc7416...` | did not move |

All five rulers are byte identical to run 20, so any row that moved would be art bytes, and no row moved (0.6). The
HEADS' rule this list serves is `knowledge/ART-BIBLE.md` RULE 0, palette first.

### 0.1 What ran, and the jobs

```
python pine_offload.py --shards 1 --name autochecks-v21a --cmd 'cd projects/primordial-paradox && python tools/palette_synergy.py --gate --out output/ps_auto21.json'
python pine_offload.py --shards 1 --name autochecks-v21b --cmd 'cd projects/primordial-paradox && python tools/nes_audit_all.py --no-write'
```

The card's literal `--all` flag does not exist; `--help` on `tools/palette_synergy.py` lists `--gate` and `--out`
instead, and those are the two this run used, as run 20 did. Interpreter
`C:/Users/naran/AppData/Local/Python/bin/python.exe`, the one that carries `pinesandbox 0.3.2`.

| Job | Started | Finished | Wall | Upload attempts | Turn | Evidence |
| --- | --- | --- | --- | --- | --- | --- |
| `autochecks-v21a-0`, palette sweep, 10 entries | 00:13:52 | 00:15:24 | 64.2 s, 13 turns | 1 | `turn_f33e094eb9b0570a244fcf75008f7905_1` | `palette_synergy advisory  10 entries, 0 gated failure(s), 2 advisory failure(s), 1 not measured`; `EXIT` 0 |
| `autochecks-v21b-0`, every art file, audit | 00:15:32 | 00:17:48 | 110.8 s, 22 turns | 1 | `turn_9621d9884ef114a0e2db394cececc1c3_1` | `nes_audit_all: PASS  170 file(s), 5 failing (sheet 5), 0 unmeasured`; `EXIT=0` |

Metered cost as the result JSON records it: `llm_usd` 0.0804897 and 0.11727444, `est_computer_usd` 0.0032 and 0.0055,
0.2066 USD for the pair (`offload-autochecks-v21a-0.json`, `offload-autochecks-v21b-0.json`). Both jobs took one upload
attempt and both exited 0, so this is a clean first run and no second pass was made (token rule 4).

### 0.2 The palette half: ten entries, 0 gated, 2 advisory, 1 not measured

`grep -c '"gate": true' data/scene_palettes.json` returns 0, so all ten entries are advisory and this half gates
nothing; that is why the reds below are advisory and not gated (source `data/scene_palettes.json`, unchanged bytes,
sha256 `1ed0185b8ad4a4f5...`).

| Entry | Scene | Ground or sprite | This run | Failing rules | Gate |
| --- | --- | --- | --- | --- | --- |
| E0 | battle_corridor | `output/bg_battle_corridor_frame.png` | PASS, 0 fail | - | advisory |
| E1 | battle_corridor | `output/sprites_v2_sheet.png` | NOT MEASURED (by-product not in the Pine tree) | - | advisory |
| E2 | battle_deck_night | `output/bg_battle_deck_night_frame.png` | PASS, 0 fail | - | advisory |
| E3 | ship | `game/sprites_src/env/ts_ship.png` | PASS, 0 fail | - | advisory |
| E4 | ship | `output/nes_title_frame.png` | FAIL, 245 fail(s) | palette_count, set_member, white_blob, body_ground | advisory |
| E5 | southampton | `output/southampton_sample_frame.png` | PASS, 0 fail | - | advisory |
| E6 | title | `output/nes_title_frame.png` | FAIL, 135 fail(s) | palette_count, overlay_contrast, set_member | advisory |
| E7 | westminster | `output/westminster_sample_frame.png` | PASS, 0 fail | - | advisory |
| E8 | westminster | `output/westminster_sample_frame.png` | PASS, 0 fail | - | advisory |
| E9 | winchester | `output/winchester_sample_frame.png` | PASS, 0 fail | - | advisory |

E4 and E6 are the two reds: 245 and 135 problems on `output/nes_title_frame.png`, which is one frame measured twice,
once on the ship's ground and once on the title's own. The first failing line in both is the same rule and the same
sentence: `background area 0,16 needs colours $0C $12, which no single background palette carries, so the frame needs
a fifth background palette` (source `offload-autochecks-v21a-0.json`, `results_txt`). E1 is the single not-measured
row because `output/sprites_v2_sheet.png` is a by-product that does not travel to the Pine sandbox, so its 223 local
problems are not re-measured here (`knowledge/PALETTE-PASS-LIST.md` section 2, run 19 table).

### 0.3 The NES half: 170 files, 0 gated failure, 5 advisory sheet reds

| Class | Files | Pass | Fail | Gate | What a red here means |
| --- | --- | --- | --- | --- | --- |
| frame | 9 | 9 | 0 | GATED | a finished 256x240 screen |
| asset | 155 | 155 | 0 | GATED | a shipped art source under `game/sprites_src` |
| sheet | 6 | 1 | 5 | advisory | a contact sheet built to be looked at |

Verdict `PASS`, 0 gated failure, and the five reds are all class `sheet`, which is advisory by ruling
`t_c93a983f` (source `offload-autochecks-v21b-0.json`). The five, with the rules they trip:

| File | Size | Pixels | Rules |
| --- | --- | --- | --- |
| `output/render2_demo_preview.png` | 1920x2026 | 3,889,920 px | background_area x186, grid x1, palette x538, screen_colours x1 |
| `output/sfx_preview_3x.png` | 1560x2430 | 3,790,800 px | background_area x1766, grid x1, palette x547, screen_colours x1 |
| `output/title_ui_preview.png` | 1920x784 | 1,488,817 px | background_area x301, palette x7 |
| `output/bg_battle_preview.png` | 520x232 | 4,099 px | background_area x183 |
| `output/env_ship_preview.png` | 996x1092 | 2,258 px | background_area x131, grid x2 |

Scope as the job printed it: `170 file(s) measured (155 asset, 15 output); 26 PNG(s) in output/ on disk, 11 of them
skipped by name`, plus `146 output file(s) named by this repository's data are not in this tree, so they were not
measured`. So the sandbox carries 170 of the 206 files this desk's tree carries, and the 36 it lacks are 13 frames,
15 sheets and 8 captures (`python tools/nes_audit_all.py --list`, 206 rows counted at 00:31). Those 36 are NOT
MEASURED by this run and are not printed as passes here.

### 0.4 Every sprite and background source: 155 of 155 PASS

The class row is `asset 155 file(s), 155 pass, 0 fail, GATED`, and the desk list holds exactly the same 155 paths, so
this is complete rather than sampled: every sprite source and every background source in the project passed this run
(`offload-autochecks-v21b-0.json`, `python tools/nes_audit_all.py --list`).

Sprites, 90 files, all PASS:

`game/sprites_src/chars/hadrian_battle.png` PASS
`game/sprites_src/chars/hadrian_god_battle.png` PASS
`game/sprites_src/chars/hadrian_ow.png` PASS
`game/sprites_src/chars/hadrian_ow_v2.png` PASS
`game/sprites_src/chars/konrad_battle.png` PASS
`game/sprites_src/chars/konrad_god_battle.png` PASS
`game/sprites_src/chars/konrad_ow.png` PASS
`game/sprites_src/chars/konrad_ow_v2.png` PASS
`game/sprites_src/chars/kronos_ow24.png` PASS
`game/sprites_src/chars/ouranos_ow24.png` PASS
`game/sprites_src/chars/percy_battle.png` PASS
`game/sprites_src/chars/percy_god_battle.png` PASS
`game/sprites_src/chars/percy_man_1_ow24.png` PASS
`game/sprites_src/chars/percy_man_2_ow24.png` PASS
`game/sprites_src/chars/percy_man_3_ow24.png` PASS
`game/sprites_src/chars/percy_ow.png` PASS
`game/sprites_src/chars/percy_ow24.png` PASS
`game/sprites_src/chars/percy_ow_v2.png` PASS
`game/sprites_src/chars/sailor_ow.png` PASS
`game/sprites_src/chars/sailor_ow_v2.png` PASS
`game/sprites_src/chars/spr_pp_portrait_guard.png` PASS
`game/sprites_src/chars/spr_pp_portrait_percy.png` PASS
`game/sprites_src/chars/spr_pp_portrait_prometheus.png` PASS
`game/sprites_src/chars/zander_battle.png` PASS
`game/sprites_src/chars/zander_god_battle.png` PASS
`game/sprites_src/chars/zander_ow.png` PASS
`game/sprites_src/chars/zander_ow_v2.png` PASS
`game/sprites_src/chars/zeus_ow_walk8.png` PASS
`game/sprites_src/enemies/bilge_slime.png` PASS
`game/sprites_src/enemies/deck_rat.png` PASS
`game/sprites_src/enemies/gull.png` PASS
`game/sprites_src/enemies/morgan_big.png` PASS
`game/sprites_src/enemies/navy_sailor.png` PASS
`game/sprites_src/enemies/navy_sailor_big.png` PASS
`game/sprites_src/enemies/percy_big.png` PASS
`game/sprites_src/enemies/petty_officer.png` PASS
`game/sprites_src/enemies/rogue_wave.png` PASS
`game/sprites_src/enemies/rope_knot.png` PASS
`game/sprites_src/icons/spr_pp_icon_cursor_16.png` PASS
`game/sprites_src/icons/spr_pp_icon_cursor_8.png` PASS
`game/sprites_src/icons/spr_pp_icon_items_16.png` PASS
`game/sprites_src/icons/spr_pp_icon_items_8.png` PASS
`game/sprites_src/icons/spr_pp_icon_status_16.png` PASS
`game/sprites_src/icons/spr_pp_icon_status_8.png` PASS
`game/sprites_src/title/spr_pp_font8.png` PASS
`game/sprites_src/title/spr_pp_menu_cursor.png` PASS
`game/sprites_src/title/spr_pp_title_logo.png` PASS
`game/sprites_src/title/spr_pp_window.png` PASS
`game/sprites_src/title/spr_title_bubble.png` PASS
`game/sprites_src/title/spr_title_car.png` PASS
`game/sprites_src/title/spr_title_car_fade1.png` PASS
`game/sprites_src/title/spr_title_car_fade2.png` PASS
`game/sprites_src/title/spr_title_car_fade3.png` PASS
`game/sprites_src/title/spr_title_car_fade4.png` PASS
`game/sprites_src/title/spr_title_cloud.png` PASS
`game/sprites_src/title/spr_title_cloud_fade1.png` PASS
`game/sprites_src/title/spr_title_cloud_fade2.png` PASS
`game/sprites_src/title/spr_title_cloud_fade3.png` PASS
`game/sprites_src/title/spr_title_cloud_fade4.png` PASS
`game/sprites_src/title/spr_title_cone.png` PASS
`game/sprites_src/title/spr_title_cone_fade1.png` PASS
`game/sprites_src/title/spr_title_cone_fade2.png` PASS
`game/sprites_src/title/spr_title_cone_fade3.png` PASS
`game/sprites_src/title/spr_title_cone_fade4.png` PASS
`game/sprites_src/title/spr_title_cone_flash.png` PASS
`game/sprites_src/title/spr_title_exhaust.png` PASS
`game/sprites_src/title/spr_title_exhaust_fade1.png` PASS
`game/sprites_src/title/spr_title_exhaust_fade2.png` PASS
`game/sprites_src/title/spr_title_exhaust_fade3.png` PASS
`game/sprites_src/title/spr_title_exhaust_fade4.png` PASS
`game/sprites_src/title/spr_title_konrad.png` PASS
`game/sprites_src/title/spr_title_sign.png` PASS
`game/sprites_src/title/spr_title_sign_fade1.png` PASS
`game/sprites_src/title/spr_title_sign_fade2.png` PASS
`game/sprites_src/title/spr_title_sign_fade3.png` PASS
`game/sprites_src/title/spr_title_sign_fade4.png` PASS
`game/sprites_src/title/spr_title_sign_flash.png` PASS
`game/sprites_src/title/spr_title_star.png` PASS
`game/sprites_src/title/spr_title_wheel.png` PASS
`game/sprites_src/title/spr_title_zander.png` PASS
`game/sprites_src/ui/spr_pp_ui_cursor.png` PASS
`game/sprites_src/ui/spr_pp_ui_enemy.png` PASS
`game/sprites_src/ui/spr_pp_ui_party.png` PASS
`game/sprites_src/ui/spr_pp_ui_tab.png` PASS
`game/sprites_src/ui/spr_pp_ui_window.png` PASS
`game/sprites_src/weapons/spr_pp_adamantine_scythe.png` PASS
`game/sprites_src/weapons/spr_pp_bident.png` PASS
`game/sprites_src/weapons/spr_pp_knife.png` PASS
`game/sprites_src/weapons/spr_pp_master_bolt.png` PASS
`game/sprites_src/weapons/spr_pp_trident.png` PASS

Backgrounds, 63 files, all PASS:

`game/sprites_src/bg/bg_battle_corridor.png` PASS
`game/sprites_src/bg/bg_battle_deck_night.png` PASS
`game/sprites_src/bg/bg_battle_hud.png` PASS
`game/sprites_src/bg/bg_battle_quay_dusk.png` PASS
`game/sprites_src/bg/bg_battle_quay_town.png` PASS
`game/sprites_src/bg/bg_battle_ship_deck.png` PASS
`game/sprites_src/bg/bg_battle_ship_office.png` PASS
`game/sprites_src/bg/bg_battle_wardroom.png` PASS
`game/sprites_src/env/halls/halls_tiles.png` PASS
`game/sprites_src/env/quay/quay_tiles.png` PASS
`game/sprites_src/env/quay/quay_v2_tiles.png` PASS
`game/sprites_src/env/quay_storm/quay_storm_tiles.png` PASS
`game/sprites_src/env/ship_interior_tiles.png` PASS
`game/sprites_src/env/street/street_tiles.png` PASS
`game/sprites_src/env/ts_exterior.png` PASS
`game/sprites_src/env/ts_ship.png` PASS
`game/sprites_src/title/title_BG_bigben.png` PASS
`game/sprites_src/title/title_BG_bigben_flash.png` PASS
`game/sprites_src/title/title_L1_sky.png` PASS
`game/sprites_src/title/title_L1_sky_fade1.png` PASS
`game/sprites_src/title/title_L1_sky_fade2.png` PASS
`game/sprites_src/title/title_L1_sky_fade3.png` PASS
`game/sprites_src/title/title_L1_sky_fade4.png` PASS
`game/sprites_src/title/title_L1_sky_flash.png` PASS
`game/sprites_src/title/title_L2_clouds.png` PASS
`game/sprites_src/title/title_L2_clouds_fade1.png` PASS
`game/sprites_src/title/title_L2_clouds_fade2.png` PASS
`game/sprites_src/title/title_L2_clouds_fade3.png` PASS
`game/sprites_src/title/title_L2_clouds_fade4.png` PASS
`game/sprites_src/title/title_L2_clouds_flash.png` PASS
`game/sprites_src/title/title_L3_downs.png` PASS
`game/sprites_src/title/title_L3_downs_fade1.png` PASS
`game/sprites_src/title/title_L3_downs_fade2.png` PASS
`game/sprites_src/title/title_L3_downs_fade3.png` PASS
`game/sprites_src/title/title_L3_downs_fade4.png` PASS
`game/sprites_src/title/title_L3_downs_flash.png` PASS
`game/sprites_src/title/title_L4_fields.png` PASS
`game/sprites_src/title/title_L4_fields_fade1.png` PASS
`game/sprites_src/title/title_L4_fields_fade2.png` PASS
`game/sprites_src/title/title_L4_fields_fade3.png` PASS
`game/sprites_src/title/title_L4_fields_fade4.png` PASS
`game/sprites_src/title/title_L4_fields_flash.png` PASS
`game/sprites_src/title/title_L5_verge.png` PASS
`game/sprites_src/title/title_L5_verge_fade1.png` PASS
`game/sprites_src/title/title_L5_verge_fade2.png` PASS
`game/sprites_src/title/title_L5_verge_fade3.png` PASS
`game/sprites_src/title/title_L5_verge_fade4.png` PASS
`game/sprites_src/title/title_L5_verge_flash.png` PASS
`game/sprites_src/title/title_L6_road.png` PASS
`game/sprites_src/title/title_L6_road_fade1.png` PASS
`game/sprites_src/title/title_L6_road_fade2.png` PASS
`game/sprites_src/title/title_L6_road_fade3.png` PASS
`game/sprites_src/title/title_L6_road_fade4.png` PASS
`game/sprites_src/title/title_L6_road_flash.png` PASS
`game/sprites_src/title/title_L7_fg.png` PASS
`game/sprites_src/title/title_L7_fg_fade1.png` PASS
`game/sprites_src/title/title_L7_fg_fade2.png` PASS
`game/sprites_src/title/title_L7_fg_fade3.png` PASS
`game/sprites_src/title/title_L7_fg_fade4.png` PASS
`game/sprites_src/title/title_L7_fg_flash.png` PASS
`game/sprites_src/ui/screens/ui_battle.png` PASS
`game/sprites_src/ui/screens/ui_dialogue.png` PASS
`game/sprites_src/ui/screens/ui_menu.png` PASS

Masks, 2 files, all PASS:

`game/sprites_src/title/spr_pp_dither.png` PASS
`game/sprites_src/title/spr_pp_dither25.png` PASS

### 0.5 Every frame: 22 in the tree, 9 re-measured this run and passing

The Pine run measured 9 frames and all 9 passed. Which 9 is not printed by the tool (it prints the class row, not the
per-file rows), so the per-file PASS below is the desk page `knowledge/NES-AUDIT.md` written at 21:31 on 13 November
by the same tool on the same ruler bytes, and no file in this list is newer than that page (mtime check at 00:31, 0
rows newer). The Pine class row re-confirms 9 of the 22 on today's run.

`output/art_plates_r17_deck_night_plate_preview.png` PASS (desk page, 13 November 21:31)
`output/art_plates_r17_quay_dusk_plate_preview.png` PASS (desk page, 13 November 21:31)
`output/art_plates_r17_ship_corridor_preview.png` PASS (desk page, 13 November 21:31)
`output/art_plates_r17_ship_wardroom_preview.png` PASS (desk page, 13 November 21:31)
`output/art_plates_r17_title_attract_preview.png` PASS (desk page, 13 November 21:31)
`output/bg_battle_corridor_field_preview.png` PASS (desk page, 13 November 21:31)
`output/bg_battle_deck_night_field_preview.png` PASS (desk page, 13 November 21:31)
`output/bg_battle_quay_dusk_field_preview.png` PASS (desk page, 13 November 21:31)
`output/bg_battle_wardroom_field_preview.png` PASS (desk page, 13 November 21:31)
`output/drive_corridor_preview.png` PASS (desk page, 13 November 21:31)
`output/drive_gantry_preview.png` PASS (desk page, 13 November 21:31)
`output/gate_textbox_preview.png` PASS (desk page, 13 November 21:31)
`output/quay_block_preview.png` PASS (desk page, 13 November 21:31)
`output/quay_office_preview.png` PASS (desk page, 13 November 21:31)
`output/quay_storm_block_preview.png` PASS (desk page, 13 November 21:31)
`output/quay_tile_frame_preview.png` PASS (desk page, 13 November 21:31)
`output/ship_deck_preview.png` PASS (desk page, 13 November 21:31)
`output/ts2_bigben_preview.png` PASS (desk page, 13 November 21:31)
`output/ts2_world_preview.png` PASS (desk page, 13 November 21:31)
`output/ui_battle_preview.png` PASS (desk page, 13 November 21:31)
`output/ui_dialogue_preview.png` PASS (desk page, 13 November 21:31)
`output/ui_menu_preview.png` PASS (desk page, 13 November 21:31)

The 15 sheets and 8 captures outside the sandbox read as follows on the same desk page: sheet 21 files, 20 fail;
capture 8 files, 4 fail. Those are advisory classes and the page is the record.

### 0.6 Trend versus run 20: zero rows changed

The `results_txt` of both jobs is word for word the run 20 text: the same seven visible palette rows, the same 245 and
135 counts on `output/nes_title_frame.png`, the same `10 entries, 0 gated, 2 advisory, 1 not measured`, and the same
`170 file(s), 5 failing (sheet 5)`, the same 155 and 9 class passes, and the same five named sheet reds with the same
rule counts (`offload-autochecks-v20a3-0.json`, `offload-autochecks-v20b3-0.json` against today's two). Two
independent reasons agree: the five rulers are byte identical and no art path moved inside the run, so zero is the
expected answer, not a stuck one. Trend line: run 19 to 20 moved 1 row (E1 252 to 223), run 20 to 21 moved 0 rows.

### 0.7 Owners, and the one question

| Red | Rule | Owner card | State |
| --- | --- | --- | --- |
| E4, `output/nes_title_frame.png` on the ship ground, 245 | palette_count, set_member, white_blob, body_ground | none open, diagnostic row, the Q below | untouched by this run |
| E6, `output/nes_title_frame.png` on the title ground, 135 | palette_count, overlay_contrast, set_member | `t_4f18c0ac`, `t_758934a8` (both done) | repaint measured on the car only |
| 5 sheet reds in 0.3 | background_area, grid, palette, screen_colours | none; advisory by `t_c93a983f` | by-product, not shipped art |
| 36 files not measured | scope, not a rule | `gamedev` | this run cannot see them |

Q: for gamedev. The title frame needs a fifth background palette on two of its own areas (`$0C $12` at 0,16 and
0,32; `$00 $11` at 0,48 to 0,96), which is a design decision and not a test one: either the title gets a fifth
background palette, or the car and the wordmark are redrawn inside four. Card `t_7387e610` measures; it does not rule
on art.

### 0.8 What this run did not do

- It did not run a second pass over the same 170 files (token rule 4); the run was clean and the reds above are the
  report.
- It did not measure the 36 files absent from the sandbox; 0.5 says so per class rather than calling them passes.
- It did not rule on the fifth palette, and it did not edit any art, tool, rule or palette byte: the five rulers are
  identical before and after.
- It did not open a key file. `PINE_SANDBOX_API_KEY` was read from the environment by the offload script only, and no
  value is printed here.

## 0d. Run 20, the second feed of 13 November, delta only

Card `t_6a4cdc6e`, measured 08:18 to 08:25 Pacific on 13 November 2026, on this disk's HEAD `45d0eb73` with 986
uncommitted paths (`git status --porcelain | wc -l`, read at 08:17). This is the second feed of the day, so card rule 4
and the twice-a-day clause apply: the run compares against run 19's result JSON and publishes only the rows that moved
(`arananet/pine/data/results/offload-autochecks-v19a-0.json`, `offload-autochecks-v19b-0.json`).

Rulers, `sha256sum` at 08:17 against the hashes run 19 recorded at 00:09 on 13 November:

| Ruler | Run 19 | Run 20 | Moved by |
| --- | --- | --- | --- |
| `knowledge/ART-BIBLE.md` | `3b73d28ec30fa8a2...` | `3b73d28ec30fa8a2...` | did not move |
| `data/scene_palettes.json` | `1ed0185b8ad4a4f5...` | `1ed0185b8ad4a4f5...` | did not move |
| `tools/palette_synergy.py` | `bdcb0b6e5066004e...` | `bdcb0b6e5066004e...` | did not move |
| `tools/nes_audit_all.py` | `8e384e067150f5d8...` | `8e384e067150f5d8...` | did not move |
| `data/nes_palette.json` | `2fba4fddd1bc7416...` | `2fba4fddd1bc7416...` | did not move |

The commit range moved and no art or rule path in it: 8 commits between `55b6c9c5` and `45d0eb73`, and
`git diff --name-only 55b6c9c5..45d0eb73 | grep -E 'sprites_src|\.png|data/nes_palette|data/scene_palettes'` returns
nothing, so the 29 extra uncommitted paths did not land on a measured file (`git diff --name-only`, read at 08:26).

### 0.1 What ran, and the jobs

```
python pine_offload.py --shards 1 --name autochecks-v20a3 --cmd 'cd projects/primordial-paradox && python tools/palette_synergy.py --gate --out output/ps_auto20.json'
python pine_offload.py --shards 1 --name autochecks-v20b3 --cmd 'cd projects/primordial-paradox && python tools/nes_audit_all.py --no-write'
```

The card's literal `--all` flag does not exist; `--help` on `tools/palette_synergy.py` lists `--gate` and `--out` instead,
and those are the two the run used. Interpreter
`C:/Users/naran/AppData/Local/Python/bin/python.exe`, the one that carries `pinesandbox 0.3.2`.

| Job | Started | Finished | Wall | Upload attempts | Exit | Evidence |
| --- | --- | --- | --- | --- | --- | --- |
| `autochecks-v20a3-0`, palette sweep, 10 entries | 08:21:05 | 08:22:52 | 76.2 s, 14 turns | 1 | `TOOL_EXIT=0` | `offload-autochecks-v20a3-0.json`, turn `turn_a281576c06f19350eeaffe44f35c3fb0_1`, `palette_synergy: 10 entry(ies), 0 gated failure(s), 2 advisory failure(s), 1 not measured` |
| `autochecks-v20b3-0`, every art file, audit | 08:23:02 | 08:25:11 | 103.0 s, 20 turns | 1 | `EXIT=0` | `offload-autochecks-v20b3-0.json`, turn `turn_e17b770cb36559fc77ca192f43bbdfa7_1`, `nes_audit_all: PASS  170 file(s), 5 failing (sheet 5), 0 unmeasured` |

Metered cost as the result JSON records it: `llm_usd` 0.07961868 and 0.1188834, `est_computer_usd` 0.0038 and 0.0051.
Archive 42,803,317 bytes, 35 tracked output files shipped, 5,647 by-products skipped. Three failed attempts came first
and are recorded here rather than hidden: `autochecks-v20a-0` died on `PineConfigError`, the SDK is not importable in
the Hermes venv, the `python` first on PATH (`offload-autochecks-v20a-0.json`); `autochecks-v20a2-0` uploaded, retried
once on a `ConnectionError`, and then ran the command from `~/repo` instead of the `projects/primordial-paradox`
subdirectory, so Python exited 2 with no JSON written (`offload-autochecks-v20a2-0.json`).

### 0.2 The delta: zero rows changed

`delta20.txt` in this card's workspace diffs the two runs' `results_txt` line for line after dropping the far side's
`fatal: not a git repository` noise. Palette: 12 diff lines, all of them the report filename, `output/ps_auto19.json` to
`output/ps_auto20.json`. Audit: 4 diff lines, all of them the harness echo `AUDIT_EXIT=0`, which run 20's command did
not print. No measurement row, count, path or rule name differs.

Per-row state, Pine, this run (all ten entries of `data/scene_palettes.json`):

| Entry | Scene | Pine problems | Local problems, run 19 | Rules on the failing row | Owner card |
| --- | --- | --- | --- | --- | --- |
| E0 | battle_corridor, four battle sheets | 0 | 0 | - | closed |
| E1 | battle_corridor, sprites_v2 sheet | not measured | 223 | set_member 14, sprite_tile 209 | `t_a61c01b7`, `t_a2b9d880`, advisory by `t_c93a983f` |
| E2 | battle_deck_night | 0 | 0 | - | closed |
| E3 | ship, ts_ship | 0 | 0 | - | `t_4d5984b4` |
| E4 | ship, on the title frame | 245 | 245 | palette_count 213, set_member 16, white_blob 8, body_ground 8 | no open card, Q in section 6 |
| E5 | southampton | 0 | 0 | - | `t_454c1876` |
| E6 | title | 135 | 135 | palette_count 116, overlay_contrast 10, set_member 9 | `t_4f18c0ac`, `t_758934a8` |
| E7 | westminster, spawn | 0 | 0 | - | closed |
| E8 | westminster, park | 0 | 0 | - | `t_b01c88ff` |
| E9 | winchester | 0 | 0 | - | closed |

Local run 19 sums to 603 (223 + 245 + 135) against Pine's 380, so the whole gap is E1's sheet, which the far side does
not carry; Pine also reports one total per entry pair rather than per sprite row, which is why 32 + 213 = 245 and
16 + 3 + 116 = 135 arrive unsplit (`offload-autochecks-v20a3-0.json`, `results_txt`; section 2 of this page holds run
19's split).

Per-class state, Pine, this run: `frame 9 file(s), 9 pass, 0 fail, GATED`, `asset 155 file(s), 155 pass, 0 fail,
GATED`, `sheet 6 file(s), 1 pass, 5 fail, advisory` (`offload-autochecks-v20b3-0.json`, `results_txt`). The five
advisory reds, unchanged path, size, pixel count and rule count from run 19:

| Path | Size | Pixels | Rules measured | Owner card |
| --- | --- | --- | --- | --- |
| `output/render2_demo_preview.png` | 1920x2026 | 3,889,920 px | background_area x186, grid x1, palette x538, screen_colours x1 | demo render, no open card |
| `output/sfx_preview_3x.png` | 1560x2430 | 3,790,800 px | background_area x1766, grid x1, palette x547, screen_colours x1 | music lane, no open card |
| `output/title_ui_preview.png` | 1920x784 | 1,488,817 px | background_area x301, palette x7 | `t_758934a8` (done) |
| `output/bg_battle_preview.png` | 520x232 | 4,099 px | background_area x183 | no open card |
| `output/env_ship_preview.png` | 996x1092 | 2,258 px | background_area x131, grid x2 | no open card |

Trend versus run 19: 0 of 170 measured rows moved on the far side, 0 of the 10 palette entries moved, the Pine headline
is identical at `5 failing (sheet 5)`, and the local headline stands unchanged at `24 failing (sheet 20, capture 4)`
from run 19. The 24 local reds and their owners stay as section 3 and section 5 record them, because nothing in the
commit range touched a measured file.

### 0.3 Not measured, and what this run did not do

146 output files that this repository's data names are not in the Pine archive and were not measured
(`offload-autochecks-v20b3-0.json`, `results_txt`); 11 of the 26 PNGs in the far side's `output/` were skipped by name as
neither a preview nor a `title_run_` capture. E1's `output/sprites_v2_sheet.png` is in that absent set, which is why the
palette sweep counts it as `NOT MEASURED (by product)` while the local gate reads 223 on it
(`offload-autochecks-v20a3-0.json`).

No second local pass was bought. Card rule 4 says a second full pass over the same files is a spec failure and the far
side answered with zero changed rows, so the local 206-file table in section 3 stands as run 19 left it; the ruler
hashes and the empty art diff above are the reason that inheritance is safe to claim
(`arananet/pine/data/results/offload-autochecks-v19b-0.json`, `git diff --name-only 55b6c9c5..45d0eb73`).

## 0e. Run 19, the first feed of 13 November

Card `t_a1b3ad16`, measured 00:10 to 00:16 Pacific on 13 November 2026, on this disk's HEAD `55b6c9c5` with 957
uncommitted paths (`git status --porcelain | wc -l`, read at 00:09). This is the first feed of the day, so it is a full
pass on both tools and not a delta feed; the delta still leads, because two of the five rulers moved since run 18.

The ruler, `sha256sum` at 00:09 on this disk against run 18's recorded hashes:

| Ruler | Run 18 | Run 19 | Moved by |
| --- | --- | --- | --- |
| `knowledge/ART-BIBLE.md` | `02767323d888b91c...` | `3b73d28ec30fa8a2...` | commit `f7e2a7a1`, 12 November 14:17, `RULINGS-2026-11-12: D1 to D4 ruled for card t_8df7aab4, and the ground crop stops counting the car body` |
| `data/scene_palettes.json` | `d54e77413115b5d5...` | `1ed0185b8ad4a4f5...` | commit `7f0b40b7`, 12 November 14:57, `t_299de3bc BUST-PANEL: the $02 panel comes out of the three dialogue busts, and the ui scene's sp2 and sp3 become the rows they need` |
| `tools/palette_synergy.py` | `bdcb0b6e5066004e...` | `bdcb0b6e5066004e...` | did not move |
| `tools/nes_audit_all.py` | `8e384e067150f5d8...` | `8e384e067150f5d8...` | did not move |
| `data/nes_palette.json` | `2fba4fddd1bc7416...` | `2fba4fddd1bc7416...` | did not move |

### 0.1 The one row that changed

| Row | What it is | Run 18 | Run 19 | Rules | Owner |
| --- | --- | --- | --- | --- | --- |
| A7 | `output/title_car_preview.png`, class sheet, advisory | 297,312 px, background_area x28, palette x16 | 295,188 px, background_area x28, palette x14 | palette 16 to 14, background_area unchanged at 28 | `t_758934a8` TS2-ART-A (done); the preview is written by `tools/art/make_title_car.py` |

Trend: minus 2 problems on one advisory sheet, so the 24 red rows stay 24 and the audit's headline stays
`24 failing (sheet 20, capture 4)` (`audit19_local.txt`). The file was rewritten on disk at `2026-11-12 14:50:49`, 8,456
bytes now, 31 minutes after the ART-BIBLE amendment committed at 14:17 and 7 minutes before the `scene_palettes.json`
commit at 14:57 (`stat -c '%y %s' output/title_car_preview.png`).

Which of the two inputs moved the two palette problems is unverified. `tools/nes_audit_all.py`, the code that
implements the rules, hashes the same as run 18 (`8e384e067150f5d8...`), so the change is in the image or in a rule
text the image is measured under, and the 14:17 amendment is the one rule text that names the car body: `a measurement
must not count a layer the game` never draws, and `the title car's body, its pillars and its roof` are the layers it
lists (`git show f7e2a7a1 -- knowledge/ART-BIBLE.md`). The run 18 copy of the PNG is gone with that run's scratch
workspace and `output/` is gitignored, so the two byte sets cannot be compared after the fact.

### 0.2 The second ruler move bought no palette row

`data/scene_palettes.json` moved hash and the gate still reads 10 entries with the same per-entry counts, summed in one
pass over `ps_auto19_local.json` in this card's workspace:

| Entry | Scene | Problems, local | Rules, local |
| --- | --- | --- | --- |
| E1 | battle_corridor | 223 | set_member 14, sprite_tile 209 |
| E4 | ship on the title ground | 245 | palette_count 213, set_member 16, white_blob 8, body_ground 8 |
| E6 | title | 135 | palette_count 116, set_member 9, overlay_contrast 10 |
| E0, E2, E3, E5, E7, E8, E9 | the other seven scenes | 0 | - |

Total 603, byte for byte the run 18 total and the run 18 rule split. So the `t_299de3bc` BUST-PANEL rows (the ui scene's
sp2 and sp3) are not entries in this gate: `grep -c '"gate": true' data/scene_palettes.json` returns 0, and the ten
entries the sweep enumerates are the same ten it enumerated in run 18 (`ps_auto19_local.json`).

### 0.3 E1 is 223 on new bytes

`output/sprites_v2_sheet.png` was written again at `2026-11-12 17:53:57`, 69,101 bytes, sha256 `db946f62526718ae...`.
Run 18 read 69,473 bytes, sha256 `63ce894d6e7ed363...` (run 18 section 0.1). The row reads 223 on the new bytes, the
same 223 and the same split (set_member 14, sprite_tile 209), so the 17:53 redraw removed no measured problem on this
entry. Whether the redraw landed inside the measured box at all is unverified: the tile lists do not attribute tiles to
bands, the same caveat run 18 carried.

### 0.4 The four hands this run

| Hand | Where | Verdict |
| --- | --- | --- |
| palette gate, local | `ps_auto19_local.json` in this card's workspace | `10 entry(ies), 0 gated failure(s), 3 advisory failure(s), 0 not measured`, `GATE_EXIT=0` |
| palette sweep, Pine | `offload-autochecks-v19a-0.json` | `10 entry(ies), 0 gated failure(s), 2 advisory failure(s), 1 not measured`, `TOOL_EXIT=0` |
| audit, local | `audit19_local.txt` in this card's workspace | `nes_audit_all: PASS  206 file(s), 24 failing (sheet 20, capture 4), 0 unmeasured`, `AUDIT_EXIT=0` |
| audit, Pine | `offload-autochecks-v19b-0.json` | `nes_audit_all: PASS  170 file(s), 5 failing (sheet 5), 0 unmeasured`, `AUDIT_EXIT=0` |

The Pine sweep reads 2 advisory and 1 not measured because `output/sprites_v2_sheet.png` is a by-product and the archive
ships only tracked output files, so the `battle_corridor` row prints `NOT MEASURED (by product, not in this tree:
output/sprites_v2_sheet.png)` (`offload-autochecks-v19a-0.json`, `results_txt`). That gap is unchanged since run 16 and
is the second Q in section 6.

### 0.5 Counts that moved without moving a verdict

| Measure | Run 18 | Run 19 | What it is |
| --- | --- | --- | --- |
| PNGs under `output/` on this disk | 253 | 254 | by-products, 203 of them skipped by name as neither a preview nor a `title_run_` capture (`audit19_local.txt`) |
| output files named by the data and absent on Pine | 144 | 146 | the queue's rows still grow faster than the archive's tracked set (`offload-autochecks-v19b-0.json`) |
| output files named by the data and absent locally | 1 | 1 | still `output/art_candidates_r18/cast/cells/ouranos_ow24_t2i_seed141_cell.png` (`audit19_local.txt`) |
| audit universe, local | 206 | 206 | 155 asset, 51 output (`audit19_local.txt`) |
| audit universe, Pine | 170 | 170 | 155 asset, 15 output (`offload-autochecks-v19b-0.json`) |

### 0.6 Nothing else moved

The other 23 of the 24 FAIL rows are identical by path, size, pixel count and rule split against the section 3 table,
which is run 18's table unchanged (`audit19_local.txt` against section 3). Every gated class is clean on both hands:
`frame 22 pass, 0 fail` and `asset 155 pass, 0 fail` local, `frame 9 pass, 0 fail` and `asset 155 pass, 0 fail` on
Pine, 0 gated palette failures on either hand. No fix card is raised by this run.

## 1. What ran, and the jobs

```
python pine_offload.py --shards 1 --name autochecks-v19a --cmd '( cd ~/repo/projects/primordial-paradox; git rev-parse --short HEAD; python tools/palette_synergy.py --gate --out output/ps_auto19.json; echo TOOL_EXIT=$? )'
python pine_offload.py --shards 1 --name autochecks-v19b --cmd '( cd ~/repo/projects/primordial-paradox; python tools/nes_audit_all.py --no-write; echo AUDIT_EXIT=$? )'
python tools/palette_synergy.py --gate --out ps_auto19_local.json    (local, run in this card's workspace)
python tools/nes_audit_all.py --no-write > audit19_local.txt         (local, run in this card's workspace)
```

| Job | Started | Finished | Wall | Upload attempts | Exit | Evidence |
| --- | --- | --- | --- | --- | --- | --- |
| `autochecks-v19a-0`, palette sweep, 10 entries | 2026-11-13 00:12:48 | 00:14:07 | 52.7 s, 11 turns | 1 | `TOOL_EXIT=0` | `arananet/pine/data/results/offload-autochecks-v19a-0.json`, turn `turn_7c0717151ba7d801d35f1ca852d88b35_1`, `results_txt`: `palette_synergy: 10 entry(ies), 0 gated failure(s), 2 advisory failure(s), 1 not measured` |
| `autochecks-v19b-0`, every art file, audit | 2026-11-13 00:14:13 | 00:16:11 | 90.2 s, 18 turns | 1 | `AUDIT_EXIT=0` | `offload-autochecks-v19b-0.json`, turn `turn_67dd69b7a5bc8c340defbf5d9649986f_1`, `results_txt`: `nes_audit_all: PASS  170 file(s), 5 failing (sheet 5), 0 unmeasured`, `class frame 9 file(s), 9 pass, 0 fail`, `class asset 155 file(s), 155 pass, 0 fail` |
| the palette gate, local, to enumerate the rows | 00:10:00 | 00:10:03 | 3 s | not uploaded | `GATE_EXIT=0` | `ps_auto19_local.json`, 224,663 bytes, `10 entry(ies), 0 gated failure(s), 3 advisory failure(s), 0 not measured` |
| the audit, local, the tree section 3 measures | 00:10:03 | 00:11:05 | 62 s | not uploaded | `AUDIT_EXIT=0` | `audit19_local.txt`, 4,102 bytes, `nes_audit_all: PASS  206 file(s), 24 failing (sheet 20, capture 4), 0 unmeasured` |

Both Pine jobs completed on their first upload attempt, which is the first pair of first attempts since run 16. Metered
cost as the result JSON records it: `llm_usd` 0.0701397 and 0.10100382, `est_computer_usd` 0.0026 and 0.0045. Archive
size 42,717,566 and 42,717,573 bytes, 35 tracked output files shipped and 5,642 by-products skipped, 29 audio cues the
ledger names travelled by name. Interpreter `C:/Users/naran/AppData/Local/Python/bin/python.exe`, the one that carries
`pinesandbox 0.3.2`; the `python` first on PATH is the Hermes venv and does not.

Two far side notes. The `git rev-parse --short HEAD` step in the palette job still fails on the far side, because the
archive is not a Git repository, so the Pine record carries no revision and this page quotes the local HEAD; the same
line came back in runs 17 and 18. And `nes_audit_all.py --no-write` still writes its palette report on the far side
(`report output/palette_synergy.json`, `offload-autochecks-v19b-0.json`), and the run removed it: the far side reported
`extracted files now match the archive by CRC, with no extra files`. On this disk the local audit writes
`output/palette_synergy.json`, which `git check-ignore` resolves to `projects/primordial-paradox/.gitignore:28:output/*`,
so no tracked file is touched by either hand.

The local pair is not a second pass over the same files. The Pine archive carries 170 files and this disk carries 206, so
the local audit is the only hand that measures the 36 extra output files section 3 counts, and the local gate is the only
hand that can enumerate per-entry problems at all, because the far side's report stays on the Pine computer and comes
back with no artifact name. Card token rule 4 is why no fifth run was bought on top of these four.

## 2. The ten palette entries (palette synergy, this run)

All ten entries in `data/scene_palettes.json` are advisory today: `grep -c '"gate": true'` returns 0, so this half
gates nothing and the Pine line reads `10 entry(ies), 0 gated failure(s), 2 advisory failure(s), 1 not measured`.
Local, with the sheet present, the same sweep reads 3 advisory failures and 0 not measured.

| Entry | Scene | Ground | Gated | Problems, local | Rules, local | What the row is |
| --- | --- | --- | --- | --- | --- | --- |
| E0 | battle_corridor | `output/bg_battle_corridor_frame.png` | no (advisory) | 0 | - | the party's four battle sheets, one reserved hero triple each |
| E1 | battle_corridor | `output/bg_battle_corridor_frame.png` | no (advisory) | 223 | set_member 14, sprite_tile 209 | the sprites_v2 contact sheet, `by_product` true, regenerated 11 November at 17:36, 12 November at 05:36 by `t_a2b9d880` and again 12 November at 17:53 (69,101 bytes, sha256 `db946f62526718ae...`); run 19 reads 223 on the newest bytes, run 18 read 223, run 17 read 252, section 0.3 |
| E2 | battle_deck_night | `output/bg_battle_deck_night_frame.png` | no (advisory) | 0 | - | the same four battle sheets on the deck strip |
| E3 | ship | `game/sprites_src/env/ts_ship.png` | no (advisory) | 0 | - | the ship's four walking sheets plus sailor_ow_v2 on the tileset (`t_a6a7f436`, `t_1dc346b9`); 0 since `t_4d5984b4` fixed the 3 pixels |
| E4 | ship | `output/nes_title_frame.png` | no (advisory) | 245 | palette_count 213, set_member 16, white_blob 8, body_ground 8 | sailor_ow_v2 on the title ground: the diagnostic row for what a shared ground costs |
| E5 | southampton | `output/southampton_sample_frame.png` | no (advisory) | 0 | - | the four walking sheets at spawn tile 17,18 (`t_dec4e92c`, closed by `t_454c1876`) |
| E6 | title | `output/nes_title_frame.png` | no (advisory) | 135 | palette_count 116, overlay_contrast 10, set_member 9 | the car, the wordmark and the cursor (`t_4f18c0ac`, `t_758934a8`) |
| E7 | westminster | `output/westminster_sample_frame.png` | no (advisory) | 0 | - | the four walking sheets at spawn tile 16,20 |
| E8 | westminster | `output/westminster_sample_frame.png` | no (advisory) | 0 | - | the park at map cell 14,24, `--at 96,176` (`t_b01c88ff`) |
| E9 | winchester | `output/winchester_sample_frame.png` | no (advisory) | 0 | - | the four walking sheets at spawn tile 16,19 |

The rule split was summed in one script pass over `output/ps_auto17_local.json` and adds to 632 exactly: set_member 39,
sprite_tile 238, palette_count 329, overlay_contrast 10, white_blob 8, body_ground 8. Pine saw 380 of the 632, because
E1's 252 are not in its archive. Run 18 sums to 603 over `ps_auto18_local.json`, the 29 difference being E1's
`sprite_tile` count, and Pine again saw 380 of it. The failing rows:

| Entry | Sprite or frame | Problems, Pine | Problems, local | Rules | Owner |
| --- | --- | --- | --- | --- | --- |
| E1 | `output/sprites_v2_sheet.png` | not measured | 223 | set_member 14, sprite_tile 209 | `t_a61c01b7` AUTO-SPRITE-NEXT (done, 17:38) added the DIALOGUE BUSTS band and regenerated the sheet, then `t_a2b9d880` (done, 05:45 on 12 November) regenerated it again and the row fell from 252 to 223; the row itself is a by-product, advisory by ruling `t_c93a983f` |
| E4 | `game/sprites_src/chars/sailor_ow_v2.png` on `nes_title_frame.png` | 32 | 32 | set_member 16, white_blob 8, body_ground 8 | diagnostic row, no open card, the Q in section 6 |
| E4 | the frame itself | 213 | 213 | palette_count 213 | same row, the title ground is not designed on the ship's sets |
| E6 | `game/sprites_src/title/spr_pp_title_logo.png` | 16 | 16 | overlay_contrast 10, set_member 6 | `t_758934a8` TS2-ART-A (done); the repaint ruled on `t_4f18c0ac` was measured on the CAR |
| E6 | `game/sprites_src/title/spr_title_car.png` | 3 | 3 | set_member 3 | `t_4f18c0ac` (done), the car keeps its cast |
| E6 | the frame itself | 116 | 116 | palette_count 116 | title frame against its own three sheets |

E1, spelled out: it is the only row that moved, so it gets the detail. Run 17 read 252 (set_member 14, sprite_tile 238),
run 18 reads 223 (set_member 14, sprite_tile 209) on the same box `[0, 0, 1040, 5888]`. On today's sheet the gate
reports 209 tiles carrying more than 3 opaque colours, 196 of them at 4 and 13 at 5, at tile columns 5 to 107 and tile
rows 161 to 570, which is pixel y 1288 to 4567; the colours named are the blue ramp `#0078f8 #0000fc #a4e4fc #000000`
in most tiles, plus greys, gold and brown in the rest (source: the `problems` array of `ps_auto18_local.json`). The 14
`set_member` rows are unchanged and still read `sprite colour #fcfcfc ($30) is not in any of the scene's 4 sprite
palettes`, so the 29 that cleared were all tile colour count, not set membership.

Run 17's reading, kept as history: the sheet grew 640x1952 to 1040x5888 at 17:36 (sha256
`d970b9428272f3ac...`, 69,728 bytes, the file `t_a61c01b7` named in its own completion), and the gate then reported 238
tiles, 233 of them at 4 and 5 at 5, at tile columns 5 to 108 and tile rows 161 to 567, pixel y 1288 to 4543. What made R4 start firing on
a sheet that measured 0 on it for fifteen runs is not established by this run; the two candidate inputs both landed in
the last hour, and section 6 puts the question to the heads rather than guessing. What is established: the tool and
the rules data are byte identical to run 15, so the ruler did not move.

`spr_pp_menu_cursor.png` is the third title sprite and passes at 0, as it has every run since run 11. The other 28
sprite rows across the ten entries pass.

## 3. Every file in the NES audit: 206 files, 182 pass, 24 fail


Scope, local: 155 game assets and 51 output files (22 frames, 21 sheets, 8 captures). Assets and 256x240 `frame` rows
gate; `sheet` and `capture` rows are advisory, exactly as `tools/nes_audit_all.py` classes them since `cba6ec0f`. By
class: `frame 22 pass, 0 fail`, `asset 155 pass, 0 fail`, `sheet 1 pass, 20 fail`, `capture 4 pass, 4 fail`. The
verdict is `PASS` and the exit code is 0, because the 24 reds are all advisory, and the tool says so in one line
rather than hiding it. The 254 PNGs under `output/` on this disk are what it chose from: 203 of them skipped by name as
neither a preview nor a `title_run_` capture.

The 24 paths below are the same 24 rows run 15 published. Run 19's `audit19_local.txt` FAIL lines were matched against
this table by path, size and pixel count: 23 rows agree to the pixel and one disagrees, `output/title_car_preview.png`,
which is 295,188 px and palette x14 now against 297,312 px and palette x16 in run 18 (section 0.1).

| Path | Kind | Size | Pixels | Rules measured | Owner card |
| --- | --- | --- | --- | --- | --- |
| `output/music_style_bible_preview.png` | sheet | 1980x5844 | 11,571,120 px | background_area x9694, grid x2, palette x61, screen_colours x1 | music lane; no open card |
| `output/render2_demo_preview.png` | sheet | 1920x2026 | 3,889,920 px | background_area x186, grid x1, palette x538, screen_colours x1 | demo render; no open card |
| `output/title_theme_v2_preview_3x.png` | sheet | 1920x2004 | 3,847,680 px | background_area x181, grid x1, palette x530, screen_colours x1 | `t_758934a8` (done) |
| `output/sfx_preview_3x.png` | sheet | 1560x2430 | 3,790,800 px | background_area x1766, grid x1, palette x547, screen_colours x1 | music lane; no open card |
| `output/title_ui_preview.png` | sheet | 1920x784 | 1,488,817 px | background_area x301, palette x7 | `t_758934a8` (done) |
| `output/icons_preview.png` | sheet | 884x804 | 576,091 px | background_area x613, grid x2, palette x418, screen_colours x1 | `t_0df13164` UI-NES (done) |
| `output/title_car_preview.png` | sheet | 400x744 | 295,188 px | background_area x28, palette x14 | `t_758934a8` (done); the preview was rewritten by `tools/art/make_title_car.py` on 12 November at 14:50, section 0.1 |
| `output/title_preview_3x.png` | sheet | 512x240 | 122,880 px | background_area x267, palette x32, screen_colours x1 | `t_758934a8` (done) |
| `output/percy_theme_preview_3x.png` | sheet | 512x128 | 65,536 px | background_area x137, palette x292, screen_colours x1 | music lane; no open card |
| `output/title_run_1_marks_overlay.png` | capture | 256x240 | 14,776 px | background_area x39, palette x11, screen_colours x1 | `t_758934a8` (done) |
| `output/winchester_sample_preview_2x.png` | sheet | 1024x960 | 7,140 px | background_area x241 | `t_dec4e92c` (done) |
| `output/southampton_sample_preview_2x.png` | sheet | 1024x960 | 4,456 px | background_area x150 | `t_dec4e92c` (done) |
| `output/bg_battle_preview.png` | sheet | 520x232 | 4,099 px | background_area x183 | `t_8ebcb489` (done) |
| `output/westminster_sample_preview_2x.png` | sheet | 1024x960 | 4,000 px | background_area x152 | `t_dec4e92c` (done) |
| `output/env_ship_preview.png` | sheet | 996x1092 | 2,258 px | background_area x131, grid x2 | `t_4f58c88d` (done) |
| `output/chars_preview_3x.png` | sheet | 552x2076 | 438 px | background_area x33, grid x1 | `t_b2acf67d` SPRITE-1 (done) |
| `output/ts_exterior_preview_3x.png` | sheet | 256x64 | 172 px | background_area x11 | `t_4f58c88d` (done) |
| `output/nes_palette_preview.png` | sheet | 768x824 | 144 px | background_area x8 | `t_c8156a77` (done) |
| `output/ts2_art_a_preview.png` | sheet | 224x168 | 60 px | background_area x7 | `t_758934a8` (done) |
| `output/title_run_1.png` | capture | 256x240 | 2 px | background_area x2, palette x2 | `t_758934a8` (done) |
| `output/title_run_2.png` | capture | 256x240 | 2 px | background_area x2, palette x2 | `t_758934a8` (done) |
| `output/title_run_reference_3x.png` | capture | 256x240 | 2 px | background_area x2, palette x2 | `t_758934a8` (done) |
| `output/enemies_preview.png` | sheet | 560x996 | 0 px | grid x1 | `t_97871d4b` (done) |
| `output/enemies_preview_3x.png` | sheet | 464x772 | 0 px | grid x1 | `t_97871d4b` (done) |

The pass side, by kind: 155 of 155 assets pass, every sprite, every background and every tileset in the tree, which
includes the five added since run 15 (`game/sprites_src/title/spr_pp_dither25.png` and the four god weapons
`spr_pp_bident.png`, `spr_pp_master_bolt.png`, `spr_pp_adamantine_scythe.png`, `spr_pp_trident.png`); 22 of 22 frames
pass, the frames that ship; 5 of 29 sheets and captures pass. No gated class carries a single red on either hand. The
owner column is run 14's board reading of 1 November 11:32 plus one row re-read from the board this run, `t_a61c01b7`,
because it is the only card that changed hands with a measured file; every other path is unchanged and its card is
done. No file that ships is red, so no other card could have been reassigned by this run's result.

One output file this repository's data names is not in the tree, so it was not measured:
`output/art_candidates_r18/cast/cells/ouranos_ow24_t2i_seed141_cell.png`, named in `data/sprite_redraw_queue.json`,
absent from disk. That is 1 name, the same 1 run 15 had, and section 6 asks gamedev the same question for the third run
in a row.

The far side measured 170 files, `155 asset, 15 output`, and the same verdict: `frame 9 pass 0 fail`, `asset 155 pass
0 fail`, `sheet 1 pass 5 fail`, `0 unmeasured`, `AUDIT_EXIT=0`, and its own synergy step printed `10 pair(s), 0 gated
failure(s), 2 advisory`. It also prints `146 output file(s) named by this repository's data are not in this tree, so
they were not measured`, against 26 PNGs on disk and 11 of those skipped by name. The five sheet reds it sees are a
subset of the local 20: `render2_demo_preview.png`, `sfx_preview_3x.png`, `title_ui_preview.png`,
`bg_battle_preview.png`, `env_ship_preview.png`. Its asset count and the local one agree to the file, 155 and 155, so
the five new assets travelled and pass on both hands.

## 4. Trend versus run 16 (measured 11 November 18:01 to 18:06 on card `t_e7488b50`, HEAD `95849a80`)

This section is run 17's trend, so its 632 and its E1 252 are run 17's figures. Run 18's trend against run 17 is
section 0.1 and section 0.2 of the run 18 revision: E1 252 to 223, everything else identical, and the total 632 to 603.
Run 19's trend against run 18 is section 0.1 to 0.3 here: 603 local and 380 Pine unchanged to the rule, every gated
class unchanged, one advisory sheet row minus 2 palette problems, and two rulers moved (section 0).

| Measure | Run 16 | Run 17 | Change, and what moved it |
| --- | --- | --- | --- |
| Palette entries | 10 | 10 | 0, `data/scene_palettes.json` still `d54e77413115b5d5...` |
| Palette problems, Pine | 380 (E4 245, E6 135) | 380 (E4 245, E6 135) | 0 |
| Palette problems, local | 632 | 632 | 0, and byte identical: same report size, same sha256 `b530d27335c622cd...` |
| Gated palette failures | 0 | 0 | 0, no entry carries `"gate": true` |
| Advisory palette failures, local | 3 | 3 | 0, the same three entries |
| Advisory palette failures, Pine | 2 plus 1 not measured | 2 plus 1 not measured | 0, the contact sheet is still the one the archive cannot see |
| Ship on the title ground (E4) | 245 | 245 | 0 |
| Title entry (E6) | 135 | 135 | 0 |
| Corridor contact sheet (E1) | 252 (set_member 14, sprite_tile 238) | 252, not measured on Pine | 0; 238 `sprite_tile` is still the only place R4 fires |
| Audit universe, local | 206 files (155 asset, 51 output) | 206 files (155 asset, 51 output) | 0 |
| Audit failing, local | 24 = 24 output, 0 gated | 24 = 24 output, 0 gated | 0, the same 24 paths at the same pixel counts |
| Frame class, local | 22 files, 22 pass (GATED) | 22 files, 22 pass (GATED) | 0 |
| Asset class, local | 155 files, 155 pass (GATED) | 155 files, 155 pass (GATED) | 0 |
| Verdict and exit, local | `PASS`, exit 0 | `PASS`, exit 0 | 0 |
| Audit universe, Pine | 170 files (155 asset, 15 output) | 170 files (155 asset, 15 output) | 0 |
| Audit failing, Pine | 5 failing (sheet 5) | 5 failing (sheet 5) | 0, the same five sheet paths |
| Output PNGs on disk, local | 252 | 253 | +1 by-product drawn since run 16 and skipped by name, so it lands in no class |
| Named output files missing, local | 1 | 1 | 0, still `ouranos_ow24_t2i_seed141_cell.png` |
| Output files named but not in the Pine tree | 142 | 144 | +2, the queue's rows still grow faster than the upload's tracked set |
| Runtime role colours | not re-run | not re-run | last measured state is run 15, `54 of 54 resolved, 30 distinct entries` |
| Art that ships red | 0 assets, 0 frames | 0 assets, 0 frames | 0, the store submission's own question, answered the same way |

Both tools, the art bible and both palette data files hash the same as run 16 (`bdcb0b6e...`, `8e384e06...`,
`02767323...`, `d54e7741...`, `2fba4fdd...`), so this table is a like for like repeat on a tree that moved from
`95849a80` plus 716 uncommitted paths to `8e58afbc` plus 875. Sixteen of the eighteen rows moved by zero, and the two
that moved are by-products outside every gated class. A flat run is the right result here: no art was redrawn for this
card, the rulers did not move, and the previous run's reds are still the same design question rather than a pixel that
somebody has to repaint.

## 5. Who fixes what

| What | Card | State | Owns |
| --- | --- | --- | --- |
| the 209 `sprite_tile` reds on `output/sprites_v2_sheet.png` | `t_a61c01b7` AUTO-SPRITE-NEXT (done, 11 November 17:38) regenerated the sheet; ruling `t_c93a983f` makes the row advisory | open as a question, not a card, section 6 | the DIALOGUE BUSTS band and the re-tiling it brought, on a file that ships nowhere |
| `game/sprites_src/env/ts_ship.png`, `background_area x3` | `t_4d5984b4` TS-SHIP-AREA | done, 0 on both hands | the 3 pixels |
| the 11 gated audit reds run 12 carried | `t_30746cd8` GATED-REDS-UNOWNED, rulings at `knowledge/GATED-REDS-2026-10-26.md` | done | the 2 repairs and the 9 deletions, with the measurement of each |
| the 54 runtime role colours | decided by `tools/check_runtime_palette.py`, recorded under `t_30746cd8` | PASS at run 15, 54 of 54, 30 distinct entries, not re-run since | the screen data every GML `draw_set_colour` call resolves through `data/palette.json` |
| the wordmark's `overlay_contrast 10` and cast `set_member 6`, the car's `set_member 3` | `t_758934a8` TS2-ART-A (done), ruled on `t_4f18c0ac` | done, no open card | the title layers; unchanged for six runs |
| the two `palette_count` frame rows (E4 213, E6 116) | none | advisory diagnostics | these say a ground is not designed on another scene's sets, which is what the rows exist to show |
| the 20 advisory sheets and 4 captures | the generator cards in section 3, all done | same 24 paths as run 16 | by-products of the generators, not art that ships |
| sailor_ow_v2 on the title ground (E4, 245) | none | diagnostic, the Q in section 6, open since run 12 | the design question, not a pixel to repaint |
| the 1 name in `data/sprite_redraw_queue.json` with no file on disk | none | unchanged at 1, the Q in section 6 | whoever owns the queue's rows; the file is `ouranos_ow24_t2i_seed141_cell.png` |
| the 5 assets added between runs 15 and 16 | their drawing cards, all done | PASS on both hands, still | the 4 god weapons and the title dither |

No fix card is raised by this run: nothing that ships is red, on either hand, and a flat repeat raises nothing new.
The E1 row is a by-product with a ruling that says advisory, so a fix card would override a ruling, and the chain of
command does not let this lane do that. `t_a1b3ad16`, the card this page was written on, owns this measurement and
nothing else.

## 6. Q: for gamedev

- `Q: output/sprites_v2_sheet.png measures 223 problems on the corridor entry, 209 of them sprite_tile (R4, at most 3 opaque colours in one 8x8 tile), a rule that measured 0 on this entry for fifteen runs before t_a61c01b7 regenerated the sheet on 11 November at 17:36. Either the DIALOGUE BUSTS band re-tiled the cast block so the boxes the gate crops no longer line up with whole sprites, or the new band carries 4 and 5 colour tiles. The first is a gate crop question, the second is a drawing question, and this lane can prove which with one box dump if gamedev wants it. Which one, and does the sheet row keep counting every run as advisory by t_c93a983f? Open since run 16, third run on this page.`
- `Q: the Pine sweep still cannot see output/sprites_v2_sheet.png, because the archive ships only tracked output files and the sheet is a by-product, which is why the Pine line reads 2 advisory instead of 3 and why the E1 row is not measured on the far side. Should pine_offload carry the named audit grounds and sprites even when they are by-products, so the two hands measure the same rows, or does the Pine sweep stay a check on shipped art only? Open since run 16, third run on this page.`
- `Q: E4 still measures 245, sailor_ow_v2 on output/nes_title_frame.png, and it is the largest single palette row in the project, but no screen in the game draws that pair and no card owns it. Either the game does put the sailor on the title ground at some point, in which case 245 problems sit on a shipped 256x240 screen and the row needs a card, or it never does and the entry should be retired from data/scene_palettes.json the way t_30746cd8 retired the nine mocks. Which one, and if it is a real screen, does the ground get designed on the ship's sets or does the sailor get its own? Open since run 12, sixth run on this page.`
- `Q: the 24 advisory reds are all contact sheets and window captures with no owner, and 20 of them are sheets that ship nowhere. Does the audit keep counting them every run, so the page shows 24 forever, or does each get an owner card the way the eleven gated reds did on t_30746cd8? tools/nes_audit_all.py already prints them apart from the gated classes since cba6ec0f, so either answer is a one line change on this page, but the choice is gamedev's.`
- `Q: data/sprite_redraw_queue.json still names one output file that is not on disk, output/art_candidates_r18/cast/cells/ouranos_ow24_t2i_seed141_cell.png, and the audit reports it as not in this tree rather than as unmeasured. It has been the only missing name for five runs. Retire the row, or regenerate the file so the next run measures it?`

## 7. What this run did not do, and why

- No second full pass on either tool over the same files. Card token rule 4: one pass per hand, and this is the first
  AUTO-PINE-CHECKS run of 13 November (the previous artifacts on disk are `offload-autochecks-v18a-0.json` and
  `offload-autochecks-v18b-0.json` from 12 November 09:16 and 09:19). The local pair is the other universe, 206 files
  against the archive's 170, not a repeat of it; the byte identical local report is a by-product of that, not a second
  measurement bought on purpose.
- `tools/check_runtime_palette.py` was not re-run. The tool and the colour data are unchanged and rule 4 says not to
  buy a repeat; the last state is run 15's `54 of 54 resolved, 30 distinct entries`.
- `tools/nes_composite_check.py` was not re-run. Nothing this run changed a frame that ships; the last measured state
  is run 11 section 6.
- The far side's `output/ps_auto19.json` stays on the Pine computer and came back with no artifact name, so section 2
  quotes the local JSON for rows and the job's `results_txt` for the Pine headline. The two hands agree on every row
  they share, which is what makes quoting the local one safe here.
- No art was drawn by this card and no tolerance moved, but a rule text DID move: `knowledge/ART-BIBLE.md` now hashes
  `3b73d28ec30fa8a2...` (commit `f7e2a7a1`, an amendment under RULE 0 at line 283), and `data/scene_palettes.json` now
  hashes `1ed0185b8ad4a4f5...` (commit `7f0b40b7`), while `tools/palette_synergy.py` still hashes `bdcb0b6e5066004e...`.
- The owner states in section 5 were not re-read on the board this run. No card was reopened between run 16 and now
  according to the page's own previous revision and the artifact timestamps, and the only state that would change the
  table is a new card on the sheet row or the E4 row, neither of which exists.
- The 36 local output files the Pine archive lacks were not listed one by one; the tool prints the count and the first
  six names, and section 3 carries the count.
- The note was attached with `kanban_attach` this run rather than by copy as in run 16, and the attachment row was read
  back with `kanban_attachments` to prove the board lists it.

## 8. Check list for run 19's card

| The card asks for | State |
| --- | --- |
| palette and NES checks on every frame and sprite, run through Pine | yes, section 1, two Pine jobs, both completed, each on its first upload attempt, with their JSON names, turn ids and cost lines |
| the Pine result JSON | yes, `offload-autochecks-v19a-0.json` (10 entries, 0 gated, 2 advisory, 1 not measured) and `offload-autochecks-v19b-0.json` (170 files, 5 failing, all sheet), both in `arananet/pine/data/results/` |
| every frame and sprite in the pass list, pass or fail | yes, section 2 for the ten entry rows plus the six sprite and frame rows, section 3 for all 206 audit files, 24 spelled out and 182 counted by class |
| the failing rule | yes, the rules column on every row, the per rule totals of the 632, and the E1 tile extent |
| the owner card | yes, the owner column, with the sheet row's ruling and the runtime colour row named |
| the trend versus the last run | yes, section 0.1 to 0.6 against run 18, read from this page's previous revision (`PALETTE-PASS-LIST.md.bak-2026-11-13-run18`), plus section 4's long table |
| the note attached to the card, not left in scratch | yes, this file lives under `knowledge/` in the project and its bytes are attached to `t_a1b3ad16`, listed by `kanban_attachments` |
