# JUDGE-PANEL 2026-11-12: what a judge would mark down

Card t_70840bce (W4 JUDGE-PANEL), testing lane. Rubric from
`../arananet/meta-hackathon/WIN-PLAN-2026-10-26.md` line 3: Impact 30, Use of Meta AI
tooling 25, Technical depth 20, Demo 25. Submission Nov 4, 9 PM ET.

## The run

- tool: `tools\judge_panel.py`, which sends through `tools\eye_critic.py` (`post_generate`, `RateGate`, `inline_part`, `redact`) and reads the key through `tools\eye_drive.py`'s loader or this tool's Meta loader; neither transport was reimplemented here.
- backend: meta, which hands the same payload to `tools\meta_client.py` and records the answer in `data\ai_cache`
- video judged: `output/demo/nightly-2026-10-26.mp4`
- frames: 6, taken at 6.1 s, 18.4 s, 30.6 s, 42.9 s, 55.1 s, 67.4 s, kept in `output/judge_frames`
- model chain, in order: `muse-spark-1.3`; the judge model is muse-spark-1.3 on the Meta Model API, set by the manager on 2026-10-26 17:15, and it is the only model in this chain: a billed API does not hand out a per-model free tier to walk, so a refusal from it is reported rather than walked past
- model that answered: `muse-spark-1.3`
- attempts in this run: muse-spark-1.3 answered
- credential: user environment (META_API_KEY), never printed and never written to this file
- the five drafts are also appended to `../arananet/manager/inbox/director.md` for the manager
- warning: Warning: the panel is a rough critic. It sees six still frames from a video, not the video, it cannot hear the audio, it cannot read the repository and it cannot know what the judges value beyond the four weights quoted here. Where a panel sentence disagrees with a measured number in this file, the measured number wins. Treat the scores as a prompt for the team's own judgement, not as a verdict.

## The score card

| criterion | weight | score | points | one reason |
| --- | --- | --- | --- | --- |
| Impact | 30 | 2 | 6.0 | No TALK interaction or verdict is visible and last three frames are identical frozen walk so player care claim is unproven. |
| Use of Meta AI tooling | 25 | 3 | 7.5 | Receipts list 21 calls with 52.4 percent live but frames show no textbox verdict, bake row or caption so no real work is visible. |
| Technical depth | 20 | 4 | 8.0 | Stills cannot prove PPU enforcement and log shows dirty tree with 881 paths plus failed Right walk input. |
| Demo | 25 | 2 | 5.0 | 73.5s capture is 106.5s short of 180s, 2 of 6 frames are 90 percent one colour and last three are identical with no captions. |

Weighted total: **26.5 of 100** (4 of the 4 criteria scored).

Computed as score / 10 * weight for each criterion, by this tool and not by the model, so the total can be reproduced from the table above.

### Where the panel's words disagree with a measured number

- the panel reads the picture as blank or frozen; measured, 2 of 6 sampled frames are one colour over 90 percent (18.4 s, 30.6 s), and the other 4 are lit, so a sentence about the whole capture being static is stronger than the sample supports.

The score beside a sentence like this still stands as the panel's judgement. The measured number is what a reader should act on.

## The top five fixes, each a card body ready to paste

### Fix 1: Unstick S5 walk so Right input reaches the dock office

- lane: gamedev
- priority: 93 (the panel's order, so fix 1 is dispatched first)
- criterion it raises: Demo
- body file: `output/judge_cards/2026-11-12/fix-01.md`

Body, as the file holds it:

```text
Fix the S5 walk scene from Town Quay to the dock office so Right input moves the player sprite and restores the footstep cue that was missing in this capture. Update the input routing and walk script that left the 42.9s, 55.1s and 67.4s frames identical. A judge will see the sprite advance across frames in the video and hear footsteps before the boarding pass.
```

Paste:

```text
hermes kanban --board nayil-ops create --created-by judge-panel --assignee gamedev --priority 93 --body-file "D:\AI Agent Automations\Shared\projects\primordial-paradox\output\judge_cards\2026-11-12\fix-01.md" "Unstick S5 walk so Right input reaches the dock office"
```

### Fix 2: Show live Meta TALK verdict inside the NES textbox

- lane: assistant
- priority: 91 (the panel's order, so fix 1 is dispatched first)
- criterion it raises: Impact
- body file: `output/judge_cards/2026-11-12/fix-02.md`

Body, as the file holds it:

```text
Wire the first TALK fight in S6 to the local AI bridge so a live Meta model verdict types into the NES textbox within hardware limits. Keep the bake row with receipt rcpt-a505930564032c7c visible alongside the 2408 char system prompt summary. A judge will see a player line judged on screen in the video and read the verdict without being told what to see.
```

Paste:

```text
hermes kanban --board nayil-ops create --created-by judge-panel --assignee assistant --priority 91 --body-file "D:\AI Agent Automations\Shared\projects\primordial-paradox\output\judge_cards\2026-11-12\fix-02.md" "Show live Meta TALK verdict inside the NES textbox"
```

### Fix 3: Rebuild 180 second cut with burned in captions and bake rows

- lane: builder
- priority: 90 (the panel's order, so fix 1 is dispatched first)
- criterion it raises: Demo
- body file: `output/judge_cards/2026-11-12/fix-03.md`
- paths the body names that are not in this repository at that place: `output/demo/nightly-2026-11-11.mp4`. The body is a direction, not a location: find the real file before editing anything.

Body, as the file holds it:

```text
Rebuild output/demo/nightly-2026-11-11.mp4 to the full 180 second shot table S1 to S6 with the six verbatim captions burned in and the bake rows and network line drawn over S5 and S6. Render at the judged cadence and verify 180 seconds with audio before upload. A judge will follow title to crawl to drive to gate to walk to fights in the video and can share it without explanation.
```

Paste:

```text
hermes kanban --board nayil-ops create --created-by judge-panel --assignee builder --priority 90 --body-file "D:\AI Agent Automations\Shared\projects\primordial-paradox\output\judge_cards\2026-11-12\fix-03.md" "Rebuild 180 second cut with burned in captions and bake rows"
```

### Fix 4: Stage offline fallback fight with network down proof on screen

- lane: testing
- priority: 88 (the panel's order, so fix 1 is dispatched first)
- criterion it raises: Use of Meta AI tooling
- body file: `output/judge_cards/2026-11-12/fix-04.md`
- paths the body names that are not in this repository at that place: `data/receipts/meta_receipts.json`. The body is a direction, not a location: find the real file before editing anything.

Body, as the file holds it:

```text
Stage the S6 offline shot with networking forced down so the game uses cached fallback rows from the 10 computed rows and shows the network line on screen. Log the result in data/receipts/meta_receipts.jsonl with measured versus computed labels preserved. A judge will see three bake rows plus the network line in the video while the fight still resolves.
```

Paste:

```text
hermes kanban --board nayil-ops create --created-by judge-panel --assignee testing --priority 88 --body-file "D:\AI Agent Automations\Shared\projects\primordial-paradox\output\judge_cards\2026-11-12\fix-04.md" "Stage offline fallback fight with network down proof on screen"
```

### Fix 5: Publish README limits page and clean tree to prove NES hardware fit

- lane: audit
- priority: 86 (the panel's order, so fix 1 is dispatched first)
- criterion it raises: Technical depth
- body file: `output/judge_cards/2026-11-12/fix-05.md`

Body, as the file holds it:

```text
Add a README section that documents NES limits enforcement in code with engine module paths and how to check check_data and check_cleanroom passes. Clean the repo from HEAD 402643c7 with 881 dirty paths to a reviewable tree and exempt only generated geography cards. A judge will read the limits proof in the README and see the corresponding engine and receipt files in the repo.
```

Paste:

```text
hermes kanban --board nayil-ops create --created-by judge-panel --assignee audit --priority 86 --body-file "D:\AI Agent Automations\Shared\projects\primordial-paradox\output\judge_cards\2026-11-12\fix-05.md" "Publish README limits page and clean tree to prove NES hardware fit"
```

This tool creates no cards. Five bodies are written and the command above is the whole of what a card needs, so the limit of five a night cannot be broken by running it twice: a second run writes the same five files again and creates nothing.

## What the panel was shown, measured

- Measured duration: 73.483 s. The demo the script plans is 180 s (three minutes), so this capture is 106.5 s short of the judged length.
- Measured stream: 768 x 720, 60.0 fps, codec h264, which is 3x the 256 x 240 frame.
- Frames shown to the panel: 6, taken at 6.1 s, 18.4 s, 30.6 s, 42.9 s, 55.1 s, 67.4 s.
- Measured: 2 of the 6 frames are one colour over at least 90 percent of the picture (18.4 s, 30.6 s), which reads as a fade or a black screen.
- From the capture's own verify file: the run planned 71.0 s and recorded 73.5 s; audio is present.
- Labelled Meta number: meta.model_calls is 21, labelled measured, receipt rcpt-a505930564032c7c.
- Labelled Meta number: meta.rows is 21, labelled measured, receipt rcpt-228a2b86d113360e.
- Labelled Meta number: meta.live_rows is 11, labelled measured, receipt rcpt-d207989303deff10.
- Labelled Meta number: meta.fallback_rows is 10, labelled computed, receipt rcpt-a25d011c60f7d140.
- Labelled Meta number: meta.system_chars is 2408, labelled measured, receipt rcpt-f3f7be8c49be6e61.
- Labelled Meta number: meta.live_share_pct is 52.4, labelled computed, receipt rcpt-d5160e529fdadb8f.
- Labelled Meta number: meta.bridge_receipts is 156, labelled measured, receipt rcpt-e9fa4dfc6a87d43f.
- Labelled Meta number: meta.talk_turns_onscreen is 3, labelled inferred, receipt rcpt-f98665d451714d27.
- Every Meta number above carries one of three labels (measured, computed or inferred) and a receipt in data/receipts/meta_receipts.jsonl, so no Meta number in this capture is a number a reader has to take on trust.
- Recorded failure in that run: the game played no footstep cue, so the Right presses did not reach the walk.
- The nightly log's own last row, verbatim: 2026-11-11 (nightly run 2, 20:01, card t_a990b663) | repo HEAD 402643c7 on master, tree dirty with other lanes' work (881 changed paths) | NO VIDEO: output/demo/nightly-2026-11-11.mp4 was NOT RECORDED | check_data PASS (exit 0, "check_data: all files pass") | check_cleanroom PASS (exit 0, 897 files scanned for 26 names and 12 phrases, 48 GML modules, 0 awaiting review, 6 downloaded map file(s) skipped, 242 OSM place name(s) exempt in 2 generated geography card(s); no study reference, no foreign name, no foreign phrase) | play_demo NOT MEASURED (no exit code: codex.exe pid 21864 was driving the desktop, the gate logged "a desktop automation is driving the keyboard and mouse (codex.exe), which keeps the input clock reset" and had reached 123 s of 900 s when this worker stopped it to stay inside the card's 2700 s runtime, so there is no refusal code and no new take; no older nightly file wa
- The frames are stills from an h264 capture, so their colour counts include the encoder's own colours and are not a PPU palette measurement; this panel judges what the frames show, not legal 2C02 colours.

The model's impression is not in this section and does not outrank it. Where the two disagree, these numbers win.

## The script excerpt it judged against

From `knowledge/DEMO-SCRIPT.md`, verbatim:

```text
| Shot | Clock | Seconds | Steps | Route step (ROADMAP section 0) | The claim it proves | What is drawn over the frame |
| --- | --- | --- | --- | --- | --- | --- |
| S1 | 0:00.00 to 0:16.00 | 16.00 | 960 | title attract, PRESS START, NEW GAME | "whether it works", and "AI that obeys hardware limits" | one caption |
| S2 | 0:16.00 to 0:29.00 | 13.00 | 780 | the crawl | "Kronos and Zeus reincarnated on the M3" | one caption |
| S3 | 0:29.00 to 0:39.03 | 10.03 | 602 | the drive, one shot, with a gantry sign | "an NES-faithful night drive" | one caption |
| S4 | 0:39.03 to 1:19.03 | 40.00 | 2,400 | arrival at Town Quay, the gate checkpoint and its three option choice | the block is a real street; the gate cannot be failed | one caption |
| S5 | 1:19.03 to 1:53.03 | 34.00 | 2,040 | the walk to the dock office, the boarding pass, the boarding | "the person judging your line is a Meta model answering inside a NES text box" (Meta shot 1) | caption plus the bake row |
| S6 | 1:53.03 to 3:00.00 | 66.97 | 4,018 | the first fight, the TALK fight, the ship's log save, the game over | "One is won with a single command. The other is won by talking", and the bake on a dead network (Meta shot 2, the offline shot) | caption plus three bake rows plus the network line |
makes no decision. Every shot names what is on screen, what the player inputs, what the music does, what the caption
Caption, verbatim: `Cold boot to menu takes 14 seconds. CONTINUE is dim, because nothing is saved yet.`
Caption, verbatim: `The crawl runs 1,238 steps. Hold confirm to read it faster; no page is skipped.`
Input: confirm once at 0:35.00, which closes the one caption.
Music: `title_theme` plus `car_engine_loop` from the fade in, plus text blips while the caption types, which is the
Caption, verbatim: `One of twelve drive shots. The sign counts down, and the cut lands on a bar of the waltz.`
```

## Cost

- tokens reported by the API: 6520 in / 10510 out
- calls: 1 (one request carrying all 6 frames, plus 0 refused model(s))
- billed: this call ran on the Meta Model API and is charged to the team's credits, so it is not free and the token count above is the spend's shape.
- recorded for replay: the answer is in `data\ai_cache` (meta_client record mode), so the same panel can be played with `PP_AI_MODE=replay` and no key.
- the ledger row is in `data\eye_ledger.csv` with role `judge-panel`, and that row is what the tool's own 2 calls a day ceiling counts.

## Across nights

| date, run | model | impact | meta | depth | demo | points | video |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2026-10-26T18:29:34Z | gemini-3.5-flash | 2 | 1 | 4 | 1 | 19.0 | output/demo/nightly-2026-10-26.mp4 |
| 2026-10-26T18:33:57Z | gemini-3.5-flash-lite | 5 | 4 | 7 | 3 | 46.5 | output/demo/nightly-2026-10-26.mp4 |
| 2026-10-26T18:36:48Z | gemini-3.5-flash-lite | 4 | 3 | 7 | 3 | 41.0 | output/demo/nightly-2026-10-26.mp4 |
| 2026-10-26T18:40:32Z | gemini-3.5-flash-lite | 4 | 3 | 6 | 3 | 39.0 | output/demo/nightly-2026-10-26.mp4 |
| 2026-10-27T00:34:49Z | muse-spark-1.3 | 2 | 2 | 3 | 2 | 22.0 | output/demo/nightly-2026-10-26.mp4 |
| 2026-10-31T04:23:36Z | muse-spark-1.3 | 2 | 3 | 4 | 2 | 26.5 | output/demo/nightly-2026-10-26.mp4 |
| 2026-11-12T05:15:06Z | muse-spark-1.3 | 2 | 3 | 4 | 2 | 26.5 | output/demo/nightly-2026-10-26.mp4 |

The ledger behind this table is `output/judge_panel_ledger.csv`, one row per run.
**The model changed inside this table (gemini-3.5-flash, gemini-3.5-flash-lite, muse-spark-1.3).** A panel score is comparable across nights only when the same model answered: a change comes from a free-tier daily cap on the Gemini chain or from the team switching the judge model, and a different model scores the same capture differently. Read the direction only where the model column matches, and read a change of model as a change of instrument.
**The same capture on the same model scored 46.5, 41.0, 39.0 (a spread of 7.5 points).** That spread is this instrument's own noise on one night, so a single run's total is not a trend: compare the direction across several nights, and treat a move smaller than about 8 points as no move at all.
**The same capture on the same model scored 22.0, 26.5, 26.5 (a spread of 4.5 points).** That spread is this instrument's own noise on one night, so a single run's total is not a trend: compare the direction across several nights, and treat a move smaller than about 4 points as no move at all.

## Sources

- judging weights and the deadline: `../arananet/meta-hackathon/WIN-PLAN-2026-10-26.md` line 3, read 2026-10-26
- the judge model, the inbox and the cache rule: manager comment on card t_70840bce, 2026-10-26 17:15
- the Meta API shape, its record and replay modes: `tools/meta_client.py` header, read 2026-10-26
- the three minute demo and its six shots: `knowledge/DEMO-SCRIPT.md` sections 1 and 2, read 2026-10-26
- free tier ceiling of 20 requests per project per model per day: `tools/eye_critic.py` header, measured 2026-10-22
- model rotation on a per day refusal: `tools/eye_drive.py`, measured 2026-10-24
- the capture's own numbers: `output/demo/nightly-2026-10-26_verify.json`
