"""Phase I 2026-12-13: every battle message (status applied, status tick, skipped turn, trip, jitter, damage) waits for a fresh
confirm press and never closes by itself. Python mirror of pp_battle_step_message's closing rule plus GML pins."""
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parents[1]
GML = (ROOT / "game/scripts/pp_battle_director/pp_battle_director.gml").read_text(encoding="utf-8")
BLOCK = GML[GML.index("function pp_battle_step_message(_battle)"):GML.index("function pp_battle_after_message(_battle)")]


def drive(presses, crawl=20, steps=2000):
    """presses: set of steps where confirm is freshly pressed (an edge). Returns the step the board closed on, or None."""
    done_at = None
    for s in range(steps):
        pressed = s in presses
        done = s >= crawl
        if pressed and not done:
            crawl = s            # skip_line spends the press and finishes the crawl
            continue
        if done:
            if not pressed:
                continue
            return s
    return None


def test_a_board_never_closes_without_a_press():
    assert drive(set()) is None          # nothing pressed for 2000 steps (33 seconds): still open


def test_it_closes_on_a_fresh_press_after_the_crawl_and_not_on_the_press_that_finished_it():
    assert drive({10, 50}) == 50         # the press at 10 only finishes the crawl
    assert drive({500}) == 500           # however long the player reads


def test_the_gml_has_no_timer_close_left():
    assert 'if (!pp_pressed("confirm")) return;' in BLOCK
    assert "reply_hold < 150" not in BLOCK and "after_message == \"menu\" && !pp_pressed" not in BLOCK
    # the only way out of the done branch is the press: pp_battle_after_message is called after that guard
    assert BLOCK.index('if (!pp_pressed("confirm")) return;') < BLOCK.rindex("pp_battle_after_message(_battle);")


def test_every_status_message_goes_through_the_one_board():
    # status applied, ticks, skipped turns and trips all use pp_battle_say, whose board is closed only by the step above
    for needle in ("trips over a seagull", "cannot attack (", "is too out of it to attack"):
        assert needle in GML
    assert GML.count("pp_battle_phase_set(_battle, PPBattlePhase.message)") >= 2
    assert not re.search(r"phase_steps\s*>=\s*\d+\s*\)\s*pp_battle_after_message", GML)
