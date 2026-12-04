# Final report, round 2 run 1 restart (2026-12-04)

Priority order from the BRIEF restart note: (1) R17 live talk plus the vk crash fix, (2) finish R15 including real new Percy battle art, (3) R16. All three are done as below, with one honest PARTIAL.

## R17 live talk: DONE
- Live is the default (PP_TALK_LIVE_MODE "live"), replay stays as an explicit mode.
- Persona and judging rubric for every talkable id, built from card data (win_with, annoy_with, topics, banter). No keyword matching in live mode. Mercy is graded on the bounded verdict scale (soften +20, nudge +5, none 0, setback -10).
- POST /talk works for every talkable id including ped_pompey_fan, no 400.
- Talk box shows LIVE, LOCAL, RECORDED or FALLBACK.
- run.ps1 already started the server, demo.ps1 now does too, new tools/play.ps1 starts the server and the installed build with no rebuild.
- Eval in eval-r17.md: 400 local calls, 244/400 agree (positive 184/200, negative only 4/40, local model too forgiving, recorded). Meta Pompey 10/10. Meta first in the ladder is load bearing.
- vk crash: numeric codes kept in pp_input.gml, tests/test_r17_vk.py fails on any undefined vk_ constant (audit of 51 GML files clean), test_lane_g_fixes pin updated.
- Orchestrator fixed the superseded replay pin in tests/test_talk_live.py.

## R15: DONE except Percy battle art PARTIAL
- R15-1 Percy overworld: whole in all four directions, PLAYED (r15-percy-ow-1..4.png, vision PASS, music 5 in log).
- R15-2 Facing: shipped audit 0 offenders, 18 tests. In-game capture missed the talk (r15-talk-face frames show no dialogue), so in-game facing is NOT PLAYED, recorded honestly.
- R15-3 Percy battle sprite: PARTIAL. Genuinely new model drawn art, strip C Meta ACCEPT twice, wired sheet REJECTED by the wired judge twice plus art3 twice on weapon legibility at 24x32 (quoted in REPORT-r15-art2.md and REPORT-r15-art3.md). Code checks pass (trident and flintlock pixels in every frame, box fit, nes_check). Best sheet kept, hash f07830fb28aabbfea8dec3e3d61cb519a15aaeaa868df9b30e1c05946425386c. This is the one open item.
- R15-4 Transition: PLAYED. Sequence shows overworld dialogue, bridge encounter text, stance with PRESS Z, no stuck state or flash (r15-transition-1..6.png, vision judged). Battle menu after stance not captured.

## R16: DONE, with one correction
All 11 items in REPORT-r16.md and ANSWERS-r16.md (fear from heat 3, heat decay, gull bob explained, police contact either side, 81 bullet frames resized with a check over all 27 patterns, intro text waits for Z, equip highlight and item descriptions, killed NPCs gone, Solent student at tile (36,9) east south east from the quay start with original jokes, clipping sweep).
- Orchestrator correction: the quay row 26 crane collision change was wrong (overhead tiles on the above plane, walkable by design) and has been reverted. Details in the REPORT-r16.md addendum.
- Orchestrator fixed 7 stale pins across test_morality, test_police_wanted, test_calm_world, test_r9_battle_hud, test_three_battles and test_r16_full_list.

## Gates (real output)
- Full suite: 3368 passed, 3 failed, 49 skipped, 61 xfailed, 9 xpassed in 883.79 s (pytest-r17b.log). The 3 failures are the known baselines, each re-verified isolated this run: counterpoint 1 passed, meta_client 1 passed with PP_META_REASONING unset, osm 1 passed under system python.
- Pine r2-r17-final: all 3 shards completed, EXIT=0 (pine-r17.log, zip 38,740,325 bytes, 244 files).
- qa_gate: audit ok, tests FAIL only on the same 3 baselines, 3368 passed (qa_gate-r17.log).
- Audits: check_data all pass, check_assets_complete 0 missing, check_text_fit 2785 strings 0 offenders, audit_gml_calls 1035 functions 0 problems, audit_xref 0 errors 9 warnings.
- Build: BUILD PASS via tools/integration_build.py, installed into output/PrimordialParadox (build-r17.log).
- Playtest: tools/play_r15_verify.py EXIT=0, saves restored, no game process left, music 6 and encounter 3 in the log (play-r15.log).

## Nodes used
- Local subagents via spawn.py: r17-talk rc 0, r16 rc 1 (work complete, stale pins flagged and fixed by orchestrator), r15-art2 rc 0, r15-art3 rc 0.
- Pine cloud: r2-r17-final EXIT 0.
- Meta image and vision via the art driver: edit and judge jobs ran, smoke-r17 passed, strip C ACCEPT. Gemini judge: FileNotFoundError cause found and fixed by the orchestrator (art_run.py swapped vision arguments), afterwards Gemini answers or times out (logged). Gemini key is not set in this shell, so gemini verdicts are mostly TimeoutError or AIError.
- Kaggle: not used, no GPU batch work needed. OpenCode: quota exhausted, not tried again. Astra: no credit.

## Spend estimate
Meta spend this run is small: about 12 image or judge jobs in the R15 art waves plus the R17 eval Meta calls (10 Pompey). The ledger in data/ai_ledger.csv carries the per call estimates. Well under the 125 USD budget in BUDGET.txt.

## What Nayil must do
- The one open item is R15-3 Percy battle art: the new sheet is in the build, but the wired judge still rejects weapon legibility at 24x32. Options: accept the new sheet as is, or order another conversion pass with larger weapons. No DONE.md is created because that row is PARTIAL.
- Push: this commit is local only in this repo (HEAD was deb7ac0 before it). Nayil pushes and reads CI.
- In game, try TALK on Pompey: the answer should now be LIVE with a graded mercy response.
