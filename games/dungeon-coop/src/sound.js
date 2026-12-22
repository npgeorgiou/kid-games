'use strict';
// SECTION: SOUND -- short sounds made here until the owner gives files; one volume each. Clicks play at the level shared by every game (docs/sounds.md).
const CLICK = .5 * .512;
const Sound = (() => {
  let ctx = null, on = true, out = null;
  const ready = () => { if (!ctx) { ctx = new (window.AudioContext || window.webkitAudioContext)(); out = ctx.createGain(); out.gain.value = .5; out.connect(ctx.destination); } if (ctx.state === 'suspended') ctx.resume(); return ctx; };
  const env = (v, at, len, attack = .005) => { const g = ctx.createGain(); g.gain.setValueAtTime(0, at); g.gain.linearRampToValueAtTime(v, at + attack); g.gain.exponentialRampToValueAtTime(.0001, at + len); g.connect(out); return g; };
  const tone = (f, len, v, {to = f, type = 'sine', wait = 0, attack} = {}) => { const t = ctx.currentTime + wait, o = ctx.createOscillator(); o.type = type; o.frequency.setValueAtTime(f, t); o.frequency.exponentialRampToValueAtTime(to, t + len); o.connect(env(v, t, len, attack)); o.start(t); o.stop(t + len); };
  const noise = (len, v, f, {q = 1, to = f, type = 'bandpass', wait = 0, attack} = {}) => { const t = ctx.currentTime + wait, n = ctx.createBufferSource(), b = ctx.createBuffer(1, ctx.sampleRate * len, ctx.sampleRate), d = b.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1; n.buffer = b; const l = ctx.createBiquadFilter(); l.type = type; l.Q.value = q; l.frequency.setValueAtTime(f, t); l.frequency.exponentialRampToValueAtTime(to, t + len); n.connect(l); l.connect(env(v, t, len, attack)); n.start(t); };
  const bell = (f, v, wait = 0) => { tone(f, 1.1, v, {wait}); tone(f * 2.4, .6, v * .35, {wait}); };
  const MADE = {
    click: () => { tone(420, .07, CLICK, {to: 300, type: 'triangle'}); noise(.03, CLICK * .5, 1800); },
    hit: () => { tone(150, .16, .7, {to: 60, type: 'triangle'}); noise(.1, .5, 700, {to: 250}); },
    crit: () => { tone(180, .3, .8, {to: 45, type: 'triangle'}); noise(.22, .7, 1200, {to: 200}); bell(880, .15, .03); },
    blocked: () => { tone(520, .18, .3, {to: 480, type: 'triangle'}); tone(1340, .3, .12); },
    swing: () => noise(.16, .22, 500, {to: 1600, attack: .05}),
    heal: () => [523, 659, 784].forEach((f, i) => bell(f, .16, i * .07)),
    good: () => [392, 587].forEach((f, i) => tone(f, .28, .22, {wait: i * .08, type: 'triangle'})),
    bad: () => [330, 233].forEach((f, i) => tone(f, .3, .22, {wait: i * .09, type: 'triangle'})),
    burn: () => noise(.5, .3, 900, {to: 380, attack: .08}),
    stun: () => [700, 620, 700, 620].forEach((f, i) => tone(f, .12, .16, {wait: i * .09})),
    step: () => { noise(.06, .3, 260); noise(.06, .25, 220, {wait: .12}); },
    fall: () => { tone(220, .5, .4, {to: 55, type: 'triangle'}); noise(.2, .4, 200, {wait: .3}); },
    coin: () => { bell(1480, .12); bell(1980, .1, .05); },
    round: () => { tone(98, .5, .3, {type: 'triangle'}); tone(98, .5, .3, {type: 'triangle', wait: .18}); },
    open: () => { noise(.25, .3, 300, {to: 900, attack: .1}); bell(784, .12, .2); },
    fire: () => { noise(1.4, .5, 300, {to: 900, attack: .3}); [262, 330, 392, 523].forEach((f, i) => bell(f, .16, .3 + i * .16)); },
    won: () => [392, 494, 587, 784].forEach((f, i) => bell(f, .2, i * .13)),
    lost: () => [330, 294, 247, 196].forEach((f, i) => tone(f, .5, .2, {wait: i * .22, type: 'triangle'})),
    no: () => tone(180, .14, .25, {to: 140, type: 'triangle'}),
  };
  return {play(name) { if (!on) return; try { ready(); MADE[name](); } catch (e) { /* no sound card: the pictures tell it too */ } }, get on() { return on; }, set on(v) { on = v; }, names: Object.keys(MADE)};
})();
