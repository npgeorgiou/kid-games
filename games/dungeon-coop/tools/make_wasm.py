#!/usr/bin/env python3
"""Compiles the fight (fight.c) for the page into src/fight.wasm.txt (base64), with the hash of the fight.c it was made from, which build.py checks. Needs clang with wasm-ld. Run after changing fight.c."""
import base64, hashlib, pathlib, subprocess, tempfile
here = pathlib.Path(__file__).resolve().parent; source = here / 'fight.c'
with tempfile.TemporaryDirectory() as d:
    out = pathlib.Path(d) / 'fight.wasm'
    subprocess.run(['clang', '--target=wasm32', '-DGAME', '-O3', '-w', '-ffreestanding', '-nostdlib', '-fvisibility=hidden', '-Wl,--no-entry', '-Wl,--export-dynamic', '-Wl,-z,stack-size=1048576', '-o', str(out), str(source)], check=True)
    data = base64.b64encode(out.read_bytes()).decode()
(here.parent / 'src' / 'fight.wasm.txt').write_text(hashlib.sha256(source.read_bytes()).hexdigest() + '\n' + data + '\n')
print('wrote src/fight.wasm.txt', len(data))
