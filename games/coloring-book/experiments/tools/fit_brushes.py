#!/usr/bin/env python3
"""Fits every brush of the tools page to its circle and its paint to a full bucket (owner 1 Dec), from what tools/brush_sheet.py painted with the
factors list.json has now; run it, build, paint the sheet again and run it again until nothing moves.

  python3 fit_brushes.py <sheet folder>       rewrites the size and paint factors in krita/candidates/list.json

1. Size: at each of the five sizes the paint of a slow stroke and of a single tap should be as wide as the circle (the band holding 96% of its
   paint); the factor is scaled by the circle over the mean of the two widths.
2. Paint (owner 1 Dec: Block bristles too opaque, others too faint; a full bucket shows the brush's texture): where it lands, a full bucket's
   paint should be three quarters solid; a brush outside SOLID_BAND is scaled towards it. The bucket scales from there.
   A brush that paints nothing on a tap (wet brushes smear only when moved) is sized by its stroke alone."""
import json, pathlib, re, sys
here = pathlib.Path(__file__).resolve().parent.parent
LIST = here / 'krita' / 'candidates' / 'list.json'
SIZES, SOLID, SOLID_BAND = [16, 32, 56, 96, 160], 0.75, (0.7, 0.8)  # the circles' diameters; how solid a full bucket paints where it lands, and what counts as that
def solid(g):  # how solid the paint is where it lands (gaps do not count), 0..1
    a = [g[i] / 255 for i in range(3, len(g), 4) if g[i] > 12]
    return sum(a) / len(a) if a else 0
tools, moved = json.loads(LIST.read_text()), []
for tool, brushes in tools:
    f = pathlib.Path(sys.argv[1]) / (re.sub(r'[^A-Za-z]', '_', tool) + '.json'); sheet = json.loads(f.read_text()) if f.exists() else {}
    for b in brushes:
        s = sheet.get(b[0] + '/' + b[2])
        if not s or 'error' in s or not all(s['widths']): continue  # not painted: kept as it is
        wide = [(w + t) / 2 if all(s['taps']) else w for w, t in zip(s['widths'], s['taps'])]  # stroke and tap alike
        b[3] = [round(min(5, max(0.1, fix * want / w)), 3) for fix, want, w in zip(b[3], SIZES, wide)]
        got = solid(s['grid']['slow'])
        if got and not SOLID_BAND[0] <= got <= SOLID_BAND[1]: b[4] = round(min(4, max(0.2, b[4] * (SOLID / got) ** 0.5)), 3)  # the square root: the factor scales both opacity and flow
        moved.append(max(max(abs(w - want) / want for want, w in zip(SIZES, wide)), abs(got - SOLID) / SOLID - 0.05))
LIST.write_text(json.dumps(tools, ensure_ascii=False, indent=0))
print('%d brushes fitted; %d still off by more than 10%% (size) or out of the band (paint)' % (len(moved), sum(m > 0.1 for m in moved)))
