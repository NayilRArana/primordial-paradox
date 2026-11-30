# JUDGE-PANEL 2026-11-14: what a judge would mark down

Card t_70840bce (W4 JUDGE-PANEL), testing lane. Rubric from
`../arananet/meta-hackathon/WIN-PLAN-2026-10-26.md` line 3: Impact 30, Use of Meta AI
tooling 25, Technical depth 20, Demo 25. Submission Nov 4, 9 PM ET.

## The run

- tool: `tools\judge_panel.py`, which sends through `tools\eye_critic.py` (`post_generate`, `RateGate`, `inline_part`, `redact`) and reads the key through `tools\eye_drive.py`'s loader or this tool's Meta loader; neither transport was reimplemented here.
- backend: meta, which hands the same payload to `tools\meta_client.py` and records the answer in `data\ai_cache`
- video judged: `output/demo/nightly-2026-11-12.mp4`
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
| Impact | 30 | 4 | 12.0 | Battle frames show MERCY and TALK to SPARE loop but no on screen AI verdict proves model only play. |
| Use of Meta AI tooling | 25 | 3 | 7.5 | Only end card names Muse models while verify labels no Meta number and no receipts appear in frames. |
| Technical depth | 20 | 4 | 8.0 | Frames show tile town and turn battles but stream is upscaled h264 and log reports dirty tree and NO VIDEO. |
| Demo | 25 | 3 | 7.5 | 180s has picture in all samples but audio is absent and no title menu or narrator explains the claims. |

Weighted total: **35.0 of 100** (4 of the 4 criteria scored).

Computed as score / 10 * weight for each criterion, by this tool and not by the model, so the total can be reproduced from the table above.

## The top five fixes, each a card body ready to paste

### Fix 1: Burn title card captions and narration into 180s cut

- lane: builder
- priority: 93 (the panel's order, so fix 1 is dispatched first)
- criterion it raises: Demo
- body file: `output/judge_cards/2026-11-14/fix-01.md`
- paths the body names that are not in this repository at that place: `output/demo/nightly-2026-11-13.mp4`. The body is a direction, not a location: find the real file before editing anything.

Body, as the file holds it:

```text
Edit data/slice.json S1 to S6 to hold a 4 second title card that names the game and the Meta talk judge. Burn the planned captions into output/demo/nightly-2026-11-13.mp4 and add recorded voiceover explaining each claim. A judge will see the title in the first seconds and hear what to watch without reading the script.
```

Paste:

```text
hermes kanban --board nayil-ops create --created-by judge-panel --assignee builder --priority 93 --body-file "D:\AI Agent Automations\Shared\projects\primordial-paradox\output\judge_cards\2026-11-14\fix-01.md" "Burn title card captions and narration into 180s cut"
```

### Fix 2: Draw live Meta verdict and network line in Morgan talk box

- lane: gamedev
- priority: 91 (the panel's order, so fix 1 is dispatched first)
- criterion it raises: Use of Meta AI tooling
- body file: `output/judge_cards/2026-11-14/fix-02.md`

Body, as the file holds it:

```text
Change the morgan battle scene to print the live verdict line inside the NES text box with the label MUSE SPARK 1.3 and the mercy delta. Log the request to the local bridge and draw the three bake receipts plus the network line during S5 from 1:18 to 1:50. A judge will see the talk judged on screen and the receipts prove the model did the work in the video.
```

Paste:

```text
hermes kanban --board nayil-ops create --created-by judge-panel --assignee gamedev --priority 91 --body-file "D:\AI Agent Automations\Shared\projects\primordial-paradox\output\judge_cards\2026-11-14\fix-02.md" "Draw live Meta verdict and network line in Morgan talk box"
```

### Fix 3: Show hurricane wind gate opening after Morgan spare

- lane: gamedev
- priority: 90 (the panel's order, so fix 1 is dispatched first)
- criterion it raises: Impact
- body file: `output/judge_cards/2026-11-14/fix-03.md`

Body, as the file holds it:

```text
Change the quay scene to show the hurricane as 8 step flashes blocking the Southampton block exit and then show the same exit open after Morgan is spared. Keep the seeded storm clock visible with a wind meter tied to the mercy value. A judge will see a clear before and after where talking changes the world in the 39 second S4 shot.
```

Paste:

```text
hermes kanban --board nayil-ops create --created-by judge-panel --assignee gamedev --priority 90 --body-file "D:\AI Agent Automations\Shared\projects\primordial-paradox\output\judge_cards\2026-11-14\fix-03.md" "Show hurricane wind gate opening after Morgan spare"
```

### Fix 4: Rebuild cold boot menu with dim CONTINUE in first 16s

- lane: gamedev
- priority: 88 (the panel's order, so fix 1 is dispatched first)
- criterion it raises: Demo
- body file: `output/judge_cards/2026-11-14/fix-04.md`

Body, as the file holds it:

```text
Rebuild the title scene to cold boot to menu in 14 seconds with CONTINUE dim because nothing is saved yet as the script requires. Capture the 768 by 784 60 fps h264 with audio present so the verify file passes picture and sound. A judge will see whether it works in S1 instead of starting on a starfield.
```

Paste:

```text
hermes kanban --board nayil-ops create --created-by judge-panel --assignee gamedev --priority 88 --body-file "D:\AI Agent Automations\Shared\projects\primordial-paradox\output\judge_cards\2026-11-14\fix-04.md" "Rebuild cold boot menu with dim CONTINUE in first 16s"
```

### Fix 5: Publish local bridge and limits proof in README and repo

- lane: code-review
- priority: 86 (the panel's order, so fix 1 is dispatched first)
- criterion it raises: Technical depth
- body file: `output/judge_cards/2026-11-14/fix-05.md`

Body, as the file holds it:

```text
Add a README section and repo docs that list hardware limits enforced in code and the local AI bridge files with paths and build steps. Add a code review checklist in the repo that rejects full color frames and requires palette and sprite limits. A judge will see the limits and bridge in the README and repo without trusting the h264 stills.
```

Paste:

```text
hermes kanban --board nayil-ops create --created-by judge-panel --assignee code-review --priority 86 --body-file "D:\AI Agent Automations\Shared\projects\primordial-paradox\output\judge_cards\2026-11-14\fix-05.md" "Publish local bridge and limits proof in README and repo"
```

This tool creates no cards. Five bodies are written and the command above is the whole of what a card needs, so the limit of five a night cannot be broken by running it twice: a second run writes the same five files again and creates nothing.

## What the panel was shown, measured

- Measured duration: 180.000 s. The demo the script plans is 180 s (three minutes), so this capture is inside the judged length.
- Measured stream: 768 x 784, 60.0 fps, codec h264, which is 3x the 256 x 240 frame.
- Frames shown to the panel: 6, taken at 15.0 s, 45.0 s, 75.0 s, 105.0 s, 135.0 s, 165.0 s.
- Measured: none of the 6 frames is one colour over 90 percent of the picture, so the capture has picture at every sample.
- From the capture's own verify file: audio is absent.
- The capture's verify file labels no Meta number, so nothing in it says which Meta figures were measured, computed or inferred.
- The nightly log's own last row, verbatim: 2026-11-13 (nightly run, 20:13, card t_70593c47) | repo HEAD 45d0eb73 on master, tree dirty with other lanes' work (1017 changed paths) | NO VIDEO: output/demo/nightly-2026-11-13.mp4 was NOT RECORDED | check_data PASS (exit 0, "check_data: all files pass") | check_cleanroom PASS (exit 0, 899 files scanned for 26 names and 12 phrases, 48 GML modules, 0 awaiting review, 6 downloaded map file(s) skipped, 242 OSM place name(s) exempt in 2 generated geography card(s); no study reference, no foreign name, no foreign phrase) | play_demo NOT MEASURED (exit 4, the idle gate waited the full 900 s and then refused before anything was opened or deleted: codex.exe pid 21864 is running, and the gate's own words are "a desktop automation is running (codex.exe) and it presses keys and moves the mouse itself, so the 120 s of quiet cannot happen while it runs", reading the input as 26687 s old; no new tak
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

- tokens reported by the API: 6311 in / 7270 out
- calls: 1 (one request carrying all 6 frames, plus 0 refused model(s))
- billed: this call ran on the Meta Model API and is charged to the team's credits, so it is not free and the token count above is the spend's shape.
- recorded for replay: the answer is in `data\ai_cache` (meta_client record mode), so the same panel can be played with `PP_AI_MODE=replay` and no key.
- the ledger row is in `data\eye_ledger.csv` with role `judge-panel`, and that row is what the tool's own 2 calls a day ceiling counts.

## Across nights

| date, run | model | impact | meta | depth | demo | points | video |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2026-10-26T18:36:48Z | gemini-3.5-flash-lite | 4 | 3 | 7 | 3 | 41.0 | output/demo/nightly-2026-10-26.mp4 |
| 2026-10-26T18:40:32Z | gemini-3.5-flash-lite | 4 | 3 | 6 | 3 | 39.0 | output/demo/nightly-2026-10-26.mp4 |
| 2026-10-27T00:34:49Z | muse-spark-1.3 | 2 | 2 | 3 | 2 | 22.0 | output/demo/nightly-2026-10-26.mp4 |
| 2026-10-31T04:23:36Z | muse-spark-1.3 | 2 | 3 | 4 | 2 | 26.5 | output/demo/nightly-2026-10-26.mp4 |
| 2026-11-12T05:15:06Z | muse-spark-1.3 | 2 | 3 | 4 | 2 | 26.5 | output/demo/nightly-2026-10-26.mp4 |
| 2026-11-13T05:09:48Z | muse-spark-1.3 | 3 | 3 | 4 | 2 | 29.5 | output/demo/nightly-2026-10-26.mp4 |
| 2026-11-14T05:16:18Z | muse-spark-1.3 | 4 | 3 | 4 | 3 | 35.0 | output/demo/nightly-2026-11-12.mp4 |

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
- the capture's own numbers: `output/demo/nightly-2026-11-12_verify.json`
