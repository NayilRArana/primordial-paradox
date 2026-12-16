"""The browser build: GML compiled faithfully, and the whole-number engine playing inside the real game's fights."""

import json
import shutil
import subprocess

import pytest

from bhe import recipe, replay
from helpers import ENGINE, GAME_PATTERNS
from web.gml import Compiler, GmlError

needs_node = pytest.mark.skipif(not shutil.which("node"), reason="Node is not installed")


def compiled(text):
    c = Compiler()
    c.scan("t.gml", text)
    return c, c.compile("t.gml")


@needs_node
def test_gml_keeps_its_own_meaning():
    """Each line is true in GML. Most are false or an error when read as JavaScript."""
    facts = r'''
        1 == 1.000001 ; !(1 < 1.000001) ; 1 <= 0.9999999 ; -7 div 2 == -3 ; -7 mod 3 == -1 ; 6 & 3 == 2
        !(0 == "") ; !(undefined == 0) ; true == 1 ; !0.5 ; !(-1) ; (0.4 || 0.6) ; !(0.4 && 1) ; (true ^^ false)
        (false ? 1 : true ? 2 : 3) == 2 ; T == 3 ; Kind.b == 6 ; Kind.c == 7 ; {a: 4}[$ "a"] == 4 ; [5, 6][1] == 6
        f(2) == 12 ; f(2, 1) == 3 ; loops() == 26 ; (undefined ?? 8) == 8 ; caught() == "boom"
    '''
    checks = [f.strip() for line in facts.strip().splitlines() for f in line.split(" ; ")]
    c, js = compiled(r'''
        #macro T (1 + 2)   // a comment
        enum Kind { a = 5, b, c }
        function f(_a, _b = 10) { return _a + _b }
        function loops() {
            var _n = 0, _i;
            repeat (3) _n++;
            do { _n += 2 } until (_n >= 9);
            for (_i = 0; _i < 4; _i++) { if (_i == 1) continue; if _i == 3 break; _n += 5 }
            switch (Kind.b) { case 6: _n += 7; break; default: _n = 0 }
            while (_n > 26) _n -= 1;
            if (_n = 26) return _n; else exit;
        }
        function caught() { try { throw "boom"; } catch (_e) { return _e; } }
        function facts() { return [''' + ", ".join(f"({x}) ? 1 : 0" for x in checks) + "]; }")
    runtime = (ENGINE / "web/page/runtime.js").read_text(encoding="utf-8")
    helpers = runtime[runtime.index("const $t ="):runtime.index("// ---- values")] + "const $ = {round: Math.round};"
    done = subprocess.run(["node", "-e", f"'use strict';{helpers}{js}\nconsole.log(JSON.stringify(facts()))"],
                          capture_output=True, text=True)
    assert done.returncode == 0, done.stderr
    got = json.loads(done.stdout)
    assert [x for x, ok in zip(checks, got, strict=True) if not ok] == []
    assert c.builtins == {}


def test_unreadable_gml_names_its_line():
    with pytest.raises(GmlError, match=r"t\.gml:3: expected"):
        compiled("function a() {\n  var _x = 1;\n  var 5;\n}")


def test_unknown_names_are_listed_as_builtins():
    assert compiled("function a(_x) { return draw_thing(_x, fa_top); }")[0].builtins == {
        "draw_thing": "t.gml:1", "fa_top": "t.gml:1"}


# ---- in a real browser

STEP = """([n, bot]) => {
    const keys = [[], [37], [39], [38], [40], [37, 38], [37, 40], [39, 38], [39, 40]];
    let engine = 0, shipped = 0;
    window.rnd ??= 7;
    for (let i = 0; i < n && !$host.dead; i++) {
        if (bot && $host.frame % 9 === 0) {
            rnd = (rnd * 48271) % 2147483647;
            $keys.held = new Set(keys[rnd % 9]);
        }
        const arena = $tick(false);
        if (arena) arena.bhe ? engine++ : shipped++;
        if ($last && bot) break;
    }
    return { dead: $host.dead, engine, shipped, last: $last, phase: $global.pp.battle?.phase };
}"""


@pytest.fixture(scope="module")
def game():
    """open(query) gives a fresh page of the freshly built game, stepped by the test and not by the clock."""
    sync = pytest.importorskip("playwright.sync_api")
    if not GAME_PATTERNS.exists():
        pytest.skip("the parent game checkout is not here")
    from web.build import build
    url = build().as_uri()
    with sync.sync_playwright() as p:
        try:
            browser = p.chromium.launch()
        except Exception as err:
            pytest.skip(f"no Chromium for Playwright: {err}")
        pages = []

        def open_page(query):
            page = browser.new_page(viewport={"width": 1140, "height": 780})
            page.errors = []
            page.on("pageerror", lambda e: page.errors.append(str(e)))
            page.goto(f"{url}?paused&{query}")
            page.evaluate("$ready")
            pages.append(page)
            return page
        yield open_page
        errors = [e for page in pages for e in page.errors]
        browser.close()
        assert errors == []


def supported_in_game():
    out = {}
    for path in (ENGINE / "patterns" / "m1.json", GAME_PATTERNS):
        for pid, raw in (recipe.read_file(path) if path.exists() else {}).items():
            try:
                out[pid] = recipe.compile_pattern(raw)
            except recipe.RecipeError:
                pass
    return out


def test_every_supported_pattern_played_in_the_game_replays_in_python(game):
    page = game("fight=quay_wave&pattern=m1_spread")
    ticks = hits = 0
    patterns = supported_in_game()
    for pid, pattern in patterns.items():
        page.evaluate("([p]) => { $last = null; $run = null; $start('quay_wave', p, 'on'); }", [pid])
        got = page.evaluate(STEP, [1800, True])
        assert not got["dead"], (pid, got["dead"])
        assert got["last"] and got["last"]["pattern"] == pid and got["shipped"] == 0, pid
        replay.play(got["last"], pattern)
        ticks += got["last"]["result"]["ticks"]
        hits += got["last"]["result"]["hits"]
    print(f"{len(patterns)} patterns in real fights, {ticks} ticks replayed in Python, {hits} hits")
    assert hits > 0


@pytest.mark.parametrize("pid", ["m1_aimed", "m1_spread", "wave_crest", "army_car_gun"])
def test_both_engines_give_the_same_dodge(game, pid):
    """Same fight, same keys: the game sees the same hits on the same steps whichever engine is under it."""
    seen = []
    for engine in ("on", "off"):
        page = game(f"fight=quay_wave&pattern={pid}&engine={engine}")
        seen.append(page.evaluate("""() => {
            const out = [];
            let keys = 0, begun = false;
            for (let i = 0; i < 1800 && !$host.dead; i++) {
                const arena = $global.pp?.battle?.arena;
                if (arena) { begun = true; $keys.held = new Set([[37], [40], [39, 38], []][Math.floor(keys++ / 25) % 4]); }
                const now = $tick(false);
                if (now) out.push([now.phase_steps, now.hits, now.hazards.length, now.warn_steps, now.emitter.cursor,
                    now.marker.inv, now.hit_flash, now.marker.trail.length]);
                else if (begun) break;
            }
            return { dead: $host.dead, out, bhe: $last !== null };
        }"""))
    on, off = seen
    assert on["dead"] == off["dead"] == "" and on["bhe"] and not off["bhe"]
    assert len(on["out"]) > 100 and on["out"] == off["out"]


@pytest.mark.parametrize("engine, hits", [("before", 2), ("off", 4), ("on", 4)])
def test_the_snipers_four_shots_all_find_a_still_player_once_aim_is_fixed(game, engine, hits):
    """What the fix means in play. As shipped, the two shots from the top right passed a player who never moved."""
    page = game(f"fight=police_army_sniper&pattern=army_sniper_dots&engine={engine}")
    got = page.evaluate("""() => {
        let hits = 0, seen = false;
        for (let i = 0; i < 1800 && !$host.dead; i++) {
            const arena = $tick(false);
            if (arena) { seen = true; hits = arena.hits; } else if (seen) break;
        }
        return { dead: $host.dead, hits };
    }""")
    assert got == {"dead": "", "hits": hits}


def test_unsupported_patterns_still_run_on_the_shipped_gml(game):
    got = game("fight=percy&pattern=percy_fan").evaluate(STEP, [500, False])
    assert not got["dead"] and got["engine"] == 0 and got["shipped"] > 200


def test_a_slowed_player_hands_the_phase_to_the_shipped_gml(game):
    """The whole-number engine has no half speed yet, so a Tipsy player mid phase moves it to the shipped code."""
    page = game("fight=quay_wave&pattern=m1_spread")
    page.evaluate(STEP, [160, False])
    got = page.evaluate("""() => {
        const arena = $global.pp.battle.arena, before = [arena.hazards.length, arena.hazards[0].y, !!arena.bhe];
        pp_arena_step(arena, 0.5, 0);
        return { before, bhe: !!arena.bhe, n: arena.hazards.length, moved: arena.hazards[0].y - before[1] };
    }""")
    assert got["before"][0] == got["n"] > 0 and got["before"][2] and not got["bhe"] and 0 < got["moved"] < 2
    after = page.evaluate(STEP, [600, False])
    assert not after["dead"] and after["last"] is None       # no recording is offered for a mixed phase


def test_the_games_own_bot_finishes_a_whole_fight(game):
    page = game("PP_FIGHT_TOUR=quay_wave:kill,tutorial_sailors:spare")
    engine = 0
    for _ in range(20):
        got = page.evaluate(STEP, [1000, False])
        assert not got["dead"], got["dead"]
        engine += got["engine"]
        lines = page.evaluate("$host.log.filter((l) => l.startsWith('PP fight tour'))")
        if any("done, jobs 2" in line for line in lines):
            break
    results = [line for line in lines if "result=" in line]
    assert "tutorial_sailors path=spare result=spared" in results[0] and "quay_wave path=kill result=won" in results[1]
    assert engine > 300


def test_the_page_draws_and_takes_real_keys(game):
    page = game("fight=tutorial_sailors&pattern=m1_spread")
    page.evaluate(STEP, [150, False])
    x = "$global.pp.battle.arena.marker.x"
    before = page.evaluate(x)
    page.locator("#game").focus()
    page.keyboard.down("ArrowLeft")
    page.evaluate("() => { for (let i = 0; i < 10; i++) $tick(); }")
    page.keyboard.up("ArrowLeft")
    assert page.evaluate(x) == before - 20
    page.evaluate("$tick()")
    assert page.evaluate(x) == before - 20
    colours = page.evaluate("""() => new Set(new Uint32Array($g.getImageData(0, 0, 768, 720).data.buffer)).size""")
    assert colours > 12
