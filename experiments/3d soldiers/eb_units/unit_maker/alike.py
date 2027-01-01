"""Which pieces, and which whole shields, look almost the same: pairs for the unit maker's Cut view.

1. A picture of each: its ink in a square of 64 points, softened, light and dark against its own average (a border: four thicknesses of its strip).
2. Two are alike when their pictures overlap (normalised correlation) by ALIKE or more, one of them turned or mirrored if need be; a piece that has an up is not
   turned, a border is shifted along instead. Only pieces of the same row are compared.
3. Borders and bands are compared in their own proportions, whatever their width (the shield maker lays each as wide as its template asks);
   those of lines only are twins when they have as many lines, whatever their thickness.
"""
import re
import numpy as np, cv2
ALIKE = {'border': .93, 'band': .93, 'theme': .62, 'decoration': .72, 'whole': .76, 'symbol': .8}
SIZE, SOFT, STRIPS = 64, 1.5, ('border', 'band')

def rings(d):
    """The outlines of a path of draw_symbols.py: an absolute first point, then steps."""
    out = []
    for part in d.split('M')[1:]:
        a, _, b = part.rstrip('z').partition('l'); p = np.array(re.findall(r'-?\d+', a), float); q = np.array(re.findall(r'-?\d+', b), float).reshape(-1, 2); out.append(np.vstack([p, p + np.cumsum(q, 0)]))
    return out
def ink(R, w, h, k, move):
    im = np.zeros((h, w), np.uint8); cv2.fillPoly(im, [((r * k + move) * 16).round().astype(np.int32) for r in R], 255, cv2.LINE_AA, 4); return im
def unit(im, soft): s = cv2.GaussianBlur(im.astype(np.float32), (0, 0), soft); s -= s.mean(); return s / (np.linalg.norm(s) + 1e-6)
def free(o, inner):
    """Its ink, light and dark counted against its own average inside its outline (inner: without the rim's lines, which most shields share), and the outline."""
    R = rings(o['d']); P = np.vstack(R)
    if inner: R = [r for r in R if (np.ptp(r, 0) < .86 * np.ptp(P, 0)).any()] or R; P = np.vstack(R)
    lo, hi = P.min(0), P.max(0); k = (SIZE - 6) / max(hi - lo); m = SIZE / 2 - (lo + hi) / 2 * k
    s = cv2.GaussianBlur(ink(R, SIZE, SIZE, k, m).astype(np.float32), (0, 0), SOFT); h = np.zeros((SIZE, SIZE), np.uint8); cv2.fillConvexPoly(h, cv2.convexHull((P * k + m).astype(np.float32)).round().astype(np.int32), 1)
    if h.sum() < 60: h[:] = 1
    s = (s - s[h > 0].mean()) * h; return s / (np.linalg.norm(s) + 1e-6), h
def strip(o):
    R, P = rings(o['ud']), o['P'] * 24; im = np.zeros((36, 96), np.uint8)
    for i in range(int(96 / P) + 1): im |= ink(R, 96, 36, 24 / 2000, np.array([i * P, 6]))
    return unit(im, 1.1)
def views(s, o, row):
    if row in STRIPS: return [np.roll(s, i, 1) for i in range(0, min(96, int(o['P'] * 24) + 2), 2)]
    turns = range(4) if o.get('turns') else (0,); return [np.rot90(m, t) for m in (s, s[:, ::-1]) for t in turns]
def pairs(motifs, symbols):
    """(keys, [[i, j]...]): the unit maker's names of the pieces that have a twin, and the pairs."""
    groups = {}
    for m in motifs: groups.setdefault(m['row'], []).append((f"motif: {m['row']}: {m['name']} @ {m['home']}", m))
    groups['symbol'] = [(f"symbol: {s['name']}", s) for s in symbols]; keys, out = {}, []
    for row, L in groups.items():
        S = [(strip(o), None) if row in STRIPS else free(o, row == 'symbol') for _, o in L]; A = np.array([s.ravel() for s, _ in S]); best = np.zeros((len(L), len(L)), np.float32)
        H = None if row in STRIPS else np.array([h.ravel() for _, h in S], np.float32)
        lines = [len(rings(o['ud'])) if row in STRIPS and o['plain'] else 0 for _, o in L]      # a border of lines only: how many lines
        for i, (_, o) in enumerate(L):
            best[i] = (np.array([v.ravel() for v in views(S[i][0], o, row)]) @ A.T).max(0)
            if H is not None and not o.get('turns'): both = H @ H[i]; best[i] *= both / (H.sum(1) + H[i].sum() - both) > .78                # of about the same outline
        for i, j in np.argwhere(np.triu(np.maximum(best, best.T), 1) >= ALIKE[row]):
            if row in STRIPS and (L[i][1]['plain'] != L[j][1]['plain'] or L[i][1]['plain'] and lines[i] != lines[j]): continue      # a border is laid as wide as the template asks: the same pattern in another width is the same border; lines only are the same with as many lines
            out.append([keys.setdefault(L[i][0], len(keys)), keys.setdefault(L[j][0], len(keys))])
    return list(keys), out
