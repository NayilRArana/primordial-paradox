// Runs the .gml files of gamemaker/ as they are, in Node, whose numbers are the same 64-bit doubles as GML's reals.
// Only GML's own spelling is translated: #macro, mod, div, exit. Only the built-ins below exist, with GameMaker's behaviour,
// so a name GameMaker does not have, or one nobody checked, stops the run.
//
//   node run_gml.js vectors.json           check every recorded run, print one JSON line of results
//   node run_gml.js vectors.json object    drive obj_bhe_check through its events instead, with scripted keys
//   node run_gml.js vectors.json syntax    load pp_bhe, pp_bhe_check and pp_bhe_wire only (a syntax sanity check)
//   node run_gml.js runs.json shipped DIR  run the game's own pp_dodge_arena.gml, from the scripts folder DIR, and print
//                                          what it did on every step
"use strict";
const fs = require("fs");
const path = require("path");
const vm = require("vm");
const crypto = require("crypto");

const root = path.join(__dirname, "..", "gamemaker");
const macros = new Map();
function translate(file) {
    let text = fs.readFileSync(path.resolve(root, file), "utf8").replace(/\/\/.*$/gm, "");
    // The uploaded game was scrubbed of three ordinary words. A clean checkout has none of these, and is left alone.
    text = text.replaceAll("def4ult", "default").replaceAll("s33d", "seed").replaceAll("k3y", "key");
    text = text.replace(/^#macro\s+(\w+)\s+(.+)$/gm, (_, name, value) => { macros.set(name, `(${value.trim()})`); return ""; });
    text = text.replace(/([\w.]+) div (\w+)/g, "trunc($1 / $2)");
    return text.replace(/"[^"]*"|\b\w+\b/g, (t) => macros.get(t) ?? (t === "mod" ? "%" : t === "exit" ? "return" : t));
}

const buffers = [];
const sizes = { u32: 4, s32: 4 };
const log = [];
const drawn = {};
const keys = { held: new Set(), pressed: new Set() };
const draw = (name) => (...args) => {
    if (args.some((a) => a === undefined || Number.isNaN(a))) throw new Error(`${name}(${args})`);
    drawn[name] = (drawn[name] ?? 0) + 1;
};
const env = {
    floor: Math.floor, trunc: Math.trunc, min: Math.min, max: Math.max, sqrt: Math.sqrt, abs: Math.abs, undefined,
    real: Number, string: String, ord: (s) => s.charCodeAt(0),
    string_lower: (s) => String(s).toLowerCase(),
    string_pos: (sub, s) => String(s).indexOf(sub) + 1,
    cos: (d) => Math.cos(d * Math.PI / 180), sin: (d) => Math.sin(d * Math.PI / 180),
    lengthdir_x: (len, dir) => len * Math.cos(dir * Math.PI / 180),
    lengthdir_y: (len, dir) => -len * Math.sin(dir * Math.PI / 180),
    point_direction: (x1, y1, x2, y2) => (Math.atan2(-(y2 - y1), x2 - x1) * 180 / Math.PI + 360) % 360,
    point_distance: (x1, y1, x2, y2) => Math.hypot(x2 - x1, y2 - y1),
    array_length: (a) => { if (!Array.isArray(a)) throw new Error("array_length of a non-array"); return a.length; },
    array_push: (a, v) => { a.push(v); },
    is_struct: (v) => typeof v === "object" && v !== null && !Array.isArray(v),
    is_undefined: (v) => v === undefined,
    is_string: (v) => typeof v === "string",
    is_array: (v) => Array.isArray(v),
    is_bool: (v) => typeof v === "boolean",
    variable_struct_exists: (s, name) => s !== null && typeof s === "object" && Object.hasOwn(s, name),
    variable_struct_get_names: (s) => Object.keys(s),
    variable_struct_get: (s, name) => s[name],
    array_sort: (a, _ascending) => { a.sort(); return a; },
    asset_get_index: (_name) => -1,
    sprite_get_width: (_index) => 16,
    sprite_get_height: (_index) => 16,
    sprite_get_number: (_index) => 1,
    pp_action: (_name) => false,
    string_copy: (s, index, count) => s.substr(index - 1, count),
    json_parse: JSON.parse,
    buffer_grow: "grow", buffer_seek_start: "start", buffer_u32: "u32", buffer_s32: "s32", buffer_text: "text",
    buffer_create: (size, kind, align) => {
        if (kind !== "grow" || align !== 1) throw new Error("only growing, byte aligned buffers are modelled");
        return buffers.push({ bytes: Buffer.alloc(size), at: 0 }) - 1;
    },
    buffer_seek: (b, base, offset) => { buffers[b].at = offset; },
    buffer_tell: (b) => buffers[b].at,
    buffer_write: (b, type, value) => {
        const buf = buffers[b];
        if (!Number.isInteger(value)) throw new Error(`buffer_write of ${value}`);
        if (buf.at + sizes[type] > buf.bytes.length) buf.bytes = Buffer.concat([buf.bytes, Buffer.alloc(buf.bytes.length)]);
        if (type === "u32") buf.bytes.writeUInt32LE(value, buf.at); else buf.bytes.writeInt32LE(value, buf.at);
        buf.at += sizes[type];
    },
    buffer_sha1: (b, offset, size) =>
        crypto.createHash("sha1").update(buffers[b].bytes.subarray(offset, offset + size)).digest("hex"),
    buffer_load: () => buffers.push({ bytes: fs.readFileSync(process.argv[2]), at: 0 }) - 1,
    buffer_read: (b) => buffers[b].bytes.toString("utf8"),
    buffer_delete: (b) => { if (!buffers[b]) throw new Error("buffer deleted twice"); buffers[b] = null; },
    file_exists: () => fs.existsSync(process.argv[2]),
    environment_get_variable: (name) => process.env[name] ?? "",
    show_debug_message: (text) => { log.push(text); },
    game_end: () => { env.closed = true; },
    keyboard_check: (k) => keys.held.has(k), keyboard_check_pressed: (k) => keys.pressed.has(k),
    vk_left: 37, vk_right: 39, vk_up: 38, vk_down: 40, vk_escape: 27, vk_tab: 9,
    c_white: 1, c_lime: 2, c_red: 3, c_navy: 4, c_aqua: 5, c_maroon: 6,
    draw_set_colour: draw("colour"), draw_text: draw("text"), draw_rectangle: draw("rectangle"),
    draw_line: draw("line"), draw_sprite: draw("sprite"), draw_sprite_ext: draw("sprite_ext"),
    draw_set_alpha: draw("alpha"), draw_get_colour: () => 1,
    draw_get_alpha: () => 1, draw_set_halign: draw("halign"), draw_set_valign: draw("valign"),
    fa_left: 0, fa_center: 1, fa_right: 2, fa_top: 0, fa_middle: 1, fa_bottom: 2,
};
const context = vm.createContext(env);
const load = (file) => vm.runInContext(translate(file), context, { filename: file });
if (process.argv[3] !== "shipped") {
    load("scripts/pp_bhe/pp_bhe.gml");
    load("scripts/pp_bhe_check/pp_bhe_check.gml");
}
const names = Object.keys(env).length;

if (process.argv[3] === "syntax") {
    // Load the wire too: every file under gamemaker/ parses in Node, which is all this mode claims.
    load("wire/pp_bhe_wire.gml");
    console.log(JSON.stringify({ syntax: "ok", arena_new: typeof env.pp_arena_new,
        arena_step: typeof env.pp_arena_step, arena_draw: typeof env.pp_arena_draw,
        enemy_big: typeof env.pp_battle_draw_enemy_big, band_frame: typeof env.pp_battle_draw_band_frame,
        wire_words: typeof env.pp_bhe_wire_words }));
} else if (process.argv[3] === "shipped") {
    shipped();
} else if (process.argv[3] === "debug") {
    debugRun();
} else if (process.argv[3] !== "object") {
    const data = JSON.parse(fs.readFileSync(process.argv[2], "utf8"));
    const buffer = env.buffer_create(1024, "grow", 1);
    const results = data.runs.map((r) => env.pp_bhe_check_run(data.patterns, r, buffer));
    // A script that forgets `var` would write to whatever instance called it.
    if (Object.keys(env).length !== names) throw new Error("a script assigned an undeclared variable");
    console.log(JSON.stringify({ runs: results.length, steps: results.reduce((n, r) => n + r.steps, 0),
        wrong: results.filter((r) => !r.ok).map((r) => r.text) }));
} else {
    // Instance variables become globals of this context, which is enough for one instance of one object.
    const event = (name) => vm.runInContext(`(function () {${translate(`objects/obj_bhe_check/${name}_0.gml`)}\n})`,
        context, { filename: name });
    const [create, step, render, cleanup] = ["Create", "Step", "Draw", "CleanUp"].map(event);
    create();
    const script = [[600, [39]], [30, [40, 65]], [1, [9]], [700, [38, 37]], [1, [82]], [40, []]];
    let frames = 0;
    const frame = () => { step(); if (!env.closed) render(); keys.pressed.clear(); frames += 1; };
    while (env.verdict === "") frame();
    const checked = frames;
    const seen = [];
    for (const [count, held] of script) {
        keys.held = new Set(held);
        keys.pressed = new Set(held);
        for (let i = 0; i < count && !env.closed; i += 1) frame();
        if (env.arena) seen.push({ id: env.arena.pattern.id, tick: env.arena.tick, ended: env.arena.ended, x: env.arena.x });
    }
    keys.pressed = new Set([27]);
    frame();
    cleanup();
    console.log(JSON.stringify({ verdict: env.verdict, checked, seen, closed: env.closed, drawn, log }));
}

// One recorded run stepped with its state printed after every tick, for bisecting a divergence against Arena.
// Usage: node run_gml.js vectors.json debug PATTERN SEED [POWER]   (seed -1 or omitted matches every seed).
function debugRun() {
    const data = JSON.parse(fs.readFileSync(process.argv[2], "utf8"));
    const wantPattern = process.argv[4];
    const wantSeed = process.argv[5] === undefined ? -1 : Number(process.argv[5]);
    const wantPower = process.argv[6] || "";
    const out = [];
    for (const run of data.runs) {
        if (wantPattern && run.pattern !== wantPattern) continue;
        if (wantSeed >= 0 && run.seed !== wantSeed) continue;
        if (run.power && run.power !== wantPower) continue;
        if (!run.power && wantPower) continue;
        const recipe = data.patterns.find((p) => p.id === run.pattern);
        const pattern = env.pp_bhe_compile(recipe, run.band, run.speed_mult);
        const arena = env.pp_bhe_arena_new(pattern, run.seed, run.power || 0);
        const states = [];
        const hashBuffer = env.buffer_create(8192, "grow", 1);
        const snap = () => ({
            tick: arena.tick, x: arena.x, y: arena.y, rx: arena.rx, ry: arena.ry,
            hash: env.pp_bhe_arena_hash(arena, hashBuffer),
            hazard_rows: arena.hazards.map((hz) => [hz.x, hz.y, hz.rx, hz.ry, hz.vx, hz.vy, hz.ux, hz.uy, hz.dx, hz.dy,
                hz.turn, hz.curve, hz.spd, hz.accel, hz.wobble, hz.wobble_turn, hz.size / 256, hz.life, hz.age,
                hz.outside_steps, hz.warn, hz.program, hz.next_step, hz.mark, hz.inside,
                hz.fade === undefined ? null : hz.fade, hz.unseen_seen, hz.unseen_hidden]),
            elapsed: arena.elapsed, cursor: arena.cursor, warn_steps: arena.warn_steps,
            mode: arena.mode, facing: arena.facing, line: arena.line,
            hop_left: arena.hop_left, hop_went: arena.hop_went,
            hop_from_y: arena.hop_from_y, hop_to_y: arena.hop_to_y,
            prev_mask: arena.prev_mask, press_dir: arena.press_dir, last_dir: arena.last_dir, last_mask: arena.last_mask,
            stopped: arena.stopped, shift_idx: arena.shift_idx, glide: arena.glide,
            glide_from_x: arena.glide_from_x, glide_from_y: arena.glide_from_y,
            glide_to_x: arena.glide_to_x, glide_to_y: arena.glide_to_y,
            shift_in: env.pp_bhe_shift_in(arena),
            hazards: arena.hazards.length,
            hazard0: arena.hazards.length ? [arena.hazards[0].x, arena.hazards[0].y, arena.hazards[0].age] : null,
            trail: arena.trail.map((c) => [c.x, c.y]),
            power_kind: arena.power_kind, power_charge: arena.power_charge, power_left: arena.power_left,
            aiming: arena.aiming, chosen_line: arena.chosen_line, pow_travel: arena.pow_travel, pow_went: arena.pow_went,
            lines: arena.lines, ended: arena.ended, hits: arena.hits, hash_note: "",
        });
        states.push({ mask: -1, rate: 65536, ...snap(), label: "init" });
        for (const [mask, steps, rate = 65536] of run.inputs) {
            for (let i = 0; i < steps; i += 1) {
                env.pp_bhe_arena_step(arena, mask, rate);
                states.push({ mask, rate, ...snap() });
            }
        }
        out.push({
            pattern: run.pattern, seed: run.seed, band: run.band, power: run.power || null,
            pattern_mode: pattern.mode, pattern_lines: pattern.lines,
            pattern_echo: pattern.echo === undefined ? null : pattern.echo,
            pattern_echo_specs: pattern.echo_specs === undefined ? null : pattern.echo_specs,
            pattern_shifts: pattern.shifts, states,
        });
    }
    console.log(JSON.stringify({ runs: out }));
}

// The game's arena, stepped as pp_battle_step_dodge does. One known limit: GameMaker treats numbers closer than 0.00001
// as equal and Node does not.
function shipped() {
    const rad = Math.PI / 180;
    const game = path.resolve(process.argv[4]);
    Object.assign(env, {
        lengthdir_x: (len, dir) => len * Math.cos(dir * rad), lengthdir_y: (len, dir) => -len * Math.sin(dir * rad),
        point_direction: (x1, y1, x2, y2) => (Math.atan2(-(y2 - y1), x2 - x1) / rad + 360) % 360,
        point_distance: (x1, y1, x2, y2) => Math.hypot(x2 - x1, y2 - y1),
        clamp: (v, lo, hi) => Math.min(Math.max(v, lo), hi), sin: (d) => Math.sin(d * rad),
    });
    translate(path.join(game, "pp_config", "pp_config.gml"));           // only for its macros
    for (const name of ["pp_rng", "pp_dodge_recipe", "pp_dodge_arena"]) load(path.join(game, name, `${name}.gml`));
    const data = JSON.parse(fs.readFileSync(process.argv[2], "utf8"));
    // After gamemaker/install.py runs on a checkout, the shipped arena functions carry the _float suffix
    // and pp_bhe stands in under the plain names; this reference still wants the shipped float code.
    const arenaNew = env.pp_arena_new_float || env.pp_arena_new;
    const arenaStep = env.pp_arena_step_float || env.pp_arena_step;
    for (const run of data.runs) {
        const pat = structuredClone(data.patterns.find((p) => p.id === run.pattern));
        if (pat.fx && !Array.isArray(pat.fx)) delete pat.fx;   // the check patterns stash engine fields under fx; the shipped arena expects fx rows or nothing
        const arena = arenaNew(pat, run.seed, 1,
            { band: run.band, speed_mult: run.speed_mult, fx_power: 1 });
        const out = [];
        for (const [mask, steps, rate = 65536] of run.inputs) {
            let vx = ((mask & 2) ? 1 : 0) - ((mask & 1) ? 1 : 0);
            let vy = ((mask & 8) ? 1 : 0) - ((mask & 4) ? 1 : 0);
            const len = Math.hypot(vx, vy);
            if (len > 1) { vx /= len; vy /= len; }
            vx *= rate / 65536;
            vy *= rate / 65536;
            for (let i = 0; i < steps; i += 1) {
                const step = arenaStep(arena, vx, vy);
                out.push([step.hit ? 1 : 0, step.ended ? 1 : 0, arena.marker.x, arena.marker.y,
                    arena.hazards.map((h) => [h.x, h.y, h.age, h.outside_steps, ...Object.values(env.pp_arena_hazard_pos(h))])]);
            }
        }
        console.log(JSON.stringify(out));
    }
}
