# Node usage log, round 2

| node | when | what | result |
|------|------|------|--------|
| local subagents (4 max) | 2026-12-02 start | lane-combat, lane-ui, lane-world, lane-art via spawn.py muse-ember-1.0 | running |
| spawn.py restart (continuation) | 2026-12-02 21:05 | queued 4 lanes, started driver proc_c56e8de80dcb | FAILED: all 4 logs show Primary auth failed, fallback nous stepfun 404, rc 1 in under 1 min. Driver killed. Nested hermes CLI in this terminal harness has no Meta sign-in (gamedev profile default is opencode-go/deepseek). Switching to native subagents (delegate_task) which use the orchestrator session backend. Spend on failed attempts: negligible, no model tokens burned except 404 fallback. |
| Pine cloud | pending after lanes | full suite shards 3 name r2-final | not yet run |
| Gemini | pending | second opinion via ai_client PP_AI_BACKEND=gemini | not yet run |
| Kaggle GPU | pending | batch art candidates if needed | not yet run |
| OpenCode Go | pending | try once, monthly quota was exhausted about 9 days on 2026-12-02 | not yet tried |
| Astra | pending | was out of credit 2026-12-02 | not yet tried |
| Hermes kanban | pending | backburner per REQUEST | not yet tried |
| Continuation run 2 (2026-12-02 evening): delegate_task subagents unavailable (delegation budget 0/2 for this one-shot run), so the orchestrator did all lanes inline. Meta image/vision via tools/meta_client.py: no MODEL_API_KEY/META_API_KEY in this shell, generate_image fails MetaKeyMissing, nothing sent. Art lane (R07, R14 image, R23 sprites) blocked on key. Gemini via tools/ai_client.py PP_AI_BACKEND=gemini: key MISSING, dry-run only. OpenCode CLI present (v2.0.15), trivial prompt answered "ok" from home dir; native path from repo cwd fails on MSYS path conversion. Pine/Kaggle pending for gates.
- Run 2 gates (this run): Pine r2-final exit 0, all 3 shards completed (2 needed an upload retry). Build PASS via tools/integration_build.py. Clean full suite 3189 passed, 2 failed (both known-baseline, pass in isolation and under system python, re-verified). Manual playtest: tools/play_quay_demo.py, 150 s, 74 frames in D:/Temp/probe_*.png, process closed code 0, HEAT/MERCY HUD seen by vision on 2 frames. Kaggle not run (no art batch possible without a key). Spend: no Meta credits used this run, estimate stays well under the 32 USD stop point. |

## Gates log (commands with output)

- 21:20 (Claude): round 2 subagents had failed on Meta sign-in; spawn.py now queues launches via the driver and retries on fallback. Restart: spawn.py drive. Check lane logs for "[driver] attempt" lines.
| Pine cloud | 2026-12-03 R7 | full suite shards 3 name r2-r7-final2 (first attempt r2-r7-final killed: zipped tree while percy_ow_r3 was clobbered by a stale make_r3_art target, restored and rerun clean) | exit 0, 3074 passed 0 failed (876+1208+990), compute 0.0462 USD plus LLM 0.3515 USD |
| R8 nodes | 2026-12-03 | Gemini dry run; OpenCode try; Kaggle decision; Pine after full suite | Gemini: key MISSING, dry run only, nothing sent. OpenCode CLI v2.0.15 present; from repo cwd fails on MSYS path conversion; from home: model opencode-go/deepseek-v4.0 unavailable (monthly quota exhausted). Kaggle not run: no art batch this round, no GPU work needed. Pine: pending full local suite, then run name r2-r8-final. |
| R10 nodes | 2026-12-03 run 1 | Pine zip fix, OpenCode/Gemini/Kaggle carried from R9, no game window before 00:15 2026-12-04 | Pine: zip 52,567,710 timed out on verify-r9, fix in pine_offload.py _slim_skip (R2 evidence images stay home, no test reads them), zip now 38,393,475 bytes, run r2-r10-final pending suite. OpenCode/Gemini/Kaggle: R9 log stands (quota exhausted, Gemini key missing, no GPU work). |
