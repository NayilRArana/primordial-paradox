// fights/harness.js: whole fights in Node, no browser (REBUILD 1.12).
// Reads out/fights/game.js (runtime plus the compiled game, proofs left out),
// stubs the canvas so drawing is ignored, boots the game onto the ship, copies
// that whole state, and puts a copy back before each fight.
// Protocol: one JSON job a line on stdin, one result a line on stdout.
// Job fields: encounter, seed, skill, policy (kill or spare), patterns, power,
// extra, watch. mulberry32 from the seed gives the fight numbers (the encounter
// seed and the host seed) and, apart from them, the bot numbers. A result is
// won, spared, defeat, interrupted, stuck (no counted number changed for 7200
// ticks, or 120000 ticks in all) or crashed, with hits for each pattern.
// look() publishes the wire contract when the wire provides it, and stays
// defensive when it does not: arena mode, facing, lines, glide and shift_in,
// the power kind, charge, active ticks and aim point, whether a hazard sheet
// is faint, and the unseen enemy feet while they glint.
// Run: node fights/harness.js [--game PATH] [--synthetic] < jobs.jsonl
"use strict";

const fs = require("fs");
const path = require("path");
const vm = require("vm");

// ---- a canvas that ignores everything -------------------------------------
function makeContext(canvas) {
    const target = { canvas };
    return new Proxy(target, {
        get(t, p) {
            if (p in t) return t[p];
            if (p === "measureText") return () => ({ width: 0 });
            if (p === "createLinearGradient" || p === "createRadialGradient") return () => ({ addColorStop() {} });
            if (p === "getImageData") return (x, y, w, h) => ({ data: new Uint8ClampedArray(w * h * 4), width: w, height: h });
            return () => undefined;
        },
        set(t, p, v) { t[p] = v; return true; },
        has() { return true; }
    });
}
function makeCanvas() {
    const c = {
        width: 0, height: 0, style: {},
        getContext() { return makeContext(c); },
        addEventListener() {}, removeEventListener() {}, focus() {}, blur() {},
        toDataURL() { return ""; },
        getBoundingClientRect() { return { left: 0, top: 0, width: 0, height: 0 }; }
    };
    return c;
}
const mainCanvas = makeCanvas();
class StubImage {
    constructor() { this.width = 0; this.height = 0; }
    set src(v) { this._src = v; }
    get src() { return this._src || ""; }
}
globalThis.window = globalThis;
globalThis.document = {
    getElementById() { return mainCanvas; },
    createElement(tag) {
        if (tag === "canvas") return makeCanvas();
        return { style: {}, addEventListener() {}, appendChild() {}, setAttribute() {}, click() {}, focus() {} };
    },
    addEventListener() {}, removeEventListener() {},
    body: { appendChild() {}, removeChild() {} },
    documentElement: { style: {} }
};
globalThis.Image = StubImage;
globalThis.HTMLCanvasElement = function () {};
globalThis.requestAnimationFrame = () => 0;
globalThis.cancelAnimationFrame = () => {};
if (!globalThis.performance) globalThis.performance = { now: () => Date.now() };
if (!globalThis.location) globalThis.location = { search: "", href: "" };

// ---- bridge: appended to the bundle so it can see the game's own scope -----
const BRIDGE = `
globalThis.__fights_bridge = (function () {
    // Node side shims for data structures the browser runtime does not model yet
    // (the game uses queues for its demo bot). Plain array semantics, nothing drawn.
    if (!$.ds_queue_create) {
        $.ds_queue_create = () => ({ items: [] });
        $.ds_queue_enqueue = (q, v) => { q.items.push(v); };
        $.ds_queue_dequeue = (q) => q.items.shift();
        $.ds_queue_empty = (q) => q.items.length === 0;
        $.ds_queue_size = (q) => q.items.length;
        $.ds_queue_clear = (q) => { q.items.length = 0; };
        $.ds_queue_destroy = (q) => { q.items.length = 0; };
        $.ds_queue_head = (q) => q.items[0];
        $.ds_queue_tail = (q) => q.items[q.items.length - 1];
    }
    if (!$.ds_list_create) {
        $.ds_list_create = () => ({ items: [] });
        $.ds_list_add = (l, v) => { l.items.push(v); return l.items.length - 1; };
        $.ds_list_insert = (l, i, v) => { l.items.splice(i, 0, v); };
        $.ds_list_replace = (l, i, v) => { l.items[i] = v; };
        $.ds_list_delete = (l, i) => { l.items.splice(i, 1); };
        $.ds_list_clear = (l) => { l.items.length = 0; };
        $.ds_list_destroy = (l) => { l.items.length = 0; };
        $.ds_list_size = (l) => l.items.length;
        $.ds_list_get = (l, i) => l.items[i];
        $.ds_list_set = (l, i, v) => { l.items[i] = v; };
        $.ds_list_find_index = (l, v) => l.items.indexOf(v);
        $.ds_list_sort = (l, asc) => { l.items.sort((a, b) => asc ? (a < b ? -1 : a > b ? 1 : 0) : (a < b ? 1 : a > b ? -1 : 0)); };
    }
    if (!$.ds_stack_create) {
        $.ds_stack_create = () => ({ items: [] });
        $.ds_stack_push = (s, v) => { s.items.push(v); };
        $.ds_stack_pop = (s) => s.items.pop();
        $.ds_stack_empty = (s) => s.items.length === 0;
        $.ds_stack_size = (s) => s.items.length;
        $.ds_stack_clear = (s) => { s.items.length = 0; };
        $.ds_stack_destroy = (s) => { s.items.length = 0; };
        $.ds_stack_top = (s) => s.items[s.items.length - 1];
    }
    function clone(v, seen) {
        if (v === null || typeof v !== "object") return v;
        seen = seen || new Map();
        if (seen.has(v)) return seen.get(v);
        if (v instanceof Date) return new Date(v.getTime());
        if (ArrayBuffer.isView(v)) return v.slice();
        if (v instanceof ArrayBuffer) return v.slice(0);
        if (v instanceof Map) {
            const m = new Map(); seen.set(v, m);
            for (const [k, val] of v) m.set(clone(k, seen), clone(val, seen));
            return m;
        }
        if (v instanceof Set) {
            const s = new Set(); seen.set(v, s);
            for (const val of v) s.add(clone(val, seen));
            return s;
        }
        const o = Array.isArray(v) ? [] : {};
        seen.set(v, o);
        for (const k of Object.keys(v)) o[k] = clone(v[k], seen);
        return o;
    }
    function battle() { return $global.pp && $global.pp.battle ? $global.pp.battle : null; }
    function mode() { return $global.pp && $global.pp.app ? $global.pp.app.mode : -1; }
    function pickField(obj, names) {
        if (!obj || typeof obj !== "object") return undefined;
        for (const n of names) if (obj[n] !== undefined) return obj[n];
        return undefined;
    }
    function arenaField(a, names) {
        let v = pickField(a, names);
        if (v === undefined && a && a.bhe && typeof a.bhe === "object") v = pickField(a.bhe, names);
        if (v === undefined) v = pickField($global, names);
        return v;
    }
    function numField(a, names, fallback) {
        const v = arenaField(a, names);
        return typeof v === "number" && isFinite(v) ? v : fallback;
    }
    function feetInfo(a) {
        const v = arenaField(a, ["pp_bhe_unseen_feet", "unseen_feet", "unseenFeet", "bhe_unseen_feet"]);
        if (!v) return null;
        if (Array.isArray(v) && v.length >= 2 && typeof v[0] === "number" && typeof v[1] === "number") return { x: v[0], y: v[1] };
        if (typeof v === "object" && typeof v.x === "number" && typeof v.y === "number") return { x: v.x, y: v.y };
        return null;
    }
    function powerInfo(a) {
        const kinds = ["", "flash", "tide", "helm", "slow"];
        const p = a && typeof a === "object" ? (a.power || a.bhe_power || a.power_state || (a.bhe && a.bhe.power)) : null;
        const pobj = p && typeof p === "object" ? p : null;
        let kindRaw = pobj && pobj.kind !== undefined ? pobj.kind : arenaField(a, ["pp_bhe_power_kind", "bhe_power_kind", "power_kind"]);
        let kind = typeof kindRaw === "number" ? (kinds[kindRaw] || String(kindRaw)) : String(kindRaw || "");
        let charge = pobj && pobj.charge !== undefined ? pobj.charge : arenaField(a, ["pp_bhe_power_charge", "bhe_power_charge", "power_charge"]);
        charge = typeof charge === "number" && isFinite(charge) ? charge : null;
        const activeRaw = pobj ? pickField(pobj, ["active_ticks", "ticks_left", "left", "active"]) :
            arenaField(a, ["pp_bhe_power_active", "bhe_power_active", "power_active"]);
        const activeTicks = typeof activeRaw === "number" && isFinite(activeRaw) ? activeRaw : (activeRaw ? 1 : 0);
        const active = typeof activeRaw === "number" ? activeRaw > 0 : !!activeRaw;
        let aimX = pobj ? pickField(pobj, ["aim_x", "aimX"]) : arenaField(a, ["pp_bhe_power_aim_x", "bhe_power_aim_x", "power_aim_x"]);
        let aimY = pobj ? pickField(pobj, ["aim_y", "aimY"]) : arenaField(a, ["pp_bhe_power_aim_y", "bhe_power_aim_y", "power_aim_y"]);
        let aim = null;
        if (typeof aimX === "number" && typeof aimY === "number") aim = { x: aimX, y: aimY };
        else if (pobj && pobj.aim && typeof pobj.aim === "object" && typeof pobj.aim.x === "number" && typeof pobj.aim.y === "number") aim = { x: pobj.aim.x, y: pobj.aim.y };
        if (!kind && charge === null && !active && !aim) return null;
        return {
            kind, charge, active, active_ticks: activeTicks,
            full: charge !== null ? charge >= 180 : !!(pobj && pobj.full),
            aim_x: aim ? aim.x : null, aim_y: aim ? aim.y : null, aim
        };
    }
    function look(tick) {
        const b = battle();
        const app = ($global.pp && $global.pp.app) || {};
        let arena = null;
        if (b && b.arena) {
            const a = b.arena;
            arena = {
                pattern_id: (a.pattern && a.pattern.id) || (a.bhe && a.bhe.pattern && a.bhe.pattern.id) || "",
                hits: a.hits || 0, warn_steps: a.warn_steps || 0, phase_steps: a.phase_steps || 0,
                ended: !!a.ended, capped: !!a.capped,
                marker: a.marker ? { x: a.marker.x, y: a.marker.y, inv: a.marker.inv || 0 } : null,
                geometry: a.geometry ? { x1: a.geometry.x1, y1: a.geometry.y1, x2: a.geometry.x2, y2: a.geometry.y2 } : null,
                facing: a.facing === undefined ? null : a.facing,
                mode: a.mode === undefined ? null : a.mode,
                line: a.line === undefined ? null : a.line,
                lines: a.lines ? a.lines.slice() : null,
                glide: numField(a, ["glide", "glide_left", "glide_steps", "glide_ticks"], 0),
                shift_in: numField(a, ["shift_in", "next_shift_in", "shift_steps", "shift_ticks"], 0),
                unseen_feet: feetInfo(a),
                pp_bhe_unseen_feet: feetInfo(a),
                hazards: (a.hazards || []).filter((h) => h && h.alive !== false).map((h) => ({
                    x: h.x, y: h.y, size: h.size || 8, sprite: h.sprite || "",
                    faint: String(h.sprite || "").endsWith("_faint"),
                    dir: typeof h.dir === "number" ? h.dir : null,
                    speed: typeof h.speed === "number" ? h.speed : 0, age: h.age || 0
                })),
                power: powerInfo(a)
            };
        }
        let spareEnabled = false, talkEnabled = false;
        if (b && typeof pp_command_state === "function" && typeof PPCommand !== "undefined") {
            try { spareEnabled = !!pp_command_state(b, PPCommand.spare).enabled; } catch (e) { spareEnabled = false; }
            try { talkEnabled = !!pp_command_state(b, PPCommand.talk).enabled; } catch (e) { talkEnabled = false; }
        }
        return {
            tick, mode: app.mode, battle: !!b,
            phase: b ? b.phase : null, phase_steps: b ? b.phase_steps : 0,
            turn: b ? b.turn : 0, cursor: b ? b.cursor : 0,
            sub_stage: b ? (b.sub_stage || "") : "", talk_stage: b ? (b.talk_stage || "") : "",
            talk_cursor: b ? (b.talk_cursor || 0) : 0,
            talk_count: b && b.talk_options ? b.talk_options.length : 0,
            talk_live: b && b.talk_options ? b.talk_options.map((o) => !!(o && o.live)) : [],
            enemy_hp: b ? b.enemy_hp : null, enemy_max_hp: b && b.enemy ? b.enemy.max_hp : null,
            result: b ? b.result : 0, defeated: b ? !!b.defeated : false,
            trust: b ? (b.trust || 0) : 0, spare_enabled: spareEnabled, talk_enabled: talkEnabled,
            actor_hp: b && b.actor ? b.actor.hp : null,
            actor_max_hp: b && b.actor ? b.actor.max_hp : null,
            will: b && b.actor ? b.actor.will : null,
            party_hp: b && b.party ? b.party.map((m) => m.hp) : [],
            bar_pos: b && typeof b.bar_pos === "number" ? b.bar_pos : null,
            cdt: b && b.cdt ? { st: b.cdt.st, beat: b.cdt.beat, steps: b.cdt.steps } : null,
            ret: b && b.ret ? { pos: b.ret.pos, hold: b.ret.hold, shot: b.ret.shot } : null,
            arena, pattern_pool: b && b.pattern_pool ? b.pattern_pool.slice() : []
        };
    }
    function snapshot() {
        return {
            globals: clone($global), host: clone($host), instances: clone($instances),
            held: Array.from($keys.held), pressed: Array.from($keys.pressed),
            room: $.room, later: clone($later), saved: clone($saved),
            buffers: clone($buffers), texts: clone($texts), next: $next, goto: $goto,
            sprites: clone($sprites)
        };
    }
    function restoreObject(dst, src) {
        const c = clone(src);
        for (const k of Object.keys(dst)) if (!(k in c)) delete dst[k];
        for (const k of Object.keys(c)) dst[k] = c[k];
    }
    function restoreMap(dst, src) {
        const c = clone(src);
        dst.clear();
        for (const [k, v] of c) dst.set(k, v);
    }
    function restore(s) {
        restoreObject($global, s.globals);
        restoreObject($host, s.host);
        $instances = clone(s.instances);
        $keys.held = new Set(s.held);
        $keys.pressed = new Set(s.pressed);
        $.room = s.room;
        $later.length = 0;
        for (const v of clone(s.later)) $later.push(v);
        restoreMap($saved, s.saved);
        restoreMap($buffers, s.buffers);
        restoreMap($texts, s.texts);
        $next = s.next;
        $goto = s.goto;
        $tints.clear();
        $tilings.clear();
    }
    function bootShip() {
        $host.env.PP_WARP = "ship_small";
        $host.env.PP_MUTE = "1";
        $enter(0);
        const OVERWORLD = (typeof PPMode !== "undefined" && PPMode.overworld !== undefined) ? PPMode.overworld : 2;
        for (let i = 0; i < 9000; i++) {
            if ($host.dead) throw new Error("boot failed: " + String($host.dead).split("\\n")[0]);
            const app = $global.pp && $global.pp.app;
            if (app && app.mode === OVERWORLD && !app.fade_dir && app.pending === undefined) break;
            // Tap confirm at a person's pace through the title, as the game's own tour does.
            if (i % 50 < 2) { $keys.held = new Set([90]); } else { $keys.held = new Set(); }
            $keys.pressed = new Set();
            $frame(false);
            if ($host.dead) throw new Error("boot failed: " + String($host.dead).split("\\n")[0]);
        }
        $keys.held = new Set();
        $keys.pressed = new Set();
        for (let i = 0; i < 45; i++) $frame(false);
        const app2 = $global.pp && $global.pp.app;
        return app2 ? app2.mode : -1;
    }
    function setEncounterSeed(id, seed) {
        const rows = $global.pp_data && $global.pp_data.encounters && $global.pp_data.encounters.encounters;
        if (rows) for (const r of rows) if (r && r.id === id) r.seed = seed;
    }
    function startFight(id) {
        if (typeof pp_app_request === "function" && typeof PPMode !== "undefined") {
            pp_app_request(PPMode.battle, { encounter_id: id, from_world: true });
        } else {
            throw new Error("the game has no pp_app_request");
        }
    }
    function outcomeWord(b) {
        if (!b) return "";
        if (typeof pp_battle_outcome === "function") {
            try { return pp_battle_outcome(b); } catch (e) { return ""; }
        }
        if (b.defeated) return "defeat";
        if (b.result === 1) return "kill";
        if (b.result === 2) return "spare";
        if (b.result === 3) return "interrupted";
        return "unresolved";
    }
    return {
        $global, $host, $keys, clone, snapshot, restore, look, bootShip,
        setEncounterSeed, startFight, outcomeWord, battle, mode,
        frame(draw) { $frame(!!draw); },
        arenaOf(b) { return b && b.arena ? b.arena : null; },
        patternOf(a) { return a ? ((a.pattern && a.pattern.id) || (a.bhe && a.bhe.pattern && a.bhe.pattern.id) || "(arena)") : ""; }
    };
})();
`;

// ---- a minimal synthetic game with the same bridge contract -----------------
// Used when --synthetic is given, so the protocol, the seed streams and the bot
// can be tested without the full compiled game. One encounter, percy, whose
// battle rng is its encounter seed, phases like the real director, nine way
// dodges with hits counted per pattern.
const SYNTHETIC = `
const $global = { pp: { app: { mode: 2, fade_dir: 0, pending: undefined }, battle: undefined, world: {} },
    pp_data: { encounters: { encounters: [{ id: "percy", seed: 771, enemies: ["percy"] }] } }, pp_input: {} };
const $ = { room: 0 };
const $host = { files: {}, images: {}, env: {}, log: [], frame: 0, rooms: [{ name: "rm" }], objects: {}, scripts: {}, dead: "", seed: 1 };
const $keys = { held: new Set(), pressed: new Set() };
let $instances = [{ object: "obj_pp_game", persistent: true }];
let $goto = -1;
const $later = [];
const $saved = new Map();
const $buffers = new Map();
const $texts = new Map();
let $next = 1;
const $sprites = [];
const $tints = new Map();
const $tilings = new Map();
const PPMode = { overworld: 2, battle: 4 };
const PPBattlePhase = { intro: 0, menu: 1, resolve: 2, message: 3, telegraph: 4, dodge: 5, result: 6, ended: 7 };
const PPCommand = { fight: 0, power: 1, talk: 2, spare: 3, item: 4, equip: 5 };
const PPResult = { none: 0, kill: 1, spare: 2, interrupt: 3 };
function $enter(r) { $.room = r; }
function synthRngNext(b) {
    b.rng.state = (b.rng.state * 1664525 + 1013904223) % 4294967296;
    return b.rng.state / 4294967296;
}
function pp_command_state(b, id) {
    if (id === PPCommand.spare) return { enabled: b.trust >= 6, reason: "not yet" };
    if (id === PPCommand.item) return { enabled: b.actor.items.length > 0, reason: "bag empty" };
    return { enabled: true, reason: "" };
}
function pp_battle_outcome(b) {
    if (b.defeated) return "defeat";
    if (b.result === PPResult.kill) return "kill";
    if (b.result === PPResult.spare) return "spare";
    if (b.result === PPResult.interrupt) return "interrupted";
    return "unresolved";
}
function pp_battle_finished(b) { return b.phase === PPBattlePhase.ended; }
function pp_app_request(m, params) {
    const app = $global.pp.app;
    if (m === PPMode.battle) {
        const enc = $global.pp_data.encounters.encounters.find((e) => e.id === params.encounter_id) || $global.pp_data.encounters.encounters[0];
        $global.pp.battle = {
            encounter: enc, enemy: { id: "percy", max_hp: 20 }, actor: { hp: 30, max_hp: 30, will: 10, items: [{ id: "salve" }] },
            party: [{ hp: 30, max_hp: 30 }], phase: PPBattlePhase.intro, phase_steps: 0, turn: 0,
            cursor: 0, sub_stage: "", talk_stage: "", talk_options: [{}, {}, {}], talk_cursor: 0,
            trust: 0, enemy_hp: 20, attack_range: { min: 3, max: 3 }, attack_value: 3,
            rng: { state: (enc.seed || 1) % 4294967296 }, arena: undefined, pattern_pool: ["synth_a"],
            result: PPResult.none, defeated: false, bar_pos: 0, after: "menu", aim_done: false
        };
        app.mode = PPMode.battle;
    } else {
        app.mode = m;
        $global.pp.battle = undefined;
    }
}
function synthPhase(b, p) { b.phase = p; b.phase_steps = 0; }
function synthBattle(b) {
    b.phase_steps += 1;
    const held = $keys.held, pressed = $keys.pressed;
    if (b.phase === PPBattlePhase.intro) {
        if (b.phase_steps >= 30) synthPhase(b, PPBattlePhase.menu);
    } else if (b.phase === PPBattlePhase.menu) {
        if (b.sub_stage) {
            if (pressed.has(88)) { b.sub_stage = ""; }
            else if (pressed.has(90)) {
                const which = b.sub_stage; b.sub_stage = ""; b.turn += 1;
                if (which === "power") { b.enemy_hp -= 4; if (b.enemy_hp <= 0) { b.result = PPResult.kill; synthPhase(b, PPBattlePhase.result); return; } }
                if (which === "item") { b.actor.hp = Math.min(30, b.actor.hp + 5); b.party[0].hp = b.actor.hp; }
                b.after = "telegraph"; synthPhase(b, PPBattlePhase.message);
            }
            return;
        }
        if (pressed.has(38)) b.cursor = ((b.cursor % 2) + 2 * ((Math.floor(b.cursor / 2) + 2) % 3));
        if (pressed.has(40)) b.cursor = ((b.cursor % 2) + 2 * ((Math.floor(b.cursor / 2) + 1) % 3));
        if (pressed.has(37)) b.cursor = (b.cursor % 2 === 0) ? b.cursor + 1 : b.cursor - 1;
        if (pressed.has(39)) b.cursor = (b.cursor % 2 === 0) ? b.cursor + 1 : b.cursor - 1;
        if (pressed.has(90)) {
            const cmd = b.cursor; b.turn += 1;
            if (cmd === PPCommand.power) { b.sub_stage = "power"; }
            else if (cmd === PPCommand.item) { b.sub_stage = "item"; }
            else if (cmd === PPCommand.equip) { b.after = "menu"; synthPhase(b, PPBattlePhase.message); }
            else if (cmd === PPCommand.talk) { b.trust += 2; b.after = "menu"; synthPhase(b, PPBattlePhase.message); }
            else if (cmd === PPCommand.spare) {
                if (b.trust >= 6) { b.result = PPResult.spare; b.enemy_hp = 0; synthPhase(b, PPBattlePhase.result); }
                else { b.after = "menu"; synthPhase(b, PPBattlePhase.message); }
            } else { synthPhase(b, PPBattlePhase.resolve); }
        }
    } else if (b.phase === PPBattlePhase.resolve) {
        b.bar_pos = (b.phase_steps * 5) % 101;
        if (pressed.has(90)) {
            b.enemy_hp -= b.bar_pos >= 40 && b.bar_pos <= 60 ? 6 : 3;
            if (b.enemy_hp <= 0) { b.result = PPResult.kill; synthPhase(b, PPBattlePhase.result); }
            else { b.after = "telegraph"; synthPhase(b, PPBattlePhase.message); }
        }
    } else if (b.phase === PPBattlePhase.message) {
        if (b.phase_steps >= 20 && pressed.has(90)) {
            synthPhase(b, b.after === "telegraph" ? PPBattlePhase.telegraph : PPBattlePhase.menu);
        }
    } else if (b.phase === PPBattlePhase.telegraph) {
        if (b.phase_steps >= 10) {
            const pid = b.pattern_pool[0] || "synth_a";
            b.arena = {
                pattern: { id: pid }, hits: 0, warn_steps: 5, phase_steps: 0, ended: false, capped: false,
                attack: 3, mode: 0, facing: null, line: null, lines: null, glide: 0, shift_in: 0,
                pp_bhe_unseen_feet: null, unseen_feet: null,
                geometry: { x1: 48, y1: 70, x2: 208, y2: 170 },
                marker: { x: 124, y: 116, inv: 0 }, hazards: [], spawnIn: 20, rngState: b.rng.state
            };
            synthPhase(b, PPBattlePhase.dodge);
        }
    } else if (b.phase === PPBattlePhase.dodge) {
        const a = b.arena;
        a.phase_steps += 1;
        if (a.warn_steps > 0) a.warn_steps -= 1;
        let mx = 0, my = 0;
        if (held.has(37)) mx -= 1;
        if (held.has(39)) mx += 1;
        if (held.has(38)) my -= 1;
        if (held.has(40)) my += 1;
        if (a.warn_steps === 0 && (mx || my)) {
            const len = Math.hypot(mx, my);
            a.marker.x = Math.min(Math.max(a.marker.x + (mx / len) * 2, a.geometry.x1), a.geometry.x2 - 8);
            a.marker.y = Math.min(Math.max(a.marker.y + (my / len) * 2, a.geometry.y1), a.geometry.y2 - 8);
        }
        if (a.warn_steps === 0) {
            a.spawnIn -= 1;
            if (a.spawnIn <= 0) {
                a.spawnIn = 24;
                a.rngState = (a.rngState * 1664525 + 1013904223) % 4294967296;
                const side = a.rngState % 4;
                let x = 100, y = 60;
                if (side === 0) { x = 60 + (a.rngState % 130); y = 62; }
                if (side === 1) { x = 60 + (a.rngState % 130); y = 178; }
                if (side === 2) { x = 40; y = 80 + (a.rngState % 80); }
                if (side === 3) { x = 216; y = 80 + (a.rngState % 80); }
                const mcx = a.marker.x + 4, mcy = a.marker.y + 4;
                const ang = Math.atan2(mcy - (y + 4), mcx - (x + 4));
                a.hazards.push({ x, y, size: 8, sprite: "synth_bul", dir: -ang * 180 / Math.PI, speed: 1.6,
                    vx: Math.cos(ang) * 1.6, vy: Math.sin(ang) * 1.6, age: 0, alive: true });
            }
            for (const h of a.hazards) { h.x += h.vx; h.y += h.vy; h.age += 1; }
            a.hazards = a.hazards.filter((h) => h.x > 30 && h.x < 226 && h.y > 52 && h.y < 188 && h.age < 400);
            if (a.marker.inv > 0) a.marker.inv -= 1;
            const mcx = a.marker.x + 4, mcy = a.marker.y + 4;
            for (const h of a.hazards) {
                if (a.marker.inv > 0) break;
                const need = (h.size / 2 - 2) + 2;
                if (Math.abs(h.x + 4 - mcx) < need && Math.abs(h.y + 4 - mcy) < need) {
                    a.hits += 1; a.marker.inv = 30;
                    b.actor.hp = Math.max(0, b.actor.hp - a.attack); b.party[0].hp = b.actor.hp;
                }
            }
        }
        if (b.actor.hp <= 0) { b.defeated = true; synthPhase(b, PPBattlePhase.result); }
        else if (a.phase_steps >= 320) { b.arena = undefined; synthPhase(b, PPBattlePhase.menu); }
    } else if (b.phase === PPBattlePhase.result) {
        if (b.phase_steps >= 40) synthPhase(b, PPBattlePhase.ended);
    } else if (b.phase === PPBattlePhase.ended) {
        if (pressed.has(90)) pp_app_request(PPMode.overworld, {});
    }
}
function $frame(draw) {
    $host.frame += 1;
    const app = $global.pp.app;
    if (app.mode === PPMode.battle && $global.pp.battle) synthBattle($global.pp.battle);
    $keys.pressed.clear();
}
`;

// ---- main --------------------------------------------------------------------
function main() {
    const args = process.argv.slice(2);
    let gamePath = null;
    let synthetic = false;
    for (let i = 0; i < args.length; i++) {
        if (args[i] === "--synthetic") synthetic = true;
        else if (args[i] === "--game") gamePath = args[++i];
        else if (args[i].startsWith("--game=")) gamePath = args[i].slice(7);
        else if (!gamePath && !args[i].startsWith("--")) gamePath = args[i];
    }
    const here = path.dirname(__filename);
    if (!gamePath) gamePath = path.join(here, "..", "out", "fights", "game.js");
    const botsPath = path.join(here, "bots.js");

    let source;
    if (synthetic) {
        source = SYNTHETIC;
    } else {
        if (!fs.existsSync(gamePath)) {
            process.stderr.write("fights harness: game bundle not found at " + gamePath +
                " (run python -m fights.prepare, or pass --synthetic)\n");
            process.exit(2);
        }
        source = fs.readFileSync(gamePath, "utf-8");
    }
    const combined = source + "\n" + BRIDGE + "\n" + fs.readFileSync(botsPath, "utf-8") + "\n";
    vm.runInThisContext(combined, { filename: synthetic ? "synthetic-game.js" : gamePath });

    const B = globalThis.__fights_bridge;
    const BOTS = globalThis.__fights_bots;
    const OVERWORLD = 2;

    let bootError = "";
    let snapshot = null;
    try {
        const m = B.bootShip();
        if (m !== OVERWORLD) bootError = "boot did not reach the overworld on ship_small (mode " + m + ")";
        else snapshot = B.snapshot();
    } catch (e) {
        bootError = "boot failed: " + String((e && e.message) || e).split("\n")[0];
    }
    if (bootError) process.stderr.write("fights harness: " + bootError + "\n");

    const input = fs.readFileSync(0, "utf-8");
    const lines = input.split(/\r?\n/).filter((l) => l.trim() !== "");
    const out = [];

    function mapOutcome(w) {
        if (w === "kill") return "won";
        if (w === "spare") return "spared";
        if (w === "defeat") return "defeat";
        if (w === "interrupted") return "interrupted";
        return "";
    }

    for (const line of lines) {
        let job;
        try { job = JSON.parse(line); } catch (e) { continue; }
        const seed = (job.seed === undefined ? 0 : job.seed) >>> 0;
        const skill = job.skill || "average";
        const policy = job.policy || "kill";
        const result = {
            result: "crashed", encounter: job.encounter || "", seed, skill, policy,
            power: job.power || null, ticks: 0, turns: 0, hits: {}, total_hits: 0, error: ""
        };
        if (bootError || !snapshot) { result.error = bootError || "no snapshot"; out.push(JSON.stringify(result)); continue; }

        const fightRng = BOTS.mulberry32(seed);
        const botRng = BOTS.mulberry32((seed ^ 0x9E3779B9) >>> 0);
        const bot = BOTS.makeBot({ skill, policy, rng: botRng, power: job.power || "" });
        const hitsByPattern = {};
        const addHits = (pid, n) => { if (n) hitsByPattern[pid || "(arena)"] = (hitsByPattern[pid || "(arena)"] || 0) + n; };

        try {
            B.restore(snapshot);
            B.setEncounterSeed(job.encounter, Math.floor(fightRng() * 4294967296));
            B.$host.seed = Math.floor(fightRng() * 2147483648);
            if (job.power) B.$global.pp_bhe_power = job.power;
            else delete B.$global.pp_bhe_power;
            B.startFight(job.encounter);

            let lastSig = null, still = 0, seenBattle = false, outcome = "";
            let lastArena = null, lastPattern = "";
            let prevHeld = new Set();
            let ticks = 0;
            for (ticks = 1; ticks <= 120000; ticks++) {
                let b = B.battle();
                if (b && Array.isArray(job.patterns) && job.patterns.length) b.pattern_pool = job.patterns.slice();
                const look = B.look(ticks);
                const keys = b ? bot.step(look) : [];
                const held = new Set(keys);
                B.$keys.held = held;
                B.$keys.pressed = new Set(Array.from(held).filter((k) => !prevHeld.has(k)));
                prevHeld = held;
                B.frame(!!job.watch);
                if (B.$host.dead) throw new Error(String(B.$host.dead).split("\n")[0]);

                const b2 = B.battle();
                const a2 = B.arenaOf(b2);
                if (a2 !== lastArena) {
                    if (lastArena) addHits(lastPattern, lastArena.hits || 0);
                    lastArena = a2; lastPattern = B.patternOf(a2);
                }
                if (b2) {
                    seenBattle = true;
                    if (typeof b2.turn === "number") result.turns = b2.turn;
                    const w = B.outcomeWord(b2);
                    const mapped = mapOutcome(w);
                    if (mapped) outcome = mapped;
                }
                if (outcome) { result.result = outcome; break; }
                if (seenBattle && !b2 && B.mode() === OVERWORLD) { result.result = "interrupted"; break; }
                if (ticks > 120000) break;
                const hpSum = b2 && b2.party ? b2.party.reduce((s, m) => s + (m.hp || 0), 0) : 0;
                const sig = [B.mode(), b2 ? b2.phase : -1, b2 ? b2.enemy_hp : null, hpSum,
                    a2 ? (a2.hits || 0) : 0, b2 ? b2.turn : 0].join("|");
                if (sig === lastSig) { still += 1; if (still >= 7200) { result.result = "stuck"; break; } }
                else { still = 0; lastSig = sig; }
                if (ticks === 120000) result.result = "stuck";
            }
            if (lastArena) addHits(lastPattern, lastArena.hits || 0);
            result.ticks = Math.min(ticks, 120000);
            if (ticks > 120000) result.result = "stuck";
        } catch (e) {
            result.result = "crashed";
            result.error = String((e && e.message) || e).split("\n")[0].slice(0, 300);
            // Keep whatever pattern hits were already counted before the crash.
            if (result.ticks === 0) result.ticks = 0;
        }
        result.hits = hitsByPattern;
        result.total_hits = Object.values(hitsByPattern).reduce((s, n) => s + n, 0);
        if (job.extra !== undefined) result.extra = job.extra;
        out.push(JSON.stringify(result));
    }
    process.stdout.write(out.join("\n") + (out.length ? "\n" : ""));
}

main();
