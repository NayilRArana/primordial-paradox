// The GameMaker built-ins this game uses, on a 2D canvas. Compiled GML reaches them as `$.name`.
// Audio is silent: the upload holds no sound files. Saves live in memory and end with the page.
"use strict";

const $global = Object.create(null);
const $ = Object.create(null);
const $host = { files: {}, images: {}, env: {}, log: [], frame: 0, rooms: [], objects: {}, scripts: {}, dead: "" };

// ---- the language

const $t = (v) => typeof v === "number" ? v > 0.5 : !!v;
function $eq(a, b) {
    if (typeof a === "number" && typeof b === "number") return a === b || Math.abs(a - b) < 0.00001;
    if (typeof a === "boolean" || typeof b === "boolean") {
        return ["boolean", "number"].includes(typeof a) && ["boolean", "number"].includes(typeof b) && Number(a) === Number(b);
    }
    return a === b;
}
function $lt(a, b) {
    if (a === undefined || b === undefined) throw new Error("comparing undefined");
    return typeof a === "string" ? a < b : b - a > 0.00001;
}
function $add(a, b) {
    const ta = typeof a, tb = typeof b;
    if ((ta === "string") !== (tb === "string") || a === undefined || b === undefined) {
        throw new Error(`cannot add ${ta} and ${tb}: ${$.string(a)} + ${$.string(b)}`);
    }
    return a + b;
}
const $div = (a, b) => Math.trunc(a / b);
const $caught = (e) => (e instanceof Error ? { message: e.message, longMessage: e.stack, script: "", line: 0, stacktrace: [] } : e);

// ---- values, maths, text

Object.assign($, {
    pi: Math.PI, infinity: Infinity,
    abs: Math.abs, ceil: Math.ceil, cos: Math.cos, sin: Math.sin, floor: Math.floor, max: Math.max, min: Math.min,
    power: Math.pow, sign: Math.sign, sqrt: Math.sqrt, ln: Math.log, exp: Math.exp,
    dsin: (d) => Math.sin(d * Math.PI / 180),
    int64: (v) => Math.trunc(Number(v)), int: (v) => Math.trunc(v),
    round(v) {                                                  // halves go to the even number
        const f = Math.floor(v), d = v - f;
        return d < 0.5 ? f : d > 0.5 ? f + 1 : f % 2 === 0 ? f : f + 1;
    },
    clamp: (v, lo, hi) => Math.min(Math.max(v, lo), hi),
    lerp: (a, b, t) => a + (b - a) * t,
    lengthdir_x: (len, dir) => len * Math.cos(dir * Math.PI / 180),
    lengthdir_y: (len, dir) => -len * Math.sin(dir * Math.PI / 180),
    point_distance: (x1, y1, x2, y2) => Math.hypot(x2 - x1, y2 - y1),
    point_direction: (x1, y1, x2, y2) => (Math.atan2(y1 - y2, x2 - x1) * 180 / Math.PI + 360) % 360,
    irandom_range(lo, hi) {                                     // the same sequence every run, as GameMaker does unseeded
        $host.seed = ($host.seed * 1103515245 + 12345) % 2147483648;
        return lo + Math.floor($host.seed / 2147483648 * (hi - lo + 1));
    },
    irandom: (n) => $.irandom_range(0, n),

    is_array: Array.isArray, is_bool: (v) => typeof v === "boolean", is_nan: (v) => Number.isNaN(v),
    is_real: (v) => typeof v === "number", is_numeric: (v) => typeof v === "number" || typeof v === "boolean",
    is_string: (v) => typeof v === "string", is_undefined: (v) => v === undefined,
    is_struct: (v) => typeof v === "object" && v !== null && !Array.isArray(v),

    array_length: (a) => (Array.isArray(a) ? a.length : 0),
    array_push: (a, ...v) => { a.push(...v); },
    array_create: (n, v = 0) => new Array(n).fill(v),
    array_delete: (a, at, n) => { a.splice(at, n); },
    array_insert: (a, at, ...v) => { a.splice(at, 0, ...v); },
    array_concat: (...a) => [].concat(...a),
    array_contains: (a, v) => a.some((x) => $eq(x, v)),
    array_sort: (a, asc = true) => {
        const d = asc === false || asc === 0 ? -1 : 1;
        a.sort((x, y) => (typeof x === "number" && typeof y === "number" ? (x - y) * d
            : (String(x) < String(y) ? -1 : String(x) > String(y) ? 1 : 0) * d));
        return a;
    },

    variable_clone: structuredClone,
    variable_global_exists: (n) => n in $global,
    variable_struct_exists: (s, n) => s !== null && typeof s === "object" && Object.hasOwn(s, n),
    variable_struct_get: (s, n) => s[n],
    variable_struct_set: (s, n, v) => { s[n] = v; },
    variable_struct_get_names: (s) => Object.keys(s),
    variable_struct_remove: (s, n) => { delete s[n]; },

    string(v) {
        if (typeof v === "string") return v;
        if (typeof v === "number") return Number.isInteger(v) || !Number.isFinite(v) ? String(v) : v.toFixed(2);
        if (v === undefined || typeof v === "boolean") return String(v);
        return JSON.stringify(v);
    },
    real(v) {
        const n = typeof v === "string" ? (v.trim() === "" ? NaN : Number(v)) : Number(v);
        if (Number.isNaN(n)) throw new Error(`unable to convert ${JSON.stringify(v)} to number`);
        return n;
    },
    chr: String.fromCodePoint, ord: (s) => s.codePointAt(0),
    string_length: (s) => s.length, string_byte_length: (s) => new TextEncoder().encode(s).length,
    string_lower: (s) => s.toLowerCase(), string_upper: (s) => s.toUpperCase(), string_trim: (s) => s.trim(),
    string_digits: (s) => s.replace(/\D/g, ""),
    string_char_at: (s, i) => s.charAt(Math.max(1, i) - 1),
    string_copy: (s, i, n) => s.substring(Math.max(1, i) - 1, Math.max(1, i) - 1 + Math.max(0, n)),
    string_delete: (s, i, n) => s.slice(0, i - 1) + s.slice(i - 1 + n),
    string_pos: (sub, s) => s.indexOf(sub) + 1, string_last_pos: (sub, s) => s.lastIndexOf(sub) + 1,
    string_replace: (s, a, b) => s.replace(a, () => b), string_replace_all: (s, a, b) => s.replaceAll(a, () => b),
    string_split: (s, by, skip_empty = false) => s.split(by).filter((p) => !skip_empty || p !== ""),
    json_parse: (s) => JSON.parse(s), json_stringify: (v, pretty) => JSON.stringify(v, null, pretty ? 2 : 0),
    string_format(v, total, dec) {
        let out = Number(v).toFixed(Math.max(0, dec));
        if (total > out.length) out = out.padStart(total, " ");
        return out;
    },

    date_current_datetime: () => 46371, date_datetime_string: () => "15-Dec-26 00:00:00",
});
$host.seed = 1;

// ---- files: the bundle is read only, whatever the game writes stays in memory

const $names = (n) => n.replace(/^\/+/, "").replace(/\/+/g, "/");
const $saved = new Map();
const $buffers = new Map(), $texts = new Map();
let $next = 1;
const $enc = new TextEncoder(), $dec = new TextDecoder();
const $read = (n) => {
    const saved = $saved.get($names(n));                        // text, or bytes when a buffer was saved
    return saved instanceof Uint8Array ? $dec.decode(saved) : saved ?? $host.files[$names(n)];
};
const $bytes = (n) => {
    const saved = $saved.get($names(n)) ?? $host.files[$names(n)];
    return typeof saved === "string" ? $enc.encode(saved) : saved;
};
const $later = [];                                              // async answers, handed over at the next frame
const $types = { u8: 1, u16: 2, s16: 2, u32: 4, s32: 4 };
const $grown = (b, need) => {
    if (need <= b.bytes.length) return;
    if (b.kind === "fixed") throw new Error("write past the end of a fixed buffer");
    const bytes = new Uint8Array(Math.max(need, b.bytes.length * 2));
    bytes.set(b.bytes);
    b.bytes = bytes;
};
function $open(mode, name) {
    const id = $next++;
    $texts.set(id, { name: $names(name), mode, text: mode === "write" ? "" : $read(name) ?? "", at: 0 });
    return id;
}
function $line(id) {
    const f = $texts.get(id), end = f.text.indexOf("\n", f.at);
    return end < 0 ? [f.text.slice(f.at), f.text.length] : [f.text.slice(f.at, end), end + 1];
}
Object.assign($, {
    working_directory: "", game_save_id: "",
    file_exists: (n) => $read(n) !== undefined || $names(n) in $host.images,
    directory_exists: () => true, directory_create: () => {},
    file_text_open_read: (n) => ($read(n) === undefined ? -1 : $open("read", n)),
    file_text_open_write: (n) => $open("write", n), file_text_open_append: (n) => $open("append", n),
    file_text_eof: (id) => $texts.get(id).at >= $texts.get(id).text.length,
    file_text_readln: (id) => { const [s, at] = $line(id); $texts.get(id).at = at; return s; },
    file_text_read_string: (id) => $line(id)[0],
    file_text_write_string: (id, s) => { $texts.get(id).text += s; },
    file_text_writeln: (id) => { $texts.get(id).text += "\n"; },
    file_text_close: (id) => {
        const f = $texts.get(id);
        if (f.mode !== "read") $saved.set(f.name, f.text);
        $texts.delete(id);
    },

    buffer_fixed: "fixed", buffer_grow: "grow", buffer_seek_start: 0,
    buffer_u8: "u8", buffer_u16: "u16", buffer_s16: "s16", buffer_u32: "u32", buffer_s32: "s32",
    buffer_string: "string", buffer_text: "text",
    buffer_create: (size, kind) => { $buffers.set($next, { bytes: new Uint8Array(size), at: 0, kind }); return $next++; },
    buffer_exists: (id) => $buffers.has(id),
    buffer_delete: (id) => { if (!$buffers.delete(id)) throw new Error(`buffer ${id} does not exist`); },
    buffer_get_size: (id) => $buffers.get(id).bytes.length,
    buffer_seek: (id, _base, at) => { $buffers.get(id).at = at; },
    buffer_tell: (id) => $buffers.get(id).at,
    buffer_copy: (from, at, size, to, dest) => {
        const b = $buffers.get(to);
        $grown(b, dest + size);
        b.bytes.set($buffers.get(from).bytes.subarray(at, at + size), dest);
    },
    buffer_write: (id, type, v) => {
        const b = $buffers.get(id);
        if (type === "string" || type === "text") {
            const raw = $enc.encode(type === "string" ? v + "\0" : v);
            $grown(b, b.at + raw.length);
            b.bytes.set(raw, b.at);
            b.at += raw.length;
            return 0;
        }
        $grown(b, b.at + $types[type]);
        const view = new DataView(b.bytes.buffer);
        if (type === "u8") view.setUint8(b.at, v);
        else if (type === "u16") view.setUint16(b.at, v, true);
        else if (type === "s16") view.setInt16(b.at, v, true);
        else if (type === "u32") view.setUint32(b.at, v, true);
        else view.setInt32(b.at, v, true);
        b.at += $types[type];
        return 0;
    },
    buffer_read: (id, type) => {
        const b = $buffers.get(id);
        if (type === "u32") {
            b.at += 4;
            return new DataView(b.bytes.buffer).getUint32(b.at - 4, true);
        }
        if (type !== "string" && type !== "text") throw new Error(`buffer_read of ${type} is not modelled`);
        let end = b.bytes.indexOf(0, b.at);
        if (end < 0) end = b.bytes.length;
        const s = $dec.decode(b.bytes.subarray(b.at, end));
        b.at = type === "string" ? Math.min(end + 1, b.bytes.length) : end;
        return s;
    },
    buffer_save: (id, n) => { $saved.set($names(n), $buffers.get(id).bytes.slice()); },
    buffer_load: (n) => {
        const s = $bytes(n);
        if (s === undefined) return -1;
        $buffers.set($next, { bytes: s.slice(), at: 0, kind: "grow" });
        return $next++;
    },
    buffer_save_async: (id, n, at, size) => {
        $saved.set($names(n), $buffers.get(id).bytes.slice(at, at + size));
        $later.push(["Other_72", { id: $next, status: true, error: 0 }]);
        return $next++;
    },
    buffer_load_async: (id, n, at) => {
        const s = $bytes(n), b = $buffers.get(id);
        if (s !== undefined) {
            $grown(b, at + s.length);
            b.bytes.set(s, at);
        }
        $later.push(["Other_72", { id: $next, status: s !== undefined, error: s === undefined ? -1 : 0 }]);
        return $next++;
    },
    buffer_sha1: (id, at, size) => $sha1($buffers.get(id).bytes.subarray(at, at + size)),

    http_request: () => { $later.push(["Other_69", { id: $next, status: -1, result: "", http_status: 0 }]); return $next++; },
    async_load: undefined,
    keyboard_string: "",
    ds_map_create: () => ({}), ds_map_destroy: () => {}, ds_map_add: (m, k, v) => { m[k] = v; },
    ds_map_exists: (m, k) => k in m, ds_map_find_value: (m, k) => m[k],
    ds_queue_create: () => [], ds_queue_enqueue: (q, v) => { q.push(v); },
    ds_queue_empty: (q) => q.length === 0, ds_queue_dequeue: (q) => q.shift(),
});

// Synchronous SHA-1, because crypto.subtle only answers later.
function $sha1(data) {
    const words = new Uint32Array((((data.length + 8) >> 6) + 1) * 16), w = new Uint32Array(80);
    for (let i = 0; i < data.length; i++) words[i >> 2] |= data[i] << (24 - (i & 3) * 8);
    words[data.length >> 2] |= 0x80 << (24 - (data.length & 3) * 8);
    words[words.length - 1] = data.length * 8;
    const h = [0x67452301, 0xefcdab89, 0x98badcfe, 0x10325476, 0xc3d2e1f0];
    const rot = (v, n) => (v << n) | (v >>> (32 - n));
    for (let at = 0; at < words.length; at += 16) {
        let [a, b, c, d, e] = h;
        for (let i = 0; i < 80; i++) {
            w[i] = i < 16 ? words[at + i] : rot(w[i - 3] ^ w[i - 8] ^ w[i - 14] ^ w[i - 16], 1);
            const [f, k] = i < 20 ? [(b & c) | (~b & d), 0x5a827999] : i < 40 ? [b ^ c ^ d, 0x6ed9eba1]
                : i < 60 ? [(b & c) | (b & d) | (c & d), 0x8f1bbcdc] : [b ^ c ^ d, 0xca62c1d6];
            const next = (rot(a, 5) + f + e + k + w[i]) | 0;
            [e, d, c, b, a] = [d, c, rot(b, 30), a, next];
        }
        [a, b, c, d, e].forEach((v, i) => { h[i] = (h[i] + v) | 0; });
    }
    return h.map((v) => (v >>> 0).toString(16).padStart(8, "0")).join("");
}

// ---- drawing: 256 by 240 game pixels on a canvas three times the size

const $W = 256, $H = 240, $S = 3;
const $canvas = document.getElementById("game"), $g = $canvas.getContext("2d", { alpha: false, willReadFrequently: true });
$canvas.width = $W * $S;
$canvas.height = $H * $S;
$g.setTransform($S, 0, 0, $S, 0, 0);
$g.imageSmoothingEnabled = false;
let $colour = "rgb(255,255,255)", $colourValue = 0xffffff, $alpha = 1, $halign = 0;
const $css = (c) => `rgb(${c & 255},${(c >> 8) & 255},${(c >> 16) & 255})`;
const $sprites = [], $tints = new Map(), $tilings = new Map();

function $fill(x, y, w, h) {
    if (Number.isNaN(x + y + w + h)) throw new Error("drawing at an undefined position");
    $g.globalAlpha = $alpha;
    $g.fillStyle = $colour;
    const x0 = Math.round(x * $S), y0 = Math.round(y * $S);     // whole screen pixels, so no edge is blurred
    $g.fillRect(x0 / $S, y0 / $S, (Math.round((x + w) * $S) - x0) / $S, (Math.round((y + h) * $S) - y0) / $S);
}
function $tinted(sprite, colour) {
    const image = $sprites[sprite];
    if ((colour & 0xffffff) === 0xffffff) return image;
    const key = sprite * 16777216 + (colour & 0xffffff);
    if (!$tints.has(key)) {
        const c = document.createElement("canvas"), g = c.getContext("2d");
        c.width = image.width;
        c.height = image.height;
        g.drawImage(image, 0, 0);
        g.globalCompositeOperation = "multiply";
        g.fillStyle = $css(colour);
        g.fillRect(0, 0, c.width, c.height);
        g.globalCompositeOperation = "destination-in";          // multiply also paints where the sprite is clear
        g.drawImage(image, 0, 0);
        $tints.set(key, c);
    }
    return $tints.get(key);
}
function $part(sprite, sx, sy, w, h, x, y, xs, ys, colour, alpha) {
    const image = $tinted(sprite, colour);
    // GameMaker clips a part to its sheet.
    const x0 = Math.max(0, sx), y0 = Math.max(0, sy), x1 = Math.min(image.width, sx + w), y1 = Math.min(image.height, sy + h);
    if (x1 <= x0 || y1 <= y0) return;
    $g.globalAlpha = Math.min(1, Math.max(0, alpha));
    $g.save();
    $g.translate(Math.round((x + (x0 - sx) * xs) * $S) / $S, Math.round((y + (y0 - sy) * ys) * $S) / $S);
    $g.scale(xs, ys);
    $g.drawImage(image, x0, y0, x1 - x0, y1 - y0, 0, 0, x1 - x0, y1 - y0);
    $g.restore();
}
function $rows(top, bottom, span) {                             // one filled run per pixel row
    for (let y = Math.floor(top); y <= Math.ceil(bottom); y++) {
        const run = span(y + 0.5);
        if (run) $fill(Math.round(run[0]), y, Math.max(1, Math.round(run[1]) - Math.round(run[0])), 1);
    }
}
// Lines and outlines are one screen pixel wide in GameMaker however far the view is scaled up; see the arena frame in
// knowledge/round2-2026-12-02/r15-big-battle-14.png.
function $thin(x1, y1, x2, y2) {
    const ax = Math.round(x1 * $S), ay = Math.round(y1 * $S), bx = Math.round(x2 * $S), by = Math.round(y2 * $S);
    const px = 1 / $S;
    if (ax === bx || ay === by) {
        return $fill(Math.min(ax, bx) * px, Math.min(ay, by) * px, (Math.abs(bx - ax) + 1) * px, (Math.abs(by - ay) + 1) * px);
    }
    const n = Math.max(Math.abs(bx - ax), Math.abs(by - ay));
    for (let i = 0; i <= n; i++) $fill(Math.round(ax + (bx - ax) * i / n) * px, Math.round(ay + (by - ay) * i / n) * px, px, px);
}
Object.assign($, {
    c_white: 0xffffff, c_black: 0, c_red: 0x0000ff, c_lime: 0x00ff00, c_aqua: 0xffff00, c_navy: 0x800000,
    fa_left: 0, fa_center: 1,
    make_colour_rgb: (r, g, b) => r | (g << 8) | (b << 16),
    draw_set_colour: (c) => { $colour = $css(c); $colourValue = c; },
    draw_get_colour: () => $colourValue,
    draw_set_alpha: (a) => { $alpha = Math.min(1, Math.max(0, a)); },
    draw_get_alpha: () => $alpha,
    draw_set_halign: (h) => { $halign = h; },
    draw_rectangle(x1, y1, x2, y2, outline) {
        if (!$t(outline)) return $fill(x1, y1, x2 - x1 + 1, y2 - y1 + 1);
        $thin(x1, y1, x2, y1);
        $thin(x1, y2, x2, y2);
        $thin(x1, y1, x1, y2);
        $thin(x2, y1, x2, y2);
    },
    draw_line: $thin,
    draw_line_width(x1, y1, x2, y2, w) {
        if (y1 === y2) return $fill(Math.min(x1, x2), y1 - Math.floor(w / 2), Math.abs(x2 - x1) + 1, w);
        $thin(x1, y1, x2, y2);
    },
    draw_circle(x, y, r, outline) {
        if ($t(outline)) {
            const at = (i) => [x + r * Math.cos(i * Math.PI / 12), y + r * Math.sin(i * Math.PI / 12)];     // 24 sides, as GameMaker
            for (let i = 0; i < 24; i++) $thin(...at(i), ...at(i + 1));
            return;
        }
        $rows(y - r, y + r, (py) => { const d = r * r - (py - y) ** 2; return d > 0 && [x - Math.sqrt(d), x + Math.sqrt(d)]; });
    },
    draw_triangle(x1, y1, x2, y2, x3, y3, outline) {
        const p = [[x1, y1], [x2, y2], [x3, y3]];
        if ($t(outline)) return p.forEach(([x, y], i) => $thin(x, y, ...p[(i + 1) % 3]));
        $rows(Math.min(y1, y2, y3), Math.max(y1, y2, y3), (py) => {
            const xs = [];
            p.forEach(([ax, ay], i) => {
                const [bx, by] = p[(i + 1) % 3];
                if ((ay <= py) !== (by <= py)) xs.push(ax + (bx - ax) * (py - ay) / (by - ay));
            });
            return xs.length === 2 && [Math.min(...xs), Math.max(...xs)];
        });
    },
    draw_text(x, y, text) {
        $g.globalAlpha = $alpha;
        $g.fillStyle = $colour;
        $g.font = "8px monospace";
        $g.textAlign = ["left", "center", "right"][$halign] ?? "left";
        $.string(text).split("\n").forEach((line, i) => $g.fillText(line, x, y + 8 + i * 10));
        $g.textAlign = "left";
    },
    sprite_add(path) {
        const image = $host.images[$names(path)];
        return image ? $sprites.push(image) - 1 : -1;
    },
    sprite_get_number: (sprite) => ($sprites[sprite] ? 1 : 0),
    draw_sprite: (sprite, _sub, x, y) => {
        const image = $sprites[sprite];
        if (image) $part(sprite, 0, 0, image.width, image.height, x, y, 1, 1, 0xffffff, $alpha);
    },
    draw_sprite_part_ext: (sprite, _sub, ...rest) => $part(sprite, ...rest),
    draw_sprite_ext: (sprite, _sub, x, y, xs, ys, _rot, colour, alpha) =>
        $part(sprite, 0, 0, $sprites[sprite].width, $sprites[sprite].height, x, y, xs, ys, colour, alpha),
    draw_sprite_tiled_ext(sprite, _sub, x, y, xs, ys, colour, alpha) {
        // The dodge phase dims the whole frame this way every step, so each tiling is drawn once and kept.
        const key = [sprite, x, y, xs, ys, colour].join();
        if (!$tilings.has(key)) {
            if ($tilings.size > 64) $tilings.clear();
            const c = document.createElement("canvas"), g = c.getContext("2d"), image = $tinted(sprite, colour);
            c.width = $canvas.width;
            c.height = $canvas.height;
            g.imageSmoothingEnabled = false;
            const w = image.width * xs * $S, h = image.height * ys * $S;
            for (let ty = (y * $S % h) - h; ty < c.height; ty += h) {
                for (let tx = (x * $S % w) - w; tx < c.width; tx += w) g.drawImage(image, tx, ty, w, h);
            }
            $tilings.set(key, c);
        }
        $g.globalAlpha = Math.min(1, Math.max(0, alpha));
        $g.drawImage($tilings.get(key), 0, 0, $W, $H);
    },
    screen_save: (name) => { $host.shots = [...($host.shots ?? []), name]; },
});

// ---- window, view, input, sound: enough for the game to see a normal 3x desktop window

const $keys = { held: new Set(), pressed: new Set() };
const $view = { xport: 0, yport: 0, wport: $W * $S, hport: $H * $S };
Object.assign($, {
    application_surface: 0, surface_exists: () => true, surface_resize: () => {},
    view_enabled: false, view_visible: [false], view_camera: [0], camera_set_view_size: () => {},
    view_get_wport: () => $view.wport, view_get_hport: () => $view.hport,
    view_set_wport: (_v, n) => { $view.wport = n; }, view_set_hport: (_v, n) => { $view.hport = n; },
    view_set_xport: () => {}, view_set_yport: () => {},
    window_get_width: () => $W * $S, window_get_height: () => $H * $S, window_set_size: () => {}, window_set_position: () => {},
    window_has_focus: () => true, display_get_width: () => 1920, display_get_height: () => 1080, display_set_gui_size: () => {},
    gpu_set_tex_filter: () => {}, gpu_set_tex_repeat: () => {},

    os_type: 0, os_android: 4, os_operagx: 31, os_browser: -1,
    environment_get_variable: (n) => $host.env[n] ?? "",
    get current_time() { return $host.frame * 1000 / 60; },
    show_debug_message: (m) => { $host.log.push($.string(m)); if ($host.log.length > 5000) $host.log.shift(); },
    show_message: (m) => { $host.dead = m; },
    exception_unhandled_handler: (f) => { $host.handler = f; },
    game_end: () => { $host.dead ||= "The game closed itself."; },

    vk_anykey: 1,
    keyboard_check: (k) => (k === 1 ? $keys.held.size > 0 : $keys.held.has(k)),
    keyboard_check_pressed: (k) => (k === 1 ? $keys.pressed.size > 0 : $keys.pressed.has(k)),
    vk_left: 37, vk_up: 38, vk_right: 39, vk_down: 40, vk_enter: 13, vk_escape: 27, vk_space: 32, vk_shift: 16,
    vk_backspace: 8, vk_tab: 9, vk_f1: 112, vk_f2: 113, vk_f3: 114, vk_f5: 116, vk_f6: 117,
    gamepad_is_connected: () => false, gamepad_axis_value: () => 0, gamepad_button_check: () => false,
    gamepad_button_check_pressed: () => false,
    gp_axislh: 0, gp_axislv: 1, gp_face1: 2, gp_face2: 3, gp_face4: 4, gp_padd: 5, gp_padl: 6, gp_padr: 7, gp_padu: 8,
    gp_shoulderl: 9, gp_shoulderr: 10, gp_start: 11,
    mb_any: -1, device_mouse_check_button: () => false, device_mouse_check_button_released: () => false,
    device_mouse_x: () => 0, device_mouse_y: () => 0,

    audio_mono: 0, audio_stereo: 1, audio_channel_num: () => {}, audio_create_buffer_sound: () => -1,
    audio_create_stream: () => -1, audio_destroy_stream: () => {}, audio_get_master_gain: () => 1, audio_get_recorder_count: () => 0,
    audio_is_paused: () => false, audio_is_playing: () => false, audio_master_gain: () => {}, audio_pause_all: () => {},
    audio_pause_sound: () => {}, audio_play_sound: () => -1, audio_resume_all: () => {}, audio_resume_sound: () => {},
    audio_sound_gain: () => {}, audio_sound_get_gain: () => 0, audio_start_recording: () => -1, audio_stop_recording: () => {},
    audio_stop_sound: () => {},
});

// ---- rooms, objects and the frame

$.room = 0;
let $instances = [], $goto = -1, $current = null;
const $with = (i, fn) => {
    const prev = $current;
    $current = i;
    try { return fn(); } finally { $current = prev; }
};
Object.assign($, {
    room_goto: (r) => { $goto = r; },
    room_get_name: (r) => $host.rooms[r].name,
    asset_get_index(name) {
        const r = $host.rooms.findIndex((x) => x.name === name);
        return r >= 0 ? r : $host.scripts[name] ?? -1;
    },
    script_exists: (f) => typeof f === "function",
    script_execute: (f, ...args) => f(...args),
    instance_exists: (object) => $instances.some((i) => i.object === object),
    instance_destroy: (target) => {
        if (target === undefined) {
            if ($current) $instances = $instances.filter((i) => i !== $current);
        } else if (typeof target === "object" && target !== null) {
            $instances = $instances.filter((i) => i !== target);
        } else {
            $instances = $instances.filter((i) => i.object !== target);
        }
    },
    instance_create_depth: (_x, _y, depth, object) => {
        const i = { object, depth };
        $instances.push(i);
        $with(i, () => $host.objects[object]?.Create_0?.(i));
        return i;
    },
});
const $event = (name) => {
    for (const i of [...$instances]) {
        if (!$instances.includes(i)) continue;
        $with(i, () => $host.objects[i.object][name]?.(i));
    }
};
function $enter(r) {
    $.room = r;
    $instances = $instances.filter((i) => $host.objects[i.object].persistent);
    for (const object of $host.rooms[r].instances) {
        const i = { object };
        $instances.push(i);
        $with(i, () => $host.objects[object].Create_0?.(i));
    }
}
/// One GameMaker frame: async answers, Begin Step, Step, room change, Draw, Draw GUI.
function $frame(draw = true) {
    if ($host.dead) return;
    try {
        $host.frame += 1;
        for (const [event, map] of $later.splice(0)) {
            $.async_load = map;
            $event(event);
            $.async_load = undefined;
        }
        $event("Step_1");
        $event("Step_0");
        $keys.pressed.clear();
        while ($goto >= 0) {
            const r = $goto;
            $goto = -1;
            $enter(r);
        }
        if (!draw) return;
        $alpha = 1;
        $colour = "rgb(0,0,0)";
        $fill(0, 0, $W, $H);
        $event("Draw_0");
        $event("Draw_64");
    } catch (e) {
        $host.error = e;
        try { $host.handler?.($caught(e)); } catch (_) { /* the first error is the one to show */ }
        $host.dead = `${e.message}\n\n${e.stack}`;
    }
}
