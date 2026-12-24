// The page around the game: choosing a fight and a pattern, and recording each dodge the whole-number engine plays.
"use strict";

const $el = (id) => document.getElementById(id);
const $query = new URLSearchParams(location.search);
for (const [k, v] of $query) if (k.startsWith("PP_")) $host.env[k] = v;         // the game's own debug doors
$host.env.PP_WARP ??= "ship_small";                                             // the map this upload has whole
const $drill = { fight: "", pattern: "", band: null, want: false, power: "" };
let $run = null, $last = null;
$global.pp_bhe_power = "";

const $missing = Object.entries($host.builtins).filter(([n]) => !(n in $));
if ($missing.length) $host.dead = "runtime.js lacks: " + $missing.map(([n, at]) => `${n} (${at})`).join(", ");

// Record every step the whole-number engine takes, in the format python3 -m bhe replay reads.
const $step = window.pp_arena_step;
window.pp_arena_step = function (arena, vx, vy) {
    const engine = arena.bhe;
    if (engine && engine.tick === 0) {
        const { band, speed_mult } = arena.intensity, speed = Number(speed_mult.toFixed(6));
        $run = { format: 3, kind: "replay", pattern: engine.pattern.id, band, speed_mult: speed,
            fingerprint: $host.fingerprints[`${engine.pattern.id}|${band}|${speed}`], seed: engine.rng, inputs: [], hashes: [] };
    }
    const answer = $step(arena, vx, vy);
    if (engine && arena.bhe && $run) {
        $run.hashes.push(pp_bhe_arena_hash(engine, $scratch));
        const tail = $run.inputs.at(-1), told = [arena.bhe_mask, arena.bhe_rate];
        if (tail && tail[0] === told[0] && (tail[2] ?? PP_FULL) === told[1]) tail[1] += 1;
        else $run.inputs.push(told[1] === PP_FULL ? [told[0], 1] : [told[0], 1, told[1]]);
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
const $spawn = pp_recipe_spawn, PP_FULL = 65536;

// The fight's own mercy band, unless the page asks for one.
const $intensity = window.pp_battle_mercy_intensity;
window.pp_battle_mercy_intensity = (battle) => {
    const own = $intensity(battle);
    return $drill.band && $global.pp.battle_encounter === $drill.fight ? { ...own, ...$drill.band } : own;
};

function $start(fight, pattern, engine, band = "", power = "") {
    const [b, speed] = band.split("|").map(Number);
    Object.assign($drill, { fight, pattern, want: true, band: band ? { band: b, speed_mult: speed } : null, power: power || "" });
    $global.pp_bhe_on = engine === "on";
    $global.pp_bhe_power = power || "";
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

// The masks of a proven plan that gets this very phase through untouched, or [] when proofs/dodges.json has none.
function $way(arena) {
    const { band, speed_mult } = arena.intensity;
    for (const plan of $host.proofs[`${arena.pattern.id}|${band}|${Number(speed_mult.toFixed(6))}`] ?? []) {
        const masks = plan.flatMap(([mask, ticks]) => Array(ticks).fill(mask));
        const trial = pp_bhe_arena_new(arena.bhe.pattern, arena.bhe.rng);
        while (!trial.ended) pp_bhe_arena_step(trial, masks[trial.tick] ?? 0);
        if (trial.cleared) return masks;
    }
    return [];
}
let $pilot = null;
function $fly(arena) {
    if (!$el("auto").checked || !arena?.bhe) {
        if ($pilot) $keys.held.clear();
        $pilot = null;
        return;
    }
    if (arena.bhe.tick === 0) $pilot = $way(arena);
    const mask = $pilot?.[arena.bhe.tick] ?? 0;
    $keys.held = new Set([[1, 37], [2, 39], [4, 38], [8, 40]].filter(([bit]) => mask & bit).map(([, key]) => key));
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
    if (!$host.dead) {
        $steer();
        $fly($global.pp?.battle?.arena);
    }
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
    $el("now").textContent = `${arena.pattern.id}, band ${arena.intensity.band}, speed x${arena.intensity.speed_mult}`;
    $el("step").textContent = arena.phase_steps;
    $el("hits").textContent = arena.hits;
    $el("hash").textContent = arena.bhe ? pp_bhe_arena_hash(arena.bhe, $scratch) : "-";
    // Mode, the next shift and the power, read defensively: the wire publishes them on the arena when it has them.
    const eng = arena.bhe || {};
    const modeNames = ["free", "guard (shield)", "lines (rails)"];
    const pMode = arena.mode ?? eng.mode;
    const glide = arena.glide ?? eng.glide ?? 0;
    if ($el("mode")) $el("mode").textContent = pMode === undefined || pMode === null ? "-" :
        `${modeNames[pMode] ?? "mode " + pMode}${glide ? ` (gliding ${glide})` : ""}`;
    const shiftIn = arena.shift_in ?? eng.shift_in ?? eng.next_shift ?? null;
    if ($el("shift")) $el("shift").textContent = shiftIn ? `${shiftIn} ticks` : "-";
    const pKind = arena.pp_bhe_power_kind ?? arena.bhe_power_kind ?? $global.pp_bhe_power_kind ??
        (arena.power && arena.power.kind) ?? eng.power_kind ?? "";
    const pCharge = arena.pp_bhe_power_charge ?? arena.bhe_power_charge ?? $global.pp_bhe_power_charge ??
        (arena.power && arena.power.charge);
    const pActive = arena.pp_bhe_power_active ?? arena.bhe_power_active ?? $global.pp_bhe_power_active ??
        (arena.power && arena.power.active);
    if ($el("powerstate")) $el("powerstate").textContent = pKind ?
        `${pKind}${pCharge !== undefined && pCharge !== null ? " " + pCharge + "/180" : ""}${pActive ? " active" : ""}` : "-";
}

const $wasd = { KeyW: 38, KeyA: 37, KeyS: 40, KeyD: 39 };
const $code = (e) => ($drill.fight && $global.pp?.battle?.arena && $wasd[e.code]) || e.keyCode;
$canvas.addEventListener("keydown", (e) => {
    if (e.ctrlKey || e.metaKey || e.altKey) return;
    e.preventDefault();
    const k = $code(e);
    if (!$keys.held.has(k)) $keys.pressed.add(k);
    $keys.held.add(k);
    if (e.key.length === 1) $.keyboard_string += e.key;
    else if (e.key === "Enter") $.keyboard_string += "\r";
    else if (e.key === "Backspace") $.keyboard_string = $.keyboard_string.slice(0, -1);
});
$canvas.addEventListener("keyup", (e) => { $keys.held.delete(e.keyCode); $keys.held.delete($wasd[e.code]); });
$canvas.addEventListener("blur", () => $keys.held.clear());

const $picked = () => ["fight", "pattern", "engine", "band", "power"].map((id) => $el(id) ? $el(id).value : "");
$el("start").onclick = () => { $start(...$picked()); $canvas.focus(); };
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
    const encounters = data("encounters/all.json").encounters;
    // Hadrian, Konrad, Atlas, Prometheus, the Ferryman, Mika and the star pattern join the choosers only when
    // the bundle provides them: a fight entry for an encounter that is there, and the new attacks first among
    // the patterns. Mika and the star are pattern only entries unless an encounter row named for them lands too.
    const EXTRA = ["hadrian", "konrad", "atlas", "prometheus", "ferryman", "ferry", "mika", "star"];
    const isExtra = (id) => EXTRA.some((n) => String(id).includes(n)) || String(id).startsWith("m3_");
    const fightIds = new Set(encounters.map((e) => e.id));
    const fightOptions = encounters.map((e) => option(e.id, e.id));
    for (const name of EXTRA) {
        const hit = encounters.find((e) => String(e.id).includes(name));
        if (hit && !fightIds.has(hit.id)) fightOptions.push(option(hit.id, hit.id));
    }
    $el("fight").append(...fightOptions);
    const pats = data("patterns/all.json").patterns;
    $el("pattern").append(option("", "The enemy's own patterns"),
        ...pats.filter((p) => isExtra(p.id)).map((p) => option(p.id, p.id)),
        ...pats.filter((p) => !isExtra(p.id)).map((p) => option(p.id, p.id)));
    for (const name of ["fight", "pattern", "engine", "band", "power"]) if ($query.has(name) && $el(name)) $el(name).value = $query.get(name);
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
    if ($query.has("fight")) $start(...$picked());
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
