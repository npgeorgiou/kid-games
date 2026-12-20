'use strict';
// Thieves: spies who copy and disrupt. You cannot trust your tools: copies appear, things you rely on go quiet, and what looks harmless turns against you.
// Soup: games/dungeon-solo/units/thieves-soup.md. Nothing steals gold or items (family rule 19); silence switches the hero's passive or active off.
const FAMILY = ['hush', 'gag', 'mimicker', 'fence', 'lurker', 'jammer', 'shadow', 'saboteur', 'ringleader', 'informer'];
const SUPPLY = ['heal', 'food', 'armor', 'cloak'], TOOLS = ['fire', 'knife', 'bolt', 'keg', 'dynamite'];
module.exports = h => {
  const {near, mon, T, touchesHero, E} = h;
  const isFam = k => FAMILY.includes(k);
  const S = () => E.S();
  const quiet = () => !E.passiveOn() || !E.activeOn() || S().used;
  return {
    // give_keyword -> fires when activated
    hush: {
      name: 'Hush',
      text: 'When the hero uses his active item, his passive item goes off for 6 steps.',
      note: 'With the passive off, Mimic, Lurker and Jammer beside Ringleader hit harder. Kill it before you use your active.',
      interacts: [
        {with: 'ringleader', short: 'passive off: Ringleader +3', reason: 'switches the passive off, so Mimic, Lurker and Jammer beside Ringleader hit harder'}],
      used: () => { S().muteP = Math.max(S().muteP, 6); },
    },
    // play_card -> fires when played
    gag: {
      name: 'Gag',
      text: 'Each time the hero steps onto a potion, food, armor or cloak tile, his active item goes off for 3 steps.',
      note: 'With the active off, Mimic, Lurker and Jammer beside Ringleader hit harder. Use your active before you heal, or kill Gag.',
      interacts: [
        {with: 'ringleader', short: 'active off: Ringleader +3', reason: 'switches the active off, so Mimic, Lurker and Jammer beside Ringleader hit harder'},
        {with: 'jammer', short: 'active off: tools turn', reason: 'switches the active off, so Jammer turns the tools against the hero'}],
      step: (c, k, to) => { if (T(to) && SUPPLY.includes(T(to).kind)) S().muteA = Math.max(S().muteA, 3); },
    },
    // copy -> fires when activated
    mimicker: {
      name: 'Mimic',
      text: 'While the hero\'s passive item is off, its fists are the hero\'s fists.',
      note: 'Hush, Saboteur and Informer switch the passive off; Ringleader adds to it. Fight it while your passive is on.',
      interacts: [
        {with: 'ringleader', short: '+3 on the copied fists', reason: 'Ringleader makes Mimic\'s copied fists hit harder'},
        {with: 'informer', short: 'passive off: copies fists', reason: 'Informer switches the passive off, so Mimic hits with the hero\'s fists'}],
      str: (i, s, t) => (E.passiveOn() ? s : s - t.str + E.fists()),
    },
    // summon -> counts created of card
    fence: {
      name: 'Fence',
      text: 'While Fence stands, every 4th refill is a Ringleader or a Lurker.',
      note: 'It brings more Ringleaders and Lurkers. Kill it early.',
      interacts: [
        {with: 'ringleader', short: 'brings Ringleaders', reason: 'brings Ringleaders onto the board'},
        {with: 'lurker', short: 'brings Lurkers', reason: 'brings Lurkers onto the board'}],
      names: i => { const t = T(i); t.k = (t.k || 0) + 1; const k = E.config().pool.filter(x => x === 'ringleader' || x === 'lurker'); return t.k % 4 === 0 && k.length ? k : undefined; },
    },
    // kill -> fires when leaves_play
    lurker: {
      name: 'Lurker',
      text: 'When a monster touching Lurker is killed, Lurker hits the hero for 1.',
      note: 'Fence fills its sides; Shadow may copy it. Kill it before its neighbours.',
      interacts: [
        {with: 'fence', short: 'more neighbours', reason: 'Fence\'s Thieves give Lurker more neighbours to avenge'},
        {with: 'ringleader', short: '+1 fist', reason: 'Ringleader makes Lurker\'s hit bigger when the hero\'s items are off'}],
      any: (c, o, at) => { if (near(o).includes(at)) E.strike(c, o, 1); },
    },
    // copy -> counts created of unit
    jammer: {
      name: 'Jammer',
      text: 'While the hero\'s active item is off or used, a fireball, knife, lightning, keg or dynamite tile touching Jammer hurts him for 1 instead of hitting the monsters.',
      note: 'Gag switches the active off, and a used active counts too; then he must fight Mimic and Lurker\'s neighbours by hand. Use the tools beside it before your active.',
      interacts: [
        {with: 'mimicker', short: 'no tools: fight Mimic by hand', reason: 'turns the tools, so the hero must fight Mimic with his own fists'},
        {with: 'lurker', short: 'no tools: kill beside Lurker', reason: 'turns the tools, so the hero kills Lurker\'s neighbours by hand next to it'}],
      jam: (o, at, kind) => TOOLS.includes(kind) && (!E.activeOn() || S().used),
    },
    // create -> fires when countdown_done
    shadow: {
      name: 'Shadow',
      text: 'After 5 steps on the board, Shadow takes the fists and the trick of the strongest monster touching it.',
      note: 'Copying Ringleader or Lurker doubles them. Kill it within 5 steps.',
      interacts: [
        {with: 'ringleader', short: 'becomes a second Ringleader', reason: 'copying Ringleader makes more Thieves hit harder'},
        {with: 'lurker', short: 'becomes a second Lurker', reason: 'copying Lurker makes a second monster that hits when its neighbours die'}],
      copy: i => T(i).cp,
      tick: (c, i) => {
        const t = T(i); if (t.cp || t.age < 5) return;
        let best = -1, from = -1;
        for (const j of near(i)) if (mon(j) && T(j).kind !== 'shadow' && E.strengthOf(j) > best) { best = E.strengthOf(j); from = j; }
        if (from >= 0) { t.cp = E.ab(from); t.str = T(from).str; t.sb = T(from).sb; }
      },
    },
    // kill -> fires when played
    saboteur: {
      name: 'Saboteur',
      text: 'When the hero steps onto a gold tile touching Saboteur, his passive item goes off for 3 steps.',
      note: 'With the passive off, Mimic, Lurker and Jammer beside Ringleader hit harder. Leave the gold beside it.',
      interacts: [
        {with: 'ringleader', short: 'passive off: Ringleader +3', reason: 'switches the passive off, so Mimic, Lurker and Jammer beside Ringleader hit harder'}],
      step: (c, k, to) => { if (T(to) && T(to).kind === 'gold' && near(k).includes(to)) S().muteP = Math.max(S().muteP, 3); },
    },
    // give_ability -> fires when played
    ringleader: {
      name: 'Ringleader',
      text: 'While the hero\'s passive item is off, or his active item is off or used, Mimic, Lurker and Jammer touching Ringleader hit 3 harder.',
      note: 'Hush, Gag, Saboteur and Informer switch his items off. Kill it before they do.',
      interacts: [
        {with: 'lurker', short: '+3 fists', reason: 'makes Lurker hit harder in a fight'},
        {with: 'mimicker', short: '+3 fists', reason: 'makes Mimic hit harder'}],
      aura: (i, o) => (quiet() && ['mimicker', 'lurker', 'jammer'].includes(T(i).kind) ? 3 : 0),
    },
    // play_card -> counts moves
    informer: {
      name: 'Informer',
      text: 'While the hero touches Informer, his passive item is off.',
      note: 'With the passive off, Mimic, Lurker and Jammer beside Ringleader hit harder. Do not stand beside it.',
      interacts: [
        {with: 'ringleader', short: 'passive off: Ringleader +3', reason: 'switches the passive off, so Mimic, Lurker and Jammer beside Ringleader hit harder'},
        {with: 'mimicker', short: 'passive off: Mimic copies', reason: 'switches the passive off, so Mimic hits with the hero\'s fists'}],
      muteP: j => touchesHero(j),
    },
  };
};
