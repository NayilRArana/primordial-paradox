# JUDGE-PANEL 2026-11-13: what a judge would mark down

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
| Impact | 30 | 3 | 9.0 | No visible AI conversation or verdict with last three frames identical and talk turns only inferred. |
| Use of Meta AI tooling | 25 | 3 | 7.5 | No receipts, network line, or judged dialogue visible in frames though 21 calls logged with receipts. |
| Technical depth | 20 | 4 | 8.0 | 768x720 3x NES frame renders title crawl and quay but no walk motion and no footstep cue. |
| Demo | 25 | 2 | 5.0 | Measured 73.5s versus planned 180s with 2 of 6 frames over 90 percent one colour and no captions. |

Weighted total: **29.5 of 100** (4 of the 4 criteria scored).

Computed as score / 10 * weight for each criterion, by this tool and not by the model, so the total can be reproduced from the table above.

## The top five fixes, each a card body ready to paste

### Fix 1: Rebuild full 180s captioned demo video to planned shot table

- lane: builder
- priority: 93 (the panel's order, so fix 1 is dispatched first)
- criterion it raises: Demo
- body file: `output/judge_cards/2026-11-13/fix-01.md`
- paths the body names that are not in this repository at that place: `output/demo/nightly-2026-11-12.mp4`. The body is a direction, not a location: find the real file before editing anything.

Body, as the file holds it:

```text
Edit data/slice.json to restore six shots S1 to S6 totaling 180 seconds with one caption per shot as in the script. Re run the builder capture to output/demo/nightly-2026-11-12.mp4 and confirm duration with ffprobe. A judge will see a 3 minute video that runs title to Percy ending with readable captions instead of a 73 second cut.
```

Paste:

```text
hermes kanban --board nayil-ops create --created-by judge-panel --assignee builder --priority 93 --body-file "D:\AI Agent Automations\Shared\projects\primordial-paradox\output\judge_cards\2026-11-13\fix-01.md" "Rebuild full 180s captioned demo video to planned shot table"
```

### Fix 2: Show Morgan live verdict inside NES dialogue box on camera

- lane: gamedev
- priority: 91 (the panel's order, so fix 1 is dispatched first)
- criterion it raises: Impact
- body file: `output/judge_cards/2026-11-13/fix-02.md`

Body, as the file holds it:

```text
Edit the morgan scene dialogue code to request a live verdict from the local AI bridge and render the returned text inside the NES text box. Keep the prompt under the 2408 system chars budget logged in meta_receipts.jsonl. A judge will see the player line judged on screen in S4 to S5 and hear the verdict without narration explaining it.
```

Paste:

```text
hermes kanban --board nayil-ops create --created-by judge-panel --assignee gamedev --priority 91 --body-file "D:\AI Agent Automations\Shared\projects\primordial-paradox\output\judge_cards\2026-11-13\fix-02.md" "Show Morgan live verdict inside NES dialogue box on camera"
```

### Fix 3: Fix quay walk right movement and restore footstep audio cue

- lane: gamedev
- priority: 90 (the panel's order, so fix 1 is dispatched first)
- criterion it raises: Technical depth
- body file: `output/judge_cards/2026-11-13/fix-03.md`

Body, as the file holds it:

```text
Fix the quay player controller so Right input leaves the idle gate and triggers the walk animation and footstep sample. Verify in the verify file that footstep cues occur during the quay and morgan route steps. A judge will see the sprite cross Town Quay in S3 to S4 and hear steps instead of three identical still frames.
```

Paste:

```text
hermes kanban --board nayil-ops create --created-by judge-panel --assignee gamedev --priority 90 --body-file "D:\AI Agent Automations\Shared\projects\primordial-paradox\output\judge_cards\2026-11-13\fix-03.md" "Fix quay walk right movement and restore footstep audio cue"
```

### Fix 4: Overlay bake receipts and network line during S5 judgement

- lane: assistant
- priority: 88 (the panel's order, so fix 1 is dispatched first)
- criterion it raises: Use of Meta AI tooling
- body file: `output/judge_cards/2026-11-13/fix-04.md`
- paths the body names that are not in this repository at that place: `data/receipts/meta_receipts.json`. The body is a direction, not a location: find the real file before editing anything.

Body, as the file holds it:

```text
Update the morgan overlay code to draw three bake receipts and the network status line during S5 from data/receipts/meta_receipts.jsonl. Show model_calls 21 and live_share 52.4 percent as small plates above the dialogue box. A judge will see measured proof in the video that a Meta model answered inside hardware limits.
```

Paste:

```text
hermes kanban --board nayil-ops create --created-by judge-panel --assignee assistant --priority 88 --body-file "D:\AI Agent Automations\Shared\projects\primordial-paradox\output\judge_cards\2026-11-13\fix-04.md" "Overlay bake receipts and network line during S5 judgement"
```

### Fix 5: Record voice question to Percy with on screen answer and ending

- lane: assistant
- priority: 86 (the panel's order, so fix 1 is dispatched first)
- criterion it raises: Impact
- body file: `output/judge_cards/2026-11-13/fix-05.md`

Body, as the file holds it:

```text
Add a player microphone turn in the percy scene that sends one spoken question to the bridge and shows the answer and ending on screen. Log the turn so talk_turns_onscreen grows beyond 3 in the next capture. A judge will see talking win the encounter in S6 with before and after text instead of a static field.
```

Paste:

```text
hermes kanban --board nayil-ops create --created-by judge-panel --assignee assistant --priority 86 --body-file "D:\AI Agent Automations\Shared\projects\primordial-paradox\output\judge_cards\2026-11-13\fix-05.md" "Record voice question to Percy with on screen answer and ending"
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
- The nightly log's own last row, verbatim: 2026-11-12 (nightly run, 20:10, card t_0dc964b7) | repo HEAD 7f0b40b7 on master, tree dirty with other lanes' work (928 changed paths) | NO VIDEO: output/demo/nightly-2026-11-12.mp4 was NOT RECORDED | check_data PASS (exit 0, "check_data: all files pass") | check_cleanroom PASS (exit 0, 898 files scanned for 26 names and 12 phrases, 48 GML modules, 0 awaiting review, 6 downloaded map file(s) skipped, 242 OSM place name(s) exempt in 2 generated geography card(s); no study reference, no foreign name, no foreign phrase, every module reviewed) | play_demo NOT MEASURED (exit 4, the idle gate held the launch the whole 900 s and then refused: codex.exe was running and presses keys and moves the mouse itself, so the 120 s of quiet cannot happen while it runs; the gate's last words are that the input was 3630 s old and is not Nayil at the keyboard; no new take exists and no older nightly file was
- The frames are stills from an h264 capture, so their colour counts include the encoder's own colours and are not a PPU palette measurement; this panel judges what the frames show, not legal 2C02 colours.

The model's impression is not in this section and does not outrank it. Where the two disagree, these numbers win.

## The script excerpt it judged against

From `knowledge/DEMO-SCRIPT.md`, verbatim:

```text
| Shot | Clock | Seconds | Steps | Route step (`data/slice.json`) | The claim it proves | What is drawn over the frame |
| --- | --- | --- | --- | --- | --- | --- |
| S1 | 0:00.00 to 0:16.00 | 16.00 | 960 | `title` | "whether it works", and "AI that obeys hardware limits" | one caption |
| S2 | 0:16.00 to 0:29.00 | 13.00 | 780 | `crawl` | "Kronos and Zeus reincarnated on the M3" | one caption |
| S3 | 0:29.00 to 0:39.00 | 10.00 | 600 | `quay` | the hurricane, and the block it lands on | one caption |
| S4 | 0:39.00 to 1:18.00 | 39.00 | 2,340 | `quay`, then `morgan` | the wind is the only gate, and Morgan offers three answers | one caption |
| S5 | 1:18.00 to 1:50.00 | 32.00 | 1,920 | `morgan` | "the person judging your line is a Meta model answering inside a NES text box", and the quay's own saves | one caption, three bake receipts, the network line |
| S6 | 1:50.00 to 3:00.00 | 70.00 | 4,200 | `percy` | "the other is won by talking", and the one ending the game now has | one caption |
makes no decision. Every shot names what is on screen, what the player inputs, what the music does, what the caption
shows and this file governs only its shape: the total length, six shots, one caption and one claim per shot, and
1. If the re-bake in Q1 has not landed, S5 draws its caption and its box and no plate. The shot still times to
Caption, verbatim: `Cold boot to menu takes 14 seconds. CONTINUE is dim, because nothing is saved yet.`
Caption, verbatim: `The crawl runs 1,238 steps. Hold confirm to read it faster; no page is skipped.`
Caption, verbatim: `Town Quay in the hurricane. The storm runs on its own seeded clock, 8 step flashes over a real Southampton block.`
```

## Cost

- tokens reported by the API: 6477 in / 6162 out
- calls: 1 (one request carrying all 6 frames, plus 0 refused model(s))
- billed: this call ran on the Meta Model API and is charged to the team's credits, so it is not free and the token count above is the spend's shape.
- recorded for replay: the answer is in `data\ai_cache` (meta_client record mode), so the same panel can be played with `PP_AI_MODE=replay` and no key.
- the ledger row is in `data\eye_ledger.csv` with role `judge-panel`, and that row is what the tool's own 2 calls a day ceiling counts.

## Across nights

| date, run | model | impact | meta | depth | demo | points | video |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2026-10-26T18:33:57Z | gemini-3.5-flash-lite | 5 | 4 | 7 | 3 | 46.5 | output/demo/nightly-2026-10-26.mp4 |
| 2026-10-26T18:36:48Z | gemini-3.5-flash-lite | 4 | 3 | 7 | 3 | 41.0 | output/demo/nightly-2026-10-26.mp4 |
| 2026-10-26T18:40:32Z | gemini-3.5-flash-lite | 4 | 3 | 6 | 3 | 39.0 | output/demo/nightly-2026-10-26.mp4 |
| 2026-10-27T00:34:49Z | muse-spark-1.3 | 2 | 2 | 3 | 2 | 22.0 | output/demo/nightly-2026-10-26.mp4 |
| 2026-10-31T04:23:36Z | muse-spark-1.3 | 2 | 3 | 4 | 2 | 26.5 | output/demo/nightly-2026-10-26.mp4 |
| 2026-11-12T05:15:06Z | muse-spark-1.3 | 2 | 3 | 4 | 2 | 26.5 | output/demo/nightly-2026-10-26.mp4 |
| 2026-11-13T05:09:48Z | muse-spark-1.3 | 3 | 3 | 4 | 2 | 29.5 | output/demo/nightly-2026-10-26.mp4 |

The ledger behind this table is `output/judge_panel_ledger.csv`, one row per run.
**The model changed inside this table (gemini-3.5-flash-lite, muse-spark-1.3).** A panel score is comparable across nights only when the same model answered: a change comes from a free-tier daily cap on the Gemini chain or from the team switching the judge model, and a different model scores the same capture differently. Read the direction only where the model column matches, and read a change of model as a change of instrument.
**The same capture on the same model scored 46.5, 41.0, 39.0 (a spread of 7.5 points).** That spread is this instrument's own noise on one night, so a single run's total is not a trend: compare the direction across several nights, and treat a move smaller than about 8 points as no move at all.
**The same capture on the same model scored 22.0, 26.5, 26.5, 29.5 (a spread of 7.5 points).** That spread is this instrument's own noise on one night, so a single run's total is not a trend: compare the direction across several nights, and treat a move smaller than about 8 points as no move at all.

## Sources

- judging weights and the deadline: `../arananet/meta-hackathon/WIN-PLAN-2026-10-26.md` line 3, read 2026-10-26
- the judge model, the inbox and the cache rule: manager comment on card t_70840bce, 2026-10-26 17:15
- the Meta API shape, its record and replay modes: `tools/meta_client.py` header, read 2026-10-26
- the three minute demo and its six shots: `knowledge/DEMO-SCRIPT.md` sections 1 and 2, read 2026-10-26
- free tier ceiling of 20 requests per project per model per day: `tools/eye_critic.py` header, measured 2026-10-22
- model rotation on a per day refusal: `tools/eye_drive.py`, measured 2026-10-24
- the capture's own numbers: `output/demo/nightly-2026-10-26_verify.json`
