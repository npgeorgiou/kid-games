#!/usr/bin/env python3
"""Build src/index.html into one self-contained saligarodromies.html: the owner's sound files in art/sounds/ go in as data, in place of the SOUNDS marker."""
import pathlib, json, base64
here = pathlib.Path(__file__).resolve().parent
AUDIO = {'.mp3': 'audio/mpeg', '.wav': 'audio/wav', '.ogg': 'audio/ogg'}
sounds_dir = here / "art" / "sounds"
sounds = {p.stem: 'data:%s;base64,' % AUDIO[p.suffix] + base64.b64encode(p.read_bytes()).decode() for p in sorted(sounds_dir.iterdir()) if p.suffix in AUDIO} if sounds_dir.exists() else {}
out = (here / "src" / "index.html").read_text(encoding="utf-8").replace("/*SOUNDS*/{}", json.dumps(sounds))
(here / "saligarodromies.html").write_text(out, encoding="utf-8")
print("wrote saligarodromies.html", len(out), "bytes")
