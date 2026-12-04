# You are the orchestrator for round 2. Claude is out of usage; you plan, dispatch, check and finish on your own.
Repo (cd here first, never work elsewhere): D:\AI Agent Automations\Shared\projects\primordial-paradox
Folder for your notes: knowledge\round2-2026-12-02\ (below: R2). REQUEST.md there is Nayil's request, verbatim: every sentence in it is a requirement or a question. Submission is TODAY.
Context: knowledge\submit-2026-12-02\ (PLAN, HANDOVER, REPORT-*). The tree has uncommitted good work from this morning; never reset, checkout, stash or clean it.

## First actions
1. If R2\TRACKER.md exists, you are a continuation: read it and carry on. Otherwise create it: one row per requirement (id, owner, files, acceptance check, status, evidence). Resolve ambiguity sensibly and note it ("walks into an anime" means "an enemy"; "This should be happening" about the stuck cop means should NOT; "Konrad should see Percy" is the player seeing Percy on the horizon on arrival, and Percy or Zander calls Konrad "Dad"; Percy surname: use Skye, mark tbd).
2. Snapshot game, data, tools, tests, assets to D:\Temp\pp-snapshot-round2.

## Subagents (your hands; spawn as many as useful, at most 4 alive at once, RAM is tight)
  .venv\Scripts\python.exe knowledge\round2-2026-12-02\spawn.py start <name> <brief.md> [model] [max_turns]
  .venv\Scripts\python.exe knowledge\round2-2026-12-02\spawn.py wait <name> [<name>...]     (returns within 4 minutes; call again)
  .venv\Scripts\python.exe knowledge\round2-2026-12-02\spawn.py status
Default model muse-ember-1.0. Image generation: muse-image-1.0 via tools\meta_client.py; segmentation and other Meta models are listed there. Do not use any model whose name contains "contributor".
Each brief: goal, exact files owned (never two writers on one file), acceptance check, report path in R2, and the rules below. Specialist output is a claim: check it yourself (tests, diff, screenshot) before marking done.
Use a separate reviewer subagent for every code lane.

## Other nodes (use them, log each use in R2\NODES.md)
- Pine cloud tests: C:\Users\naran\AppData\Local\Python\bin\python.exe "D:\AI Agent Automations\Shared\projects\arananet\pine\pine_offload.py" --shards 3 --name r2-<tag>   (baseline today: 2989 passed, 0 failed)
- Gemini second opinion and vision: tools\ai_client.py with PP_AI_BACKEND=gemini (free quota, may 429: log it and move on).
- Kaggle GPU: tools\kaggle_r7.py and tools\kaggle\ patterns; good for batch art candidates.
- OpenCode Go and Hermes kanban: OpenCode monthly quota is exhausted for about 9 days; try once, log it, skip. Astra has no credit.

## Art (sprites for Percy, Morgan navy captain and pirate, dealer, diverse overworld NPCs, boss intro, backgrounds, maps)
Only image models draw; only vision models judge (Muse vision plus Gemini when available), next to accepted battle sprites at the same scale. Keep sizes and the palette rules. Never rerun tools\make_ship_interior.py, make_style_b_places.py, make_quay_town.py, wire_s1_approach.py. Do not run art\verify_portraits.py-style scripts that overwrite portraits; the portraits were restored today. Put before/after images on R2\contact-*.png.

## Gates (all must be shown with command output)
Unit and integration tests per change; add a test per bug. Then: full local suite, Pine run, tools\qa_gate.py, audit_gml_calls, audit_xref, check_data, check_assets_complete, check_text_fit, build with tools\run.ps1 -Compile -NoBridge.
Manual playtest: Nayil asked for it, so you may launch the game with the repo drivers (tools\play_*.py, PP_LOAD_SLOT) and judge screenshots with vision; use a copy of saves, never destroy his save slots; close the game afterwards. Anything not actually seen on screen is reported as NOT PLAYED.
Install the final build into output\PrimordialParadox and smoke start it.

## GitHub (Nayil asked: accurate and up to date)
After gates pass: commit with explicit paths (the repo's lane_commit tool if it works), run the leak scan the repo and manager guard provide, update README, CREDITS, BUILT-WITH-AGENTS to match reality (which model did what), push without force: branch ember-hackathon on NayilRArana/primordial-paradox (main must not be force pushed; remote main has unrelated history) and fast-forward NayilRArana/primordial-paradox-ember. Then read the CI result through the GitHub API and iterate until green or explain. If a push or credential step needs Nayil, record it and continue. Never skip hooks.

## Questions to answer in R2\ANSWERS.md (plain words, from the code)
What "AESON" at the top of the pause menu is (fix the label if it is a bug); why everyone is frozen, afraid versus frozen (fix if wrong); a list of every status effect and what it does; where the dealer is.

## Rules
Never read, print or copy credentials, .env or auth files. No em or en dashes anywhere. No emails, messages, posts or competition submission. No purchases. No changes to Hermes config, routing, crons or permissions. No permanent deletion. TEMP is D:\Temp\pp-tmp (C: filled up today; check free space now and then). Inline python -c and heredocs are blocked: write script files. Meta spend: the rule is in R2\BUDGET.txt; read it now and before each new wave of subagents, and record your estimate.

## Finish
Write R2\FINAL-REPORT.md: per requirement DONE, PARTIAL or NOT DONE with evidence; test counts; what was played; GitHub commits and CI state; nodes used; spend estimate; what Nayil must do. Update R2\TRACKER.md as you go. Only when everything is finished or truly blocked, create R2\DONE.md. If you run low on turns, update TRACKER.md and exit without DONE.md; you will be restarted.

## Note for the orchestrator (21:10)
Run 1 subagents all failed (the Meta sign-in was not passed to nested launches). Fixed: spawn.py start now queues and the driver launches. Restart your four lanes with the existing briefs, then check after one wait that each log shows no "Primary auth failed".


## Round 3 orders (Nayil, 2026-12-02 about 23:15: "KEEP GOING why did you stop"). These override earlier text.
Run 2 declared DONE with work open. That was wrong. Reopen and finish: R07 Percy and Morgan sprites in the new style; R14 boss intro stance art; R23 navy captain and pirate sprites with the transform; R10 map and background makeover, judged frame by frame; R27 diverse NPCs whose colours match their battle sprite (change the pick logic if random picking prevents it); R19 a real chance-based relevant drop (add the schema field and GML); R02 trident passes to Zander when Percy is dead (build the tracking it needs); R22 fix Morgan blocking nothing (you have authority to move or rework it); any other PARTIAL or TODO row; qa_gate full stage run to completion (run it in the background, no 300 s limit); a real playtest that exercises EVERY one of the 30 rows, with vision judgement of the screenshots.
ART: your terminal has no model sign-in, so do not call image or vision functions yourself. Write R2\ART-JOBS.json (format in R2\art_run.py); the driver runs it and appends to R2\ART-RESULTS.jsonl, images in R2\art\. Poll that file. Use edit jobs with accepted battle sprites as sources for style, judge jobs for acceptance (both verdicts when Gemini answers). Then quantize and wire the images with the repo pipeline tools. Subagents also use this file; only one writer at a time (write when ART-JOBS.json is absent). Vision judging of playtest screenshots goes through judge jobs too (copy frames into R2\art\ first).
Subagents: spawn.py start works now (the driver launches them). Use up to 4.
Line endings: keep LF; check git diff --stat before commits. Commit locally with explicit paths when gates pass; do not try to push (no GitHub login here; Nayil pushes).
TRACKER.md: every row must be updated with evidence. Create DONE.md only when no row is TODO or PARTIAL unless you record a concrete external blocker for it.

## Wardrobe
R2\WARDROBE.md is binding for all art.


## Round 4 orders (coordinator check, 2026-12-03 about 02:30). Override earlier text.
Coordinator looked at contact-wardrobe.png and reran Pine (verify-r3). Findings:
1. Pine: 1 FAILED, tests/test_r3_world.py::test_look_to_encounter_mapping_matches_the_authored_frame_order. Fix the real cause, do not weaken the test.
2. In-game conversions are NOT acceptable although judges passed them. Boss stance: Zander turned into yellow and teal noise, no blond hair, jacket not light blue, faces gone. Percy: faces and beard are mud. Morgan pirate: red coat and black hat are gone (brown and tan, hat missing). Percy overworld: unreadable blobs. Morgan navy: faces muddy, clipboard-like white outline object in hand (remove it; clipboards were complained about).
Fix the conversion, not just the prompt: per-character palettes chosen from the source colours, split a sprite into layers with their own NES sub-palettes where one palette is too few (the full-screen boss splash especially), keep hat, coat colour, hair, skin and beard distinct, nearest-neighbour from source art that is already pixel art (detect its pixel grid instead of resampling). For Percy overworld use the same frame size the better overworld characters use, or a larger one with the code changes needed.
3. Judge rule from now: judge the IN-GAME frame, scaled 4x, beside the source, and ask: are hair, face, coat colour and hat clearly recognisable and matching? Reject if any is lost.
Also: R19 and R10 notes in TRACKER.md and FINAL-REPORT must match the code (drops were claimed added in the commit message); do the frame by frame map judgment for R10 on every map with screenshots.
Finish with contact-r4.png (source beside in-game 4x), full local suite, Pine, build, local commit with explicit paths, updated TRACKER and FINAL-REPORT-R4.md, then DONE.md.

## Round 7 orders (coordinator check, 2026-12-03). Small round, do only this.
1. Morgan pirate in game has NO HAT: the black tricorn vanishes (likely black treated as transparent or lost in conversion), leaving a floating white feather. Fix so the hat is clearly visible against the real battle background; add a test.
2. Boss stance: Percy's beard and hair read dark brown; the source is ginger. Zander's hair is speckled. Fix both if the palette allows.
3. Check every other sprite for the same lost-black bug.
Judge the in-game frame at 4x beside the source. Then Pine, build installed to output\PrimordialParadox, local commit with explicit paths, contact-r7.png, DONE.md. Do not redo anything else.

## Round 8 orders (Nayil, 2026-12-03, after playing build 06:31). 
Verbatim: "you teleport back to morgan's old spot despite defeating him at the bridge... there's an invisible wall at the bridge too.... where is the dealer npc on the map / what does the percy boss intro screen look like"
1. Bug: after defeating Morgan at the bridge the player is teleported back to Morgan's OLD spot. Morgan was moved in round 3: find every stale position (return point after battle, triggers, save position, scene actors). The player must stay where the fight happened. Add a test and reproduce it fixed in the running game.
2. Bug: invisible wall at the bridge. Find the collision or storm-gate cause; the bridge must be walkable whenever nothing visible blocks it, and any intended block must be visible with a line of dialogue. Walk it end to end in game, both after sparing and killing Morgan, and from an existing save made before this fix.
3. Dealer: Nayil cannot find the dealer. Verify in game when and where he appears; if he is hidden behind a late-game condition, make him findable on the quay in a normal run (after Morgan is fine), visibly distinct. Save a screenshot R2\r8-dealer.png and write the plain location in R2\ANSWERS-r8.md.
4. Capture the REAL in-game Percy boss intro screen (not a contact sheet) to R2\r8-boss-intro.png, plus 2 frames of its animation if any. If it looks poor, improve it toward Nayil's description in REQUEST.md and capture again.
5. Audit for the same classes of bug: any other stale positions after Morgan's move, any other invisible walls on any map.
Nodes, every round from now on (Nayil): use Pine (tests, parallel audits), Kaggle (GPU batch work where useful) and OpenCode as far as each can go; try each, log exact result or error in R2\NODES.md. OpenCode Go monthly quota was exhausted on 2026-12-02; try its other models or free models only if already configured, change no config.
Finish: tests per bug, Pine, build installed to output\PrimordialParadox, local commit with explicit paths, R2\FINAL-REPORT-R8.md (short), DONE.md.

## R8 addendum (coordinator looked at r8-boss-intro.png): NOT ACCEPTABLE. Fix before DONE.md.
- The top text box cuts off both heads. - Percy's navy uniform vanishes into the flat teal background (only head, gun, trident, hand float); Zander's legs vanish too. - Flat empty background and an empty bottom box.
Required: a dedicated full-screen intro: both fighters whole and large, no box over them, outlines or a contrasting backdrop (speed lines, diagonal split, sea blue against storm yellow, Yakuza or Pokemon Black 2 style), name and title in their own banner, slide-in animation, hide unused boxes, still fast. Capture 3 real in-game frames as r8-boss-intro-v2-1..3.png; judge: are both whole bodies and uniforms clearly visible.

## Visible testing (Nayil, 2026-12-03: "I want some visible testing happening for the next lil bit; learn from it")
Start now, alongside open work. Run the built game in a visible window on this PC with the repo play drivers (extend them as needed), at a watchable pace (human speed, pauses at each screen), one game instance at a time, for repeated sessions over at least 45 minutes: new game to Percy (spare and kill routes), Morgan bridge, bridge walk, dealer and shop sell, talk then fight yes and no, police collision, doors, save and Continue, boss intro. Use seeded save slots only through a copy; never destroy Nayil's saves (back them up first and restore after).
Capture screenshots, judge them with vision jobs, and watch for crashes in the logs.
LEARN: record every finding in R2\PLAYTEST-LESSONS.md (what was seen, cause, fix, the test or check that now catches it, and a general lesson for future rounds). Fix real bugs, add a regression test each, rebuild, replay to confirm. Print a short line to the log before each scenario so it can be followed.
Finish with Pine, build installed, local commit, PLAYTEST-LESSONS.md, DONE.md.

SAFETY (ScreenBlind may be locked on Screen 1): its lock window takes keyboard focus. Play drivers must check that the foreground window is the Primordial Paradox game immediately before EVERY key they send, and pause (never send) otherwise. Never send keys to ScreenBlind, never close or move it. Moving the game to Screen 2 is already handled.

## Visible test findings (coordinator, 2026-12-03 evening). Fix these.
1. R2\vis-main-003-pier.png: during a Deck Rat battle a stray HUD line reads "9 [bottle-like icon] 1 FROZEN" over the background under the enemy box. Nayil asked earlier "why is everyone frozen" and "does every npc have a bottle": ANSWERS.md said there is no frozen status; that was WRONG or incomplete. Find the code drawing it, explain it in ANSWERS.md, remove or redesign it so it is clear and never overlaps, fix the root state if something is stuck frozen. Check every battle for the same.
2. Same frame: the battle background is not cohesive behind the HUD, the bottom box is empty during enemy text, and Zander's battle sprite is a flat cyan silhouette unlike the new style. Fix.
3. tools\play_visible.py: later sessions are skipped because the driver's own synthetic keys reset the idle timer (exit 4 after session 1). Make sessions after an approved first one continue unless REAL user input is detected, keep the focus check before every key.
4. Judge vis-main-001..006 for the bridge walk (the pier walk ran into a rat fight) and record in PLAYTEST-LESSONS.md.
Do not pause or stop Codex yourself and do not use --force; the coordinator runs visible sessions. Finish with tests, Pine, build, local commit, DONE.md.

## Sound in visible tests
Nayil 2026-12-03: "The game window is allowed to have sound too". Visible test sessions (tools\play_visible.py and other visible drivers) must run WITH sound (do not set PP_MUTE=1; pp_launch must not force it for visible runs; headless or unattended runs stay muted). While there, check in the game log that music and effects actually play in each scenario, including the two kirin sounds and the battle hit cue, and record it in PLAYTEST-LESSONS.md.

## Round 10 close-out orders (coordinator, 2026-12-03 about 23:00). Small round.
1. About 30 source files are uncommitted and HEAD is still c224e91. Verify and commit with explicit paths.
2. Coordinator Pine run verify-r9 FAILED: all 3 shard uploads timed out (see D:\Temp\pp-pine-verify-r9.log). Likely the zip grew with R2 art and screenshots. Make the tree pass Pine (keep the zip small without weakening tests) and record real totals; run the full local suite too.
3. r8-boss-intro-v2: good, but both fighters' legs blend into the teal backdrop and the bottom third is empty. Fix contrast and use the whole screen.
4. List which of the "Visible test findings" are fixed with evidence (FROZEN line, empty bottom box, flat Zander sprite, play_visible later sessions, sound).
5. Do NOT open a game window before 00:15 on 2026-12-04 (Nayil is playing) and never touch save slots. Keep PP_DEMO and tools\demo.ps1 working.
FINAL-REPORT-R10.md, then DONE.md.

## Round 11 orders (coordinator, 2026-12-03 about 23:15).
1. data\project.json is part of this work: you are cleared to include it (and every other file the clean tree gate needs) in the commit. Review its diff first; never commit credentials or caches.
2. Commit attempt 2 failed the clean tree gate (33 failed, FileNotFoundError, starting tests\test_calm_world.py): find the untracked files the tree needs, commit them with explicit paths. Do not skip hooks.
3. Fix the remaining failures from pytest-r10.log without weakening tests.
4. Pine run with the smaller zip: record real totals.
5. Build and install into output\PrimordialParadox. Open no game window before 00:15 on 2026-12-04; after that only through the guarded drivers.
FINAL-REPORT-R11.md, then DONE.md.

## Round 12 orders (Nayil, 2026-12-03, playing build 22:19). Verbatim:
"Invisible wall in front of the blue house byh the top left of the map where Morgan used to be"
"Zanders battlesprite reverted to an old terrible non Castlevania version and he doesnt fit inside the textbox eww where was the old zander sprite....."
1. Invisible wall: remove the stale collision at Morgan's OLD spot / in front of the top left blue house (leftover blocker, marker, gate or collision cell from the round 3 move). Then audit EVERY map automatically for collision that has no visible cause (flood fill walkable tiles and markers against art) and fix all. Add a test.
2. Zander battle sprite: round 9's tools\make_zander_battle_r9.py replaced the good Castlevania style sheet. Restore the previous good sheet from git history (look at c224e91 and earlier, make_cv_sprites_v9.py and related; compare candidates visually and pick the Castlevania style one Nayil had), retire or disable the r9 generator so it cannot overwrite it again, and make sure Zander fits fully inside his battle box in every pose and every party size. The original "flat cyan silhouette" complaint was the coordinator's reading of one frame: do not redraw him; if he was drawn with a tint or status palette, fix that instead. Add a test pinning the sheet hash and the box fit. Capture R2\r12-zander.png in game (only through guarded drivers, after the hold) and a sheet of old versus restored.
Lesson for all lanes: never replace art Nayil has accepted without showing before and after.
Finish: tests, Pine, build installed to output\PrimordialParadox, commit with explicit paths, FINAL-REPORT-R12.md, DONE.md. These orders are in addition to round 11.

## Round 13 (coordinator, 2026-12-04 00:20)
Round 11 is closed, but Round 12 orders (invisible wall by the top left blue house; restore the Castlevania Zander battle sprite so he fits his box) were NOT done: there is no FINAL-REPORT-R12.md. Do Round 12 now, completely. Also: your R11 commit 72771e7 is not in this folder's repo (HEAD here is c224e91, the repo Nayil pushes to GitHub). State which repo holds it, and commit the same work into this repo too (explicit paths, no push). Game window hold: Nayil may be playing; open none before 01:30 and never touch saves.

## Verify (Nayil, 2026-12-04): "Make sure things are working as expected". After Round 12 and 13, run the full gates and a guarded in-game verification of every bug he reported on 2026-12-03 and 2026-12-04; write R2\VERIFY-R13.md with PASS, FAIL or NOT PLAYED per item and a screenshot each. This replaces the window hold.

## Disk rule (2026-12-04)
D: filled to 0 GB from pytest scratch (50 GB in D:\Temp\pp-tmp\pytest-of-naran) and stopped the run. It is cleaned. Run pytest with -p no:cacheprovider and --basetemp D:\Temp\pp-tmp\bt-<lane>, delete that basetemp after each full run, run at most one full suite at a time, and check D: free space before each. Resume Round 12, Round 13 and Verify; your partial R12 work is in the tree (audit-r12*, contact-r12-zander-candidates.png).

## Round 14 (coordinator, 2026-12-04): R12 restored the WRONG Zander.
Nayil complained while playing build 22:19, which already contained the R9 blond sheet. So the R9 sheet is the "old terrible non Castlevania version". His accepted Castlevania one is the art\make_cv_sprites_v9.py sheet as committed at c224e91 (top row "HEAD_c224e91_CVv9" in contact-r12-zander-candidates.png; the coordinator wrongly called it a flat silhouette). Do not let a vision judge override this.
1. Restore that exact CVv9 zander battle sheet (git show c224e91:game/sprites_src/chars/zander_battle.png), update build copies, retire any generator or pin that overwrites it, update the test pin.
2. Fit: in r13-battle-zander2.png his head still pokes above the top edge of his party box. He must sit wholly inside the box in every frame, phase and party size; test the drawn rectangle, not just the sheet. Also check the HP and WILL text in that frame is readable during the dodge phase.
3. Percy intro: feet should touch ground, not float.
4. Capture r14-zander.png in game (guarded driver), tests, Pine, build installed, commit in this repo, FINAL-REPORT-R14.md, DONE.md. Change nothing else.

## Round 15 orders (Nayil, 2026-12-04, playing the 02:40 build). Verbatim:
"Percy's overworld sprite is kinda chopped."
"also make sure characters are facing the right way when talking to each other sometimes they turn in a different direction while talking for no reason."
"Percy needs a much better battle sprite in like with the artstyle of the other battles.... Also Trident + Flintlock, come on"
"Intro boss battle screen does not transition into the battle properly"
1. Percy overworld: find why he looks chopped (frame size, origin, slicing, clipping behind tiles) in all four directions and walk frames; fix so he is whole and reads like the other good overworld characters.
2. Facing: in every dialogue and scene, speakers and listeners face each other and keep facing until something motivates a turn. Audit every scene automatically (face commands, idle wander, NPC turning on talk) and add a test.
3. Percy battle sprite: new, high quality, same art style and scale family as the other good battle sprites (compare side by side), modern Royal Navy uniform per WARDROBE.md, ginger beard, TRIDENT in one hand and FLINTLOCK pistol in the other, visible in every pose including gun attacks. Art via ART-JOBS (edit jobs from refs), conversion that keeps colours, judged in game at 4x. Show before and after: contact-r15-percy.png.
4. Boss intro to battle transition: play it in game, find what breaks (state, input, draw order, leftover card, jump or flash), make it a clean fast wipe into the battle. Capture a frame sequence r15-transition-1..6.png.
Do not touch Zander's sprite or other accepted art. Game window HOLD in BUDGET.txt applies while Nayil plays: do code and art first, play afterwards.
Gates: tests per bug, full suite, Pine, build installed, commit in this repo, FINAL-REPORT-R15.md, DONE.md.

## Round 16 orders (Nayil, 2026-12-04, still playing). Verbatim:
"Foes shouldn't be that afraid, we want them to still pose a challenge even if you kill... basically I want turns under fear to increase starting from level heat 3 and up, not no fear before heat level 2. Heat should go back down after you stop killing NPCs for a but whether you stop engaging or mercy them"
"and why is the gull frozen"
"police dont always start battle when coliding with you, seems YOU need to colide into THEM for it to work..."
"bullets for the Dog Unit's bark bark have no art... issues with some bulets having no art in general, Make sure bullet art is appropriate to the character"
"sometimes intro text in a battle goes by before you can read it (you dont even press z and it skips)"
"equip menu needs to be more intouitive. its not clear which weapon is being selected when looking..."
"looking at an item in battle menu should tell you what it does. also need an option to reequip weapon mid battle?"
"NPCs should disappear once you've killed them, seems like sometimes theyre staying around....."
"also wheres the solent student npc (direction wise on the map) (find solent uni jokes from students online, it's the redbrick university in the same city of Souhtampton butperceived as inferior to the university of southampton)"
"sometimes Percy clips into parts of buildings; let's do a comprehensive clipping check."
"use as much meta as possible, I shouldt have 130 $ still lying around after all this work. use it, use it, use it. Also Kaggle and Pine (Gemini? Hermes? OpenCode)"
"you orchestrate, plan, chec."
Coordinator notes:
- Fear rule: read it as: no fear effect below heat level 3 ("not no fear before heat level 2" means none before that), from heat 3 up the number of turns an enemy is under fear grows with the level but stays short (no 99 turn fear); foes keep fighting. Heat decays after a quiet period with no kills, whether he avoids fights or spares. Note the interpretation in the report.
- Re-equip mid battle: an EQUIP command was built earlier; check it is visible and works, make it obvious.
- Intro text: must never advance without a Z press after the full crawl (check held keys and carry-over presses).
- Police: contact must start the battle whichever side moved.
- Solent student: Solent University is a post-1992 university, NOT redbrick; the University of Southampton is the redbrick one. Nayil's sentence mixes these up: write the jokes with the correct facts, affectionate student rivalry only, original wording (no copied posts), no slurs, no real people. If web search is unavailable write original jokes and say so. Say the NPC's tile and compass direction from the quay start in ANSWERS-r16.md, and make the NPC findable.
- Every bullet pattern: automated check that each bullet has art that exists and fits its character; draw missing ones via ART-JOBS.
- Clipping: automated all-maps collision versus art sweep for Zander, Percy, NPCs, police.
- Explain in ANSWERS-r16.md why the gull is frozen.

## Crash found 2026-12-04 13:26 (Nayil's game closed)
pp_crash.log: obj_pp_game.vk_backtick not set, in pp_input_text_step (lane G fix f0048 used vk_period, vk_comma etc, which do not exist in GameMaker). Crashes any text entry, including live talk. Coordinator replaced them with numeric Windows key codes in pp_input.gml. Keep that, add a test that fails on any undefined vk_ constant in GML, include it in your commit, and audit for other undefined built-in names.

## Round 17 orders (Nayil, 2026-12-04). Verbatim: "say it yourself with pompey.... the game appears to still want very specific responses to up the mercy meter. Lets get that improved; characters responses to what you are saying should make sense and mercy should go up accordingly to what you say and if it makes sense and is good for the situation." "meta first, then local llm if thats not available; then recorded answer then scripted fallback"
Coordinator findings: (a) PP_TALK_LIVE_MODE is "replay", so the server got no request from his Pompey fight; (b) POST /talk for ped_pompey_fan returns HTTP 400: only the sailor judge exists.
Required: live is the default; order is meta, then local model, then recorded answer, then scripted fallback, never blocking. A persona and judging rubric for EVERY talkable enemy and NPC (built from data: who they are, mood, what would win or annoy them, banter tone with light British swearing), history aware. Mercy change scales with how sensible, relevant and fitting the line is (graded, positive, zero or negative), the model still only picks from a bounded verdict scale mapped by data. The reply must respond to what was actually said. No keyword matching in live mode; make the offline fallback far more forgiving too. The game must start the talk server itself or the launch scripts must (tools\run.ps1, tools\demo.ps1 and a new tools\play.ps1 that starts server and installed build, no rebuild). Show on screen whether the answer was LIVE, LOCAL, RECORDED or FALLBACK. Evaluation: at least 10 free lines per character against the real server with expected direction, report agreement; use Meta and the local model. Include the vk_ crash fix and its test.
Art note: the R15 art lane got MetaKeyMissing because it ran art outside the queue. Art ONLY through R2\ART-JOBS.json (smoke job smoke-r17 passed at 13:32). The new Percy battle sprite must be real new art, not a recolour. Gemini judge fails FileNotFoundError on every job: find the cause in art_run.py or ai_client and fix if it is a code fault.

## Restart 2026-12-04 13:55 (coordinator)
The last run stalled in repeated 280 s waits. Priority order now: (1) Round 17 live talk and the vk_ crash fix, (2) finish Round 15 including REAL new Percy battle art through ART-JOBS, (3) Round 16. After each of those three: tests, build installed, commit, short report, so Nayil gets improvements early. Delegate to subagents; keep your own context small.

## Percy battle sprite (coordinator, 14:40): the 24x32 versions in contact-r15-percy.png are NOT acceptable (mud, rejected by judges too). Percy as the boss ENEMY must use the large enemy format like morgan_navy_big (64x80 or the size the best battle sprites use), converted with the per-character palette method that worked for Morgan and the boss stance, new art via ART-JOBS from the accepted boss stance Percy: ginger beard and hair, navy uniform, white shirt, gold stripes, trident in one hand, flintlock in the other, all clearly readable. The small party sprite for recruited Percy may stay 24x32 but must be clean. Check where pp_battle_director draws him and change the draw code if needed. Show source beside in-game 4x in contact-r15-percy2.png.
