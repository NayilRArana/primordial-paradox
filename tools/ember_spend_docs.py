"""Ember drafts the press kit, demo script, in game help text and credits additions; a second Ember pass verifies each
draft against a facts file; unsupported sentences are listed so a person can strike them."""
import concurrent.futures
import os
import re
import sys

os.environ["PP_META_REASONING"] = "low"
os.environ["PP_TRACE_PURPOSE"] = "press kit demo script help text 2026-12-01"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import meta_client as m  # noqa: E402
import ember_trace  # noqa: E402

K = os.path.join(ROOT, "knowledge")
MODEL = "muse-ember-1.0"
_a = ember_trace.totals()
_rows, _ = ember_trace.split(*_a)
EMBER_N, EMBER_USD = len(_rows), sum(r["usd"] for r in _rows)

FACTS = f"""VERIFIED FACTS (checked against files on 2026-12-01):
- Game: Primordial Paradox, NES style RPG, 256x240, GameMaker LTS2026 (runtime 2026.0.0.23), Windows only, Python is tooling only.
- Story: a hurricane batters Southampton Town Quay; Percy (Poseidon reborn) and Captain Morgan are possessed; Zander (Zeus),
  Konrad (Kronos) and Hadrian (Hades) must stop them. Intro text: SOUTHAMPTON, ENGLAND. OCTOBER 2027. TEN PAST FOUR. RAIN, OBVIOUSLY.
- Fights: bullet dodge plus conversation. Five commands: FIGHT, POWER, TALK, SPARE, ITEM. TALK is typed text judged for kindness
  and hostility, filling a MERCY meter, then SPARE. Or take HP to zero: a kill, recorded, which changes the route
  (route labels undecided, mercy, blooded, genocide; kill tiers at 1, 3 and 6 kills).
- Percy has three mercy bands (0, 34, 67 percent) with speed multiplier up to 1.3 and three patterns.
- As kills rise, regular enemies show fear (Frightened and Terrified statuses; 22 status effects in total).
- Sky Splitter power is unlocked when every counted encounter has a kill flag and nobody was spared; after all kills and Percy dead
  the quay becomes a calm map with 22 pedestrian types instead of encounters. Police heat: stars from kills, six police types.
- Three save slots; PP_LOAD_SLOT=2 loads slot 2 (a seeded save used by tools/play_quay_demo_calm.py, play_quay_ped.py,
  play_quay_dealer.py; they need Windows, a built game and the idle gate). tools/play_quay_demo.py starts at the quay and fights a rat.
- A dealer (Quay Side Oddities, comic fictional items, switch substances_enabled is true) sells items.
- TALK judging: Meta muse-spark-1.3 live via tools/ai_bridge.py; recorded answers in data/ai_cache so the game plays offline
  (PP_AI_MODE=replay); an offline keyword judge exists too.
- Muse Ember (muse-ember-1.0) did: dialogue drafts and judged selection with human review, pedestrian and police copy, sprite and
  screenshot vision critique, boss pattern tables checked by the data validator simulation, a shared scoring CLI (tools/ember_score.py),
  README prose (tools/readme_meta.py). Muse Image 1.0 made concept art; SAM 3.1 cut silhouettes. Ember is not used by the shipped
  game at run time.
- Ember usage since 2026-11-28: {EMBER_N} logged calls, about {EMBER_USD:.2f} USD at list price (cap 10 USD); the trace is in
  knowledge/EMBER-USAGE-TRACE.md. Remaining balance must be read from the Meta dashboard.
- Limits: last full test run on Pine had 2883 passed and 77 failed; the play_demo check fails; the newest systems (save stars,
  sky splitter unlock, ring gun, police heat, calm quay) are in a build but have not been played through by the owner;
  Gemini reviews were mostly not obtained; TALK answers are replayed from a cache offline.
- Pipeline: Muse Image concept art -> own NES palette quantiser (3 colours per 8x8 tile, NES palette) -> Ember vision scoring ->
  install and legality gates (nes_check, palette_synergy, nes_audit_all). OpenStreetMap data drives the quay map layout.
- Tools: check_data (schemas and bullet simulation), about 2,700 pytest tests, runtime reference model tests for the calm unlock
  and save flags, qa_gate.py.
"""
JOBS = {
    "PRESS-KIT.md": (
        "Write a short press kit in markdown (under 500 words): headline pitch (2 sentences), 6 feature bullets, how it was "
        "built (pipeline), node roles (which Meta models did what), and a section 'Truthful limits'. Plain, confident, "
        "specific, British spelling. No em dashes or en dashes, ASCII."),
    "DEMO-SCRIPT-JUDGE-3MIN-2026-12-01.md": (
        "Write a 3 minute judge demo script in markdown as a timed table (time, what is on screen, what to say, which tool "
        "or key drives it) using the seeded slot 2 save and tools/play_quay_demo_calm.py, play_quay_ped.py, "
        "play_quay_dealer.py and play_quay_demo.py. Include the line to say about Muse Ember usage and where the trace file is. "
        "End with 'Say out loud' honesty lines about replayed TALK answers and failing tests. No em dashes or en dashes."),
    "HELP-AND-CREDITS-PROPOSALS.md": (
        "Write two lists. LIST A: in game pause or help screen text, 8 rows, each at most 28 characters, uppercase "
        "not needed, covering controls (arrows, Z, X, Enter, Tab for TALK suggestions), TALK to fill MERCY then SPARE, "
        "and that kills change the world. LIST B: 6 additional credits rows, each at most 30 characters, crediting "
        "tools by role (Muse Ember writing and critique, Muse Spark talk judge, Muse Image concept art, SAM 3.1 cuts, "
        "OpenStreetMap map data) in the all caps style of a retro credits roll. Plain text, no markdown tables, "
        "no dashes."),
}


def ask(p):
    return m.chat([{"role": "user", "content": p}], model=MODEL)


def one(item):
    name, brief = item
    draft = ask(FACTS + "\nUse ONLY the verified facts above; do not invent features, numbers or dates.\n" + brief)
    ver = ask(FACTS + "\nDRAFT:\n" + draft + "\n\nList every sentence or row of the draft that is NOT supported by the verified facts "
              "or that overclaims, as a plain numbered list quoting it and saying why. If everything is supported reply NONE.")
    return name, draft, ver


def main():
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        res = list(pool.map(one, JOBS.items()))
    for name, draft, ver in res:
        body = "# %s (draft by Muse Ember, verified by a second Ember pass against a facts file; a person checks before use)\n\n%s\n\n" % (name[:-3], draft)
        body += "## Verifier notes (second Ember pass; unsupported or overclaiming sentences)\n\n%s\n" % ver
        open(os.path.join(K, name), "w", encoding="utf-8", newline="\n").write(body)
    print("done")


if __name__ == "__main__":
    main()

