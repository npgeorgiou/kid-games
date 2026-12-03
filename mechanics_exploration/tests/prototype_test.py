#!/usr/bin/env python3
"""Short tests of tribe-prototype.html, played with touch as his screen sends it (many small moves).
Each step says what it checks; expected results are the owner's words (3 Dec). Usage: python3 -I tests/prototype_test.py"""
import sys, time
from pathlib import Path
from playwright.sync_api import sync_playwright
PAGE = (Path(__file__).resolve().parent.parent / 'tribe-prototype.html').as_uri()
fails = 0
def step(name, ok, detail=''):
    global fails
    fails += not ok
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else ' :: ' + detail))

with sync_playwright() as p:
    t0 = time.time()
    b = p.chromium.launch(); ctx = b.new_context(viewport={'width': 1600, 'height': 1000}, has_touch=True); pg = ctx.new_page()
    pg.goto(PAGE); cdp = ctx.new_cdp_session(pg)
    def touch(pts):
        cdp.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [{'x': pts[0][0], 'y': pts[0][1]}]})
        for x, y in pts[1:]: cdp.send('Input.dispatchTouchEvent', {'type': 'touchMove', 'touchPoints': [{'x': x, 'y': y}]})
        cdp.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []}); pg.wait_for_timeout(60)
    def stroke(*pts, n=10):  # a finger moving through the points in small steps
        out = [pts[0]]
        for a, c in zip(pts, pts[1:]): out += [(a[0] + (c[0] - a[0]) * i / n, a[1] + (c[1] - a[1]) * i / n) for i in range(1, n + 1)]
        return out
    # where things are drawn, read from the page
    hexpos = lambda k: pg.evaluate("k=>{const c=center(k),m=svg.getScreenCTM();return[c.x*m.a+m.e,c.y*m.d+m.f]}", k)
    hand = lambda t: pg.evaluate("t=>{const e=[...document.querySelectorAll('#tray [data-gear]')].find(e=>e.getAttribute('data-type')===t);if(!e)return null;const r=e.getBoundingClientRect();return[r.x+r.width/2,r.y+r.height/2]}", t)
    placed = lambda: pg.evaluate("Object.fromEntries(S.gears.filter(g=>g.hex).map(g=>[g.hex,g.type]))")
    panel = lambda id: pg.evaluate("id=>{const r=document.getElementById(id).firstElementChild.getBoundingClientRect();return[r.x+r.width/2,r.y+r.height-30]}", id)
    GREENS, FOREST = '-3,1', '2,-3'

    # "I can drag a basket by dragging from the sidebars!!!": a drag starting on an empty spot of a side panel moves nothing
    touch(stroke(panel('panel'), hexpos(FOREST)))
    touch(stroke(panel('tray'), hexpos(FOREST)))
    step('a drag from an empty spot of a side panel places no piece', placed() == {}, str(placed()))

    # a chain: basket from the hand onto the greens, a road to the camp, a magnifying glass on the road
    touch(stroke(hand('basket'), hexpos(GREENS)))
    touch(stroke(*[hexpos(k) for k in [GREENS, '-2,1', '-1,1', '0,0']], n=6))
    touch(stroke(hand('grow'), hexpos('-2,1')))
    step('the magnifying glass sits on the road', placed().get('-2,1') == 'grow', str(placed()))
    # "drag and drop should register on the whole hex": grabbed at the hex's edge, the piece moves to the next road hex
    x, y = hexpos('-2,1'); touch(stroke((x - 48, y + 24), hexpos('-1,1')))
    step('a piece grabbed at the edge of its hex moves', placed().get('-1,1') == 'grow' and '-2,1' not in placed(), str(placed()))
    # "nodes stay ... people share food ... if there is not enough food, then randomly one person gets sick":
    # a season with no food: every piece stays where it was, and exactly one person is sick
    pg.reload(); pg.wait_for_timeout(200)
    touch(stroke(hand('basket'), hexpos(FOREST)))
    touch(stroke(*[hexpos(k) for k in [FOREST, '1,-2', '0,-1', '0,0']], n=6))
    touch(stroke(hand('grow'), hexpos('1,-2')))
    before = placed()
    go = pg.evaluate("(()=>{const r=document.querySelector('[data-go]').getBoundingClientRect();return[r.x+r.width/2,r.y+r.height/2]})()")
    touch([go])
    pg.wait_for_function("S.phase==='arrange'&&S.season===1", timeout=15000)
    step('after a hungry season every piece is still on the map', placed() == before, f'{before} -> {placed()}')
    sick = pg.evaluate("S.people.filter(p=>p.sick).length")
    step('after a hungry season exactly one person is sick', sick == 1, f'{sick} sick')
    print(f'{time.time() - t0:.1f}s'); b.close()
sys.exit(1 if fails else 0)
