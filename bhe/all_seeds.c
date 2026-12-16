/* Checks a book of dodging plans against every seed of a pattern with random spawns.

   For each seed it repeats the engine's own whole-number steps (rng, spawn, jitter, motion, hit test) for every hazard
   and looks for a plan no hazard comes within `spare` of. Only hazards that fly straight are modelled: no curve, no
   wobble, no aim. all_seeds.py refuses anything else, and tests/test_proofs.py holds this file to the Python engine.

   A plan that would stand inside the 24 px exclusion when something spawns counts as failed, because the push that
   follows is not modelled. That can only make this stricter.

   stdin:  events plans ticks spare
           per event: tick kind(0 point 1 top 2 bottom 3 left 4 right) ox oy angle jitter speed accel half life
           per plan: ticks pairs of the player's centre
   args:   first last     seeds, inclusive of first, exclusive of last
           list           the seeds follow on stdin: how many, then each

   To go through four billion seeds quickly, what a spawn can roll is first cut into cells. The first 64 plans are tried
   once per hazard and cell, at the cell's middle, with the margin widened by the most any other roll in that cell can
   move the hazard. A plan that passes is safe for the whole cell. So most seeds need only a look-up per hazard, and a
   seed the look-up cannot settle is played out exactly.
   stdout: "fail SEED" for up to 200 seeds no plan survives (all of them for a list), then "done SEEDS FAILURES" */

#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

typedef long long i64;      /* not long, which is 32 bits on Windows */
typedef int32_t i32;
enum { PX = 256, DEG = 65536, X1 = 12288, Y1 = 17920, X2 = 53248, Y2 = 43520, EXCLUSION = 6144, MAX_EVENTS = 64 };
static const i64 ONE = 1 << 24, PI_TRIG = 52707179, MOD = 4294967296LL;

typedef struct { i64 tick, kind, ox, oy, angle, jitter, speed, accel, half, life; } Event;
typedef struct { i64 x, y, vx, vy, dx, dy; int rolled; } Shot;
static Event ev[MAX_EVENTS];
static i32 *px, *py;
static i64 events, plans, ticks, spare;

static inline i64 round_div(i64 n, i64 d) { return n < 0 ? -((-2 * n + d) / (2 * d)) : (2 * n + d) / (2 * d); }
static inline i64 floor_div(i64 n, i64 d) { i64 q = n / d; return q - (n % d < 0); }

static void taylor(i64 a, i64 *c, i64 *s) {
    i64 x = round_div(a * PI_TRIG, 180 * (i64)DEG), xx = round_div(x * x, ONE), tc = ONE, ts = x;
    *c = ONE;
    *s = x;
    for (i64 k = 2; k <= 8; k += 2) {
        tc = -round_div(tc * xx, ONE * k * (k - 1));
        ts = -round_div(ts * xx, ONE * k * (k + 1));
        *c += tc;
        *s += ts;
    }
}

static void cos_sin(i64 a, i64 *c, i64 *s) {
    i64 turn = 360 * (i64)DEG, right = 90 * (i64)DEG, tc, ts;
    a -= floor_div(a, turn) * turn;
    i64 quarter = a / right;
    a -= quarter * right;
    if (a <= right / 2) taylor(a, &tc, &ts); else taylor(right - a, &ts, &tc);
    *c = quarter == 0 ? tc : quarter == 1 ? -ts : quarter == 2 ? -tc : ts;
    *s = quarter == 0 ? ts : quarter == 1 ? tc : quarter == 2 ? -ts : -tc;
}

static inline i64 draw(uint32_t *rng, i64 lo, i64 hi) {
    *rng = *rng * 1664525u + 1013904223u;
    i64 width = hi - lo, high = *rng / 65536, low = *rng % 65536;
    return lo + (width * high + width * low / 65536) / 65536;
}

static void roll(const Event *e, uint32_t *rng, Shot *s) {
    i64 size = 2 * e->half, off = 0;
    s->x = e->ox;
    s->y = e->oy;
    if (e->kind == 1) { s->x = draw(rng, X1, X2); s->y = Y1 - size; }
    if (e->kind == 2) { s->x = draw(rng, X1, X2); s->y = Y2 + size; }
    if (e->kind == 3) { s->x = X1 - size; s->y = draw(rng, Y1, Y2); }
    if (e->kind == 4) { s->x = X2 + size; s->y = draw(rng, Y1, Y2); }
    if (e->jitter > 0) off = -draw(rng, -e->jitter, e->jitter);
    s->vx = off;                                /* kept until the direction is needed; most plans fail or pass early */
    s->rolled = 0;
}

static void aim(const Event *e, Shot *s) {
    if (s->rolled) return;
    cos_sin(e->angle + s->vx, &s->dx, &s->dy);
    s->vx = round_div(e->speed * s->dx, 1 << 30);
    s->vy = round_div(e->speed * s->dy, 1 << 30);
    s->rolled = 1;
}

/* 1 when the hazard stays clear of this plan for its whole life. The game also removes a hazard that has left the box.
   Leaving that out cannot hide a hit: it only keeps hazards longer. */
static int clear(const Event *e, const Shot *s, const i32 *qx, const i32 *qy, i64 more) {
    i64 reach = e->half - 512 + 512 + spare + more, n = e->life - 1, keep = EXCLUSION + 2 * more;
    i64 dx = s->x + e->half - qx[e->tick], dy = s->y + e->half - qy[e->tick];
    if (dx * dx + dy * dy < keep * keep) return 0;
    if (n > ticks - e->tick) n = ticks - e->tick;
    if (e->accel == 0) {
        i32 bx = (i32)(s->x + e->half), by = (i32)(s->y + e->half), vx = (i32)s->vx, vy = (i32)s->vy, r = (i32)reach, hit = 0;
        const i32 *restrict ax = qx + e->tick, *restrict ay = qy + e->tick;
        for (i32 t = 0; t < (i32)n; t++) {
            i32 gx = bx + ((128 + vx * (t + 1)) >> 8) - ax[t], gy = by + ((128 + vy * (t + 1)) >> 8) - ay[t];
            hit |= (gx < r) & (-gx < r) & (gy < r) & (-gy < r);
        }
        return !hit;
    }
    i64 x = s->x, y = s->y, rx = 128, ry = 128, speed = e->speed;
    for (i64 t = 0; t < n; t++) {
        speed += e->accel;
        if (speed < 0) speed = 0;
        rx += round_div(speed * s->dx, 1 << 30);
        ry += round_div(speed * s->dy, 1 << 30);
        i64 wx = rx >> 8, wy = ry >> 8;
        x += wx;
        y += wy;
        rx -= wx * 256;
        ry -= wy * 256;
        i64 gx = x + e->half - qx[e->tick + t], gy = y + e->half - qy[e->tick + t];
        if (gx < reach && -gx < reach && gy < reach && -gy < reach) return 0;
    }
    return 1;
}

enum { ROLLS = 160, TURNS = 96 };
static uint64_t table[MAX_EVENTS][ROLLS][TURNS];
static i64 low[MAX_EVENTS], wide[MAX_EVENTS];   /* where the random coordinate starts, and how far it runs */

static void fill_table(void) {
    for (i64 i = 0; i < events; i++) {
        const Event *e = &ev[i];
        int across = e->kind == 1 || e->kind == 2, down = e->kind == 3 || e->kind == 4;
        low[i] = across ? X1 : down ? Y1 : 0;
        wide[i] = across ? X2 - X1 : down ? Y2 - Y1 : 0;
        i64 travel = 0, speed = e->speed;       /* position units, all the way to the end of its life */
        for (i64 t = 0; t < e->life; t++) {
            speed += e->accel;
            if (speed < 0) speed = 0;
            travel += (speed >> 14) + 1;
        }
        for (int r = 0; r < (wide[i] ? ROLLS : 1); r++) {
            for (int t = 0; t < (e->jitter ? TURNS : 1); t++) {
                Shot s = { e->ox, e->oy, 0, 0, 0, 0, 0 };
                i64 size = 2 * e->half, at = low[i] + wide[i] * (2 * r + 1) / (2 * ROLLS), turn = 2 * e->jitter;
                if (across) { s.x = at; s.y = e->kind == 1 ? Y1 - size : Y2 + size; }
                if (down) { s.x = e->kind == 3 ? X1 - size : X2 + size; s.y = at; }
                s.vx = turn ? e->jitter - turn * (2 * t + 1) / (2 * TURNS) : 0;
                aim(e, &s);
                /* Half a cell along the edge, plus half a cell of angle times the whole flight (there are 3754936 of
                   these angle units in a radian), plus 8 units for every rounding on the way. */
                i64 more = wide[i] / (2 * ROLLS) + 1 + (turn / (2 * TURNS) + 1) * travel / 3754936 + 1 + 8;
                uint64_t mask = 0;
                for (i64 p = 0; p < plans && p < 64; p++)
                    if (clear(e, &s, px + p * (ticks + 1), py + p * (ticks + 1), more)) mask |= 1ULL << p;
                table[i][r][t] = mask;
            }
        }
    }
}

int main(int argc, char **argv) {
    int listed = argc == 2;
    if (argc < 2 || argc > 3 || scanf("%lld %lld %lld %lld", &events, &plans, &ticks, &spare) != 4 || events > MAX_EVENTS) return 2;
    for (i64 i = 0; i < events; i++) {
        Event *e = &ev[i];
        if (scanf("%lld %lld %lld %lld %lld %lld %lld %lld %lld %lld", &e->tick, &e->kind, &e->ox, &e->oy, &e->angle, &e->jitter,
                  &e->speed, &e->accel, &e->half, &e->life) != 10) return 2;
    }
    px = malloc(sizeof(i32) * plans * (ticks + 1));
    py = malloc(sizeof(i32) * plans * (ticks + 1));
    for (i64 i = 0; i < plans * (ticks + 1); i++) if (scanf("%d %d", &px[i], &py[i]) != 2) return 2;

    i64 first = 0, last = 0, failures = 0, *list = NULL;
    if (listed) {
        if (scanf("%lld", &last) != 1) return 2;
        list = malloc(sizeof(i64) * (last + 1));
        for (i64 i = 0; i < last; i++) if (scanf("%lld", &list[i]) != 1) return 2;
    } else {
        first = atoll(argv[1]);
        last = atoll(argv[2]);
    }
    int look_up = last - first >= 1 << 20;      /* for a few seeds the table costs more than it saves */
    if (look_up) fill_table();
    for (i64 at = first; at < last; at++) {
        i64 seed = listed ? list[at] : at;
        Shot shot[MAX_EVENTS];
        uint32_t rng = (uint32_t)seed;
        uint64_t mask = look_up ? ~0ULL : 0;
        for (i64 i = 0; i < events; i++) {
            roll(&ev[i], &rng, &shot[i]);
            if (!look_up) continue;
            i64 along = (ev[i].kind == 1 || ev[i].kind == 2) ? shot[i].x : shot[i].y;
            i64 r = wide[i] ? (along - low[i]) * ROLLS / wide[i] : 0;
            i64 t = ev[i].jitter ? (ev[i].jitter - shot[i].vx) * TURNS / (2 * ev[i].jitter) : 0;
            mask &= table[i][r][t];
        }
        int safe = mask != 0;
        for (i64 p = 0; p < plans && !safe; p++) {
            safe = 1;
            for (i64 i = 0; i < events && safe; i++) {
                aim(&ev[i], &shot[i]);
                safe = clear(&ev[i], &shot[i], px + p * (ticks + 1), py + p * (ticks + 1), 0);
            }
        }
        if (!safe && (failures++ < 200 || listed)) printf("fail %lld\n", seed);
    }
    printf("done %lld %lld\n", last - first, failures);
    return 0;
}
