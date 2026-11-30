# Key hygiene, pre-public scan, 2026-10-26

Card t_19aa6caa, lane security-organization-audit. Node: desktop (local Windows 11 host, git-bash). No Pine or Kaggle node was used for any command in this page.

VERDICT: the repository is clean, the host is not. No copy of any of the three keys exists in `D:\AI Agent Automations\Shared` (11.36 GB, 136,923 files, including history since 2026-10-22) or in `D:\AI Agent Automations\Private` (4.34 GB). Two of the three keys do exist in plaintext outside the repo: eight terminal snapshot files and one transcript row.

This page has two parts, as the card asks. Part A is checklist item 3 (is there a key in the repo, by name, prefix and entropy). Part B is the t_c6ed6a1c handoff (where did the three printed values land). Part B is the reason the verdict says "the host is not": the repo passing is a property of the repo, not a statement about the machine.

---

## 1. What changed since the 2026-10-22 page

`KEY-HYGIENE-2026-10-22.md` scanned `projects/primordial-paradox` only, and its scope line said so. This scan covers the whole `Shared` repository: the tracked tree at HEAD, the whole working tree including ignored files, and two slices of history (everything since 2026-10-22, and the whole life of `primordial-paradox`).

Two of its gaps are unchanged today, measured again this morning:

| check | 2026-10-22 | 2026-10-26 |
| --- | --- | --- |
| `id_rsa` covered by a `.gitignore` rule | no | no (`git check-ignore` returns nothing for it) |
| any tracked `.pem` or private key file | none | none (`git ls-files` shows only `.env.example` files) |
| rotation of the printed keys | not done | not done (the registry still holds the same three values) |

## 2. Control: the scanner was proven able to fire before it was trusted

A scan that reports zero has to be shown capable of reporting non-zero. `control_scan.py` builds twelve synthetic cases at run time (from parts, so the control file on disk contains no key shape) and asserts the classifier's verdict for each: a bare 39 character Google shape, a Google shape assigned to `GEMINI_API_KEY`, an AWS key id, a PEM header, a Kaggle shape, a Pine shape, a 48 character alphanumeric token with no known prefix (must be caught by entropy, not by name), and a JWT. Three negative cases prove it does not fire on everything: an environment read at call time, a redaction regex, and a sha256 hex digest (which must not even reach the entropy net). A twelfth case runs the real project lines. Result: **12 of 12 as expected, 0 failures**. The scanner is deterministic code with a declarative pattern list; no model decides whether a line is a key.

Nothing in this scan prints a value. Every probe prints a name, a length, an entropy and a 16 hex character fingerprint, and every hit line is shown masked (`[MASKED-TARGET]`). The masking is applied after the three real values are located, so a real value cannot survive into the output by being the thing that was not masked.

## 3. Part A: is there a key in the repository

Five passes, one command, one HEAD recorded at the start of the run (`4534bbd365af9be3c664c452b73065fda2c6c71b`).

| pass | scope | files | bytes or lines | pattern hits | value-class hits | elapsed |
| --- | --- | --- | --- | --- | --- | --- |
| A | tracked tree at HEAD, every text blob | 4,275 | 95,497,416 bytes | 693 | 17 | 53.2 s |
| B | the same tracked files as they sit on disk | 4,618 | (shares the disk pass with C) | 1,402 | 17 | (shares C) |
| C | whole working tree, ignored files included | 138,246 | 5,936,280,231 bytes | 4,185 | 303 | 952.7 s |
| D | `git log -p` since 2026-10-22 | 410 commits | 165,607 changed lines | 276 | 4 | 13.9 s |
| E | `git log -p` over all of `projects/primordial-paradox` | 308 commits | 372,979 changed lines | 281 | 2 | 17.0 s |

Working tree composition for pass C: 4,618 tracked, 9,743 untracked, 71,990 ignored, 51,895 in no git list. The ignored files matter for the answer even though git would not publish them, because a folder zip is not a git clone.

Per-pattern counts, all five passes:

| pattern | A | B | C | D | E | total |
| --- | --- | --- | --- | --- | --- | --- |
| `GENERIC_KEY_NAME` | 464 | 757 | 2844 | 145 | 162 | 4372 |
| `GEMINI_API_KEY` | 74 | 209 | 464 | 26 | 63 | 836 |
| `PINE_SANDBOX_API_KEY` | 37 | 164 | 234 | 37 | 8 | 480 |
| `KAGGLE_API_TOKEN` | 32 | 170 | 216 | 32 | 9 | 459 |
| `META_API_KEY` | 24 | 37 | 71 | 21 | 25 | 178 |
| `HF_TOKEN_NAME` | 1 | 1 | 131 | 0 | 0 | 133 |
| `GOOGLE_KEY_LOOSE` | 17 | 17 | 75 | 3 | 2 | 114 |
| `OPENAI_API_KEY` | 16 | 16 | 26 | 0 | 5 | 63 |
| `KAGGLE_USERNAME` | 8 | 8 | 26 | 8 | 0 | 50 |
| `AZURE_OPENAI_API_KEY` | 5 | 5 | 13 | 0 | 5 | 28 |
| `ANTHROPIC_API_KEY` | 7 | 7 | 9 | 0 | 0 | 23 |
| `PINE_API_KEY` | 1 | 4 | 16 | 1 | 0 | 22 |
| `GITHUB_TOKEN_NAME` | 2 | 2 | 16 | 0 | 0 | 20 |
| `OPENAI_SHAPE` | 2 | 2 | 12 | 0 | 0 | 16 |
| `JWT_SHAPE` | 0 | 0 | 16 | 0 | 0 | 16 |
| `KAGGLE_KEY` | 2 | 2 | 4 | 2 | 2 | 12 |
| `GOOGLE_KEY_PREFIX` | 0 | 0 | 5 | 0 | 0 | 5 |
| `PEM_PRIVATE_KEY` | 0 | 0 | 5 | 0 | 0 | 5 |
| `SLACK_TOKEN_NAME` | 1 | 1 | 1 | 1 | 0 | 4 |
| `AWS_ACCESS_KEY_ID` | 0 | 0 | 1 | 0 | 0 | 1 |

The classifier sorts every hit into `name` (the string `PINE_SANDBOX_API_KEY` appearing in code that reads it), `prefix` (a known key prefix such as `AIza` with nothing after it, or after it a value), `prefix-in-code` (the prefix appears inside a redaction regex or a detector), and `value` (a whole key-shaped literal). 343 hits across the five passes are `value`. Every one of them was triaged.

### 3.1 What the 78 value-class lines in the working tree actually are

78 distinct file and line pairs, 42 files, sorted by a path rule rather than by eye:

| class | lines | files | what it is |
| --- | --- | --- | --- |
| vendored dependency | 33 | 17 | `site-packages`, `venv`, `node_modules`: huggingface_hub docstrings and README examples, sklearn CSS class names matched by the `sk-` shape, dotenv README examples, a `jose` PEM constant |
| captured data | 25 | 12 | scraped page captures, feed caches, run reports under `job-search-system` |
| test fixture | 12 | 7 | `tests/`, `fixtures/`, `synthetic_contains_secrets.yaml`, azure policy tests, a fake key in `pine/tests/test_real_sdk.py` |
| env var names | 6 | 5 | `_ENV_KEY = "PINE_SANDBOX_API_KEY"`, `token_env = ...`, `$keyName = "..."` in the rotate scripts |
| document output | 2 | 1 | a commented base URL pair in a rollback config |

**Zero of these lines contains a literal equal to any of the three values** (that comparison is done by fingerprint, see Part B, and it is also how the 343 value-class hits were checked against the real values). The classifier cannot tell a CSS class from a key, which is why 9 sklearn `_repr_html` lines appear (class names such as `.sk-global` and the test assertions that name them); that is a known, stated limit of a shape rule, not a finding.

### 3.2 Three key-shaped values in the tree that are not ours

Ignored files, so a git push would not carry them, and a folder zip would. Listed so they can be dealt with before packaging:

| file | line | what it is |
| --- | --- | --- |
| `projects/job-search-system/reports/apply-batch-20261015/truveta-form.html` | 63 | a 39 character Google key shape (entropy 4.56) inside the page's `window.ENV` block, twice; a third party's browser key, not ours |
| `projects/job-search-system/scratch/probe2/jobsacuk.txt`, `probe3/jobsacuk-rss2.txt`, `probe3/jobsacuk-rss3.txt` | 59 | a 40 character hex `apiKey` in the page's own config, in the scraped text |
| `projects/job-search-system/reports/rush/ashby-supply-20261018T*.csv`, feed caches under `cache/` | 30 | 277 character JWT-shaped tracking tokens inside ad links embedded in job descriptions |

### 3.3 History

Both history passes found no key value. Pass D's four value-class hits are the same two env var name lines that pass A found (`pine_client.py` line 110 and `kaggle_r7.py` line 646), re-read as they were added in their commits. Pass E's two are the `kaggle_r7.py` line. No commit in either range contains a key-shaped literal.

### 3.4 The entropy net, and why it is reported as a calibration result and not as a finding

The entropy rule (any 30 character or longer token with entropy at or above 4.2) is not a discriminator on this repository. Measured: 464,923 candidates in pass C, 13,282 of them on distinct tracked lines. Tightening the rule to what any issued key satisfies (32 characters or more, at least one digit, at least one uppercase letter, entropy 4.3 or more, no more than one dash per 15 characters) still leaves 3,617 distinct tokens over 4,172 tracked lines, and the largest groups are path fragments inside `catalog/audits/2026-09-30-codex/FILE-MAP.html` and `inventory.json` (18 occurrences each) and prose inside job descriptions. Long hyphenated words in markdown score above 4.2 as easily as a base64 key does.

So the honest statement is: the entropy dimension was measured, its survivors are dominated by path and prose fragments, and the pattern list is what actually discriminated on this repository. A later scan that wants entropy to carry weight needs a rule with a character class or a context clause, not a length and an entropy threshold.

## 4. Part B: where the three printed values are

Method: read the three values once, then search for the exact bytes. Byte equality is an exact test that works inside SQLite files, logs and binaries, and it cannot be fooled by a nearby word. Line numbers are recomputed at read time.

| root | files | bytes | hit records | elapsed |
| --- | --- | --- | --- | --- |
| `D:\AI Agent Automations\Shared` | 136,923 | 11,363,573,540 | 0 | 1,408.3 s |
| `D:\AI Agent Automations\Private` | 13,748 | 4,344,286,481 | 0 | 134.3 s |
| `C:\Users\naran\AppData\Local\hermes` | 267,472 | 12,691,561,715 | 20 | 3,556.5 s |
| `C:\Users\naran\AppData\Roaming\Hermes` | 2,207 | 217,506,206 | 0 | 60.7 s |
| `C:\Users\naran\AppData\Local\Temp` (two stage) | 296 of 314 candidates | not counted | 0 | 272.2 s |

Three fingerprints, so a copy can be confirmed later without the value: `GEMINI_API_KEY` 39 characters, fingerprint `79100a0e2328d366`; `PINE_SANDBOX_API_KEY` 48 characters, `64447b657ba7be13`; `KAGGLE_API_TOKEN` 37 characters, `44f08390dbfdc562`. A fingerprint here is the first 16 hex characters of the SHA-256 of the value, computed in memory and never written anywhere else.

The temp root could not be swept byte by byte (a full walk did not finish in twenty minutes; the 434 MB single files and the installer stubs are the reason). It was measured in two stages instead: ripgrep listed the 314 files that mention one of the three names, and those 296 readable files were then byte-checked exactly. 0 hits, 18 unreadable (locked or over the 400 MB cap). The shape this misses is a file that holds a value without holding its name; a shell snapshot always holds both.

Excluded from the `hermes` root, by name, and therefore not measured: the protected lane, `hermes-agent/node_modules`, `hermes-agent/.git`, `models`, `image_cache`, `audio_cache`, `cache`, `git`, `node`, `runtimes`, `bootstrap-cache`, `sandboxes`.

### 4.1 The copies, by path and line

| store | file | line | key |
| --- | --- | --- | --- |
| assistant | `profiles/assistant/cache/terminal/hermes-snap-52b974c38ab1.sh` | 60 (Pine), 35 (Kaggle) | both |
| builder | `profiles/builder/cache/terminal/hermes-snap-1ffed19bbdb8.sh` | not resolvable, file locked while a shell holds it | both |
| code-review | `profiles/code-review/cache/terminal/hermes-snap-144df3875832.sh` | 81 (Pine), 56 (Kaggle) | both |
| gamedev | `profiles/gamedev/cache/terminal/hermes-snap-bc768e3eada6.sh` | 82 to 86 (Pine), 57 to 58 (Kaggle) | both |
| gamedev | `profiles/gamedev/cache/terminal/hermes-snap-883b44c0f3ca.sh` | not resolvable, file locked | both |
| gamedev | `profiles/gamedev/cache/terminal/hermes-snap-b63250eb7349.sh` | not resolvable, file locked | both |
| job-discovery | `profiles/job-discovery/cache/terminal/hermes-snap-5dec8633ec73.sh` | 73 (Pine), 48 (Kaggle) | both |
| security-organization-audit | `profiles/security-organization-audit/cache/terminal/hermes-snap-fe0706add604.sh` | 107 (Pine), 77 (Kaggle) | both |
| musician | `profiles/musician/state.db`, table `messages`, rowid 30530, column `content` | one cell, 2,670 characters, session `20261025_042138_aa1823`, `tool=terminal` | both |

Two cautions on the line numbers. The snapshot files are rewritten by the shell that owns them, so a second read of the same file gave a different line (86 then 82 in the same gamedev file); treat them as approximate. Three of the eight were locked at read time and are listed as present but unresolvable rather than guessed.

What a `hermes-snap-*.sh` file is: the terminal tool dumps `declare -x` for the shell environment so that the next command inherits the same variables. Any exported secret is written into it in the clear. It is created again the next time a shell runs, which is the difference between this class and a one-off file: deleting the file does not close it.

### 4.2 The one that matters most: the transcript row

`profiles/musician/state.db`, `messages` rowid 30530, is the terminal output from the session named in the handoff. It contains both the Pine value and the Kaggle value, exact bytes, in a 2,670 character cell. It is the only transcript row in the fleet that does: the root `state.db`, every other profile `state.db`, and every board `kanban.db` were byte-scanned and hold neither value.

The Gemini value is a different story, and it is an UNKNOWN rather than a pass. That cell contains the string `GEMINI_API_KEY`, but it contains no Google-shaped token of any length (zero matches for the 39 character `AIza` shape), and the value in the registry today does not appear in it. Either the value was rotated after the incident, or it was empty or not Google shaped when the query ran. I cannot tell which from the current state, because I cannot read a value that has already been replaced.

### 4.3 An independent check that does not use the values at all

`shape_scan.py` searches every profile for published key shapes (`AIza`, `KGAT_`, `pcsk_`) and reports length, entropy and fingerprint, never the token. Across 13 profile directories (the protected lane skipped by rule):

- The current Kaggle token: 7 profiles, 12 occurrences, all of them `cache/terminal/hermes-snap-*.sh` files. This agrees with the byte scan by a completely different method.
- Two different 39 character `AIza` keys in `job-discovery` page captures (`dashboard/daily-discovery/2026-10-01/runs/repair-104536/`, `cache/scratch/hosp26/`): 12 and 6 occurrences, neither equal to the current Gemini value. Third party browser keys in scraped pages, same class as the truveta capture.
- One `AIza`-prefixed 1,999 character blob in `research-assistant/state.db`: a base64 payload that happens to start with those four characters, not a key.
- One 25 character `KGAT`-shaped string of entropy 1.19 in `audit`: a placeholder, not a credential.

### 4.4 Kanban comments

Directly measured, not inferred: every `kanban.db` under `hermes/kanban/boards` is inside the scanned root, was byte-scanned for all three values, and returned no hit. No card body, comment, run summary or event payload holds a copy. The two third-party AIza keys above are in job-search page captures, not in kanban.

## 5. Rotation list

Ordered by exposure, not by importance to Nayil.

1. **Kaggle token** (`KAGGLE_API_TOKEN`, 37 characters, entropy 4.01, `KGAT` shape). Copies: 8 snapshot files, 12 occurrences, and the transcript row. It is the weakest of the three as a secret (4.01 bits per character is low for a token this length) and the most widely copied. Rotate first.
2. **Pine key** (`PINE_SANDBOX_API_KEY`, 48 characters). Same 8 snapshot files, same transcript row. Rotate second.
3. **Gemini key** (`GEMINI_API_KEY`, 39 characters, `AIza` shape). No copy found in 15.71 GB of repository (Shared plus Private) or 12.69 GB of hermes home. Rotate only if he wants a clean slate; there is no measured reason to force it, and one measured reason to be unsure whether an older value was printed.
4. **Fix the producer before or with the rotation.** The copies are regenerated by the terminal snapshot mechanism as soon as a shell runs with the new values exported. Rotating without changing how the values reach the shell means the new values land in new snapshot files the same day. The durable options are to stop exporting them into the environment (keep them in the registry, and have the tools read them by name through `winreg`) or to accept that a snapshot copy exists and treat the profile directory as a secret store with the same care as the registry.
5. **Scrub list (Nayil's decision, I do not touch these):** the 8 `cache/terminal/hermes-snap-*.sh` files listed in 4.1, and the single `messages` rowid 30530 in `profiles/musician/state.db`. Deleting the snapshot files while a shell holds them will fail or be recreated; delete them after the environment is fixed. Deleting the message row destroys part of that session's history, which is why it is his call and not mine.
6. **Out of scope, listed so it is not forgotten:** `profiles/*/.env` files (the musician one is 332 bytes) hold keys by design. I did not open them, and nothing in this page says anything about what they contain.

## 6. What this does not cover

- **Encoded copies.** A base64 or URL-encoded copy of any of the three values is invisible to a byte search for the raw value. Not measured, therefore unknown.
- **The registry.** `HKCU\Environment` is a plaintext, user-readable store by design. That is where the values live, and this page does not propose changing it.
- **The protected lane.** Not scanned, by standing rule. Nothing here says anything about it.
- **Disk roots outside the measured set.** `D:` was measured at `Shared` and `Private` only. Any other root on any other drive is unmeasured.
- **Temp.** `%LOCALAPPDATA%\Temp` did not finish a full byte sweep (434 MB single files, tens of thousands of installer stubs, both walks abandoned after ten minutes). The reported result is the two stage pass: 314 files that mention a key name, 296 of them read and byte-checked, 18 unreadable. A file that held a value without naming it would be missed by that method.
- **The disagreement in one measurement.** Pass D reported 345,369 changed lines on its first run and 165,607 on two later runs of the same command and range. The reproducible figure is quoted; the difference is unexplained, and it is the reason every number in this page names its pass.
- **AV and EDR.** Not consulted. If a product quarantined or blocked a file, this scan saw the file as it exists now and cannot say what it saw before.
- **The entropy net**, per 3.4.

## 7. The rule this scan produced, for every lane that reads a key from the environment

Never print a value to learn something about it. Print the shape:

- **Presence and length** answer "is it set" and "is it the right kind of thing".
- **A 16 hex character SHA-256 prefix** answers "is this the same value as that one" without carrying the value.
- **A single named value read** (`winreg.QueryValueEx` on one name under `HKCU\Environment`) answers "what is set" without dumping the rest of the key. Enumerating a registry key prints every secret in it.
- **A masked context line** answers "what kind of line is this" for a finding, which is what a report has to say anyway.

The corollary for the terminal tool: any shell that exports secrets will have them written to `cache/terminal/hermes-snap-*.sh`. A lane that reads a key should read it per command, not export it once at session start.

## 8. Reproduce

All commands ran on the desktop node from the card workspace `C:\Users\naran\AppData\Local\hermes\kanban\boards\nayil-ops\workspaces\t_19aa6caa` with `C:/Users/naran/AppData/Local/Python/pythoncore-3.14-64/python.exe`.

```
python control_scan.py                     # 12 of 12, exit 0
python key_scan_h6b.py a b c d e           # passes A to E, writes phase_*.json and scan_h6_index.json
python triage_tsv.py phase_C.json phase_C_triage.tsv
python classify_paths.py phase_C.json      # 78 lines, 42 files, 0 critical
python entropy_tokens.py phase_C.json 12   # 3,617 distinct tight tokens over 4,172 lines
python fp_scan2.py "D:/AI Agent Automations/Shared" shared      # 0 hits
python fp_scan2.py "D:/AI Agent Automations/Private" private    # 0 hits
python fp_scan2.py "C:/Users/naran/AppData/Local/hermes" hermes  # 20 records
python shape_scan.py "C:/Users/naran/AppData/Local/hermes/profiles"  # shapes only
python hits_table.py fp_shared.json fp_private.json fp_hermes.json    # the table in 4.1
```

Receipts on disk in the card workspace: `phase_A.json` to `phase_E.json`, `scan_h6_index.json`, `fp_shared.json`, `fp_private.json`, `fp_hermes.json`, `fp_temp.json`, `fp_roaming.json`, `fp_table.md`, `phase_C_triage.tsv`.

## 9. Sign off

- Values printed anywhere in this page or in the card comment: zero. Every figure is a length, an entropy, a fingerprint, a path, a line or a count.
- Values in the working tree of `Shared`: zero copies of the three values, over 138,246 files and 5.94 GB. Three key shapes belonging to third parties sit in ignored files and are listed in 3.2.
- Values in `Shared` history since 2026-10-22 and over the whole life of `primordial-paradox`: zero, over 538,586 changed diff lines.
- Values in any kanban card, comment, run summary or event: zero.
- Copies found: 8 terminal snapshot files and 1 transcript row, both keys, all outside the repository.
