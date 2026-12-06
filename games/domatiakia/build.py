#!/usr/bin/env python3
"""Builds src/index.html into one self-contained domatiakia.html: three.js (lib/three.min.js) and the pack data inlined.
The pack data (models, icons, palettes, catalog, lighting) is made by tools/pack_data.py from the pack's two zips:
    python3 build.py <cozy-interiors-models.zip> <cozy-interiors-godot-demo.zip>
Without the zips the data is taken from the last built domatiakia.html: the pack's licence allows its models only inside the
finished game, so the repo keeps them nowhere else."""
import base64, pathlib, re, subprocess, sys
here = pathlib.Path(__file__).resolve().parent
out_file = here / "domatiakia.html"
if len(sys.argv) == 3:
    data = subprocess.run([sys.executable, str(here / "tools" / "pack_data.py"), *sys.argv[1:]], check=True, capture_output=True, text=True).stdout
else:
    data = re.search(r"<script>window\.DATA=(.*?);</script>", out_file.read_text(encoding="utf-8"), re.S).group(1)
src = (here / "src" / "index.html").read_text(encoding="utf-8")
three = (here / "lib" / "three.min.js").read_text(encoding="utf-8").replace("</script", "<\\/script")
out = src.replace("<script>/*%THREE%*/</script>", "<script>" + three + "</script>", 1).replace("<script>window.DATA=/*%DATA%*/null;</script>", "<script>window.DATA=" + data + ";</script>", 1)
out = out.replace("/*%SHUTTER%*/", "data:audio/mpeg;base64," + base64.b64encode((here / "sounds" / "shutter.mp3").read_bytes()).decode(), 1)   # the save sound (owner's recording)
out = out.replace("/*%MUSIC%*/", "data:audio/mpeg;base64," + base64.b64encode((here / "sounds" / "music.mp3").read_bytes()).decode(), 1)   # the background music (owner's file)
out_file.write_text(out, encoding="utf-8")
