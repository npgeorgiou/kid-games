#!/usr/bin/env python3
"""Takes out of the tools page the brushes that paint nothing in what tools/brush_sheet.py painted; their look-alikes are tools/lookalikes.py's.

  python3 pick_brushes.py <sheet folder>       rewrites krita/candidates/list.json without them"""
import json, pathlib, re, sys
here = pathlib.Path(__file__).resolve().parent.parent
LIST = here / 'krita' / 'candidates' / 'list.json'
sheets = pathlib.Path(sys.argv[1])
tools, gone = json.loads(LIST.read_text()), 0
for tool, brushes in tools:
    f = sheets / (re.sub(r'[^A-Za-z]', '_', tool) + '.json'); sheet = json.loads(f.read_text()) if f.exists() else {}
    def paints(b): s = sheet.get(b[0] + '/' + b[2]); return not s or ('grid' in s and s['mean'] and any(s['widths']))  # not on the sheet: kept
    gone += sum(1 for b in brushes if not paints(b)); brushes[:] = [b for b in brushes if paints(b)]
LIST.write_text(json.dumps(tools, ensure_ascii=False, indent=0))
print('%d brushes, %d out (paint nothing)' % (sum(len(b) for _, b in tools), gone))
