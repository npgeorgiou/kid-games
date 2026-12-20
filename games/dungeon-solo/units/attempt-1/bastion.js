'use strict';
// Bastion: a wall that hurts to break. Fighting head-on costs: they hold armor and hit back, and some tile must be dealt with first.
// Soup: games/dungeon-solo/units/bastion-soup.md. They reach each other by touching; armor comes only from Guard.
const FAMILY = ['guard', 'spiker', 'rampart', 'shieldbearer', 'retaliator', 'bannerman', 'mason', 'ironclad', 'sentinel', 'warden'];
const BODY = {life: 5, str: 2}   // a wall: more hearts than plain monsters;
module.exports = h => {
  const {near, mon, T, touchesHero, E} = h;
  const isFam = k => FAMILY.includes(k);
  const U = {
    // give_keyword -> counts stat_changed of unit
    guard: {
      name: 'Guard',
      text: 'Every 2nd time passes, each monster touching Guard gains 1 armor, up to 1.',
      note: 'Armor makes Ironclad hit back and makes Mason gain hearts. Kill it first, or every wall around it hardens.',
      interacts: [
        {with: 'ironclad', short: 'armor: Ironclad hits back', reason: 'gives Ironclad armor, so each blow on it hurts the hero'},
        {with: 'mason', short: 'armor: Mason +1 heart', reason: 'armor on Mason\'s neighbours makes Mason gain hearts'}],
      tick: (c, i) => { if (T(i).age % 2 === 0) for (const j of near(i)) if (mon(j)) T(j).arm = Math.min(1, T(j).arm + 1); },
    },
    // stat_set -> counts damaged of unit
    spiker: {
      name: 'Spiker',
      text: 'When the hero hits Spiker and it survives, he takes 1 for each heart Spiker is missing.',
      note: 'Rampart and Shieldbearer keep it alive and wounded. Kill it in one blow or leave it.',
      interacts: [
        {with: 'shieldbearer', short: 'tools barely work: hit by hand', reason: 'Shieldbearer blunts tools, so the hero must hit Spiker by hand and take its spikes'},
        {with: 'bannerman', short: 'hearts: more hits to survive', reason: 'Bannerman\'s hearts keep Spiker alive through more hits'}],
      hitby: (c, to) => { const t = T(to); if (t.life > 0) E.direct(t.mx - t.life); },
    },
    // negate_damage -> fires when survives_damage
    rampart: {
      name: 'Rampart',
      text: 'Takes at most 3 from each hit.',
      note: 'Guard\'s armor eats 1 of those 3, so Rampart barely moves. Bring a tool or kill Guard first.',
      body: {life: 6, str: 1},
      interacts: [
        {with: 'guard', short: 'armor eats 1 of 3', reason: 'Guard\'s armor takes most of the 3 a hit can do, so Rampart loses almost nothing'}],
      take: (at, d) => Math.min(d, 3),
    },
    // negate_damage -> fires when targeted
    shieldbearer: {
      name: 'Shieldbearer',
      text: 'Monsters touching Shieldbearer take at most 1 from a fireball, knife, lightning, keg or dynamite.',
      note: 'The hero must fight its neighbours by hand, so Spiker, Ironclad and Retaliator hurt him. Kill it with your fists first.',
      interacts: [
        {with: 'spiker', short: 'tools barely work: hit by hand', reason: 'pushes the hero to hit Spiker by hand, so Spiker hits back'},
        {with: 'ironclad', short: 'tools barely work: hit by hand', reason: 'pushes the hero to hit Ironclad by hand, so Ironclad hits back'}],
      nearTake: (o, at, d, src) => (src === 'tool' ? Math.min(1, d) : d),
    },
    // stat_change -> fires when killed
    retaliator: {
      name: 'Retaliator',
      text: 'When the hero hits a monster touching Retaliator, Retaliator hits him for 1.',
      note: 'Rampart and Guard make its neighbours take many blows, and each blow costs the hero. Kill it before its neighbours.',
      interacts: [
        {with: 'rampart', short: 'many blows: many hits back', reason: 'Rampart needs many blows, and each one makes Retaliator hit the hero'},
        {with: 'guard', short: 'armor: more blows', reason: 'Guard\'s armor makes its neighbours need more blows, so Retaliator hits more often'}],
      nearHit: (c, o) => { E.strike(c, o, 1); },
    },
    // give_keyword -> fires when strikes_nexus
    bannerman: {
      name: 'Bannerman',
      text: 'When a monster touching Bannerman hits the hero, that monster gains 1 heart.',
      note: 'More hearts keep Spiker and Rampart standing longer. Kill it before trading blows beside it.',
      interacts: [
        {with: 'spiker', short: '+1 heart', reason: 'more hearts let Spiker survive more blows and hit back each time'},
        {with: 'rampart', short: '+1 heart', reason: 'more hearts on Rampart mean more capped blows to kill it'}],
      anyHit: (c, j, i) => { if (i !== j && near(j).includes(i)) { T(i).mx++; T(i).life++; } },
    },
    // stat_change -> counts healed of unit
    mason: {
      name: 'Mason',
      text: 'Each time passes, Mason gains 1 heart for each monster touching it that has armor.',
      note: 'Guard gives its neighbours armor, so Guard makes Mason grow. Kill Guard first, then Mason.',
      interacts: [
        {with: 'guard', short: 'armor: +1 heart', reason: 'Guard\'s armor on Mason\'s neighbours makes Mason gain hearts'}],
      tick: (c, i) => { const n = near(i).filter(j => mon(j) && T(j).arm > 0).length; T(i).mx += n; T(i).life += n; },
    },
    // give_ability -> fires when keyword_used
    ironclad: {
      name: 'Ironclad',
      text: 'When the hero hits Ironclad, he takes 1 for each armor the blow broke.',
      note: 'Guard refills its armor every time, and Shieldbearer forces a hit by hand. Kill Guard first.',
      interacts: [
        {with: 'guard', short: 'armor: hits back', reason: 'Guard gives Ironclad armor, so each blow costs the hero'}],
      take: (at, d, src, t) => { if (src === 'fist') E.direct(Math.min(t.arm, d)); return d; },
    },
    // keyword_action -> counts moves
    sentinel: {
      name: 'Sentinel',
      text: 'When the hero steps away from a tile touching Sentinel, he takes 1 for each armor Sentinel has.',
      note: 'Guard gives it armor. Kill it or never walk past it.',
      interacts: [
        {with: 'guard', short: 'armor: costs more to walk past', reason: 'Guard\'s armor on Sentinel makes leaving it cost the hero more'}],
      leave: (c, p) => { E.direct(T(p).arm); },
    },
    // negate_damage -> fires when targeted (taunt, family rule 15)
    warden: {
      name: 'Warden',
      text: 'While the hero touches Warden, his fist hits on monsters touching Warden deal 1 less.',
      note: 'It makes Rampart and Spiker even harder to break; deal with it first.',
      interacts: [
        {with: 'rampart', short: '1 less on Rampart', reason: 'takes 1 off every blow on Rampart, which already caps at 3'},
        {with: 'spiker', short: '1 less on Spiker', reason: 'makes Spiker survive more blows, so it hits back more'}],
      blowOn: (o, to, b) => (to !== o && touchesHero(o) && near(o).includes(to) ? Math.max(0, b - 1) : b),
    },
  };
  for (const u of Object.values(U)) u.body = u.body || BODY;
  return U;
};
