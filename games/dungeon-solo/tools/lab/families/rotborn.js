'use strict';
// Rotborn: those who live from the dead. The owner's units: Ghoul, Bloat, Maggot.
const FUSE = 3, BURST = 1;   // Bloat bursts after 3 steps and hits every tile for 1: enough to kill a Maggot
module.exports = h => {
  const {S, mon, T, E} = h;
  return {
    ghoul: {
      name: 'Ghoul',
      text: 'Gains 1 life each time a monster dies.',
      note: 'Grows from every death. Kill it before the others.',
      interacts: [{with: 'bloat', short: 'deaths', reason: 'makes Ghoul harder to kill'}],
      any: (c, o) => { T(o).life += 1; T(o).mx += 1; },
    },
    bloat: {
      name: 'Bloat',
      text: 'After 3 steps it bursts: every tile, the hero included, is hit for 1, and it dies.',
      note: 'Kills Maggots when it bursts, which feeds Ghouls. Kill it before it bursts, or kill the Ghoul.',
      interacts: [{with: 'maggot', short: 'kills', reason: 'makes Maggots die'}, {with: 'ghoul', short: 'deaths', reason: 'makes Ghoul grow'}],
      tick: (c, i) => {
        const t = T(i); t.f += 1; if (t.f < FUSE) return;
        const hit = E.monsters().filter(j => j !== i);
        hit.forEach(j => E.harm(c, j, BURST, 'burst'));
        hit.filter(j => mon(j) && S().tiles[j].life <= 0).forEach(j => E.kill(c, j, 'other'));
        E.direct(BURST);
        if (mon(i)) E.kill(c, i, 'other');
      },
    },
    maggot: {
      name: 'Maggot', body: {life: 1, str: 1},
      text: '1 fist, 1 life.',
      note: 'Dies to a Bloat\'s burst and feeds Ghouls.',
      interacts: [{with: 'ghoul', short: 'dies', reason: 'makes Ghoul grow'}],
    },
  };
};
