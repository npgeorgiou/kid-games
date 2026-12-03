#!/usr/bin/env python3
"""Paints every brush's picture for the brush popup (owner 3 Dec: his zigzag painted by the brush itself, slow at the top, full speed at the
bottom) with the game's own paintPreview, and saves them in lib/previews.json (brush name -> picture). Run after build.py and after any change
to how a brush paints, to the speed settings' defaults or to the sizes; then build again. About a minute."""
import json, pathlib
from playwright.sync_api import sync_playwright
here = pathlib.Path(__file__).resolve().parent.parent
SIDE = 280  # px each picture is kept at: the popup's biggest picture on a screen with 1.5 pixels a point
PAINT = r"""async ([id, side]) => {
  const p = PRESETS.get(id); await Promise.all(named(p).map(decode));
  return paintPreview(p, side).toDataURL('image/webp', 0.85);
}"""
with sync_playwright() as pw:
    br = pw.chromium.launch(); pg = br.new_page()
    pg.goto((here / 'coloring-book.html').as_uri()); pg.wait_for_function('window.__cb && __cb.ready', timeout=180000)
    out = {i: pg.evaluate(PAINT, [i, SIDE]) for i in pg.evaluate('[...PRESETS.keys()]')}
    br.close()
(here / 'lib' / 'previews.json').write_text(json.dumps(out, ensure_ascii=False))
print(len(out), 'pictures,', sum(len(v) for v in out.values()) // 1024, 'KB')
