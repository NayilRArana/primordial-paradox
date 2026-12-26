// fights/bots.js: the player for whole fights (REBUILD 1.12, plus the faint entry).
// Loaded beside the game bundle in one script scope. It only reads what look()
// hands it: the drawn state (hazards as published, the marker, the phase, the
// menu cursor). It never reads the engine internals, the pattern events or
// arena.tells, and it never heals: ITEM is backed out of, always.
// Limits per skill (beginner, average, expert): decisions use the drawn state
// as it was 21, 15 or 12 ticks ago, carried forward in straight lines, replanned
// every 18, 12 or 9 ticks, over the 3, 4 or 6 nearest things, with a worse
// choice chance of 0.25, 0.1 or 0.03, looking 14, 26 or 42 ticks ahead.
// Speed is judged from two sightings 6 ticks apart. Of a bullet that fades it
// sees whether it is drawn faint now (its sheet ends in _faint); how long each
// side lasts it learns by seeing one through, and until then takes it to stay
// as it is. The boathook is drawn the same way and is read the same way.
// Audit, honest version: the shield is turned by the same delayed planning as
// movement, and staying put counts as keeping the facing the delayed sighting
// published. A power is spent by one rule only, when the chosen path is still
// about to be hit (in guard also a parry at a shot 1 to 9 ticks away, half the
// time), so power worth still cannot be read off these fights. Slowed time is
// known only from a delayed sighting that shows slow active: a nominal speed
// is then halved, and a measured speed already holds the slowed movement it
// was measured from. A hazard that leaves the drawn state is carried in a
// straight line for at most 48 ticks, as an unseen hazard may be, and the
// unseen enemy feet are followed glint to glint and read as the enemy body in
// free and lines fights, not in guard. While the delayed sighting shows a
// glide, nothing is counted as a hit, and planning stops at a shift the
// delayed sighting can still see coming; the mode after that shift is only
// planned once a sighting shows it. It still does not read arena.tells.
(function (global) {
    "use strict";

    function mulberry32(seed) {
        let a = seed >>> 0;
        return function () {
            a |= 0; a = (a + 0x6D2B79F5) | 0;
            let t = Math.imul(a ^ (a >>> 15), 1 | a);
            t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
            return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
        };
    }

    const SKILLS = {
        beginner: { delay: 21, replan: 18, near: 3, worse: 0.25, horizon: 14 },
        average: { delay: 15, replan: 12, near: 4, worse: 0.1, horizon: 26 },
        expert: { delay: 12, replan: 9, near: 6, worse: 0.03, horizon: 42 }
    };

    const KEYS = { left: 37, up: 38, right: 39, down: 40, confirm: 90, cancel: 88 };
    const DIR_KEYS = [[KEYS.left], [KEYS.right], [KEYS.up], [KEYS.down]];
    const PHASE = { intro: 0, menu: 1, resolve: 2, message: 3, telegraph: 4, dodge: 5, result: 6, ended: 7 };
    const CMD = { fight: 0, power: 1, talk: 2, spare: 3, item: 4, equip: 5 };

    function baseSprite(sprite) {
        return String(sprite || "").replace(/_faint$/, "");
    }

    function kindName(v) {
        if (typeof v === "number") return ["", "flash", "tide", "helm", "slow"][v] || "";
        return String(v || "");
    }

    function firstField(obj, names) {
        if (!obj || typeof obj !== "object") return undefined;
        for (const n of names) if (obj[n] !== undefined) return obj[n];
        return undefined;
    }

    function feetPoint(v) {
        if (!v) return null;
        if (Array.isArray(v) && v.length >= 2 && typeof v[0] === "number" && typeof v[1] === "number") return { x: v[0], y: v[1] };
        if (typeof v === "object" && typeof v.x === "number" && typeof v.y === "number") return { x: v.x, y: v.y };
        return null;
    }

    // The power as look() publishes it, or as the wire fields name it on the arena. Absent fields stay absent.
    function powerState(look, a) {
        const p = a && a.power && typeof a.power === "object" ? a.power : null;
        let kindRaw = p && p.kind !== undefined ? p.kind : firstField(a, ["pp_bhe_power_kind", "bhe_power_kind", "power_kind"]);
        if (kindRaw === undefined) kindRaw = firstField(look, ["pp_bhe_power_kind", "bhe_power_kind"]);
        const kind = kindName(kindRaw);
        let charge = p && p.charge !== undefined ? p.charge : firstField(a, ["pp_bhe_power_charge", "bhe_power_charge", "power_charge"]);
        if (charge === undefined) charge = firstField(look, ["pp_bhe_power_charge"]);
        charge = typeof charge === "number" && isFinite(charge) ? charge : null;
        let activeRaw = p ? firstField(p, ["active_ticks", "ticks_left", "left", "active"]) :
            firstField(a, ["pp_bhe_power_active", "bhe_power_active", "power_active"]);
        if (activeRaw === undefined) activeRaw = firstField(look, ["pp_bhe_power_active"]);
        const activeTicks = typeof activeRaw === "number" && isFinite(activeRaw) ? activeRaw : (activeRaw ? 1 : 0);
        const active = typeof activeRaw === "number" ? activeRaw > 0 : !!activeRaw;
        const aimX = p ? firstField(p, ["aim_x", "aimX"]) : firstField(a, ["pp_bhe_power_aim_x", "power_aim_x"]);
        const aimY = p ? firstField(p, ["aim_y", "aimY"]) : firstField(a, ["pp_bhe_power_aim_y", "power_aim_y"]);
        const aim = typeof aimX === "number" && typeof aimY === "number" ? { x: aimX, y: aimY } :
            (p && p.aim && typeof p.aim.x === "number" && typeof p.aim.y === "number" ? { x: p.aim.x, y: p.aim.y } : null);
        const full = charge !== null ? charge >= 180 : (p ? !!p.full : null);
        return { kind, charge, active, activeTicks, aim, full };
    }

    function compact(look) {
        const a = look.arena || null;
        const power = powerState(look, a);
        const glideRaw = firstField(a, ["glide", "glide_left", "glide_steps", "glide_ticks"]);
        const shiftRaw = firstField(a, ["shift_in", "next_shift_in", "shift_steps", "shift_ticks"]);
        let feetRaw = firstField(a, ["unseen_feet", "pp_bhe_unseen_feet", "unseenFeet", "bhe_unseen_feet"]);
        if (feetRaw === undefined) feetRaw = firstField(look, ["pp_bhe_unseen_feet", "unseen_feet"]);
        return {
            tick: look.tick || 0,
            phase: look.phase,
            marker: a && a.marker ? { x: a.marker.x, y: a.marker.y } : null,
            geometry: a && a.geometry ? { x1: a.geometry.x1, y1: a.geometry.y1, x2: a.geometry.x2, y2: a.geometry.y2 } : null,
            mode: a ? a.mode : null,
            facing: a ? a.facing : null,
            line: a ? a.line : null,
            lines: a && a.lines ? a.lines.slice() : null,
            glide: typeof glideRaw === "number" && isFinite(glideRaw) ? glideRaw : 0,
            shiftIn: typeof shiftRaw === "number" && isFinite(shiftRaw) ? shiftRaw : 0,
            unseenFeet: feetPoint(feetRaw),
            warn: a ? (a.warn_steps || 0) : 0,
            power,
            slowed: power.kind === "slow" && power.active,
            powerFull: power.full,
            powerKind: power.kind || null,
            hazards: a ? (a.hazards || []).map((h) => ({
                cx: h.x + (h.size || 8) / 2, cy: h.y + (h.size || 8) / 2,
                size: h.size || 8, sprite: h.sprite || "",
                faint: h.faint === true || String(h.sprite || "").endsWith("_faint"),
                dir: typeof h.dir === "number" ? h.dir : null,
                speed: typeof h.speed === "number" ? h.speed : 0,
                tid: -1
            })) : []
        };
    }

    function makeBot(opts) {
        const skillName = SKILLS[opts && opts.skill] ? opts.skill : "average";
        const S = SKILLS[skillName];
        const policy = opts && opts.policy === "spare" ? "spare" : "kill";
        const powerName = (opts && opts.power) || "";
        const rng = (opts && opts.rng) || mulberry32(1);

        let now = 0;
        const history = [];          // compact drawn snapshots, one per tick
        const applied = [];          // keycodes held on each tick (own inputs, known exactly)
        const tracks = new Map();    // tid -> {x, y, faint, since, base}
        const learned = {};          // base sprite -> {solid: ticks, faint: ticks}
        let nextTid = 1;
        let chosen = [];             // currently held dodge keys
        let chosenDx = 0, chosenDy = 0;
        let nextPlan = 0;
        let cool = 0;                // menu and message pacing
        let talks = 0;
        let aim = 50, aimPhase = -1, aimFired = false;
        let powerSeq = null;         // {left, keys} while a flash is being held down and let go
        let powerCoolUntil = -1;
        let parryRolledFor = -1;

        function learnFrom(prev, snap) {
            const seenTids = new Set();
            for (const h of snap.hazards) {
                let best = null, bestD = 14;
                for (const p of prev ? prev.hazards : []) {
                    const d = Math.hypot(p.cx - h.cx, p.cy - h.cy);
                    if (d < bestD) { bestD = d; best = p; }
                }
                if (best && best.tid > 0 && tracks.has(best.tid)) {
                    h.tid = best.tid;
                } else {
                    // A hazard back after an unseen stretch: meet the track where its straight line says it is.
                    let ghostTid = -1, ghostD = 16;
                    for (const [tid, tr] of tracks) {
                        if (seenTids.has(tid)) continue;
                        if (baseSprite(h.sprite) !== tr.base) continue;
                        const gapTicks = snap.tick - (tr.tick !== undefined ? tr.tick : tr.since);
                        if (gapTicks < 7 || gapTicks > 64) continue;
                        const px = tr.x + (tr.vx || 0) * gapTicks, py = tr.y + (tr.vy || 0) * gapTicks;
                        const d = Math.hypot(px - h.cx, py - h.cy);
                        if (d < ghostD) { ghostD = d; ghostTid = tid; }
                    }
                    if (ghostTid > 0) {
                        h.tid = ghostTid;
                    } else {
                        h.tid = nextTid++;
                        tracks.set(h.tid, {
                            x: h.cx, y: h.cy, faint: h.faint, since: snap.tick, tick: snap.tick,
                            vx: 0, vy: 0, size: h.size, base: baseSprite(h.sprite)
                        });
                    }
                }
                seenTids.add(h.tid);
                const tr = tracks.get(h.tid);
                const lastTick = tr.tick !== undefined ? tr.tick : tr.since;
                const gapTicks = snap.tick - lastTick;
                if (tr.faint !== h.faint) {
                    if (gapTicks <= 6) {
                        const seg = snap.tick - tr.since;
                        const rec = learned[tr.base] || (learned[tr.base] = {});
                        if (h.faint) rec.solid = seg; else rec.faint = seg;
                    }
                    tr.faint = h.faint;
                    tr.since = snap.tick;
                }
                if (gapTicks > 0 && gapTicks <= 64) {
                    let vx = (h.cx - tr.x) / gapTicks, vy = (h.cy - tr.y) / gapTicks;
                    const mag = Math.hypot(vx, vy);
                    if (mag > 8) { vx *= 8 / mag; vy *= 8 / mag; }
                    tr.vx = vx; tr.vy = vy;
                }
                tr.x = h.cx; tr.y = h.cy; tr.tick = snap.tick; tr.size = h.size;
            }
            if (tracks.size > 400) {
                for (const [tid, tr] of tracks) {
                    const lastTick = tr.tick !== undefined ? tr.tick : tr.since;
                    if (snap.tick - lastTick > 128) tracks.delete(tid);
                }
            }
        }

        // Dangerous at dt ticks from the delayed sighting, under what has been
        // learned about fading. Unknown lengths mean it stays as it is now.
        function dangerousAt(h, tr, dt) {
            if (!h.faint) {
                const rec = tr ? learned[tr.base] : null;
                if (rec && rec.solid) {
                    const age = tr ? (h.snapTick - tr.since) : 0;
                    const left = rec.solid - age;
                    if (dt >= left) {
                        if (rec.faint) {
                            const into = dt - left;
                            if (into < rec.faint) return false;
                        } else return false;
                    }
                }
                return true;
            }
            const rec = tr ? learned[tr.base] : null;
            if (rec && rec.faint) {
                const age = tr ? (h.snapTick - tr.since) : 0;
                return dt >= Math.max(0, rec.faint - age);
            }
            return false;
        }

        function buildView() {
            const idx = Math.max(0, history.length - 1 - S.delay);
            const snap = history[idx];
            if (!snap || !snap.marker) return null;
            const age = Math.max(0, now - snap.tick);
            const prev6 = history[Math.max(0, idx - 6)];
            const dt6 = Math.max(1, snap.tick - (prev6 ? prev6.tick : snap.tick));
            // Own marker carried forward over the delay by the keys actually held.
            let px = snap.marker.x, py = snap.marker.y;
            const geo = snap.geometry || { x1: 48, y1: 70, x2: 208, y2: 170 };
            for (let t = idx + 1; t < now && t < applied.length; t++) {
                const ks = applied[t] || [];
                let mx = 0, my = 0;
                if (ks.includes(KEYS.left)) mx -= 1;
                if (ks.includes(KEYS.right)) mx += 1;
                if (ks.includes(KEYS.up)) my -= 1;
                if (ks.includes(KEYS.down)) my += 1;
                const len = Math.hypot(mx, my) || 1;
                px += (mx / len) * 2; py += (my / len) * 2;
                px = Math.min(Math.max(px, geo.x1), geo.x2 - 8);
                py = Math.min(Math.max(py, geo.y1), geo.y2 - 8);
            }
            const pcx = px + 4, pcy = py + 4;
            const hazards = snap.hazards.map((h) => {
                let vx = 0, vy = 0, nominal = false;
                const q = prev6 ? prev6.hazards.find((o) => o.tid === h.tid && h.tid > 0) : null;
                if (q) { vx = (h.cx - q.cx) / dt6; vy = (h.cy - q.cy) / dt6; }
                else if (h.dir !== null && h.speed > 0) {
                    // A nominal speed halves when the sighting shows slowed time; a measured speed already does.
                    const sp = snap.slowed ? h.speed / 2 : h.speed;
                    const r = h.dir * Math.PI / 180;
                    vx = sp * Math.cos(r); vy = -sp * Math.sin(r);
                    nominal = true;
                }
                return {
                    x: h.cx + vx * age, y: h.cy + vy * age, vx, vy, nominal,
                    size: h.size, faint: h.faint, tid: h.tid, snapTick: snap.tick,
                    tr: tracks.get(h.tid) || null
                };
            });
            // Hazards the delayed sighting no longer draws may be unseen, not gone. Carry their tracks in a
            // straight line, only from sightings at or before the delayed one, for at most 48 ticks from now.
            const present = new Set(snap.hazards.map((h) => h.tid));
            for (const [tid, tr] of tracks) {
                if (present.has(tid)) continue;
                const lastTick = tr.tick !== undefined ? tr.tick : tr.since;
                if (lastTick > snap.tick || snap.tick - lastTick < 1) continue;
                if (now - lastTick > 48) continue;
                const gx = tr.x + (tr.vx || 0) * (now - lastTick);
                const gy = tr.y + (tr.vy || 0) * (now - lastTick);
                if (gx < geo.x1 - 40 || gx > geo.x2 + 40 || gy < geo.y1 - 40 || gy > geo.y2 + 40) continue;
                hazards.push({
                    x: gx, y: gy, vx: tr.vx || 0, vy: tr.vy || 0, nominal: false,
                    size: tr.size || 8, faint: !!tr.faint, tid, snapTick: snap.tick, tr, ghost: true
                });
            }
            // Unseen enemy feet, glint to glint: the last earlier glint in the delayed history sets the pace.
            if (snap.unseenFeet) {
                let fvx = 0, fvy = 0;
                for (let i = idx - 1; i >= Math.max(0, idx - 40); i--) {
                    const prevFeet = history[i] && history[i].unseenFeet;
                    if (!prevFeet) continue;
                    const dtF = Math.max(1, snap.tick - history[i].tick);
                    fvx = (snap.unseenFeet.x - prevFeet.x) / dtF;
                    fvy = (snap.unseenFeet.y - prevFeet.y) / dtF;
                    const mag = Math.hypot(fvx, fvy);
                    if (mag > 6) { fvx *= 6 / mag; fvy *= 6 / mag; }
                    break;
                }
                const fx = snap.unseenFeet.x + fvx * age, fy = snap.unseenFeet.y + fvy * age;
                hazards.push({
                    x: fx, y: fy - 23, vx: fvx, vy: fvy, nominal: false,
                    size: 22, faint: false, tid: -2, snapTick: snap.tick, tr: null, feet: true, ghost: true
                });
            }
            hazards.sort((a, b) => {
                const da = Math.max(Math.abs(a.x - pcx), Math.abs(a.y - pcy));
                const db = Math.max(Math.abs(b.x - pcx), Math.abs(b.y - pcy));
                return da - db;
            });
            const shiftLeft = snap.shiftIn > age ? snap.shiftIn - age : 0;
            return {
                snap, age, px, py, pcx, pcy, geo, hazards: hazards.slice(0, S.near),
                allHazards: hazards, mode: snap.mode, facing: snap.facing,
                line: snap.line, lines: snap.lines, powerFull: snap.powerFull,
                power: snap.power, slowed: !!snap.slowed,
                glideLeft: Math.max(0, (snap.glide || 0) - age),
                shiftIn: snap.shiftIn || 0, shiftLeft, shiftPending: shiftLeft > 0,
                unseenFeet: snap.unseenFeet,
                warn: snap.warn
            };
        }

        function dirKeys(dx, dy) {
            const out = [];
            if (dx < 0) out.push(KEYS.left);
            if (dx > 0) out.push(KEYS.right);
            if (dy < 0) out.push(KEYS.up);
            if (dy > 0) out.push(KEYS.down);
            return out;
        }

        function candidates(view) {
            const mode = typeof view.mode === "number" ? view.mode
                : (view.facing !== null && view.facing !== undefined ? 1
                : (view.lines && view.line !== null && view.line !== undefined ? 2 : 0));
            if (mode === 1) {
                return { mode, list: [[0, -1], [1, 0], [0, 1], [-1, 0], [0, 0]] };
            }
            if (mode === 2 && view.lines) {
                return { mode, list: [[0, 0], [-1, 0], [1, 0], [0, -1], [0, 1], [-1, -1], [-1, 1], [1, -1], [1, 1]] };
            }
            const list = [];
            for (let dy = -1; dy <= 1; dy++) for (let dx = -1; dx <= 1; dx++) list.push([dx, dy]);
            return { mode, list };
        }

        function simulate(view, mode, dx, dy) {
            const geo = view.geo;
            let px = view.px, py = view.py;
            let minClear = 1e9, hits = 0, firstHit = 1e9;
            let lineIdx = -1, hopToY = null, hopLeft = 0, hopFromY = py;
            if (mode === 2 && view.lines) {
                let best = 1e9;
                view.lines.forEach((ly, i) => {
                    const d = Math.abs((ly) - (py + 4));
                    if (d < best) { best = d; lineIdx = i; }
                });
            }
            // Planning stops at a shift the delayed sighting still sees coming; the mode after it is replanned then.
            const horizon = view.shiftPending ? Math.max(1, Math.min(S.horizon, view.shiftLeft || 1)) : S.horizon;
            const startFacing = typeof view.facing === "number" ? view.facing : -1;
            for (let step = 1; step <= horizon; step++) {
                if (mode === 1) {
                    px = geo.x1 + (geo.x2 - geo.x1) / 2 - 4;
                    py = geo.y1 + (geo.y2 - geo.y1) / 2 - 4;
                } else if (mode === 2 && view.lines) {
                    px = Math.min(Math.max(px + dx * 2, geo.x1), geo.x2 - 8);
                    if (hopLeft > 0) {
                        hopLeft -= 1;
                        py = hopFromY + (hopToY - hopFromY) * (1 - hopLeft / 5);
                        if (hopLeft === 0) py = hopToY;
                    } else if (dy !== 0) {
                        const target = Math.min(Math.max(lineIdx + dy, 0), view.lines.length - 1);
                        if (target !== lineIdx) {
                            lineIdx = target;
                            hopFromY = py; hopToY = view.lines[target] - 4; hopLeft = 5;
                        }
                    }
                } else {
                    const len = Math.hypot(dx, dy) || 1;
                    px = Math.min(Math.max(px + (dx / len) * 2, geo.x1), geo.x2 - 8);
                    py = Math.min(Math.max(py + (dy / len) * 2, geo.y1), geo.y2 - 8);
                }
                const pcx = px + 4, pcy = py + 4;
                const dt = view.age + step;
                if (step <= (view.glideLeft || 0)) continue;   // gliding to the new mode: nothing can hit on the way
                for (const h of view.hazards) {
                    if (mode === 1 && h.feet) continue;          // unseen feet are the body, read in free and lines only
                    if (!dangerousAt(h, h.tr, dt)) continue;
                    const hx = h.x + h.vx * step, hy = h.y + h.vy * step;
                    if (mode === 1) {
                        // Guard: the shot matters when it closes on the centre and
                        // the shield is not on its side. No turn key keeps the published facing.
                        const ddx = hx - pcx, ddy = hy - pcy;
                        const side = Math.abs(ddx) > Math.abs(ddy) ? (ddx > 0 ? 1 : 3) : (ddy > 0 ? 2 : 0);
                        const dist = Math.max(Math.abs(ddx), Math.abs(ddy));
                        const reach = 15 + h.size / 2 - 2;
                        const clear = dist - reach;
                        if (clear < minClear) minClear = clear;
                        const facingIdx = dx === 0 && dy === -1 ? 0 : dx === 1 ? 1 : dy === 1 ? 2 : dx === -1 ? 3 : startFacing;
                        if (dist < reach && side !== facingIdx) { hits += 1; if (step < firstHit) firstHit = step; }
                        continue;
                    }
                    const need = (h.size / 2 - 2) + 2;
                    const clear = Math.max(Math.abs(hx - pcx), Math.abs(hy - pcy)) - need;
                    if (clear < minClear) minClear = clear;
                    if (clear < 0) { hits += 1; if (step < firstHit) firstHit = step; }
                }
            }
            const cx = (geo.x1 + geo.x2) / 2 - 4, cy = (geo.y1 + geo.y2) / 2 - 4;
            let score = Math.min(minClear, 40) * 10 - hits * 1000;
            if (mode !== 1) score -= Math.hypot(px - cx, py - cy) * 0.02;
            if (mode === 0 && dx === chosenDx && dy === chosenDy) score += 0.5;
            if (mode === 1 && dx === 0 && dy === 0) score += 0.5;   // keeping a good facing beats turning to the same side
            if (dx === 0 && dy === 0) score += 0.25;
            return { score, hits, firstHit, minClear, dx, dy };
        }

        function plan(view) {
            const { mode, list } = candidates(view);
            const ranked = list.map(([dx, dy]) => simulate(view, mode, dx, dy)).sort((a, b) => b.score - a.score);
            let pick = ranked[0];
            if (ranked.length > 1 && rng() < S.worse) pick = ranked[1];
            return { mode, pick, ranked };
        }

        function powerReady(view) {
            if (!powerName || now < powerCoolUntil) return false;
            return view.powerFull !== false;
        }

        function dodgeKeys(look) {
            const view = buildView();
            if (!view) return [];
            if (now >= nextPlan) {
                nextPlan = now + S.replan;
                const { mode, pick } = plan(view);
                chosenDx = pick.dx; chosenDy = pick.dy;
                // A power when its own path is about to be hit, in any mode: in guard the shield turn or a
                // parry, on lines the hop or the flash to a line, in free the move it could not find.
                if (mode === 1 && powerReady(view)) {
                    // Parry also when a shot is 1 to 9 ticks away, half the time.
                    let soon = null;
                    for (const h of view.hazards) {
                        if (h.feet) continue;
                        if (!dangerousAt(h, h.tr, view.age + 5)) continue;
                        const sp = Math.hypot(h.vx, h.vy);
                        if (sp <= 0) continue;
                        const ddx = view.pcx - h.x, ddy = view.pcy - h.y;
                        const along = (ddx * h.vx + ddy * h.vy) / sp;
                        const eta = along / sp;
                        if (eta >= 1 && eta <= 9) { soon = h; break; }
                    }
                    if (soon && soon.tid !== parryRolledFor) {
                        parryRolledFor = soon.tid;
                        if (rng() < 0.5) {
                            powerCoolUntil = now + 90;
                            return [KEYS.confirm];
                        }
                    }
                }
                if (powerReady(view) && pick.hits > 0 && pick.firstHit <= S.horizon && view.warn === 0) {
                    const kind = powerName;
                    const keysKind = kind === "flash" ? "flash" : kind;
                    if (keysKind === "flash") {
                        powerCoolUntil = now + 90;
                        powerSeq = { left: 3, keys: [KEYS.confirm, ...dirKeys(pick.dx, pick.dy)] };
                        return powerSeq.keys.slice();
                    }
                    powerCoolUntil = now + 90;
                    return [KEYS.confirm, ...dirKeys(pick.dx, pick.dy)];
                }
                if (mode === 1) {
                    chosen = (pick.dx === 0 && pick.dy === 0) ? [] : dirKeys(pick.dx, pick.dy);
                } else {
                    chosen = dirKeys(pick.dx, pick.dy);
                }
            }
            return chosen.slice();
        }

        function press(keys, coolTicks) {
            if (cool > 0) { cool -= 1; return []; }
            cool = coolTicks;
            return keys.slice();
        }

        function menuKeys(look) {
            if (look.phase_steps !== undefined && look.phase_steps < 6) return [];
            if (cool > 0) { cool -= 1; return []; }
            if (look.sub_stage === "item") return press([KEYS.cancel], 16);      // never heals
            if (look.sub_stage === "power" || look.sub_stage === "equip") return press([KEYS.confirm], 16);
            if (look.talk_stage === "options") {
                const n = Math.max(1, look.talk_count || 1);
                let target = talks % n;
                if (target >= n) target = 0;
                if (look.talk_live && look.talk_live[target]) target = 0;
                const cur = look.talk_cursor || 0;
                if (cur !== target) {
                    const fwd = ((target - cur) % n + n) % n;
                    return press([fwd <= n - fwd ? KEYS.down : KEYS.up], 10);
                }
                talks += 1;
                return press([KEYS.confirm], 16);
            }
            let target = CMD.fight;
            if (policy === "spare") {
                if (look.spare_enabled) target = CMD.spare;
                else if (look.talk_enabled !== false) target = CMD.talk;
            }
            const cur = look.cursor || 0;
            if (cur === target) return press([KEYS.confirm], 20);
            if ((cur % 2) !== (target % 2)) {
                return press([(target % 2) > (cur % 2) ? KEYS.right : KEYS.left], 10);
            }
            const rows = 3;
            const fwd = (((target - cur) / 2) % rows + rows) % rows;
            return press([fwd <= rows - fwd ? KEYS.down : KEYS.up], 10);
        }

        function step(look) {
            now = look.tick || 0;
            const snap = compact(look);
            learnFrom(history.length ? history[history.length - 1] : null, snap);
            history.push(snap);
            if (history.length > 240) history.splice(0, history.length - 240);

            let out = [];
            if (powerSeq) {
                out = powerSeq.keys.slice();
                powerSeq.left -= 1;
                if (powerSeq.left <= 0) powerSeq = null;   // let go: the flash fires on the release
            } else if (look.phase === PHASE.dodge && look.arena) {
                out = dodgeKeys(look);
            } else if (look.phase === PHASE.menu) {
                out = menuKeys(look);
            } else if (look.phase === PHASE.resolve) {
                if (look.cdt && look.cdt.st === "run") {
                    if (look.cdt.steps > 8) out = [KEYS.confirm];
                } else if (look.ret && look.ret.hold <= 0 && Math.abs((look.ret.pos || 0) - 50) < 4) {
                    out = [KEYS.confirm];
                } else if (typeof look.bar_pos === "number") {
                    if (aimPhase !== look.turn) { aimPhase = look.turn; aimFired = false; aim = 50 + Math.round(rng() * 4) - 2; }
                    if (!aimFired && Math.abs(look.bar_pos - aim) <= 1.5) { aimFired = true; out = [KEYS.confirm]; }
                }
            } else if (look.phase === PHASE.message) {
                out = press([KEYS.confirm], 34);
            } else if (look.phase === PHASE.result || look.phase === PHASE.ended) {
                out = press([KEYS.confirm], 28);
            } else if (cool > 0) {
                cool -= 1;
            }
            applied[now] = out.slice();
            return out;
        }

        return { step, skill: skillName, policy, power: powerName, tick: () => now };
    }

    global.__fights_bots = { mulberry32, SKILLS, KEYS, PHASE, CMD, makeBot };
})(globalThis);
