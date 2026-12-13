# D: drive usage, 2026-12-13 (read only survey, nothing deleted)

Measured with a recursive file size sum per top level item on D: (477 GB disk; 438 GB used, 40 GB free at the time of the survey; it had hit 0 bytes free earlier the same day during test runs).

| Rank | Item | Size GB | What it is |
|---|---|---|---|
| 1 | D:\Musikage-Corpus | 166.51 | The Musikage music corpus (chiptune and reference material for the Musikage project). |
| 2 | D:\AI Agent Automations | 94.83 | The ARANANET working tree: Shared projects (Primordial Paradox, job search, arananet manager), Private, worktrees and caches inside it. |
| 3 | D:\Hermes-Models | 38.34 | Local model files for Hermes (behind the junction named in the C drive note). |
| 4 | D:\Hermes-Models-Index | 32.31 | Index and cache for those models. |
| 5 | D:\models | 27.34 | Other model weights (unclear which tool owns it; check before touching). |
| 6 | D:\LMStudio-models | 26.91 | LM Studio's model downloads. |
| 7 | D:\AndroidAvd | 14.91 | Android emulator virtual devices. |
| 8 | D:\Tools | 11.50 | Installed developer tools. |
| 9 | D:\FL Studio Data | 11.07 | FL Studio projects, samples and data. |
| 10 | D:\Temp | 9.04 | Scratch from tools and test runs; the likeliest place to reclaim space. |
| 11 | D:\hermes-worktrees | 8.19 | Git worktrees created for Hermes workers. |
| 12 | D:\AndroidSdk | 4.58 | Android SDK. |
| 13 | D:\MariaSync | 4.57 | Sync folder (MariaSync). |
| 14 | D:\Remote-Inbox | 4.43 | Delivery folder for builds and zips (pp-win holds the playtest zips, each about 100 MB). |
| 15 | D:\Archive | 4.12 | Archived material. |

Notes
- The 0 bytes free event came from pytest scratch (default and custom base temp folders) piling up while the disk was already near full. Test runs now use D:\Remote-Inbox\pytest-tmp and delete it afterwards.
- Candidates Nayil could review (nothing deleted without his yes): D:\Temp (9 GB), old zips in D:\Remote-Inbox\pp-win (each about 100 MB, keep the latest per phase), D:\hermes-worktrees (8 GB, stale worktrees), duplicate model sets (D:\models, D:\LMStudio-models, D:\Hermes-Models-Index overlap in purpose).
