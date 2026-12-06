#!/usr/bin/env python3
# Builds the library page: library/src/index.html with each "@icon <name>" replaced by library/icons/<name>.webp,
# embedded, each "@sound <name>" by library/sounds/<name>.mp3, embedded, and each "@size <name>" by the size in bytes of games/<name>/<name>.html (for the download bar), written to index.html at the top of the repo, so the page is one file that opens by double-click.
import base64, os, re
here = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(here, 'src', 'index.html'), encoding='utf-8').read()

def icon(m):
    data = open(os.path.join(here, 'icons', m.group(1) + '.webp'), 'rb').read()
    return 'data:image/webp;base64,' + base64.b64encode(data).decode()

def sound(m):
    data = open(os.path.join(here, 'sounds', m.group(1) + '.mp3'), 'rb').read()
    return 'data:audio/mpeg;base64,' + base64.b64encode(data).decode()

def size(m):
    return str(os.path.getsize(os.path.join(os.path.dirname(here), 'games', m.group(1), m.group(1) + '.html')))

open(os.path.join(os.path.dirname(here), 'index.html'), 'w', encoding='utf-8').write(re.sub(r'@size ([\w-]+)', size, re.sub(r'@sound ([\w-]+)', sound, re.sub(r'@icon ([\w-]+)', icon, src))))
