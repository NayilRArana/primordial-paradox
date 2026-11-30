# JUDGE-PANEL 2026-10-31: what a judge would mark down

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
| Impact | 30 | 2 | 6.0 | No TALK verdict or player choice is visible in any frame, so the only models make possible moment never appears. |
| Use of Meta AI tooling | 25 | 3 | 7.5 | Receipts list 21 calls with 52.4 percent live, but frames show zero captions, bake rows or textbox verdicts. |
| Technical depth | 20 | 4 | 8.0 | Cleanroom PASS and 156 bridge receipts suggest pipeline, but last three frames identical and no footstep cue. |
| Demo | 25 | 2 | 5.0 | Measured 73.483s is 106.5s short of 180s with 2 of 6 frames mostly one colour and no shareable story. |

Weighted total: **26.5 of 100** (4 of the 4 criteria scored).

Computed as score / 10 * weight for each criterion, by this tool and not by the model, so the total can be reproduced from the table above.

## The top five fixes, each a card body ready to paste

### Fix 1: Restore Right walk and footsteps past Town Quay gate

- lane: gamedev
- priority: 93 (the panel's order, so fix 1 is dispatched first)
- criterion it raises: Demo
- body file: `output/judge_cards/2026-10-31/fix-01.md`

Body, as the file holds it:

```text
Fix the Town Quay walk room input routing in the GameMaker player object so Right presses advance the sprite and trigger the footstep cue that was logged as missing. Verify with play_demo until the 42.9s field scrolls instead of freezing. A judge will see continuous walking after 0:43 into the gate checkpoint instead of three identical frames.
```

Paste:

```text
hermes kanban --board nayil-ops create --created-by judge-panel --assignee gamedev --priority 93 --body-file "D:\AI Agent Automations\Shared\projects\primordial-paradox\output\judge_cards\2026-10-31\fix-01.md" "Restore Right walk and footsteps past Town Quay gate"
```

### Fix 2: Draw live Meta TALK verdict in NES textbox with receipt

- lane: assistant
- priority: 91 (the panel's order, so fix 1 is dispatched first)
- criterion it raises: Use of Meta AI tooling
- body file: `output/judge_cards/2026-10-31/fix-02.md`
- paths the body names that are not in this repository at that place: `data/receipts/meta_receipts.json`. The body is a direction, not a location: find the real file before editing anything.

Body, as the file holds it:

```text
Add a NES textbox draw in the dock office TALK fight scene that prints the live row text from data/receipts/meta_receipts.jsonl with its receipt id in small text. Keep fallback text labeled as fallback when offline. A judge will see a person judging the line inside a NES box with a visible verdict in S5.
```

Paste:

```text
hermes kanban --board nayil-ops create --created-by judge-panel --assignee assistant --priority 91 --body-file "D:\AI Agent Automations\Shared\projects\primordial-paradox\output\judge_cards\2026-10-31\fix-02.md" "Draw live Meta TALK verdict in NES textbox with receipt"
```

### Fix 3: Overlay script captions and bake rows on every shot

- lane: builder
- priority: 90 (the panel's order, so fix 1 is dispatched first)
- criterion it raises: Demo
- body file: `output/judge_cards/2026-10-31/fix-03.md`

Body, as the file holds it:

```text
Update the builder overlay step to burn one script caption over S1 through S4 and the bake row plus network line over S5 and S6 exactly as the shot table requires. Read captions from the demo script so they type with text blips. A judge will see explanatory text on every shot instead of clean gameplay.
```

Paste:

```text
hermes kanban --board nayil-ops create --created-by judge-panel --assignee builder --priority 90 --body-file "D:\AI Agent Automations\Shared\projects\primordial-paradox\output\judge_cards\2026-10-31\fix-03.md" "Overlay script captions and bake rows on every shot"
```

### Fix 4: Record full 180 second take through game over

- lane: testing
- priority: 88 (the panel's order, so fix 1 is dispatched first)
- criterion it raises: Impact
- body file: `output/judge_cards/2026-10-31/fix-04.md`

Body, as the file holds it:

```text
Change testing play_demo to record the full 180 second route from title attract through first fight, TALK fight, ship log save and game over without early stop. Fix the idle gate refusal that left nightly 2026-10-30 with NO VIDEO. A judge will see Meta shot 1 and Meta shot 2 offline instead of ending at 73.5s.
```

Paste:

```text
hermes kanban --board nayil-ops create --created-by judge-panel --assignee testing --priority 88 --body-file "D:\AI Agent Automations\Shared\projects\primordial-paradox\output\judge_cards\2026-10-31\fix-04.md" "Record full 180 second take through game over"
```

### Fix 5: Add opening title card explaining Meta on NES premise

- lane: builder
- priority: 86 (the panel's order, so fix 1 is dispatched first)
- criterion it raises: Demo
- body file: `output/judge_cards/2026-10-31/fix-05.md`

Body, as the file holds it:

```text
Add a five second opening card in the builder video assembly that states the premise, the Meta model judge, and the NES limits. Use the title attract scene plus cold boot caption about CONTINUE being dim. A judge will understand what to watch for and want to share the clip.
```

Paste:

```text
hermes kanban --board nayil-ops create --created-by judge-panel --assignee builder --priority 86 --body-file "D:\AI Agent Automations\Shared\projects\primordial-paradox\output\judge_cards\2026-10-31\fix-05.md" "Add opening title card explaining Meta on NES premise"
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
- The nightly log's own last row, verbatim: 2026-10-30 | 132aadbd (repo HEAD d34209e4) | NO VIDEO: output/demo/nightly-2026-10-30.mp4 was NOT RECORDED | check_data PASS (exit 0, "check_data: all files pass") | check_cleanroom PASS (exit 0, 865 files scanned for 26 names and 12 phrases, 45 GML modules, 0 awaiting review, no study reference and no foreign name or phrase) | play_demo NOT MEASURED (exit 4, the idle gate refused before anything was opened or deleted: a desktop automation is running, codex-computer-use-swift.exe and codex.exe, and tasklist /v names the swift one's window "ChatGPT is using your computer. Esc to cancel", so a window opened now would be covered mid take; the previous nightly file was left untouched and no new take exists) | ffprobe NOT RUN (no file to measure; there is no output/demo/nightly-2026-10-30.mp4 on disk) | play_demo --check FAIL (exit 1, "the file is missing or empty" for output/demo/run_002.mp4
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

- tokens reported by the API: 6517 in / 6977 out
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

The ledger behind this table is `output/judge_panel_ledger.csv`, one row per run.
**The model changed inside this table (gemini-3.5-flash, gemini-3.5-flash-lite, muse-spark-1.3).** A panel score is comparable across nights only when the same model answered: a change comes from a free-tier daily cap on the Gemini chain or from the team switching the judge model, and a different model scores the same capture differently. Read the direction only where the model column matches, and read a change of model as a change of instrument.
**The same capture on the same model scored 46.5, 41.0, 39.0 (a spread of 7.5 points).** That spread is this instrument's own noise on one night, so a single run's total is not a trend: compare the direction across several nights, and treat a move smaller than about 8 points as no move at all.
**The same capture on the same model scored 22.0, 26.5 (a spread of 4.5 points).** That spread is this instrument's own noise on one night, so a single run's total is not a trend: compare the direction across several nights, and treat a move smaller than about 4 points as no move at all.

## Sources

- judging weights and the deadline: `../arananet/meta-hackathon/WIN-PLAN-2026-10-26.md` line 3, read 2026-10-26
- the judge model, the inbox and the cache rule: manager comment on card t_70840bce, 2026-10-26 17:15
- the Meta API shape, its record and replay modes: `tools/meta_client.py` header, read 2026-10-26
- the three minute demo and its six shots: `knowledge/DEMO-SCRIPT.md` sections 1 and 2, read 2026-10-26
- free tier ceiling of 20 requests per project per model per day: `tools/eye_critic.py` header, measured 2026-10-22
- model rotation on a per day refusal: `tools/eye_drive.py`, measured 2026-10-24
- the capture's own numbers: `output/demo/nightly-2026-10-26_verify.json`
