#!/usr/bin/env python3
"""Sort the outline pictures from easy to hard: writes lib/page-order.txt (one page id a line, easiest first),
which build.py uses for the order inside each category. Hard = many closed areas to colour, small ones counting
less than big ones are easy to miss, plus how much of the page is line (busy drawings).
Run after adding pages, then build.py. Needs: pip install opencv-python numpy"""
import pathlib
import cv2
import numpy as np

here = pathlib.Path(__file__).resolve().parent.parent
src = here / "lib" / "pages"
rows = []
for f in sorted(src.rglob("*.png")):
    g = cv2.imdecode(np.fromfile(str(f), np.uint8), cv2.IMREAD_GRAYSCALE)
    s = 1000 / g.shape[0]
    if s != 1:
        g = cv2.resize(g, (round(g.shape[1] * s), 1000), interpolation=cv2.INTER_AREA)
    line = g < 180
    n, _, st, _ = cv2.connectedComponentsWithStats((~line).astype(np.uint8), connectivity=4)
    areas = st[1:, cv2.CC_STAT_AREA]
    areas = areas[areas >= 40]                 # specks left by the lines are not areas to colour
    score = len(areas) + 300 * line.mean()     # number of areas, plus how busy the lines are
    rows.append((score, f.relative_to(src).with_suffix("").as_posix()))
rows.sort()
(here / "lib" / "page-order.txt").write_text("".join(pid + "\n" for _, pid in rows), encoding="utf-8")
print("sorted", len(rows), "pages")
