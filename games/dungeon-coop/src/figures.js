'use strict';
// SECTION: FIGURES -- every hero and enemy as a picture in the manner of a Byzantine wall painting: flat robes with fold lines, dark outlines, large eyes
// 1. figure(name) gives an SVG 200 x 240, standing at y 232 and looking right. 2. LOOKS says what each one is made of; a painted picture can replace any entry.
// 3. Every weapon lies in the group .arm, which turns around the shoulder when it is used.
const INK = '#2b1712', GOLD = '#e0ac45', SKIN = '#e2ad7c', CREAM = '#f3e2bd';
const Pa = (d, fill = 'none', w = 3, stroke = INK, more = '') => `<path d="${d}" fill="${fill}" stroke="${stroke}" stroke-width="${w}" stroke-linejoin="round" stroke-linecap="round" ${more}/>`;
const El = (x, y, rx, ry, fill, w = 3, stroke = INK, more = '') => `<ellipse cx="${x}" cy="${y}" rx="${rx}" ry="${ry}" fill="${fill}" stroke="${stroke}" stroke-width="${w}" ${more}/>`;
const G = (s, t, c = '') => `<g${t ? ` transform="${t}"` : ''}${c ? ` class="${c}"` : ''}>${s}</g>`;
const mixc = (a, b, k) => { const h = c => [1, 3, 5].map(i => parseInt(c.slice(i, i + 2), 16)), x = h(a), y = h(b); return '#' + x.map((v, i) => Math.round(v + (y[i] - v) * k).toString(16).padStart(2, '0')).join(''); };
const light = (c, k = .35) => mixc(c, '#fff1cf', k), dark = (c, k = .35) => mixc(c, '#1d0f12', k);

// what is held: drawn with the hand at 0,0, pointing up
const HELD = {
  sword: () => Pa('M-3 2 L-4 -62 L0 -72 L4 -62 L3 2 Z', '#dfe4e6') + Pa('M0 -64 L0 -4', 'none', 1.5, '#8d979c') + Pa('M-13 0 L13 0', 'none', 6, GOLD) + Pa('M0 3 L0 15', 'none', 6, '#6b3b1f') + El(0, 17, 4, 4, GOLD, 2),
  sabre: () => Pa('M-3 2 Q-2 -40 16 -66 Q12 -30 4 2 Z', '#dfe4e6') + Pa('M-11 1 L12 1', 'none', 6, GOLD) + Pa('M0 3 L0 14', 'none', 6, '#3d2415'),
  spear: () => Pa('M0 52 L0 -72', 'none', 6, INK) + Pa('M0 50 L0 -72', 'none', 3, '#a8713a') + Pa('M0 -98 L8 -78 L0 -68 L-8 -78 Z', '#dfe4e6'),
  javelin: () => Pa('M0 34 L0 -58', 'none', 5, INK) + Pa('M0 32 L0 -58', 'none', 2.5, '#c28a4a') + Pa('M0 -78 L6 -62 L0 -54 L-6 -62 Z', '#dfe4e6'),
  axe: () => Pa('M0 26 L0 -58', 'none', 7, INK) + Pa('M0 25 L0 -57', 'none', 4, '#8a5a30') + Pa('M0 -58 Q20 -70 28 -54 Q30 -40 22 -30 Q14 -40 0 -40 Z', '#cfd6d8'),
  greataxe: () => Pa('M0 50 L0 -74', 'none', 8, INK) + Pa('M0 49 L0 -73', 'none', 5, '#7a4b28') + Pa('M2 -78 Q34 -92 42 -62 Q42 -40 30 -28 Q20 -46 2 -48 Z', '#dfe4e6') + Pa('M10 -66 Q28 -72 34 -56', 'none', 2, GOLD),
  club: () => Pa('M-5 18 L-13 -58 Q-10 -76 3 -76 Q16 -74 14 -56 L5 18 Z', '#8a5a30') + [[-4, -60], [6, -48], [-2, -36], [7, -64]].map(p => El(p[0], p[1], 3, 3, '#5e3a1c', 1.5)).join(''),
  mace: () => Pa('M0 24 L0 -44', 'none', 6, INK) + Pa('M0 23 L0 -44', 'none', 3, '#a8713a') + Pa('M0 -70 L9 -62 L16 -52 L9 -42 L0 -36 L-9 -42 L-16 -52 L-9 -62 Z', '#aeb8bd'),
  hammer: () => Pa('M0 24 L0 -44', 'none', 7, INK) + Pa('M0 23 L0 -44', 'none', 4, '#a8713a') + Pa('M-20 -58 L20 -58 L20 -38 L-20 -38 Z', '#9aa4a9'),
  staff: () => Pa('M0 60 L0 -70', 'none', 7, INK) + Pa('M0 59 L0 -69', 'none', 4, '#9a6a38') + Pa('M-11 -70 L11 -70', 'none', 6, GOLD),
  idol: () => Pa('M0 60 L0 -56', 'none', 8, INK) + Pa('M0 59 L0 -56', 'none', 5, '#7a4b28') + Pa('M-9 -56 L-9 -82 Q0 -96 9 -82 L9 -56 Z', '#a8713a') + Pa('M-5 -76 L-2 -76 M3 -76 L6 -76 M-4 -66 Q0 -62 4 -66', 'none', 2),
  crutch: () => Pa('M0 60 L0 -30', 'none', 7, INK) + Pa('M0 59 L0 -30', 'none', 4, '#9a6a38') + Pa('M-14 -34 Q0 -26 14 -34', 'none', 7, '#6b3b1f'),
  oar: () => Pa('M0 50 L0 -56', 'none', 7, INK) + Pa('M0 49 L0 -56', 'none', 4, '#c28a4a') + Pa('M-9 -100 Q0 -108 9 -100 L8 -56 L-8 -56 Z', '#c28a4a'),
  broom: () => Pa('M0 50 L0 -52', 'none', 7, INK) + Pa('M0 49 L0 -52', 'none', 4, '#9a6a38') + Pa('M-6 -52 L-18 -96 L-6 -90 L0 -100 L6 -90 L18 -96 L6 -52 Z', '#d6a24a') + Pa('M-9 -62 L9 -62', 'none', 4, '#7a1f2b'),
  ladle: () => Pa('M0 30 L0 -48', 'none', 6, INK) + Pa('M0 29 L0 -48', 'none', 3, '#a8b2b7') + Pa('M-16 -52 Q-14 -32 2 -34 Q16 -36 16 -52 Z', '#a8b2b7'),
  bow: () => Pa('M-6 -52 Q26 0 -6 52', 'none', 8, INK) + Pa('M-6 -52 Q26 0 -6 52', 'none', 4.5, '#a8713a') + Pa('M-6 -52 L-14 0 L-6 52', 'none', 1.8, CREAM) + Pa('M-16 0 L42 0', 'none', 3, '#6b3b1f') + Pa('M42 0 L32 -6 L32 6 Z', '#dfe4e6', 2),
  crossbow: () => Pa('M-26 4 L34 4', 'none', 10, INK) + Pa('M-26 4 L34 4', 'none', 6, '#8a5a30') + Pa('M26 -28 Q44 4 26 36', 'none', 7, INK) + Pa('M26 -28 Q44 4 26 36', 'none', 4, '#aeb8bd') + Pa('M26 -28 L0 2 L26 36', 'none', 1.6, CREAM) + Pa('M2 -1 L48 -1', 'none', 3, '#dfe4e6'),
  book: () => Pa('M-22 -34 L0 -28 L24 -34 L24 2 L0 8 L-22 2 Z', '#7a1f2b') + Pa('M-18 -35 Q-8 -36 0 -29 Q10 -36 20 -35 L20 -3 Q10 -4 0 3 Q-8 -4 -18 -3 Z', CREAM, 2) + Pa('M0 -29 L0 3 M-14 -26 L-5 -24 M-14 -18 L-5 -16 M-14 -10 L-5 -8 M6 -24 L15 -26 M6 -16 L15 -18', 'none', 1.6),
  scroll: () => Pa('M-8 -44 L14 -44 L14 14 L-8 14 Z', CREAM) + El(3, -44, 14, 5, '#e6cf9d', 2.5) + El(3, 14, 14, 5, '#e6cf9d', 2.5) + Pa('M-3 -32 L9 -32 M-3 -22 L9 -22 M-3 -12 L9 -12', 'none', 1.6),
  sticks: () => Pa('M0 6 L10 -40', 'none', 6, INK) + Pa('M0 6 L10 -40', 'none', 3, '#d6a24a') + El(11, -44, 7, 7, CREAM, 2.5),
  chain: () => [0, 1, 2, 3, 4].map(i => El(6 + i * 13, 2 + Math.sin(i) * 4, 9, 6, 'none', 6, INK) + El(6 + i * 13, 2 + Math.sin(i) * 4, 9, 6, 'none', 3, '#aeb8bd')).join('') + Pa('M70 -2 Q88 -12 86 6 Q82 18 72 10', 'none', 6, '#8d979c'),
  siphon: () => Pa('M-18 -8 L40 -14 L52 -22 L52 8 L40 0 L-18 6 Z', '#c98b3c') + El(52, -7, 5, 14, '#7a1f2b') + Pa('M58 -8 Q80 -34 96 -10 Q112 -22 108 0 Q96 18 80 6 Q68 14 58 -4 Z', '#e8742c') + Pa('M64 -6 Q80 -20 92 -4 Q84 6 64 -4 Z', '#ffd76a', 0),
  torch: () => Pa('M0 24 L0 -34', 'none', 8, INK) + Pa('M0 23 L0 -34', 'none', 5, '#8a5a30') + Pa('M-12 -34 Q-18 -58 0 -80 Q18 -58 12 -34 Z', '#e8742c') + Pa('M-5 -36 Q-7 -52 0 -62 Q7 -52 5 -36 Z', '#ffd76a', 0),
  censer: () => Pa('M0 0 L-6 42 M0 0 L6 42', 'none', 2, GOLD) + Pa('M-14 44 Q-12 64 0 66 Q12 64 14 44 Z', GOLD) + Pa('M-12 42 Q0 24 12 42 Z', GOLD) + Pa('M4 26 Q18 14 8 4 Q0 -8 14 -18', 'none', 4, '#f7eedb', 'opacity=".8"'),
  knife: () => Pa('M-2 2 L-3 -28 Q6 -22 4 2 Z', '#dfe4e6') + Pa('M0 2 L0 16', 'none', 6, '#6b3b1f'),
  cup: () => Pa('M-12 -26 Q-10 -6 0 -6 Q10 -6 12 -26 Z', GOLD) + Pa('M0 -6 L0 4 M-8 5 L8 5', 'none', 4, GOLD),
  sack: () => Pa('M-10 -8 Q-34 30 -18 50 Q4 62 26 48 Q38 28 10 -8 Z', '#a8845a') + Pa('M-10 -8 Q0 -2 10 -8 L14 -20 L-12 -20 Z', '#8f6d46') + Pa('M-12 16 Q0 26 14 14', 'none', 2, '#6b4c2c'),
  rock: () => Pa('M-28 -6 Q-32 -36 -8 -46 Q20 -52 32 -28 Q36 -4 18 6 Q-10 12 -28 -6 Z', '#8f8a80') + Pa('M-14 -34 L0 -26 L-4 -10 M14 -36 L18 -20', 'none', 2, '#5f5a53'),
  star: () => Pa('M0 26 L0 -28', 'none', 6, INK) + Pa('M0 25 L0 -28', 'none', 3, '#8a5a30') + Pa('M0 -62 L6 -46 L22 -46 L9 -36 L14 -20 L0 -30 L-14 -20 L-9 -36 L-22 -46 L-6 -46 Z', '#ffd76a'),
  cloth: () => Pa('M0 0 Q22 -20 34 -2 Q46 14 60 -4 Q58 24 40 26 Q20 24 0 8 Z', '#f7eedb') + Pa('M10 2 Q26 -6 40 10', 'none', 1.8, '#b99a86'),
  jug: () => Pa('M-8 -30 L8 -30 L10 -20 Q24 -6 12 14 L-12 14 Q-24 -6 -10 -20 Z', '#c7663a') + Pa('M10 -22 Q24 -20 18 -4', 'none', 4, '#c7663a') + Pa('M-15 -4 Q0 2 16 -4', 'none', 2.5, CREAM),
  bell: () => Pa('M0 0 L0 10', 'none', 4) + Pa('M-16 36 Q-12 10 0 10 Q12 10 16 36 Z', GOLD) + El(0, 38, 4, 4, '#8a5a30', 2),
  net: () => Pa('M-6 0 Q-26 34 -8 54 Q14 60 26 40 Q26 14 6 0 Z', 'rgba(243,226,189,.35)') + Pa('M-14 18 L22 44 M-16 36 L12 56 M4 6 L26 32 M16 16 L-14 46 M24 32 L2 56 M2 4 L-17 26', 'none', 1.8, '#6b4c2c'),
  hand: () => '',
};
const OFF = {   // on the other arm, seen in front of the body's left side; centre 0,0
  round: c => El(0, 0, 32, 34, c) + El(0, 0, 23, 25, light(c, .25), 2) + El(0, 0, 8, 9, GOLD) + [0, 60, 120, 180, 240, 300].map(a => El(16 * Math.cos(a / 57.3), 17 * Math.sin(a / 57.3), 2.6, 2.6, GOLD, 1)).join(''),
  kite: c => Pa('M0 -46 Q28 -46 28 -18 Q26 22 0 50 Q-26 22 -28 -18 Q-28 -46 0 -46 Z', c) + Pa('M0 -38 L0 40 M-21 -14 L21 -14', 'none', 6, CREAM) + El(0, -14, 7, 7, GOLD, 2),
  tall: c => Pa('M-26 -56 Q0 -66 26 -56 L26 52 Q0 62 -26 52 Z', c) + Pa('M-18 -46 Q0 -54 18 -46 L18 44 Q0 52 -18 44 Z', light(c, .2), 2) + Pa('M0 -48 L0 46', 'none', 3, GOLD) + El(0, 0, 9, 9, GOLD),
  book: c => Pa('M-18 -24 L18 -24 L18 24 L-18 24 Z', c) + Pa('M-12 -18 L12 -18 L12 18 L-12 18 Z', 'none', 2, GOLD) + Pa('M0 -11 L0 11 M-7 -3 L7 -3', 'none', 3, GOLD),
  drum: c => Pa('M-30 -16 L-24 24 Q0 36 24 24 L30 -16 Z', c) + El(0, -16, 30, 11, CREAM) + Pa('M-27 0 L-10 -5 L0 28 L10 -5 L27 0', 'none', 2.5, GOLD),
  veil: () => Pa('M-34 -50 Q4 -66 34 -46 Q42 6 30 58 Q10 44 -4 60 Q-20 46 -36 56 Q-28 0 -34 -50 Z', '#5b2a6e') + Pa('M-20 -44 Q-14 6 -22 44 M4 -50 Q8 4 0 46 M22 -44 Q26 4 18 44', 'none', 2, '#a878b8') + Pa('M-30 -38 Q4 -54 32 -36', 'none', 4, GOLD) + Pa('M4 -18 L4 -2 M-4 -10 L12 -10', 'none', 3.5, GOLD),
  cauldron: () => Pa('M-34 -10 Q-38 34 0 36 Q38 34 34 -10 Z', '#3b3a40') + El(0, -10, 35, 11, '#7fae45') + El(-10, -14, 6, 5, '#a9d06a', 1.5) + El(10, -12, 4, 4, '#a9d06a', 1.5),
  box: () => Pa('M-22 -16 L22 -16 L22 18 L-22 18 Z', '#a8713a') + Pa('M-22 -16 Q0 -28 22 -16', '#8a5a30') + Pa('M0 -8 L0 10 M-9 1 L9 1', 'none', 5, '#b1262b'),
  child: () => Pa('M-14 26 L-10 -2 L10 -2 L14 26 Z', CREAM) + El(0, -12, 10, 11, SKIN) + Pa('M-9 -16 Q0 -28 9 -16 Z', '#6b3b1f', 2),
  mirror: () => Pa('M0 14 L0 34', 'none', 6, GOLD) + El(0, 0, 16, 18, GOLD) + El(0, 0, 10, 12, '#bcd6df', 2),
};

function face(o) {   // head centred at 100,58
  const s = o.skin || SKIN, k = o.kind || 'man'; let t = '';
  const eye = (x, y, w, c = '#2b1712') => Pa(`M${x - w} ${y} Q${x} ${y - w * .85} ${x + w} ${y} Q${x} ${y + w * .75} ${x - w} ${y} Z`, o.eyes || '#fff8e8', 2.2) + El(x + w * .25, y - .3, w * .42, w * .5, c, 0);
  if (o.halo) t += El(100, 54, 43, 43, GOLD) + El(100, 54, 36, 36, '#f0c765', 1.5, '#a8713a');
  
  if (k === 'ogre') t += Pa('M68 60 Q60 48 70 44 Z M132 60 Q140 48 130 44 Z', s);
  if (k === 'imp') t += Pa('M74 58 L48 34 L58 66 Z M126 58 L152 34 L142 66 Z', s) + Pa('M70 56 L56 42 M130 56 L144 42', 'none', 2, '#b5605a');
  if (k === 'demon') t += Pa('M80 38 Q70 20 78 10 Q82 26 92 32 Z M120 38 Q130 20 122 10 Q118 26 108 32 Z', '#c9b58a');
  t += k === 'ogre' ? Pa('M70 54 Q70 26 100 26 Q130 26 130 54 L134 74 Q126 96 100 96 Q74 96 66 74 Z', s) : k === 'dead' ? Pa('M76 50 Q76 28 100 28 Q124 28 124 50 L120 72 Q114 88 101 88 Q86 88 80 72 Z', s) : Pa('M75 52 Q74 28 100 28 Q126 28 125 52 Q126 74 114 84 Q101 92 88 84 Q74 74 75 52 Z', s);
  t += Pa('M80 70 Q84 78 90 80', 'none', 2, dark(s, .2));
  if (k === 'dead') t += El(93, 57, 8, 7, '#33262c', 2) + El(114, 57, 7, 7, '#33262c', 2) + El(94, 57, 2.6, 2.6, '#d8e36a', 0) + El(115, 57, 2.6, 2.6, '#d8e36a', 0);
  else if (k === 'imp' || k === 'demon') t += eye(92, 57, 9, o.pupil || '#b1262b') + eye(114, 57, 8, o.pupil || '#b1262b') + Pa('M82 46 L98 51 M124 46 L109 51', 'none', 4);
  else t += eye(93, 57, 8.5, o.pupil) + eye(114, 57, 7.5, o.pupil) + (o.angry ? Pa('M83 45 L99 50 M123 46 L109 50', 'none', 4, o.brow || INK) : Pa('M83 48 Q92 42 101 47 M108 47 Q115 42 122 48', 'none', 3, o.brow || INK));
  t += k === 'ogre' ? Pa('M104 56 Q116 66 110 72 Q102 76 97 71', light(s, .1), 2.5) : k === 'dead' ? Pa('M102 66 L105 72 L108 66', 'none', 2) : k === 'imp' ? Pa('M104 58 Q122 66 118 72 Q110 74 104 70', light(s, .1), 2.5) : Pa('M104 56 L109 70 L102 72', 'none', 2.4, dark(s, .45));
  if (k === 'ogre') t += Pa('M82 82 Q102 92 120 80', 'none', 3) + Pa('M88 84 L91 74 L95 86 Z M110 85 L114 74 L117 82 Z', CREAM, 2);
  else if (k === 'imp') t += Pa('M86 76 Q102 92 120 74 Q104 80 86 76 Z', '#5d1a1d', 2.5) + Pa('M92 78 L94 83 L97 79 M106 79 L109 83 L112 77', CREAM, 1.4);
  else if (k === 'demon') t += Pa('M90 78 Q102 84 116 76', 'none', 3) + Pa('M94 79 L96 85 L99 80 Z', CREAM, 1.2);
  else if (k === 'dead') t += Pa('M90 78 L114 78 M94 75 L94 81 M100 75 L100 82 M106 75 L106 81', 'none', 2);
  else if (o.woman) t += Pa('M97 78 Q104 74 111 78 Q104 83 97 78 Z', '#b0403a', 1.5);
  else t += Pa('M96 78 Q104 81 111 77', 'none', 2.6, '#8c3a30');
  const b = o.beard;
  if (b) { const c = b, l = o.beardLong ? 34 : 14; t += Pa(`M77 62 Q80 74 92 74 Q102 70 113 74 Q122 72 124 60 Q128 84 ${o.beardLong ? 112 : 114} ${86 + l * .5} Q102 ${92 + l} 90 ${86 + l * .5} Q74 84 77 62 Z M96 78 Q104 83 111 77 Q104 74 96 78 Z`, c, 3, INK, 'fill-rule="evenodd"') + Pa(`M90 82 L94 ${88 + l * .6} M103 84 L102 ${90 + l * .7} M114 80 L110 ${88 + l * .6}`, 'none', 1.8, light(c, .4)); }
  if (o.moustache) t += Pa('M88 78 Q96 70 104 74 Q114 70 121 80 Q110 78 104 78 Q96 78 88 78 Z', o.moustache, 2);
  const h = o.hair;
  if (h && o.woman && o.hat !== 'plume') t += Pa('M76 46 Q66 78 74 104 Q84 98 81 70 Z M125 46 Q133 76 128 102 Q119 96 121 70 Z', h, 2.5);
  if (h) t += o.wild ? Pa('M74 56 L66 40 L78 42 L74 24 L88 32 L94 14 L104 30 L118 18 L118 34 L134 32 L126 46 L132 58 Q120 40 100 42 Q82 42 74 56 Z', h) : Pa('M74 58 Q68 24 100 22 Q132 24 126 58 Q122 42 108 40 Q90 46 80 42 Q76 48 74 58 Z', h) + Pa('M84 34 Q98 28 112 32', 'none', 1.8, light(h, .4));
  return t + (HATS[o.hat] ? HATS[o.hat](o.hatc || '#9aa4a9', o) : '');
}
const HATS = {
  helmet: c => Pa('M72 52 Q72 20 100 6 Q128 20 128 52 Q100 42 72 52 Z', c) + Pa('M70 54 Q100 42 130 54', 'none', 6, GOLD) + Pa('M100 6 L100 -6', 'none', 4, INK) + Pa('M70 54 Q64 84 76 96 M130 54 Q134 72 128 84', 'none', 7, '#6d787d') + Pa('M92 18 Q86 32 86 42 M110 18 Q114 30 114 42', 'none', 1.8, light(c, .5)),
  nasal: c => Pa('M72 52 Q72 24 100 10 Q128 24 128 52 Q100 44 72 52 Z', c) + Pa('M72 53 Q100 44 128 53', 'none', 6, '#8a5a30') + Pa('M107 47 L109 70', 'none', 6, INK) + Pa('M107 47 L109 69', 'none', 3, c),
  plume: c => Pa('M100 4 Q72 -22 52 10 Q76 -4 92 16 Z', '#b1262b') + HATS.helmet(c),
  turban: c => Pa('M68 48 Q62 16 100 12 Q138 16 132 48 Q100 36 68 48 Z', c) + Pa('M70 40 Q98 16 130 36 M76 26 Q104 12 126 24 M70 47 Q102 28 131 46', 'none', 2.2, dark(c, .25)) + El(104, 34, 5, 6, '#b1262b', 2),
  hood: c => Pa('M60 106 Q58 8 104 8 Q146 14 140 104 Q128 92 128 60 Q124 34 100 34 Q76 34 74 60 Q74 90 60 106 Z', c) + Pa('M68 84 Q66 34 94 18 M134 84 Q138 44 124 28', 'none', 2.4, light(c, .3)),
  coif: c => Pa('M70 88 Q60 18 100 16 Q140 18 132 88 Q126 82 127 58 Q122 38 100 38 Q78 38 75 58 Q75 82 70 88 Z', c) + Pa('M72 70 Q70 36 90 26 M128 44 Q134 60 130 76', 'none', 2, light(c, .4)),
  crown: () => Pa('M74 42 L72 18 L86 30 L100 12 L114 30 L128 18 L126 42 Q100 34 74 42 Z', GOLD) + El(100, 30, 4, 5, '#b1262b', 1.5) + El(84, 34, 3, 3, '#27406b', 1.5) + El(116, 34, 3, 3, '#27406b', 1.5),
  shawl: c => Pa('M66 116 Q52 14 100 14 Q148 14 136 116 Q126 104 127 62 Q124 36 100 36 Q76 36 74 62 Q74 104 66 116 Z', c) + Pa('M68 100 Q62 40 90 24 M132 100 Q138 60 128 38', 'none', 2, light(c, .4)) + Pa('M76 50 Q100 30 125 50', 'none', 3, GOLD),
  witch: c => Pa('M58 46 Q100 28 144 46 Q100 54 58 46 Z', c) + Pa('M74 42 Q84 8 74 -12 Q104 0 126 42 Q100 36 74 42 Z', c) + Pa('M76 38 Q100 30 125 39', 'none', 4, GOLD),
  cap: c => Pa('M72 46 Q74 14 100 14 Q126 14 128 46 Q100 38 72 46 Z', c) + Pa('M71 46 Q100 36 129 46', 'none', 5, light(c, .35)),
  fur: c => Pa('M78 36 Q84 10 100 10 Q116 10 122 36 Z', c) + Pa('M66 46 Q64 30 80 32 Q100 26 120 32 Q136 30 134 46 Q100 38 66 46 Z', '#7a5a3c'),
  wreath: () => Pa('M72 46 Q100 24 128 46', 'none', 6, '#4f7a3a') + [[76, 40], [88, 32], [101, 30], [114, 33], [125, 41]].map((p, i) => El(p[0], p[1], 6, 6, ['#e58fa5', '#f7eedb', '#e8b83c'][i % 3], 2)).join(''),
  bandage: () => Pa('M73 48 Q100 32 127 46 L127 36 Q100 22 74 38 Z', '#e9dfc6') + Pa('M80 38 L88 44 M100 31 L108 38 M118 35 L122 42', 'none', 1.8, '#a89a7a'),
  snakes: c => [[74, 40, 50, 18], [84, 30, 72, 2], [100, 26, 100, -6], [114, 30, 130, 2], [126, 40, 152, 20]].map(p => Pa(`M${p[0]} ${p[1]} Q${p[0]} ${(p[1] + p[3]) / 2 - 8} ${p[2]} ${p[3]}`, 'none', 10, INK) + Pa(`M${p[0]} ${p[1]} Q${p[0]} ${(p[1] + p[3]) / 2 - 8} ${p[2]} ${p[3]}`, 'none', 6, c) + El(p[2], p[3], 6, 5, c, 2)).join(''),
  flames: () => Pa('M72 50 Q58 28 74 12 Q78 24 86 22 Q84 2 102 -10 Q102 8 112 14 Q120 4 118 -4 Q138 16 128 50 Q100 34 72 50 Z', '#e8742c') + Pa('M82 38 Q78 22 90 20 Q96 6 104 6 Q104 20 114 24 Q120 28 118 38 Q100 30 82 38 Z', '#ffd76a', 0),
};

function person(o) {
  const c = o.robe || '#7a1f2b', t = o.trim || GOLD, s = o.skin || SKIN, L = o.long, fat = o.fat || 0, W = 1 + fat; let b = '';
  const wx = x => 100 + (x - 100) * W, sleeve = o.sleeve || dark(c, .12);
  if (o.wings) b += Pa('M84 108 Q40 40 4 62 Q22 74 16 94 Q34 92 34 112 Q52 104 60 122 Z', o.wings) + Pa('M82 108 Q46 66 14 66 M80 112 Q52 88 28 92', 'none', 2, light(o.wings, .3)) + Pa('M116 108 Q150 46 178 58 Q166 72 172 88 Q156 90 156 108 Q142 104 134 120 Z', dark(o.wings, .2));
  if (o.tail) b += Pa('M84 178 Q40 190 34 150 Q32 138 24 134', 'none', 8, INK) + Pa('M84 178 Q40 190 34 150 Q32 138 24 134', 'none', 4.5, o.tail) + Pa('M24 134 L12 132 L22 122 Z', o.tail);
  if (o.hair && o.woman && o.hat !== 'plume') b += Pa('M72 48 Q56 110 62 152 Q84 164 100 150 Q120 164 138 150 Q144 104 128 48 Z', o.hair) + Pa('M70 80 Q66 120 70 146 M132 80 Q136 118 131 146', 'none', 2, light(o.hair, .3));
  if (o.cloak) b += Pa(`M74 96 Q46 150 ${L ? 40 : 48} ${L ? 220 : 192} Q80 ${L ? 232 : 204} 104 ${L ? 224 : 196} L122 96 Z`, o.cloak) + Pa('M70 116 Q56 160 56 200 M82 116 Q74 160 74 204', 'none', 2.2, light(o.cloak, .3));
  if (!L) { const lc = o.legs || dark(c, .3), hoof = o.hoof;   // legs and boots
    b += hoof ? Pa('M84 168 Q70 186 84 202 L78 226 L94 226 L96 200 Q96 184 100 168 Z M104 168 Q100 188 112 202 L108 226 L124 226 L126 198 Q122 184 122 168 Z', s) + Pa('M76 224 L96 224 L96 233 L74 233 Z M106 224 L126 224 L127 233 L105 233 Z', '#3b2a20')
      : Pa(`M${wx(78)} 168 L${wx(80)} 214 L${wx(95)} 214 L${wx(99)} 168 Z M${wx(103)} 168 L${wx(108)} 214 L${wx(123)} 214 L${wx(123)} 168 Z`, lc) + Pa(`M${wx(78)} 204 L${wx(97)} 204 L${wx(98)} 222 Q${wx(108)} 226 ${wx(106)} 233 L${wx(78)} 233 Z M${wx(106)} 204 L${wx(124)} 204 L${wx(126)} 222 Q${wx(138)} 226 ${wx(136)} 233 L${wx(106)} 233 Z`, o.boots || '#5b3420'); }
  // the far arm with what it carries
  const off = o.off ? G(OFF[o.off](o.offc || '#7a1f2b'), `translate(${o.offx || 72} ${o.offy || 146})`) : '';
  b += Pa(`M${wx(76)} 98 Q${wx(56)} 122 ${o.off ? 68 : wx(64)} 150 L${o.off ? 82 : wx(80)} 154 Q${wx(80)} 128 ${wx(92)} 112 Z`, sleeve) + El(o.off ? 75 : wx(72), 155, 8, 8, o.glove || s);
  const hem = L ? 226 : 178, x0 = wx(o.thin ? 80 : 72), x1 = wx(o.thin ? 120 : 128), h0 = wx(L ? 58 : 64), h1 = wx(L ? 142 : 138);
  b += Pa(`M${x0} 98 Q100 84 ${x1} 98 Q${wx(134) + fat * 30} 140 ${h1} ${hem} Q100 ${hem + 10} ${h0} ${hem} Q${wx(66) - fat * 30} 140 ${x0} 98 Z`, c);
  b += Pa(`M${wx(84)} 120 Q${wx(78)} 160 ${wx(76)} ${hem - 6} M${wx(100)} 150 Q100 170 ${wx(97)} ${hem - 2} M${wx(118)} 124 Q${wx(122)} 160 ${wx(120)} ${hem - 5}`, 'none', 2.4, light(c, .35)) + Pa(`M${h0 + 2} ${hem - 9} Q100 ${hem + 1} ${h1 - 2} ${hem - 9}`, 'none', 5, t);
  if (o.clavi) b += Pa(`M${wx(90)} 96 L${wx(86)} ${hem - 8} M${wx(112)} 96 L${wx(115)} ${hem - 8}`, 'none', 4, t);
  if (o.cross) b += Pa(`M100 104 L100 146 M84 120 L116 120`, 'none', 9, o.cross);
  if (o.ribs) b += Pa('M88 112 Q100 118 113 111 M87 122 Q100 129 114 121 M88 133 Q100 139 113 132', 'none', 2.4, dark(c, .4));
  if (o.fur) b += Pa(`M${wx(80)} 112 l4 8 M${wx(94)} 108 l3 9 M${wx(110)} 112 l4 8 M${wx(76)} 134 l4 9 M${wx(90)} 132 l3 9 M${wx(106)} 134 l3 9 M${wx(120)} 130 l4 9 M${wx(82)} 154 l3 9 M${wx(100)} 154 l3 9 M${wx(117)} 152 l4 9`, 'none', 2.4, light(c, .4));
  if (o.armour) { const a = o.armour; b += Pa('M73 98 Q100 86 127 98 L130 146 Q100 156 70 146 Z', a) + (o.mail ? [0, 1, 2, 3].map(r => Pa(`M74 ${108 + r * 11} ${Array.from({length: 8}, () => 'q3.4 6 6.8 0').join(' ')}`, 'none', 1.8, dark(a, .45))).join('') : [0, 1, 2, 3].map(r => Pa(`M${72 - r * .5} ${108 + r * 11} Q100 ${117 + r * 11} ${128 + r * .5} ${108 + r * 11}`, 'none', 2, dark(a, .5)) + [0, 1, 2, 3, 4, 5].map(i => Pa(`M${79 + i * 8.4} ${110 + r * 11} l0 9`, 'none', 1.5, dark(a, .4))).join('')).join('')) + Pa('M80 95 Q100 88 120 95', 'none', 4, t); }
  if (o.belt !== 0) b += Pa(`M${wx(69) - fat * 24} 150 Q100 ${159 + fat * 14} ${wx(131) + fat * 24} 150`, 'none', 7, o.belt || dark(c, .5)) + El(102, 154 + fat * 10, 5, 5, t, 2);
  if (fat > .25) b += Pa('M96 138 Q100 142 104 138', 'none', 2.5, dark(c, .4));
  if (o.scarf) b += Pa('M76 94 Q100 110 124 94 Q126 104 100 114 Q74 104 76 94 Z', o.scarf);
  if (o.necklace) b += Pa('M84 96 Q100 122 116 96', 'none', 3, GOLD) + El(100, 112, 5, 6, '#2f8f8a', 2);
  const head = G(face(o), o.headAt || '', 'head');
  const arm = G(G(HELD[o.held || 'hand'](), `translate(${o.hx || 146} ${o.hy || 140}) rotate(${o.turn == null ? 14 : o.turn})`) + Pa(`M${wx(116)} 98 Q${wx(138)} 108 150 134 L139 146 Q${wx(122)} 130 ${wx(110)} 120 Z`, sleeve) + Pa('M136 139 L147 130', 'none', 4, t) + El(o.hx || 146, o.hy || 141, 8, 8, o.glove || s), '', 'arm');
  return b + (o.offFront ? head + off : off + head) + arm + (o.front || '');
}

// SECTION: LOOKS -- what everyone is made of
const L2 = (o, more) => Object.assign({}, o, more);
const WITCH = {long: 1, woman: 1, hair: '#4a4038', skin: '#dcb78c'}, KNIGHT = {long: 0, armour: '#aeb8bd', mail: 1, robe: '#26242b', trim: '#e9e4d4', cross: '#f3efe2', sleeve: '#8d979c', legs: '#6d787d', boots: '#4b3a30'},
  RAIDER = {robe: '#2f6f5e', skin: '#b57b4c', beard: '#251a16', hat: 'turban', hatc: '#efe3c4', trim: GOLD}, HERETIC = {robe: '#6b5a3c', armour: '#8f7a4e', beard: '#4a3423', hat: 'helmet', hatc: '#8d979c', trim: '#c98b3c', cloak: '#5b2f28'},
  DEMON = {kind: 'demon', skin: '#5b4a5e', robe: '#3a3040', trim: '#8d3a3a', thin: 1, ribs: 1, eyes: '#f3d36a', sleeve: '#4d3f52', legs: '#4d3f52', boots: '#2b2230', belt: 0, tail: '#5b4a5e', wings: '#4a2f3c'},
  OGRE = {kind: 'ogre', skin: '#c08a5a', fat: .45, legs: '#a87648', boots: '#7a4b28', angry: 1, sleeve: '#c08a5a', wild: 1}, IMP = {kind: 'imp', skin: '#7d5a3f', robe: '#6b4a33', fur: 1, sleeve: '#7d5a3f', hoof: 1, belt: 0, trim: '#6b4a33', tail: '#7d5a3f', hair: '#3a261a', wild: 1, small: .84},
  DEAD = {kind: 'dead', skin: '#a9ad8a', robe: '#cfc4a4', trim: '#9a8d6a', legs: '#9aa07c', boots: '#7b7d62', sleeve: '#bdb290', belt: 0}, NYMPH = {long: 1, woman: 1, skin: '#f0cda4', trim: '#f3e2bd', hat: 'wreath'},
  RUS = {robe: '#8a3b2c', skin: '#ecbf95', armour: '#9aa4a9', mail: 1, hat: 'nasal', hatc: '#aeb8bd', beard: '#c98a3c', cloak: '#3d5a78', trim: '#e8cf8a', legs: '#5a4a3a'}, BROOD = {long: 1, woman: 1, skin: '#c9b08c', angry: 1, wild: 1};
const LOOKS = {
  'Digenes': {robe: '#b1262b', armour: '#d9a441', hair: '#5a3218', beard: '#5a3218', cloak: '#27406b', held: 'club', legs: '#e6d3a6', boots: '#7a1f2b', skin: '#d99e6b', turn: 20, big: 1.06},
  'Kallinikos': {robe: '#27406b', long: 1, clavi: 1, hair: '#cfc5b4', beard: '#cfc5b4', beardLong: 1, held: 'siphon', turn: -14, hat: 'cap', hatc: '#7a1f2b', trim: '#e8742c'},
  'Healer': {robe: '#e9dfc6', long: 1, cloak: '#4f7a3a', hair: '#6b3b1f', beard: '#6b3b1f', halo: 1, held: 'knife', off: 'box', trim: '#4f7a3a', clavi: 1},
  'Skoutatos': {robe: '#3f6f9a', armour: '#9aa4a9', hat: 'plume', hatc: '#aeb8bd', beard: '#3d2415', held: 'spear', off: 'round', offc: '#b1262b', legs: '#e6d3a6', offx: 70},
  'Veil bearer': {robe: '#7a1f2b', long: 1, trim: GOLD, hair: '#3d2415', beard: '#3d2415', off: 'veil', offx: 66, offy: 150, held: 'staff', cloak: '#e0ac45', clavi: 1},
  'Monk': {robe: '#3a2c28', long: 1, trim: '#8a6a4a', hat: 'hood', hatc: '#4d3a33', beard: '#b8ada0', beardLong: 1, held: 'staff', belt: '#c98b3c', scarf: '#5b4238'},
  'Beauty': {robe: '#c2476b', long: 1, woman: 1, hair: '#e3b04b', skin: '#f3cfa6', necklace: 1, held: 'cloth', off: 'mirror', offx: 66, offy: 140, cloak: '#4b7f86', trim: GOLD},
  'Kostantis': {robe: '#7d8f8a', kind: 'man', skin: '#c3c7a8', hair: '#3b3a34', cloak: '#4a4a58', held: 'sword', turn: 24, trim: '#c9b58a', legs: '#6a6f66', scarf: '#a89a7a', eyes: '#e9efc4', brow: '#3b3a34'},
  'Maximou': {robe: '#6b2f7a', woman: 1, armour: '#e0ac45', hat: 'plume', hatc: '#e0ac45', hair: '#4a2b18', long: 0, held: 'javelin', off: 'round', offc: '#4b7f86', legs: '#e6d3a6', boots: '#6b2f7a', skin: '#d9a172'},
  'Hardrada': L2(RUS, {robe: '#27406b', held: 'greataxe', cloak: '#b1262b', beard: '#d98a35', hatc: '#d9a441', big: 1.1, turn: 18}),
  'Master builder': {robe: '#c98b3c', hair: '#4a3423', beard: '#4a3423', held: 'hammer', trim: '#7a1f2b', hat: 'cap', hatc: '#4b7f86', scarf: '#e6d3a6', legs: '#6b5a3c', belt: '#5b3420'},
  'Symeon': {robe: '#6b5a3c', long: 1, hat: 'hood', hatc: '#4a3f30', beard: '#efe8d8', beardLong: 1, halo: 1, held: 'scroll', pillar: 1, turn: 6},
  'Reader': L2(WITCH, {robe: '#3f2f5c', hat: 'witch', hatc: '#2f2347', held: 'book', turn: -6}),
  'Cauldron witch': L2(WITCH, {robe: '#4f6b3a', hat: 'shawl', hatc: '#7a1f2b', held: 'ladle', off: 'cauldron', offx: 74, offy: 196, offFront: 1}),
  'Evil eye': L2(WITCH, {robe: '#27406b', hat: 'shawl', hatc: '#4b7f86', held: 'hand', front: G(El(0, 0, 24, 24, '#2a6fb0') + El(0, 0, 16, 16, '#f7eedb', 1.5) + El(0, 0, 10, 10, '#7cc4e8', 1.5) + El(0, 0, 5, 5, INK, 0), 'translate(154 124)')}),
  'Star caller': L2(WITCH, {robe: '#1f2f57', trim: '#ffd76a', hat: 'witch', hatc: '#1f2f57', held: 'star', cloak: '#3f2f5c'}),
  'Whirling witch': L2(WITCH, {robe: '#8a3b2c', hat: 'witch', hatc: '#3b2a28', held: 'broom', turn: 38, hair: '#b1562c'}),
  'Infirmarian': L2(KNIGHT, {long: 1, armour: 0, robe: '#26242b', hat: 'coif', hatc: '#e9e4d4', held: 'cup', off: 'box', sleeve: '#26242b'}),
  'Brother in arms': L2(KNIGHT, {hat: 'coif', hatc: '#8d979c', held: 'sword', off: 'tall', offc: '#8e1f28', offx: 74, offy: 158}),
  'Mace brother': L2(KNIGHT, {hat: 'nasal', hatc: '#aeb8bd', held: 'mace', beard: '#6b3b1f', cloak: '#26242b'}),
  'Chaplain': L2(KNIGHT, {long: 1, armour: 0, robe: '#e9e4d4', cross: '#8e1f28', sleeve: '#e9e4d4', trim: '#8e1f28', hair: '#8d8478', held: 'censer', turn: 0, off: 'book', offc: '#8e1f28', cloak: '#26242b'}),
  'Crossbow sergeant': L2(KNIGHT, {robe: '#8e1f28', cross: '#f3efe2', hat: 'cap', hatc: '#6d787d', held: 'crossbow', turn: 0, hx: 140}),
  'Drummer': L2(RAIDER, {robe: '#c98b3c', held: 'sticks', off: 'drum', offc: '#8e1f28', offx: 98, offy: 156, offFront: 1}),
  'Emir': L2(RAIDER, {robe: '#8e1f28', armour: '#d9a441', cloak: '#efe3c4', held: 'spear', hatc: '#2f6f5e', big: 1.06}),
  'Archer': L2(RAIDER, {robe: '#3f6f9a', skin: '#5e3d2a', beard: 0, held: 'bow', turn: 0, hatc: '#c98b3c'}),
  'Ghulam': L2(RAIDER, {robe: '#4b3a6b', armour: '#9aa4a9', hat: 'helmet', beard: 0, moustache: '#251a16', held: 'sabre', off: 'round', offc: '#2f6f5e'}),
  'Camel rider': L2(RAIDER, {camel: 1, robe: '#efe3c4', held: 'spear', hatc: '#8e1f28', trim: '#8e1f28', sleeve: '#d9caa6'}),
  'Shield wall': L2(HERETIC, {held: 'spear', off: 'tall', offc: '#6b5a3c', offx: 82, offy: 158, offFront: 1}),
  'Spear hedge': L2(HERETIC, {robe: '#7d4a2c', held: 'spear', turn: 48, hatc: '#c98b3c', cloak: 0}),
  'Gatekeeper': L2(HERETIC, {robe: '#4a5a4a', held: 'rock', turn: 0, hy: 130, big: 1.08, beardLong: 1}),
  'Armourer': L2(HERETIC, {armour: 0, robe: '#5b2f28', hat: 0, hair: '#2b1f1a', held: 'hammer', scarf: '#8f7a4e', cloak: 0}),
  'Preacher': L2(HERETIC, {armour: 0, long: 1, robe: '#8f8468', hat: 0, hair: '#e6ddc8', beard: '#e6ddc8', beardLong: 1, held: 'book', turn: -6, cloak: '#4a4238'}),
  'Rung climber': L2(DEMON, {held: 'hand', ladder: 1}),
  'Chain demon': L2(DEMON, {skin: '#7a3a34', sleeve: '#6b322e', legs: '#6b322e', tail: '#7a3a34', robe: '#54262a', held: 'chain', turn: 0}),
  'Bow demon': L2(DEMON, {skin: '#4a5a4a', sleeve: '#3f4d40', legs: '#3f4d40', tail: '#4a5a4a', robe: '#303d34', held: 'bow', turn: 0}),
  'Tempter': L2(DEMON, {wings: 0, long: 1, robe: '#8a6a2c', trim: '#ffd76a', ribs: 0, held: 'cup', skin: '#6e5a70'}),
  'Winged demon': L2(DEMON, {skin: '#3f5068', sleeve: '#364558', legs: '#364558', tail: '#3f5068', robe: '#2b3548', wings: '#27406b', fly: 1, held: 'hand'}),
  'Shover': L2(OGRE, {robe: '#8a6a3c', fat: .75, hair: '#4a2b18', held: 'hand'}),
  'Pouncer': L2(OGRE, {robe: '#6b3b1f', skin: '#a8956a', sleeve: '#a8956a', legs: '#968458', hair: '#8e3a22', held: 'hand', fat: .35}),
  'Boulder thrower': L2(OGRE, {robe: '#4f6b3a', skin: '#b87a50', sleeve: '#b87a50', hair: '#2b1f1a', beard: '#2b1f1a', held: 'rock', turn: 0, hy: 116}),
  'Stomper': L2(OGRE, {robe: '#7a1f2b', hair: '#cfc5b4', beard: '#cfc5b4', skin: '#c79a72', sleeve: '#c79a72', boots: '#3b2a20', held: 'hand', fat: .5}),
  'Host': L2(OGRE, {robe: '#4b7f86', hat: 'crown', hair: '#4a2b18', beard: '#4a2b18', held: 'club', cloak: '#6b2f7a', wild: 0}),
  'Mandrakoukos': L2(IMP, {held: 'crutch', small: .95, hat: 'crown', skin: '#6b4a33', cloak: '#7a1f2b'}),
  'Malaganas': L2(IMP, {skin: '#a8713a', sleeve: '#a8713a', robe: '#8a5a30', held: 'bell', turn: 0, tail: '#a8713a', scarf: '#c2476b'}),
  'Malaperdas': L2(IMP, {skin: '#5f6b3f', sleeve: '#5f6b3f', robe: '#4f5a34', held: 'ladle', fat: .4, hoof: 0, legs: '#5f6b3f', boots: '#3b2a20', tail: '#5f6b3f'}),
  'Kolovelonis': L2(IMP, {skin: '#8d6a72', sleeve: '#8d6a72', robe: '#6e4f58', thin: 1, held: 'knife', tail: '#8d6a72', tall: 1.12}),
  'Stravolaimis': L2(IMP, {skin: '#7a7d83', sleeve: '#7a7d83', robe: '#5b5e66', held: 'net', turn: 0, headAt: 'rotate(38 100 88)', tail: '#7a7d83'}),
  'Fresh dead': L2(DEAD, {small: .74, held: 'hand', hat: 'bandage', buried: 1}),
  'Eater': L2(DEAD, {robe: '#8f7a64', hair: '#5b4a3a', wild: 1, held: 'hand', skin: '#b08f7a', sleeve: '#8f7a64'}),
  'Grave opener': L2(DEAD, {robe: '#5b5348', hat: 'hood', hatc: '#3f3a34', held: 'spade', sleeve: '#4f483e'}),
  'Tympaniaios': L2(DEAD, {fat: .8, skin: '#9a7f86', robe: '#b9a78e', legs: '#8a7078', held: 'hand', hair: '#4a3a3c'}),
  'Night caller': L2(DEAD, {long: 1, robe: '#3b3a4c', trim: '#6a688a', skin: '#b9c4c9', hair: '#1f1c26', cloak: '#26242f', held: 'torch', sleeve: '#33324a'}),
  'First dancer': L2(NYMPH, {robe: '#e58fa5', hair: '#8a4a22', held: 'cloth'}),
  'Dust whirl': L2(NYMPH, {robe: '#d6b27a', hair: '#c98a3c', held: 'hand', whirl: 1}),
  'Spring maiden': L2(NYMPH, {robe: '#5fa7b0', hair: '#2f5a4a', held: 'jug', turn: 24}),
  'Kerchief': L2(NYMPH, {robe: '#f3ead2', trim: '#b1262b', hair: '#3b2418', hat: 'shawl', hatc: '#f7f0dc', held: 'cloth'}),
  'Voice taker': L2(NYMPH, {robe: '#7f9a5a', hair: '#e3b04b', held: 'bell', turn: 0, necklace: 1}),
  'Prince of the Rus': L2(RUS, {robe: '#e9dfc6', armour: '#9aa4a9', hat: 'fur', hatc: '#b1262b', beard: 0, moustache: '#c98a3c', held: 'sword', cloak: '#f3ead2', trim: '#b1262b', big: 1.06}),
  'Boatman': L2(RUS, {armour: 0, robe: '#4b7f86', hat: 0, hair: '#d98a35', held: 'oar', cloak: 0}),
  'Axeman': L2(RUS, {held: 'axe', off: 'round', offc: '#27406b', big: 1.04}),
  'Volkhv': L2(RUS, {armour: 0, long: 1, robe: '#6d7f8a', hat: 0, hair: '#efe8d8', beard: '#efe8d8', beardLong: 1, held: 'idol', cloak: '#7a5a3c'}),
  'Spear guard': L2(RUS, {robe: '#5b4a6b', held: 'spear', off: 'kite', offc: '#8e1f28', cloak: 0}),
  'Lamia': L2(BROOD, {robe: '#4f7a5a', skin: '#b9b98a', hair: '#2b3a26', held: 'hand', serpent: 1, necklace: 1, big: 1.1}),
  'Mormo': L2(BROOD, {robe: '#8e3a22', skin: '#a87a7a', hair: '#26181c', kind: 'demon', held: 'hand', long: 1, eyes: '#f7eedb'}),
  'Empousa': L2(BROOD, {robe: '#5b2a3c', hair: '#e8742c', hat: 'flames', held: 'cloth', long: 0, bronze: 1, legs: '#c9b08c', boots: '#c9b08c', skin: '#e2ad8c'}),
  'Gello': L2(BROOD, {robe: '#6d6a80', skin: '#c4c9c0', hair: '#8f8f9c', held: 'cup', cloak: '#3a3850'}),
  'Akko': L2(BROOD, {robe: '#7a5a2c', hair: '#5b5b5b', held: 'sack', turn: 0, hy: 132, hat: 'shawl', hatc: '#4a3a4c', fat: .15}),
  'House snake': {beast: 'snake'}, 'Tree spirit': {beast: 'tree'}, 'Threshing floor bull': {beast: 'bull'}, 'Spring spirit': {beast: 'spring'}, 'Cistern spirit': {beast: 'cistern'},
};
HELD.spade = () => Pa('M0 40 L0 -46', 'none', 7, INK) + Pa('M0 39 L0 -46', 'none', 4, '#9a6a38') + Pa('M-13 -46 L13 -46 L11 -74 Q0 -88 -11 -74 Z', '#8d979c');

const BEASTS = {
  snake: () => { const c = '#4f7a3a', b = d => Pa(d, 'none', 34, INK) + Pa(d, 'none', 28, c) + Pa(d, 'none', 10, '#c9c96a', 'stroke-dasharray="3 13"'); return b('M40 214 Q100 234 150 214 Q176 196 140 184 Q90 174 62 184') + b('M62 184 Q42 160 90 156 Q140 154 120 120 Q100 96 112 74') + G(Pa('M92 72 Q88 40 122 40 Q164 44 170 66 Q160 84 126 86 Q96 90 92 72 Z', c) + El(132, 58, 8, 8, '#f3d36a') + El(134, 58, 3, 6, INK, 0) + Pa('M128 78 Q150 80 168 68', 'none', 3) + Pa('M168 70 L186 74 L194 68 M186 74 L194 82', 'none', 3, '#b1262b') + Pa('M104 38 L108 22 L116 34 L124 20 L130 36 Z', GOLD), '', 'arm head'); },
  tree: () => Pa('M70 232 Q84 190 74 140 Q70 110 82 96 L120 96 Q132 112 126 142 Q118 190 134 232 Q118 222 110 232 Q100 220 92 232 Q82 222 70 232 Z', '#7a5230') + Pa('M84 200 Q90 160 84 130 M112 210 Q110 170 116 130', 'none', 2.5, '#4f3318') + Pa('M78 128 Q44 120 30 90 M34 104 Q22 104 14 96', 'none', 9, INK) + Pa('M78 128 Q44 120 30 90 M34 104 Q22 104 14 96', 'none', 5, '#7a5230') + [[60, 50, 34], [100, 30, 38], [142, 52, 34], [80, 74, 26], [124, 76, 26]].map((p, i) => El(p[0], p[1], p[2], p[2] * .82, ['#4f7a3a', '#5f8c42', '#456b34'][i % 3])).join('') + [[52, 42], [92, 24], [136, 46], [112, 60], [76, 66]].map(p => El(p[0], p[1], 5, 5, '#b1262b', 2)).join('') + El(90, 124, 9, 7, '#f3d36a') + El(113, 124, 8, 7, '#f3d36a') + El(92, 124, 3, 4, INK, 0) + El(115, 124, 3, 4, INK, 0) + Pa('M86 148 Q102 162 118 146 Q102 152 86 148 Z', '#2f1c0f') + G(Pa('M124 130 Q156 124 172 146 M160 134 Q172 128 182 132 M166 142 Q178 152 178 164', 'none', 11, INK) + Pa('M124 130 Q156 124 172 146 M160 134 Q172 128 182 132 M166 142 Q178 152 178 164', 'none', 6, '#7a5230'), '', 'arm'),
  bull: () => { const c = '#5b2f28'; return Pa('M34 118 Q14 126 18 160 M18 160 L12 172 L24 172 Z', 'none', 5) + Pa('M44 164 L40 232 L56 232 L62 176 Z M66 172 L68 232 L84 232 L86 176 Z M118 172 L118 232 L134 232 L138 174 Z M138 160 L146 232 L162 232 L158 158 Z', dark(c, .2)) + Pa('M30 128 Q34 98 80 100 Q110 76 142 96 Q172 118 160 160 Q140 184 90 180 Q34 182 30 128 Z', c) + Pa('M50 116 Q46 140 58 162 M96 108 Q90 140 100 168', 'none', 2.4, light(c, .3)) + G(Pa('M136 92 Q150 70 172 80 Q192 96 184 126 Q178 144 162 142 Q142 134 136 92 Z', c) + Pa('M146 82 Q120 70 128 46 Q136 62 158 70 Z M170 80 Q194 72 194 46 Q184 58 164 70 Z', CREAM) + El(162, 100, 7, 7, '#f3d36a') + El(164, 100, 3, 4, INK, 0) + El(178, 128, 9, 9, '#c98a7a') + El(180, 136, 5, 5, 'none', 3, GOLD) + Pa('M138 100 L122 106 L138 112 Z', c), '', 'arm head') + Pa('M60 176 q8 8 14 2', 'none', 3) + Pa('M70 104 Q100 92 132 100', 'none', 6, GOLD); },
  spring: () => Pa('M30 232 Q34 196 60 196 Q50 150 74 116 L126 116 Q150 150 140 196 Q168 198 170 232 Z', '#5fa7b0') + Pa('M66 210 Q78 160 82 128 M100 220 Q104 170 100 130 M134 210 Q124 160 120 128', 'none', 3, '#c5e6e4') + Pa('M42 226 Q58 212 74 226 Q92 212 108 226 Q126 212 142 226 Q154 214 164 226', 'none', 3, '#e4f5f1') + G(face({woman: 1, skin: '#a9d3cf', hair: '#2f6f7a', long: 1, pupil: '#1f4f5a', hat: 'wreath'}), '', 'head') + G(Pa('M118 116 Q142 118 152 142', 'none', 16, INK) + Pa('M118 116 Q142 118 152 142', 'none', 11, '#7fbfc2') + Pa('M150 140 Q172 122 178 144 Q180 160 164 158 Q152 156 150 140 Z', '#a9dcdc') + El(188, 130, 4, 6, '#a9dcdc', 2) + El(178, 118, 3, 5, '#a9dcdc', 2), '', 'arm'),
  cistern: () => Pa('M36 232 L36 196 L164 196 L164 232 Z', '#9a8d78') + Pa('M36 208 L164 208 M58 196 L58 208 M92 196 L92 208 M128 196 L128 208 M46 208 L46 232 M76 208 L76 232 M110 208 L110 232 M144 208 L144 232', 'none', 2.2, '#5f5546') + El(100, 196, 64, 12, '#1f2f3c') + Pa('M62 196 Q52 130 84 100 L118 100 Q150 130 138 196 Q100 206 62 196 Z', '#2f4a5c') + Pa('M76 184 Q74 140 90 116 M122 186 Q128 144 114 116', 'none', 2.6, '#6f9aa8') + G(face({skin: '#3f6272', kind: 'man', angry: 1, eyes: '#d6f08a', pupil: '#1c2b33', hair: '#1c2b33', beard: '#1c2b33', beardLong: 1, wild: 1, brow: '#111c22'}), '', 'head') + G(Pa('M122 118 Q152 120 162 152', 'none', 18, INK) + Pa('M122 118 Q152 120 162 152', 'none', 13, '#2f4a5c') + Pa('M156 150 L150 170 M163 152 L163 174 M169 149 L177 168', 'none', 7, INK) + Pa('M156 150 L150 170 M163 152 L163 174 M169 149 L177 168', 'none', 3.5, '#3f6272'), '', 'arm'),
};
function figure(name) {
  const o = LOOKS[name]; if (!o) throw new Error('no picture of ' + name);
  let s;
  if (o.beast) s = BEASTS[o.beast]();
  else {
    s = person(o);
    if (o.camel) s = Pa('M52 170 L46 232 L58 232 L66 178 Z M76 176 L76 232 L88 232 L92 178 Z M122 176 L124 232 L136 232 L138 176 Z M142 168 L150 232 L162 232 L156 164 Z', '#b98a50') + G(s, 'translate(34 -8) scale(.62)') + Pa('M34 146 Q40 124 70 128 Q100 104 126 128 Q146 122 152 104 Q152 74 166 66 Q188 62 192 78 Q190 88 172 90 Q172 130 158 160 Q130 188 90 184 Q36 186 34 146 Z', '#cfa063') + Pa('M176 74 l1 0', 'none', 6) + Pa('M184 84 Q178 88 172 84', 'none', 2) + Pa('M66 128 Q96 110 126 130 L122 158 Q96 166 72 156 Z', '#8e1f28') + Pa('M70 150 Q96 160 122 152', 'none', 5, GOLD) + Pa('M34 140 Q22 150 26 170', 'none', 5);
    if (o.pillar) s = Pa('M64 232 L70 176 L130 176 L136 232 Z', '#d9caa6') + Pa('M84 184 L82 230 M100 184 L100 232 M116 184 L118 230', 'none', 2.4, '#9a8d6a') + Pa('M56 164 L144 164 L138 178 L62 178 Z', '#efe3c4') + G(s, 'translate(22 -6) scale(.78 .74)');
    if (o.ladder) s = Pa('M150 232 L176 40 M176 232 L200 48', 'none', 6, '#8a6a3c') + [0, 1, 2, 3, 4, 5].map(i => Pa(`M${153 + i * 4.2} ${206 - i * 30} L${179 + i * 3.8} ${206 - i * 30}`, 'none', 5, '#a8845a')).join('') + s;
    if (o.serpent) s = Pa('M60 200 Q30 236 80 230 Q140 224 168 232 Q196 222 178 204', 'none', 28, INK) + Pa('M60 200 Q30 236 80 230 Q140 224 168 232 Q196 222 178 204', 'none', 22, '#4f7a5a') + s;
    if (o.bronze) s += Pa('M106 178 L124 178 L126 222 Q138 226 136 233 L106 233 Z', '#c98b3c') + Pa('M108 190 L124 190 M108 202 L125 202', 'none', 2, '#7a4b28');
    if (o.whirl) s = G(s, 'translate(10 -14) scale(.9)') + Pa('M36 150 Q100 178 166 146 M44 176 Q104 202 160 172 M56 202 Q104 222 146 198 M74 222 Q104 234 130 220', 'none', 9, 'rgba(214,178,122,.85)') + Pa('M36 146 Q100 172 166 142 M46 172 Q104 196 158 168 M60 198 Q104 216 144 194', 'none', 3, '#f3e2bd');
    if (o.buried) s += Pa('M36 233 Q60 198 100 206 Q146 196 166 233 Z', '#6b4c2c') + El(70, 222, 5, 4, '#4a3420', 0) + El(120, 220, 6, 4, '#4a3420', 0);
  }
  const k = o.big || o.small || 1, tall = o.tall || 1, fly = o.fly ? -18 : 0;
  return `<svg class="figure" viewBox="0 0 200 240"><g transform="translate(100 ${232 + fly}) scale(${k} ${k * tall}) translate(-100 -232)">${s}</g></svg>`;
}
function portrait(name) {   // the head alone, for the order of turns and the small places
  const o = LOOKS[name], box = o.beast ? {snake: '84 14 116 100', bull: '110 34 92 110', tree: '30 60 140 110'}[o.beast] || '50 0 100 110' : o.camel ? '50 -14 100 100' : o.pillar ? '48 -10 104 104' : o.headAt ? '76 6 104 104' : '48 -8 104 108';
  return figure(name).replace('viewBox="0 0 200 240"', `viewBox="${box}"`).replace('class="figure"', 'class="portrait"');
}
if (typeof module !== 'undefined') module.exports = {figure, portrait, LOOKS};
