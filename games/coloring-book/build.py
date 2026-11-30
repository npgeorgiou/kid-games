#!/usr/bin/env python3
"""Build src/index.html into one self-contained coloring-book.html.
Inlines lib/mixbox (pigment mixing shader and its lookup picture, CC BY-NC 4.0, Secret Weapons) and the
lib/phosphor icons (MIT, Phosphor Icons) and the lib/palettes palettes where src has the markers /*%MIXBOX_GLSL%*/'', %MIXBOX_LUT% /*%ICONS%*/{} and /*%PALETTES%*/[]."""
import base64, json, pathlib, re
here = pathlib.Path(__file__).resolve().parent
out = (here / "src" / "index.html").read_text(encoding="utf-8")
glsl = (here / "lib" / "mixbox" / "mixbox.glsl").read_text(encoding="utf-8")
lut = base64.b64encode((here / "lib" / "mixbox" / "mixbox_lut.png").read_bytes()).decode()
icons = {}
for f in sorted((here / "lib" / "phosphor").glob("*-fill.svg")):
    icons[f.name[:-len("-fill.svg")]] = re.search(r'<path d="([^"]+)"', f.read_text()).group(1)
out = out.replace("/*%MIXBOX_GLSL%*/''", json.dumps(glsl)).replace("%MIXBOX_LUT%", "data:image/png;base64," + lut).replace("/*%ICONS%*/{}", json.dumps(icons))
pals, div = [], False
for line in (here / "lib" / "palettes" / "palettes.txt").read_text().splitlines():
    if not line.strip() or line.startswith("#"): continue
    grp, rest = line[0], line[2:]  # its column in the palettes popup
    if rest.strip() == "---": div = True; continue  # a divider line before the next palette
    name, hx = [t.strip() for t in rest.split("|")][:2]  # a third field is the extras' group (one progression, two, three, many hues), for the order check
    pals.append({"name": name, "hex": " ".join(hx.split()), "grp": grp, "div": div}); div = False
out = out.replace("/*%PALETTES%*/[]", json.dumps(pals))
prev = {f.stem: json.loads(f.read_text()) for f in sorted((here / "lib" / "previews").glob("*.json"))}  # brush previews, made by tools/previews.py
out = out.replace("/*%PREVIEWS%*/{}", json.dumps(prev))
pages = []  # outline pictures (lib/pages, 1-bit PNGs, inlined) with their small pictures (lib/page-thumbs, made by tools/page_thumbs.py), inlined
for f in sorted((here / "lib" / "pages").rglob("*.png")):
    pid = f.relative_to(here / "lib" / "pages").with_suffix("").as_posix()
    th = here / "lib" / "page-thumbs" / (pid + ".png")
    pages.append({"id": pid, "cat": pid.split("/")[0], "th": "data:image/png;base64," + base64.b64encode(th.read_bytes()).decode() if th.exists() else "",
                  "src": "data:image/png;base64," + base64.b64encode(f.read_bytes()).decode()})  # inside the game file, so it works opened from anywhere
out = out.replace("/*%PAGES%*/[]", json.dumps(pages))
(here / "coloring-book.html").write_text(out, encoding="utf-8")
print("wrote coloring-book.html", len(out), "bytes")
import runpy; runpy.run_path(str(here / "experiments" / "build.py"))  # the Krita brushes tuning page (experiments/), tested with the game's flows
