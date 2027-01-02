#!/usr/bin/env python3
"""The user's rules for the unit maker's shields and lists, checked on the built page: python3 unit_maker/test_maker.py   (needs playwright and Chrome; about 1 minute)
Every faction and culture is opened in the Shields view as he does, and every shield made there is measured against its template.
A failed line names the rule in his words, then up to five shields that break it."""
import os, sys, time
from playwright.sync_api import sync_playwright
PAGE = 'file://' + os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'unit_maker.html'))
# what a made shield must keep of its template; each gives the breaches as text
MADE = """() => {
  const out = {}, bad = (rule, text) => { (out[rule] ||= []).push(text); }, RULES = [
    'the borders reach as far in as in the template', 'every symbol stands at all its places', 'a pair is reversed as in the template',
    'no symbol cuts into the line of a divided field', 'a sign on its own disc stands only in the middle of a round shield',
    'a piece is about as big as the one in the template', 'a template is used on its own kind of shield'];
  for (const r of RULES) out[r] = [];
  let pairs = 0, turned = 0, n = 0;
  for (const [home, C] of Object.entries(made)) for (const c of C) {
    const L = layouts.get(c.used[0]), name = `${home}: ${c.used.join(' + ')} on ${c.sh.name}`, wide = c.sh.W / (50 * (L.sign ? 1 : L.aspect)), edges = L.parts.filter(p => p.role === 'route' && p.kind === 'edge'); n++;
    const reach = edges.length ? Math.max(...edges.map(p => p.off + p.t)) * 50 * Math.min(1, wide) : 0;
    if (!L.bands && Math.abs(reach - c.edgeTh) > .5) bad(RULES[0], `${name}: ${c.edgeTh.toFixed(1)}, not ${reach.toFixed(1)}`);
    const parts = L.parts.filter(p => !p.extra && ['main', 'decoration', 'whole'].includes(p.role) && p.slots.length);
    for (const p of parts) {
      const q = c.places.find(q => q.label === p.label && q.role === p.role), m = q?.piece;
      if (!q || q.spots.length !== p.slots.length || !q.rings.length || q.rings.length % q.spots.length) { bad(RULES[1], `${name}: ${p.label}`); continue; }
      const each = q.rings.length / q.spots.length, by = c.sh.boss ? c.sh.boss[1] : 0;
      if (q.spots.length === 2 && q.role === 'decoration') {
        const [a, b] = q.spots, up = Math.abs(a[0] - b[0]) < 1.5 && Math.abs(a[1] + b[1] - 2 * by) < 2, side = Math.abs(a[1] - b[1]) < 1.5 && Math.abs(a[0] + b[0]) < 2, own = pieceNamed.get(L.name + ', ' + p.label);
        const plain = [p.slots[1][2], p.slots[1][3]], [, , t0, m0] = p.slots[0], want = up ? [180 - t0, 1 - m0] : side ? [-t0, 1 - m0] : null, swapped = (Math.abs(p.slots[0][0] - p.slots[1][0]) < .1) !== up;
        if (want && !p.turned && (swapped || alike(own, want, plain))) {
          pairs++; turned += swapped; const near = (r, s) => Math.max(...r.map(u => Math.min(...s.map(v => Math.hypot(u[0] - v[0], u[1] - v[1])))));
          const first = q.rings.slice(0, each).flat().map(([x, y]) => up ? [x, 2 * by - y] : [-x, y]), other = q.rings.slice(each).flat(); if (near(first, other) > 2.5) bad(RULES[2], `${name}: ${p.label}`);
        }
      }
      if (L.split) q.spots.forEach((s, i) => { const R = q.rings.slice(i * each, (i + 1) * each).flat();
        if (L.split !== 'halves' && Math.abs(s[1] - by) >= 2 && R.some(v => (v[1] - by) * (s[1] - by) <= 0) || (L.split === 'halves' || L.split === 'quarters') && Math.abs(s[0]) >= 2 && R.some(v => v[0] * s[0] <= 0)) bad(RULES[3], `${name}: ${p.label}`); });
      if (m.disc && !(c.sh.family === 'round' && q.spots.length === 1 && Math.hypot(...p.slots[0].slice(0, 2)) < .3)) bad(RULES[4], `${name}: ${m.label}`);
      if (!m.fit && p.role !== 'whole' && !(c.sh.boss && q.spots.length === 1)) { const k = Math.sqrt(q.s * q.s * m.pw / (p.size[0] * c.sh.W * p.size[1] * 50)) / (L.sign ? SIGN : 1); if (k < .45 || k > 1.3) bad(RULES[5], `${name}: ${p.label} ${k.toFixed(2)}`); }
    }
    const kind = roundOnly(L) ? 'round' : L.family; if (c.sh.family !== kind && distinctShields(home).some(s => s.family === kind && !s.boss)) bad(RULES[6], name);
  }
  out['some pairs stand on the other axis'] = [];
  return {n, pairs, turned, out};
}"""
def main():
    fails = 0
    def rule(name, bad):
        nonlocal fails; fails += bool(bad); print('FAIL' if bad else 'PASS', name, *(f'\n  {b}' for b in bad[:5]), *([f'\n  and {len(bad) - 5} more'] if len(bad) > 5 else []), flush=True)
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-gl=swiftshader']); pg = b.new_page(viewport={'width': 1500, 'height': 950}); errors = []; pg.on('pageerror', lambda e: errors.append(str(e)))
        pg.goto(PAGE, timeout=180000); pg.wait_for_selector('#faction .pick'); cultures, homes = pg.evaluate('[CULTURES, HOME_GROUPS.flatMap(([, h]) => h.map(x => [x, FACTIONS[x] || OTHERS[x] || x]))]'); order = list(cultures)
        rgb = lambda c: f'rgb({int(c[1:3], 16)}, {int(c[3:5], 16)}, {int(c[5:7], 16)})'
        pg.click('#faction .pick'); rows = pg.eval_on_selector_all('#faction .menu button', "L => L.map(b => [b.textContent, getComputedStyle(b).borderLeftColor])")[1:]; pg.keyboard.press('Escape'); pg.click('#faction .pick')
        of = {h: c for h, c in homes}; at = [order.index(of[t]) for t, _ in rows]
        rule('the factions stand by culture in the dropdown, the Greek ones first, each with its culture\'s colour', [f'{t}: {c}' for (t, c), i, j in zip(rows, at, [0] + at) if i < j or c != rgb(cultures[of[t]])])
        wrong = []
        for view in ('toSymbols', 'toCut', 'toShields'):
            pg.click('#' + view); pg.wait_for_function("document.querySelectorAll('#homes button').length >= %d" % len(homes))
            left = pg.eval_on_selector_all('#homes button', "L => L.map(b => [b.textContent, getComputedStyle(b).borderLeftColor, getComputedStyle(b).borderLeftWidth])")
            for h, c in homes:
                row = next((r for r in left if r[0].lower().startswith(h.lower())), None)
                if not row or c in cultures and (row[1] != rgb(cultures[c]) or row[2] != '10px'): wrong.append(f'{view} {h}: {row}')
        rule('every line of the left list has its culture\'s colour', wrong)
        names = pg.evaluate('HOMES.map(big)')
        for i in range(len(names)):                                                 # he goes down the left list: each section makes its shields when it comes near
            pg.locator('#homes button').nth(i).click(); pg.wait_for_function('i => made[HOMES[i]]', arg=i)
        r = pg.evaluate(MADE); remake = lambda k: pg.evaluate('k => { for (const h of HOMES) { remade[h] = k; made[h] = makeHome(h); } }', k)
        for k in (1, 2, 3):                                                          # and three times Remake on all of them
            remake(k); more = pg.evaluate(MADE); r.update({x: r[x] + more[x] for x in ('n', 'pairs', 'turned')}); r['out'] = {x: r['out'][x] + b for x, b in more['out'].items()}
        r['out']['some pairs stand on the other axis'] = [] if r['turned'] else ['none of ' + str(r['pairs'])]; print(f"{r['n']} shields made, {r['pairs']} with a pair beside the main, {r['turned']} of them on the other axis")
        for name, bad in r['out'].items(): rule(name, bad)
        empty = pg.evaluate("HOMES.filter(h => layoutsOf(h).length && made[h].length < 24)"); rule('every faction and culture with symbols has its 24 shields', empty)
        apart = pg.evaluate("""() => { const bad = []; for (const L of D.layouts) { const R = L.parts.filter(p => p.role === 'route'); if (!R.length || !symbolNamed.get(L.name)?.homes.length) continue; const s = apartOf(L), n = (s.match(/fill="#(f2a79b|f0b48f|f6cdb4)"/g) || []).length; if (!n || s.includes('stroke-dasharray')) bad.push(L.name); } return bad; }""")
        rule('a template taken apart shows how wide its borders and bands are with a coloured ribbon, no middle line', apart)
        h = 0                                                                        # he scrolls down to a section's symbols taken apart and taps its Remake
        pg.locator('#homes button').nth(h).click(); pg.wait_for_selector('section.home[data-home] figure')
        jump = pg.evaluate("""() => { const s = [...document.querySelectorAll('section.home')].find(s => s.querySelector('figure')), B = $('board'); B.scrollTop = s.offsetTop + s.offsetHeight - B.clientHeight;
          [...s.querySelectorAll('h2 button')].find(b => b.textContent === 'Remake').click(); const n = document.querySelector(`section.home[data-home="${s.dataset.home}"]`), t = n.getBoundingClientRect().top - B.getBoundingClientRect().top; return Math.abs(t) < 40 ? [] : [`${s.dataset.home}: its top is ${t.toFixed(0)} px from the top of the view`]; }""")
        rule('Remake jumps up to the remade shields', jump)
        sec = pg.locator('section.home', has=pg.locator('.apart figure')).first; sec.locator('.apart figure svg').last.click(); sec.locator('h2 button', has_text='Remake').click()      # he taps a symbol taken apart, remakes, and goes back down to it
        sec = pg.locator('section.home', has=pg.locator('.apart figure.on')).first; sec.locator('h2 button', has_text='Active pattern').click(); pg.wait_for_timeout(300)
        seen = pg.evaluate("() => { const f = document.querySelector('.apart figure.on'), r = f.getBoundingClientRect(), B = $('board').getBoundingClientRect(); return r.top >= B.top && r.bottom <= B.bottom ? [] : [`it stands ${(r.top - B.top).toFixed(0)} px from the top of the view`]; }")
        rule('Active pattern jumps down to the symbol Remake uses alone', seen)
        pg.locator('section.home .shieldrow:not(.apart) input.comment').first.fill('a made shield'); pg.locator('#board .apart input.comment').first.fill('a symbol')
        got = []; pg.on('download', lambda d: got.append(d)); pg.click('#export'); pg.wait_for_timeout(3000)
        names = sorted(d.suggested_filename for d in got); text = next((open(d.path()).read() for d in got if d.suggested_filename == 'comments.txt'), '')
        rule('Export comments saves a numbered picture of every commented made shield', [] if names == ['comments.png', 'comments.txt'] and text.count('PICTURE:') == 1 and 'PICTURE: 1 in comments.png' in text else [f'files {names}, {text.count("PICTURE:")} pictures named'])
        line = pg.locator('#board input.comment').first; line.fill('a comment'); pg.click('#clear')
        left = pg.evaluate("() => [...document.querySelectorAll('input.comment')].filter(i => i.value).map(i => i.dataset.about).concat(Object.keys(comments), Object.keys(JSON.parse(localStorage.getItem(KEY)).comments || {}), $('export').disabled ? [] : ['Export comments still on'])")
        rule('Clear comments takes every comment away, on the page and in the browser', left)
        pg.click('#toSymbols'); pg.locator('#homes button').first.click(); pg.wait_for_timeout(500)                 # he holds the mouse over a piece cut from a shield
        cut = pg.evaluate("() => [...document.querySelectorAll('#board .sign')].filter(t => t.o.from && layouts.has(t.o.from.label) && ['border', 'theme', 'decoration'].includes(t.o.row)).slice(0, 12).map((t, i) => { t.id = 'cut' + i; return t.o.label; })")
        unmarked = []
        for i, name in enumerate(cut):
            pg.hover('#cut%d' % i); pg.wait_for_timeout(50); n = pg.evaluate("() => [...document.querySelectorAll('#tip .pair figure')].map(f => f.innerHTML.split(CUT_INK).length - 1)")
            if len(n) < 2 or not n[0] or not n[-1]: unmarked.append(f'{name}: {n}')
        rule('the popup over a cut piece shows its part yellow in the drawing and taken apart', unmarked)
        disc = pg.evaluate("""() => D.motifs.filter(m => m.disc && m.from && !m.from.homes.every(h => OTHERS[h])).flatMap(m => {          // a sign on its own disc stands in its middle with room round it
          const R = ringsOf(m.d), area = r => Math.abs(r.reduce((s, [x, y], i) => { const [u, v] = r[(i + 1) % r.length]; return s + x * v - u * y; }, 0)) / 2, big = R.reduce((a, b) => area(b) > area(a) ? b : a), rest = R.filter(r => r !== big).flat(); if (!rest.length) return [];
          const box = r => [Math.min(...r.map(p => p[0])), Math.min(...r.map(p => p[1])), Math.max(...r.map(p => p[0])), Math.max(...r.map(p => p[1]))], [a0, b0, a1, b1] = box(big), [x0, y0, x1, y1] = box(rest), rad = (a1 - a0 + b1 - b0) / 4;
          const off = Math.hypot((x0 + x1 - a0 - a1) / 2, (y0 + y1 - b0 - b1) / 2) / rad; return off > .06 ? [`${m.label}: ${(off * 100).toFixed(0)}% of the radius off the middle`] : []; })""")
        rule('a sign on its own disc stands in the middle of the disc', disc)
        pg.click('#toUnits'); pg.click('#faction .pick'); pg.locator('#faction .menu button', has_text='Pontos').click()      # he makes a Pontic unit and opens its helmets of its own cultures
        pg.locator('#slots button', has_text='Helmet').click(); seen = pg.eval_on_selector_all('#tiles .tile:not(.nothing)', 'L => L.length')
        want = pg.evaluate("D.objects.filter(o => o.slot === 'helmet' && o.cultures.some(c => ['eastern', 'hellenic'].includes(c))).length")      # his rule: Pontos uses the Eastern and the Hellenic pieces
        rule('a Pontic unit can take the pieces of both its cultures, Eastern and Hellenic', [] if seen == want else [f'{seen} helmets shown, {want} Eastern or Hellenic'])
        pg.click('#faction .pick'); pg.locator('#faction .menu button', has_text='Arevaci').click(); pg.locator('#slots button', has_text='Helmet').click()      # he makes an Arevacan unit
        seen = pg.eval_on_selector_all('#tiles .tile:not(.nothing)', 'L => L.length')
        want = pg.evaluate("D.objects.filter(o => o.slot === 'helmet' && o.cultures.some(c => ['iberian', 'celtic'].includes(c))).length")      # his rule: the Arevaci use the Iberian and the Celtic pieces
        rule('an Arevacan unit can take the pieces of both its cultures, Iberian and Celtic', [] if seen == want else [f'{seen} helmets shown, {want} Iberian or Celtic'])
        rule('the page runs without an error', errors); b.close()
    sys.exit(f'{fails} failed' if fails else 0)
if __name__ == '__main__': t = time.time(); main(); print(f'{time.time() - t:.0f} s')
