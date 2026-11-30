# COMPETITION SCOUT: the public field, read from outside, 2026-10-27

Card t_de2a6460 (COMPETITOR-SCOUT), research-assistant. Owner lane for this file: research-assistant.
Scope: this file only. It changes no spec, no card, no data file and no shot.
Refresh rule: one dated section appended each morning until 2026-11-04, newest section at the top under this head.

Public sources only. Every claim below carries the URL it came from and the date and time it was read.
No page behind a login was opened, no account created, no form filled, no entrant contacted,
no entrant's code, art, text or idea copied into this file beyond a short quoted phrase for study,
and nothing was posted anywhere. Our own repository files are cited by path where the comparison is
against Primordial Paradox; those are our material, not a third party's.

Evidence classes used, kept separate throughout:

| class | what it is | strength |
| --- | --- | --- |
| A | a page served publicly by the organisers or by GitHub, read at a stated minute | strongest, reproducible |
| B | an entrant's own README, read word for word | what a judge will read, self reported |
| C | a third party news or recap page | used only for past events, never for this one |
| D | inference from A or B, labelled as inference wherever it appears | weakest, always marked |

---

## 0. The headline, in five lines

1. The public gallery for this event is still switched off (`showHackathonGallery` false, read 2026-10-27 13:29 PDT), so no submitted project can be compared yet; the comparable public field is the set of entrants who keep a public repository, which is 372 repositories at 13:31 PDT.
2. That field is wide and shallow so far: 215 of the 372 were created on 2026-10-26 and 131 on 2026-10-27, 16 have a single star, and none of the 15 entries read in detail has a public demo video on day 2.
3. The field is not weak at the top. Three entries publish per call cost ledgers, blind review loops, benchmark tables with pass and fail rows, or a training loop that keeps an update only if it did not forget. The evidence discipline we treat as our edge is now common among serious entrants.
4. Two of the five differentiators named on our own card are not differentiators any more: an agent built fleet, and an evidence chain with counted live calls. Both appear in the public field, in more than one entry.
5. The gap that is ours alone is narrow and real: no entry in the public field is a game running inside enforced 1980s hardware limits, and only 7 of 372 public descriptions mention a game at all.

---

## 1. The event, the rules and the four scored criteria

| fact | value | source |
| --- | --- | --- |
| Event | Meta Global AI Developer Hackathon, virtual, Meta with Cerebral Valley | https://cerebralvalley.ai/e/meta-ai-developer-hackathon (read 2026-10-27 13:29 PDT) |
| Window | 2026-10-26 to 2026-11-04, submissions due 9:00 PM ET, which is 6:00 PM PST | same page, Key Dates block |
| Tracks | Indie developer, teams up to four; Startup, technical founders | https://cerebralvalley.ai/e/meta-ai-developer-hackathon/waiver (read 2026-10-27 13:30 PDT) |
| Themes | Build for Your World; Push the Frontier | event page, same URL as row 1 |
| Impact | 30 per cent: real world potential, who benefits, how much it matters, whether it could become something people use | waiver, judging criteria block |
| Use of Meta AI Tooling | 25 per cent: how creatively, beyond a basic integration, unexpected capabilities surfaced | waiver, same block |
| Technical Depth and Execution | 20 per cent: sound, refined engineering, real craft | waiver, same block |
| Demo | 25 per cent: a working impressive demo, whether it holds up live, quality of the demo video | waiver, same block |
| Judging and ceremony | Nov 4 to Nov 8, closing ceremony Nov 9 with live finals | event page, Key Dates block |
| Prizes | Indie 150k to 25k across five places, 400k total; Startup 550k; bonus pool up to 50k | waiver, prizes block |

The internal restatement of these four weights that this team already works to is
`arananet/meta-hackathon/WIN-PLAN-2026-10-26.md` line 3, and it matches the waiver: Impact 30,
Meta tooling 25, Technical depth 20, Demo 25. Nothing in this scout contradicts it.

One rule sentence that decides what "visible" means for this scout, quoted from the waiver read
2026-10-27 13:30 PDT: judging criteria "apply only to projects submitted during the Hackathon, not
to applications". Projects are judged as submitted to the portal, so a public repository is not the
submission; it is a proxy for what the judge will eventually see, and this file says so wherever it
matters.

---

## 2. What is publicly visible today, measured

### 2.1 The gallery is still off

| check | result | when |
| --- | --- | --- |
| `showHackathonGallery` in the event page payload | `false` | 2026-10-27 13:29 PDT |
| `hackathonPublicVotingEnabled` in the same payload | `false` | same read |
| `hackathonGalleryWhitelistedSubmissionIds` | `null` | same read |
| `hackathonJudgingOpen` | `null` | same read |
| `https://cerebralvalley.ai/e/meta-ai-developer-hackathon/hackathon/gallery` | HTTP 200, 224,730 bytes, and the body is the event page, not a gallery | same read |
| `https://cerebralvalley.ai/e/meta-ai-developer-hackathon/hackathon/gallery.md` | HTTP 404, 29 bytes | same read |

Reading: the gallery route exists on this platform, because other Cerebral Valley events serve a
project list at the same route shape (for example https://cerebralvalley.ai/e/aiewf-hackathon-2026/hackathon/gallery?project=26,
read 2026-10-27 13:20 PDT), and for this event the same route returns the event page with the
switch off. So the previously recorded position stands and is now measured a second day: nothing
this event has submitted can be read by anyone outside, including us.

### 2.2 The public repository field, counted

GitHub repository search, `sort=updated`, four pages of 100, run 2026-10-27 13:31 to 13:33 PDT
against https://api.github.com/search/repositories?q=meta-ai-developer-hackathon . GitHub's own
`total_count` was 372 and 372 were captured, so the capture is the whole set, not a sample.

| measure | value |
| --- | --- |
| public repositories matching the event name | 372 at 13:33 PDT, and 374 at 13:44 PDT, so the field is still filling while it is being counted |
| created 2026-10-26 | 215 |
| created 2026-10-27 | 131 |
| created before the event window | 26 |
| with at least one star | 16 |
| carrying any licence | 176 |

Model and topic words inside those 372 public descriptions. Descriptions only, so these are lower
bounds: a repository can use a model without naming it in its one line.

| word | repositories whose description names it |
| --- | --- |
| agent | 102 |
| muse spark (any version) | 67 |
| sam 3.1 | 48 |
| video | 21 |
| robot or hardware | 12 |
| finance, invoice or tax | 10 |
| muse image | 9 |
| voice transcribe or muse voice | 8 |
| muse wonder | 7 |
| game | 7 |
| glimmer | 7 |
| muse spark open, or open weights | 6 |
| benchmark or eval | 5 |
| music or audio | 5 |
| muse code | 2 |
| nes, retro or 8 bit | 1 |

The one row that matters most for us is the third from the bottom: only 6 of 372 public repositories
name Muse Spark Open or open weights in their own description. The single row for retro hardware
belongs to a photo reconstruction project, not a game: https://github.com/MuraliKrishnaGR/retrodict,
whose own description reads "reconstructs what most likely happened before a photo was taken, using
SAM 3.1, Muse Spark and Muse Image" (read 2026-10-27 13:36 PDT).

### 2.3 Demo video, the day 2 measurement

Of the 15 entries read in detail (section 3), zero had a public demo video link in the README at the
time of reading. Across the whole capture, one README among the 17 fetched mentions a video platform
at all, and that mention is a YouTube Data API key used for keyword research, not a demo video
(https://github.com/FX-DOVE/opie-ai-movie-studio, read 2026-10-27 13:41 PDT). One entry states a
planned video length, "Demo video (about 3 minutes)", as an unticked item:
https://github.com/F0rger123/vault-hackathon-2026 (read 2026-10-27 13:44 PDT).

For the reference class, the two winning demos at the closest comparable event were short:
OpenGlass, first place at the Meta Llama 3 Hackathon, 43 seconds
(https://www.youtube.com/watch?v=DsM_-c2e1ew, duration read 2026-10-27 13:47 PDT, embedded on
https://devpost.com/software/openglass); Deb8, second place the same event, 150 seconds
(https://www.youtube.com/watch?v=6KWlmm8sGRY, duration read 2026-10-27 13:47 PDT). The first place
entry won with a 43 second film and, per a contemporaneous report, a bug in its speech to text
during the demo (https://gizmodo.com/cerebral-valley-hackers-build-20-open-source-smart-gla-1851476656,
read 2026-10-27 13:48 PDT).

Inference, marked D: a three minute video is not the winning convention at this organiser's events;
the 43 second winner suggests density beats duration, and a shorter film with the one memorable
moment is defensible. Against that, our own rubric row for Demo asks whether the product "holds up
live", and we have a route worth showing, so the scout does not recommend cutting to 43 seconds. It
recommends the first 20 seconds be the memorable moment regardless of total length.

---

## 3. The 15 entries analysed, one row each

Selection rule, stated so it can be challenged: from the 372, take the entries that (a) name a Meta
model in their own description and (b) are closest to us in either genre or evidence style, then
include the highest effort entries by commit count and repository size. Commit counts and dates come
from the GitHub API per repository, read 2026-10-27 13:36 to 13:40 PDT. "Demo" means what a judge
would see today, not what the README promises.

| # | entry | what it is | Meta models, and how | demo today | originality | the weakness a judge would see |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | https://github.com/masontmorris/unity-playtest-agent (46 commits, C#, read 13:41) | an autonomous playtester that plays Unity games turn by turn and is meant to find bugs | the README names no Meta model by id, only "a fast decision model" that "could escalate to a stronger model"; naming is a gap, not a claim of use | none; README only | high: agent QA for game studios is a real job, and few will attempt it | the README opens with a five day prior prototype that "never completed a level or a lap, and it never found a bug", and "passed 2 of 32 checkpoints"; honest, and it hands the judge the reason to pass |
| 2 | https://github.com/keylorpineda/ColonQuest (102 commits, Python plus a C# engine, read 13:41) | a 2D financial literacy game for Costa Rican students; you decide, the game master narrates, the engine does the money | Muse Wonder as game master and character voices, Muse Spark for the season plan and year end report, Muse Voice Transcribe for spoken negotiation with typing as fallback, Muse Image for cached pixel portraits | none yet; its own rubric table says "One link; every model call has a timeout and a fallback" | high; the only other real 2D game in the field, and the beneficiary (students, colones, debt traps) is concrete | a judge may read it as a lesson with a game around it; the engine is the star, the model is a narrator; no video on day 2 |
| 3 | https://github.com/Kylne700/torpor-muse (121 commits, Rust, read 13:42) | Muse Code hooks that stop an agent saying "done" while something the user said works is still broken | `muse-spark-1.3` writes the checks, `muse-voice-transcribe-1.0` turns a spoken claim into text and feeds the same path; a live run is dated 2026-10-27 05:26 UTC with a synthetic voice in the README | none | high: it targets a real failure mode of coding agents | developer tooling for one vendor's CLI; a judge needs to know what a hook is; the README states it is work in progress and the demo app is "not done yet" |
| 4 | https://github.com/FX-DOVE/opie-ai-movie-studio (29 commits, TypeScript, read 13:41) | an AI film studio: writers room, script to cast to storyboard, continuity supervisor, voice, edit | Muse Wonder, Muse Spark and Muse Image named in the description; a per stage agent design | a landing still, no video | medium; the category is crowded in this field | continuity and drift claims are stated, not measured; a browser studio with no film to watch is a promise |
| 5 | https://github.com/raahimnawaz/workbench-copilot (14 commits, Python, read 13:42) | a lab partner you talk to through a foot pedal; an SO-101 arm points at the breadboard while you probe | Muse Spark routes the request, Muse Wonder writes code, SAM 3.1 reads the breadboard, Muse Voice Transcribe hears you | none | high: hardware in the loop, which is hard to fake | 14 commits and a robot arm means a judge cannot reproduce it; the measured lines are firmware timing (500 Hz, a 5 second check), not product outcome |
| 6 | https://github.com/StefanRohringer/muse-qc-cell (14 commits, Python, read 13:42) | a voice controlled quality inspection cell: a robot arm inspects and sorts injection moulded parts | "Built with Muse Code, runs on Meta models", no id, no call evidence | none | high premise, thin artefact | the README is 24 words; a judge opening this sees no work at all, which is the single worst read in the field |
| 7 | https://github.com/Swayam13-exe/VoltProof (3 commits, Python, read 13:42) | a verified operator for solar and battery sites, built on Muse Spark Open | Muse Spark Open, on Baseten, per its own description | none | medium framing, no substance yet | the README says "early development" and that only the client, its tests and a smoke script exist; it is included here because it shows the open weights lane is already claimed |
| 8 | https://github.com/Acookiefor2/script-or-ai (17 commits, Python, read 13:42) | a benchmark: can a Muse model tell whether it is talking to a deterministic script or to another model | a Muse model interrogates a hidden counterpart over several rounds and returns a verdict and a suspicion score | none | high; a measurement of machine trust rather than another assistant | it is a benchmark, not a product, so the 30 per cent Impact row is thin, and the README is 158 words |
| 9 | https://github.com/vherediadepvops/ProofLab-AI (15 commits, C#, read 13:42) | an AI scientific experimentation platform on Muse Spark and SAM 3.1 | SAM 3.1 verified live once: "a real SAM 3.1 `status: completed` response with a bounding box and encoded mask for a synthetic red ball"; Muse Spark inference "still unverified" | none | medium | its honesty is total and self defeating: "Successfully Muse Spark inference is still unverified; no original discovery is claimed" is the sentence a judge remembers |
| 10 | https://github.com/LincForge/nerve-muse-sam (5 commits, Python, read 13:43) | Muse Spark and SAM 3.1 given hands and eyes on Android phones and Wear OS watches over MCP, measured under "pre-registered confinement" | `muse-spark-1.3` and `sam-3.1` named, with a results table: a Wear OS run PASS in 57.58 s, 471,556 tokens of which 92.2 per cent cached, 1,631 gated steps, 0.118 USD | none | high craft in the measurement design | 5 commits; a bench table is not a demo; "pre-registered confinement" is jargon a judge must decode |
| 11 | https://github.com/bgaravelos/montivo (65 commits, Python, read 13:43) | an agent first video editor: watch, paper edit, cut on word boundaries, review the cut against a rubric, re-cut until it passes | Muse Spark 1.3 for eyes, planning and review; Muse Voice Transcribe for diarised words and clocks; SAM 3.1 as camera operator; a measured comparison against Muse Spark Open | none in the README | high, and the strongest evidence density in the field | the README is 9,685 words with per run ledgers, blind reviews and drift measurements; a judge will not read it, and the category is crowded |
| 12 | https://github.com/oneiron-dev/muse-glimmer-afterglow (137 commits, Python, read 13:43) | a personal Muse Glimmer that learns your facts and procedures overnight on your own GPU, and keeps the update only if it learned without forgetting | Muse Glimmer 30B locally, a nightly QLoRA job, held out questions and a notes in context control | none | very high: it is the only entry read that trains, not just prompts | 199 words of README hide the best story in the field; a judge may never reach it |
| 13 | https://github.com/1jsjs/sourcenote (21 commits, TypeScript, read 13:43) | lecture notes: transcribe, read the slides, fix the transcript, summarise with citations, then a second call judges each claim against only its cited evidence | Muse Voice Transcribe, `muse-spark-1.3` for corrections, extraction and the verification call | none | medium; the citation verification loop is the good part | crowded "notes" category, and the strongest claim (a claim can be checked) is buried under a pipeline list |
| 14 | https://github.com/F0rger123/vault-hackathon-2026 (19 commits, 10.5 MB, read 13:44) | private, local first multimodal document intelligence; reads 157 documents, finds planted conflicts | Meta Llama 3 locally, per its own badge; the Meta Model API row is listed as a first run still to do | planned: "Demo video (about 3 minutes)" as an open item | medium | the headline metric is "planted conflicts found 10 of 10", which is a test the entrant wrote; a judge discounts self set problems |
| 15 | https://github.com/alsopgroup/lanemint-meta-hackathon (68 commits, 4,027 word README, 31 test mentions, read 13:44) | a synthetic market data benchmark for Muse Spark versions 1.1, 1.2, 1.3 and Glimmer, with messy CSVs and deterministic scoring | three Muse Spark versions plus Glimmer, compared | none | high as a benchmark | a public benchmark that ranks a vendor's own models is a gift or a liability depending on where the vendor lands; Impact is a tool, not an outcome |

### 3.1 What the 15 agree on

Four patterns, each counted rather than felt:

1. Evidence posture. Six of the 15 (rows 1, 3, 9, 10, 11 and 14) publish a live run with a UTC timestamp, an explicit "verified" versus "unverified" split, a per call spend ledger, a benchmark table with pass and fail rows, a CI badge with a measured runtime, or a prior work disclosure. Three of them (rows 3, 7 and 9) volunteer that something is not finished. This is the posture we thought was ours alone.
2. Model breadth as the Meta tooling argument. Rows 2, 5, 10, 11 and 13 each use three or four different Meta products in one pipeline, not one. Two of them (11 and 10) publish measured latency and cost per model.
3. Open weights, thin but present. Rows 7, 11, 12 and 15 touch Spark Open or Glimmer. Across the whole 372, only 6 descriptions name it, so the lane is open and lightly contested.
4. Almost no video. Zero of 15, one plan stated, one landing still. Whatever else is true on 2026-11-04, the video will be the differentiator between the top entries and it is not built yet by anyone we can see.

### 3.2 The reference class: five past winners at Meta and Cerebral Valley events

Used for what a winning artefact looked like, never to imply anything about this field.

| event | winner | what it was | why it won, per the source | source |
| --- | --- | --- | --- | --- |
| Meta Llama 3 Hackathon, San Francisco, May 2024, 51 projects | OpenGlass | USD 20 smart glasses that answer questions about what the wearer sees | first place; 43 second demo; won despite a speech to text bug in the demo | https://ai.meta.com/blog/llama-3-hackathon-recap-cerebral-valley and https://gizmodo.com/cerebral-valley-hackers-build-20-open-source-smart-gla-1851476656 (read 2026-10-27 13:48) |
| same | Deb8 | an agent debate arena where models argue and a third agent scores | second place; 150 second demo | https://devpost.com/software/deb8-clash-of-the-models and https://www.youtube.com/watch?v=6KWlmm8sGRY (duration read 13:47) |
| same | Activation Ablation Augmentation | research that neutralised activation layers in Llama 3 | third place; a finding, not a product | https://ai.meta.com/blog/llama-3-hackathon-recap-cerebral-valley |
| Llama Impact Hackathon, London, Nov 2024, 56 teams | Guardian | an NHS triage assistant on Llama 3.2 | first place; a named beneficiary and a measured claim | https://about.fb.com/news/2024/11/metas-llama-impact-hackathon-pioneering-ai-solutions-for-public-good/ (read 2026-10-27 13:49) |
| same | Gripmind, Pharmallama | a brain and voice controlled robot arm; an on device pharmacist app | second and third | same page, and https://pressreleasehub.pa.media/article/metas-open-source-ai-model-llama-could-revolutionise-nhs-frontline-services-32703.html (read 13:49) |

Two readings of that table, both used later in section 5:

- Every winner states what it does in one line a stranger can repeat, and every one names who benefits in the same breath. A game has to work harder to do that; it is not impossible, it is unwritten.
- A bug in the live demo did not cost OpenGlass first place. A missing demo did cost nothing either, because it existed. The lesson is that the artefact must exist and be dense, not that it must be flawless.

---

## 4. Primordial Paradox against the field, on the four scored criteria

Our side is read from our own repository: `README.md`, `HACKATHON.md`, `knowledge/JUDGE-PANEL-2026-10-27.md`,
`knowledge/DEMO-SCRIPT.md`, `BUILT-WITH-AGENTS.md`, read 2026-10-27 13:50 to 13:55 PDT.
The field column is the 15 entries of section 3 plus the counted 372 where a count is the honest unit.

| criterion | weight | our position today | where the field is ahead | where we are ahead | net, as a judge would score it |
| --- | --- | --- | --- | --- | --- |
| Impact | 30 | a game about Greek gods in modern England where you win a fight by finding the right words; the transferable claim "AI that obeys hardware limits" exists in our notes but our README's first screen does not name a beneficiary or a use | the domain entries name a person and a saving: students and debt traps (row 2), lab work (5), factory QC (6), solar operators (7), the NHS pattern in the past winners | a game is genuinely memorable, and "the model obeys a 40 year old hardware contract" is an unusual capability claim | behind. This is our weakest of the four, and the field is deepest exactly here |
| Use of Meta AI tooling | 25 | three model families: `muse-spark-1.3` judging dialogue and frames, `muse-image-1.0`, `sam-3.1`; 274 of 285 cache entries live, 3.2068 USD measured, replay with the network off | three and four model pipelines with per call latency and cost tables (rows 10 and 11); Spark Open comparisons already running (row 11); Glimmer training (row 12) | the verdict is rendered inside the game's own text box, on screen, which no other entry does; counted live versus mock rows | roughly level today, behind within a day if they ship their demos and we do not ship open weights |
| Technical depth | 20 | GameMaker at 256 by 240 with measured NES picture chip checks over 183 files, TLA+ specs for the build and publish protocol in `formal/`, replay determinism, a nightly capture harness; but 35 audit files fail and 3 pine rows are red per our own panel | Rust engine with hooks (3), a QLoRA training loop held to a forgetting test (12), pre registered confinement benchmarks with cached token accounting (10), per run drift measurement (11) | the hardware limit enforcement, measured over 183 files, and formal specs named in `README.md` line 77 (TLA+ files `formal/CommitProtocol.tla` and `formal/PublishProtocol.tla`, listed 2026-10-27 13:52) | ahead on paper, dented by red gates. A judge who opens the repo sees FAIL in our own logs |
| Demo | 25 | a 73.483 second capture exists and is measured (`output/demo/nightly-2026-10-26.mp4`), the route script is 180 seconds, and our own panel found "0 footstep cues, so the Right presses reached the dialogue and not the walk" | nothing public yet; one entry plans about three minutes; past winners shipped 43 and 150 second films | we are the only entry in the field with a rendered, verified capture on day 2 | ahead, and the lead is real but short. It survives exactly as long as nobody else films |

Weighted read of that table, stated as our exposure rather than a score: we lose Impact by a wide
margin to the domain entries, we are level on Meta tooling, we win Technical depth on paper and lose
part of it to our own red gates, and we win Demo because we are the only ones with a film. A field
where the top entries name a beneficiary is a field we cannot beat on 30 points without writing one.

---

## 5. The five things we do that nobody in the public field does

Each one carries the check that makes it a claim about the field rather than a hope. "Nobody does
it" always means "nobody in the 372 public repositories and the 15 read in detail", which is the
strongest statement the public sources support.

| # | what only we do | the check behind "only we" | caveat |
| --- | --- | --- | --- |
| U1 | Ship a game that must obey enforced 1980s hardware limits, enforced by measurement and not by claim: 256 by 240, 8 by 8 tiles, palette checks against the NES picture chip over 183 files | 1 of 372 public descriptions mentions NES, retro or 8 bit, and that one is a photo reconstruction project (https://github.com/MuraliKrishnaGR/retrodict, read 13:36 PDT); 7 of 372 mention a game at all | only 372 of up to 20,000 accepted entrants keep a public repo, so this is a statement about the visible field |
| U2 | Draw a Meta model's answer inside the game's own NES text box, with the bake row (model, mode, time) on the same frame, so the model is observable inside the hardware contract | no entry of the 15 renders model output inside a legacy hardware interface; rows 10 and 11 show model output in a browser or a terminal | reading is ours to lose: the panel of 2026-10-27 said the bake row was not visible on the sampled frames |
| U3 | Win a fight by talking, where a model's verdict moves a mercy meter, not a scripted line | row 2 negotiates by voice but the engine computes money; row 3 sends a spoken claim to a check writer; neither resolves combat with a model verdict | overlap is real. Voice plus a verdict is the narrow version that holds |
| U4 | Carry TLA+ specifications for the build and publish protocol in the repository, named in the README, not as a buzzword but as files | none of the 15 has a formal specification; `formal/` holds `CommitProtocol.tla`, `PublishProtocol.tla` and their broken variants, read 13:52 | a judge must know what TLA+ is; as a scoring argument it is worth less than a paragraph that says what it prevents |
| U5 | A rendered, verified, replayed demo capture already exists on day 2, with an on screen clock and a measured duration | 0 of 15 have a public video; 1 of 372 states a planned length; our capture measures 73.483 s in `output/demo/nightly-2026-10-26_verify.json` | a lead, not a moat. It expires the moment anybody films |

### 5.1 Two differentiators on our own card that the field already has

Stated plainly because the card listed them and the scout does not agree.

- An agent fleet. Row 3 says "AI coding agents (Claude Code) working for the author, Kylne700, write the code in this repo", and the game making engine at https://github.com/dembenski/star-sprite is described as by a named person and an agent (read 13:36 PDT). Our `BUILT-WITH-AGENTS.md` is better organised than either, but it is not unique, and a judge who has read two of these will not count it as a differentiator.
- An evidence chain for the Meta tooling. Rows 10, 11 and 3 publish more granular per call evidence than we do: cache hit ratios, per run dollar costs, latency per stage. Ours is a count of live versus mock rows and one itemised spend figure. We are not ahead here; we are level, and we are one afternoon from being behind.

The scout's conclusion is that our defensible story is hardware plus the model inside it, and that
the agent fleet and the evidence chain are supporting paragraphs, not the headline.

---

## 6. The five most likely ways another entrant beats us

Ordered by how much score the loss moves, each with the public evidence that the risk is real and
the counter that is in our hands.

1. Impact, 30 points. A domain project with a named beneficiary and a measurable saving outscores a game on the heaviest criterion, and the field is full of them: 10 of 372 descriptions are finance, invoice or tax, 8 are health or medical, 6 are education (counted 13:33 PDT), and the two clearest examples in section 3 are a Costa Rican money game and an NHS style triage pattern that won a Meta event in 2024. Counter: we write the beneficiary sentence ourselves, in the first screen of the README and in the submission text, before Nov 4. It costs an hour.
2. Meta tooling breadth, 25 points. Rows 10 and 11 chain three or four products with measured latency and cost per stage; a judge comparing two repositories side by side will read our three families and one live talk path as narrower, especially because our Muse Image and SAM calls sit in the art pipeline rather than in the moment being demoed. Counter: put a model call in the demo moment that is not the talk verdict, or show the art pipeline on screen for five seconds with its cache row.
3. The open weights lane. Only 6 of 372 name Spark Open or open weights, which means whoever lands it first and shows it gets a bonus and an "unexpected capability" read at once; row 11 already runs a measured Spark Open comparison against Spark 1.3 with wall time and dollars. Counter: the open weights work is already drafted as our own card W3; the scout's only addition is that it must end on screen, with the network off, or it earns nothing.
4. Demo, 25 points. Every serious entrant will film something, and rows 2 and 14 already think in terms of a single link and about three minutes. Our capture exists but our own panel measured a stall and a missing walk, and a judge who sees a character stuck on a field reads it as broken. Counter: fix the input routing before any recut, because a longer film of a stalled walk is worse than a short film that moves.
5. Provenance doubt. Rows 1, 3, 9 and 11 publish a prior work or before the kickoff statement, which invites a judge to check everyone's first commit; our baseline tag is good and `HACKATHON.md` states it precisely, but the README does not carry the same paragraph, so a judge who reads only the README cannot tell what the baseline was. Counter: one paragraph, dated, saying exactly what the baseline held and pointing at the tag; the material already exists in `HACKATHON.md`, it is just not in the first screen.

---

## 7. The ten highest leverage changes, ranked by judging points per hour

Points are estimated movement on the 100 point rubric, not measured, and each estimate names the
criterion it moves. Hours are the scout's estimate for one lane, including the check.
Ranking is points per hour, so a cheap Impact sentence outranks a recut; that is deliberate, and it
is not the same as risk order, which is section 6.

| rank | change | criterion and points | hours | points per hour | owner lane | the check |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Write the Impact paragraph: who benefits, what it replaces, and the one sentence that says it could become something people use. Put it in the README's first screen and in the submission text | Impact 30, plus 6 | 1.5 | 4.0 | research-assistant drafts, manager approves the claim | `grep -n "who benefits" README.md` returns a line above line 40, and the same sentence appears word for word in the submission text file |
| 2 | Open the film with the repeatable premise: one caption at 0:04 naming the thing in one sentence, and a title card that says Meta models inside NES hardware limits | Demo 25 and Impact recall, plus 3 | 1.0 | 3.0 | assistant | the frame at 0:04 and the frame at 0:00 both show the sentence; `python tools/verify_demo.py output/demo/nightly-<date>.mp4` passes and its caption list contains the sentence |
| 3 | Draw the bake row and the dead network badge over the two Meta shots, model id plus bake time plus a network line | Meta 25, plus 4 | 2.0 | 2.0 | assistant | a frame at the S5 and the S6 timestamps carries the model id and a time; the overlay source has both fields and the rendered capture shows them |
| 4 | Publish the evidence table in the README: live versus mock cache rows, the itemised spend, the replay command | Meta 25, plus 2 | 1.0 | 2.0 | research-assistant | `python tools/meta_client.py --cache-status` prints the same counts the README states, on the same date |
| 5 | Add one paragraph on the TLA+ specs next to the agent section, saying what the specs prevent, with the file paths | Technical depth 20, plus 2 | 1.0 | 2.0 | audit | both `formal/CommitProtocol.tla` and `formal/PublishProtocol.tla` are linked from the README and the links resolve |
| 6 | Add a four row table to the README mapping each scored criterion to the file that proves it, so a judge scores without hunting | all four, plus 3 | 1.5 | 2.0 | research-assistant | the table exists above the fold and each row's path exists on disk |
| 7 | Fix the walk: Right must leave dialogue and drive footsteps to the dock office | Demo 25 and depth 20, plus 3 | 2.0 | 1.5 | testing | the nightly log records footstep cues greater than zero and the capture contains a frame at the dock office |
| 8 | Recut the nightly to the full route with the live voice talk fight and the save ending | Demo 25 and Meta 25, plus 10 | 7.0 | 1.4 | gamedev | `ffprobe` duration is 175 to 185 seconds, the shot table has all six shots, and the TALK moment shows a spoken input and a verdict in the text box |
| 9 | Clear the 35 failing audit files and the 3 pine rows so the README badges read PASS | Technical depth 20, plus 3 | 4.0 | 0.75 | audit | `nes_audit_all` exits 0 with 0 of 183 failing, and the pine suite exits 0 |
| 10 | Run a local open weights model on the same 20 dialogue lines and show it answering with the network off | Meta 25 and the bonus lane, plus 4 | 6.0 | 0.67 | research-assistant, with builder for the bridge | 20 of 20 lines answered with the network adapter disabled, and a two column table in the README comparing them to `muse-spark-1.3` |

Two notes on reading that table:

- Rank 1 is a writing task, not an engineering one, and it moves the heaviest criterion. If only one change happens today, it is that one.
- Rank 8 is the most expensive single change, at 7 hours, and the only one that cannot be checked without a rendered capture. It is ranked 8 on points per hour and first on risk; both statements are true, and the manager should treat the second as binding for tonight.

---

## 8. Checks performed for this file

| check | method | result |
| --- | --- | --- |
| every claim has a public URL | scanned every table row and every numbered item outside this section for a URL or a named local path | see the check script in section 9; rows without a URL are only the ones describing our own repository files, which are named by path |
| at least 8 entries analysed | counted rows in section 3 | 15 rows in section 3, plus 5 past winners in 3.2 |
| no private source used | sources are public GET pages, the public GitHub search API, public raw README files and public video pages; no login, no form, no account, no environment variable read | true; the gallery was read from outside and the switch is off |
| each ranked change has a check | counted the check column in section 7 | 10 of 10 |
| the field counts are reproducible | the sweep script, the count table and the API total are printed by one script with its own timestamp | 372 repos, 372 captured |
| long dashes | scan of this file for U+2013, U+2014, U+2015, U+2212 | 0 hits |
| nothing outward | no post, no form, no contact, no submission, no star, no fork, no issue | true |

The check script is `check_brief.py` in the card workspace, run 2026-10-27 13:44 PDT. Its output, copied:

    bytes: 37717 lines: 320 words: 6692
    long dash count: U+2013 0, U+2014 0, U+2015 0, U+2212 0 -> PASS
    distinct URLs: 31
    section 3 entry rows: 15 -> PASS
    section 3.2 winner rows: 5
    section 7 ranked rows: 10 -> PASS
    ranked rows missing lane or check: 0 -> PASS
    entry rows without a github URL: 0 -> PASS
    github total_count now: 374
    gallery.md status now: 404
    gallery html status: 200, showHackathonGallery: false
    hackathonPublicVotingEnabled: false
    whitelistedSubmissionIds: null

The two live facts in that output were re-read at 13:44 PDT, eleven minutes after the original read,
and both are unchanged: the gallery is still off and the repository count has grown by two.

The scripts and the raw captures behind the numbers above are kept at
`primordial-paradox/knowledge/scout-2026-10-27/` (368 KB, copied 2026-10-27 13:45 PDT) so the next
morning's read can reuse them rather than rebuild them: `fetch1.py` (public page GETs),
`inspect_gallery.py` (gallery payload and switches), `search2.py` and `sweep.py` (the repository
capture and the word counts), `meta2.py` (per repository commits and metadata), `readmes.py` (README
fetch and model detection), `extract.py` (targeted README lines), `check_brief.py` (this section),
plus `repos_371.json`, `repo_meta.json` and `cv_gallery_payload.txt` as the saved evidence.

---

## 9. What this file cannot tell you

1. It cannot see the entries that matter most, if those entrants keep their work private. Only 372 of up to 20,000 accepted participants have a public repository matching the event name, and the tens of thousands without one are invisible until judging.
2. It cannot score art, sound or motion. No entry was played and no video was watched; every demo judgement here is about whether a film exists and what its README says, which is weaker than watching it.
3. It cannot rank the 15. Nothing in a README tells you which is best; the commit counts say who has done the most clicking, not who has the best idea.
4. The gallery switching on would change the ground truth overnight. The moment `showHackathonGallery` reads true or `hackathon/gallery.md` stops returning 404, this section becomes the weaker source and the gallery becomes the source.
5. One number is soft by construction: "points per hour" in section 7 multiplies an estimated score movement by an estimated hour count. It is a ranking device for a manager with limited hours, not a prediction.

## 10. Next read

Next read: 2026-10-28 morning, appended above as a new dated section.
Watch four things:
1. `showHackathonGallery` and `hackathonPublicVotingEnabled` in the event payload, and the `.md` gallery route.
2. The repository count for the event query, plus the count of entries that now carry a video link in their README, which is the number that decides whether our film is a lead or a habit.
3. Whether the open weights lane stays at 6 of 372, or whether a Spark Open or Glimmer entry is finished and demoed.
4. Whether any entry states a spent dollar figure above ours (3.2068 USD measured), because a spend comparison is the cheapest visible proxy for how deep a Meta integration is.

---

## 11. One line of differentiation against each of the five top threats, added 2026-10-29

Threat side: `arananet/manager/demiurge/intel/DISCORD-ANALYSIS-2026-10-27.md` section 1, the
competitor map ranked by threat (544 Discord messages, 198 people, 2026-10-26 01:11 to 2026-10-27
17:58 Pacific). Our side: sections 4 and 5 of this file, re-read against the artefacts named below on
2026-10-29. One line each, as the directive asked; the artefact column is what makes the line a
checkable claim rather than a slogan.

| # | threat, and what it is strong at | our differentiator, one line | the artefact behind it |
| --- | --- | --- | --- |
| 1 | SproutVision Crop Scout (FandomGames): SAM 3.1 segments microgreens, Muse Spark writes the coverage verdict, verified in a Quest 3 headset on Oct 25. Strong at measurement instead of a guess | Their model measures a crop and reports a number; our model has to judge a fight inside a 1980s hardware contract, so the model's verdict is the gameplay and not a report about it | `muse-spark-1.3` talk verdict receipt, `knowledge/MODELS-USED.md` row 1, and the `mercy` value that verdict moves at `game/scripts/pp_config/pp_config.gml:138` |
| 2 | Quetzal AOI Briefing (Xava): every number labelled measured, computed or inferred with receipts, plus a Rules Adherence Agent that gates commits, demos and the submission. Strong at rigour and discipline | They put receipts beside a briefing a judge reads; we draw the model's verdict inside the game's own text box, so the model output lands on the artefact being judged, in the fight, on camera | `knowledge/MODELS-USED.md` (4 live rows and 2 offline rows, each named by its receipt hash) and `knowledge/META-SPEND.md` (279 live calls, 3.3372 USD) |
| 3 | paper-bro (Aero): any arXiv paper turned into an interactive course, headless Chromium driving every lab, a reviewer pass that drops whatever still breaks. Strong at product polish, and it names one Meta model only | They route one Meta model through a polished product; we run four live Meta calls doing four different jobs in one entry, and the one a judge cannot mistake is the judgment inside the game | `knowledge/MODELS-USED.md` rows 1 to 4: `muse-spark-1.3` chat, `muse-spark-1.3` vision, `muse-image-1.0`, `sam-3.1`, then the two cited rungs |
| 4 | Ankita (krish): open source Windows desktop companion, scheduled jobs, files, browser, full Windows control, posting constantly and visible to all. Strong at engagement and at being finished enough to use | Their Meta use is still being wired up; our Meta calls are already live and priced, and the only Meta output a judge must see sits inside a verified 73.483 s capture | `knowledge/META-SPEND.md` (279 live cache entries, generated 2026-10-27 20:28 UTC) and `output/demo/nightly-2026-10-26_verify.json` (duration PASS 73.483 s, motion PASS, picture PASS) |
| 5 | Operacija Dvina (Mario Vilnius): Muse Wonder writing only from official sources, a verifier that fails the build on any unfound quote or number, Muse Spark translating to 11 languages. Strong at grounding | Their verifier stops a build when a quote cannot be found; ours stops a demo when a model answer cannot be replayed from cache with the network off, and a wrong verdict costs the player the fight | `knowledge/TALK-CACHE-2026-10-27.md` (the cache key is a hash of prompt, character, scene, persona and line, so a replayed verdict is the same verdict) and the cache replay with the network off recorded in section 4 |

Three limits on that table, because a differentiation line with no limit is a slogan:

- On Impact, 30 points, SproutVision and Operacija Dvina still beat us: both name the person who
  benefits and we do not say it on the first screen yet. Nothing above closes that gap, and section 6
  ranks it first. The counter is the Impact paragraph at section 7 rank 1, not this table.
- paper-bro beats us on friction: a judge opens one public URL and tries the product. We have a
  verified film and no public URL, so our line is about what the film shows, not about a judge
  touching the build.
- The on screen receipt is not fully delivered: section 5 U2 records that the panel of 2026-10-27
  could not see the bake row on the sampled frames, so line 2 is a design we hold and still owe.
  Ankita's advantage is visibility, not a scored row; that belongs to the community award lane, not
  to the rubric.

Check for this section: `check_diff.py` in `knowledge/competitor-diff-2026-10-29/`, which names all
five threats, requires a filled differentiator and a filled artefact per row, and re-runs the
long-dash and row-count checks of section 8. Its output is in section 12.

---

## 12. The check run for section 11, 2026-10-29

`python check_diff.py` in `knowledge/competitor-diff-2026-10-29/`, run 2026-10-29 19:03:28. Output
copied, not paraphrased:

    file: D:\AI Agent Automations\Shared\projects\primordial-paradox\knowledge\COMPETITION-SCOUT-2026-10-27.md
    bytes: 43948 lines: 380
    stamp: 2026-10-29 19:03:28
    sha256: dbb9bba52427c967765779da1be05c39564b545628b2d42978dfc8f7aad99b72
    section 11 heading present                           PASS
    section 11 rows                                      PASS found 5, want 5
    each threat named once in a row                      PASS 5 of 5
    each row has differentiator and artefact             PASS
    section 11 is not empty                              PASS 777 words
    long dashes in the whole file                        PASS 0 of U+2013, U+2014, U+2015, U+2212
    section 3 entry rows still at least 8                PASS 15
    section 7 ranked rows still 10                       PASS 10
    result: ALL PASS

What that output does not prove: it checks that the five names and five filled rows exist, and that
the structure of sections 3 and 7 survived the append. It cannot judge whether a differentiation line
is persuasive, and it does not re-read the Discord source. The file before this append is kept at
`knowledge/competitor-diff-2026-10-29/COMPETITION-SCOUT-2026-10-27.md.bak` (39,273 bytes, sha256
1cf5ea1fc9f1691bff8b4dd06e1ba8cc7f3e477b1c6f07fee8403821e9aa08c8) so the append can be diffed or
undone. Section 8's own printed counts describe the 2026-10-27 read of a 39,273 byte file; this
section describes the file as it stands after the 2026-10-29 append.

After this section was appended, the file is larger than the 39,273 bytes it held on 2026-10-27.
Two hashes matter here: the pre-append backup named above (1cf5ea1f, 39,273 bytes) and whatever
`sha256sum COMPETITION-SCOUT-2026-10-27.md` reports when a reader runs it. A hash written into the
same file it describes goes stale the moment that file is touched again, which is why this section
relies on the backup and not on a hash of its own text.
