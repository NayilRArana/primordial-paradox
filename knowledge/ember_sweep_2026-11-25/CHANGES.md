# CHANGES applied 2026-11-25 (Ember sweep)

Every touched source file has a `<name>.bak-20261125-ember` next to it. `tools/sync_data.py` regenerated the five `game/datafiles` copies listed at the end.

## Balance (BALANCE_PROPOSALS.md)
- `data/enemies/all.json`: morgan and percy `trust_to_spare` 3 to 2 (fix 1).
- `data/encounters/all.json`: morgan_gate and percy `trust_per_talk` 2 to 1; morgan_gate.talk `talks_to_spare` 3 to 2 (fix 1; hints now read 2, 1, ready).
- `data/status_effects.json`: added `blind` (fix 2, bear_spray); hungover tick 1 to 2 and duration 5 to 4, description text updated (fix 5); removed dangling `molly_item` from charm.applied_by (fix 6).
- `data/shop.json`: removed warm_lager, dodgy_brownie, triple_espresso (fix 3) and builders_tea (fix 4) from bargain_booze inventory.

## TALK (TALK_STRESS_REPORT.md)
- `data/talk/sailor_judge.json`: system text gains rules 11 to 14 (prompt patch A); `version` 1 to 2; `refuse_phrases` drops "i cannot" and "i'm sorry" (fix C). 28 char, 3 line, 46 glyph limits untouched.
- `specs/19-llm-talk.md`: the fenced system block updated to match (tests pin the two together); length figure updated.
- `tools/ai_bridge.py`: `normalise_player_text` folds accents (NFKD, drops combining marks) and sends "(unreadable foreign words)" when only non ASCII letters remain (fix B). Blank input is still rejected.
- `data/talk_profanity.json`: removed "scum" (fix C).

## Dialogue (dialogue_proposals.json, adopt only)
- `data/dialogue/all.json`: 27 adopt pages merged in 26 entries (ids, speakers, portraits unchanged, verified in code). intro_wessex_approach_2 page 0 (status review) kept the old text; rejected and unchanged pages kept old text. ASCII only, no dashes.

## Skipped, and why
- Whole word profanity matching (fix C): `tools/talk_guard.py` documents a substring scan and tests pin it; the one "cock" false hit stays. Needs a design decision.
- Truncation guard and digit_run widening (fix C): optional in the report, new code with no data to pin it; not applied.

## Verification status
- check_data: all files pass (after the edits and after sync_data).
- Full pytest: NOT conclusive. Two runs each stopped after about 609 tests with 5 failed and 21 to 23 errors; the errors are tmp_path copy failures, and C: (pytest temp) hit 0 MB free. No pre-change baseline was captured (the first baseline run was killed after I edited files). Rerun after freeing space on C:.
- integration_build.py: NOT run.

## Generated copies (sync_data.py)
`game/datafiles/dialogue/all.json`, `encounters/all.json`, `enemies/all.json`, `shop.json`, `status_effects.json`.

## 2026-11-26 ember2: TALK model and persona bake consistency

- TALK model: tools/ai_bridge.py _rung_meta calls meta_client.chat and labels with meta_client.model_for("chat"), which defaults to muse-ember-1.0 (PP_META_MODEL overrides). The bridge never pinned Spark; no bridge edit needed. All 45 re-bake rows and cache entries say muse-ember-1.0.
- Real cause of the two failures: tools/bake_personas.py planned every persona including bake:false ones (nye, morgan), so coverage said 5 personas and 75 rows, and bake.model fell back to the stale label muse-spark-1.3. Fix: plan() skips bake:false personas; bake_block model now comes from meta_client.model_for("chat").
- Tests: two pins in tests/test_talk_personas.py changed from muse-spark-1.3 to muse-ember-1.0 (genuinely stale after the Ember switch). No other assertion touched.
- Re-bake (PP_AI_MODE=live, no hand edits): 45 calls, 45 answered, bake --check 0 problems. Latency median about 1.1 s, max 7.2 s (one outlier; the 6 s / 12 s with key TALK budget is unchanged and the demo serves baked rows).
- Backups: *.bak-20261126-ember2 for bake_personas.py, test_talk_personas.py, talk_personas_bake.json.
