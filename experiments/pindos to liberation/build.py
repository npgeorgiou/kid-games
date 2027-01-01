# Puts src/core.js (the rules) into src/page.html (the screen) and writes the one playable file.
import os
here = os.path.dirname(os.path.abspath(__file__))
read = lambda name: open(os.path.join(here, 'src', name), encoding='utf-8').read()
open(os.path.join(here, 'pindos-test.html'), 'w', encoding='utf-8').write(read('page.html').replace('/*CORE*/', read('core.js')))
