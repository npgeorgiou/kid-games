# Plays whole games through the screen with taps only (deck, rows, take buttons, panel buttons) and reports page errors.
# python3 tools/play_through.py  (after python3 build.py)
from playwright.sync_api import sync_playwright
import os, pathlib, random, tempfile
PAGE = pathlib.Path(__file__).resolve().parent.parent / 'coloretto.html'
SHOTS = tempfile.mkdtemp()
random.seed(3)
with sync_playwright() as p:
    b = p.chromium.launch(); g = b.new_page(viewport={'width': 1920, 'height': 1080})
    errors = []; g.on('pageerror', lambda e: errors.append(str(e)))
    g.goto(PAGE.as_uri()); g.screenshot(path=os.path.join(SHOTS, 'start.png'))
    results = []
    def tap(loc):
        try: loc.click(timeout=1500)
        except Exception: pass  # the screen changed under the tap (the computer's move); look again
    for n, mode in enumerate(['#one', '#two']):
        g.click(mode); shot = False
        for k in range(20000):
            if g.locator('#again').count() and g.locator('#panel').is_visible():
                g.screenshot(path=os.path.join(SHOTS, f'end{n}.png')); shown = g.evaluate("[...document.querySelectorAll('.name .total')].map(e=>e.textContent)"); ends = g.evaluate("[...document.querySelectorAll('#panel .line span:last-child')].map(e=>e.textContent)")
                if shown != ends: errors.append(f'live totals {shown} differ from the end totals {ends}')
                results.append((mode, g.inner_text('#panel h1'))); g.click('#home'); break
            over = g.evaluate("[...document.querySelectorAll('.row')].some(r=>r.querySelectorAll('.card').length>r.querySelectorAll('.rowcard i').length)")
            if over: errors.append('a row holds more cards than its places')
            goes = g.locator('.row.go'); takes = g.locator('.row .take')
            if goes.count(): tap(goes.nth(random.randrange(goes.count()))); continue
            if takes.count() and (random.random() < .35 or 'pulse' not in (g.get_attribute('#deck', 'class') or '')):
                tap(takes.nth(random.randrange(takes.count()))); continue
            if 'pulse' in (g.get_attribute('#deck', 'class') or ''):
                tap(g.locator('#deck'))
                if not shot and k > 20: g.wait_for_timeout(100); g.screenshot(path=os.path.join(SHOTS, 'play.png')); shot = True
                continue
            g.wait_for_timeout(15)
        else:
            g.screenshot(path=os.path.join(SHOTS, f'stuck{n}.png')); errors.append(f'game {n} did not end: ' + g.inner_text('#say')); break
    print('games:', results, 'page errors:', errors or 'none', 'pictures in', SHOTS); b.close()
