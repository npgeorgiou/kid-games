#!/usr/bin/env python3
"""Makes figures.json, the bodies of the animals, birds and people, from reference drawings of the real creatures.

Usage: trace_figures.py <folder>     (needs playwright, opencv, numpy, shapely)
The folder holds clones of github.com/drawshield/Drawshield-Code, github.com/Azgaar/Armoria and github.com/kazuhito84455/QGISsvgAnimals.
1. Each drawing is rendered large; its filled area is the body, its dark or grey lines inside are cut out as fine light lines.
2. The edge is smoothed and stored with its longest side 100 and its middle at 0,0.
A new body: add a line to SOURCE ("folder/name" = Drawshield, "A:name" = Armoria, "Q:name" = QGISsvgAnimals, "R:name" = a finished vector found online in references/, whole, black on transparent, made by trace_photo.py; inner=False keeps only the body, blur how much its edge is smoothed: little for line drawings), run, use it in creatures.py.
"""
import glob, json, os, sys
import cv2, numpy as np
from playwright.sync_api import sync_playwright
from shapely.geometry import Polygon
from shapely.ops import unary_union
ROOT = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__)); SIDE = 1000
SOURCE = {
    'dragonhead': ('dragon/dragon-head-erased', {}),
    'goat': ('livestock/goat-courant', {}),
    'goat2': ('A:goat', {}),
    'bull': ('livestock/bull', {}),
    'bull2': ('A:bullPassant', {}),
    'bullleap': ('livestock/bull-salient', {}),
    'oxhead': ('livestock/bull-head', {}),
    'ox2': ('A:bullHeadCaboshed', {}),
    'horserun': ('livestock/horse-courant', {}),
    'horsestand': ('livestock/horse-statant', {}),
    'horseleap': ('livestock/horse-salient', {}),
    'horsewalk': ('A:horsePassant', {}),
    'horsehead': ('A:horseHeadCouped', {}),
    'cock': ('livestock/cock', {}),
    'boar': ('game/boar-passant', {}),
    'stagrun': ('game/stag-courant', {}),
    'stagwalk': ('A:stagPassant', {}),
    'staglie': ('game/stag-lodged', {}),
    'stagstand': ('game/stag-at-gaze', {}),
    'hare': ('game/hare-courant', {}),
    'eagleclosed': ('eagle/eagle-closed', {}),
    'eagleglide': ('eagle/eagle-natural', {}),
    'eaglerise': ('eagle/eagle-rising-elevated', {}),
    'crane': ('bird/crane', {}),
    'falcon': ('A:falcon', {}),
    'raven2': ('bird/raven', {}),
    'wing': ('A:wing', {}),
    'houndrun': ('dog/greyhound-courant', {}),
    'hound': ('dog/greyhound', {}),
    'houndup': ('dog/greyhound-salient', {}),
    'dogstand': ('dog/dog-statant', {}),
    'wolfwalk': ('A:wolfStatant', {}),
    'wolfhead': ('wildlife/wolf-head', {}),
    'bear': ('A:bearPassant', {}),
    'elephant': ('animal/elephant', {}),
    'elephant2': ('A:elephant', {}),
    'griffin': ('A:griffinPassant', {}),
    'gorgon': ('mythical/gorgon-head', {}),
    'cerberus': ('mythical/cerberus', {}),
    'crab': ('sealife/crab', {}),
    'dolphin': ('sealife/dolphin-natural', {}),
    'octopus': ('A:polypus', {}),
    'scorpion': ('A:scorpion', {}),
    'lionsit': ('A:lionSejant', {}),
    'lionhead': ('A:lionHeadErased', {}),
    'lionface': ('A:lionHeadCaboshed', {}),
    'ram': ('A:ramPassant', {}),
    'head': ('A:head', {}),
    'wreathed': ('A:headWreathed', {}),
    'hercules': ('human/savage', {}),
    'hand': ('A:hand', {}),
    'helmet': ('A:helmetCorinthian', {}),
    'archer': ('human/archer', {}),
    'nude': ('human/man-nude', {}),
    'satyr': ('human/savage-head', {'line': 4, 'least': 1300, 'edge': 16}),
    'lionwalk': ('Q:lion_m_01', {'inner': False}),
    'leopard': ('Q:leopard_03', {'inner': False}),
    'eagleswoop': ('Q:eagle_05', {'inner': False}),
    'boarwild': ('Q:pig_02', {'inner': False}),
    'leopardwalk': ('Q:leopard_01', {'inner': False}),
    'houndreal': ('Q:dog_07', {'inner': False}),
    'eaglestoop': ('Q:eagle_04', {'inner': False}),
    'celticboar': ('R:celtic-boar', {'inner': False}),
    'owlathens': ('R:owl-athens-vs', {'inner': False, 'blur': 1.2}),
    'amphora': ('R:amphora-panathenaic', {'inner': False, 'blur': 1.2}),
    'trireme': ('R:trireme', {'inner': False, 'blur': 1.2}),
    'prow': ('R:prow-trireme', {'inner': False, 'blur': 1.2}),
    'janus': ('R:janus', {'inner': False, 'blur': 1.2}),
    'shewolf': ('R:she-wolf', {'inner': False, 'blur': 1.2}),
    'aquila': ('R:aquila', {'inner': False, 'blur': 1.2}),
    'fasces': ('R:fasces', {'inner': False, 'blur': 1.2}),
    'tanithead': ('R:tanit-head', {'inner': False, 'blur': 1.2}),
    'knot': ('R:knot-herakles', {'inner': False, 'blur': 1.2}),
    'kantharos': ('R:kantharos', {'inner': False, 'blur': 1.2}),
    'kithara': ('R:kithara', {'inner': False, 'blur': 1.2}),
    'caduceus': ('R:caduceus', {'inner': False, 'blur': 1.2}),
    'ivyleaf': ('R:ivyleaf', {'inner': False, 'blur': 1.2}),
    'oakleaf': ('R:oakleaf', {'inner': False, 'blur': 1.2}),
    'acorn': ('R:acorn', {'inner': False, 'blur': 1.2}),
    'grapes': ('R:grapes', {'inner': False, 'blur': 1.2}),
    'dovevase': ('R:dove', {'inner': False, 'blur': 1.2}),
    'gorgoneion': ('R:gorgoneion', {'inner': False, 'blur': 1.2}),
    'eagleptolemy': ('R:eagle-ptolemy', {'inner': False, 'blur': 1.2}),
    'bullbutting': ('R:bull-butting', {'inner': False, 'blur': 1.2}),
    'houndvase': ('R:hound', {'inner': False, 'blur': 1.2}),
    'staggrazing': ('R:stag-grazing', {'inner': False, 'blur': 1.2}),
    'palmette': ('R:palmette', {'inner': False, 'blur': 1.2}),
    'alexander': ('R:alexander', {'inner': False, 'blur': 1.2}),
    'nike': ('R:nike', {'inner': False, 'blur': 1.2}),
    'roserhodes': ('R:rose-rhodes', {'inner': False, 'blur': 1.2}),
    'lionvase': ('R:lionhead-vase', {'inner': False, 'blur': 1.2}),
    'wingeddiscpersian': ('R:winged-disc-achaemenid', {'inner': False, 'blur': 1.2}),
    'wingeddiscassyrian': ('R:winged-disc-assyrian', {'inner': False, 'blur': 1.2}),
    'stagkostromskaya': ('R:stag-kostromskaya', {'inner': False, 'blur': 1.2}),
    'panthercurled': ('R:panther-curled', {'inner': False, 'blur': 1.2}),
    'horsearcher': ('R:horse-archer-scythian', {'inner': False, 'blur': 1.2}),
    'stagtwisted': ('R:stag-twisted', {'inner': False, 'blur': 1.2}),
    'griffinelk': ('R:griffin-elk', {'inner': False, 'blur': 1.2}),
    'bullcapital': ('R:bull-capital', {'inner': False, 'blur': 1.2}),
    'owlsaba': ('R:owl-sabaean', {'inner': False, 'blur': 1.2}),
    'lionssarnath': ('R:lions-sarnath', {'inner': False, 'blur': 1.2}),
    'eagleartaxiad': ('R:eagle-artaxiad', {'inner': False, 'blur': 1.2}),
    'beastcurled': ('R:beast-curled', {'inner': False, 'blur': 1.2}),
    'zeusstriding': ('R:zeus-striding', {'inner': False, 'blur': 1.2}),
    'dromedary': ('Q:camel_01', {'inner': False}),
    'camel2': ('Q:camel_02', {'inner': False}),
    'uffington': ('R:uffington', {'inner': False, 'blur': 1.2}),
    'torcbuffer': ('R:torc-buffer', {'inner': False, 'blur': 1.2}),
    'draco': ('R:draco-dacian', {'inner': False, 'blur': 1.2}),
    'eaglefish': ('R:eagle-fish-getic', {'inner': False, 'blur': 1}),
    'rhyton': ('R:rhyton-protome', {'inner': False, 'blur': 1.2}),
    'headtorc': ('R:head-gundestrup', {'inner': False, 'blur': 1.2}),
    'boarspiral': ('R:boar-spiral', {'inner': False, 'blur': 1.2}),
    'boargaul': ('R:boar-gaul', {'inner': False, 'blur': 1.2}),
    'horsegaul': ('R:horse-gaul', {'inner': False, 'blur': 1.2}),
    'stagknot': ('R:stag-knot', {'inner': False, 'blur': 1.2}),
    'ravenknot': ('R:raven-celtic', {'inner': False, 'blur': 1.2}),
    'boarsmall': ('R:boar-small', {'inner': False, 'blur': 1.2}),
    'wolfhowl': ('R:wolf-howl', {'inner': False, 'blur': 1.2}),
    'serpentring': ('R:serpent-ring', {'inner': False, 'blur': 1.2}),
    'roundellatene': ('R:roundel-latene', {'inner': False, 'blur': 1.2}),
    'torcsolid': ('R:torc-solid', {'inner': False, 'blur': 1.2}),
    'triskelebold': ('R:triskele-bold', {'inner': False, 'blur': 1.2}),
    'triskeleopen': ('R:triskele-open', {'inner': False, 'blur': 1.2}),
    'triskeledisc': ('R:triskele-disc', {'inner': False, 'blur': 1.2}),
    'stagspiral': ('R:stag-spiral', {'inner': False, 'blur': 1.2}),
    'bullspiral': ('R:bull-spiral', {'inner': False, 'blur': 1.2}),
    'torcbuffers': ('R:torc-twisted-buffers', {'inner': False, 'blur': 1.2}),
    'drinkinghorn': ('R:drinking-horn', {'inner': False, 'blur': 1.2}),
    'chariotceltic': ('R:chariot-celtic', {'inner': False, 'blur': 1.2}),
    'spearheadceltic': ('R:spearhead', {'inner': False, 'blur': 1.2}),
    'wolftribal': ('R:wolf-tribal', {'inner': False, 'blur': 1.2}),
    'shipfigures': ('R:ship-figures', {'inner': False, 'blur': 1.2}),
    'shipsuns': ('R:ship-suns', {'inner': False, 'blur': 1.2}),
    'falconbrooch': ('R:falcon-brooch', {'inner': False, 'blur': 1.2}),
    'eaglecloisonne': ('R:eagle-cloisonne', {'inner': False, 'blur': 1.2}),
    'staganimal': ('R:stag-animal-style', {'inner': False, 'blur': 1.2}),
    'ravennorse': ('R:raven-norse', {'inner': False, 'blur': 1.2}),
    'warriorrock': ('R:warrior-petroglyph', {'inner': False, 'blur': 1.2}),
    'whirldisc': ('R:whirl-disc', {'inner': False, 'blur': 1.2}),
    'spiraldouble': ('R:double-spiral', {'inner': False, 'blur': 1.2}),
    'arrowtiwaz': ('R:arrow-tiwaz', {'inner': False, 'blur': 1.2}),
    'snakeknot': ('R:snake-knot', {'inner': False, 'blur': 1.2}),
    'triskelea': ('R:triskele-a', {'inner': False, 'blur': 1.2}),
    'triskeleb': ('R:triskele-b', {'inner': False, 'blur': 1.2}),
    'triskelec': ('R:triskele-c', {'inner': False, 'blur': 1.2}),
    'triskeled': ('R:triskele-d', {'inner': False, 'blur': 1.2}),
    'triskelee': ('R:triskele-e', {'inner': False, 'blur': 1.2}),
    'triskelef': ('R:triskele-f', {'inner': False, 'blur': 1.2}),
    'triskeleg': ('R:triskele-g', {'inner': False, 'blur': 1.2}),
    'triskeleh': ('R:triskele-h', {'inner': False, 'blur': 1.2}),
    'wolfheadknot': ('R:wolf-head', {'inner': False, 'blur': 1.2}),
    'sunman': ('R:sun-man', {'inner': False, 'blur': 1.2}),
    'ostrich': ('Q:ostrich_04', {'inner': False}),
    'peacock': ('Q:peafowl_peacock_01', {'inner': False}),
    'doveflying': ('Q:dove_pigeon_01', {'inner': False}),
    'bullwalk': ('Q:bull_01', {'inner': False}),
    'owlfront': ('Q:owl_04', {'inner': False}),
    'ibexreal': ('Q:goat_03', {'inner': False}),
    'elephantind': ('Q:elephant_asian', {'inner': False}),
    'cobra': ('Q:cobra_01', {'inner': False}),
    'raven': ('Q:crow_raven_02', {'inner': False}),
    'stagreal': ('Q:deer_buck_01', {'inner': False}),
    'horsereal': ('Q:horse_01', {'inner': False}),
    'tuna': ('Q:fish_tuna_01', {'inner': False}),
    'horseceltic': ('R:horse-celtic', {'inner': False, 'blur': 1.2}),
    'hexafoil': ('R:hexafoil', {'inner': False, 'blur': 1.2}),
    'swirlrosette': ('R:swirl-rosette', {'inner': False, 'blur': 1.2}),
    'quadspiral': ('R:quad-spiral', {'inner': False, 'blur': 1.2}),
    'triskelespiral': ('R:triskele-spiral', {'inner': False, 'blur': 1.2}),
    'spiralfound': ('R:spiral', {'inner': False, 'blur': 1.2}),
    'solomonknot': ('R:solomon-knot', {'inner': False, 'blur': 1.2}),
    'ringdotfound': ('R:ring-dot', {'inner': False, 'blur': 1.2}),
    'curvedcross': ('R:curved-cross', {'inner': False, 'blur': 1.2}),
    'crescentfound': ('R:crescent', {'inner': False, 'blur': 1.2}),
    'tanitsign': ('R:tanit-sign', {'inner': False, 'blur': 1.2}),
    'warelephant': ('R:war-elephant', {'inner': False, 'blur': 1.2}),
    'horseblackfigure': ('R:horse-blackfigure', {'inner': False, 'blur': 1.2}),
    'lionblackfigure': ('R:lion-blackfigure', {'inner': False, 'blur': 1.2}),
    'raisedhand': ('R:raised-hand', {'inner': False, 'blur': 1.2}),
    'pomegranatefound': ('R:pomegranate', {'inner': False, 'blur': 1.2}),
    'dolphinvase': ('R:dolphin-vase', {'inner': False, 'blur': 1.2}),
    'star8found': ('R:star8', {'inner': False, 'blur': 1.2}),
    'thunderboltwinged': ('R:thunderbolt-winged', {'inner': False, 'blur': 1.2}),
    'laurelwreath': ('R:laurel-wreath', {'inner': False, 'blur': 1.2}),
    'jugfound': ('R:jug', {'inner': False, 'blur': 1.2}),
    'tridentfound': ('R:trident', {'inner': False, 'blur': 1.2}),
    'wheatearfound': ('R:wheat-ear', {'inner': False, 'blur': 1.2}),
    'falcatafound': ('R:falcata', {'inner': False, 'blur': 1.2}),
    'bullmanhead': ('R:bull-manhead', {'inner': False, 'blur': 1.2}),
    'bullstatue': ('R:bull-statue', {'inner': False, 'blur': 1.2}),
    'iberianrider': ('R:iberian-rider', {'inner': False, 'blur': 1.2}),
    'boarblackfigure': ('R:boar-blackfigure', {'inner': False, 'blur': 1.2}),
    'birdvase': ('R:bird-vase', {'inner': False, 'blur': 1.2}),
    'semicircles': ('R:semicircles', {'inner': False, 'blur': 1.2}),
    'rosette8': ('R:rosette8', {'inner': False, 'blur': 1.2}),
    'ivyfound': ('R:ivy', {'inner': False, 'blur': 1.2}),
    'phoenicianship': ('R:phoenician-ship', {'inner': False, 'blur': 1.2}),
    'punicmask': ('R:punic-mask', {'inner': False, 'blur': 1.2}),
    'datepalm': ('R:date-palm', {'inner': False, 'blur': 1.2}),
    'tunafound': ('R:tuna', {'inner': False, 'blur': 1.2}),
    'sphinxarchaic': ('R:sphinx-archaic', {'inner': False, 'blur': 1.2}),
    'murexfound': ('R:murex', {'inner': False, 'blur': 1.2}),
    'eyehorus': ('R:eye-horus', {'inner': False, 'blur': 1.2}),
    'scarab': ('R:scarab', {'inner': False, 'blur': 1.2}),
    'lotusfound': ('R:lotus', {'inner': False, 'blur': 1.2}),
    'ankh': ('R:ankh', {'inner': False, 'blur': 1.2}),
    'bullred': ('R:bull-red', {'inner': False, 'blur': 1.2}),
    'chimera': ('R:chimera', {'inner': False, 'blur': 1.2}),
    'etruscandancers': ('R:etruscan-dancers', {'inner': False, 'blur': 1.2}),
    'wingeddemon': ('R:winged-demon', {'inner': False, 'blur': 1.2}),
    'woodpeckerfound': ('R:woodpecker', {'inner': False, 'blur': 1.2}),
    'birddaunian': ('R:bird-daunian', {'inner': False, 'blur': 1.2}),
    'lilyvase': ('R:lily-vase', {'inner': False, 'blur': 1.2}),
    'scallop': ('R:scallop', {'inner': False, 'blur': 1.2}),
    'horsegalloping': ('R:horse-galloping', {'inner': False, 'blur': 1.2}),
    'elephantfound': ('R:elephant-african', {'inner': False, 'blur': 1.2}),
    'ramhead': ('R:ram-head', {'inner': False, 'blur': 1.2}),
    'rockantelope': ('R:rock-antelope', {'inner': False, 'blur': 1.2}),
    'ostrichfound': ('R:ostrich', {'inner': False, 'blur': 1.2}),
    'amazighlozenge': ('R:amazigh-lozenge', {'inner': False, 'blur': 1.2}),
    'amazighzigzag': ('R:amazigh-zigzag', {'inner': False, 'blur': 1.2}),
    'amazighhand': ('R:amazigh-hand', {'inner': False, 'blur': 1.2}),
    'amazighsun': ('R:amazigh-sun', {'inner': False, 'blur': 1.2}),
    'amazighstar': ('R:amazigh-star', {'inner': False, 'blur': 1.2}),
}

def path(n):
    if n.startswith('A:'): return f'{ROOT}/Armoria/static/charges/{n[2:]}.svg'
    if n.startswith('R:'): return f'{HERE}/references/{n[2:]}.png'
    if n.startswith('Q:'): return glob.glob(f'{ROOT}/QGISsvgAnimals/**/{n[2:]}.svg', recursive=True)[0]
    return f'{ROOT}/Drawshield-Code/svg/charges/{n}.svg'
def pictures(files):
    with sync_playwright() as p:
        g = p.chromium.launch().new_page(viewport={'width': SIDE, 'height': SIDE}); page = f'{ROOT}/one.html'
        for f in files:
            open(page, 'w').write(f'<body style="margin:0;background:transparent"><img src="file://{os.path.abspath(f)}" style="width:{SIDE}px;height:{SIDE}px;object-fit:contain">')
            g.goto(f'file://{os.path.abspath(page)}'); g.wait_for_timeout(150); yield cv2.imdecode(np.frombuffer(g.screenshot(omit_background=True), np.uint8), cv2.IMREAD_UNCHANGED)
def crop(im):
    a = im[..., 3] > 100; y, x = np.where(a); m = 20; im = im[max(0, y.min() - m):y.max() + m, max(0, x.min() - m):x.max() + m]; s = 1400 / max(im.shape[:2])
    return cv2.copyMakeBorder(cv2.resize(im, None, fx=s, fy=s, interpolation=cv2.INTER_CUBIC), 40, 40, 40, 40, cv2.BORDER_CONSTANT, value=(0, 0, 0, 0))
def smooth(m, s): return cv2.GaussianBlur(m.astype(np.float32), (0, 0), s) > .5
def disc(n): return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (n, n))
def figure(im, line=9, least=260, edge=14, inner=True, blur=5):
    im = crop(im); a = im[..., 3] > 110; c = im[..., :3].astype(int); hi, lo = c.max(2), c.min(2); body = smooth(a, blur)
    if not inner: return body
    ln = smooth(a & (((hi - lo) / np.maximum(hi, 1) < .45) | (hi < 90)), 2.2) & (cv2.distanceTransform(body.astype(np.uint8), cv2.DIST_L2, 5) > edge)      # not the outline itself
    n, lab, st, _ = cv2.connectedComponentsWithStats(ln.astype(np.uint8), connectivity=8); ln = np.isin(lab, [i for i in range(1, n) if st[i, 4] > least and max(st[i, 2], st[i, 3]) > 26])
    wide = cv2.morphologyEx(ln.astype(np.uint8), cv2.MORPH_OPEN, disc(line)) > 0; ln = wide | (cv2.dilate(ln.astype(np.uint8), disc(max(1, line - 3))) > 0)      # thin lines get wide enough to be seen
    return smooth(body & ~smooth(ln, 2.5), 2.2)
def polygons(m):
    big = cv2.resize(cv2.GaussianBlur(m.astype(np.float32), (0, 0), 1.5), None, fx=2, fy=2, interpolation=cv2.INTER_LINEAR); c, h = cv2.findContours((big > .5).astype(np.uint8), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE); out = []
    for i, x in enumerate(c):
        if h[0][i][3] < 0 and len(x) > 7: out.append(Polygon(x[:, 0] / 2., [c[j][:, 0] / 2. for j in range(len(c)) if h[0][j][3] == i and len(c[j]) > 8]).buffer(0))
    return unary_union(out)
def soft(r):
    a = np.array(r.coords)[:-1]; k = np.exp(-.5 * (np.arange(-9, 10) / 3) ** 2); k /= k.sum()
    return a if len(a) <= 30 else np.stack([np.convolve(np.r_[a[-9:, i], a[:, i], a[:9, i]], k, 'valid') for i in (0, 1)], 1)

made = {}
for (key, (_, how)), im in zip(SOURCE.items(), pictures([path(n) for n, _ in SOURCE.values()])):
    g = polygons(figure(im, **how)); x0, y0, x1, y1 = g.bounds; s = 100 / max(x1 - x0, y1 - y0); mid = ((x0 + x1) / 2, (y0 + y1) / 2); made[key] = []
    for p in getattr(g, 'geoms', [g]):
        if p.area * s * s < .25: continue
        p = Polygon(soft(p.exterior), [soft(h) for h in p.interiors if Polygon(h).area * s * s > .12]).buffer(0).simplify(.45)
        made[key] += [[np.round((np.array(r.coords)[:-1] - mid) * s, 1).tolist() for r in (q.exterior, *q.interiors)] for q in getattr(p, 'geoms', [p]) if q.area]
json.dump(made, open(os.path.join(HERE, 'figures.json'), 'w'), separators=(',', ':')); print(len(made), 'bodies')
