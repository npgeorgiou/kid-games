#!/usr/bin/env python3
"""Build src/index.html into one self-contained saligarodromies.html: the sounds in art/sounds/ and the pictures in art/snail/, bird/, chicken/, frog/, bridge/ and gem/ go in as data, in place of the SOUNDS and ART markers, and the libraries in lib/ (GSAP, canvas-confetti) in place of their script tags."""
import pathlib, json, base64
here = pathlib.Path(__file__).resolve().parent
AUDIO = {'.mp3': 'audio/mpeg', '.wav': 'audio/wav', '.ogg': 'audio/ogg'}
sounds_dir = here / "art" / "sounds"
sounds = {p.stem: 'data:%s;base64,' % AUDIO[p.suffix] + base64.b64encode(p.read_bytes()).decode() for p in sorted(sounds_dir.iterdir()) if p.suffix in AUDIO} if sounds_dir.exists() else {}
art = {p.stem: 'data:image/webp;base64,' + base64.b64encode(p.read_bytes()).decode() for p in sorted(p for folder in ("snail", "bird", "chicken", "frog", "bridge", "gem", "tiles") for p in (here / "art" / folder).glob("*.webp"))}
out = (here / "src" / "index.html").read_text(encoding="utf-8").replace("/*SOUNDS*/{}", json.dumps(sounds)).replace("/*ART*/{}", json.dumps(art))
for lib in sorted((here / "lib").glob("*.js")):   # the animation libraries go in, so the game is one file
    tag = '<script src="../lib/%s"></script>' % lib.name
    out = out.replace(tag, "<script>\n" + lib.read_text(encoding="utf-8").replace("</script", "<\\/script") + "\n</script>")
(here / "saligarodromies.html").write_text(out, encoding="utf-8")
print("wrote saligarodromies.html", len(out), "bytes")
