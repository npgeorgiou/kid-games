// SECTION: EFFECTS -- what tiles do to monsters, drawn on any canvas (build-test.js puts this file into the page)
// 1. Everything starts at the edge of the tile it comes from, never on it, and lands on the tiles it hits. 2. Each kind travels its own way:
// lightning jumps monster to monster, a fireball flies its whole line, a knife flies one tile, all else is thrown in an arc. 3. What it hits flashes as it lands.
// e: {kind, from, dir, hits: [{at, from}]}; k: 0 to 1; xy(i): the centre of tile i; cell: a tile's size; pic(name, x, y, size, color)
const HOP = 260, FLY = 420, FLASH = 320;   // milliseconds: a jump of the lightning, a flight, a flash
const hopOf = (hits, h) => { const last = hits.find(o => o.at === h.from); return last ? hopOf(hits, last) + 1 : 0; };
const flies = e => (e.kind === 'fire' || e.kind === 'knife') && e.dir >= 0;
const blastTime = e => flies(e) || e.hits.length ? (e.kind === 'bolt' ? HOP * (1 + Math.max(...e.hits.map(h => hopOf(e.hits, h)))) : FLY) + FLASH : 1;
const HEADING = [-Math.PI / 2, Math.PI / 2, Math.PI, 0];   // the angle of up, down, left, right
const fireTurn = dir => HEADING[dir] - Math.PI * .75;   // turns the fireball's picture, which flies down and left, to fly that way
const part = v => Math.max(0, Math.min(1, v)), glide = v => v * v * (3 - 2 * v);
// A filled path from a viewBox, centred, its longer side `size` long.
function drawPath(g, path, view, x, y, size, color) {
  const k = size / Math.max(view[2], view[3]);
  g.save(); g.translate(x, y); g.scale(k, k); g.translate(-view[0] - view[2] / 2, -view[1] - view[3] / 2); g.fillStyle = color; g.fill(path); g.restore();
}
// a point on the arc from a to b, `high` above the straight line in its middle
const onArc = ([a, b], [c, d], v, high) => [a + (c - a) * v, b + (d - b) * v - high * Math.sin(Math.PI * v)];
function flash(g, [x, y], v, cell, [outer, inner]) {
  if (v <= 0 || v >= 1) return;
  const r = cell * (.16 + .26 * Math.sqrt(v));
  g.save(); g.globalAlpha = (1 - v) * .8; g.fillStyle = outer; g.beginPath(); g.arc(x, y, r, 0, 7); g.fill();
  g.fillStyle = inner; g.beginPath(); g.arc(x, y, r * .6 * (1 - v), 0, 7); g.fill();
  g.strokeStyle = inner; g.lineCap = 'round'; g.lineWidth = cell * .025;
  for (let n = 0; n < 8; n++) { const c = Math.cos(n * Math.PI / 4 + .3), s = Math.sin(n * Math.PI / 4 + .3); g.beginPath(); g.moveTo(x + c * r * 1.05, y + s * r * 1.05); g.lineTo(x + c * r * 1.3, y + s * r * 1.3); g.stroke(); }
  g.restore();
}
// a jagged line from a towards b, drawn as far as `v`; its shape changes with `beat`
function zigzag(g, [a, b], [c, d], v, beat, cell) {
  const N = 9, nx = -(d - b), ny = c - a, len = Math.hypot(nx, ny), points = [];
  for (let n = 0; n <= N; n++) {
    const u = Math.min(n / N, v), r = Math.sin((n + 1) * 91.7 + beat * 47.3) * 43758.5, off = n === 0 || n === N ? 0 : (r - Math.floor(r) - .5) * cell * .22;
    points.push([a + (c - a) * u + nx / len * off, b + (d - b) * u + ny / len * off]); if (n / N >= v) break;
  }
  g.save(); g.lineJoin = g.lineCap = 'round';
  for (const [width, color] of [[.075, 'rgba(79,150,235,.55)'], [.028, '#eaf6ff']]) { g.beginPath(); points.forEach(([x, y], n) => n ? g.lineTo(x, y) : g.moveTo(x, y)); g.lineWidth = cell * width; g.strokeStyle = color; g.stroke(); }
  g.restore();
}
function paintBlast(g, e, k, xy, cell, pic) {
  const t = k * blastTime(e), pitch = xy(1)[0] - xy(0)[0];
  const edge = (from, [x, y]) => { const [a, b] = xy(from), far = Math.hypot(x - a, y - b); return [a + (x - a) * cell * .5 / far, b + (y - b) * cell * .5 / far]; };
  if (e.kind === 'bolt') {
    const last = blastTime(e) - FLASH;
    for (const h of e.hits) {
      const hop = hopOf(e.hits, h), since = t - hop * HOP, to = xy(h.at); if (since <= 0) continue;
      g.save(); g.globalAlpha = 1 - part((t - last) / FLASH); zigzag(g, hop ? xy(h.from) : edge(h.from, to), to, part(since / HOP), t / 80 | 0, cell); g.restore();
      flash(g, to, (since - HOP) / FLASH, cell, ['#4f96eb', '#eaf6ff']);
    }
  } else if (flies(e)) {
    const [a, b] = xy(e.from), [dx, dy] = [[0, -1], [0, 1], [-1, 0], [1, 0]][e.dir], tiles = e.kind === 'fire' ? 2 : 1, start = cell * .5, whole = pitch * tiles, along = start + (whole - start) * part(t / FLY);
    if (t < FLY) {
      const at = n => [a + dx * n, b + dy * n];
      if (e.kind === 'fire') for (let n = 5; n > 0; n--) { const [x, y] = at(Math.max(start, along - n * cell * .1)); g.save(); g.globalAlpha = .5 - n * .08; g.fillStyle = '#e8792b'; g.beginPath(); g.arc(x, y, cell * (.15 - n * .018), 0, 7); g.fill(); g.restore(); }
      g.save(); g.translate(...at(along)); g.rotate(e.kind === 'fire' ? fireTurn(e.dir) : HEADING[e.dir] + Math.PI / 2); pic(e.kind, 0, 0, cell * .4, e.kind === 'fire' ? '#ffb347' : '#ffffff'); g.restore();
    }
    for (const h of e.hits) { const far = Math.hypot(xy(h.at)[0] - a, xy(h.at)[1] - b); flash(g, xy(h.at), (t - FLY * (far - start) / (whole - start)) / FLASH, cell, e.kind === 'fire' ? ['#e8792b', '#ffe0a0'] : ['#8d97a8', '#ffffff']); }
  } else for (const h of e.hits) {
    const to = xy(h.at), v = part(t / FLY);
    if (v < 1) pic(e.kind, ...onArc(edge(h.from, to), to, glide(v), cell * .35), cell * .36, e.kind === 'poison' ? '#c58cff' : '#fff2d6');
    flash(g, to, (t - FLY) / FLASH, cell, e.kind === 'poison' ? ['#7a3d9a', '#d9b3ff'] : ['#e8792b', '#ffe0a0']);
  }
}
