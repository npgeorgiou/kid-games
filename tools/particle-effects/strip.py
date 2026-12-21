#!/usr/bin/env python3
# Cuts one colour row out of an effect sheet into a strip of frames, for a page to embed.
# python3 tools/particle-effects/strip.py <effect number> <row 0-8> <out.png> [frame size, default 64]
import sys, pathlib
from PIL import Image
HERE = pathlib.Path(__file__).resolve().parent
num, row, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
size = int(sys.argv[4]) if len(sys.argv) > 4 else 64
sheet = Image.open(HERE / 'effects' / (num + '.png'))
strip = sheet.crop((0, row * size, sheet.width, (row + 1) * size))
frames = sheet.width // size
while frames > 1 and strip.crop(((frames - 1) * size, 0, frames * size, size)).getbbox() is None: frames -= 1
strip.crop((0, 0, frames * size, size)).save(out)
print(out, frames, 'frames')
