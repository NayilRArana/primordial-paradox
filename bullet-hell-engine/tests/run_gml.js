// Runs the .gml files of gamemaker/ as they are, in Node, whose numbers are the same 64-bit doubles as GML's reals.
// Only GML's own spelling is translated: #macro, mod, div, exit. Only the built-ins below exist, with GameMaker's behaviour,
// so a name GameMaker does not have, or one nobody checked, stops the run.
//
//   node run_gml.js vectors.json           check every recorded run, print one JSON line of results
//   node run_gml.js vectors.json object    drive obj_bhe_check through its events instead, with scripted keys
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
    array_length: (a) => { if (!Array.isArray(a)) throw new Error("array_length of a non-array"); return a.length; },
    array_push: (a, v) => { a.push(v); },
    is_struct: (v) => typeof v === "object" && v !== null && !Array.isArray(v),
    is_undefined: (v) => v === undefined,
    variable_struct_exists: (s, name) => Object.hasOwn(s, name),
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
};
const context = vm.createContext(env);
const load = (file) => vm.runInContext(translate(file), context, { filename: file });
if (process.argv[3] !== "shipped") {
    load("scripts/pp_bhe/pp_bhe.gml");
    load("scripts/pp_bhe_check/pp_bhe_check.gml");
}
const names = Object.keys(env).length;

if (process.argv[3] === "shipped") {
    shipped();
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
        const arena = arenaNew(structuredClone(data.patterns.find((p) => p.id === run.pattern)), run.seed, 1,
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
