#!/usr/bin/env python3
# The library page's test: what the player sees and what a tap does, on a landscape and a portrait screen.
# Usage: python3 library/tools/test_library.py   (run after library/build.py)
import os, sys, time
from urllib.parse import unquote
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PAGE = 'file://' + os.path.join(ROOT, 'index.html')
DONE_GAMES = ['arxitektones-tou-arxaiou-kosmou', 'dyo-nisoi', 'domatiakia', 'el-greco']  # owner 30 Nov: "only these 2 for now"
fails = 0

def step(name, ok, detail=''):
    global fails
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else ': ' + detail))
    fails += 0 if ok else 1

def tiles(page):
    return page.locator('a.game')

with sync_playwright() as p:
    browser = p.chromium.launch()
    for w, h in [(1920, 1080), (800, 1280), (390, 844)]:
        page = browser.new_page(viewport={'width': w, 'height': h}, has_touch=True)
        page.goto(PAGE)
        size = '%dx%d' % (w, h)
        # "including all kids games that are marked done"
        step(size + ' shows the done games only', tiles(page).count() == len(DONE_GAMES), str(tiles(page).count()))
        # "displays icons"
        loaded = page.evaluate("[...document.querySelectorAll('a.game img')].every(i => i.complete && i.naturalWidth > 0)")
        step(size + ' every icon is shown', loaded)
        # "aware of screen size": every tile fully on screen, no sideways scrolling, tiles big enough to tap (about 2 cm)
        boxes = [tiles(page).nth(i).bounding_box() for i in range(tiles(page).count())]
        inside = all(b['x'] >= 0 and b['x'] + b['width'] <= w for b in boxes)
        step(size + ' every tile fits the screen width', inside, str(boxes))
        step(size + ' no sideways scrolling', page.evaluate('document.documentElement.scrollWidth') <= w)
        step(size + ' tiles are big enough to tap', all(b['width'] >= 150 for b in boxes), str(boxes))
        page.close()

    # "icons are clickable and they open the game when clicked, the game opens in the same tab"
    # Owner 30 Nov: index.html alone, downloaded on its own, opens the games ("download them and open them on click").
    # The page is opened from a folder with no games next to it; GitHub's copy of each game is served from this repo's file.
    import shutil, tempfile, re
    alone = tempfile.mkdtemp()
    shutil.copy(os.path.join(ROOT, 'index.html'), alone)
    for i, game in enumerate(DONE_GAMES):
        page = browser.new_page(viewport={'width': 1920, 'height': 1080}, has_touch=True)
        def serve(route):
            if slow: time.sleep(1)  # a slow line: the download takes a second
            path = unquote(route.request.url.split('/main/', 1)[1])
            route.fulfill(path=os.path.join(ROOT, path), headers={'access-control-allow-origin': '*', 'content-type': 'text/plain'})
        page.route('https://raw.githubusercontent.com/npgeorgiou/kid-games/main/**', serve)
        page.goto('file://' + os.path.join(alone, 'index.html'))
        title = re.search(r'<title>([^<]*)</title>', open(os.path.join(ROOT, 'games', game, game + '.html'), encoding='utf-8').read()).group(1)
        b = tiles(page).nth(i).bounding_box()
        slow = i == 0
        page.touchscreen.tap(b['x'] + b['width'] / 2, b['y'] + b['height'] / 2)
        if slow:  # owner 30 Nov: "add loading bar": while the game downloads, a bar shows on the tapped icon
            bar = page.evaluate("(i)=>{const t=document.querySelectorAll('a.game')[i], r=t.querySelector('.bar'); if(!r) return null; const a=r.getBoundingClientRect(), b=t.getBoundingClientRect(); return a.width>0 && a.left>=b.left && a.right<=b.right && a.bottom<=b.bottom}", i)
            step('a loading bar shows on the tapped icon while its game downloads', bar is True, str(bar))
        try:
            page.wait_for_function('t => document.title === t', arg=title, timeout=20000)
        except Exception:
            pass
        step('tapping icon %d opens %s from index.html alone' % (i + 1, game), page.title() == title, page.title())
        step('tapping icon %d stays in the same tab' % (i + 1), len(page.context.pages) == 1)
        page.close()
    shutil.rmtree(alone)
    browser.close()

print('%d FAIL' % fails)
sys.exit(1 if fails else 0)
