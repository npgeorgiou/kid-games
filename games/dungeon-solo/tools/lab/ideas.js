'use strict';
// The hooks of the replacement ideas (candidates.js has their texts). Each key is a unit id; the engine calls the hook that fits the moment (see engine.js: hook sites).
// Hook signatures: str(i, s, t) strength; aura(i, o) strength bonus to tile i from touching o; hit(c, i, lost, hit) it hit the hero; anyHit(c, j, i, lost) any monster hit him;
// take(at, d, src, t) damage it takes; die(c, at, t, by) it died; any(c, o, at, t, by) any monster died; tick(c, i) time passed; near(c, k, to) the hero stepped onto `to` touching k;
// step(c, k, to) the hero stepped anywhere; leave(c, p, from) he stepped away from a tile touching p; hitby(c, to, dealt) his fist hit it; nearHit(c, o, to, dealt) his fist hit a monster touching o;
// gain(j, stat, n) the hero gained life or armor; used(c, j) he used his active; fists(f, j) his fists; pierce(i) its hit ignores armor.
module.exports = E => {
  const S = E.S, near = E.near, mon = E.isMonster, T = i => S().tiles[i], up = (t, n, cap) => { t.sb = Math.min(cap, t.sb + n); };
  const touchesHero = i => near(i).includes(S().hero);
  return {
    // ---- Arcanists
    gagger: {hitby: () => { S().muteP = 3; }},
    ghost: {muteP: j => touchesHero(j)},
    reciter: {hit: () => { E.direct(1); }},
    stage_whisper: {near: () => { E.direct(1); }},
    annotator: {tick: (c, i) => { if (touchesHero(i)) S().armor = Math.max(0, S().armor - 1); }},
    redactor: {fists: (f, j) => touchesHero(j) ? f - 1 : f},
    margin_note: {used: (c, j) => up(T(j), 1, 3)},
    hexer: {hit: () => { S().muteA = 2; }},
    chorus: {str: (i, s, t) => t.age >= 4 ? s * 2 : s},
    // ---- Ascendants
    giago: {hitby: (c, to) => { if (T(to) && T(to).life > 0) up(T(to), 2, 4); }},
    siege: {hit: (c, i) => up(T(i), 1, 3)},
    redsteel: {anyHit: (c, j, i, lost) => { if (lost > 0) up(T(j), 1, 3); }},
    lightchaser: {gain: j => up(T(j), 1, 3)},
    slayer: {any: (c, o, at, t, by) => { if (by === 'hero' && near(o).includes(at)) up(T(o), 3, 3); }},
    // ---- Bastion
    breaker: {hit: () => { S().armor = Math.max(0, S().armor - 1); }},
    tower_shield: {str: (i, s, t) => Math.max(1, S().armor) + t.sb},
    spiked_collar: {hitby: (c, to) => { if (T(to) && T(to).life > 0) S().armor = Math.max(0, S().armor - 1); }},
    shell: {take: (at, d, src, t) => { if (t.ds) return d; t.ds = 1; return Math.max(1, d - 1); }, tick: (c, i) => { T(i).ds = 0; }},
    barrier: {take: (at, d, src, t) => { if (t.bar) return d; t.bar = 1; return 0; }},
    iron_maiden: {str: (i, s) => S().life <= 2 ? s + 2 : s},
    // ---- Collision
    medusa: {str: (i, s) => S().hero === 4 ? s + 3 : s},
    corner_boss: {str: (i, s) => E.corner() ? s + 2 : s},
    edge_rider: {hit: () => { if (E.edge()) S().armor = Math.max(0, S().armor - 1); }},
    pit: {step: (c, k, to) => { if ([0, 2, 6, 8].includes(to)) E.direct(1); }},
    wedge: {fists: f => E.corner() ? f - 1 : f},
    boulder: {tick: (c, i) => { if (E.edge()) up(T(i), 1, 3); }},
    gauntlet: {step: (c, k, to) => { if (to === 4) S().armor = Math.max(0, S().armor - 1); }},
    // ---- Frostborn
    drowser: {str: (i, s, t) => t.age >= 3 ? 6 : 0},
    stun: {hitby: (c, to) => { if (T(to) && T(to).life > 0) S().muteA = 2; }},
    hunger: {tick: () => { if (S().armor === 0) E.direct(1); }},
    mammoth: {}, juggernaut: {},
    hoarfrost: {str: (i, s) => S().used ? s + 3 : s},
    glacier_giant: {str: (i, s, t) => t.cd > 0 ? 0 : s, hit: (c, i) => { T(i).cd = 2; }, tick: (c, i) => { if (T(i).cd > 0) T(i).cd--; }},
    whiteout: {str: (i, s) => s + Math.min(4, S().clock / 6 | 0)},
    numbing: {hit: () => { S().noArm = 2; }},
    ice_crown: {str: (i, s) => S().armor >= E.HEROES[S().who].start.armor ? s + 2 : s},
    // ---- Growers
    seedling: {tick: (c, i) => { const t = T(i); if ((t.gr || 0) < 3) { t.gr = (t.gr || 0) + 1; t.life++; t.mx++; } }},
    bramble: {tick: (c, i) => { if (touchesHero(i)) E.direct(1); }},
    pavise: {aura: (i, o) => (i === o - 3 || i === o + 3) ? 2 : 0},
    hothouse: {str: (i, s) => S().life >= E.HEROES[S().who].start.life ? s + 2 : s},
    // ---- Legion
    horn: {aura: () => 2},
    lone_wolf: {str: (i, s) => near(i).some(mon) ? s : s + 3},
    heymaey: {nearHit: (c, o) => up(T(o), 1, 3)},
    remembrance: {any: (c, o) => up(T(o), 1, 3)},
    snowmasons: {die: (c, at) => { for (const j of near(at)) if (mon(j)) up(T(j), 2, 4); }},
    // ---- Menders
    suntide: {tick: (c, i) => E.healM(i, 99)},
    burrower: {hitby: (c, to) => { if (T(to) && T(to).life > 0) E.healM(to, 99); }},
    pall_bearer: {any: (c, o, at, t, by) => { if (by === 'hero' && near(o).includes(at)) E.healM(o, 99); }},
    salt_sister: {hit: () => { S().noHeal = 3; }},
    stitch: {near: (c, k) => E.healM(k, 99)},
    bitter_herb: {gain: (j, stat) => { if (stat === 'life') E.direct(1); }},
    lucent_beam: {str: (i, s) => S().healedAt !== undefined && S().clock - S().healedAt <= 1 ? s + 2 : s},
    stargazer: {take: (at, d, src, t) => t.elu !== undefined && S().clock <= t.elu ? 0 : d},
    // ---- Reedstalkers
    fangs: {near: () => { S().dot = Math.max(S().dot, 2); }},
    weakness: {hit: () => { S().chill = 2; }},
    chiggers: {die: () => { S().chill = 3; }},
    chaos: {hitby: (c, to) => { if (T(to) && T(to).life > 0) E.swapHero(c, to); }},
    slingshot: {step: () => { if (E.corner()) E.direct(1); }},
    // ---- Rotborn
    eater: {any: (c, o, at) => { if (near(o).includes(at)) up(T(o), 1, 3); }},
    ursus: {hitby: (c, to) => { const t = T(to); if (t && t.life > 0) t.sb = Math.min(6, t.sb + t.str + t.sb); }},
    scavenger: {str: (i, s, t) => Math.max(1, E.HEROES[S().who].start.life - S().life) + t.sb},
    // ---- Thieves
    mugger: {hit: () => { S().used = true; }},
    impostor: {str: (i, s, t) => Math.max(1, S().life) + t.sb},
    shoplifter: {near: () => { S().chill = 2; }},
    spellbinder: {used: () => { S().armor = Math.max(0, S().armor - 1); }},
    bandit: {hit: () => { S().fl = Math.min(2, (S().fl || 0) + 1); }},
    quiet_fingers: {muteA: j => touchesHero(j)},
    informant: {near: (c, k) => up(T(k), 1, 3)},
    loaded_dice: {pierce: () => S().armor > S().life},
  };
};
