# QA review log (2026-12-01)

## Gemini review (PP_AI_BACKEND=gemini)
Not obtained: the free tier answered 429 (limit 20 requests per day) after 3 attempts. No tokens were spent.

## Muse Ember review of the audit and gate design
Prompt: audit, qa_gate docstring, ci.yml and the QA.md gate table; asked for a blunt ranked review.

1. Baseline is a ratchet only if enforced with decay, Risk high. Non strict xfail means fixed tests become XPASS and still pass the gate, so debt can silently vanish from attention and new passes hide. Worse, your listed failures can keep failing forever with no deadline, owner, or burn down metric. Sound version: strict xfail, separate by environment, expire every row, and fail when XPASS occurs.
2. Baseline currently hides real regressions, Risk high. 29 rule breaches such as gml_policy, audio_drift and content_cleanroom are normalized as expected. That teaches developers red is normal. A ratchet must shrink, not bless, debt.
3. Stage order is wrong, Risk high. Audit before tests is fine, but cheap text tests run before anyone proves the game builds, launches or loads a real save. Current order lets a green gate ship a crash like map.width and a calm gate that fails only in play. Correct order: build and smoke launch first, real save walk second, data audit third, broad pytest fourth, scripted playtest fifth, manual signoff last.
4. Unit and integration split is fictional, Risk medium. One pytest run, name based separation, and GML as text proves consistency, not behaviour. Add markers, require integration tests to execute generated data and simulate bullet patterns against real files, not strings.
5. CI additions needed, Risk high. Add strict baseline check, missing input check as hard fail, clean checkout run, pinned dependency lock, artifact upload for results, failure count trend, and a Windows job that builds and boots the game. Also add scheduled full run and branch protection requiring CI plus hook installation verification.
6. Audit verdict is honest, Risk low. Partly, with 64 real failures, is fair and evidence based. It correctly refuses to call text agreement runtime proof and admits manual playtest was headless and incomplete. Its weakness is optimism that documentation and hooks equal enforcement, they do not until CI is mandatory and the baseline shrinks.

## What was adopted
1. Ratchet: tests/known_failures.json has max_rows and qa_gate fails when rows exceed it (rows may only shrink).
2. check_test_inputs added to the audit stage, advisory until the 4 missing inputs are committed (--strict makes it a gate).
3. Not adopted yet, listed as gaps in docs/QA.md: strict xfail with expiry, build and boot smoke stage, real save walk, Windows CI job, dependency lock.
