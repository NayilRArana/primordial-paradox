"""Batches (c) and (d) of the 2026-12-01 Ember spend: boss pattern proposals and a judge panel self review.

Proposals only: nothing here edits GML or data. Plain text numbered lists (JSON requests fail).
    python tools/ember_spend_design.py bosses   # knowledge/BOSS-PATTERN-PROPOSALS-2026-12-01.md
    python tools/ember_spend_design.py review   # knowledge/EMBER-JUDGE-SELF-REVIEW-2026-12-01.md
"""
import concurrent.futures
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import meta_client as m  # noqa: E402
import ember_trace  # noqa: E402

MODEL = "muse-ember-1.0"
LOG = os.path.join(ROOT, "knowledge", "polish_ember_log_spend.md")
STOP_USD = 9.0

GAME = (
    "Primordial Paradox is an 8-bit NES style RPG for a Meta hackathon, 256x240 pixels, Windows, "
    "GameMaker. Greek gods are reincarnated in modern Southampton, England. A hurricane batters "
    "Town Quay; Percy (Poseidon) and Captain Morgan are possessed. Zander (Zeus), Konrad (Kronos) "
    "and Hadrian (Hades) must stop them so they return to their usual selves. Fights are turn based "
    "with an Undertale style bullet dodge phase (a soul heart moves inside a box; patterns are data: "
    "shape, speed, angle, accel, wobble, delay). You win by talking (typing in a TALK box answered by "
    "Meta's muse-spark-1.3, filling a MERCY meter) then SPARE, or by taking HP to zero, which "
    "disintegrates the enemy and counts as a kill that changes the route (genocide or not), a prison "
    "cutscene and the Kronos ending. Pedestrians and police react to how many you have killed. "
    "Menu text boxes are 28 columns by 3 lines.")

BOSS_CTX = {
    "morgan": (
        "Boss: CAPTAIN MORGAN, a possessed petty officer with a clipboard, a pen, a rum bottle and a "
        "cutlass; 28 HP, weak attacks (2 to 3), immune to frightened and terrified; his talk 'trust' "
        "wants 2 good answers. Existing patterns: officer_stamp (stamps fall), officer_clipboard, "
        "rum_bottle_lob, cutlass_sweep, officer_stamp_grid (columns of stamps rain at x 72,100,156,184 "
        "speed 2.4), and an act response 'paperwork'. Telegraph line: HE UNCAPS HIS PEN. He speaks in "
        "CAPS alien speech while possessed. Tone: bureaucracy as horror, comic and tragic. "),
    "konrad": (
        "Boss: KRONOS (the player's own ally Konrad's ancestor titan), the final boss, 180 HP, a sickle, "
        "three phases: marker speed rises, then two mirrored markers that must both survive on the "
        "blooded route. The player may be forced to kill or allowed to spare depending on route flags. "
        "Existing police finale uses spinning bolts in walls at speed 3.8. Theme: time, harvest, "
        "ancestry, generations eating generations. Konrad (the reincarnation) is a tired Southampton "
        "dad figure with a sickle. "),
}


def spend_ok():
    total = ember_trace.competition_ember_usd()
    return total < STOP_USD, total


def ask(prompt):
    return m.chat([{"role": "user", "content": prompt}], model=MODEL)


def bosses():
    os.environ["PP_TRACE_PURPOSE"] = "boss pattern proposals 2026-12-01"
    ok, total = spend_ok()
    if not ok:
        print("stop", total)
        return 1
    angles = [
        "a three phase bullet pattern plan: for each phase give the pattern name, the shape (rain, wall, "
        "ring, lanes, spiral), start positions in pixels inside a box 140 wide 90 tall, speed, one rule "
        "twist, and the visual telegraph the player sees 20 frames earlier",
        "how the TALK and MERCY system should change the fight: which answers soften which attack, what "
        "the boss does when mercy passes 33 and 66 percent, and one unique action only possible by sparing",
        "five memorable signature attacks that a judge watching a 3 minute video would remember, each in "
        "one line with a bullet sprite idea in four NES colours",
        "an accessibility and fairness pass: how to keep the fight beatable for a new player, safe spots, "
        "telegraph timing in frames, and how to scale difficulty with the kill count",
        "the music and sound cue plan: how bullet events sync to the chiptune, plus 6 short boss speech "
        "lines under 28 characters each in the boss voice",
    ]
    jobs = []
    for boss, ctx in BOSS_CTX.items():
        for a in angles:
            jobs.append((boss, a, GAME + " " + ctx + "Write " + a + ". Plain text numbered list, 5 to 8 "
                         "lines, concrete numbers, no markdown, no dashes. Tone examples of a good line: "
                         "1. Phase 1 STAMP RAIN: five columns at x 72, 100, 128, 156, 184, speed 2.4, "
                         "stamps leave an ink blot that stays 60 frames. "
                         "2. Telegraph: the pen cap flashes white for 20 frames above each column. "
                         "3. Twist: a blot you stand in slows you by half, so fill the gaps early."))
    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as pool:
        replies = list(pool.map(lambda j: ask(j[2]), jobs))
    # judge consolidation per boss
    finals = {}
    for boss, ctx in BOSS_CTX.items():
        mine = [(j[1][:60], r) for j, r in zip(jobs, replies) if j[0] == boss]
        body = "\n\n".join("[%s]\n%s" % (a, r) for a, r in mine)
        finals[boss] = ask(
            GAME + " " + ctx + "Below are five brainstorm lists for this boss. Merge them into one "
            "coherent fight design: 3 phases, each with pattern name, shape, numbers, telegraph, TALK "
            "interaction, and one line of boss speech under 28 characters. End with a ranked list of "
            "the 3 most impressive ideas and 3 risks. Plain text numbered lists, no markdown, no "
            "dashes.\n\n" + body)
    out = ["# Boss pattern proposals, 2026-12-01 (Muse Ember, proposals only, no GML wired)", "",
           "Drafted by muse-ember-1.0 from the game's own pattern format; numbers are starting points "
           "to be tuned with `tools/check_data.py`'s bullet simulation. Contents are unreviewed model "
           "output unless marked.", ""]
    for boss in BOSS_CTX:
        out.append("## %s: merged design" % boss.upper())
        out.append("")
        out.append(finals[boss])
        out.append("")
        out.append("### %s: raw brainstorm lists" % boss)
        out.append("")
        for j, r in zip(jobs, replies):
            if j[0] == boss:
                out.append("#### %s" % j[1][:70])
                out.append("")
                out.append(r)
                out.append("")
    path = os.path.join(ROOT, "knowledge", "BOSS-PATTERN-PROPOSALS-2026-12-01.md")
    with open(path, "w", encoding="utf-8", newline="\n") as h:
        h.write("\n".join(out))
    with open(LOG, "a", encoding="utf-8", newline="\n") as h:
        h.write("\n# Spend batch (c): boss pattern proposals 2026-12-01\n12 calls (10 brainstorm, 2 merge); "
                "output knowledge/BOSS-PATTERN-PROPOSALS-2026-12-01.md\n")
    print("bosses done")
    return 0


def review():
    os.environ["PP_TRACE_PURPOSE"] = "judge panel self review 2026-12-01"
    ok, total = spend_ok()
    if not ok:
        print("stop", total)
        return 1
    readme = open(os.path.join(ROOT, "README.md"), "r", encoding="utf-8").read()
    readme = readme[:9000]
    rubric = ("Judging rubric: Impact 30 points, Use of Meta AI tooling 25, Technical depth 20, Demo "
              "25. Muse Ember is the required model family; judges want a prompt and token trace "
              "showing Muse Ember usage and amount spent.")
    facts = (
        "Facts the team can verify: about 2,700 unit tests (2883 passed and 77 failed on the last full "
        "run), a data validator, an NES palette gate, a 180 second demo video, 22 pedestrian types and "
        "7 police types with kill count reactions, a TALK box that scores mercy with Meta's model "
        "(answers recorded so the game plays offline), chiptune music, Muse Ember used for dialogue "
        "drafts, pattern designs, vision critique of sprites and screenshots, about 4400 Ember calls "
        "costing under 1 USD. Known weaknesses: the newest systems were not played through by the "
        "owner; the play_demo check currently fails; 77 tests failing; talk LLM answers are replayed "
        "from a cache offline.")
    personas = {
        "Impact judge (30)": "Score 0 to 10 and say what an impact judge would reward or punish: "
                             "originality, audience, emotional pull, the spare or kill moral choice.",
        "Meta AI tooling judge (25)": "Score 0 to 10 on use of Muse Ember and other Meta models: depth, "
                                      "honesty of traces, whether the AI does real work in the shipped game.",
        "Technical depth judge (20)": "Score 0 to 10 on engineering: pipeline, tests, determinism, "
                                      "tooling, honesty about failing tests.",
        "Demo judge (25)": "Score 0 to 10 on the first 3 minutes: does it hook, is it clear, what would "
                           "a viewer forget.",
        "Hostile skeptic": "Argue the five strongest reasons this should not win, then say how to answer "
                           "each in the README.",
    }
    tasks = []
    for name, brief in personas.items():
        tasks.append((name, GAME + "\n\n" + rubric + "\n\n" + facts + "\n\nREADME excerpt:\n" + readme
                      + "\n\nYou are the " + name + ". " + brief + " Reply as a plain text numbered list "
                      "of exactly 8 lines: line 1 the score and a one line verdict; lines 2 to 4 strengths; "
                      "lines 5 to 8 concrete fixes ordered by points gained per hour. No markdown, no "
                      "dashes. Tone examples: 1. SCORE 6: strong hook, thin proof. 2. The spare or kill "
                      "choice is the memorable idea. 3. Show one real token trace on screen. "
                      "4. Say the 77 failing tests out loud before a judge finds them."))
    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as pool:
        replies = list(pool.map(lambda t: ask(t[1]), tasks))
    body = "\n\n".join("[%s]\n%s" % (t[0], r) for t, r in zip(tasks, replies))
    synth = ask(GAME + "\n\n" + rubric + "\n\nFive judge reviews follow. Write a final plan: a numbered "
                "list of the 10 highest value actions for the last days before submission, each with "
                "the criterion it lifts, rough hours, and the risk if skipped. Plain text, no markdown, "
                "no dashes.\n\n" + body)
    out = ["# Ember judge panel self review, 2026-12-01", "",
           "Five muse-ember-1.0 personas read the README excerpt and the verified facts. Model output, "
           "unreviewed; scores are the model's, not ours.", "", "## Synthesis: ten actions", "", synth, ""]
    for t, r in zip(tasks, replies):
        out += ["## " + t[0], "", r, ""]
    path = os.path.join(ROOT, "knowledge", "EMBER-JUDGE-SELF-REVIEW-2026-12-01.md")
    with open(path, "w", encoding="utf-8", newline="\n") as h:
        h.write("\n".join(out))
    with open(LOG, "a", encoding="utf-8", newline="\n") as h:
        h.write("\n# Spend batch (d): judge panel self review 2026-12-01\n6 calls; output "
                "knowledge/EMBER-JUDGE-SELF-REVIEW-2026-12-01.md\n")
    print("review done")
    return 0


if __name__ == "__main__":
    sys.exit({"bosses": bosses, "review": review}[sys.argv[1]]())
