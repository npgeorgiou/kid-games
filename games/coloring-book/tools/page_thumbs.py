#!/usr/bin/env python3
"""Make the small pictures of the outline pictures for the pages view: lib/pages/<folder>/<name>.png ->
lib/page-thumbs/<folder>/<name>.png (240 px high, 1 bit). Run after adding pages, then build.py.
Needs: pip install opencv-python numpy"""
import pathlib
import cv2
import numpy as np

here = pathlib.Path(__file__).resolve().parent.parent
src, dst = here / "lib" / "pages", here / "lib" / "page-thumbs"
made = 0
for f in sorted(src.rglob("*.png")):
    out = dst / f.relative_to(src)
    if out.exists() and out.stat().st_mtime >= f.stat().st_mtime:
        continue
    g = cv2.imdecode(np.fromfile(str(f), np.uint8), cv2.IMREAD_GRAYSCALE)
    h = 240; w = round(g.shape[1] * h / g.shape[0])
    t = cv2.resize(g, (w, h), interpolation=cv2.INTER_AREA)
    t = np.where(t < 200, 0, 255).astype(np.uint8)  # lines stay visible when small
    out.parent.mkdir(parents=True, exist_ok=True)
    ok, buf = cv2.imencode(".png", t, [cv2.IMWRITE_PNG_BILEVEL, 1, cv2.IMWRITE_PNG_COMPRESSION, 9])
    buf.tofile(str(out)); made += 1
print("made", made, "small pictures")
