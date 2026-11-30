# Node routing, 2026-11-30 (Nayil: spread work across all nodes, use as little Claude as possible)

If Claude credits run out, development must not stall. Each node owns the work it does cheaply; Claude only coordinates, verifies and integrates.

| Node | Does | How | Limits |
| --- | --- | --- | --- |
| Meta Muse Ember | dialogue and pattern design drafts, vision critique of sprites and rooms, talk judging | `tools/meta_client.py` (plain text numbered lists, with 3 to 5 tone examples; JSON requests fail) | writes stiff English; needs a human or Claude to choose |
| Meta Muse Image | concept art for sprites and portraits | `tools/meta_client.py` image calls, then palette quantise | needs NES palette conversion |
| Gemini | independent second opinion on text and design | `tools/ai_client.py` with `PP_AI_BACKEND=gemini` | timed out twice on large prompts; send short prompts |
| Kaggle (GPU notebooks) | batch image candidates, segmentation, anything heavy | `kaggle` CLI 2.2.4 is installed; patterns in `tools/kaggle_r7.py` and `tools/kaggle/` | round trip is slow; use for batches only |
| Pine Sandbox (cloud Linux) | the Python test suite and data checks, offloaded | `D:\AI Agent Automations\Shared\projects\arananet\pine\pine_offload.py --shards 3 --name full` (about 0.003 USD per Computer minute) | no GameMaker, no Windows paths, no game window |
| This PC | Igor builds, running the game, screenshots | local only | one build lock at a time |
| Claude | decides, verifies, integrates, writes what Ember cannot | last resort for writing; first resort for review | the scarce node |

Rules for executors:
1. Draft with Ember first. Claude edits what Ember drafted; Claude writes from scratch only when Ember fails twice.
2. Run the test suite on Pine, not locally, unless the change is GML or Windows only.
3. Batch art candidates through Muse Image or Kaggle; Claude only picks and fixes.
4. Ask Gemini for a second opinion on any large text change, in short prompts, and log timeouts.
5. Log every node call in `knowledge/polish_*_log_*.md` so the work stays auditable.
