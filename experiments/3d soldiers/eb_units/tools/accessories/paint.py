"""What the mod's paint says about a piece: which units show it, and its true outline (the mod hides and shapes pieces with see-through paint).

ACC_MODELS must hold the TEXTURES folder beside the models; the folder above it holds descr_model_battle.txt and export_descr_unit.txt.
"""
import collections, functools, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cv2, mapbox_earcut, numpy as np
from PIL import Image
from shapely import affinity
from shapely.geometry import Polygon
from shapely.ops import unary_union
from shapely.prepared import prep
from lib import FS, D
OFFICER = {'ebofficer_roman_early_centurion': 'Early Roman Centurion', 'ebofficer_roman_centurion': 'Roman Centurion', 'ebofficer_roman_early_standard': 'Early Roman Standard Bearer',
           'ebofficer_roman_standard': 'Roman Standard Bearer', 'ebofficer_hellenic_standardbearer': 'Hellenic Standard Bearer', 'ebofficer_hellenic_officer': 'Hellenic Officer',
           'ebofficer_celtic_officer': 'Celtic Officer', 'ebofficer_celtic_standardbearer': 'Celtic Standard Bearer', 'ebofficer_germanic_standardbearer': 'Germanic Standard Bearer',
           'ebofficer_lusitanian_carthaginian_officer': 'Carthaginian and Lusitanian Officer', 'ebofficer_dracones': 'Draco Bearer', 'ebofficer_sweboz_general': 'Sweboz General'}
LEFT_OUT = {'ebofficer_dracones'}                                                  # models he does not want anything from (the Draco Bearer)
E = os.path.dirname(os.path.abspath(ACC_MODELS := os.environ['ACC_MODELS'])) + '/'
cross = lambda a, b: a[..., 0] * b[..., 1] - a[..., 1] * b[..., 0]
strip = lambda s: s.split(';')[0].rstrip()

@functools.lru_cache(None)
def tables():
    """model file -> [(unit names, texture file)]"""
    disk = {f.lower(): os.path.join(r, f) for r, _, fs in os.walk(ACC_MODELS) for f in fs}
    names, officers = collections.defaultdict(lambda: collections.defaultdict(list)), set()
    for b in re.split(r'(?m)^type\s+', open(E + 'export_descr_unit.txt', encoding='latin-1').read())[1:]:
        d = re.search(r'(?m)^dictionary\s+(\S+)\s*(?:;\s*(.*))?$', b)
        n = re.sub(r'\s+', ' ', re.sub(r'[^\x20-\x7e\xa0-\xff]', '', (d[2] or '').strip() or d[1].replace('_', ' ').title()))
        for o in re.findall(r'(?m)^officer\s+(\S+)', b): officers.add(o.lower())
        if not re.search(r'(?m)^category\s+infantry', b): continue
        s = re.search(r'(?m)^soldier\s+([^,]+)', b)[1].strip().lower()
        for o in strip(re.search(r'(?m)^ownership\s+(.*)', b)[1]).split(','): names[s][o.strip()].append(n)
        if 'mercenary_unit' in b: names[s]['merc'].append(n)
    out, spare = collections.defaultdict(list), collections.defaultdict(list)
    for b in re.split(r'(?m)^type\s+', '\n'.join(map(strip, open(E + 'descr_model_battle.txt', encoding='latin-1').read().split('\n'))))[1:]:
        t = b.split('\n')[0].strip().lower(); c = re.search(r'(?m)^model_flexi\w*\s+(\S.*?\.cas)', b, re.I)
        if not c or t in LEFT_OUT: continue
        for f, p in re.findall(r'(?m)^texture\s+(?:(\w+)\s*,\s*)?(.+)$', b):
            k = p.strip().lower().split('/')[-1]; q = disk.get(k + '.dds') or disk.get(k); f = f.lower()
            if not q: continue
            if t not in names and t not in officers and 'officer' not in t:                  # a model no unit of the game uses: named after its file
                spare[c[1].split('/')[-1].lower()].append(((re.sub(r'^eb[a-z]*_|_infantry', '', t).replace('_', ' ').title(),), q)); continue
            if t in names and f and f not in names[t]: continue
            u = names[t][f] if f in names.get(t, {}) else sorted({x for v in names[t].values() for x in v}) if t in names else [OFFICER.get(t, re.sub('^ebofficer_', '', t).replace('_', ' ').title())]
            out[c[1].split('/')[-1].lower()].append((tuple(dict.fromkeys(u)), q))
    for m, l in spare.items(): out.setdefault(m, l)
    return out

def wearers(models):
    """Units of a list of models; (model, pattern) = only the units whose name fits, where one model carries different paint."""
    out = []
    for m in models:
        i, want = m if isinstance(m, tuple) else (m, '')
        out += [u for l, _ in tables()[FS[i].lower()] for u in l if re.search(want, u) and u not in out]
    return list(dict.fromkeys(out))

@functools.lru_cache(None)
def picture(q): return np.asarray(Image.open(q).convert('RGBA'))
BC = np.array([(a, b, 1 - a - b) for a in (.1, .3, .5, .7) for b in (.1, .3, .5, .7) if a + b < .95])
def seen(uv, F, q):
    """How much of a piece the texture shows (0..1), by painted area."""
    A = picture(q)[..., 3]; H, W = A.shape; t = np.asarray(uv)[np.asarray(F)]
    ar = abs(cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])) + 1e-9; s = np.einsum('ab,tbc->tac', BC, t)
    v = A[(s[..., 1] * H).astype(int) % H, (s[..., 0] * W).astype(int) % W] > 110
    return float((v.mean(1) * ar).sum() / ar.sum())
def shown(i, uv, F, least=.08):
    """The units whose paint shows this piece of model i, and the texture that shows most of it."""
    units, best = [], (least, None)
    for u, q in tables()[FS[i].lower()]:
        s = seen(uv, F, q)
        if s >= least: units += [x for x in u if x not in units]
        if s > best[0] + 1e-6: best = (s, q)
    return units, best[1]

@functools.lru_cache(None)
def outline(q, soft=.45):
    """The visible area of a texture as polygons, in pixels."""
    A = picture(q)[..., 3]
    if A.min() > 110: return None
    k = 4; big = cv2.resize(cv2.copyMakeBorder(A, 8, 8, 8, 8, cv2.BORDER_WRAP), None, fx=k, fy=k, interpolation=cv2.INTER_LINEAR)
    cs, hi = cv2.findContours(cv2.medianBlur((big > 110).astype(np.uint8), 11), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE); P = []
    for n, c in enumerate(cs):
        if hi[0][n][3] >= 0 or len(c) < 8: continue
        holes, m = [], hi[0][n][2]
        while m >= 0:
            if cv2.contourArea(cs[m]) > 40 * k * k: holes.append(cs[m][:, 0] / k - 8)
            m = hi[0][m][0]
        g = Polygon(c[:, 0] / k - 8, holes).buffer(0)
        if g.area > 6: P.append(g.simplify(soft))
    return unary_union(P)
def cut(P, F, uv, q, soft=.8, lines=False):
    """The piece with its see-through parts really cut away; lines: triangles painted with a single line of the picture (the backs of crests) stay, too."""
    g = outline(q, soft); P, uv = np.asarray(P, float), np.asarray(uv, float)
    if g is None: return P, np.asarray(F), uv
    H, W = picture(q).shape[:2]; NP, NU, NF = list(P), list(uv), []; G = prep(g)
    for t in np.asarray(F):
        u = uv[t]; o = np.floor(u.mean(0)); u = (u - o) * [W, H]; T = Polygon(u)
        if T.area < (.05 if lines else 1e-6):                                                          # a triangle painted with one line of the picture
            x, y = (u.mean(0) % [W, H]).astype(int)
            if lines and picture(q)[min(y, H - 1), min(x, W - 1), 3] > 127: NF.append(t)
            continue
        if G.covers(T): NF.append(t); continue
        x = T.intersection(g)
        if x.area > .998 * T.area: NF.append(t); continue
        if x.area < .03 * T.area and x.area < 6: continue
        M = np.linalg.inv(np.array([u[1] - u[0], u[2] - u[0]]).T); side = np.sign(cross(u[1] - u[0], u[2] - u[0]))
        for s in getattr(x, 'geoms', [x]):
            if s.geom_type != 'Polygon' or s.area < .5: continue
            rings = [np.array(r.coords)[:-1] for r in (s.exterior, *s.interiors)]; v = np.concatenate(rings)
            I = mapbox_earcut.triangulate_float64(v, np.cumsum([len(r) for r in rings]).astype(np.uint32)).reshape(-1, 3).astype(int); n = len(NP)
            for p in v:
                b, c = M @ (p - u[0]); NP.append(P[t[0]] * (1 - b - c) + P[t[1]] * b + P[t[2]] * c); NU.append(p / [W, H] + o)
            for a in I:
                e = cross(v[a[1]] - v[a[0]], v[a[2]] - v[a[0]])
                if abs(e) > 1e-4: NF.append((a if e * side > 0 else a[::-1]) + n)
    if not NF: return P[:0], np.zeros((0, 3), int), uv[:0]
    NF = np.array(NF); vi = np.unique(NF); mp = np.full(len(NP), -1); mp[vi] = np.arange(len(vi)); return np.array(NP)[vi], mp[NF], np.array(NU)[vi]
