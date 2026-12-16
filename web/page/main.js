// The page around the game: choosing a fight and a pattern, and recording each dodge the whole-number engine plays.
"use strict";

const $el = (id) => document.getElementById(id);
const $query = new URLSearchParams(location.search);
for (const [k, v] of $query) if (k.startsWith("PP_")) $host.env[k] = v;         // the game's own debug doors
$host.env.PP_WARP ??= "ship_small";                                             // the map this upload has whole
const $drill = { fight: "", pattern: "", want: false };
let $run = null, $last = null;

const $missing = Object.entries($host.builtins).filter(([n]) => !(n in $));
if ($missing.length) $host.dead = "runtime.js lacks: " + $missing.map(([n, at]) => `${n} (${at})`).join(", ");

// Record every step the whole-number engine takes, in the format python3 -m bhe replay reads.
const $step = window.pp_arena_step;
window.pp_arena_step = function (arena, vx, vy) {
    const engine = arena.bhe;
    if (engine && engine.tick === 0) {
        $run = { format: 1, kind: "replay", pattern: engine.pattern.id, fingerprint: $host.fingerprints[engine.pattern.id],
            seed: engine.rng, inputs: [], hashes: [] };
    }
    const answer = $step(arena, vx, vy);
    if (engine && arena.bhe && $run) {
        $run.hashes.push(pp_bhe_arena_hash(engine, $scratch));
        const tail = $run.inputs.at(-1);
        if (tail && tail[0] === arena.bhe_mask) tail[1] += 1; else $run.inputs.push([arena.bhe_mask, 1]);
        if (engine.ended) {
            $run.result = { ticks: engine.tick, hits: engine.hits, cleared: engine.cleared, capped: engine.capped };
            $last = $run;
            $run = null;
        }
    } else if (engine) {
        $run = null;                // handed over to the shipped code part way, so there is no whole recording
    }
    return answer;
};
const $scratch = $.buffer_create(1024, $.buffer_grow);
const $spawn = pp_recipe_spawn;

function $start(fight, pattern, engine) {
    Object.assign($drill, { fight, pattern, want: true });
    $global.pp_bhe_on = engine === "on";
    window.pp_recipe_spawn = engine === "before" ? pp_recipe_spawn_before : $spawn;
}

// Called once per frame, before the game's own step.
function $steer() {
    const app = $global.pp?.app;
    if (!app || app.fade_dir !== 0) return;
    if ($drill.want) {
        if (app.mode !== PPMode.overworld) pp_app_request(PPMode.overworld, {});
        else {
            $drill.want = false;
            pp_app_request(PPMode.battle, { encounter_id: $drill.fight, from_world: true });
        }
        return;
    }
    const battle = app.mode === PPMode.battle && $global.pp.battle;
    if (!battle || $global.pp.battle_encounter !== $drill.fight) return;        // a fight this page did not start
    if ($drill.pattern) battle.pattern_pool = [$drill.pattern];
    if ($el("drill").checked && [PPBattlePhase.intro, PPBattlePhase.menu, PPBattlePhase.message].includes(battle.phase)) {
        battle.actor.hp = battle.actor.max_hp;
        battle.messages = undefined;
        battle.attack_value = 1;
        pp_battle_phase_set(battle, PPBattlePhase.telegraph);
    }
}

function $boxes(arena) {
    const box = (x, y, size, colour) => {
        $g.globalAlpha = 1;
        $g.fillStyle = colour;
        $g.fillRect(x + 2, y + 2, size - 4, size - 4);              // the 2 px inset of pp_arena_check_hit
    };
    for (const h of arena.hazards) {
        const p = pp_arena_hazard_pos(h);
        box(p.x, p.y, h.size, "#ff3df0");
    }
    box(arena.marker.x, arena.marker.y, 8, "#00ff66");
}

function $tick(draw = true) {
    if (!$host.dead) $steer();
    $frame(draw);
    const arena = $global.pp?.battle?.arena;
    if (draw && arena && $el("boxes").checked) $boxes(arena);
    return arena;
}

function $panel(arena) {
    $el("error").textContent = $host.dead;
    $el("save").disabled = !$last;
    if (!arena) return;
    $el("running").textContent = arena.bhe ? "New engine" : $el("engine").value === "before" ? "Game as it was" : "Game's own code";
    $el("now").textContent = arena.pattern.id;
    $el("step").textContent = arena.phase_steps;
    $el("hits").textContent = arena.hits;
    $el("hash").textContent = arena.bhe ? pp_bhe_arena_hash(arena.bhe, $scratch) : "-";
}

const $wasd = { KeyW: 38, KeyA: 37, KeyS: 40, KeyD: 39 };
const $code = (e) => ($drill.fight && $global.pp?.battle?.arena && $wasd[e.code]) || e.keyCode;
$canvas.addEventListener("keydown", (e) => {
    if (e.ctrlKey || e.metaKey || e.altKey) return;
    e.preventDefault();
    const k = $code(e);
    if (!$keys.held.has(k)) $keys.pressed.add(k);
    $keys.held.add(k);
});
$canvas.addEventListener("keyup", (e) => { $keys.held.delete(e.keyCode); $keys.held.delete($wasd[e.code]); });
$canvas.addEventListener("blur", () => $keys.held.clear());

$el("start").onclick = () => { $start($el("fight").value, $el("pattern").value, $el("engine").value); $canvas.focus(); };
$el("save").onclick = () => {
    const a = document.createElement("a");
    a.href = URL.createObjectURL(new Blob([JSON.stringify($last) + "\n"], { type: "application/json" }));
    a.download = `${$last.pattern}-${$last.seed}.json`;
    a.click();
    URL.revokeObjectURL(a.href);
};

function $choices() {
    const data = (n) => JSON.parse($host.files[n]);
    const option = (value, text) => new Option(text, value);
    $el("fight").append(...data("encounters/all.json").encounters.map((e) => option(e.id, e.id)));
    $el("pattern").append(option("", "The enemy's own patterns"),
        ...data("patterns/all.json").patterns.map((p) => option(p.id, p.id + ($host.fingerprints[p.id] ? "" : " *"))));
    for (const name of ["fight", "pattern", "engine"]) if ($query.has(name)) $el(name).value = $query.get(name);
}

const $ready = (async () => {
    await Promise.all(Object.entries($png).map(async ([name, src]) => {
        const image = new Image();
        image.src = src;
        await image.decode();
        $host.images[name] = image;
    }));
    $choices();
    $enter(0);
    if ($query.has("fight")) $start($el("fight").value, $el("pattern").value, $el("engine").value);
    $canvas.focus();
    if ($query.has("paused")) return;                   // the tests step the game themselves
    let due = performance.now();
    (function loop(now) {
        due = Math.max(due, now - 100);                 // after a stall, slow down rather than jump
        let arena = $global.pp?.battle?.arena;
        while (due <= now) { arena = $tick(); due += 1000 / 60; }
        $panel(arena);
        requestAnimationFrame(loop);
    })(performance.now());
})();
