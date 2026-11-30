# JUDGE-PANEL 2026-11-15: what a judge would mark down

Card t_70840bce (W4 JUDGE-PANEL), testing lane. Rubric from
`../arananet/meta-hackathon/WIN-PLAN-2026-10-26.md` line 3: Impact 30, Use of Meta AI
tooling 25, Technical depth 20, Demo 25. Submission Nov 4, 9 PM ET.

## The run

- tool: `tools\judge_panel.py`, which sends through `tools\eye_critic.py` (`post_generate`, `RateGate`, `inline_part`, `redact`) and reads the key through `tools\eye_drive.py`'s loader or this tool's Meta loader; neither transport was reimplemented here.
- backend: meta, which hands the same payload to `tools\meta_client.py` and records the answer in `data\ai_cache`
- video judged: `output/demo/nightly-2026-11-14.mp4`
- frames: 6, taken at 15.0 s, 45.0 s, 75.0 s, 105.0 s, 135.0 s, 165.0 s, kept in `output/judge_frames`
- model chain, in order: `muse-spark-1.3`; the judge model is muse-spark-1.3 on the Meta Model API, set by the manager on 2026-10-26 17:15, and it is the only model in this chain: a billed API does not hand out a per-model free tier to walk, so a refusal from it is reported rather than walked past
- model that answered: `muse-spark-1.3`
- attempts in this run: muse-spark-1.3 answered
- credential: user environment (META_API_KEY), never printed and never written to this file
- the five drafts are also appended to `../arananet/manager/inbox/director.md` for the manager
- warning: Warning: the panel is a rough critic. It sees six still frames from a video, not the video, it cannot hear the audio, it cannot read the repository and it cannot know what the judges value beyond the four weights quoted here. Where a panel sentence disagrees with a measured number in this file, the measured number wins. Treat the scores as a prompt for the team's own judgement, not as a verdict.

## The score card

| criterion | weight | score | points | one reason |
| --- | --- | --- | --- | --- |
| Impact | 30 | 3 | 9.0 | talk to spare Mercy bars visible but no live player input becoming verdict is seen |
| Use of Meta AI tooling | 25 | 3 | 7.5 | credits list Muse Spark 1.3 but verify labels no Meta number so no live work shown |
| Technical depth | 20 | 4 | 8.0 | town and battle UI look like engine but colours are h264 not PPU proof |
| Demo | 25 | 3 | 7.5 | 180 s has picture at all samples but audio absent and no title card or narrator |

Weighted total: **32.0 of 100** (4 of the 4 criteria scored).

Computed as score / 10 * weight for each criterion, by this tool and not by the model, so the total can be reproduced from the table above.

## The top five fixes, each a card body ready to paste

### Fix 1: Add 5 second title card naming game and Meta talk judge

- lane: gamedev
- priority: 93 (the panel's order, so fix 1 is dispatched first)
- criterion it raises: Demo
- body file: `output/judge_cards/2026-11-15/fix-01.md`

Body, as the file holds it:

```text
Edit the title route step in data/slice.json and the S1 shot to hold five seconds on a card that names the game and Muse Spark talk judging inside NES limits. Keep the verbatim caption Cold boot to menu takes 14 seconds. CONTINUE is dim, because nothing is saved yet below it. A judge will see in the first sixteen seconds what this is without being told elsewhere.
```

Paste:

```text
hermes kanban --board nayil-ops create --created-by judge-panel --assignee gamedev --priority 93 --body-file "D:\AI Agent Automations\Shared\projects\primordial-paradox\output\judge_cards\2026-11-15\fix-01.md" "Add 5 second title card naming game and Meta talk judge"
```

### Fix 2: Show live typed line plus on screen Meta verdict in Morgan fight

- lane: assistant
- priority: 91 (the panel's order, so fix 1 is dispatched first)
- criterion it raises: Use of Meta AI tooling
- body file: `output/judge_cards/2026-11-15/fix-02.md`

Body, as the file holds it:

```text
Change the morgan scene to capture real keyboard input in the WHAT DO YOU SAY box and then draw the returned verdict plus MERCY bar change in the same shot. Save the model name and latency to the three bake receipts and the network line required for S5. A judge will see typed words become SPARE and MERCY in the video instead of reading it only in credits.
```

Paste:

```text
hermes kanban --board nayil-ops create --created-by judge-panel --assignee assistant --priority 91 --body-file "D:\AI Agent Automations\Shared\projects\primordial-paradox\output\judge_cards\2026-11-15\fix-02.md" "Show live typed line plus on screen Meta verdict in Morgan fight"
```

### Fix 3: Re record fresh nightly demo and delete stale 18697237 byte file

- lane: builder
- priority: 90 (the panel's order, so fix 1 is dispatched first)
- criterion it raises: Demo
- body file: `output/judge_cards/2026-11-15/fix-03.md`

Body, as the file holds it:

```text
Fix the builder idle gate that failed after 900 s because codex.exe holds keys and mouse so 120 s of quiet cannot happen, then record output/demo/nightly-2026-11-14.mp4 tonight. Remove or overwrite the older 18697237 byte take from 2026-11-13 21:44 that was left untouched. A judge will open a current dated file with picture and will not judge a stale capture.
```

Paste:

```text
hermes kanban --board nayil-ops create --created-by judge-panel --assignee builder --priority 90 --body-file "D:\AI Agent Automations\Shared\projects\primordial-paradox\output\judge_cards\2026-11-15\fix-03.md" "Re record fresh nightly demo and delete stale 18697237 byte file"
```

### Fix 4: Add audible narration and hurricane plus battle music to the cut

- lane: musician
- priority: 88 (the panel's order, so fix 1 is dispatched first)
- criterion it raises: Demo
- body file: `output/judge_cards/2026-11-15/fix-04.md`

Body, as the file holds it:

```text
Add a music and voice track to the demo timeline because the verify file reports audio is absent for the full 180 seconds. Mix narration for each of the six captions with hurricane wind under S3 and S4 quay and battle loops under S4 to S6 morgan and percy. A judge will hear the claim for each shot and will share a video that explains itself.
```

Paste:

```text
hermes kanban --board nayil-ops create --created-by judge-panel --assignee musician --priority 88 --body-file "D:\AI Agent Automations\Shared\projects\primordial-paradox\output\judge_cards\2026-11-15\fix-04.md" "Add audible narration and hurricane plus battle music to the cut"
```

### Fix 5: Add README proof that NES limits and local AI bridge are enforced

- lane: code-review
- priority: 86 (the panel's order, so fix 1 is dispatched first)
- criterion it raises: Technical depth
- body file: `output/judge_cards/2026-11-15/fix-05.md`

Body, as the file holds it:

```text
Create a README section that points to the engine files that enforce 256 by 240, sprite and palette limits and to the local bridge that calls the talk judge. Include the check_data and check_cleanroom pass lines and a screenshot of the bake receipts. A reader will verify technical depth without trusting the end credits alone.
```

Paste:

```text
hermes kanban --board nayil-ops create --created-by judge-panel --assignee code-review --priority 86 --body-file "D:\AI Agent Automations\Shared\projects\primordial-paradox\output\judge_cards\2026-11-15\fix-05.md" "Add README proof that NES limits and local AI bridge are enforced"
```

This tool creates no cards. Five bodies are written and the command above is the whole of what a card needs, so the limit of five a night cannot be broken by running it twice: a second run writes the same five files again and creates nothing.

## What the panel was shown, measured

- Measured duration: 180.000 s. The demo the script plans is 180 s (three minutes), so this capture is inside the judged length.
- Measured stream: 768 x 784, 60.0 fps, codec h264, which is 3x the 256 x 240 frame.
- Frames shown to the panel: 6, taken at 15.0 s, 45.0 s, 75.0 s, 105.0 s, 135.0 s, 165.0 s.
- Measured: none of the 6 frames is one colour over 90 percent of the picture, so the capture has picture at every sample.
- From the capture's own verify file: audio is absent.
- The capture's verify file labels no Meta number, so nothing in it says which Meta figures were measured, computed or inferred.
- The nightly log's own last row, verbatim: 2026-11-14 (nightly run, 20:29, card t_2eff3a65) | repo HEAD 0030dd7d on master, tree dirty with other lanes' work (1085 changed paths) | NO VIDEO: output/demo/nightly-2026-11-14.mp4 was NOT RECORDED tonight, and that name was already taken by an older take of 18697237 bytes written 2026-11-13 21:44, which was left untouched | check_data PASS (exit 0, "check_data: all files pass") | check_cleanroom PASS (exit 0, 904 files scanned for 26 names and 12 phrases, 48 GML modules, 0 awaiting review, 6 downloaded map file(s) skipped, 242 OSM place name(s) exempt in 2 generated geography card(s); no study reference, no foreign name, no foreign phrase) | play_demo NOT RECORDED (exit 4 after the full 900 s: the idle gate refused because "a desktop automation is running (codex.exe) and it presses keys and moves the mouse itself, so the 120 s of quiet cannot happen while it runs", reading the input a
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

- tokens reported by the API: 6314 in / 6020 out
- calls: 1 (one request carrying all 6 frames, plus 0 refused model(s))
- billed: this call ran on the Meta Model API and is charged to the team's credits, so it is not free and the token count above is the spend's shape.
- recorded for replay: the answer is in `data\ai_cache` (meta_client record mode), so the same panel can be played with `PP_AI_MODE=replay` and no key.
- the ledger row is in `data\eye_ledger.csv` with role `judge-panel`, and that row is what the tool's own 2 calls a day ceiling counts.

## Across nights

| date, run | model | impact | meta | depth | demo | points | video |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2026-10-26T18:40:32Z | gemini-3.5-flash-lite | 4 | 3 | 6 | 3 | 39.0 | output/demo/nightly-2026-10-26.mp4 |
| 2026-10-27T00:34:49Z | muse-spark-1.3 | 2 | 2 | 3 | 2 | 22.0 | output/demo/nightly-2026-10-26.mp4 |
| 2026-10-31T04:23:36Z | muse-spark-1.3 | 2 | 3 | 4 | 2 | 26.5 | output/demo/nightly-2026-10-26.mp4 |
| 2026-11-12T05:15:06Z | muse-spark-1.3 | 2 | 3 | 4 | 2 | 26.5 | output/demo/nightly-2026-10-26.mp4 |
| 2026-11-13T05:09:48Z | muse-spark-1.3 | 3 | 3 | 4 | 2 | 29.5 | output/demo/nightly-2026-10-26.mp4 |
| 2026-11-14T05:16:18Z | muse-spark-1.3 | 4 | 3 | 4 | 3 | 35.0 | output/demo/nightly-2026-11-12.mp4 |
| 2026-11-15T05:05:41Z | muse-spark-1.3 | 3 | 3 | 4 | 3 | 32.0 | output/demo/nightly-2026-11-14.mp4 |

The ledger behind this table is `output/judge_panel_ledger.csv`, one row per run.
**The model changed inside this table (gemini-3.5-flash-lite, muse-spark-1.3).** A panel score is comparable across nights only when the same model answered: a change comes from a free-tier daily cap on the Gemini chain or from the team switching the judge model, and a different model scores the same capture differently. Read the direction only where the model column matches, and read a change of model as a change of instrument.
**The same capture on the same model scored 22.0, 26.5, 26.5, 29.5 (a spread of 7.5 points).** That spread is this instrument's own noise on one night, so a single run's total is not a trend: compare the direction across several nights, and treat a move smaller than about 8 points as no move at all.

## Sources

- judging weights and the deadline: `../arananet/meta-hackathon/WIN-PLAN-2026-10-26.md` line 3, read 2026-10-26
- the judge model, the inbox and the cache rule: manager comment on card t_70840bce, 2026-10-26 17:15
- the Meta API shape, its record and replay modes: `tools/meta_client.py` header, read 2026-10-26
- the three minute demo and its six shots: `knowledge/DEMO-SCRIPT.md` sections 1 and 2, read 2026-10-26
- free tier ceiling of 20 requests per project per model per day: `tools/eye_critic.py` header, measured 2026-10-22
- model rotation on a per day refusal: `tools/eye_drive.py`, measured 2026-10-24
- the capture's own numbers: `output/demo/nightly-2026-11-14_verify.json`
