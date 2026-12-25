#!/usr/bin/env python3
"""Turns the ripped shields and banners into clean one-colour symbols: SVG files, two overview pictures and symbols.json for the unit maker.

Usage: draw_symbols.py <folder made by ../eb_symbols.py> <output folder>     (ACC_MODELS set as for ../accessories; needs numpy, opencv, pillow, potracer)

1. The picture is stood upright, the mod's seams are closed, and where it equals its mirror picture both are averaged; that takes the noise out.
2. The sign is what stands out from the field (chosen.txt says how); small crumbs go and the edge is traced as curves.
3. A symbol belongs to a faction if a unit of the faction's own culture carries it, otherwise to that unit's culture. The same drawing appears once.
A "pattern" covers the whole shield face; an "emblem" is a single sign for its middle.
"""
import json, os, re, shutil, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'accessories'))
import cv2, numpy as np, potrace
from PIL import Image, ImageDraw, ImageFont
from units import units, cultures, CULTURES, FACTION
S, R, OUT = 512, sys.argv[1], sys.argv[2]
ellipse = lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (n, n))
lab_of = lambda p: cv2.cvtColor((p[..., :3] / 255).astype(np.float32), cv2.COLOR_RGB2LAB)

# ---------------- the picture
def load(path, crop):
    a = np.asarray(Image.open(path).convert('RGBA')); h, w = a.shape[:2]; a = a[int(crop[1] * h):int(crop[3] * h), int(crop[0] * w):int(crop[2] * w)]
    k = (S - 16) / max(a.shape[:2]); p = a.astype(np.float32); p[..., :3] *= p[..., 3:] / 255; p = cv2.resize(p, None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC)
    out = np.zeros((S, S, 4), np.float32); y, x = (S - p.shape[0]) // 2, (S - p.shape[1]) // 2; out[y:y + p.shape[0], x:x + p.shape[1]] = p; return plain(out)
def plain(p):
    al = p[..., 3].clip(0, 255); return np.dstack([(p[..., :3] * 255 / np.maximum(al[..., None], 1)).clip(0, 255), al])
def upright(p):
    ys, xs = np.nonzero(p[..., 3] > 200); q = np.stack([xs, ys], 1).astype(np.float32)[::7]; c = q.mean(0); w, v = np.linalg.eigh(np.cov((q - c).T)); a = v[:, 1] * np.sign(v[1, 1]); t = np.degrees(np.arctan2(a[0], a[1]))
    if w[1] / w[0] < 1.35 ** 2 or not 1.2 < abs(t) < 30: return p
    m = p.copy(); m[..., :3] *= m[..., 3:] / 255; return plain(cv2.warpAffine(m, cv2.getRotationMatrix2D((float(c[0]), float(c[1])), -t, 1), (S, S), flags=cv2.INTER_CUBIC))
def close_seams(p):
    solid = p[..., 3] > 200; whole = cv2.morphologyEx(np.pad(solid.astype(np.uint8), 30), cv2.MORPH_CLOSE, ellipse(23))[30:-30, 30:-30] > 0; gap = whole & ~solid
    if gap.any():
        w = cv2.erode(solid.astype(np.uint8), ellipse(5)).astype(np.float32)[..., None]; near = cv2.GaussianBlur(p[..., :3] * w, (0, 0), 5) / np.maximum(cv2.GaussianBlur(w, (0, 0), 5), 1e-4)[..., None]
        soft = cv2.dilate(gap.astype(np.uint8), ellipse(5)) > 0; p = p.copy(); p[soft & whole, :3] = near[soft & whole]; p[gap, 3] = 255
    return p
def average_with_mirror(a, al):
    for ax in (1, 0):
        b = np.flip(a, ax); m = (al > 200) & (np.flip(al, ax) > 200)
        if m.sum() < .9 * (al > 200).sum(): continue
        x, y = (cv2.GaussianBlur(v, (0, 0), 3)[m] for v in (a, b))
        if np.mean([np.corrcoef(x[:, k], y[:, k])[0, 1] for k in range(3)]) > .8: a = np.where(m[..., None], (a + b) / 2, a)
    return a

# ---------------- the sign
def otsu(v, top): return cv2.threshold((np.clip(v, 0, top) / top * 255).astype(np.uint8).reshape(-1, 1), 0, 255, cv2.THRESH_OTSU)[0] / 255 * top
def tidy(m, least=110):
    m = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 1.8) > .5
    for v in (1, 0):
        n, lb, st, _ = cv2.connectedComponentsWithStats((m == v).astype(np.uint8))
        for k in range(1, n):
            if st[k, 4] < least: m[lb == k] = not v
    return m
def two_colours(lab, face):
    w = face.astype(np.float32); light = cv2.GaussianBlur(lab[..., 0] * w, (0, 0), 70) / np.maximum(cv2.GaussianBlur(w, (0, 0), 70), 1e-3); q = lab.copy(); q[..., 0] = lab[..., 0] - .6 * light
    cv2.setRNGSeed(1); _, lb, c = cv2.kmeans(q[face], 2, None, (3, 40, .1), 4, cv2.KMEANS_PP_CENTERS); d = np.linalg.norm(q[..., None, :] - c, axis=-1); bg = np.bincount(lb[:, 0]).argmax(); return d[..., bg] > d[..., 1 - bg]
def off_the_field(lab, face, x, y):
    """The field's shading is a smooth curved surface fitted to most of the face (robust least squares); the sign is what is far from it."""
    r = x * x + y * y; B = np.stack([np.ones_like(x), x, y, r, r * r, x * y], -1); b, v = B[face][::5], lab[face][::5]; w = np.ones(len(b))
    for _ in range(25):
        c = np.linalg.lstsq(b * w[:, None], v * w[:, None], rcond=None)[0]; e = np.linalg.norm(v - b @ c, axis=1); s = max(np.median(e) * 1.8, 3); w = np.clip(1 - (e / (2.5 * s)) ** 2, 0, 1) + 1e-4
    d = np.linalg.norm(lab - B @ c, axis=-1); return d > otsu(d[face], 80)
def sign(path, how, o):
    """(mask, face or None for an emblem)"""
    crop = o.get('crop') or ((.07, .11, .93, .88) if 'banner' in o else (0, 0, 1, 1)); p = load(path, crop)
    if how in 'adl':
        shape = p[..., 3] > 128
        if how != 'a': g = cv2.GaussianBlur(lab_of(p)[..., 0], (0, 0), 2); t = otsu(g[shape], 100); shape &= g < t if how == 'd' else g > t
        return tidy(shape), None
    cut = 'c' in o or 'crop' in o or 'banner' in o
    if 'crop' in o or 'banner' in o: lab, face = lab_of(p), p[..., 3] > 200
    else:
        p = close_seams(upright(p)); lab = lab_of(p); lab = lab if 'n' in o else average_with_mirror(lab, p[..., 3]); face = cv2.erode(np.pad((p[..., 3] > 200).astype(np.uint8), 1), ellipse(21))[1:-1, 1:-1] > 0
    lab = cv2.bilateralFilter(cv2.GaussianBlur(lab, (0, 0), 1.6), 9, 12, 6); ys, xs = np.nonzero(face); cx, cy, w, h = (xs.min() + xs.max()) / 2, (ys.min() + ys.max()) / 2, np.ptp(xs) / 2, np.ptp(ys) / 2
    Y, X = np.mgrid[:S, :S]; x, y = (X - cx) / w, (Y - cy) / h
    if 'c' in o: face &= np.hypot(x, y) < o['c']
    paint = face & (np.hypot(X - cx, Y - cy) > o.get('b', 0) * min(w, h))
    m = (two_colours(lab, paint) if how[0] == 'k' else off_the_field(lab, paint, x, y)) & paint
    if how.endswith('i'): m = paint & ~m
    if 's' in o: m &= abs(X - cx) > o['s'] * w * 2
    m = tidy(m) & face
    if cut:                                                                      # what hangs on the cut edge is not part of an emblem, nor are far crumbs
        edge = cv2.dilate((~face).astype(np.uint8), np.ones((5, 5))) > 0; edge[:3] = edge[-3:] = True; n, lb, st, _ = cv2.connectedComponentsWithStats(m.astype(np.uint8)); big = max(st[1:, 4], default=0)
        for k in range(1, n):
            c = lb == k
            if st[k, 4] < .012 * big or (c & edge).sum() > 30 and st[k, 4] < .5 * big: m[c] = False
        return m, None
    rim = face & (np.hypot(x, y) > .9) & (cv2.erode(np.pad(face.astype(np.uint8), 1), ellipse(15))[1:-1, 1:-1] == 0); thick = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_OPEN, ellipse(13)) > 0
    return tidy(m & (thick | ~rim)) & face, face                                 # the thin dark line around the shield is its rim, not paint

# ---------------- drawing
def trace(m, face):
    """Curves in a box 100 high: the face's box for a pattern, the sign's own for an emblem."""
    ys, xs = np.nonzero(face if face is not None else m); x0, y0, w, h = xs.min(), ys.min(), np.ptp(xs) + 1, np.ptp(ys) + 1; k = 100 / h
    f = cv2.GaussianBlur(cv2.copyMakeBorder(m[y0:y0 + h, x0:x0 + w].astype(np.float32), 8, 8, 8, 8, cv2.BORDER_REPLICATE if face is not None else cv2.BORDER_CONSTANT, value=0), (0, 0), 2.2)[8:-8, 8:-8]; q = 300 / max(w, h)
    big = cv2.resize(f, (round(w * q), round(h * q)), interpolation=cv2.INTER_AREA if q < 1 else cv2.INTER_CUBIC) > .5; k /= q
    P = lambda v: f'{v.x * k:.1f} {v.y * k:.1f}'; d = ''
    for c in potrace.Bitmap(Image.fromarray(np.where(big, 0, 255).astype(np.uint8))).trace(turdsize=12, alphamax=1.15, opttolerance=.5):
        d += 'M' + P(c.start_point) + ''.join(f'L{P(s.c)}L{P(s.end_point)}' if s.is_corner else f'C{P(s.c1)} {P(s.c2)} {P(s.end_point)}' for s in c.segments) + 'Z'
    return d, round(w * 100 / h, 1)
def main():
    known = {re.sub(r'[^\w \-]', '', re.sub(r'\s*\(.*', '', n)).strip(): n for n in units()}; made = []
    for line in open(os.path.join(HERE, 'chosen.txt'), encoding='utf-8'):
        if line[0] == '#' or not line.strip(): continue
        path, how, name = (x.strip() for x in line.split('|')); how, *rest = how.split(); o = {}
        for x in rest: k, _, v = x.partition('='); o[k] = v if k == 'culture' else tuple(map(float, v.split(','))) if ',' in v else float(v or 1)
        folder, file = path.split('/'); folder = folder.replace('Sweboz', 'Swêboz'); unit = re.sub(r' \d+$', '', file.replace('shield - ', '')); who = known.get(unit, unit); shield = file.startswith('shield'); own = FACTION.get(folder)
        cs = [o['culture']] if 'culture' in o else cultures([who]) if shield else [own]
        if not cs: print('no culture:', path)
        officer = re.search('General|Officer|Standardbearer', unit)
        group = folder if own and (not shield or officer or own in cs) else cs[0]
        m, face = sign(f"{R}/{path.replace('Swêboz', 'Sweboz')}.png", how, o); d, w = trace(m, face)
        small = cv2.resize(m.astype(np.float32), (64, 64), interpolation=cv2.INTER_AREA) if face is not None else None
        twin = next((t for t in made if small is not None and t['small'] is not None and np.minimum(t['small'], small).sum() > .8 * np.maximum(t['small'], small).sum()), None)
        if twin:
            twin['units'] += [who] * (shield and who not in twin['units'])
            if twin['group'] != group: twin['also'] = sorted({*twin['also'], group} - {twin['group']})
            continue
        made.append(dict(name=name, group=group, also=[], culture=FACTION.get(group, group), units=[who] if shield else [], kind='emblem' if face is None else 'pattern', w=w, d=d, small=small))
    seen = {}
    for t in made:
        del t['small']; n = seen[t['group'], t['name']] = seen.get((t['group'], t['name']), 0) + 1
        if n > 1: t['name'] += f' {n}'
    order = [*FACTION, *CULTURES]; made.sort(key=lambda t: (order.index(t['group']), t['kind'] == 'pattern'))
    for g in order: shutil.rmtree(f'{OUT}/{g}', ignore_errors=True)
    for t in made:
        os.makedirs(f"{OUT}/{t['group']}", exist_ok=True)
        open(f"{OUT}/{t['group']}/{t['name']}.svg", 'w').write(f"<svg xmlns=\"http://www.w3.org/2000/svg\" viewBox=\"0 0 {t['w']} 100\"><path fill-rule=\"evenodd\" d=\"{t['d']}\"/></svg>\n")
    json.dump(made, open(f'{OUT}/symbols.json', 'w'), ensure_ascii=False, separators=(',', ':'))
    overview(made, [f for f in FACTION], 'symbols of the factions'); overview(made, CULTURES, 'symbols of the cultures')
    print(len(made), 'symbols;', {g: sum(t['group'] == g for t in made) for g in order}, round(os.path.getsize(f'{OUT}/symbols.json') / 1e6, 2), 'MB')
def picture(t, s):
    """The symbol, s high at most, drawn from its curves."""
    import cairo
    k = s / max(100, t['w']); W, H = max(1, round(t['w'] * k)), max(1, round(100 * k)); f = cairo.ImageSurface(cairo.FORMAT_A8, W, H); c = cairo.Context(f); c.scale(k, k); c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
    for op, a in re.findall(r'([MLCZ])([^MLCZ]*)', t['d']):
        a = list(map(float, a.split())); (c.move_to if op == 'M' else c.line_to if op == 'L' else c.curve_to if op == 'C' else lambda: c.close_path())(*a)
    c.fill(); f.flush(); return Image.fromarray(np.frombuffer(f.get_data(), np.uint8).reshape(H, -1)[:, :W].copy())
def overview(made, groups, name, s=150, n=11):
    font = lambda z, b='': ImageFont.truetype(f'/usr/share/fonts/truetype/dejavu/DejaVuSans{b}.ttf', z); L = [(g, [t for t in made if t['group'] == g or g in t['also']]) for g in groups]; L = [x for x in L if x[1]]
    im = Image.new('RGB', (24 + n * (s + 16), sum(-(-len(l) // n) * (s + 40) + 50 for _, l in L) + 16), (250, 248, 243)); d = ImageDraw.Draw(im); y = 14
    for g, l in L:
        d.text((16, y), g if g in FACTION else g.capitalize(), (30, 30, 30), font(22, '-Bold')); y += 38
        for j, t in enumerate(l):
            x, yy = 16 + j % n * (s + 16), y + j // n * (s + 40); p = picture(t, s); im.paste((34, 32, 40), (x + (s - p.width) // 2, yy + (s - p.height) // 2), p); d.text((x + s / 2, yy + s + 6), t['name'], (110, 100, 85), font(12), anchor='mt')
        y += -(-len(l) // n) * (s + 40) + 12
    im.save(f'{OUT}/{name}.png')
main()
