#!/usr/bin/env python3
"""Fits every brush of the tools page to its circle (owner 1 Dec: size remains; strength is the preset's own, as in Krita), from what
tools/brush_sheet.py painted with the factors list.json has now; run it, build, paint the sheet again and run it again until nothing moves.

  python3 fit_brushes.py <sheet folder>       rewrites the size factors in krita/candidates/list.json

At each of the five sizes the paint of a slow stroke and of a single tap should be as wide as the circle (the band holding 96% of its paint); the
factor is scaled by the circle over the mean of the two widths. A brush that paints nothing on a tap (wet brushes smear only when moved) is sized by
its stroke alone. A brush not yet sized starts at 1."""
import json, pathlib, re, sys
here = pathlib.Path(__file__).resolve().parent.parent
LIST = here / 'krita' / 'candidates' / 'list.json'
SIZES = [16, 32, 56, 96, 160]  # the circles' diameters
tools, moved = json.loads(LIST.read_text()), []
for tool, brushes in tools:
    f = pathlib.Path(sys.argv[1]) / (re.sub(r'[^A-Za-z]', '_', tool) + '.json'); sheet = json.loads(f.read_text()) if f.exists() else {}
    for b in brushes:
        if len(b) < 4: b.append([1] * 5)
        s = sheet.get(b[0] + '/' + b[2])
        if not s or 'error' in s or not all(s['widths']): continue  # not painted: kept as it is
        wide = [(w + t) / 2 if all(s['taps']) else w for w, t in zip(s['widths'], s['taps'])]  # stroke and tap alike
        b[3] = [round(min(5, max(0.1, fix * want / w)), 3) for fix, want, w in zip(b[3], SIZES, wide)]
        moved.append(max(abs(w - want) / want for want, w in zip(SIZES, wide)))
LIST.write_text(json.dumps(tools, ensure_ascii=False, indent=0))
print('%d brushes fitted; %d still off by more than 10%%' % (len(moved), sum(m > 0.1 for m in moved)))
