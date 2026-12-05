#!/usr/bin/env python3
"""Fits every brush's size factors (experiments/krita/candidates/list.json) so its stroke is as wide as the size button's circle
(owner 3 Dec: every brush draws at the circle's size, no more, no less; measured across, down and on both diagonals, as not every brush is
as wide in every direction). Run after build.py; build again after it. Names given: only those brushes.

1. Each brush, as the game makes it (makeBrush), paints four straight lines at a finger's usual speed (550 px a second, a point every 8 ms,
   full pressure) at each size, straight through the game's stroke code: across, down, and the two diagonals.
2. A line's width is the band across it, first to last, where paint shows (alpha over SEEN) at least SPREAD as often along the line's middle as where it shows most
   (owner 5 Dec: textured brushes painted wider than the circle when the width was where the average paint is a tenth of the most).
3. The factor is scaled so the circle sits in the middle of the narrowest and the widest direction (circle / the square root of their
   product: as much too wide one way as too narrow the other), and the lines painted again, until within 2% (at most ROUNDS times)."""
import json, pathlib, sys
from playwright.sync_api import sync_playwright
here = pathlib.Path(__file__).resolve().parent.parent
LIST = here / 'experiments' / 'krita' / 'candidates' / 'list.json'
ROUNDS = 4
SEEN, SPREAD = 20, 0.05  # alpha a place must have to show paint; the share of the line's places showing it, of the most anywhere across
FIT = r"""async (id) => {
  const p = PRESETS.get(id); await Promise.all(named(p).map(decode));
  const fix = SIZES.map((r) => fixAt(p, r)), out = []; p.sizeFix = fix.slice();  // one factor per size, starting from what it has
  for (let k = 0; k < SIZES.length; k++) {
    const want = 2 * SIZES[k];
    for (let round = 0; round < %d; round++) {
      p.sizeFix[k] = fix[k]; const b = makeBrush(p, k); KritaBrush.prepare(b, assets); useStrength(b, p, 1);
      const D = Math.ceil(diameter(p, k)), S = 700 + 4 * D, L = new ImageData(S, S), c = S / 2, widths = [];
      for (const [dx, dy] of [[1, 0], [0, 1], [Math.SQRT1_2, Math.SQRT1_2], [Math.SQRT1_2, -Math.SQRT1_2]]) {  // across, down, the diagonals
        L.data.fill(0); if (L.data.height) L.data.height.fill(0);
        const s = KritaBrush.stroke(L, b, [30, 140, 40], assets, 'speed', 1), half = 350; let t = 0; s.down(c - dx * half, c - dy * half, 0, null);
        for (let d = -half + 4.4; d <= half; d += 4.4) { t += 8; s.move(c + dx * d, c + dy * d, t); } s.end();
        const prof = [];  // across the line (steps of one px): how many places along its middle 300 px show paint
        for (let o = -2 * D; o <= 2 * D; o++) { let n = 0; for (let a = -150; a < 150; a += 2) { const x = Math.round(c + dx * a - dy * o), y = Math.round(c + dy * a + dx * o); n += L.data[(y * S + x) * 4 + 3] > SEEN; } prof.push(n); }
        const top = Math.max(...prof), on = prof.map((v, i) => (v >= top * SPREAD ? i : -1)).filter((i) => i >= 0); if (top) widths.push(on[on.length - 1] - on[0] + 1);  // from its first such place to its last: a dotted or striped pattern's gaps inside are still the stroke
      }
      if (!widths.length) break;  // paints nothing on bare paper (a blender): its factor stays
      const width = WIDEST ? Math.max(...widths) : Math.sqrt(Math.min(...widths) * Math.max(...widths));  // --widest: never wider than the circle in any direction (owner 5 Dec, for brushes he names)
      if (Math.abs(width - want) <= want * 0.02) break;
      fix[k] = Math.min(20, Math.max(0.05, fix[k] * want / width));
    }
    out.push(+fix[k].toFixed(3));
  }
  return out;
}""".replace("WIDEST", "true" if "--widest" in sys.argv else "false").replace("SEEN", str(SEEN)).replace("SPREAD", str(SPREAD)) % ROUNDS
tools = json.loads(LIST.read_text(encoding='utf-8'))
with sync_playwright() as pw:
    br = pw.chromium.launch(); pg = br.new_page()
    pg.goto((here / 'el-greco.html').as_uri()); pg.wait_for_function('window.__cb && __cb.ready', timeout=180000)
    only = set(a for a in sys.argv[1:] if a != '--widest')  # brush names to fit again (default: every brush)
    for tool, presets in tools:
        for p in presets:
            if not only or p[2] in only: p[3] = pg.evaluate(FIT, p[2]); print(tool, '|', p[2], p[3], flush=True)
    br.close()
LIST.write_text(json.dumps(tools, ensure_ascii=False, indent=0))
