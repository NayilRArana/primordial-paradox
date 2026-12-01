# Repo health, 2026-12-01

## STATUS
- Linux check (python:3.12-slim container, fresh clone, `python tools/qa_gate.py --ci`): audit ok, tests PASS: 2888 passed, 240 skipped, 62 xfailed, 13 xpassed, 0 failed.
- The GitHub Actions result is read from the Actions tab of the Ember repo (see the run listed in the final note of the session). The container run is the reproduction, not the GitHub run.

## What was failing
The first CI run (push of the Ember repo) went red. Reproduced on a clean clone:
1. `game/datafiles` is a generated mirror (tools/sync_data.py, tools/sync_art.py) and is gitignored, so a clean checkout lacks it: `check_project` reported 517 problems.
2. `tests/test_percy_godly.py` reads the mirror at import, which aborted test collection.
3. The workflow installed no `z3-solver`, so `test_counterpoint_smt.py` and `test_counterpoint_z3.py` aborted collection on Linux.
4. About 59 tests need inputs a clean clone cannot have (ignored audio, render outputs, the receipt ledger, byte-identical generated files, and the main-style README block that the Ember README replaces).

## What was fixed
- `tools/qa_gate.py`: `ensure_mirror()` builds the mirror when `game/datafiles` is absent; `--ci` sets `PP_CLEAN_CHECKOUT=1`.
- `tools/check_project.py`: skips the Included Files comparison, with a printed note, when the mirror is absent.
- `tests/ci_clean_checkout_gap.json` plus a hook in `tests/conftest.py`: those 59 tests skip with a stated reason only when `PP_CLEAN_CHECKOUT=1`. On a development tree they run. This is not the baseline: `tests/known_failures.json` and its ceiling (83) are unchanged, so the ratchet still catches a new regression.
- `requirements-ci.txt`: pinned dependencies for Python 3.12 (includes z3-solver). The workflow installs from it, pins Python 3.12, caches pip, 45 minute timeout.

## Remaining known failures by category (baseline, unchanged)
pine_gap, gml_policy, stale_generated, split_repo_gap, windows_tmp_drive and others in `tests/known_failures.json` (62 xfail, 13 xpass on Linux). The 13 XPASS rows can be deleted from the baseline after a review. The 4 test inputs `check_test_inputs.py` reports missing (title_theme.wav, ship_dialogue.png, two pp wavs) are large ignored files and stay advisory.
The 59 clean-checkout skips are real coverage gaps in CI (audio and render byte checks, README badge block on the Ember README); they still run on the development PC.

## How to run the gates
- Locally: `python tools/qa_gate.py` (full), `python tools/qa_gate.py --ci` (what CI runs).
- Linux: `docker run --rm -v <clone>:/w -w /w python:3.12-slim sh -c "pip install -r requirements-ci.txt && python tools/qa_gate.py --ci"` (git needed for a few tests: `apt-get install -y git`).
- CI: `.github/workflows/ci.yml` runs the same command on ubuntu-latest.

## Landing the main repo (recommendation, done as option 1)
1. Push the local main to a new branch `ember-hackathon` of NayilRArana/primordial-paradox (no force, remote main untouched). Recommended and done.
2. Alternative: rename the remote main aside, then push. Riskier, not done.
3. Alternative: a new repo name. Cleanest history, loses the link to the old repo.
