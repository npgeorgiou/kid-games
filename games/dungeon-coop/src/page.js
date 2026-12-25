'use strict';
// SECTION: PAGE -- what is on the screen. 1. rules.js decides, this shows. 2. A screen is built whole by its function (showMap, showTown, runRoom). 3. A fight is shown from what fight.c says happened, one happening after the other.
const stage = document.getElementById('stage'), SPEED = Number(new URLSearchParams(location.hash.slice(1)).get('speed')) || 1, SAVE = 'fryktories', SURE_MS = 6000, HOLD_MS = 550, GATE_MS = 1500;
const FIGHT_PACE = 1.9;   // how much longer everything takes in a fight, so that each action can be followed
let pace = 1;
const wait = ms => new Promise(r => setTimeout(r, ms * pace / SPEED));
const el = (cls, html = '', style = {}, tag = 'div') => { const e = document.createElement(tag); e.className = cls; e.innerHTML = html; for (const k in style) e.style[k] = typeof style[k] === 'number' && /^(left|top|width|height)$/.test(k) ? style[k] + 'px' : style[k]; return e; };
const icon = name => ICONS[name];
const at = (left, top, width, height) => ({position: 'absolute', left, top, ...(width ? {width} : {}), ...(height ? {height} : {})});
const glide = (e, frames, ms, easing = 'cubic-bezier(.35,0,.25,1)') => e.animate(frames, {duration: ms * pace / SPEED, easing}).finished.catch(() => {});
const effect = (name, x, y, size = 230, ms = 480) => FX.play(screen, EFFECTS[name][0], EFFECTS[name][1], x, y, size, ms * pace / SPEED);
let screen = null, F = null, C = null, S = null, E = null, chosen = 0, stand = 1, busy = 0;   // screen shown, fight, campaign, save, expedition, beacon and place chosen in town
const fit = () => { const k = Math.min(innerWidth / 1600, innerHeight / 900); stage.style.transform = `translate(${(innerWidth - 1600 * k) / 2}px,${(innerHeight - 900 * k) / 2}px) scale(${k})`; };
addEventListener('resize', fit); fit();
const keep = () => { try { localStorage.setItem(SAVE, JSON.stringify(S)); } catch (e) { /* no storage: the game still plays */ } };
const load = () => { try { const s = JSON.parse(localStorage.getItem(SAVE)); return s && s.heroes ? {...C.fresh(), ...s} : C.fresh(); } catch (e) { return C.fresh(); } };
function newScreen(name, html = '') { card(); pace = 1; if (screen) screen.remove(); screen = el('screen ' + name, html); stage.append(screen); glide(screen, [{opacity: .4}, {opacity: 1}], 260); return screen; }

// SECTION: TOUCH -- a tap answers when the finger touches; a button held longer shows what it does; a tap on a character opens its card until the next tap
function touch(e, tap, about) {
  e.addEventListener('pointerdown', ev => { if (!ev.isPrimary || ev.button) return; ev.preventDefault(); fullScreen();
    if (about) { const t = setTimeout(() => e.isConnected && card(about(), e), HOLD_MS); const end = () => { clearTimeout(t); setTimeout(card, 0); removeEventListener('pointerup', end); removeEventListener('pointercancel', end); }; addEventListener('pointerup', end); addEventListener('pointercancel', end); }
    if (tap) { e.classList.add('pressed'); setTimeout(() => e.classList.remove('pressed'), 140); tap(ev); } });
  return e;
}
addEventListener('contextmenu', e => e.preventDefault());
const fullScreen = () => { if (!document.fullscreenElement && !location.hash) document.documentElement.requestFullscreen?.().catch(() => {}); };
let cardOf = null;
function card(html, by) {
  document.getElementById('card')?.remove(); cardOf = null; if (typeof html !== 'string') return;
  const c = el('board', html); c.id = 'card'; stage.append(c); cardOf = by; const s = stage.getBoundingClientRect(), b = by.getBoundingClientRect(), left = b.left + b.width / 2 < s.left + s.width / 2;
  c.style.left = (left ? 900 : 60) + 'px'; c.style.top = '40px';
}
addEventListener('pointerdown', e => { const was = cardOf; if (was) { card(); if (was.contains(e.target)) e.stopPropagation(); } }, true);
const key = (cls, ic, box, tap, about) => { const b = el('key ' + cls, icon(ic), box, 'button'); touch(b, tap && (() => { if (b.classList.contains('off')) return Sound.play('no'); Sound.play('click'); tap(b); }), about); return b; };
// leaving asks once: the first press turns the button into a tick, the second leaves
function sureKey(ic, box, act) { let sure = 0; const b = key('', ic, box, () => { if (sure) { clearTimeout(sure); return act(); } b.classList.add('sure'); b.innerHTML = icon('8-ui/tick'); sure = setTimeout(() => { sure = 0; b.classList.remove('sure'); b.innerHTML = icon(ic); }, SURE_MS); }); return b; }
const soundKey = () => { const face = () => icon(Sound.on ? '9-media/volume' : '9-media/mute'), b = key('', '9-media/volume', at(1482, 36, 82, 82), () => { Sound.on = !Sound.on; b.innerHTML = face(); }); b.innerHTML = face(); return b; };

// SECTION: CARDS -- what a character's card says
const aboutAbility = (a, side) => `<p>${ranks(a, side)} <b>${title(a.name)}</b><br>${does(a)}</p>`;
const aboutUnit = (u, now = []) => `<h2>${u.name}</h2>` + u.abilities.map(a => aboutAbility(a, u.side)).join('') + (now.length ? '<p class="now"><b>Now:</b> ' + now.join('; ') + '.</p>' : '');
const signed = n => (n < 0 ? '−' : '+') + Math.abs(n);
const aboutNumbers = stats => stats.map((n, k) => n ? (k === 1 ? 'Acts ' + (n > 0 ? 'sooner' : 'later') : k === 3 ? `Takes −${n} from every hit` : signed(n) + ' ' + MORE[k]) : '').filter(Boolean);
const aboutPair = i => PAIRS.filter(p => p.items.includes(i.name)).map(p => `With the ${p.items.find(n => n !== i.name)}, both heroes: ${aboutNumbers(p.stats).join(', ')}`);
const itemWords = i => [...aboutNumbers(i.stats), ...i.hooks.map((h, k) => h.length ? WHEN[k] + ': ' + h.map(e => (e[0] === 5 ? 'the other: ' : WHOSE[e[0]]) + say(e)).join('; ') : '').filter(Boolean), ...aboutPair(i)].join('. ') + '.';
const aboutItem = i => `<h2>${i.name}</h2><p>${itemWords(i)}</p>`;
const aboutPack = p => `<h2>${p.name}</h2><p>${p.says}</p>`;
const aboutRoom = r => [RULES[r.place] && `<b>${RULES[r.place].name}.</b> ${RULES[r.place].says}`, ...r.danger.map(d => `<b class="danger">${DANGERS[d].name}:</b> ${DANGERS[d].says}.`)].filter(Boolean);
// from where it works and whom it reaches, as places in the two lines
function ranks(a, side = 'hero') {
  const on = ON[a.on], foe = on === 'foe' || on === 'foes', dots = (n, mask, cls, turn) => { let s = Array.from({length: n}, (_, i) => `<i class="${mask >> i & 1 ? cls : ''}"></i>`); if (turn) s.reverse(); return s.join(''); }, hero = side === 'hero';
  const own = dots(hero ? 2 : 4, a.from, 'from', hero), reach = on === 'me' ? '' : dots(foe === hero ? 4 : 2, on === 'foe' || on === 'own' || on === 'friend' ? a.reach : 15, foe ? 'foe' : 'own', foe !== hero);
  const many = a.all || ['foes', 'friends', 'team'].includes(on) ? ' all' : '';
  return `<span class="ranks${many}">${hero || !foe ? own + (reach && '<u></u>') + reach : reach + '<u></u>' + own}</span>`;
}

// SECTION: COINS -- shown as coins: piles of five, a bag for every ten
const BAG = `<svg width="44" height="54" viewBox="-32 -24 62 84">${HELD.sack()}<circle cx="0" cy="26" r="11" fill="#f0c040" stroke="${INK}" stroke-width="3"/></svg>`;
function purse(n, box) { const p = el('purse', '', {position: 'absolute', ...box}); let x = 0; for (let i = 0; i < Math.floor(n / 10); i++, x += i >= 6 ? 22 : 40) p.append(el('', BAG, {position: 'absolute', left: x, top: 0})); if (n >= 10) x += 12; for (let i = 0; i < n % 10; i++) p.append(el('coin', '', at(x + (i > 4 ? 36 : 0), 26 - (i % 5) * 9))); return p; }

// SECTION: MAP -- the chain of fires; a tap on a tower opens the town to prepare for it
function showMap(lighting) {
  newScreen('map', chainMap()); E = null; keep(); const lit = lighting ? lighting.from : S.lit, towers = [];
  FIRES.forEach((p, i) => { const open = i <= Math.max(S.lit, S.open), t = el('fire' + (i === lit && !lighting ? ' next' : open || lighting ? '' : ' far'), fireTower(i < lit), at(p[0] - 80, p[1] - 150), 'button'); t.dataset.beacon = i;
    touch(t, () => { if (busy || !open) return Sound.play('no'); Sound.play('click'); chosen = i; showTown(); }, () => `<h2>${BEACONS[i].name}</h2>`); for (let k = 0; k < (S.flames[i] || 0); k++) t.append(el('ember', '', at(48 + k * 24, 190))); towers.push(t); screen.append(t); });
  if (S.lit >= 9 && !lighting) { const road = key('go', '8-ui/arrow-right-03', at(560, 772, 480, 92), () => { chosen = LONG_ROAD; showTown(); }); road.dataset.road = 1; road.innerHTML += `<span>The long road${S.far ? ': farthest room ' + S.far : ''}</span>`; screen.append(road); }
  if (S.road && !lighting) { const on = key('go', '6-buildings/torch', at(60, 772, 440, 92), () => { E = C.goOn(S); runRoom(); }); on.dataset.on = 1; on.innerHTML += '<span>Go on from here</span>'; screen.append(on); }
  screen.append(soundKey(), grownUp());
  screen.append(sureKey('8-ui/arrow-left-03', at(36, 36, 82, 82), () => { location.href = '../../index.html'; }));
  return towers;
}
// the grown-up's corner: held for a while it opens every beacon and hero, or starts over
function grownUp() {
  const b = el('key', icon('8-ui/lock'), {...at(1482, 772, 82, 82), opacity: .55}, 'button'); let t = 0;
  b.addEventListener('pointerdown', e => { e.preventDefault(); t = setTimeout(() => { const v = el('', '', {}); v.id = 'veil'; v.style.pointerEvents = 'auto'; const p = el('board', '', {...at(520, 300, 560, 260), zIndex: 21});
    p.append(key('', '8-ui/unlock', at(50, 65, 130, 130), () => { S.open = 8; S.heroes = DATA.units.filter(u => u.side === 'hero').map(u => u.name); keep(); showMap(); }), sureKey('8-ui/restore', at(215, 65, 130, 130), () => { S = C.fresh(); keep(); showMap(); }), key('', '8-ui/cross', at(380, 65, 130, 130), () => showMap())); screen.append(v, p); }, GATE_MS / SPEED); });
  for (const n of ['pointerup', 'pointerleave', 'pointercancel']) b.addEventListener(n, () => clearTimeout(t));
  return b;
}
async function lightChain(from, hero, coins) {   // the new fire answers the ones before it, then the hero it brings comes in
  busy = 1; const towers = showMap({from}); await wait(500);
  for (let i = from ? from - 1 : 0; i <= from; i++) { const [x, y] = FIRES[i]; if (i === from) { towers[i].innerHTML = fireTower(true); Sound.play('fire'); effect('fire', x, y - 90, 260, 700); await glide(towers[i], [{transform: 'scale(1)'}, {transform: 'scale(1.25)'}, {transform: 'scale(1)'}], 700); } else await glide(towers[i], [{transform: 'scale(1)'}, {transform: 'scale(1.12)'}, {transform: 'scale(1)'}], 350); }
  if (coins) { screen.append(el('board hint', `The flames you still carried bring ${coins} coins.`, at(400, 36, 800, 70))); Sound.play('coin'); await wait(900); }
  if (from === 8) { for (let k = 0; k < 2; k++) for (let i = 0; i < 9; i++) { effect('crit', FIRES[i][0], FIRES[i][1] - 130, 240, 600); Sound.play('coin'); await wait(150); } Sound.play('won'); }
  if (hero) { const v = el(''); v.id = 'veil'; const u = el('', figure(hero), {...at(600, 180, 400, 480), zIndex: 21}); screen.append(v, u); Sound.play('won'); effect('crit', 800, 430, 620, 800); await glide(u, [{transform: 'translateX(-500px)', opacity: 0}, {transform: 'none', opacity: 1}], 700); await wait(1500); await glide(u, [{transform: 'none', opacity: 1}, {transform: 'translate(-560px,260px) scale(.2)', opacity: .4}], 600); }
  busy = 0; showMap();
}

// SECTION: TOWN -- the fortress Loulon: who goes, in which place, what he carries, what he learns
const kindOf = h => DATA.units[C.kind(h)];
let tip = '';   // what was tapped last in the town, in words
const COIN = '<span class="coin"></span>';
const NOUN = {hit: 'damage', pierce: 'damage', bash: 'damage', burn: 'damage', doom: 'damage', infight: 'damage', strong: 'damage', next: 'damage', answer: 'damage', heal: 'healing', regen: 'healing', block: 'shield', ward: 'hit', soft: 'damage', weak: 'weaker', hard: 'tougher'};
function gain(h, w) {   // what a lesson that makes it stronger adds, read from the hero before and after it
  const t = C.levels(S, h), was = strengthOf(h).abilities[w], next = {...S, trained: {...S.trained, [h]: {...t, ability: t.ability.map((n, i) => n + (i === w))}}}, will = C.units(next)[C.kind(h)].abilities[w];
  const k = will.effects.findIndex((e, i) => !was.effects[i] || e[2] !== was.effects[i][2]), e = will.effects[k], more = e[2] - (was.effects[k] ? was.effects[k][2] : 0);
  return '+' + more + ' ' + (NOUN[VERBS[e[1]]] || 'effect');
}
const strengthOf = h => C.units(S)[C.kind(h)];
function showTown() {
  newScreen('town', place('tower')); screen.append(el('', '', {...at(0, 0, 1600, 900), background: 'rgba(77,17,25,.28)'})); tip = '<b>Choose who goes.</b> Tap a place, then a hero. Tap an item to give it to him.'; if (!S.market) C.restock(S); let page = 0;
  const back = screen.innerHTML, redo = () => { keep(); const old = screen; screen = el('screen town', back); fill(); old.replaceWith(screen); };
  const lesson = (i, w, box) => { const h = S.party[i], p = C.price(S, h, w), b = key('train' + (p && S.coins >= p ? '' : ' off'), '1-game/heart', box, () => { stand = i; choice(h, w, p); });
    b.dataset.train = w; b.innerHTML = p ? `<b>Lesson</b><span class="cost">${p}${COIN}</span><small>${C.taught(S, h, w)} of ${MOST} bought</small>` : '<b>All learnt</b>'; return b; };
  const choice = (h, w, p) => {   // a lesson: the ability gets stronger, or learns its trick
    const a = strengthOf(h).abilities[w], v = el(''), b = el('board', `<h2>${h}: ${title(a.name)}</h2><p>${does(a)}</p>`, {...at(330, 200, 940, 440), zIndex: 21}); v.id = 'veil'; v.style.pointerEvents = 'auto'; b.classList.add('lesson');
    const way = (trick, x, name, words) => { const k = key('way', trick ? '12-misc/five-pointed-star' : '8-ui/arrow-up-02', at(x, 200, 350, 200), () => { C.train(S, h, w, trick); Sound.play('good'); tip = `<b>${title(a.name)}</b> is better now.`; redo(); }); k.dataset.way = trick ? 'trick' : 'ability'; k.innerHTML += `<b>${name}</b><span>${words}</span>`; return k; };
    b.append(way(false, 30, 'Stronger', gain(h, w))); if (!C.levels(S, h).trick[w]) b.append(way(true, 400, 'New trick', 'also: ' + clauses(effects(TRICKS[h][w])))); b.append(key('', '8-ui/cross', at(780, 230, 120, 120), () => redo())); screen.append(v, b); };
  const fill = () => {
    screen.append(key('', '8-ui/arrow-left-03', at(36, 36, 82, 82), () => showMap()), soundKey());
    [1, 0].forEach((i, col) => { const h = S.party[i], u = strengthOf(h), x = 132 + col * 386, b = el('board' + (stand === i ? ' lit' : ''), '', at(x, 24, 376, 676)); b.dataset.stand = i;
      const pic = el('', figure(h), at(24, 6, 107, 128), 'button'); touch(pic, () => { Sound.play('click'); stand = i; redo(); }); b.append(pic, el('who2', `<b>${h}</b><br>${i ? 'stands behind' : 'stands in front'}`, at(166, 34, 200, 80)));
      u.abilities.forEach((a, k) => b.append(el('row', `<div class="ic">${icon(a.icon)}</div><div class="tx">${ranks(a)}<b>${title(a.name)}</b><br>${does(a)}</div>`, at(8, 138 + k * 145, 352, 139)), lesson(i, k, at(258, 154 + k * 145, 98, 102))));
      for (let k = 0; k < SLOTS; k++) { const it = (S.worn[h] || [])[k], q = el('slot' + (it != null ? ' full' : ''), it != null ? icon(DATA.items[it].icon) : '', at(38 + k * 102, 576, 86, 82), 'button'); q.dataset.slot = k; touch(q, () => { stand = i; if (it != null) { C.bare(S, h, k); tip = aboutItem(DATA.items[it]); Sound.play('click'); } redo(); }); b.append(q); }
      screen.append(b); });
    screen.append(key('', '8-ui/change', at(466, 584, 84, 66), () => { S.party.reverse(); stand = 1 - stand; redo(); }));
    const roster = el('board', '', at(912, 130, 654, 246)); DATA.units.filter(u => u.side === 'hero').forEach((u, n) => { const have = S.heroes.includes(u.name), b = el('head', portrait(u.name), {...at(14 + n % 6 * 104, 14 + Math.floor(n / 6) * 110, 98, 98), ...(have ? {} : {filter: 'brightness(.12)', borderColor: '#2b1712'}), ...(S.party.includes(u.name) ? {boxShadow: '0 0 0 6px #e8742c'} : {})}, 'button'); b.dataset.hero = u.name;
      touch(b, () => { if (!have) { Sound.play('no'); tip = '<b>Not here yet.</b> Each new fire brings one hero.'; return redo(); } Sound.play('click'); const o = S.party.indexOf(u.name); if (o === 1 - stand) S.party.reverse(); else S.party[stand] = u.name; tip = `<b>${u.name}</b> ${stand ? 'stands behind' : 'stands in front'}.`; redo(); }); roster.append(b); }); screen.append(roster);
    const shelf = el('board', '', at(912, 392, 654, 308)), owner = i => Object.keys(S.worn).find(h => S.worn[h].includes(i)), all = S.items.slice().sort((a, b) => !!owner(a) - !!owner(b)), full = all.length > 24 ? 23 : 24, pages = Math.ceil(all.length / full); page %= pages;
    const cell = n => at(12 + n % 8 * 78, 14 + Math.floor(n / 8) * 92, 74, 80);
    all.slice(page * full, (page + 1) * full).forEach((i, n) => { const by = owner(i), b = el('slot' + (by ? '' : ' full'), icon(DATA.items[i].icon), {...cell(n), ...(by ? {opacity: .45} : {})}, 'button'); b.dataset.item = i;
      touch(b, () => { const h = S.party[stand], w = S.worn[h] || [], free = [0, 1, 2].find(k => w[k] == null); tip = aboutItem(DATA.items[i]); if (free == null || by === h) Sound.play('no'); else { C.wear(S, h, free, i); Sound.play('click'); } redo(); }); shelf.append(b); });
    if (pages > 1) shelf.append(key('', '8-ui/arrow-right-03', cell(23), () => { page++; redo(); })); screen.append(shelf);
    screen.append(el('board', '', at(132, 716, 330, 124)), purse(S.coins % 10 + Math.min(S.coins - S.coins % 10, 50), at(150, 756)), el('count', S.coins + COIN, at(372, 750, 90, 60)), el('board tip', tip, at(476, 716, 560, 124)));
    const shop = key('shop', '6-buildings/shop', at(1050, 716, 146, 124), () => { keep(); showMarket(); }); shop.innerHTML += '<b>Market</b>'; screen.append(shop);
    const go = key('go', '6-buildings/torch', at(1210, 716, 356, 124), () => { E = C.setOut(S, chosen); runRoom(); }); go.innerHTML += `<span>Go to ${chosen === LONG_ROAD ? 'the long road' : BEACONS[chosen].name}</span>`; screen.append(go); };
  fill();
}
function showMarket() {   // the traders outside the gate: other goods after every expedition
  newScreen('town', place('city')); const redo = () => { keep(); showMarket(); };
  screen.append(key('', '8-ui/arrow-left-03', at(36, 36, 82, 82), () => showTown()), soundKey(), el('board count', S.coins + COIN, {...at(700, 36, 200, 82), textAlign: 'center', paddingTop: '14px'}));
  const ware = (what, k, box, thing, words, price, can) => { const b = key('ware' + (thing && S.coins >= price && can ? '' : ' off'), thing ? thing.icon : '8-ui/tick', box, () => { if (C.buy(S, what, k)) { Sound.play('coin'); redo(); } }); b.dataset.ware = what + k; b.innerHTML = thing ? `${icon(thing.icon)}<div><b>${thing.name}</b> <span class="cost">${price}${COIN}</span><p>${words}</p></div>` : '<b>Sold</b>'; screen.append(b); };
  S.market.items.forEach((i, k) => ware('items', k, at(60 + k * 500, 150, 480, 270), DATA.items[i], i == null ? '' : itemWords(DATA.items[i]), MARKET.item, true));
  S.market.pack.forEach((i, k) => ware('pack', k, at(60 + k * 500, 440, 480, 190), PACK[i], i == null ? '' : PACK[i].says, MARKET.supply, S.pack.length < SATCHEL));
  const bag = el('board', '<h2>Your satchel</h2><p>One thing from it can be used before each fight.</p>', at(60, 660, 1480, 190)); bag.classList.add('bag'); for (let k = 0; k < SATCHEL; k++) { const p = PACK[S.pack[k]], q = el('slot' + (p ? ' full' : ''), p ? icon(p.icon) : '', at(660 + k * 200, 40, 110, 100)); if (p) touch(q, null, () => aboutPack(p)); bag.append(q); } screen.append(bag);
}

// SECTION: ROOM -- fight, then find something, then the next door
const FEET = 338, HEROES_AT = [395, 160], ENEMIES_AT = [680, 900, 1120, 1340], spot = (side, r) => (side ? ENEMIES_AT : HEROES_AT)[r];
let units = new Map(), strength = [];   // who stands on the screen, and how strong each kind is in this room
const uid = (side, id) => side + ':' + id, unitAt = (side, r) => [...units.values()].find(u => u.side === side && u.rank === r);
function addUnit(side, id, kind, r) {
  const name = DATA.units[kind].name, e = el('unit ' + (side ? 'enemy' : 'hero'), `<div class="ground"></div><div class="body">${figure(name)}</div><div class="life"><i></i></div><div class="states"></div><div class="dots"></div>`, {transform: `translate(${spot(side, r)}px,${FEET}px)`});
  const u = {side, id, kind, name, rank: r, e, body: e.querySelector('.body'), bar: e.querySelector('.life i'), states: e.querySelector('.states'), arm: e.querySelector('.arm')}; e.dataset.unit = name; e.dataset.rank = r + 1;
  touch(e, () => { if (u.tap) return u.tap(); Sound.play('click'); card(aboutUnit(strength[kind], u.now), e); }); units.set(uid(side, id), u); screen.append(e); return u;
}
const setLife = (u, life) => { u.life = life; u.bar.style.width = 100 * life / u.max + '%'; };
const place2 = (u, r) => { u.rank = r; u.e.dataset.rank = r + 1; u.e.style.transform = `translate(${spot(u.side, r)}px,${FEET}px)`; };
// the states under a character, in words: [good for him?, what is written, how it is explained on his card]
const T = (v, u) => u.states[v] || [0, 0];
const SIGNS = {watch: [1, n => 'Watches: ' + n], wide: [1, () => 'Next hit: all'], burn: [0, n => 'Burning ' + n], regen: [1, n => 'Healing ' + n], strong: [1, n => 'Damage +' + n], weak: [0, n => 'Damage −' + n], next: [1, n => 'Next hit +' + n], hard: [1, n => 'Takes −' + n], soft: [0, n => 'Takes +' + n], mark: [0, () => 'Marked'], guard: [1, () => 'Protected'], taunt: [1, () => 'Hit first'], answer: [1, n => 'Hits back ' + n], root: [0, () => 'Cannot move'], hide: [1, () => 'Hidden'], late: [0, () => 'Acts last'], soon: [1, () => 'Acts first'], stun: [0, () => 'Loses turn'], block: [1, n => 'Shield ' + n], save: [1, () => 'Survives once'], ward: [1, n => 'No harm ×' + n], doom: [0, n => 'Blow falls ' + n]};
const ALONE = ['wide', 'mark', 'guard', 'taunt', 'root', 'hide', 'late', 'soon'];   // these have only a time, no amount
function sync(state) {   // everything as the fight says it stands now
  const seen = new Set();
  for (const side of state.sides) for (const x of side) { const k = uid(x.side, x.id); seen.add(k); const u = units.get(k) || addUnit(x.side, x.id, x.kind, x.rank); u.max = x.max; setLife(u, x.life); if (u.rank !== x.rank) place2(u, x.rank);
    const on = ['stun', 'next', 'block', 'save', 'ward', 'doom'].filter(n => x[n] > 0).map(n => [n, x[n], x.doomt]).concat(Object.entries(x.states).map(([n, v]) => [n, ...v]));
    const html = on.map(([n, v]) => `<span class="${SIGNS[n][0] ? 'good' : 'bad'}" data-sign="${n}">${SIGNS[n][1](v)}</span>`).join(''); if (u.html !== html) u.states.innerHTML = u.html = html;
    u.wide = !!x.states.wide; u.now = on.map(([n, v, t]) => ALONE.includes(n) ? SAYS[n](t) : SAYS[n](v, t)); }
  for (const [k, u] of units) if (!seen.has(k)) { u.e.remove(); units.delete(k); }
  showRound(state.round); const line = F.order(); for (const u of units.values()) { const n = line.findIndex(x => x.side === u.side && x.id === u.id) + 1; u.e.querySelector('.dots').innerHTML = '<i></i>'.repeat(n); }   // one dot acts next, two after him, and so on; none has acted
}
// the round, as small flames that go out: while one still burns, a win is swift and brings coins; near the end the night is announced
function showRound(n) { let r = screen.querySelector('.round'); if (!r) screen.append(r = el('round', '', at(36, 134, 250, 60))); if (r.n === n) return; r.n = n; r.innerHTML = `<b>Round ${n}</b>` + (n <= SWIFT ? '<i></i>'.repeat(SWIFT + 1 - n) : n > DUSK - 10 ? `<br>Night falls after ${DUSK}` : ''); r.dataset.round = n; }
const SHOWN = {burn: ['fire', 'burn'], regen: ['heal', 'good'], strong: ['strong', 'good'], next: ['strong', 'good'], weak: ['weak', 'bad'], hard: ['shield', 'good'], soft: ['weak', 'bad'], mark: ['stun', 'bad'], stun: ['stun', 'stun'], guard: ['shield', 'good'], taunt: ['strong', 'good'], answer: ['shield', 'good'], root: ['drop', 'bad'], hide: ['swirl', 'good'], block: ['shield', 'good'], late: ['swirl', 'bad'], soon: ['swirl', 'good'], save: ['heal', 'good'], cure: ['heal', 'heal'], strip: ['weak', 'bad'], steal: ['dark', 'bad'], share: ['strong', 'good'], doom: ['dark', 'bad'], ward: ['shield', 'good'], watch: ['strong', 'good'], wide: ['strong', 'good'], burst: ['fire', 'burn']};
function float(u, text, cls = '') {   // a number or a word that rises from a character
  const late = Math.max(0, (u.free || 0) - performance.now()), gap = 330 * pace / SPEED; u.free = performance.now() + late + gap;
  setTimeout(() => { if (!u.e.isConnected) return; const f = el('float ' + cls, text, at(spot(u.side, u.rank) - 35, FEET + 40, 300, 80)); screen.append(f); glide(f, [{transform: 'translateY(30px) scale(.6)', opacity: 0}, {transform: 'translateY(0) scale(1.15)', opacity: 1, offset: .18}, {transform: 'translateY(-14px) scale(1)', opacity: 1, offset: .75}, {transform: 'translateY(-60px)', opacity: 0}], 900).then(() => f.remove()); }, late);
}
const GIVEN = {burn: 'Burning', regen: 'Healing', strong: 'More damage', next: 'Stronger next hit', weak: 'Less damage', hard: 'Tougher', soft: 'Takes more', mark: 'Marked', stun: 'Loses a turn', guard: 'Protected', taunt: 'Hit first', answer: 'Hits back', root: 'Cannot move', hide: 'Hidden', block: 'Shield', late: 'Acts last', soon: 'Acts first', save: 'Survives once', cure: 'Cleaned', strip: 'Loses the good', steal: 'Robbed', share: 'Shares', doom: 'A blow will fall', ward: 'No harm'};
const middle = u => [spot(u.side, u.rank) + 115, FEET + 150];
async function tell(list, by) {   // what happened, in order; the same thing to several at once is shown nearly together
  for (let i = 0; i < list.length; i++) { const h = list[i], u = units.get(uid(h.side, h.id)), next = list[i + 1], together = next && next.what === h.what && next.id !== h.id; let pause = 0;
    if (h.what === 'round') { Sound.play('round'); glide(screen.querySelector('.place'), [{filter: 'brightness(1)'}, {filter: 'brightness(1.5)'}, {filter: 'brightness(1)'}], 420); await wait(260); continue; }
    if (h.what === 'new') { const n = addUnit(h.side, h.id, h.a, [...units.values()].filter(x => x.side === h.side).length); n.max = h.b; setLife(n, h.b); Sound.play('step'); effect('gone', ...middle(n)); await glide(n.body, [{translate: '0 160px', opacity: 0}, {translate: '0 0', opacity: 1}], 420); continue; }
    if (!u) continue; const [x, y] = middle(u);
    if (h.what === 'hit') { Sound.play(['blocked', 'hit', 'crit'][h.a]); effect(h.a === 2 ? 'crit' : h.a ? 'hit' : 'shield', x, y, h.a === 2 ? 330 : 230, h.a === 2 ? 560 : 420); if (!h.a) float(u, 'Blocked', 'good'); if (h.a === 2) float(u, 'Critical!', 'crit'); if (h.a) glide(u.body, [{translate: '0'}, {translate: (h.side ? 26 : -26) * h.a + 'px 0'}, {translate: '-8px 0'}, {translate: '0'}], 300); pause = next && next.what === 'lose' ? 20 : together ? 90 : 240; }
    else if (h.what === 'lose') { float(u, '−' + h.b, 'hurt'); setLife(u, h.a); glide(u.e.querySelector('.life'), [{scale: 1}, {scale: 1.2}, {scale: 1}], 240); pause = next && next.what === 'hit' ? 110 : 260; }
    else if (h.what === 'heal') { Sound.play('heal'); effect('heal', x, y); if (h.a > u.life) float(u, '+' + (h.a - u.life), 'heal'); setLife(u, h.a); pause = together ? 110 : 330; }
    else if (h.what === 'state') { const v = VERBS[h.a]; if (SHOWN[v]) { Sound.play(SHOWN[v][1]); effect(SHOWN[v][0], x, y - 20, 240, 460); float(u, GIVEN[v], SIGNS[v] && !SIGNS[v][0] || v === 'strip' || v === 'steal' ? 'bad' : 'good'); } else Sound.play('no'); pause = together ? 90 : 300; }
    else if (h.what === 'item') { if (h.a) continue; const mine = C.wornBy(S, S.party[h.id]).filter(i => i.hooks[h.b].length); if (!mine.length) continue;
      mine.forEach((it, n) => { const b = el('slot full', icon(it.icon), {...at(x - 40 + (n - (mine.length - 1) / 2) * 88, FEET - 70, 80, 80), zIndex: 6}); screen.append(b); glide(b, [{transform: 'translateY(30px) scale(.4)', opacity: 0}, {transform: 'scale(1.15)', opacity: 1, offset: .3}, {transform: 'scale(1)', opacity: 1, offset: .8}, {transform: 'translateY(-20px)', opacity: 0}], 760).then(() => b.remove()); }); pause = h.b === 1 ? 60 : 180; }
    else if (h.what === 'saved') { Sound.play('heal'); float(u, 'Survives!', 'good'); setLife(u, h.a); effect('crit', x, y, 320, 600); pause = 380; }
    else if (h.what === 'stunned') { Sound.play('stun'); float(u, 'Loses this turn', 'bad'); effect('stun', x, y - 80, 200, 600); await glide(u.body, [{rotate: '0deg'}, {rotate: '7deg'}, {rotate: '-7deg'}, {rotate: '0deg'}], 620); }
    else if (h.what === 'swap') { const v = units.get(uid(h.side, h.a)), a = u.rank, b = v.rank, X = spot(h.side, a), Y = spot(h.side, b); Sound.play('step'); place2(u, b); place2(v, a);
      const hop = (n, p, q, up) => glide(n.e, [{transform: `translate(${p}px,${FEET}px)`}, {transform: `translate(${(p + q) / 2}px,${FEET - up}px)`}, {transform: `translate(${q}px,${FEET}px)`}], 380); await Promise.all([hop(u, X, Y, 70), hop(v, Y, X, 14)]); }
    else if (h.what === 'fall') { Sound.play('fall'); await glide(u.body, [{rotate: '0deg', opacity: 1}, {rotate: (h.side ? 1 : -1) * 82 + 'deg', opacity: 1, offset: .6}, {rotate: (h.side ? 1 : -1) * 84 + 'deg', opacity: 0}], 620); u.e.remove(); units.delete(uid(h.side, h.id)); if (h.side && E) { E.fallen++; coinFrom(x, FEET + 220); }
      const later = [...units.values()].filter(n => n.side === h.side && n.rank > u.rank); await Promise.all(later.map(n => { const p = spot(n.side, n.rank); place2(n, n.rank - 1); return glide(n.e, [{transform: `translate(${p}px,${FEET}px)`}, {transform: n.e.style.transform}], 280); })); }
    if (pause) await wait(pause); }
}
async function coinFrom(x, y) { const n = purseCount++, c = el('coin', '', {...at(x, y), zIndex: 8}); screen.append(c); await wait(180); await glide(c, [{transform: 'none'}, {transform: `translate(${(1330 - x) / 2}px,${-y / 2 - 200}px)`}, {transform: `translate(${1330 - x}px,${60 - y}px)`}], 620); c.remove(); Sound.play('coin'); showPurse(n + 1); }
let purseCount = 0; const showPurse = n => { screen.querySelector('.purse')?.remove(); screen.append(purse(n, at(1130, 48))); };
async function strikeWith(u, a) {   // the one who acts steps out and swings, or lifts his arm for his own side
  const foe = ON[a.on] === 'foe' || ON[a.on] === 'foes', s = u.side ? -1 : 1; Sound.play('swing');
  glide(u.body, foe ? [{translate: '0'}, {translate: -14 * s + 'px 0', offset: .25}, {translate: 62 * s + 'px 0', offset: .5}, {translate: '0'}] : [{translate: '0'}, {translate: '0 -22px'}, {translate: '0'}], 520);
  if (u.arm) glide(u.arm, foe ? [{transform: 'rotate(0)'}, {transform: 'rotate(-58deg)', offset: .3}, {transform: 'rotate(48deg)', offset: .52}, {transform: 'rotate(0)'}] : [{transform: 'rotate(0)'}, {transform: 'rotate(-50deg)', offset: .5}, {transform: 'rotate(0)'}], 520); await wait(foe ? 250 : 200);
}
function targetsOf(t, o) {   // whom one possible action touches
  if (o.ab === -1) return [unitAt(t.side, o.to)]; const a = DATA.units[unitAt(t.side, t.rank).kind].abilities[o.ab], on = ON[a.on], side = on === 'foe' || on === 'foes' ? 1 - t.side : t.side, line = [...units.values()].filter(u => u.side === side);
  if (on === 'me') return [unitAt(t.side, t.rank)]; if (on === 'foes' || on === 'team') return line; if (on === 'friends') return line.filter(u => u.rank !== t.rank);
  return a.all || on === 'foe' && unitAt(t.side, t.rank).wide ? line.filter(u => a.reach >> u.rank & 1 && !(on === 'friend' && u.rank === t.rank)) : [unitAt(side, o.to)];
}
function choose(t) {   // a hero's turn: press an ability (or the boots), then whom
  return new Promise(done => {
    const me = unitAt(0, t.rank), all = F.options(0, t.rank), hand = el(''); hand.id = 'hand'; screen.append(hand); let picked = null;
    const hint = t => { screen.querySelector('.hint')?.remove(); if (t) screen.append(el('board hint', t, at(250, 36, 1090, 92))); }, mine = strength[me.kind];
    const clear = () => { hint(); for (const u of units.values()) { u.tap = null; u.e.classList.remove('target', 'friend', 'dim'); u.e.querySelectorAll('.life b,.deadly').forEach(x => x.remove()); } hand.querySelectorAll('.chosen').forEach(x => x.classList.remove('chosen')); };
    const act = o => { clear(); hand.remove(); done(o); };
    const pick = (ab, b) => { const os = all.filter(o => o.ab === ab); if (picked === ab) { if (os.length === 1) return act(os[0]); picked = null; return clear(); } clear(); picked = ab; hint(ab < 0 ? '<b>Change place</b> with the friend who is lit.' : `<b>${title(mine.abilities[ab].name)}.</b> ${does(mine.abilities[ab])} <i>Tap one who is lit.</i>`); b.classList.add('chosen'); for (const u of units.values()) u.e.classList.add('dim'); me.e.classList.remove('dim');
      for (const o of os) { const then = F.would(0, t.rank, o); for (const u of targetsOf(t, o)) { u.e.classList.remove('dim'); u.e.classList.add('target'); if (!u.side) u.e.classList.add('friend'); u.tap = () => { Sound.play('click'); act(o); };
        const x = then.sides[u.side].find(v => v.id === u.id), life = x ? x.life : 0; if (life !== u.life) { const g = el(life > u.life ? 'up' : '', '', {left: 100 * Math.min(life, u.life) / u.max + '%', width: 100 * Math.abs(life - u.life) / u.max + '%'}, 'b'); u.e.querySelector('.life').append(g); } if (!x) u.e.append(el('deadly', icon('1-game/skull'))); } } };
    const h = S.party[me.id]; hand.append(el('head', portrait(me.name), at(110, 14, 108, 108)));
    mine.abilities.forEach((a, i) => { const b = key(all.some(o => o.ab === i) ? '' : 'off', a.icon, at(238 + i * 216, 0), () => pick(i, b), () => aboutAbility(a, 'hero')), d = damage(a); b.dataset.ability = i; b.innerHTML += `<b>${title(a.name)}</b>${ranks(a)}` + (d ? `<span class="dmg">${d}</span>` : ''); hand.append(b); });
    const m = key(all.some(o => o.ab === -1) ? '' : 'off', '3-gear/warrior-boots-lv2', {...at(886, 0), width: 160}, () => pick(-1, m)); m.dataset.ability = 'move'; m.innerHTML += '<b>Change place</b>'; hand.append(m);
    for (let k = 0; k < SLOTS; k++) { const it = (S.worn[h] || [])[k], q = el('slot' + (it != null ? ' full' : ''), it != null ? icon(DATA.items[it].icon) : '', at(1110 + k * 104, 22, 90, 90)); if (it != null) touch(q, null, () => aboutItem(DATA.items[it])); hand.append(q); }
    glide(hand, [{transform: 'translateY(60px)', opacity: 0}, {transform: 'none', opacity: 1}], 200);
  });
}
function prepare(begin) {   // the enemies already stand there: who stands in front, and one thing from the satchel; each choice shows at once what it changes
  return new Promise(done => { let bar = null; const draw = () => { bar?.remove(); screen.querySelector('.hint')?.remove(); bar = el(''); bar.id = 'ready'; const words = aboutRoom(E.room), used = PACK[S.pack[E.use]];
    screen.append(el('board hint road', words.concat(used ? [`<b>${used.name}.</b> ${used.says}`] : []).join('<br>') || '<b>Get ready.</b> Tap an enemy to read what it does.', at(270, 30, 850)));
    bar.append(key('', '8-ui/change', at(110, 14, 150, 128), () => { C.swap(S, E); for (const [k, u] of units) if (!u.side) { u.e.remove(); units.delete(k); } begin(); draw(); }));
    for (let k = 0; k < SATCHEL; k++) { const p = PACK[S.pack[k]], b = key(p ? E.use === k ? 'chosen' : '' : 'off', p ? p.icon : '2-items/backpack', at(300 + k * 200, 14, 184, 128), () => { E.use = E.use === k ? null : k; begin(); draw(); }, p && (() => aboutPack(p))); if (p) { b.dataset.pack = k; b.innerHTML += `<b>${p.name}</b>`; } bar.append(b); }
    const go = key('go', '3-gear/sword', at(1120, 14, 360, 128), () => { bar.remove(); screen.querySelector('.hint')?.remove(); done(); }); go.dataset.fight = 1; go.innerHTML += '<span>Fight!</span>'; bar.append(go); screen.append(bar); }; draw(); });
}
async function fight(mine) {   // true when it is won; null when the screen was left
  const gone = () => screen !== mine; E.fallen = 0; strength = C.units(S); const seed = 1 + Math.floor(Math.random() * 1e6), begin = () => { F.begin(C.heroes(S, E), E.enemies, strength, seed); F.happened(); sync(F.state()); }; begin(); purseCount = S.coins; showPurse(S.coins);
  await Promise.all([...units.values()].map(u => glide(u.body, [{translate: `${u.side ? -300 : -300}px 0`, opacity: 0}, {translate: '0', opacity: 1}], 500))); if (gone()) return null; await prepare(begin); if (gone()) return null; C.spend(S, E); keep(); const setPace = () => { pace = S.fast ? 1 / FIGHT_PACE : FIGHT_PACE; }; setPace();
  const fast = key(S.fast ? 'chosen' : '', '9-media/fast-forward', at(1482, 130, 82, 82), () => { S.fast = !S.fast; fast.classList.toggle('chosen', S.fast); setPace(); keep(); }); fast.dataset.fast = 1; screen.append(fast);
  for (;;) { const t = F.next(); await tell(F.happened()); if (gone()) return null; sync(F.state()); if (!t) { pace = 1; fast.remove(); break; }
    const u = unitAt(t.side, t.rank); u.e.classList.add('turn'); let o; if (t.side) { await wait(330); o = F.think(1, t.rank); } else { const all = F.options(0, t.rank); o = all[0].ab === -2 ? all[0] : await choose(t); } if (gone()) return null;
    const word = el('board says', o.ab < 0 ? o.ab === -1 ? 'Changes place' : 'Waits' : title(strength[u.kind].abilities[o.ab].name)); u.e.append(word); if (t.side) await wait(450); if (gone()) return null; if (o.ab >= 0) await strikeWith(u, DATA.units[u.kind].abilities[o.ab]); F.play(t.side, t.rank, o); await tell(F.happened()); if (gone()) return null; word.remove(); u.e.classList.remove('turn'); sync(F.state()); await wait(450); }
  return F.state().sides[1].length === 0;
}
const once = (list, about) => new Promise(done => list.forEach(([e, v]) => { let used = 0; touch(e, () => { if (!used++) { list.forEach(([x]) => x.style.pointerEvents = 'none'); done(v); } }, about && (() => about(v))); }));
async function runRoom() {
  const mine = newScreen('room', place(E.room.place)); units = new Map(); screen.append(soundKey(), sureKey('8-ui/arrow-left-03', at(36, 36, 82, 82), () => { C.leave(S); showMap(); }), flames()); keep();
  if (E.step === 'fight') {
    const won = await fight(mine); if (won === null) return; if (!won) { S.coins += E.fallen * COINS.fallen; C.restock(S); E.step = 'lost'; keep(); return lost(); }
    const st = F.state(), lives = [0, 0]; st.sides[0].forEach(u => { lives[u.id] = u.life; }); const swift = C.won(S, E, lives, E.fallen, st.round); keep(); Sound.play('won'); standUp(); await wait(swift ? 300 : 700); if (screen !== mine) return;
    if (swift) { screen.append(el('board hint', `<b>Swift!</b> Won by round ${SWIFT}: ${swift} more coins.`, at(270, 36, 850, 72))); for (let i = 0; i < swift; i++) { coinFrom(640, 420); await wait(130); } await wait(1100); if (screen !== mine) return; screen.querySelector('.hint')?.remove(); }
  } else { strength = C.units(S); purseCount = S.coins; showPurse(S.coins); standUp(); if (E.step === 'lost') return lost(); }
  screen.querySelector('.round')?.remove(); if (E.step === 'light') return lightHere(mine);
  if (E.step === 'find') { await takeFinds(mine); if (screen !== mine) return; }
  return chooseDoor(mine);
}
async function takeFinds(mine) {
  const names = C.finds(S, E).slice(); keep(); const things = names.map((n, i) => { if (!n) return el(''); const b = el('thing', thingPicture(n) + `<span class="name">${OFFER[n]}</span>`, at(650 + i * 290, 396), 'button'); b.dataset.find = n; screen.append(b); glide(b, [{opacity: 0, translate: '0 60px'}, {opacity: 1, translate: '0'}], 350); return b; });
  for (let open = names.map((_, i) => i).filter(i => names[i]); E.left > 0 && (open = open.filter(i => { const can = C.canPay(S, names[i]); if (!can) things[i].style.filter = 'brightness(.5)'; return can; })).length;) { const left = Math.min(E.left, open.length);
    screen.querySelector('.hint')?.remove(); screen.append(el('board hint', left > 1 ? `<b>The danger was worth it:</b> take ${left} things.` : 'Take <b>one</b> thing.', at(270, 36, 850, 72)));
    const i = await once(open.map(k => [things[k], k])); if (screen !== mine) return; open = open.filter(k => k !== i); await takeFind(names[i], things[i], left > 1 ? [things[i]] : things); if (screen !== mine) return; await wait(500); if (left > 1) open.forEach(k => { things[k].style.pointerEvents = ''; }); }
  await wait(400); screen.querySelector('.hint')?.remove(); things.forEach(b => glide(b, [{opacity: 1}, {opacity: 0}], 250).then(() => b.remove())); await wait(260);
}
async function chooseDoor(mine) {
  const rooms = C.doors(E); keep(); const doors = rooms.map((r, i) => { const b = el('door', `<div class="hole">${place(r.place)}</div><svg viewBox="0 0 330 430">${Pa('M17 424 L17 165 A148 148 0 0 1 313 165 L313 424 L277 424 L277 166 A112 112 0 0 0 53 166 L53 424 Z', '#b98452', 5)}${[0, 1, 2, 3, 4, 5, 6].map(k => { const a = Math.PI * (1 + k / 6); return Pa(`M${165 + 112 * Math.cos(a)} ${166 + 112 * Math.sin(a)} L${165 + 148 * Math.cos(a)} ${165 + 148 * Math.sin(a)}`, 'none', 4); }).join('')}</svg><div class="who">${figure(DATA.units[C.group(r.faction)[0]].name)}</div><div class="board behind"><b>${FAMILY[r.faction]}</b><br>${aboutRoom(r).join('<br>') || 'The wood of the beacon waits.'}${r.place === 'beacon' ? '' : `<br><i>Take ${C.takes({room: r})} after the fight.</i>`}</div>`, at(rooms.length > 1 ? 662 + i * 460 : 900, 100), 'button'); b.dataset.door = i; screen.append(b); glide(b, [{opacity: 0, transform: 'translateX(80px)'}, {opacity: 1, transform: 'none'}], 350); return b; });
  const next = await once(doors.map((b, i) => [b, rooms[i]])); if (screen !== mine) return; Sound.play('open'); C.enter(E, next); const X = 900;
  await Promise.all([...units.values()].map(u => glide(u.e, [{transform: u.e.style.transform}, {transform: `translate(${X}px,${FEET}px) scale(.8)`}], 700, 'ease-in'))); if (screen === mine) runRoom();
}
function standUp() { S.party.forEach((h, i) => { let u = units.get(uid(0, i)); if (!u) { const r = [...units.values()].filter(x => !x.side).length; u = addUnit(0, i, C.kind(h), r); u.max = C.fullLife(S, h); effect('heal', ...middle(u)); } setLife(u, E.life[i]); u.states.innerHTML = u.html = ''; u.now = []; u.e.querySelector('.dots').innerHTML = ''; }); }
const FOUND = {jar: '<b>Five coins</b> for the town.', fountain: '<b>Both heroes</b> get half of their life back.', candle: '<b>In the next fight</b> the first hit on each hero does nothing.', whetstone: '<b>Until the fire</b> both heroes hit for +1.', oil: '<b>One more flame:</b> a lost fight can be tried once more.', feast: '<b>Both heroes</b> are at full life.', dare: '<b>You shouted.</b> The next room has one more danger.'}, OFFER = {chest: 'An item', jar: '5 coins', fountain: 'Life', candle: 'Protection', basket: 'Two supplies', whetstone: 'Sharper', grave: 'Item, coins, −life', oil: `A flame, −${COINS.pay} coins`, feast: `Full life, −${COINS.pay} coins`, master: 'A trick, −life', dare: `${COINS.dare} coins, more danger`};
const PICTURE = {basket: '2-items/backpack', whetstone: '2-items/hammer', grave: '6-buildings/gravestone', oil: '5-food/liquor-02', feast: '5-food/meat', master: '8-ui/user-avatar', dare: '1-game/skull'};   // the others are drawn (places.js)
const thingPicture = (name, open) => PICTURE[name] ? `<div class="slot full" style="left:35px;top:20px;width:170px;height:170px${open ? ';opacity:.5' : ''}">${icon(PICTURE[name])}</div>` : find(name, open);
const flames = () => { const b = el('flames', '', at(130, 40)); for (let k = 0; k < E.flames; k++) b.append(el('ember', '', at(k * 34, 6, 28, 28))); return b; };
const itemCard = i => ({value: i, icon: DATA.items[i].icon, name: DATA.items[i].name, words: itemWords(DATA.items[i])});
const trickCard = m => { const a = strengthOf(m.hero).abilities[m.i]; return {value: m, icon: a.icon, name: `${m.hero}: ${title(a.name)}`, words: 'Also: ' + clauses(effects(TRICKS[m.hero][m.i])) + '. Each hero loses a quarter of his life.'}; };
function chooseOne(offer) {   // one of the items in the chest, or of the tricks of the master
  return new Promise(done => { if (!offer.length) return done(null); const v = el(''), b = el(''); v.id = 'veil'; v.style.pointerEvents = 'auto'; b.id = 'choice'; screen.append(v, b);
    offer.forEach((it, k) => { const w = key('ware', it.icon, at((3 - offer.length) * 250 + k * 500, 0, 480, 300), () => { v.remove(); b.remove(); done(it.value); }); w.dataset.choose = k; w.innerHTML = `${icon(it.icon)}<div><b>${it.name}</b><p>${it.words}</p></div>`; b.append(w); }); });
}
async function takeFind(name, box, things) {
  things.forEach(b => b === box ? b.classList.add('taken') : b.classList.contains('taken') || (b.style.filter = 'brightness(.5)')); Sound.play('open'); box.innerHTML = thingPicture(name, true); const mine = screen, item = name === 'chest' || name === 'grave' ? await chooseOne(C.chest(S).map(itemCard)) : name === 'master' ? await chooseOne(C.masters(S).map(trickCard)) : null; if (screen !== mine) return; const got = C.take(S, E, name, item); keep(); const x = parseFloat(box.style.left) + 120, y = 500; await glide(box, [{scale: 1}, {scale: 1.15}, {scale: 1}], 300);
  screen.querySelector('.hint')?.remove(); const said = got.item != null ? aboutItem(DATA.items[got.item]) : got.pack ? got.pack.map(i => `<b>${PACK[i].name}.</b> ${PACK[i].says}`).join('<br>') : got.taught ? `<b>${got.taught.hero}</b> has learnt a new trick: ${clauses(effects(TRICKS[got.taught.hero][got.taught.i]))}.` : FOUND[got.coins && name !== 'dare' ? 'jar' : name]; screen.append(el('board hint', said, at(270, 30, 850)));
  if (got.item != null) { const it = el('slot full', icon(DATA.items[got.item].icon), {...at(x - 75, 300, 150, 150), zIndex: 9}); it.dataset.found = got.item; screen.append(it); effect('crit', x, 375, 380, 700); Sound.play('won'); await glide(it, [{transform: 'translateY(150px) scale(.3)'}, {transform: 'scale(1.1)', offset: .4}, {transform: 'scale(1)'}], 800); await wait(500); await glide(it, [{transform: 'none'}, {transform: `translate(${330 - x}px,170px) scale(.3)`}], 520); it.remove(); }
  if (got.coins) { for (let i = 0; i < got.coins; i++) { coinFrom(x, y); await wait(130); } await wait(700); }
  if (name === 'oil' || name === 'feast') { purseCount = S.coins; showPurse(S.coins); screen.querySelector('.flames').replaceWith(flames()); }
  if (got.pack || got.taught || ['whetstone', 'oil', 'dare'].includes(name)) { Sound.play('good'); await wait(900); }
  for (const u of units.values()) if (u.life !== E.life[u.id] || name === 'candle') { const more = E.life[u.id] > u.life; effect(name === 'candle' ? 'shield' : more ? 'heal' : 'dark', ...middle(u)); Sound.play(name === 'candle' || more ? 'heal' : 'bad'); setLife(u, E.life[u.id]); if (name === 'candle') u.states.innerHTML = u.html = `<span class="good" data-sign="ward">${SIGNS.ward[1](1)}</span>`; await wait(320); }
}
async function lightHere(mine) {   // the last room: a tap on the wood lights the fire
  const b = el('thing', '', {...at(1290, 330, 220, 290)}, 'button'); b.dataset.light = 1; screen.append(b); const ring = el('unit target friend', '<div class="ground"></div>', {transform: `translate(1285px,${FEET}px)`, pointerEvents: 'none'}); screen.append(ring); await once([[b, 1]]); if (screen !== mine) return; ring.remove();
  Sound.play('fire'); screen.querySelector('.place').outerHTML = place('beacon', true); effect('fire', 1400, 330, 460, 900); for (const u of units.values()) glide(u.body, [{translate: '0'}, {translate: '0 -46px'}, {translate: '0'}, {translate: '0 -46px'}, {translate: '0'}], 900); await wait(1500); if (screen !== mine) return;
  const b0 = E.beacon, r = C.light(S, E); keep(); if (r.first) lightChain(b0, r.hero, r.coins); else showMap();
}
function lost() {   // both have fallen: the same room again at once, or back to the town with what was won
  Sound.play('lost'); const v = el(''); v.id = 'veil'; const p = el('board', '', {...at(480, 230, 640, 420), zIndex: 21}); S.party.forEach((h, i) => p.append(el('', figure(h), {...at(150 + i * 170, 10, 170, 204), transform: 'rotate(-82deg)', filter: 'saturate(.5)'}))); 
  p.append(key('go' + (C.canTry(E) ? '' : ' off'), '8-ui/rotate-left', at(70, 236, 240, 140), () => { C.again(S, E); runRoom(); }), key('', '6-buildings/house', at(340, 236, 240, 140), () => { C.leave(S); chosen = E.beacon; showTown(); })); p.lastChild.dataset.go = 'town'; p.children[2].innerHTML += `<span>Again</span>`; for (let k = 1; k < E.flames; k++) p.append(el('ember', '', at(50 + k * 40, 376, 26, 26))); p.children[3].innerHTML += '<span>Town</span>'; if ([...units.values()].some(u => !u.side && u.life > 0)) p.append(el('', '<b>Night fell. The enemies hold the room.</b>', {...at(60, 200, 540, 34), textAlign: 'center', fontSize: '24px', color: '#7a1f2b'})); screen.append(v, p); glide(p, [{transform: 'translateY(60px)', opacity: 0}, {transform: 'none', opacity: 1}], 350);
}

WebAssembly.instantiate(Uint8Array.from(atob(WASM), c => c.charCodeAt(0))).then(({instance}) => { F = makeFight(DATA, instance); C = makeCampaign(DATA); S = load(); showMap(); });
