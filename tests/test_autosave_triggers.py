"""Phase R (2026-12-13): progress is written automatically, not only at a save star. PYTHON MIRRORS of the trigger queue
(pp_save_request / pp_save_pending_step / pp_save_exit_write in pp_save.gml) plus SOURCE PINS that each trigger site calls the writer.
Nothing here runs the game."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SAVE = (ROOT / "game/scripts/pp_save/pp_save.gml").read_text(encoding="utf-8-sig")
OW = (ROOT / "game/scripts/pp_overworld/pp_overworld.gml").read_text(encoding="utf-8-sig")
END = (ROOT / "game/objects/obj_pp_game/Other_3.gml").read_text(encoding="utf-8")
YY = (ROOT / "game/objects/obj_pp_game/obj_pp_game.yy").read_text(encoding="utf-8")


class Writer:
    """Mirror of the save state: a pending trigger string, a cooldown, a settled flag, and the log."""
    def __init__(self):
        self.pending, self.cooldown, self.settled, self.busy, self.log, self.disk = "", 0, True, False, [], None
        self.refuse = False

    def request(self, t):                       # pp_save_request
        if not self.pending:
            self.pending = t
        elif t not in self.pending:
            self.pending += "+" + t

    def step(self, flags):                      # pp_save_pending_step
        if not self.pending:
            return False
        if self.cooldown > 0:
            self.cooldown -= 1
            return False
        if self.busy or not self.settled:
            return False
        tag = self.pending
        if self.refuse:
            self.cooldown = 60
            self.log.append("write deferred trigger=" + tag)
            return False
        self.disk = dict(flags)
        self.log.append("write ok slot 1 trigger=" + tag + " calm %s bolt %s" % ("world_calm" in flags, "own_master_bolt" in flags))
        self.pending = ""
        return True

    def exit(self, flags, overworld=True):      # pp_save_exit_write
        if not self.pending:
            return False
        if not overworld or not self.settled:
            self.log.append("exit write skipped")
            return False
        self.disk = dict(flags)
        self.log.append("write ok slot 1 trigger=exit(%s)" % self.pending)
        self.pending = ""
        return True


CALM = {"world_calm": True, "own_master_bolt": True, "all_encounters_killed": True}


def test_calm_trigger_writes_once_with_the_calm_in_it():
    w = Writer()
    w.request("calm")
    assert w.step(CALM) and w.disk["world_calm"] and w.log == ["write ok slot 1 trigger=calm calm True bolt True"]
    assert not w.step(CALM) and len(w.log) == 1, "no second write without a second trigger"


def test_each_battle_outcome_writes_once_including_spare_ambulance_and_flee():
    for outcome in ("kill", "spare", "flee", "ambulance", "handoff"):
        w = Writer()
        w.request("battle " + outcome)
        assert w.step({"x": 1}) and w.log == ["write ok slot 1 trigger=battle %s calm False bolt False" % outcome]


def test_triggers_that_arrive_together_are_one_write_and_a_busy_or_unsettled_screen_waits():
    w = Writer()
    w.settled = False
    w.request("battle kill")
    w.request("calm")
    w.request("calm")
    assert not w.step(CALM) and w.log == []           # a dialogue or scene owns the screen: nothing is written mid cutscene
    w.settled = True
    assert w.step(CALM) and w.log == ["write ok slot 1 trigger=battle kill+calm calm True bolt True"]


def test_a_refused_write_is_retried_after_a_cooldown_not_every_step():
    w = Writer()
    w.refuse = True
    w.request("calm")
    attempts = 0
    for _ in range(130):
        before = len(w.log)
        w.step(CALM)
        attempts += len(w.log) - before
    assert attempts == 3, attempts                    # steps 0, 61, 122: no write storm
    w.refuse = False
    for _ in range(61):
        w.step(CALM)
    assert w.disk and w.pending == ""


def test_quit_with_a_pending_trigger_writes_and_quit_mid_battle_does_not():
    w = Writer()
    w.request("calm")
    assert w.exit(CALM) and w.disk["world_calm"] and "trigger=exit(calm)" in w.log[-1]
    w = Writer()
    w.request("battle kill")
    assert not w.exit(CALM, overworld=False) and w.disk is None, "never save during a battle"
    w = Writer()
    assert not w.exit(CALM) and w.log == [], "nothing pending, nothing written"


def test_fresh_clear_recruit_quit_relaunch_sequence_keeps_the_calm():
    """The laptop's scenario: the last monster dies, the map calms, Percy is recruited, the player just quits."""
    w = Writer()
    flags = {}
    flags.update(all_encounters_killed=True, own_master_bolt=True)
    w.request("battle kill")
    assert w.step(flags)
    flags.update(world_calm=True, percy_recruited=True)
    w.request("calm")
    w.settled = False                                  # Percy's scene is running
    assert not w.step(flags)
    assert w.exit(flags, overworld=True) is False      # scene running: exit write skipped, the ending save (credits) owns this moment
    w.settled = True
    w.request("percy recruited")
    assert w.step(flags) and w.disk["world_calm"] and w.disk["percy_recruited"]


# ---- source pins: every trigger site calls the writer -----------------------------------------------------------------------
def body(src, name):
    i = src.index("function " + name)
    return src[i:src.index("\n}\n", i)]


def test_pins_each_trigger_calls_the_writer():
    assert 'pp_save_request("calm")' in body(OW, "pp_calm_world_sync")
    assert 'pp_save_request("battle " + string(_outcome))' in body(OW, "pp_overworld_battle_finished")
    assert "pp_save_pending_step(_world)" in body(SAVE, "pp_save_autosave_step")
    assert "pp_save_write(_tag, true)" in body(SAVE, "pp_save_pending_step") and "pp_calm_evaluate()" in body(SAVE, "pp_save_pending_step")
    assert 'pp_save_ending_queue("percy " + _result + " autosave")' in OW and 'pp_save_write(_kill_save ? "percy killed" : "percy recruited", true, true)' in OW
    assert 'pp_save_write("save star", false)' in OW
    assert "pp_save_exit_write();" in END and '"eventNum": 3,\n      "eventType": 7' in YY, "the Game End event is registered on obj_pp_game"
    ex = body(SAVE, "pp_save_exit_write")
    assert "PPMode.overworld" in ex and "pp_save_screen_free()" in ex and "pp_save_doc_key(_snapshot) < pp_save_doc_key(_doc)" in ex
    assert "trigger=exit(" in ex and "write FAILED slot" in ex and "file_delete" not in ex
    assert 'trigger=" + string(_s.purpose)' in SAVE, "the common write ok line carries the trigger"


def test_battle_end_does_not_ask_after_a_lost_fight():
    b = body(OW, "pp_overworld_battle_finished")
    assert '!= "lose"' in b and '!= "defeat"' in b
