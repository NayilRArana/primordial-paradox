"""The browser build: GML compiled faithfully, and the whole-number engine playing inside the real game's fights."""

import json
import re
import shutil
import subprocess
import sys

import pytest

from bhe import prove, recipe, replay
from helpers import ENGINE, GAME_PATTERNS, M1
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


@pytest.mark.parametrize("band", ["0|1", "1|1.15", "2|1.3"])
def test_every_pattern_played_in_the_game_replays_in_python(game, band):
    recipes = {**recipe.read_file(GAME_PATTERNS), **recipe.read_file(M1)}
    page = game("fight=quay_wave&pattern=m1_spread")
    ticks = hits = 0
    for pid in recipes:
        page.evaluate("([p, b]) => { $last = null; $run = null; $start('quay_wave', p, 'on', b); }", [pid, band])
        got = page.evaluate(STEP, [2200, True])
        assert not got["dead"], (pid, got["dead"])
        data = got["last"]
        assert data and data["pattern"] == pid and got["shipped"] == 0, pid
        assert f"{data['band']}|{data['speed_mult']}" == band
        replay.play(data, replay.pattern_of(data, recipes))
        ticks += data["result"]["ticks"]
        hits += data["result"]["hits"]
    print(f"{len(recipes)} patterns at band {band} in real fights, {ticks} ticks replayed in Python, {hits} hits")
    assert len(recipes) >= 75 and hits > 0


@pytest.mark.parametrize("pid", ["m1_aimed", "wave_crest", "army_car_gun", "percy_wall", "percy_gun_volley", "gull_dive"])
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


def test_autopilot_plays_the_proven_dodge_of_every_pattern(game):
    """The proofs, seen from the other end: in the real game, driven by its own keys, no bullet lands."""
    page = game("fight=quay_wave&pattern=percy_rain")
    page.evaluate("() => { $el('auto').checked = true; }")
    proven = {r["pattern"] for r in prove.load() if r["band"] == 0 and r["speed_mult"] == 1}
    assert proven == set(recipe.read_file(GAME_PATTERNS))
    for pid in sorted(proven):
        page.evaluate("([p]) => { $last = null; $run = null; $start('quay_wave', p, 'on', '0|1'); }", [pid])
        got = page.evaluate("""() => {
            for (let i = 0; i < 2200 && !$last && !$host.dead; i++) $tick(false);
            return { dead: $host.dead, last: $last };
        }""")
        assert not got["dead"] and got["last"]["pattern"] == pid, pid
        assert got["last"]["result"]["hits"] == 0 and got["last"]["result"]["cleared"], pid


def test_a_tipsy_player_stays_on_the_engine_and_replays(game):
    """Status effects change the player's speed. The recording carries it."""
    page = game("fight=quay_wave&pattern=percy_fan")
    page.evaluate(STEP, [90, False])
    page.evaluate("() => { $last = null; window.pp_battle_effect_mult = () => 0.5; }")
    got = page.evaluate(STEP, [2200, True])
    page.evaluate("() => { $last = null; }")
    got = page.evaluate(STEP, [2200, True])
    assert not got["dead"] and got["shipped"] == 0
    assert any(len(run) == 3 and run[2] == 32768 for run in got["last"]["inputs"])
    replay.play(got["last"], replay.pattern_of(got["last"], recipe.read_file(GAME_PATTERNS)))


def test_an_analogue_stick_hands_the_phase_to_the_games_own_code(game):
    """The engine moves in eight directions. A stick pushed between two of them moves the phase to the shipped code."""
    page = game("fight=quay_wave&pattern=percy_wall")
    page.evaluate(STEP, [190, False])
    got = page.evaluate("""() => {
        const arena = $global.pp.battle.arena, at = (h) => [h.x, h.y];
        const before = arena.hazards.map(at), on = !!arena.bhe;
        pp_arena_step(arena, 0.9, 0.43589);
        return { before, on, off: !arena.bhe, after: arena.hazards.map(at) };
    }""")
    assert got["on"] and got["off"] and len(got["before"]) == len(got["after"]) > 0
    assert all(0 < max(abs(a[0] - b[0]), abs(a[1] - b[1])) < 5 for a, b in zip(got["before"], got["after"]))
    after = page.evaluate(STEP, [900, False])
    assert not after["dead"] and after["last"] is None       # no recording is offered for a mixed phase


def test_a_running_game_logs_dodges_python_can_check(game, tmp_path):
    """What the PC does with the real build, done here: the game's bot fights with PP_BHE_LOG=1, then `bhe logs`."""
    page = game("PP_BHE_LOG=1&PP_FIGHT_TOUR=quay_wave:kill,percy:kill")
    for _ in range(16):
        got = page.evaluate(STEP, [1000, False])
        assert not got["dead"], got["dead"]
        if page.evaluate("$host.log.some((l) => l.includes('done, jobs 2'))"):
            break
    files = page.evaluate("Object.fromEntries([...$saved].filter(([n]) => n.startsWith('bhe_dodge_')))")
    assert len(files) >= 3
    for name, text in files.items():
        # GameMaker spells whole numbers 12.0
        text = re.sub(r'(?<=[\[,:])(\d+)(?=[\],}])', r"\1.0", text)
        (tmp_path / name).write_text(text, encoding="utf-8")

    def logs():
        return subprocess.run([sys.executable, "-B", "-m", "bhe", "logs", str(tmp_path), "--patterns", str(GAME_PATTERNS)],
                              cwd=ENGINE, capture_output=True, text=True)
    done = logs()
    assert done.returncode == 0 and f"{len(files)} of {len(files)} dodges match" in done.stdout, done.stdout + done.stderr
    first = tmp_path / "bhe_dodge_1.json"
    data = json.loads(first.read_text(encoding="utf-8"))
    data["hashes"][80] = "0" * 16
    first.write_text(json.dumps(data), encoding="utf-8")
    done = logs()
    assert done.returncode == 1 and "MISMATCH  bhe_dodge_1.json" in done.stdout and "tick 81" in done.stdout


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


# ---- W4: page only patterns, fights lists, hero chooser and shift panel ----

def test_page_only_pattern_files_merge_by_id_and_tolerate_missing(tmp_path):
    from web.build import PAGE_ONLY_PATTERN_FILES, add_pattern_files

    for name in ("m3.json", "hadrian.json", "star.json", "ferryman.json"):
        assert name in PAGE_ONLY_PATTERN_FILES
    folder = tmp_path / "patterns"
    folder.mkdir()
    (folder / "m3.json").write_text(json.dumps({"patterns": [{"id": "m3_new"}, {"id": "dup", "v": 1}]}), encoding="utf-8")
    (folder / "ferryman.json").write_text(json.dumps({"patterns": [{"id": "dup", "v": 2}, {"id": "m2_ferry_x"}]}),
                                          encoding="utf-8")
    all_json = tmp_path / "all.json"
    all_json.write_text(json.dumps({"patterns": [{"id": "keep"}, {"id": "dup", "v": 0}]}), encoding="utf-8")
    added = add_pattern_files(all_json, ("m3.json", "ferryman.json", "missing.json"), folder)
    assert added == ["m3_new", "dup", "dup", "m2_ferry_x"]
    rows = json.loads(all_json.read_text(encoding="utf-8"))["patterns"]
    assert [r["id"] for r in rows] == ["keep", "m3_new", "dup", "m2_ferry_x"]
    assert rows[2]["v"] == 2
    add_pattern_files(all_json, ("m3.json", "ferryman.json"), folder)
    rows2 = json.loads(all_json.read_text(encoding="utf-8"))["patterns"]
    assert [r["id"] for r in rows2] == ["keep", "m3_new", "dup", "m2_ferry_x"]


def test_mirror_fights_gives_new_lists_and_drops_attack_names(tmp_path):
    from web.build import mirror_fights

    work = tmp_path / "work"
    rows_path = work / "data" / "enemies" / "all.json"
    rows_path.parent.mkdir(parents=True)
    rows_path.write_text(json.dumps({"enemies": [
        {"id": "percy", "patterns": ["old"], "attack_names": ["Old"]},
        {"id": "hadrian", "attack_names": ["Old"]},
        {"id": "other", "attack_names": ["Keep"]},
    ]}), encoding="utf-8")
    spec = tmp_path / "fights.json"
    spec.write_text(json.dumps({"fights": {"percy": ["m2_percy_edges", "m2_percy_above"],
                                            "hadrian": {"patterns": ["m3_hadrian_helm"],
                                                        "before": ["hadrian_old"]}}}), encoding="utf-8")
    assert mirror_fights(work, spec) is True
    rows = json.loads(rows_path.read_text(encoding="utf-8"))["enemies"]
    assert rows[0]["patterns"] == ["m2_percy_edges", "m2_percy_above"] and "attack_names" not in rows[0]
    assert rows[1]["patterns"] == ["m3_hadrian_helm"] and "attack_names" not in rows[1]
    assert rows[2] == {"id": "other", "attack_names": ["Keep"]}
    assert mirror_fights(work, spec) is False
    assert mirror_fights(work, tmp_path / "absent.json") is False


def test_add_what_only_the_page_has_wires_patterns_and_enemies(tmp_path, monkeypatch):
    import web.build as web_build

    assert callable(web_build.prepare_game)
    work = tmp_path / "work"
    (work / "data" / "patterns").mkdir(parents=True)
    (work / "data" / "patterns" / "all.json").write_text(
        json.dumps({"patterns": [{"id": "keep"}]}), encoding="utf-8")
    (work / "data" / "enemies").mkdir(parents=True)
    (work / "data" / "enemies" / "all.json").write_text(
        json.dumps({"enemies": [{"id": "percy", "attack_names": ["Old"]}]}), encoding="utf-8")
    calls = []

    def fake_add(root):
        calls.append(root)
        return ["percy"]

    monkeypatch.setattr(web_build, "add_enemies", fake_add)
    result = web_build.add_what_only_the_page_has(work)
    assert calls == [work]
    assert result["enemies"] == ["percy"]
    ids = [p["id"] for p in json.loads((work / "data" / "patterns" / "all.json").read_text(encoding="utf-8"))["patterns"]]
    assert "keep" in ids and "m2_percy_edges" in ids and "m2_ferry_lights" in ids


@needs_node
def test_page_chooser_has_hero_power_and_a_shift_panel():
    html = (ENGINE / "web" / "page" / "page.html").read_text(encoding="utf-8")
    main = (ENGINE / "web" / "page" / "main.js").read_text(encoding="utf-8")
    for power in ("flash", "tide", "helm", "slow"):
        assert f'value="{power}"' in html
    assert 'id="power"' in html and 'id="mode"' in html and 'id="shift"' in html and 'id="powerstate"' in html
    assert "pp_bhe_power" in main and '"power"' in main and "shift_in" in main
    for name in ("hadrian", "konrad", "atlas", "prometheus", "ferryman", "mika", "star"):
        assert name in main
    done = subprocess.run(["node", "--check", str(ENGINE / "web" / "page" / "main.js")],
                          capture_output=True, text=True)
    assert done.returncode == 0, done.stderr
