'use strict';
// Rotborn: those who live from the dead. The owner's units: Ghoul, Bloat, Maggot.
const FUSE = 3, BURST = 2, GROW = 3;   // Bloat bursts after 3 steps and hits every tile for 2; Ghoul gains 3 life per death
module.exports = h => {
  const {S, mon, T, E} = h;
  return {
    ghoul: {
      name: 'Ghoul', body: {life: 3, str: 2},
      text: '3 life. Gains 3 life each time a monster dies.',
      note: 'Grows from every death. Kill it before the others.',
      interacts: [{with: 'bloat', short: 'deaths', reason: 'makes Ghoul grow from each Maggot a burst kills'}],
      any: (c, o) => { T(o).life += GROW; T(o).mx += GROW; },
    },
    bloat: {
      name: 'Bloat',
      text: 'After 3 steps it bursts: every tile, the hero included, is hit for 2, one after another, and it dies.',
      note: 'Kills Maggots when it bursts, which feeds Ghouls. Kill it before it bursts, or kill the Ghoul.',
      interacts: [{with: 'maggot', short: 'kills', reason: 'makes Maggots die and come back'}, {with: 'ghoul', short: 'deaths', reason: 'makes Ghoul grow'}],
      // the burst goes tile by tile, and each death sets off what it sets off before the next tile is hit
      tick: (c, i) => {
        const t = T(i); t.f += 1; if (t.f < FUSE) return;
        for (let j = 0; j < 9; j++) {
          if (j === i) continue;
          if (j === S().hero) { E.direct(BURST); continue; }
          if (!mon(j)) continue;
          E.harm(c, j, BURST, 'burst');
          if (mon(j) && S().tiles[j].life <= 0) E.kill(c, j, 'burst');
        }
        if (mon(i)) E.kill(c, i, 'other');
      },
    },
    maggot: {
      name: 'Maggot', body: {life: 1, str: 1},
      text: '1 fist, 1 life. A Maggot killed by a burst comes back on its tile.',
      note: 'Dies to every burst and comes back, feeding Ghouls each time.',
      interacts: [{with: 'ghoul', short: 'dies', reason: 'makes Ghoul grow'}],
      die: (c, at, t, by) => { if (by !== 'burst') return; const k = c.emptied.indexOf(at); if (k >= 0) c.emptied.splice(k, 1); S().tiles[at] = Object.assign(E.unit('maggot'), {life: 1, mx: 1, str: 1}); E.made(c, at); },
    },
  };
};
