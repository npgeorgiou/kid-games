#!/usr/bin/env python3
# The library page's test: what the player sees and what a tap does, on a landscape and a portrait screen.
# Usage: python3 library/tools/test_library.py   (run after library/build.py)
import os, sys, time
from urllib.parse import unquote
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PAGE = 'file://' + os.path.join(ROOT, 'index.html')
DONE_GAMES = ['arxitektones-tou-arxaiou-kosmou', 'dyo-nisoi', 'domatiakia', 'el-greco', 'saligarodromies']  # owner 30 Nov: "only these 2 for now"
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

    # Owner 6 Dec: "Master game index.html: add soft background music", "normalized to the same level" as the Architects' music, so switching
    # between the page and a game never changes how loud it is: the file is at the sounds' common loudness (tools/normalize-sounds.php, its
    # TARGET_I); it plays in a loop at the Architects' map music level (their MASTER_VOLUME x their music-map volume); a game opened stops it.
    import re, subprocess
    target = float(re.search(r"TARGET_I = (-?[\d.]+)", open(os.path.join(ROOT, 'tools', 'normalize-sounds.php')).read()).group(1))
    music = os.path.join(ROOT, 'library', 'sounds', 'music.mp3')
    log = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', music, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
    lufs = float(re.search(r"Summary:.*?I:\s*(-?[\d.]+) LUFS", log, re.S).group(1))
    step('the music file is at the sounds\' common loudness', abs(lufs - target) <= 0.3, str((lufs, target)))
    arch = open(os.path.join(ROOT, 'games', 'arxitektones-tou-arxaiou-kosmou', 'src', 'index.html'), encoding='utf-8').read()
    level = float(re.search(r"MASTER_VOLUME = ([\d.]+)", arch).group(1)) * float(re.search(r'"music-map": \[\["sounds/music-map.mp3", ([\d.]+)\]\]', arch).group(1))
    dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', music], capture_output=True, text=True).stdout)
    HEARD = """window.__sources=[]; const st=AudioBufferSourceNode.prototype.start, sp=AudioBufferSourceNode.prototype.stop, cn=AudioNode.prototype.connect;
      AudioNode.prototype.connect=function(d){ if(this instanceof AudioBufferSourceNode) this.__to=d; return cn.apply(this, arguments); };
      AudioBufferSourceNode.prototype.start=function(){ __sources.push(this); return st.apply(this, arguments); };
      AudioBufferSourceNode.prototype.stop=function(){ this.__stopped=true; return sp.apply(this, arguments); };"""
    PLAYING = "(d)=>__sources.filter(s=>s.buffer&&Math.abs(s.buffer.duration-d)<0.1&&!s.__stopped&&s.context.state==='running').map(s=>({loop:s.loop, level:s.__to&&s.__to.gain?s.__to.gain.value:null}))"
    ctx = browser.new_context(viewport={'width': 1920, 'height': 1080}, has_touch=True)
    ctx.add_init_script(HEARD)
    page = ctx.new_page(); page.goto(PAGE)
    page.touchscreen.tap(960, 1070)  # his first touch on the page, on the background below the tiles (a browser waits for one before sound)
    try: page.wait_for_function(PLAYING.replace('=>__sources', '=>!!__sources') + '.length', arg=dur, timeout=10000)
    except Exception: pass
    seen = page.evaluate(PLAYING, dur)
    step('the music plays in a loop from the start', len(seen) == 1 and seen[0]['loop'], str(seen))
    step('it plays at the Architects\' music level', len(seen) == 1 and seen[0]['level'] is not None and abs(seen[0]['level'] - level) < 1e-3, str((seen, level)))
    page.close(); ctx.close()

    # "icons are clickable and they open the game when clicked, the game opens in the same tab"
    # Owner 30 Nov: index.html alone, downloaded on its own, opens the games ("download them and open them on click").
    # The page is opened from a folder with no games next to it; GitHub's copy of each game is served from this repo's file.
    import shutil, tempfile, re
    alone = tempfile.mkdtemp()
    shutil.copy(os.path.join(ROOT, 'index.html'), alone)
    for i, game in enumerate(DONE_GAMES):
        ctx = browser.new_context(viewport={'width': 1920, 'height': 1080}, has_touch=True)
        ctx.add_init_script(HEARD)
        page = ctx.new_page()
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
        left = page.evaluate(PLAYING, dur)
        step('opening %s stops the page\'s music' % game, left == [], str(left))
        page.close(); ctx.close()
    shutil.rmtree(alone)
    browser.close()

print('%d FAIL' % fails)
sys.exit(1 if fails else 0)
