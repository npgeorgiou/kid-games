#!/usr/bin/env python3
"""Build src/index.html into one self-contained el-greco.html.
Inlines the lib/phosphor icons (MIT, Phosphor Icons), the lib/palettes palettes, the outline pictures (lib/pages) and his final brush set
(experiments/krita/candidates/list.json: the presets, their tips and textures, the shared Krita core experiments/src/brush-core.js and Mixbox's table,
lib/mixbox, CC BY-NC 4.0, Secret Weapons), as experiments/build.py reads them; it also builds the experiments pages."""
import base64, json, pathlib, re
here = pathlib.Path(__file__).resolve().parent
out = (here / "src" / "index.html").read_text(encoding="utf-8")
import runpy; kb = runpy.run_path(str(here / "experiments" / "build.py"))  # the experiments pages, and the brush set as they read it
icons = {}
for f in sorted((here / "lib" / "phosphor").glob("*-fill.svg")):
    icons[f.name[:-len("-fill.svg")]] = re.search(r'<path d="([^"]+)"', f.read_text()).group(1)
out = out.replace("/*%ICONS%*/{}", json.dumps(icons))
pv = here / "lib" / "previews.json"
mine = here / "lib" / "my-previews.json"  # his own pictures (Make brush pictures, Export), over the painted ones
out = out.replace("/*%PREVIEWS%*/{}", json.dumps({**(json.loads(pv.read_text(encoding="utf-8")) if pv.exists() else {}), **(json.loads(mine.read_text(encoding="utf-8")) if mine.exists() else {})}))  # the brushes' pictures (tools/previews.py)
out = out.replace("/*%LAYOUT%*/[]", (here / "lib" / "layout.json").read_text(encoding="utf-8").strip())  # his tools and brush rows (lib/layout.json: the layout a new PC starts with)
toolset = [{"name": t["name"], "presets": [{k: p[k] for k in ("id", "text", "sizeFix", "full", "colour")} for p in t["presets"]]} for t in kb["cands"]]  # per tool its brushes: settings, size factors, his full-bucket %
out = out.replace("/*%BRUSH_CORE%*/", (here / "experiments" / "src" / "brush-core.js").read_text(encoding="utf-8")).replace("/*%BRUSHSET%*/[]", json.dumps(toolset))
out = out.replace("/*%BRUSH_ASSETS%*/{}", json.dumps(kb["cand_assets"])).replace("/*%BRUSH_MIXBOX%*/''", json.dumps(kb["lut"]))
pals, div = [], False
for line in (here / "lib" / "palettes" / "palettes.txt").read_text().splitlines():
    if not line.strip() or line.startswith("#"): continue
    grp, rest = line[0], line[2:]  # its column in the palettes popup
    if rest.strip() == "---": div = True; continue  # a divider line before the next palette
    name, hx = [t.strip() for t in rest.split("|")][:2]  # a third field is the extras' group (one progression, two, three, many hues), for the order check
    pals.append({"name": name, "hex": " ".join(hx.split()), "grp": grp, "div": div}); div = False
out = out.replace("/*%PALETTES%*/[]", json.dumps(pals))
pages = []  # outline pictures (lib/pages, 1-bit PNGs, inlined, so the game works opened from anywhere), easiest first (lib/page-order.txt, made by tools/page_order.py)
order = {pid: i for i, pid in enumerate((here / "lib" / "page-order.txt").read_text(encoding="utf-8").split())}
for f in sorted((here / "lib" / "pages").rglob("*.png")):
    pid = f.relative_to(here / "lib" / "pages").with_suffix("").as_posix()
    pages.append({"id": pid, "cat": pid.split("/")[0], "src": "data:image/png;base64," + base64.b64encode(f.read_bytes()).decode()})
pages.sort(key=lambda q: order.get(q["id"], len(order)))
out = out.replace("/*%PAGES%*/[]", json.dumps(pages))
(here / "el-greco.html").write_text(out, encoding="utf-8")
print("wrote el-greco.html", len(out), "bytes")
