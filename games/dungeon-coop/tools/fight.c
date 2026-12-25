/* Plays whole fights by the rules of ../design.md. Built and fed by playtest.py; nothing here names a hero or an enemy.
   1. A side is a list of units, front first; whoever falls leaves the list, so those behind step forward.
   2. An ability works from some ranks, reaches some ranks, and is a list of effects (VERBS). An item is numbers and moments (EVENTS) with effects.
   3. A side that plans searches its next actions together with its team's and the other side's (alpha-beta search): that is how a team plays.
   SECTION: DATA -- units, abilities, items, the state of a fight
   SECTION: EFFECTS -- what each verb does, and the moments items answer
   SECTION: ROUND -- whose turn, what may be done, end of a round
   SECTION: PLAYERS -- search, alone, random
   SECTION: MAIN -- reads units and jobs, prints results
   SECTION: GAME -- the same fight for the page: what happened, one happening after the other */
#ifndef GAME                                                             /* GAME: built into the page (tools/make_wasm.py); else the playtest program */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#else
void *memset(void *p, int c, unsigned long n) { unsigned char *q = p; while (n--) *q++ = c; return p; }
void *memcpy(void *d, const void *s, unsigned long n) { unsigned char *a = d; const unsigned char *b = s; while (n--) *a++ = *b++; return d; }
#endif

/* SECTION: DATA */
enum { HIT, HEAL, BURN, REGEN, STRONG, NEXT, WEAK, HARD, SOFT, MARK, STUN, GUARD, TAUNT, ANSWER, ROOT, HIDE, BLOCK, LATE, SOON, SAVE, CURE, STRIP, STEAL, SHARE,
       PUSH, PULL, SHUFFLE, FORWARD, BACK, TRADE, SUMMON, EAT, RAISE, PAY, PIERCE, BASH, DOOM, INFIGHT, WARD, WATCH, WIDE, BURST, VERBS };
enum { TARGET, ME, FRIENDS, FOES, FRONT, OTHER, FRIEND_WHO };             /* whom one effect of an ability is for */
enum { ON_FOE, ON_OWN, ON_FRIEND, ON_ME, ON_FOES, ON_FRIENDS, ON_TEAM };   /* whom an ability is used on */
enum { E_START, E_ROUND, E_MOVED, E_HIT, E_HURT, E_KILL, E_HEALED, E_HELP, E_FRIENDHURT, E_FRIENDFALLS, E_STUNNED, E_MISSEDNONE, EVENTS };
enum { S_LIFE, S_ALERT, S_DAMAGE, S_ARMOUR, S_BURN, S_HEAL, STATS };
#define MAXU 96
#define ALL 1
typedef struct { signed char who, verb, a, b, c; } Eff;
typedef struct { signed char on, all, n; unsigned char from, reach; Eff e[6]; } Abil;
typedef struct { signed char stat[STATS]; signed char n[EVENTS]; Eff e[EVENTS][3]; } Item;
typedef struct { signed char life, alert, nab; Abil ab[4]; } Kind;
/* states with n and rounds left t; a count only in n */
enum { sBURN, sREGEN, sSTRONG, sWEAK, sHARD, sSOFT, sMARK, sGUARD, sTAUNT, sANSWER, sROOT, sHIDE, sLATE, sSOON, sWATCH, sWIDE, TIMED };
enum { IF_MARKED, IF_BURNING, IF_HELD, IF_STUNNED, IF_WEAK, IF_SOFT, IF_LATE };   /* on whom a hit does b in place of a: c of a hit = life healed + 16 * this */
typedef struct { signed char kind, id, life, max, acted, stun, next, block, save, free, ward, doom, doomt; signed char n[TIMED], t[TIMED]; } Unit;
typedef struct { Unit u[2][4]; signed char size[2], round, nfallen[2]; signed char fallen[2][8]; unsigned rng; } State;
static Kind K[MAXU]; static Item I[MAXU];
static int nk, items[2][3], nitems[2], banU, banA, plainU;              /* items by hero id */
static int crit, planning;                                               /* crit hits in a hundred are critical (half as much again); who plans does not know the luck */
static Abil PLAIN = { ON_FOE, 0, 1, 15, 1, {{TARGET, HIT, 1, 0, 0}} };
#define ISGOOD(s) ((s) == sREGEN || (s) == sSTRONG || (s) == sHARD || (s) == sANSWER || (s) == sHIDE || (s) == sSOON || (s) == sWATCH || (s) == sWIDE)
#define ISBAD(s) ((s) == sBURN || (s) == sWEAK || (s) == sSOFT || (s) == sMARK || (s) == sROOT || (s) == sLATE)

/* what happened, for the page to show: kind, side, who, a, b */
enum { L_HIT = 1, L_HEAL, L_STATE, L_SWAP, L_FALL, L_NEW, L_NOTHING, L_LOSE, L_ITEM, L_SAVED, L_STUNNED, L_ROUND };
#ifdef GAME
static int logged[2000], nlog;
static void note(int kind, int side, int who, int a, int b) { if (!planning && nlog < 1990) { logged[nlog++] = kind; logged[nlog++] = side; logged[nlog++] = who; logged[nlog++] = a; logged[nlog++] = b; } }
#else
#define note(kind, side, who, a, b) ((void)0)
#endif

/* SECTION: EFFECTS */
static int stat(int side, const Unit *u, int s) { int v = 0; if (side == 0 && u->id < 2) for (int i = 0; i < nitems[u->id]; i++) v += I[items[u->id][i]].stat[s]; return v; }
static int find(const State *s, int side, int id) { for (int i = 0; i < s->size[side]; i++) if (s->u[side][i].id == id) return i; return -1; }
static void apply(State *s, int side, int me, const Eff *e, int tside, int tid, int depth);
static void event(State *s, int side, int id, int ev, int other, int oside, int depth) {
    if (side || id > 1 || depth > 2) return;
    for (int i = 0; i < nitems[id]; i++) { const Item *it = &I[items[id][i]];
        for (int k = 0; k < it->n[ev]; k++) { const Eff *e = &it->e[ev][k];
            if (find(s, side, id) < 0) return;
            if (!k) note(L_ITEM, side, id, i, ev);
            if (e->who == OTHER) { if (other >= 0 && oside >= 0 && find(s, oside, other) >= 0) apply(s, side, id, e, oside, other, depth + 1); }
            else apply(s, side, id, e, side, id, depth + 1); } }
}
static void falls(State *s, int side, int r) {
    int kind = s->u[side][r].kind; note(L_FALL, side, s->u[side][r].id, 0, 0); for (int i = r; i + 1 < s->size[side]; i++) s->u[side][i] = s->u[side][i + 1];
    s->size[side]--; if (s->nfallen[side] < 8) s->fallen[side][(int)s->nfallen[side]++] = kind;
    if (!side) for (int i = 0; i < s->size[0]; i++) event(s, 0, s->u[0][i].id, E_FRIENDFALLS, -1, -1, 1);
}
static int lose(State *s, int side, int id, int n) {                     /* life lost; true when it falls */
    int r = find(s, side, id); if (r < 0) return 0; Unit *u = &s->u[side][r]; u->life -= n; note(L_LOSE, side, id, u->life < 0 ? 0 : u->life, n);
    if (u->life <= 0) { if (u->save) { u->save--; u->life = 1; note(L_SAVED, side, id, 1, 0); return 0; } falls(s, side, r); return 1; } return 0;
}
static unsigned rnd = 1; static int roll(int n) { rnd = rnd * 1103515245u + 12345u; return (rnd >> 16) % n; }
static int suffers(const Unit *t, int k) { return k == IF_STUNNED ? t->stun : t->t[k == IF_MARKED ? sMARK : k == IF_BURNING ? sBURN : k == IF_HELD ? sROOT : k == IF_WEAK ? sWEAK : k == IF_SOFT ? sSOFT : sLATE] > 0; }
static void strike(State *s, int side, int me, int tside, int tid, int n, int more, int when, int through, int depth) {   /* more: the damage on one who suffers `when` */
    int m = find(s, side, me), r = find(s, tside, tid); if (r < 0) return; Unit *t = &s->u[tside][r];
    if (t->n[sGUARD] && t->t[sGUARD]) { int g = find(s, tside, t->n[sGUARD] - 1); if (g >= 0 && g != r) { t = &s->u[tside][g]; tid = t->id; } }
    if (more && suffers(t, when)) n = more;
    if (m >= 0) { Unit *u = &s->u[side][m]; n += stat(side, u, S_DAMAGE) + (u->t[sSTRONG] ? u->n[sSTRONG] : 0) - (u->t[sWEAK] ? u->n[sWEAK] : 0) + u->next; }
    int lucky = !depth && !planning && crit && roll(100) < crit; if (lucky) n += (n + 1) / 2;
    n += (t->t[sSOFT] ? t->n[sSOFT] : 0) - (through ? 0 : (t->t[sHARD] ? t->n[sHARD] : 0) + stat(tside, t, S_ARMOUR)); if (n < 0) n = 0;
    if (n && t->ward) { t->ward--; n = 0; }
    int b = through ? 0 : t->block < n ? t->block : n; t->block -= b; n -= b; note(L_HIT, tside, tid, n ? 1 + lucky : 0, side * 16 + me);
    int answer = t->t[sANSWER] && side != tside ? t->n[sANSWER] : 0, dead = n ? lose(s, tside, tid, n) : 0;
    if (answer && m >= 0) lose(s, side, me, answer);
    if (depth > 2) return;
    event(s, side, me, dead ? E_KILL : E_HIT, tid, tside, depth);
    if (!dead && n) { event(s, tside, tid, E_HURT, me, side, depth);
        if (!tside) for (int i = 0; i < s->size[0]; i++) if (s->u[0][i].id != tid) { event(s, 0, s->u[0][i].id, E_FRIENDHURT, me, side, depth); break; } }
}
static void swap(State *s, int side, int a, int b, int depth) {
    if (a == b || a < 0 || b < 0 || a >= s->size[side] || b >= s->size[side] || s->u[side][a].t[sROOT] || s->u[side][b].t[sROOT]) return;
    Unit x = s->u[side][a]; s->u[side][a] = s->u[side][b]; s->u[side][b] = x; note(L_SWAP, side, s->u[side][a].id, s->u[side][b].id, 0);
    int i = s->u[side][a].id, j = s->u[side][b].id; event(s, side, i, E_MOVED, -1, -1, depth); event(s, side, j, E_MOVED, -1, -1, depth);
}
/* whoever moves into another place is hit by everyone of the other side who watches */
static void watched(State *s, int side, int id) { for (int i = 0; i < s->size[!side]; i++) { Unit *w = &s->u[!side][i]; if (w->t[sWATCH] && !planning) note(L_STATE, !side, w->id, WATCH, 1); if (w->t[sWATCH] && lose(s, side, id, w->n[sWATCH])) return; } }
/* pushed, pulled or stepping: one goes through the line and the others close up, in their order; the held stop it */
static void slide(State *s, int side, int r, int to, int depth) {
    int step = to < r ? -1 : 1, ids[4], n = 0; Unit *l = s->u[side]; if (l[r].t[sROOT]) return; int id = l[r].id;
    for (; r != to && !l[r + step].t[sROOT]; r += step) { Unit x = l[r]; l[r] = l[r + step]; l[r + step] = x; note(L_SWAP, side, x.id, l[r].id, 0); ids[n++] = l[r].id; }
    if (n) ids[n++] = id; for (int i = 0; i < n; i++) event(s, side, ids[i], E_MOVED, -1, -1, depth); if (n) watched(s, side, id);
}
static void state(Unit *t, int k, int n, int rounds) { if (n > t->n[k] || !t->t[k]) t->n[k] = n; if (rounds > t->t[k]) t->t[k] = rounds; }
static int clampr(const State *s, int side, int r) { return r < 0 ? 0 : r >= s->size[side] ? s->size[side] - 1 : r; }
static void one(State *s, int side, int me, const Eff *e, int ts, int tid, int depth) {
    int r = find(s, ts, tid), m = find(s, side, me); if (r < 0) return;
    Unit *t = &s->u[ts][r], *u = m >= 0 ? &s->u[side][m] : 0; int a = e->a, b = e->b;
    if (e->verb >= BURN && e->verb <= SHARE || e->verb == DOOM || e->verb >= WARD) note(L_STATE, ts, tid, e->verb == STUN && t->free ? -1 : e->verb, 0);
    switch (e->verb) {
    case HIT: strike(s, side, me, ts, tid, a, b, e->c >> 4, 0, depth); if (e->c & 15 && (m = find(s, side, me)) >= 0) { u = &s->u[side][m]; u->life = u->life + (e->c & 15) > u->max ? u->max : u->life + (e->c & 15); note(L_HEAL, side, me, u->life, 0); } break;
    case PIERCE: strike(s, side, me, ts, tid, a, 0, 0, 1, depth); break;
    case BASH: strike(s, side, me, ts, tid, a + (u ? u->block : 0), 0, 0, 0, depth); break;
    case INFIGHT: { int k = r + 1 < s->size[ts] ? r + 1 : r - 1; if (k >= 0) strike(s, ts, tid, ts, s->u[ts][k].id, a, 0, 0, 0, depth + 1); } break;
    case DOOM: t->doom += a; if (b > t->doomt) t->doomt = b; break;   case WARD: t->ward += a; break;
    case WATCH: state(t, sWATCH, a, b); break;   case WIDE: state(t, sWIDE, 1, a); break;
    case BURST: if (t->t[sBURN]) { int d = t->n[sBURN] * t->t[sBURN]; t->t[sBURN] = t->n[sBURN] = 0; lose(s, ts, tid, d); } break;   /* all the burning that is left, now */
    case HEAL: a += u ? stat(side, u, S_HEAL) : 0; if (t->life < t->max) { t->life = t->life + a > t->max ? t->max : t->life + a; note(L_HEAL, ts, tid, t->life, 0); event(s, ts, tid, E_HEALED, me, side, depth); } break;
    case BURN: t->n[sBURN] = (t->t[sBURN] ? t->n[sBURN] : 0) + a + (u ? stat(side, u, S_BURN) : 0); if (b > t->t[sBURN]) t->t[sBURN] = b; break;
    case REGEN: state(t, sREGEN, a, b); break;   case STRONG: t->n[sSTRONG] = (t->t[sSTRONG] ? t->n[sSTRONG] : 0) + a; if (b > t->t[sSTRONG]) t->t[sSTRONG] = b; break;
    case NEXT: t->next += a; break;              case WEAK: state(t, sWEAK, a, b); break;
    case HARD: state(t, sHARD, a, b); break;     case SOFT: state(t, sSOFT, a, b); break;
    case MARK: state(t, sMARK, 1, a); break;     case STUN: if (t->free) break; t->stun = 1; event(s, ts, tid, E_STUNNED, me, side, depth); break;
    case GUARD: if (tid != me) { t->n[sGUARD] = me + 1; t->t[sGUARD] = a; } break;
    case TAUNT: state(t, sTAUNT, 1, a); break;   case ANSWER: state(t, sANSWER, a, b); break;
    case ROOT: state(t, sROOT, 1, a); break;     case HIDE: state(t, sHIDE, 1, a); break;
    case BLOCK: t->block += a; break;            case LATE: state(t, sLATE, 1, a); break;
    case SOON: state(t, sSOON, 1, a); break;     case SAVE: t->save = 1; break;
    case CURE: t->stun = 0; for (int k = 0; k < TIMED; k++) if (ISBAD(k)) t->t[k] = 0; break;
    case STRIP: t->block = t->next = t->save = t->ward = 0; for (int k = 0; k < TIMED; k++) if (ISGOOD(k) || k == sTAUNT || k == sGUARD) t->t[k] = 0; break;
    case STEAL: if (u) { for (int k = 0; k < TIMED; k++) if (ISGOOD(k) && t->t[k]) { state(u, k, t->n[k], t->t[k]); t->t[k] = 0; } u->block += t->block; u->next += t->next; u->ward += t->ward; t->block = t->next = t->ward = 0; } break;
    case SHARE: if (u) { for (int k = 0; k < TIMED; k++) if (ISGOOD(k) && u->t[k]) state(t, k, u->n[k], u->t[k]); } break;
    case PUSH: case BACK: slide(s, ts, r, clampr(s, ts, r + a), depth); break;
    case PULL: case FORWARD: slide(s, ts, r, clampr(s, ts, r - a), depth); break;
    case SHUFFLE: for (int i = s->size[ts] - 1; i > 0; i--) { s->rng = s->rng * 1103515245u + 12345u; swap(s, ts, i, (s->rng >> 16) % (i + 1), 3); } break;
    case TRADE: if (ts == side && m >= 0) swap(s, side, m, r, depth); break;
    case SUMMON: if (s->size[side] < (side ? 4 : 2)) { Unit *x = &s->u[side][(int)s->size[side]++]; int id = 8; while (find(s, side, id) >= 0) id++; memset(x, 0, sizeof *x); x->kind = a; x->id = id; x->life = x->max = K[a].life; x->acted = 1; note(L_NEW, side, id, a, x->life); } break;
    case EAT: if (ts == side && tid != me && u) { int l = t->life; falls(s, side, r); s->nfallen[side]--; m = find(s, side, me); if (m >= 0) { u = &s->u[side][m]; u->life = u->life + l > u->max ? u->max : u->life + l; u->n[sSTRONG] = (u->t[sSTRONG] ? u->n[sSTRONG] : 0) + a; u->t[sSTRONG] = b > u->t[sSTRONG] ? b : u->t[sSTRONG]; note(L_HEAL, side, me, u->life, 0); note(L_STATE, side, me, STRONG, 0); } } break;
    case RAISE: if (s->nfallen[side] && s->size[side] < (side ? 4 : 2)) { int k = s->fallen[side][(int)--s->nfallen[side]]; Unit *x = &s->u[side][(int)s->size[side]++]; int id = side ? 8 : 0; while (find(s, side, id) >= 0) id++;
                    memset(x, 0, sizeof *x); x->kind = k; x->id = id; x->max = K[k].life + stat(side, x, S_LIFE); x->life = a < x->max ? a : x->max; x->acted = 1; } break;
    case PAY: t->life = t->life - a < 1 ? 1 : t->life - a; note(L_LOSE, ts, tid, t->life, a); break; }
}
static void many(State *s, int side, int me, const Eff *e, int ts, unsigned mask, int notme, int depth) {
    int ids[4], n = 0; for (int i = 0; i < s->size[ts]; i++) if (mask >> i & 1 && !(notme && s->u[ts][i].id == me && ts == side)) ids[n++] = s->u[ts][i].id;
    for (int i = 0; i < n; i++) one(s, side, me, e, ts, ids[i], depth);
}
static void apply(State *s, int side, int me, const Eff *e, int ts, int tid, int depth) {
    switch (e->who) {
    case ME: one(s, side, me, e, side, me, depth); break;
    case FRIENDS: many(s, side, me, e, side, 15, 1, depth); break;
    case FOES: many(s, side, me, e, !side, 15, 0, depth); break;
    case FRONT: many(s, side, me, e, !side, 1, 0, depth); break;
    default: one(s, side, me, e, ts, tid, depth); }
}

/* SECTION: ROUND */
typedef struct { signed char ab, to; } Act;                              /* ab 0..3; -1 = move to rank `to`; -2 = nothing possible */
static const Abil *ability(int kind, int i) { return kind == plainU ? &PLAIN : &K[kind].ab[i]; }
static int options(const State *s, int side, int r, Act *o) {
    const Unit *me = &s->u[side][r]; int n = 0, nab = me->kind == plainU ? 1 : K[me->kind].nab;
    for (int i = 0; i < nab; i++) { const Abil *a = ability(me->kind, i);
        if (!(a->from >> r & 1) || (me->kind == banU && i == banA)) continue;
        if (a->on >= ON_ME) { o[n++] = (Act){i, 0}; continue; }
        int ts = a->on == ON_FOE ? !side : side; unsigned can = 0;
        for (int k = 0; k < s->size[ts]; k++) if (a->reach >> k & 1 && !(a->on == ON_FRIEND && k == r)) can |= 1u << k;
        if (!can) continue;
        if (a->all) { o[n++] = (Act){i, 0}; continue; }
        if (ts != side) { unsigned hid = 0, tau = 0; for (int k = 0; k < s->size[ts]; k++) { if (s->u[ts][k].t[sHIDE]) hid |= 1u << k; if (s->u[ts][k].t[sTAUNT]) tau |= 1u << k; }
            if (can & ~hid) can &= ~hid; if (can & tau) can &= tau; }
        for (int k = 0; k < 4; k++) if (can >> k & 1) o[n++] = (Act){i, k}; }
    if (!me->t[sROOT]) for (int k = 0; k < s->size[side]; k++) if (k != r && !s->u[side][k].t[sROOT]) o[n++] = (Act){-1, k};
    if (!n) o[n++] = (Act){-2, 0};
    return n;
}
static void act(State *s, int side, int r, Act o) {
    Unit *u = &s->u[side][r]; int me = u->id; u->acted = 1;
    if (o.ab == -1) { swap(s, side, r, o.to, 0); watched(s, side, me); }
    if (o.ab < 0) return;
    const Abil *a = ability(u->kind, o.ab); int ts = a->on == ON_FOE || a->on == ON_FOES ? !side : side, ids[4], n = 0, hits = 0, wide = a->on == ON_FOE && u->t[sWIDE]; if (wide) u->t[sWIDE] = 0;
    if (a->on == ON_ME) ids[n++] = me;
    else if (a->on >= ON_FOES || a->all || wide) { unsigned mask = a->on >= ON_FOES ? 15 : a->reach; for (int k = 0; k < s->size[ts]; k++) if (mask >> k & 1 && !((a->on == ON_FRIENDS || a->on == ON_FRIEND) && k == r)) ids[n++] = s->u[ts][k].id; }
    else ids[n++] = s->u[ts][(int)o.to].id;
    int next = u->next;
    for (int i = 0; i < a->n; i++) { const Eff *e = &a->e[i]; hits |= e->verb == HIT || e->verb == PIERCE || e->verb == BASH; int nn = e->who == TARGET && e->verb != SHUFFLE ? n : 1;
        for (int k = 0; k < nn; k++) if (find(s, side, me) >= 0) apply(s, side, me, e, ts, ids[k], 0); }
    r = find(s, side, me); if (r >= 0 && hits && next) s->u[side][r].next -= next;
    if (r >= 0 && ts == side && a->on != ON_ME) event(s, side, me, E_HELP, ids[0], side, 0);
}
static void round_end(State *s) {
    note(L_ROUND, 0, 0, s->round + 1, 0);
    for (int side = 0; side < 2; side++) { int ids[4], n = s->size[side]; for (int i = 0; i < n; i++) ids[i] = s->u[side][i].id;
        for (int i = 0; i < n; i++) { int r = find(s, side, ids[i]); if (r < 0) continue; Unit *u = &s->u[side][r];
            if (u->t[sREGEN] && u->life < u->max) { u->life = u->life + u->n[sREGEN] > u->max ? u->max : u->life + u->n[sREGEN]; note(L_HEAL, side, ids[i], u->life, 0); }
            for (int k = 0; k < TIMED; k++) if (u->t[k] && k != sBURN && !--u->t[k]) u->n[k] = 0;
            u->acted = 0; if (u->free) u->free--;
            if (u->doomt && !--u->doomt) { int d = u->doom; u->doom = 0; if (lose(s, side, ids[i], d)) continue; u = &s->u[side][r]; }
            if (u->t[sBURN]) { int d = u->n[sBURN]; if (!--u->t[sBURN]) u->n[sBURN] = 0; lose(s, side, ids[i], d); } } }
    s->round++;
    for (int i = 0; i < 2; i++) if (s->size[1] && find(s, 0, i) >= 0) event(s, 0, i, E_ROUND, -1, -1, 0);
}
#define ROUNDS 25
static int stunned[2];                                                    /* lost turns, counted only in the real fight */
static int next_up(State *s, int *side, int *r, int real) {
    while (s->size[0] && s->size[1] && s->round <= ROUNDS) { int best = -1000; *side = -1;
        for (int d = 0; d < 2; d++) for (int i = 0; i < s->size[d]; i++) { const Unit *u = &s->u[d][i]; if (u->acted) continue;
            int v = K[u->kind].alert + stat(d, u, S_ALERT) + (u->t[sSOON] ? 100 : 0) - (u->t[sLATE] ? 100 : 0); if (v > best) { best = v; *side = d; *r = i; } }
        if (*side < 0) { round_end(s); continue; }
        Unit *u = &s->u[*side][*r]; if (!u->stun) return 1;
        u->stun = 0; u->acted = 1; u->free = 2; note(L_STUNNED, *side, u->id, 0, 0); if (real) stunned[*side]++; }
    return 0;
}

/* SECTION: PLAYERS */
static int worth(const State *s, int side) {
    int v = 0;
    for (int r = 0; r < s->size[side]; r++) { const Unit *u = &s->u[side][r]; int nab = K[u->kind].nab, use = 0;
        for (int i = 0; i < nab; i++) use += K[u->kind].ab[i].from >> r & 1;
        int burn = u->t[sBURN] ? u->n[sBURN] * u->t[sBURN] : 0; if (burn > u->life + 2) burn = u->life + 2;
        v += 40 + 10 * u->life + 8 * use / nab + 6 * u->block + 5 * u->next + 10 * u->save - 12 * u->stun - 8 * burn;
        if (u->t[sSTRONG]) v += 7 * u->n[sSTRONG] * (u->t[sSTRONG] > 2 ? 2 : u->t[sSTRONG]);
        if (u->t[sWEAK]) v -= 6 * u->n[sWEAK]; if (u->t[sHARD]) v += 8 * u->n[sHARD]; if (u->t[sSOFT]) v -= 8 * u->n[sSOFT];
        if (u->t[sMARK]) v -= 10; if (u->t[sREGEN]) v += 6 * u->n[sREGEN]; if (u->t[sANSWER]) v += 6 * u->n[sANSWER]; if (u->t[sHIDE]) v += 6; if (u->t[sWATCH]) v += 4 * u->n[sWATCH]; if (u->t[sWIDE]) v += 14; if (u->t[sROOT]) v -= 4; if (u->t[sGUARD]) v += 4; v += 9 * (u->ward > 3 ? 3 : u->ward) - 8 * (u->doom > u->life + 2 ? u->life + 2 : u->doom); }
    return v;
}
static int score(const State *s) {                                        /* the heroes want it high */
    if (!s->size[0]) return -10000 + 10 * s->round; if (!s->size[1]) return 10000 + worth(s, 0) - 10 * s->round;
    return 16 * worth(s, 0) / 10 - worth(s, 1);
}
/* A player plans `moves` moves of his own side ahead (3 for everyone in the game), with every answer of the other side between them, and never past PLIES actions in all.
   0 moves = random; 1 = alone: only what is best at once, no answers. */
#define PLIES 8
static int search(State *s, int me, int moves, int plies, int lo, int hi, Act *pick) {
    int side, r; if (!plies || !next_up(s, &side, &r, 0) || (side == me && !moves)) return score(s);
    Act o[40]; int n = options(s, side, r, o), best = side ? 1 << 20 : -(1 << 20), left = moves - (side == me);
    State t[40]; int v[40], order[40];
    for (int i = 0; i < n; i++) { t[i] = *s; act(&t[i], side, r, o[i]); v[i] = score(&t[i]); order[i] = i; for (int j = i; j && (side ? v[order[j]] < v[order[j - 1]] : v[order[j]] > v[order[j - 1]]); j--) { int x = order[j]; order[j] = order[j - 1]; order[j - 1] = x; } }
    for (int k = 0; k < n && lo < hi; k++) { int i = order[k], w = plies > 1 ? search(&t[i], me, left, plies - 1, lo, hi, 0) : v[i];
        if (side ? w < best : w > best) { best = w; if (pick) *pick = o[i]; }
        if (side) { if (best < hi) hi = best; } else if (best > lo) lo = best; }
    return best;
}
static Act plan(const State *s, int side, int r, int moves) {
    Act o[40], a; options(s, side, r, o); a = o[0]; State t = *s; planning = 1; search(&t, side, moves, moves == 1 ? 1 : PLIES, -(1 << 20), 1 << 20, &a); planning = 0; return a;
}

/* SECTION: MAIN */
#ifndef GAME
static char names[MAXU][40]; static int used[MAXU][6][4];                /* unit, ability (4 move, 5 nothing), rank */
static void show(const State *s) {
    static const char *w[] = {"burn", "regen", "strong", "weak", "hard", "soft", "mark", "guard", "taunt", "answer", "root", "hide", "late", "soon", "watch", "wide"};
    for (int d = 0; d < 2; d++) { if (d) printf(" |"); for (int k = 0; k < s->size[d]; k++) { const Unit *u = &s->u[d][d ? k : s->size[d] - 1 - k]; printf(" %s:%d", names[(int)u->kind], u->life);
        if (u->stun) printf(",stun"); if (u->block) printf(",block%d", u->block); if (u->next) printf(",next%d", u->next); if (u->save) printf(",save"); if (u->ward) printf(",ward%d", u->ward); if (u->doom) printf(",doom%d/%d", u->doom, u->doomt); for (int i = 0; i < TIMED; i++) if (u->t[i]) printf(",%s%d/%d", w[i], u->n[i], u->t[i]); } }
    printf("\n");
}
int main(void) {
    char c[8]; int id;
    while (scanf("%7s", c) == 1) {
        if (*c == 'U') { int l, al, n; scanf("%d %d %d %d", &id, &l, &al, &n); K[id].life = l; K[id].alert = al; K[id].nab = n; scanf("%39s", names[id]); if (id >= nk) nk = id + 1;
            for (int i = 0; i < n; i++) { Abil *a = &K[id].ab[i]; int on, all, f, re, m; scanf("%d %d %d %d %d", &f, &on, &re, &all, &m); a->on = on; a->all = all; a->from = f; a->reach = re; a->n = m;
                for (int k = 0; k < m; k++) { int w, v, x, y, z; scanf("%d %d %d %d %d", &w, &v, &x, &y, &z); a->e[k] = (Eff){w, v, x, y, z}; } } }
        else if (*c == 'C') scanf("%d", &crit);
        else if (*c == 'I') { scanf("%d", &id); for (int i = 0; i < STATS; i++) { int x; scanf("%d", &x); I[id].stat[i] = x; } for (int ev = 0; ev < EVENTS; ev++) { int m; scanf("%d", &m); I[id].n[ev] = m; for (int k = 0; k < m; k++) { int w, v, x, y, z; scanf("%d %d %d %d %d", &w, &v, &x, &y, &z); I[id].e[ev][k] = (Eff){w, v, x, y, z}; } } }
        else if (*c == 'F') { /* F tell heroLook enemyLook seed banU banA plainU  nh (kind nitems items..)*  ne kinds..  nscript (ab to)* */
            int tell, hl, el, seed, nh, ne, ns; scanf("%d %d %d %d %d %d %d", &tell, &hl, &el, &seed, &banU, &banA, &plainU); State s; memset(&s, 0, sizeof s); s.round = 1; s.rng = rnd = seed + 1; nitems[0] = nitems[1] = 0;
            scanf("%d", &nh); for (int i = 0; i < nh; i++) { int k, m; scanf("%d %d", &k, &m); nitems[i] = m; for (int j = 0; j < m; j++) scanf("%d", &items[i][j]); Unit *u = &s.u[0][i]; u->kind = k; u->id = i; u->life = u->max = K[k].life + stat(0, u, S_LIFE); s.size[0]++; }
            scanf("%d", &ne); for (int i = 0; i < ne; i++) { int k; scanf("%d", &k); Unit *u = &s.u[1][i]; u->kind = k; u->id = i; u->life = u->max = K[k].life; s.size[1]++; }
            Act script[64]; scanf("%d", &ns); for (int i = 0; i < ns; i++) { int a, b; scanf("%d %d", &a, &b); script[i] = (Act){a, b}; }
            memset(used, 0, sizeof used); stunned[0] = stunned[1] = 0; int side, r, step = 0, turns = 0, idle = 0;
            for (int i = 0; i < nh; i++) event(&s, 0, i, E_START, -1, -1, 0); for (int i = 0; i < nh; i++) event(&s, 0, i, E_ROUND, -1, -1, 0);
            if (tell) { printf("  "); show(&s); }
            while (next_up(&s, &side, &r, 1)) { Act o[40], a; int n = options(&s, side, r, o), look = side ? el : hl;
                if (ns) { if (step >= ns) break; a = script[step]; } else if (!look) a = o[roll(n)]; else a = plan(&s, side, r, look);
                step++; int kind = s.u[side][r].kind, x = a.ab >= 0 ? a.ab : a.ab == -1 ? 4 : 5; used[kind][x][r]++; if (!side) { turns++; idle += x == 5; }
                if (tell) printf("%d %s %d %d ", s.round, names[kind], a.ab, a.to + 1);
                act(&s, side, r, a); if (tell) show(&s); }
            int life = 0; for (int i = 0; i < s.size[0]; i++) life += s.u[0][i].life;
            printf("R %d %d %d %d %d %d %d", s.size[0] && !s.size[1], life, s.size[0], s.round, turns, idle, stunned[0]);
            for (int k = 0; k < nk; k++) for (int a = 0; a < 6; a++) for (int q = 0; q < 4; q++) if (used[k][a][q]) printf(" %d.%d.%d.%d", k, a, q, used[k][a][q]);
            printf("\n"); fflush(stdout); } }
    return 0;
}
#else
/* SECTION: GAME */
static State S; static int io[1200];                                     /* io: numbers in and out, one int each */
#define OUT __attribute__((visibility("default")))
OUT int *numbers(void) { return io; }
OUT int *happened(void) { return logged; }
OUT int happenings(void) { int n = nlog; nlog = 0; return n; }
static const int *effects(const int *p, Eff *e, int n) { for (int k = 0; k < n; k++, p += 5) e[k] = (Eff){p[0], p[1], p[2], p[3], p[4]}; return p; }
OUT void set_unit(int id) {                                              /* life alert nab (from on reach all n effects..)* */
    const int *p = io; Kind *k = &K[id]; k->life = p[0]; k->alert = p[1]; k->nab = p[2]; p += 3; if (id >= nk) nk = id + 1;
    for (int i = 0; i < k->nab; i++) { Abil *a = &k->ab[i]; a->from = p[0]; a->on = p[1]; a->reach = p[2]; a->all = p[3]; a->n = p[4]; p = effects(p + 5, a->e, a->n); }
}
OUT void set_item(int id) { const int *p = io; for (int i = 0; i < STATS; i++) I[id].stat[i] = *p++; for (int e = 0; e < EVENTS; e++) { I[id].n[e] = *p++; p = effects(p, I[id].e[e], I[id].n[e]); } }
OUT void begin(int seed, int luck) {                                     /* heroes (kind, life lost, wards, nitems, items..)*  then enemies; front first */
    const int *p = io; memset(&S, 0, sizeof S); S.round = 1; S.rng = rnd = seed; crit = luck; banU = plainU = -1; planning = nlog = 0; nitems[0] = nitems[1] = 0;
    int nh = *p++; for (int i = 0; i < nh; i++) { Unit *u = &S.u[0][i]; u->kind = p[0]; u->id = i; nitems[i] = p[3]; for (int j = 0; j < p[3]; j++) items[i][j] = p[4 + j];
        u->max = K[p[0]].life + stat(0, u, S_LIFE); u->life = u->max - p[1] < 1 ? 1 : u->max - p[1]; u->ward = p[2]; S.size[0]++; p += 4 + p[3]; }
    int ne = *p++; for (int i = 0; i < ne; i++) { Unit *u = &S.u[1][i]; u->kind = *p++; u->id = i; u->life = u->max = K[(int)u->kind].life; S.size[1]++; }
    for (int i = 0; i < nh; i++) event(&S, 0, i, E_START, -1, -1, 0); for (int i = 0; i < nh; i++) event(&S, 0, i, E_ROUND, -1, -1, 0);
}
static int write_state(const State *s) {                                 /* round, sizes, then each: kind id life max acted stun next block save free ward doom doomt, n and t of the 16 states */
    int *p = io; *p++ = s->round; *p++ = s->size[0]; *p++ = s->size[1];
    for (int d = 0; d < 2; d++) for (int i = 0; i < s->size[d]; i++) { const Unit *u = &s->u[d][i]; const signed char *c = (const signed char *)u; for (int k = 0; k < 13; k++) *p++ = c[k]; for (int k = 0; k < TIMED; k++) { *p++ = u->n[k]; *p++ = u->t[k]; } }
    return p - io;
}
OUT int state_now(void) { return write_state(&S); }
OUT int next_turn(void) { int side, r; return next_up(&S, &side, &r, 1) ? side * 4 + r : -1; }
OUT int may(int side, int r) { Act o[40]; int n = options(&S, side, r, o); for (int i = 0; i < n; i++) { io[2 * i] = o[i].ab; io[2 * i + 1] = o[i].to; } return n; }
OUT void play(int side, int r, int ab, int to) { act(&S, side, r, (Act){ab, to}); }
OUT int would(int side, int r, int ab, int to) { State t = S; planning = 1; act(&t, side, r, (Act){ab, to}); planning = 0; return write_state(&t); }
OUT int think(int side, int r, int moves) { Act a = plan(&S, side, r, moves); return (a.ab + 2) * 8 + a.to; }
OUT int order(void) {                                                    /* who still acts in this round, first to last: side * 16 + id */
    State t = S; int n = 0, side, r; planning = 1; int round = t.round;
    while (next_up(&t, &side, &r, 0) && t.round == round && n < 12) { io[n++] = side * 16 + t.u[side][r].id; t.u[side][r].acted = 1; }
    planning = 0; return n;
}
#endif
