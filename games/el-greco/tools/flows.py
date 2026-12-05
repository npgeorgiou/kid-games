# Flow tests: what the owner does, in the running game: real page, real mouse drags at a real rate, real touches.
# Each flow runs on a small test paper (?paper=WxH, owner 21 Nov: tests run in seconds) that holds just the part of the full 1414x1000 (A4) paper it uses:
# PAPER names the size and where that part starts (ox, oy), and the page gives it that part's canvas grain; flows keep full-paper coordinates and the helpers shift them. Speed and undo-room flows keep the full paper.
# Colours are picked by their place in the Basic palette: 0 white, 1 black, 2 red, 3 orange, 4 yellow, 5 green, 6 blue, 7 purple, 8 pink, 9 brown (owner 21 Nov: every palette 10 colours).
# Each flow starts from a fresh page with no saved pictures and prints PASS or FAIL, its name, and what was seen.
import colorsys, os, time, json, pathlib, math, random, re
from playwright.sync_api import sync_playwright
GAME = pathlib.Path(__file__).resolve().parent.parent / 'el-greco.html'  # this copy's own build, so old and new code can be tested at once

# SECTION: HELPERS -- the page on its test paper, taps, holds, drags at a finger's speed, what the paper shows
def page(b, paper='400x250', off=(0, 0)):
    ctx = b.new_context(viewport={'width': 1280, 'height': 800}, has_touch=True)
    q = ctx.new_page(); q.ox, q.oy = off; q.goto(GAME.as_uri() + '?paper=%s@%d,%d' % (paper, *off))
    reload(q); return q  # a new browser context starts with nothing saved

def reload(q):  # S(x, y): what the paper shows at a full-paper point, for checks written inside the page
    q.reload(); q.wait_for_function("()=>window.__cb&&__cb.ready"); q.evaluate("([ox,oy])=>{window.S=(x,y)=>__cb.shown(x-ox,y-oy)}", [q.ox, q.oy])

def scr(q, x, y): return q.evaluate("([x,y])=>__cb.screenOf(x,y)", [x - q.ox, y - q.oy])

def tap(q, bid):
    opener = {'size': 'size', 'brush': 'tool', 'speed': 'speed'}.get(bid.split('-')[0]) if '-' in bid else None  # owner 21 Nov: sizes and brushes are chosen in a popup; owner 3 Dec: a tool's brushes open from the tool
    if bid.startswith('tool-'): opener = 'tools'  # owner 3 Dec: the tools open from one button
    if opener == 'tool': opener = q.evaluate("()=>__cb.toolId(__cb.st.tool)")  # a tool's brushes open when he chooses the tool
    if opener and not q.evaluate("(id)=>__cb.btn(id)", bid):
        if opener.startswith('tool-'): tap(q, opener)
        else: p = q.evaluate("(id)=>__cb.btn(id)", opener); q.mouse.click(p[0], p[1]); time.sleep(0.1)
    p = q.evaluate("(id)=>__cb.btn(id)", bid)
    if not p: raise RuntimeError('button %s not shown (tool %s, popup open: %s)' % (bid, q.evaluate("()=>__cb.st.tool"), q.evaluate("()=>!document.getElementById('pop').classList.contains('hide')")))
    q.mouse.click(p[0], p[1]); time.sleep(0.05)

def hold(q, bid, steps):  # holds a button for that many of the game's hold steps (0: a tap)
    p = q.evaluate("(id)=>__cb.btn(id)", bid); sec = (steps + 0.3) * q.evaluate("()=>__cb.holdStep") / 1000 if steps else 0.05
    q.mouse.move(p[0], p[1]); q.mouse.down(); time.sleep(sec); q.mouse.up(); time.sleep(0.05)

def drag(q, pts, step=9, per_move=False):  # paper points at a finger's speed: step paper pixels per 16 ms (9: about 550 a second, as on his screen); the pointer is where the finger
    s = [scr(q, *p) for p in pts]                                       # would be by now, so a slow test machine sends fewer moves but the stroke takes the real time.
    if per_move: return drag_moves(q, s, pts, step)                     # per_move: one move of step pixels after another, so each frame paints what one of his frames would (frame-time checks)
    q.mouse.move(*s[0]); q.mouse.down()
    for (x0, y0), (x1, y1), (a, c), (d, e) in zip(s, s[1:], pts, pts[1:]):
        t0, n = time.time(), max(abs(d - a), abs(e - c)) / step * 0.016  # seconds this part takes
        while True:
            f = min(1, (time.time() - t0) / n) if n > 0 else 1
            q.mouse.move(x0 + (x1 - x0) * f, y0 + (y1 - y0) * f)
            if f >= 1: break
            time.sleep(0.016)
    q.mouse.up(); time.sleep(0.1)

def drag_moves(q, s, pts, step):
    q.mouse.move(*s[0]); q.mouse.down()
    for (x0, y0), (x1, y1), (a, c), (d, e) in zip(s, s[1:], pts, pts[1:]):
        n = max(1, int(max(abs(d - a), abs(e - c)) / step))
        for i in range(1, n + 1): q.mouse.move(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n); time.sleep(0.016)
    q.mouse.up(); time.sleep(0.1)

def saved(q, n=1, most=6):  # the game keeps the picture by itself a moment after the last change: wait until it has
    t = time.time()
    while q.evaluate("()=>__cb.count()") < n and time.time() - t < most: time.sleep(0.2)

def shown(q, x, y): return q.evaluate("([x,y])=>__cb.shown(x,y)", [x - q.ox, y - q.oy])
def row(q, y): return q.evaluate("(y)=>{const o=[];for(let x=320;x<1080;x+=4)o.push(S(x,y));return o}", y)
def across(q, x, y, half=20): return q.evaluate("([x,y,h])=>{const s=[0,0,0];for(let i=-h;i<=h;i+=2){const c=S(x+i,y);s[0]+=c[0];s[1]+=c[1];s[2]+=c[2]}return s.map(v=>Math.round(v/(h+1)))}", [x, y, half])
def lum(c): return 0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2]
def report(ok, name, seen): print('%-4s %-48s %s' % ('PASS' if ok else 'FAIL', name, seen))

# SECTION: FLOWS -- one per owner rule, in the order he gave them


def f_undo(q):  # owner 21 Nov: undo takes back the last stroke exactly
    plain(q); tap(q, 'color-2'); drag(q, [(200, 200), (600, 300)])
    look = lambda: q.evaluate("()=>{const o=[];for(let y=80;y<520;y+=6)for(let x=180;x<620;x+=6)o.push(S(x,y));return o}")
    before = look(); tap(q, 'color-6'); drag(q, [(300, 100), (300, 500)]); crossed = look(); tap(q, 'undo'); time.sleep(0.2); after = look()
    report(after == before and crossed != before, 'undo takes back the last stroke exactly', 'pixels that differ from before the stroke: %d (the stroke changed %d)' % (sum(a != b for a, b in zip(after, before)), sum(a != b for a, b in zip(crossed, before))))

def f_two_fingers(q):
    plain(q); tap(q, 'color-1')
    cdp = q.context.new_cdp_session(q)
    a = [(300, 300), (800, 700)]  # the fingers' paper points; each move is 8 screen pixels at his paper's scale (about 12 paper pixels)
    t = lambda typ, pts: cdp.send('Input.dispatchTouchEvent', {'type': typ, 'touchPoints': [{'x': x, 'y': y, 'id': i} for i, (x, y) in pts]})
    t('touchStart', [(0, scr(q, *a[0]))]); time.sleep(0.03)
    t('touchStart', [(0, scr(q, *a[0])), (1, scr(q, *a[1]))])
    for k in range(1, 20):
        t('touchMove', [(i, scr(q, a[i][0] + k * 11.8, a[i][1])) for i in (0, 1)]); time.sleep(0.016)
    t('touchEnd', []); time.sleep(0.15)
    first, second = shown(q, 350, 300), shown(q, 850, 700)
    report(lum(first) > 200 and lum(second) > 200, 'touch: two fingers zoom, neither paints'  # owner 5 Dec: two fingers spreading and pinching zoom (was: the first paints)
           , 'under first %s, under second %s' % (first, second))

def f_stickers(q):  # owner 3 Dec (his rule changed): "remove the stickers tool": the tools menu has no sticker tool
    tap(q, 'tools'); time.sleep(0.1); ids = popup_ids(q, 'tool-'); q.keyboard.press('Escape'); time.sleep(0.1)
    report(ids and 'tool-sticker' not in ids, 'stickers: no sticker tool in the tools menu', 'tools %s' % ids)

def f_gallery(q):
    plain(q); tap(q, 'color-5'); drag(q, [(200, 500), (450, 500)])  # simple paint never dries, so it shows the same before and after it is kept (acrylic's look changes as it dries)
    painted = shown(q, 400, 500); tap(q, 'new'); time.sleep(0.5)
    blank = shown(q, 400, 500); n = q.evaluate("()=>__cb.count()")
    tap(q, 'gallery'); time.sleep(0.4)
    cards = q.evaluate("()=>[...document.querySelectorAll('#gal .card')].map(c=>{const r=c.getBoundingClientRect();return [r.left+r.width/2,r.top+r.height/2,c.classList.contains('cur')]})")
    old = [c for c in cards if not c[2]]
    if old: q.mouse.click(old[0][0], old[0][1]); time.sleep(0.6)
    back = shown(q, 400, 500)
    reload(q); time.sleep(0.2); reopened = shown(q, 400, 500)
    close = lambda a, b: max(abs(x - y) for x, y in zip(a, b)) <= 6
    report(n >= 1 and lum(blank) > 200 and old and close(back, painted) and close(reopened, painted), 'gallery: new keeps the old, open it again',
           'painted %s, new page %s, kept %d, opened again %s, after reload %s' % (painted, blank, n, back, reopened))


def f_ctrl_z(q):  # owner 21 Nov: Ctrl+Z takes back; Ctrl+X does not
    plain(q); tap(q, 'color-2'); drag(q, [(200, 300), (900, 300)]); painted = shown(q, 500, 300)
    q.keyboard.press('Control+x'); time.sleep(0.1); after_x = shown(q, 500, 300)
    q.keyboard.press('Control+z'); time.sleep(0.1); look = shown(q, 500, 300)
    report(lum(painted) < 150 and after_x == painted and lum(look) > 200, 'Ctrl+Z takes back the last stroke, Ctrl+X does nothing', 'painted %s, after Ctrl+X %s, after Ctrl+Z %s' % (painted, after_x, look))

def f_load(q):  # owner 21 Nov: a tap gives a full brush; holding goes round a third, two thirds, full, a third...; a third looks washed out from the start; owner 4 Dec (his rule changed): it goes round slower than every half second
    plain(q); levels = []
    for n in range(5): hold(q, 'color-6', n); levels.append(q.evaluate("()=>__cb.st.load"))
    p = q.evaluate("(id)=>__cb.btn(id)", 'color-6'); q.mouse.move(*p); q.mouse.down(); time.sleep(0.6); early = q.evaluate("()=>__cb.st.load"); q.mouse.up(); time.sleep(0.05)  # half a second and a little: the old step
    levels.append(early)
    hold(q, 'color-6', 1); drag(q, [(200, 300), (500, 300)])
    hold(q, 'color-6', 0); drag(q, [(200, 600), (500, 600)])
    little, full = lum(shown(q, 300, 300)), lum(shown(q, 300, 600))
    report(levels == [3, 1, 2, 3, 1, 3] and little > full + 30, 'paint amount: a tap is full, holding goes round; little paint is washed out',
           'after a tap, then holding 1, 2, 3, 4 steps, then half a second: %s; brightness near the start with a third %d, full %d' % (levels, little, full))


GUIDE_FILE = 'owner-shots/2026-11-21-guide-yellow-building.jpg'
def load_guide(q, path=GUIDE_FILE):  # as he does: the guide button opens the PC's pictures, he picks one
    pt = q.evaluate("()=>__cb.btn('guide')")
    with q.expect_file_chooser(timeout=8000) as fc: q.mouse.move(*pt); q.mouse.down(); q.mouse.up()
    fc.value.set_files(path); time.sleep(2)
def guide_px(q, x, y):  # the guide picture's colour at a full-paper point: the picture fitted whole onto the paper, on white (as the game fits it)
    from PIL import Image
    W, H = q.evaluate("()=>[__cb.CW, __cb.CH]"); im = Image.open(GUIDE_FILE).convert('RGB'); sc = min(W / im.width, H / im.height)
    w, h = round(im.width * sc), round(im.height * sc); X, Y = x - q.ox - (W - w) / 2, y - q.oy - (H - h) / 2
    return im.resize((w, h)).getpixel((int(X), int(Y))) if 0 <= X < w and 0 <= Y < h else (255, 255, 255)
def guide_seen(q, pts):  # how many of the points show the guide picture at full strength (only points where the picture differs from the paper)
    paper = q.evaluate("()=>__cb.paper"); pts = [p for p in pts if sum(abs(a - b) for a, b in zip(guide_px(q, *p), paper)) > 90]
    return sum(sum(abs(a - b) for a, b in zip(shown(q, *p), guide_px(q, *p))) < 60 for p in pts), len(pts)
def full_strength(seen, n): return n > 0 and seen >= 0.75 * n  # the rest differ by resampling at the picture's fine edges; a see-through picture matches almost nowhere
GRID = [(x, y) for x in range(620, 1000, 23) for y in range(390, 620, 19)]

def f_guide_place(q):  # owner 3 Dec (his rule changed): "the loaded picture is shown in full opacity, and the paint goes on top of it, like whatever i paint, even with watercolor, replaces the picture where it touches it"
    choose(q, 'Watercolour', 0); tap(q, 'color-6'); drag(q, [(640, 420), (980, 420)])  # first on bare paper: what the stroke looks like there
    load_guide(q); seen, n = guide_seen(q, [p for p in GRID if abs(p[1] - 420) > 30])
    choose(q, 'Watercolour', 0); tap(q, 'color-6'); drag(q, [(640, 560), (980, 560)])  # the same stroke over the picture
    bare, over = [[across(q, x, y, 4) for x in range(680, 950, 30)] for y in (420, 560)]
    diff = sum(sum(abs(a - b) for a, b in zip(u, v)) for u, v in zip(bare, over)) / len(bare)
    edge = [(x, 560 + o) for x in range(680, 950, 10) for o in list(range(-40, -6, 2)) + list(range(8, 42, 2))]  # owner 4 Dec: "there are white gaps at the edges": no paper white along the stroke's edges where the picture is not white
    paper = q.evaluate("()=>__cb.paper"); near = lambda c, d: sum(abs(a - b) for a, b in zip(c, d))
    halo = [p for p in edge if near(shown(q, *p), paper) < 40 and near(guide_px(q, *p), paper) > 90]  # bare paper showing where neither paint nor the picture is white
    report(full_strength(seen, n) and diff < 45 and not halo, 'guide picture: shown at full strength, the paint (watercolour) replaces it where it touches',
           'picture shown at full strength at %d of %d points; the stroke over it differs from the same stroke on bare paper by %d; paper white at its edges: %d of %d points' % (seen, n, diff, len(halo), len(edge)))

def f_guide_no_white(q):  # owner 4 Dec: "the white around the paint over the pic, not fixed" (his shot: dark red over a teal picture): every tool's brush over a dark picture, no light rim
    load_guide(q, 'tools/teal-picture.png'); teal = lum(shown(q, 400, 300)); paper = q.evaluate("()=>__cb.paper"); rims = []
    tools = [t[0] for t in q.evaluate("()=>__cb.tools()") if t[0] not in ('Eraser', 'Effects')]  # effects paint light on purpose
    for k, tool in enumerate(tools):
        y = 45 + 48 * k; choose(q, tool, 0); tap(q, 'color-2'); drag(q, [(60, y), (700, y)]); time.sleep(0.2)
        body = sum(lum(shown(q, x, y)) for x in range(100, 660, 10)) / 56  # the paint itself, along the stroke's middle (thin paint, as watercolour, may be lighter than a dark picture)
        light = [x for x in range(80, 680, 4) for o in range(-30, 31, 2) if lum(shown(q, x, y + o)) > max(teal, body) + 60]  # a whitish rim: far lighter than both the picture and the paint
        if light: rims.append('%s %d' % (tool, len(light)))
    report(teal < 150 and not rims, 'guide picture: no whitish rim round any tool\'s paint over a dark picture', 'picture %d; points far lighter than both the picture and the paint: %s' % (teal, rims or 'none'))

def f_esc(q):  # owner 21 Nov: Esc leaves other views
    tap(q, 'gallery'); time.sleep(0.4); shown_gal = q.evaluate("()=>!document.getElementById('gal').classList.contains('hide')")
    q.keyboard.press('Escape'); time.sleep(0.2); gone = q.evaluate("()=>document.getElementById('gal').classList.contains('hide')")
    report(shown_gal and gone, 'Esc closes the gallery', 'gallery open %s, closed after Esc %s' % (shown_gal, gone))

def f_guide_menu(q):  # owner 21 Nov: the guide picture can be changed without a new page
    load_guide(q)
    tap(q, 'guide'); time.sleep(0.2); opts = [q.evaluate("(i)=>!!__cb.btn(i)", i) for i in ('guide-pick', 'guide-show', 'guide-remove')]
    tap(q, 'guide-remove'); time.sleep(0.2); gone = guide_seen(q, GRID)[0] == 0
    report(all(opts) and gone, 'guide picture: change, show or hide, remove', 'choices shown %s, removed %s' % (opts, gone))

def f_undo_all(q):  # owner 21 Nov: undo goes all the way back (24 big strokes over a 640x384 paper: more changed tiles than the undo room on the graphics card holds, so old steps come back from memory)
    plain(q); tap(q, 'size-4'); tap(q, 'color-1'); n = 24
    for k in range(n): drag(q, [(20, 40 + k * 13), (620, 60 + k * 13), (20, 80 + k * 13)], step=20)  # quick (1250 px/s) but below lifting off (owner 23 Nov: a flick lifts the brush)
    dark = lum(shown(q, 320, 50))
    for k in range(n): q.keyboard.press('Control+z'); time.sleep(0.15)
    time.sleep(1.0); look = [lum(shown(q, 320, 50 + k * 13)) for k in range(0, n, 4)]
    report(dark < 80 and min(look) > 200, 'undo goes all the way back to the empty page', 'painted %d, after %d undos %s' % (dark, n, look))

def f_delete(q):  # owner 21 Nov: delete the open picture, so a child cannot do it by accident (as the architects game's restart)
    k = q.evaluate("()=>__cb.count()"); plain(q); tap(q, 'color-2'); drag(q, [(200, 300), (900, 300)]); saved(q, k + 1)  # the pictures kept before this one, then this one kept too
    n0 = q.evaluate("()=>__cb.count()"); tap(q, 'delete'); time.sleep(0.3); n1 = q.evaluate("()=>__cb.count()"); still = shown(q, 500, 300)
    time.sleep(6.3); tap(q, 'delete'); time.sleep(0.3); n2 = q.evaluate("()=>__cb.count()")
    tap(q, 'delete'); time.sleep(0.1); tap(q, 'delete'); time.sleep(0.6); n3 = q.evaluate("()=>__cb.count()"); look = shown(q, 500, 300)
    report(n0 == k + 1 and n1 == n0 and lum(still) < 150 and n2 == n0 and n3 == k and sum(abs(a - b) for a, b in zip(look, still)) > 90, 'delete: one press only warns, a second press soon after deletes',  # then the newest other picture opens, or a new page
           'pictures before %d, after one press %d, after a press 6 s later %d, after two quick presses %d, the red line %s, page now %s' % (n0, n1, n2, n3, still, look))

def f_delete_elsewhere(q):  # owner 21 Nov: after the first delete press, touching anywhere else takes the warning back
    k = q.evaluate("()=>__cb.count()"); plain(q); tap(q, 'color-2'); drag(q, [(200, 300), (900, 300)]); saved(q, k + 1)
    tap(q, 'delete'); q.mouse.click(4, 4); time.sleep(0.1); tap(q, 'delete'); time.sleep(0.6); n = q.evaluate("()=>__cb.count()")
    report(n == k + 1, 'delete: a touch elsewhere takes the warning back', 'pictures before %d, after press, touch elsewhere, press: %d' % (k + 1, n))



FLOWS = {'undo': f_undo,
         'two_fingers': f_two_fingers, 'stickers': f_stickers, 'gallery': f_gallery, 'ctrl_z': f_ctrl_z, 'load': f_load, 'esc': f_esc, 'guide_menu': f_guide_menu, 'guide_place': f_guide_place, 'guide_no_white': f_guide_no_white, 'undo_all': f_undo_all, 'delete': f_delete, 'delete_elsewhere': f_delete_elsewhere}

# SECTION: PAPERS AND RUN -- each flow's test paper, the test-paper flow, the runner
PAPER = {  # flow: (test paper, where it starts on the full paper); not named: 400x250 from the top left
    'undo': ('520x500', (140, 50)), 'two_fingers': ('820x500', (250, 250)),
    'stickers': ('400x250', (600, 375)), 'gallery': ('400x250', (100, 375)), 'ctrl_z': ('800x120', (150, 240)),
    'load': ('400x420', (150, 240)), 'undo_all': ('640x384', (0, 0)),
    'delete': ('800x250', (150, 175)), 'delete_elsewhere': ('800x250', (150, 175)),
    'speed_lift': ('820x200', (0, 0)),
    'picker': ('400x300', (250, 250)), 'picker_shows': ('500x200', (250, 200))}

def f_test_paper(q):  # owner 21 Nov: tests on a smaller paper: the page takes its size from the address, and a stroke lands where it is drawn
    plain(q); tap(q, 'color-1'); drag(q, [(100, 125), (300, 125)])
    size, on, off = q.evaluate("()=>[__cb.CW,__cb.CH]"), lum(shown(q, 200, 125)), lum(shown(q, 200, 40))
    report(size == [400, 250] and on < 80 and off > 200, 'test paper: 400x250 from the address, strokes land where drawn', 'paper %s, on the stroke %d, beside it %d' % (size, on, off))
FLOWS['test_paper'] = f_test_paper


def f_pal_keep_colours(q):  # owner 23 Nov 22:37, point 2: no palette colour disappears; a palette's own near-white or near-black is its white or black bucket
    bad = []
    for name in ('Basic', 'Scandi Brick and Slate', 'Earth, Sage and Sky', 'Red', 'Standard rainbow'):
        i = q.evaluate("(n)=>__cb.palIndex(n)", name); own = q.evaluate("(i)=>__cb.pal(i).map(c=>c.map(v=>Math.round(v*255)))", i)
        tap(q, 'palette'); time.sleep(0.3); tap(q, 'pal-%d' % i); time.sleep(0.1); got = []
        for c in pots_shown(q): tap(q, c); got.append(q.evaluate("()=>__cb.color()"))
        lost = [c for c in own if c not in got]
        if lost or lum(got[0]) < 235 or lum(got[1]) > 25: bad.append('%s: lost %s, first two %s %s' % (name, lost, got[0], got[1]))
    report(not bad, 'buckets: every palette colour shown, white and black first', '; '.join(bad))
FLOWS['pal_keep_colours'] = f_pal_keep_colours

def f_pot_ring_inside(q):  # owner 23 Nov 22:37, point 3: the chosen bucket's ring never goes off the screen or under the paper; owner 3 Dec: the palette is a column right of the paper; owner 5 Dec: the buttons left of the paper, the palette alone on its right
    bad = []
    for w, h in ((1280, 800), (1920, 1080), (1366, 768)):
        q.set_viewport_size({'width': w, 'height': h}); time.sleep(0.3)
        for c in pots_shown(q):
            tap(q, c); time.sleep(0.25)
            r = q.evaluate("()=>{const e=document.querySelector('#bottom .pot.on'),k=e.getBoundingClientRect(),s=getComputedStyle(e),sc=k.width/e.offsetWidth,o=(parseFloat(s.outlineOffset)+parseFloat(s.outlineWidth))*sc,p=document.getElementById('paper').getBoundingClientRect(),b=innerWidth;return [k.left-o,k.right+o,p.right,b,k.top-o,k.bottom+o,innerHeight]}")
            if r[0] < r[2] or r[1] > r[3] or r[4] < 0 or r[5] > r[6]: bad.append('%dx%d %s: ring %d..%d (top %d bottom %d), paper ends %d, screen ends %d, screen %d' % (w, h, c, r[0], r[1], r[4], r[5], r[2], r[3], r[6]))
    q.set_viewport_size({'width': 1280, 'height': 800}); time.sleep(0.3)  # back to the screen the other steps are measured on
    report(not bad, 'buckets: chosen ring stays between the paper and the screen edge, on the screen', '%d wrong: %s' % (len(bad), bad[:3]))
FLOWS['pot_ring_inside'] = f_pot_ring_inside


def run_one(b, n):  # one flow on its own fresh page; its lines printed together, so parallel flows never interleave
    import io, contextlib
    out, t0 = io.StringIO(), time.time()
    with contextlib.redirect_stdout(out):
        q = kb_page(b) if n.startswith('kb_') else kc_page(b) if n.startswith('kc_') else page(b, *PAPER.get(n, ('400x250', (0, 0)))); t0, c0 = time.time(), cpu()
        try: (FLOWS.get(n) or KC_FLOWS.get(n) or STEPS[n])(q)  # a whole-game step can also be run on its own
        except Exception as e: report(False, n, 'error: %s' % str(e).splitlines()[0])
        print('TIME %-44s %.1f s  CPU %.1f s' % (n, time.time() - t0, cpu() - c0)); q.context.close()  # every flow timed (a slow test is fixed first)
    return out.getvalue()

def cpu():  # processor seconds this worker and its browser have used
    import psutil
    me = psutil.Process(); ps = [me] + me.children(recursive=True); t = 0
    for p in ps:
        try: c = p.cpu_times(); t += c.user + c.system
        except Exception: pass
    return t

def worker(todo, done):  # one browser per worker process; takes the next flow until none is left
    with sync_playwright() as p:
        b = p.chromium.launch()
        while True:
            try: n = todo.get_nowait()
            except Exception: break
            done.put(run_one(b, n))
        b.close()

FIRST = {n: k for k, n in enumerate(('whole_game', 'kb_game_brushes', 'kb_marker_passes', 'kb_wet_mixing', 'kb_wet_load'))}  # the longest flows start first
WORKERS = 6  # flows wait on the page most of the time, so more workers than processors

def run(names):  # owner 30 Nov: every test on every commit, all in under 60 s: the flows run at once over WORKERS browsers, the longest first
    import multiprocessing as mp
    names = list(names or FLOWS); t0 = time.time()
    todo, done = mp.Queue(), mp.Queue()
    for n in sorted(names, key=lambda n: FIRST.get(n, len(FIRST))): todo.put(n)
    ps = [mp.Process(target=worker, args=(todo, done)) for _ in range(min(WORKERS, len(names)))]
    for w in ps: w.start()
    for _ in names: print(done.get(), end='', flush=True)
    for w in ps: w.join()
    print('TIME %-44s %.1f s' % ('all', time.time() - t0))

# SECTION: LATER FLOWS -- owner rules from 21 Nov afternoon on


def f_picker(q):  # owner 21 Nov 17:26: a colour picker next to the palette: tap it, tap the painting, paint with that colour
    plain(q); tap(q, 'size-2'); tap(q, 'color-2'); drag(q, [(300, 300), (600, 300)])
    tap(q, 'color-6'); tap(q, 'pick'); s = scr(q, 450, 300); q.mouse.click(*s); time.sleep(0.1)
    drag(q, [(300, 450), (600, 450)]); a, b = shown(q, 450, 300), shown(q, 450, 450)
    report(max(abs(a[i] - b[i]) for i in range(3)) < 12, 'colour picker: the picked red paints red', 'picked from %s, painted %s' % (a, b))

def f_keep_amount(q):  # owner 21 Nov 17:26: with a paint amount chosen, choosing another colour keeps it
    hold(q, 'color-2', 1); lv = q.evaluate("()=>__cb.st.load"); tap(q, 'color-6')
    report(lv == 1 and q.evaluate("()=>__cb.st.load") == 1, 'another colour keeps the paint amount', 'a third chosen (%s), after another colour %s' % (lv, q.evaluate("()=>__cb.st.load")))

FLOWS.update({'picker': f_picker, 'keep_amount': f_keep_amount})

def f_picker_shows(q):  # owner 21 Nov 18:29: the colour picker has its own pointer, and beside it a big swatch of the colour it would pick there
    plain(q); tap(q, 'size-3'); tap(q, 'color-2'); drag(q, [(300, 300), (700, 300)])
    brush = q.evaluate("()=>document.getElementById('paper').style.cursor")
    tap(q, 'pick'); s = scr(q, 500, 300); q.mouse.move(*s); time.sleep(0.2)
    own = q.evaluate("()=>document.getElementById('paper').style.cursor")
    sw = q.evaluate("()=>{const e=document.getElementById('pickpeek');if(!e||e.classList.contains('hide'))return null;const r=e.getBoundingClientRect();return [r.width,getComputedStyle(e).backgroundColor]}")
    report(own != brush and sw is not None and sw[0] >= 60 and 'rgb(2' in sw[1], 'colour picker: own pointer and a big swatch of the colour under it', 'pointer changed %s, swatch %s' % (own != brush, sw))
FLOWS['picker_shows'] = f_picker_shows

def f_picker_touch(q):  # owner 24 Nov 16:56, point 1: the colour picker does not work on a touch screen (no mouse to move): a finger touches, slides onto the colour, lifts, and that colour paints
    plain(q); tap(q, 'size-3'); tap(q, 'color-2'); drag(q, [(300, 300), (700, 300)]); tap(q, 'color-6'); tap(q, 'pick')
    cdp = q.context.new_cdp_session(q); t = lambda typ, pts: cdp.send('Input.dispatchTouchEvent', {'type': typ, 'touchPoints': [{'x': x, 'y': y, 'id': 0} for x, y in pts]})
    t('touchStart', [scr(q, 500, 150)]); time.sleep(0.05)
    for k in range(1, 11): t('touchMove', [scr(q, 500, 150 + k * 15)]); time.sleep(0.016)
    sw = q.evaluate("()=>{const e=document.getElementById('pickpeek');return e&&!e.classList.contains('hide')?getComputedStyle(e).backgroundColor:null}")
    t('touchEnd', []); time.sleep(0.15)
    drag(q, [(300, 450), (700, 450)]); a, b = shown(q, 500, 300), shown(q, 500, 450)
    report(sw is not None and 'rgb(2' in sw and max(abs(a[i] - b[i]) for i in range(3)) < 12, 'colour picker by touch: slide onto a colour, lift, it paints that colour', 'swatch while touching %s, picked from %s, painted %s' % (sw, a, b))
FLOWS['picker_touch'] = f_picker_touch
PAPER['picker_touch'] = ('800x600', (0, 0))
PAPER['guide_no_white'] = ('800x600', (0, 0))
def f_wet_touch(q):  # owner 4 Dec: "touching with the black brush the previous red stroke a bit and the whole brush changed to red ... probably most wet brushes"
    wet = ['memileo 01 Brush - Flat Tip', 'Clooms dirty dry brush', 'i)_Wet_Bristles_Rough', 'Smudge_soft', 'rch) Smudgechalk', 'Clooms fine dry drawing']  # wet brushes that kept the red, one or more per tool
    where = {n: (t[0], t[1].index(n)) for t in q.evaluate("()=>__cb.tools()") for n in t[1] if n in wet}; bad = []
    for k, name in enumerate(wet):
        y = 60 + 90 * k; choose(q, *where[name]); tap(q, 'size-2'); tap(q, 'color-2'); drag(q, [(300, y + 30), (500, y + 30)])
        tap(q, 'color-1'); drag(q, [(120, y), (300, y + 15), (420, y + 15), (560, y), (760, y)])  # the black dips into the red's edge a little, then goes on over paper
        red = lambda xs: max(c[0] - c[2] for c in (shown(q, x, y) for x in xs))  # red over blue along the black stroke
        near, far = red(range(570, 610, 8)), red(range(720, 760, 8))  # just past the dip into the red, and 150 px further over bare paper
        if far > near * 2 / 3: bad.append('%s %d->%d' % (name, near, far))
    if SHOT: open(SHOT, 'wb').write(q.screenshot())  # the picture he asked for, before and after (owner 4 Dec)
    report(not bad, 'wet brushes: red picked up runs out as it is laid', 'red kept as strong further on: %s' % (bad or 'none'))
SHOT = os.environ.get('WET_TOUCH_SHOT')
FLOWS['wet_touch'] = f_wet_touch
PAPER['wet_touch'] = ('800x600', (0, 0))
for n in ('guide_place', 'guide_menu', 'gallery_guide_hidden'): PAPER[n] = ('400x250', (600, 375))  # the middle of the paper, where the picture is

def f_palettes(q):  # owner 22 Nov 00:21, changed by him 23 Nov 10:27 and 22:37: four columns of 12; column 1 his monochromes with Payne's grey (his hex) between Blue and Purple, then a grey scale
    # in the same steps; column 2 the 5 rainbows, then extras; no row above the columns (Basic is one of the extras); the popup most of the screen
    import csv
    def his(name): return [[[int(h[k:k + 2], 16) for k in (1, 3, 5)] for h in r[1:11]] for r in list(csv.reader(open(GAME.parent / 'lib' / 'owner-palettes' / name)))[1:] if r and "Payne" not in r[0]]
    mono, rainbow = his('monochromatic.csv'), his('rainbow.csv')
    payne = [[int(h[k:k + 2], 16) for k in (1, 3, 5)] for h in "#15283C,#253A4E,#364C62,#495F75,#5D728A,#70879F,#859CB4,#9AB2CA,#AFC7E1,#C5DDF8".split(',')]
    tap(q, 'palette'); time.sleep(0.3); cols = pal_dom(q)
    c = [[p['cols'] for p in col] for col in cols]
    grey = c[0][11] if len(c[0]) > 11 else []
    grey_ok = len(grey) == 10 and all(max(g) - min(g) <= 2 for g in grey) and all(grey[i][0] < grey[i + 1][0] for i in range(9))
    above = q.evaluate("()=>document.querySelectorAll('.palpic .pal').length")
    box = q.evaluate("()=>{const r=document.querySelector('.popbox').getBoundingClientRect();return [r.width/innerWidth,r.height/innerHeight]}")
    # owner 24 Nov 13:31, point 2: every monochrome (Payne's grey and the grey scale too) spread a bit wider than his: its darkest darker, its lightest lighter, still dark to light
    his_mono = mono[:7] + [payne] + mono[7:] + [[[v] * 3 for v in (38, 56, 74, 94, 115, 136, 158, 180, 203, 226)]]
    lum = lambda k: 0.3 * k[0] + 0.59 * k[1] + 0.11 * k[2]
    wider = len(c[0]) == 12 and all(lum(n[0]) < lum(o[0]) - 6 and (lum(n[-1]) > lum(o[-1]) + 6 or lum(n[-1]) > 245) and all(lum(n[i]) < lum(n[i + 1]) for i in range(9)) for n, o in zip(c[0], his_mono))
    ok = [len(x) for x in c] == [12] * 4 and wider and grey_ok  # owner 23 Nov 22:37: Payne's grey between Blue and Purple and c[1][:5] == rainbow and above == 0 and box[0] > 0.8 and box[1] > 0.75
    report(ok, 'palettes: four columns of 12, monochromes (a bit wider than his) then Payne\'s grey and a grey scale, nothing above',
           'columns %s, monochromes wider than his %s, grey scale %s, rainbows %s, above %d, popup %.0f%% x %.0f%%' % ([len(x) for x in c], wider, grey_ok, c[1][:5] == rainbow, above, box[0] * 100, box[1] * 100))
FLOWS['palettes'] = f_palettes


def pal_dom(q):  # the popup's columns as they are drawn: per column, per palette, its colours (r,g,b) and its box
    return q.evaluate("()=>[...document.querySelectorAll('.palcols .palcol')].map(c=>[...c.querySelectorAll('.pal')].map(p=>{const r=p.getBoundingClientRect();return {cols:[...p.querySelectorAll('u')].map(u=>getComputedStyle(u).backgroundColor.match(/\\d+/g).map(Number)),box:[r.left,r.top,r.right,r.bottom]}}))")

def f_pal_dividers(q):  # owner 23 Nov: a vertical divider between column 1 (monochromes) and column 2; a horizontal one in column 2 after its 5 rainbows
    # owner 24 Nov 13:31, point 1: the divider lines more prominent (at least 4 px, clearly darker than the popup), still without moving any palette
    tap(q, 'palette'); time.sleep(0.3); cols = pal_dom(q)
    lines = q.evaluate("()=>[...document.querySelectorAll('.paldiv')].map(d=>{const r=d.getBoundingClientRect();return [r.left,r.top,r.right,r.bottom]})")
    look = q.evaluate("()=>[...document.querySelectorAll('.paldiv')].map(d=>getComputedStyle(d).backgroundColor.match(/\\d+/g).map(Number))")
    thin = [round(min(l[2] - l[0], l[3] - l[1]), 1) for l in lines]; lum = lambda c: 0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2]
    bold = all(t >= 4 for t in thin) and all(lum([244, 236, 220]) - lum(c) > 70 for c in look)
    tops = [[round(p['box'][1]) for p in col] for col in cols]; level = all(abs(tops[k][r] - tops[0][r]) <= 1 for k in range(1, len(tops)) for r in range(min(map(len, tops))))
    report(bold and level, 'palettes: dividers bold (4 px or more, dark), rows level', 'thickness %s, colours %s, rows level %s' % (thin, look, level))
    c1r, c2l = max(p['box'][2] for p in cols[0]), min(p['box'][0] for p in cols[1])
    vert = [l for l in lines if l[3] - l[1] > 5 * (l[2] - l[0]) and c1r <= l[0] and l[2] <= c2l]
    r5, r6 = cols[1][4]['box'], cols[1][5]['box']
    horiz = [l for l in lines if l[2] - l[0] > 5 * (l[3] - l[1]) and r5[3] <= l[1] and l[3] <= r6[1] and l[0] < r5[2] and l[2] > r5[0]]
    report(len(vert) == 1 and len(horiz) == 1, 'palettes: divider after column 1, divider after the 5 rainbows', 'vertical %d, horizontal %d' % (len(vert), len(horiz)))

GROUPS = ['progression', 'two', 'three', 'many']  # the extras' groups, in the order shown (owner 24 Nov 08:50: by hue the way he sees it: one smooth progression, two hues, three, many)
def pal_groups():  # each extra palette's group, by its first colour, from lib/palettes/palettes.txt (shown to him as stripes, 24 Nov)
    out = {}
    for l in (pathlib.Path(__file__).parent.parent / 'lib' / 'palettes' / 'palettes.txt').read_text().splitlines():
        f = [t.strip() for t in l[2:].split('|')] if l[:1] in '234' else []
        if len(f) == 3: out[f[1].split()[0]] = f[2]
    return out

def f_pal_order(q):  # owner 23 Nov 22:37, 24 Nov 08:50 (replacing hues by slices of the colour wheel): the extras (after the rainbows, down column 2, then 3, then 4): one smooth progression, two hues, three, many; Basic is one of them;
    tap(q, 'palette'); time.sleep(0.3); cols = pal_dom(q)  # every row level across the columns
    ex = cols[1][5:] + cols[2] + cols[3]; hexes = ['%02X%02X%02X' % tuple(p['cols'][0]) for p in ex]; g = pal_groups(); h = [GROUPS.index(g[x]) if g.get(x) in GROUPS else -1 for x in hexes]
    back = [(i + 1, h[i], h[i + 1]) for i in range(len(h) - 1) if h[i + 1] < h[i]]
    tops = [[round(p['box'][1]) for p in col] for col in cols]; level = all(abs(tops[k][r] - tops[0][r]) <= 1 for k in range(1, len(tops)) for r in range(min(map(len, tops))))
    shown = {'%02X%02X%02X' % tuple(k) for p in ex for k in p['cols']}  # owner 24 Nov 13:31, point 3: Sienna to Sky (~ Red and Blue) and Lemon and Magenta dropped; suggested in their places ColorBrewer PuOr and Matplotlib cool
    # owner 24 Nov 14:00: Brown and Sage, Cyan and Magenta, Violet and Lime, Terracotta, Sand and Sage, Mediterranean Berry, Retro Primary Mix give way to six Coolors scene palettes he chose
    # owner 24 Nov 14:11: Pink and Green, Steel Blue and Red, Electric Blue and Yellow, Citrus to Deep Ocean and Watermelon Sorbet give way to five more Coolors scene palettes he chose
    # owner 24 Nov 14:28: the rainbow-like Red, Yellow and Green, Summer lake, Ocean to Sunset Spectrum and Meadow gave way to Lospec's Wheat Field, Mushfairy, LTRO-1 and Breathless Calm; 14:32: Summer lake and Ocean to Sunset Spectrum back in place of Mushfairy and LTRO-1
    swapped = not {'76451D', 'F8CFAF', '901447', 'FFFFAD', '582F0E', '00FFFF', '421869', 'A85633', '867ECF', '669900', '8E0152', 'A3151A', '072AC8', 'CC4400', 'CD0D58', 'A50026', '54478C', 'B296FF', 'F63F4C'} & shown \
        and {'7F3B08', '2D004B', 'FFF04C', 'F2636A', '71093B', 'B0EBEB', 'FABC2A', 'EDBFCB', 'D90429', 'BF271E', '233D4D', 'DFCD6D', 'EE8695', '3958A1', '0450B4'} <= shown
    ok = len(ex) == 31 and swapped and not back and -1 not in h and sorted(set(h)) == [0, 1, 2, 3] and 'F7F7F2' in hexes and 'EB5E28' not in hexes and level
    report(ok, 'palettes: extras progression, two, three, many hues; Basic among them, rows level', 'swapped %s, extras %d, a busier group before a simpler one (place, group, next) %s, Basic %s, coral gone %s, rows level %s'
           % (swapped, len(ex), back[:3], 'F7F7F2' in hexes, 'EB5E28' not in hexes, level))

def f_pal_picture_only(q):  # owner 23 Nov: a guide picture gives only its own palette, no closest saved palette
    pt = q.evaluate("()=>__cb.btn('guide')")
    with q.expect_file_chooser(timeout=8000) as fc: q.mouse.move(*pt); q.mouse.down(); q.mouse.up()
    fc.value.set_files('owner-shots/2026-11-21-guide-yellow-building.jpg'); time.sleep(2)
    tap(q, 'palette'); time.sleep(0.3); n = q.evaluate("()=>document.querySelectorAll('.palpicg .pal').length")
    report(n == 1, 'palettes: one palette from the guide picture', 'picture palettes %d' % n)

def f_pal_stripes(q):  # owner 23 Nov: each palette one long bar of stripes, palettes closer together and bigger, the popup bigger
    tap(q, 'palette'); time.sleep(0.3); cols = pal_dom(q)
    gaps = q.evaluate("()=>{let m=0;for(const p of document.querySelectorAll('.palcols .pal')){const u=[...p.querySelectorAll('u')].map(e=>e.getBoundingClientRect());for(let i=1;i<u.length;i++)m=Math.max(m,u[i].left-u[i-1].right)}return m}")
    b = cols[1][0]['box']; w, h = b[2] - b[0], b[3] - b[1]; between = cols[1][2]['box'][1] - cols[1][1]['box'][3]
    box = q.evaluate("()=>{const r=document.querySelector('.popbox').getBoundingClientRect();return [r.width/innerWidth,r.height/innerHeight]}")
    report(gaps < 0.5 and w > 3 * h and between < 0.3 * h and box[0] > 0.9 and box[1] > 0.82, 'palettes: stripes on one bar, close together, popup bigger',
           'gap between stripes %.1f, bar %dx%d, space between bars %d, popup %.0f%% x %.0f%%' % (gaps, w, h, between, box[0] * 100, box[1] * 100))

def f_canvas_bigger(q):  # owner 23 Nov: a bigger paper: smaller buckets and gaps; nothing covers the paper
    p = q.evaluate("()=>{const r=document.getElementById('paper').getBoundingClientRect();return [r.left,r.top,r.right,r.bottom]}")
    over = q.evaluate("([l,t,r,b])=>[...document.querySelectorAll('.bar .btn')].filter(e=>!e.classList.contains('hide')).filter(e=>{const k=e.getBoundingClientRect();return k.left<r&&k.right>l&&k.top<b&&k.bottom>t}).length", p)
    report(p[2] - p[0] >= 1111 and over == 0, 'screen: the paper at least 2.5% wider than before (1084 on 1280x800), nothing over it', 'paper %dx%d, buttons over it %d' % (p[2] - p[0], p[3] - p[1], over))

def f_columns(q):  # owner 4 Dec: "you have more space for the palette icons, and also reorder better the other icons": buckets as big as their column's height allows; the right-hand buttons in groups, set apart by a bigger gap
    pots = q.evaluate("()=>[...document.querySelectorAll('#bottom .btn')].map(e=>{const r=e.getBoundingClientRect();return [r.top,r.bottom]})")
    used = (pots[-1][1] - pots[0][0]) / q.evaluate("()=>innerHeight") if pots else 0
    col = q.evaluate("()=>[...document.querySelectorAll('#right .btn')].filter(e=>e.offsetParent).map(e=>{const r=e.getBoundingClientRect();return [e.dataset.id,r.top,r.bottom]})")
    gaps = [round(b[1] - a[2]) for a, b in zip(col, col[1:])]; small = min(gaps) if gaps else 0
    groups = [[col[0][0]]]
    for (a, g) in zip(col[1:], gaps): groups[-1].append(a[0]) if g <= small + 1 else groups.append([a[0]])
    # owner 5 Dec: the left buttons in groups (exit, settings) (brush, size, undo) (pick drawing page, gallery) (new, delete), with bigger margins between them
    big = min([g for g in gaps if g > small + 1] or [0])
    report(used > 0.9 and groups == [['exit', 'speed'], ['tools', 'size', 'undo'], ['pages', 'gallery'], ['new', 'delete']] and big >= 3 * small,
           'columns: buckets fill their column; the buttons in groups', 'buckets use %d%% of the height; groups %s, gaps %s' % (used * 100, groups, gaps))

def f_buttons_apart(q):  # owner 3 Dec: the settings button sat in the wrong place, over the column's top button: no button covers another
    over = q.evaluate("()=>{const k=[...document.querySelectorAll('.bar .btn')].filter(e=>e.offsetParent).map(e=>[e.dataset.id,e.getBoundingClientRect()]),o=[];for(const [a,r] of k)for(const [b,t] of k)if(a<b&&r.left<t.right&&t.left<r.right&&r.top<t.bottom&&t.top<r.bottom)o.push(a+'/'+b);return o}")
    report(not over, 'no button covers another', 'overlapping buttons %s' % over)

def pots_shown(q): return q.evaluate("()=>[...document.querySelectorAll('#bottom .pot')].filter(e=>!e.classList.contains('hide')).map(e=>e.dataset.id)")
def f_pots_bw(q):  # owner 23 Nov: white and black buckets always in the bottom bar, unless the palette has them (then 10 buckets, else up to 12)
    basic = len(pots_shown(q))
    tap(q, 'palette'); time.sleep(0.3); p = q.evaluate("()=>{const e=document.querySelectorAll('.palcols .palcol')[1].querySelector('.pal').getBoundingClientRect();return [e.left+e.width/2,e.top+e.height/2]}")
    q.mouse.click(*p); time.sleep(0.3); ids = pots_shown(q)
    tap(q, ids[1]); last = q.evaluate("()=>__cb.color()"); tap(q, ids[0]); before = q.evaluate("()=>__cb.color()")  # owner 23 Nov 10:27: they are the first two
    report(basic == 10 and len(ids) == 12 and lum(last) < 25 and lum(before) > 235, 'buckets: white and black added to a palette without them',
           'Basic %d buckets, a rainbow %d, the first two %s %s' % (basic, len(ids), before, last))

def contrast(a, b):  # WCAG contrast ratio of two colours (r, g, b 0-255)
    def L(c): c = [v / 255 for v in c]; c = [v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4 for v in c]; return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
    x, y = sorted([L(a), L(b)]); return (y + 0.05) / (x + 0.05)

def f_pot_selected(q):  # owner 23 Nov 10:27 (point 28, replacing "raised"): the chosen bucket is not raised; buckets a bit bigger; the chosen one ringed in a colour that stands out on the brown
    tap(q, 'color-3'); time.sleep(0.2)
    r = q.evaluate("()=>[...document.querySelectorAll('#bottom .pot')].map(e=>{const k=e.getBoundingClientRect(),s=getComputedStyle(e);return [e.classList.contains('on'),k.left+k.width/2,k.height,s.outlineColor.match(/\\d+/g).map(Number),parseFloat(s.outlineWidth),s.outlineStyle]})")
    bar = q.evaluate("()=>getComputedStyle(document.body).backgroundColor.match(/\\d+/g).map(Number)"); b = q.evaluate("()=>parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--b'))")
    on = [x for x in r if x[0]][0]; others = [x for x in r if not x[0]]
    flat = all(abs(x[1] - on[1]) <= 1 for x in others); c = contrast(on[3], bar)  # centres in one line: not pushed out of the column (owner 3 Dec: the palette a column)
    report(flat and on[5] == 'solid' and on[4] >= 4 and c >= 4.5, 'buckets: chosen one level with the rest, ringed to stand out on the brown',  # owner 3 Dec 18:51: the buckets get as small as the palette column needs (rule changed: no longer about a tool button big)
           'level %s, bucket %d px (tool button %d), ring %s %.0fpx, contrast with the brown %.1f' % (flat, on[2], b, on[3], on[4], c))

def f_pot_on_top(q):  # owner 23 Nov 20:18: the chosen bucket a tiny bit bigger than the others, and its ring overlaps them, never hidden under them
    tap(q, 'color-3'); time.sleep(0.3)
    r = q.evaluate("()=>[...document.querySelectorAll('#bottom .pot')].map(e=>{const k=e.getBoundingClientRect();return [e.classList.contains('on'),k.left,k.right,k.top,k.bottom]})")
    on = [x for x in r if x[0]][0]; other = [x for x in r if not x[0]][0]
    from PIL import Image; import io
    im = Image.open(io.BytesIO(q.screenshot())).convert('RGB'); mx = int((on[1] + on[2]) / 2)
    ring = [im.getpixel((mx, int(on[4]) + dy)) for dy in range(1, 12)]  # just below the chosen bucket, towards its neighbour in the column (owner 3 Dec)
    shows = sum(1 for c in ring if min(c) > 225)
    bigger = (on[4] - on[3]) / (other[4] - other[3])
    report(1.04 <= bigger <= 1.15 and shows >= 3, 'buckets: chosen one a little bigger, its ring on top of the neighbours', 'size %.2f of the others, ring pixels showing %d' % (bigger, shows))
FLOWS['pot_on_top'] = f_pot_on_top

def f_pots_bw_first(q):  # owner 23 Nov 10:27, point 29: white and black are always the first two buckets, even when the palette has them in another place
    out = []
    for name in ('Basic', 'Standard rainbow', 'Scandi Brick and Slate', 'Teal, Sand and Ember'):
        i = q.evaluate("(n)=>__cb.palIndex(n)", name); tap(q, 'palette'); time.sleep(0.3); tap(q, 'pal-%d' % i); time.sleep(0.1)
        cols = q.evaluate("()=>[...document.querySelectorAll('#bottom .pot')].filter(e=>!e.classList.contains('hide')).map(e=>e.dataset.id)")
        tap(q, cols[0]); w = q.evaluate("()=>__cb.color()"); tap(q, cols[1]); k = q.evaluate("()=>__cb.color()")
        rest = []
        for c in cols[2:]: tap(q, c); rest.append(q.evaluate("()=>__cb.color()"))
        near = [c for c in rest if min(c) > 225 or max(c) < 30]
        out.append((name, lum(w) > 235 and lum(k) < 25 and not near))
    report(all(o for _, o in out), 'buckets: white then black first, never again further on', '%s' % out)
FLOWS.update({'pots_bw_first': f_pots_bw_first})

def f_gallery_guide_hidden(q):  # owner 23 Nov: opening a kept picture that has a guide picture keeps the guide, hidden (the eye shows it)
    load_guide(q)
    plain(q); drag(q, [(50, 100), (300, 100)]); tap(q, 'new'); time.sleep(0.5)
    tap(q, 'gallery'); time.sleep(0.4)
    cards = q.evaluate("()=>[...document.querySelectorAll('#gal .card')].map(c=>{const r=c.getBoundingClientRect();return [r.left+r.width/2,r.top+r.height/2,c.classList.contains('cur')]})")
    old = [c for c in cards if not c[2]]; q.mouse.click(old[0][0], old[0][1]); time.sleep(0.8)
    hidden = guide_seen(q, GRID)[0] == 0
    tap(q, 'guide'); time.sleep(0.2); tap(q, 'guide-show'); time.sleep(0.5)
    shows = full_strength(*guide_seen(q, GRID))
    report(hidden and shows, 'gallery: a kept picture opens with its guide picture hidden, the eye shows it', 'hidden on open %s, shown after the eye %s' % (hidden, shows))
def shifted_hue(k):  # a colour's place on the spectrum, red to violet (crimson and pinkish reds from 330 degrees count as red, before 0); None for greys, near whites and near blacks
    if max(k) - min(k) <= 25 or max(k) <= 45: return None
    h = colorsys.rgb_to_hsv(*[v / 255 for v in k])[0] * 360
    return h - 360 if h >= 330 else h

def f_pal_spectrum(q):  # owner 24 Nov 13:31, point 4: a palette that runs along the spectrum runs reddish first, then yellow, green, blue, violet (a later colour never more than 40 degrees back)
    tap(q, 'palette'); time.sleep(0.3); cols = pal_dom(q)  # owner 24 Nov 14:00: no colours shuffled; a palette that runs along the spectrum neither way keeps its own order
    bad = []
    def along(cs):
        hs = [h for h in map(shifted_hue, cs) if h is not None]
        return not any(hs[j] < hs[i] - 40 for i in range(len(hs)) for j in range(i + 1, len(hs)))
    for p in cols[1][5:] + cols[2] + cols[3]:
        if along(p['cols'][::-1]) and not along(p['cols']): bad.append('%02X%02X%02X' % tuple(p['cols'][0]))
    report(not bad, 'palettes: colours inside each palette in spectrum order', 'out of order (first colour) %s' % bad)

FLOWS.update({'pal_spectrum': f_pal_spectrum, 'pal_dividers': f_pal_dividers, 'pal_order': f_pal_order, 'pal_picture_only': f_pal_picture_only, 'pal_stripes': f_pal_stripes, 'canvas_bigger': f_canvas_bigger, 'buttons_apart': f_buttons_apart, 'columns': f_columns,
              'pots_bw': f_pots_bw, 'pot_selected': f_pot_selected, 'gallery_guide_hidden': f_gallery_guide_hidden})

def drag_screen(q, s, step=9):  # screen points, at a finger's speed (step screen pixels per 16 ms)
    q.mouse.move(*s[0]); q.mouse.down()
    for (x0, y0), (x1, y1) in zip(s, s[1:]):
        n = max(1, int(max(abs(x1 - x0), abs(y1 - y0)) / step))
        for i in range(1, n + 1): q.mouse.move(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n); time.sleep(0.016)
    q.mouse.up(); time.sleep(0.1)

def f_start_outside(q):  # owner 23 Nov: a stroke can start beside the paper and come in, painting from the edge on
    plain(q); tap(q, 'color-6')
    top = q.evaluate("()=>document.getElementById('paper').getBoundingClientRect().top"); x, _ = scr(q, 200, 0); _, y1 = scr(q, 200, 150)
    drag_screen(q, [(x, top - 5), (x, y1)])
    ys = [2, 20, 60, 120]; got = [round(lum(shown(q, 200, y))) for y in ys]
    report(all(v < 120 for v in got), 'stroke started above the paper paints from its edge in', 'brightness down the line at %s: %s' % (ys, got))


FLOWS.update({'start_outside': f_start_outside})


def flick(q, x0, x1, y, v0=550, v1=4000):  # a quick flick: starts at his usual speed (paper pixels a second), speeds up evenly, and leaves the screen still moving fast.
    L = x1 - x0; a = (v1 * v1 - v0 * v0) / (2 * L); T = (v1 - v0) / a     # Moves 16 ms apart, as his screen sends them, each stamped with its own time: the page
    cdp = q.context.new_cdp_session(q); t0 = time.time()                   # reads the speed from those times, so a slow test browser draws the same stroke he would.
    def ev(typ, t, extra={}):
        x, yy = scr(q, x0 + v0 * t + a * t * t / 2, y)
        cdp.send('Input.dispatchMouseEvent', dict({'type': typ, 'x': x, 'y': yy, 'button': 'left', 'buttons': 1, 'timestamp': t0 + t}, **extra))
    ev('mousePressed', 0, {'clickCount': 1}); t = 0.016
    while t < T: ev('mouseMoved', t); t += 0.016
    ev('mouseReleased', t - 0.016, {'clickCount': 1}); cdp.detach(); time.sleep(0.1)


def jerk(q, x0, x1, y, v):  # a jerk: from rest straight to speed v (paper pixels a second), moves 16 ms apart with their own times, let go while moving
    cdp = q.context.new_cdp_session(q); t0 = time.time()
    def ev(typ, t, x, extra={}):
        X, Y = scr(q, x, y); cdp.send('Input.dispatchMouseEvent', dict({'type': typ, 'x': X, 'y': Y, 'button': 'left', 'buttons': 1, 'timestamp': t0 + t}, **extra))
    ev('mousePressed', 0, x0, {'clickCount': 1}); t = 0.016
    while x0 + v * t < x1: ev('mouseMoved', t, x0 + v * t); t += 0.016
    ev('mouseReleased', t - 0.016, x0 + v * (t - 0.016), {'clickCount': 1}); cdp.detach(); time.sleep(0.15)


# SECTION: KRITA BRUSHES -- the tuning page of experiments/ (owner 26 Nov): Krita's presets on one shared brush core, Krita's picture beside
KB = pathlib.Path(__file__).resolve().parent.parent / 'experiments' / 'brushes.html'
KB_PRESETS = KB.parent / 'krita' / 'presets'

def kb_page(b):
    q = b.new_context(viewport={'width': 1280, 'height': 800}, has_touch=True).new_page()
    q.goto(KB.as_uri()); q.wait_for_function("()=>window.__kb&&__kb.ready"); kb_tap(q, 'mode-krita'); return q  # the Krita brushes (the page opens on the game's)

def kb_tap(q, eid): p = q.evaluate("(id)=>__kb.btn(id)", eid); q.mouse.click(*p)  # the click returns once the page has taken it
def kb_drag(q, a, c):  # a straight stroke on the test paper from paper point a to c, a move every 10 px
    n = max(1, int(math.dist(a, c) / 10)); kb_stroke(q, [(a[0] + (c[0] - a[0]) * i / n, a[1] + (c[1] - a[1]) * i / n) for i in range(n + 1)])
def kb_slide(q, sid, frac):  # drags a setting's slider knob to frac of the way along it; returns the number it then shows
    x, y, w, h = q.evaluate("(id)=>__kb.box(id)", 's-' + sid); lo, hi, v = q.evaluate("(id)=>{const r=document.getElementById(id);return [+r.min,+r.max,+r.value]}", 's-' + sid)
    at = lambda f: x + 8 + (w - 16) * f
    q.mouse.move(at((v - lo) / (hi - lo)), y + h / 2); q.mouse.down(); q.mouse.move(at(frac), y + h / 2, steps=5); q.mouse.up(); time.sleep(0.05)
    return float(q.evaluate("(id)=>document.getElementById(id).value", 's-' + sid))
def kb_strength(name): return float(dict(l.split(' = ') for l in (KB.parent / 'krita' / 'picture-strength.txt').read_text().splitlines() if ' = ' in l and not l.startswith('#'))[name])
def kb_line(q, x0, y0, dx, dy, n): return q.evaluate("([x,y,dx,dy,n])=>{const o=[];for(let i=0;i<n;i++)o.push(__kb.alpha(x+dx*i,y+dy*i));return o}", [x0, y0, dx, dy, n])
def kb_cut(q, x, y, half=60, vertical=True):  # the paper's alpha across a stroke, one value per pixel, centred on (x, y)
    return kb_line(q, x, y - half, 0, 1, 2 * half + 1) if vertical else kb_line(q, x - half, y, 1, 0, 2 * half + 1)
def kb_width(cut, level=0.5): return sum(1 for a in cut if a < level)  # pixels erased past half
def kb_soft(cut): return sum(1 for a in cut if 0.1 < a < 0.9)  # pixels of the soft rim
def kb_file(name): return dict(l.split(' = ', 1) for l in (KB_PRESETS / (name + '.txt')).read_text().splitlines() if ' = ' in l)
def kb_tip(f): return dict(re.findall(r'(\w+)="([^"]*)"', f['brush_definition']))
def kb_curve(f, opt): return [[float(v) for v in p.split(',')] for p in re.findall(r'<curve>([^<]*)</curve>', f[opt + 'Sensor'])[0].strip(';').split(';')]

ERASERS = {'Eraser_Circle': 'a)_Eraser_Circle', 'Eraser_Small': 'a)_Eraser_Small', 'Eraser_Soft': 'a)_Eraser_Soft'}

def f_kb_eraser_presets(q):  # owner 26 Nov: each brush starts from its preset's own numbers, beside Krita's picture (the sliders came off, owner 26 Nov)
    kb_tap(q, 'f-Eraser')  # the Krita list opens on the chosen brush's family
    for pid, fn in ERASERS.items():
        kb_tap(q, 'p-' + pid); f, t = kb_file(fn), kb_tip(kb_file(fn))
        want = {'diameter': t['diameter'], 'ratio': t['ratio'], 'hfade': t['hfade'], 'vfade': t['vfade'], 'spacing': t['spacing'],
                'autoSpacingCoeff': t['autoSpacingCoeff'], 'opacity': f['OpacityValue'], 'flow': f['FlowValue']}
        bad = {k: (v, q.evaluate("(k)=>__kb.value(k)", k)) for k, v in want.items() if abs(float(v) - q.evaluate("(k)=>__kb.value(k)", k)) > 1e-3}
        size = q.evaluate("()=>__kb.curve('size')")
        if [[round(x, 4), round(y, 4)] for x, y in size] != [[round(x, 4), round(y, 4)] for x, y in kb_curve(f, 'Size')]: bad['size curve'] = size
        ref = q.evaluate("()=>{const r=document.getElementById('ref').getBoundingClientRect();return [r.width,r.height,__kb.refShown()]}")
        report(not bad and ref[0] > 800 and ref[1] > 100 and ref[2] == pid, 'kb_eraser_presets ' + pid, 'differs %s, picture %s' % (bad, ref))
FLOWS['kb_eraser_presets'] = f_kb_eraser_presets

def f_kb_eraser_strokes(q):  # owner 26 Nov: Krita's erasers: Circle erases its own width, Soft has a soft rim, Small is a flat rectangle (no turning)
    kb_tap(q, 'f-Eraser')  # the Krita list opens on the chosen brush's family
    kb_tap(q, 'fill')  # paint to erase: the grey paper (the white paper is an empty layer since 27 Nov, nothing on it to erase)
    kb_tap(q, 'p-Eraser_Circle'); kb_drag(q, (100, 80), (400, 80)); d = q.evaluate("()=>__kb.value('diameter')")
    circle = kb_cut(q, 250, 80); far = kb_line(q, 100, 80 + 2 * d, 3, 0, 100)
    report(min(circle) < 0.05 and min(far) > 0.99 and 0.5 * d < kb_width(circle) < 1.05 * d, 'kb_eraser_strokes circle', 'centre %.2f, width %d of %g, far %.2f' % (min(circle), kb_width(circle), d, min(far)))
    kb_tap(q, 'p-Eraser_Soft'); kb_drag(q, (100, 220), (400, 220)); soft = kb_cut(q, 250, 220)
    report(min(soft) < 0.05 and kb_soft(soft) > 2 * kb_soft(circle), 'kb_eraser_strokes soft rim', 'rim %d px vs circle %d px' % (kb_soft(soft), kb_soft(circle)))
    kb_tap(q, 'p-Eraser_Small'); kb_slide(q, 'strength', 1); kb_drag(q, (500, 60), (800, 60)); kb_drag(q, (650, 120), (650, 280))  # at full strength, the preset's own size
    d, r = q.evaluate("()=>__kb.value('diameter')"), q.evaluate("()=>__kb.value('ratio')")
    across, along = kb_width(kb_cut(q, 650, 60, 40)), kb_width(kb_cut(q, 650, 200, 40, vertical=False))
    report(abs(across - d * r) <= 3 and abs(along - d) <= 3, 'kb_eraser_strokes small rectangle', 'across a sideways stroke %d (%g), across a downward one %d (%g)' % (across, d * r, along, d))
FLOWS['kb_eraser_strokes'] = f_kb_eraser_strokes

def kb_presets(q): return q.evaluate("()=>FAMILIES.map(f=>['f-'+f.name.replace(/\\W+/g,'_'), f.presets.map(p=>'p-'+p.id)])")
def kb_cdp(q):  # one session to the page's input for the whole run
    if not hasattr(q, 'kb_cdp'): q.kb_cdp = q.context.new_cdp_session(q)
    return q.kb_cdp
def kb_stroke(q, pts, dt=0.008, at=None, shown=True):  # a stroke with the times his screen gives each move (dt seconds apart, a pair given as (x, y, dt) keeps its own gap); returns the slowest move in ms; at(k) is called before each move k
    cdp = kb_cdp(q); ox, oy = q.evaluate("()=>__kb.screenOf(0,0)"); t, worst = time.time(), 0
    for k, pt in enumerate(pts):
        if at: at(k)
        t += pt[2] if len(pt) > 2 else dt; a = time.time()
        cdp.send('Input.dispatchMouseEvent', {'type': 'mousePressed' if k == 0 else 'mouseMoved', 'x': ox + pt[0], 'y': oy + pt[1], 'button': 'left', 'buttons': 1, 'clickCount': 1, 'timestamp': t})
        worst = max(worst, time.time() - a)
    cdp.send('Input.dispatchMouseEvent', {'type': 'mouseReleased', 'x': ox + pts[-1][0], 'y': oy + pts[-1][1], 'button': 'left', 'buttons': 0, 'clickCount': 1, 'timestamp': t + dt})
    if shown: q.evaluate("()=>new Promise(r=>requestAnimationFrame(()=>r()))")  # the next frame shows it
    return worst * 1000
def kb_heap(q):  # the page's memory in MB (objects and the pixel arrays they hold), after the browser has thrown away what nothing holds
    cdp = q.context.new_cdp_session(q); cdp.send('HeapProfiler.collectGarbage'); h = cdp.send('Runtime.getHeapUsage'); cdp.detach()
    return (h['usedSize'] + h['backingStorageSize']) / 1e6

def f_kb_flick(q):  # owner 26 Nov: "the page crashes the browser tab": a quick flick 700 px across at 4000 px a second (64 px a frame) is filled in by the shared stroke code, one brush is enough
    kb_tap(q, 'f-Basic'); kb_tap(q, 'p-Basic-1'); kb_tap(q, 'clear')
    worst = kb_stroke(q, [(120 + 64 * k, 60, 0.016) for k in range(12)]); gap = max(sum(1 for a in kb_line(q, x, 50, 0, 1, 21) if a > 0) == 0 for x in range(130, 800, 10))
    report(worst < 1000 and not gap, 'kb_flick a quick flick paints all the way across, no move over 1 s', 'slowest move %d ms, gap %s' % (worst, gap))
FLOWS['kb_flick'] = f_kb_flick

def kb_family(fam, part, size):  # every brush of one family, each with its own preset numbers, so each brush is tried; up to 7 brushes a test, the tests run at once
    def f(q):  # owner 26 Nov: "markers make lines I didn't draw; pencils make the tab crash and make lines I didn't draw; wet brush makes my tab freeze"; owner 27 Nov: "at least the wet paint is slow, laggy"
        rnd = random.Random(1); path = [(200 + k * 1.2 + rnd.uniform(-1.5, 1.5), 150 + 30 * math.sin(k / 40) + rnd.uniform(-1.5, 1.5)) for k in range(40)]  # his touchscreen: moves half a ms apart, a little shaky
        moves = [(100 + k * 2.4, 200 + 30 * math.sin(k / 8)) for k in range(28)]  # a finger at 0.6 px a ms: four moves a 16 ms frame; the first frame starts the stroke and is not counted
        FAR = "()=>{let m=0;for(let y=0;y<300;y+=2)for(let x=0;x<880;x+=2){const c=__kb.color(x,y);if(Math.min(...c)<240)m=Math.max(m,__dist[(y>>1)*440+(x>>1)])}return m}"  # the farthest paint from the line
        q.evaluate("""(P)=>{window.__dist=new Float32Array(440*150);for(let j=0;j<150;j++)for(let i=0;i<440;i++){let d=1e9;for(const p of P)d=Math.min(d,Math.hypot(2*i-p[0],2*j-p[1]));__dist[j*440+i]=d}}""", path)
        cdp = q.context.new_cdp_session(q); cdp.send('Performance.enable'); script = lambda: {m['name']: m['value'] for m in cdp.send('Performance.getMetrics')['metrics']}['ThreadTime']  # the page's own processor time, the same when other tests share the processors
        off, slow, busy = {}, {}, {}; kb_tap(q, 'f-' + fam); heap = kb_heap(q)
        for pid in dict(kb_presets(q))['f-' + fam][size * part:size * part + size]:
            kb_tap(q, pid); kb_tap(q, 'fill'); t = []; worst = kb_stroke(q, moves, 0.004, lambda k: k % 4 or not k or t.append(script())); t.append(script())  # at the brush's own strength
            ms = sorted(b - a for a, b in zip(t, t[1:]))[len(t) // 2 - 1] * 1000  # the middle frame of six: a pause the browser takes for itself is not the brush
            if ms > 8: busy[pid[2:]] = round(ms, 1)
            kb_slide(q, 'strength', 1); kb_tap(q, 'clear')  # full strength, so the wet brushes lay paint on the white paper
            for x, y in path[::4]: kb_stroke(q, [(x, y), (x + 6, y)], shown=False)  # short dabs on the line: how far the brush itself reaches from where it touches (size, shape, scatter)
            q.evaluate("()=>new Promise(r=>requestAnimationFrame(()=>r()))"); tapped = q.evaluate(FAR); kb_tap(q, 'clear'); worst = max(worst, kb_stroke(q, path, 0.0005)); drawn = q.evaluate(FAR)  # then the line as his screen sends it
            if drawn > tapped * 1.15 + 4 and not q.evaluate("()=>__kb.value('randomReach')"): off[pid[2:]] = (round(tapped), round(drawn))  # scatter, random tips reach a random distance
            if worst > 1000: slow[pid[2:]] = round(worst)
        cdp.detach(); grew = kb_heap(q) - heap
        report(not off, 'kb_%s_%d every brush paints only where the finger went (brushes with random dabs reach a random distance)' % (fam, part + 1), 'farthest paint from the line, short dabs vs the line (px): %s' % (off or 'none'))
        report(not slow and not busy, 'kb_%s_%d every brush paints a frame of moves in under 8 ms, no move over 1 s' % (fam, part + 1), 'ms a frame: %s, slowest moves (ms): %s' % (busy or 'none over 8', slow or 'none'))
        report(grew < 100, 'kb_%s_%d memory does not grow brush after brush' % (fam, part + 1), 'grew %d MB' % grew)
    return f
KB_FAMILIES = {'Eraser': 3, 'Basic': 8, 'Pencils': 6, 'Ink': 6, 'Markers': 3, 'Dry_Painting': 7, 'Dry_Textured': 4, 'Chalk_Pastel_Charcoal': 6, 'Wet_painting': 8, 'Watercolors': 4, 'Thick_paint': 6, 'Stamps': 13}  # brushes in each (kb_all_krita checks every preset is shown)
for fam, n in KB_FAMILIES.items():
    parts = (n + 6) // 7
    for part in range(parts): FLOWS['kb_%s_%d' % (fam, part + 1)] = kb_family(fam, part, -(-n // parts))

def f_kb_settings(q):  # owner 26 Nov: "bring back the everyday settings (size, softness, opacity, flow)" and "a setting that puts each brush in the state its picture shows"
    kb_tap(q, 'f-Eraser'); kb_tap(q, 'p-Eraser_Circle'); f = kb_file('a)_Eraser_Circle'); d0 = float(kb_tip(f)['diameter'])
    opened = q.evaluate("()=>[__kb.value('strength'), __kb.value('diameter'), __kb.value('opacity'), __kb.value('flow')]")
    report(abs(opened[0] - kb_strength('a)_Eraser_Circle')) < 1e-6 and abs(opened[1] - d0) < 1e-6, 'kb_settings a brush opens at its own numbers and its picture\'s strength', 'strength, size, opacity, flow: %s' % opened)
    size = kb_slide(q, 'size', 0.1); kb_tap(q, 'fill'); kb_drag(q, (100, 80), (400, 80)); w = kb_width(kb_cut(q, 250, 80))
    report(abs(q.evaluate("()=>__kb.value('diameter')") - size) < 1e-6 and size < d0 and 0.5 * size < w < 1.05 * size + 2, 'kb_settings size changes how wide the brush paints', 'size %g, erased %d px' % (size, w))
    soft = kb_slide(q, 'softness', 0.9); op = kb_slide(q, 'opacity', 0.3); fl = kb_slide(q, 'flow', 0.3); st = kb_slide(q, 'strength', 0.3)
    got = q.evaluate("()=>[__kb.value('hfade'), __kb.value('opacity'), __kb.value('flow'), __kb.value('strength')]")
    report(abs(got[0] - (1 - soft / 100)) < 1e-6 and abs(got[1] - op / 100) < 1e-6 and abs(got[2] - fl / 100) < 1e-6 and abs(got[3] - st / 100) < 1e-6,
           'kb_settings softness, opacity, flow and strength change the brush', 'set %s, brush has fade, opacity, flow, strength %s' % ([soft, op, fl, st], got))
    kb_tap(q, 'like'); back = q.evaluate("()=>[__kb.value('strength'), __kb.value('diameter'), __kb.value('opacity'), __kb.value('flow'), __kb.value('hfade')]")
    report(back[:4] == opened and abs(back[4] - float(kb_tip(f)['hfade'])) < 1e-6, 'kb_settings "Like the picture" puts the brush back as its picture shows', 'now %s, opened %s' % (back, opened))
    kb_tap(q, 'f-Stamps'); kb_tap(q, 'p-Stamp_Grass')
    report(q.evaluate("()=>document.getElementById('s-softness').disabled") and abs(q.evaluate("()=>__kb.value('strength')") - kb_strength('z)_Stamp_Grass')) < 1e-6,
           'kb_settings a picture tip has no softness; each preset has its own strength', 'softness off: %s' % q.evaluate("()=>document.getElementById('s-softness').disabled"))
FLOWS['kb_settings'] = f_kb_settings

def f_kb_wet_mixing(q):  # owner 26 Nov: "wet painting brushes do not mix colours: they must mix with the paint under them": yellow pulled through blue makes green, as pigments do
    kb_tap(q, 'f-Wet_painting'); greens = {}                                  # (mixed as light, blue and yellow only make a grey green: its green is never 35 over its red and blue)
    for pid in dict(kb_presets(q))['f-Wet_painting'][:1]:  # the mixing is the shared wet code: one wet brush
        kb_tap(q, pid); kb_tap(q, 'clear'); kb_tap(q, 'c-1e88e5')
        for y in (120, 140, 160, 180): kb_stroke(q, [(100 + 12 * i, y) for i in range(50)])
        kb_tap(q, 'c-fdd835'); kb_stroke(q, [(300 + 30 * math.sin(i / 4), 40 + 8 * i) for i in range(30)])
        greens[pid[2:]] = q.evaluate("()=>{let n=0;for(let y=100;y<240;y++)for(let x=240;x<360;x++){const c=__kb.color(x,y);if(c[1]-Math.max(c[0],c[2])>50)n++}return n}")
    report(all(n >= 30 for n in greens.values()), 'kb_wet_mixing every wet brush mixes yellow into blue as green', 'green pixels where yellow crossed blue: %s' % greens)
FLOWS['kb_wet_mixing'] = f_kb_wet_mixing

def kb_setting(q, sid): return float(q.evaluate("(id)=>document.getElementById(id).value", 's-' + sid))
def kb_hold(q, eid, until, limit=3):  # holds a button down until until() is true (or the limit in seconds); returns whether it came
    x, y = q.evaluate("(id)=>__kb.btn(id)", eid); q.mouse.move(x, y); q.mouse.down(); t = time.time()
    while not until() and time.time() - t < limit: time.sleep(0.05)
    ok = until(); q.mouse.up(); time.sleep(0.05); return ok

def f_kb_game_brushes(q):  # owner 30 Nov: "in the same test ui we work on, a separate menu with the brushes you suggest I should have in my game, in the 2 versions
    # for each that we agreed, and with the color amount bucket feature, where it's clear to which krita brushes they correspond"; owner 27 Nov: "give me more space to draw"
    room = q.evaluate("()=>{const r=cv.getBoundingClientRect();return [r.width, r.height, innerWidth, innerHeight - r.bottom]}")
    report(room[0] >= room[2] - 300 and room[3] < 20, 'kb_game_brushes the paper fills the window beside the side column and down to its bottom', 'paper %dx%d in a %d wide window, %d px left below' % tuple(room))
    kb_tap(q, 'mode-game')
    wrong = []
    for k, (tool, brushes) in enumerate(q.evaluate("()=>GAME_BRUSHES")):
        kb_tap(q, 't-' + re.sub(r'\W+', '_', tool))
        for name, pid in brushes:
            seen = {}
            for row in ('strong', 'soft'):
                bid = 'g-' + re.sub(r'\W+', '_', '%s_%s_%s' % (tool, name, row)); text = q.evaluate("(id)=>document.getElementById(id).textContent", bid)
                if k == 0: kb_tap(q, bid); seen[row] = (q.evaluate("()=>__kb.refShown()"), kb_setting(q, 'opacity'), text)  # what a button does is shared code: the first tool's are tapped
                else: seen[row] = (pid, 100 if row == 'strong' else 0, text)
            if any(seen[r][0] != pid or pid.replace('_', ' ') not in seen[r][2] for r in seen) or not seen['soft'][1] < seen['strong'][1]: wrong.append((tool, name, seen))
    report(not wrong, 'kb_game_brushes every tool: a strong and a soft row of the same brushes, each naming its Krita brush; soft paints less', 'wrong: %s' % (wrong or 'none'))
    levels = {}  # a tap on a bucket fills it; holding it goes round a third, two thirds, full: the strength, or a wet brush's paint
    for tool, bid, sid in (('Pencil', 'g-Pencil_Hard_strong', 'strength'), ('Acrylic', 'g-Acrylic_Flat_wet_strong', 'load')):
        kb_tap(q, 't-' + tool); kb_tap(q, bid); kb_tap(q, 'c-1e88e5'); full = kb_setting(q, sid)
        third = kb_hold(q, 'c-1e88e5', lambda: round(kb_setting(q, sid)) == 33); two = kb_hold(q, 'c-1e88e5', lambda: round(kb_setting(q, sid)) == 67)
        levels[tool] = (full, third, two)
    report(all(v == (100, True, True) for v in levels.values()), 'kb_game_brushes buckets: a tap fills, holding goes a third, two thirds (strength; paint for wet)', 'full, third, two thirds: %s' % levels)
FLOWS['kb_game_brushes'] = f_kb_game_brushes

def f_kb_all_krita(q):  # owner 30 Nov: "provide complete list of krita brushes, in a clear ui": every preset read from Krita is a button with Krita's picture of it and its name
    files = sorted(f.stem for f in KB_PRESETS.glob('*.txt'))
    tiles = []
    for fam, _ in kb_presets(q):
        kb_tap(q, fam); tiles += q.evaluate("()=>[...document.querySelectorAll('#presets .tile')].map(b=>[b.id, b.querySelector('img').naturalWidth, b.textContent])")
    shown = sorted(f for f in files if any(t[0] == 'p-' + f[3:] and t[1] > 0 and f[3:].replace('_', ' ') in t[2] for t in tiles))
    report(shown == files and len(tiles) == len(files), 'kb_all_krita every Krita preset read is a button with its picture and name', 'missing: %s' % (sorted(set(files) - set(shown)) or 'none'))
FLOWS['kb_all_krita'] = f_kb_all_krita

def f_kb_marker_passes(q):  # owner 30 Nov: "in krita ... marker medium, marker plain ... darken where a stroke goes back over itself; in any case, all markers do that on paper, so make it happen"
    lum = lambda xs: sum(0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2] for c in xs) / len(xs)
    look = lambda y: q.evaluate("(y)=>[260,280,300,320,340].map(x=>__kb.color(x,y))", y)
    res, bad = {}, []
    kb_tap(q, 'f-Markers')
    for pid in q.evaluate("()=>FAMILIES.find(f=>f.name==='Markers').presets.map(p=>'p-'+p.id)")[:1]:  # going back over is the shared marker code: one marker
        for full in (False, True):
            kb_tap(q, pid); kb_tap(q, 'clear'); kb_tap(q, 'c-1e88e5')
            if full: kb_slide(q, 'strength', 1)
            kb_stroke(q, [(100 + 10 * k, 300) for k in range(51)])  # once along
            kb_stroke(q, [(100 + 10 * k, 120) for k in range(51)] + [(600 - 10 * k, 120) for k in range(1, 51)])  # along and back over itself
            once, twice = lum(look(300)), lum(look(120)); res[pid[2:] + (' full' if full else '')] = (round(once), round(twice))
            if not twice < once - 8: bad.append(pid[2:])
    report(not bad, 'kb_marker_passes every marker darkens where its stroke goes back over itself, also at full strength', 'once, back over (brightness): %s' % res)
FLOWS['kb_marker_passes'] = f_kb_marker_passes

def f_kb_wet_load(q):  # owner 27 Nov: "wet colour mixing should happen (blue and yellow make green, red and yellow make orange); don't mix a bit and then kill the colour by applying their own,
    # but mix, naturally": a wet brush keeps the colour it picked up, so after it leaves the blue (or red) it goes on laying green (or orange)
    hue = lambda c: colorsys.rgb_to_hsv(*[v / 255 for v in c])
    kb_tap(q, 'f-Wet_painting'); kept = {}
    for pid in dict(kb_presets(q))['f-Wet_painting'][:1]:  # carrying paint is the shared wet code: one wet brush
        got = []
        for band, want in (('c-1e88e5', (0.17, 0.45)), ('c-e53935', (0.02, 0.12))):  # green between yellow and blue's hues; orange between red and yellow's
            kb_tap(q, 'clear'); kb_tap(q, 'p-Wet_Paint'); kb_slide(q, 'strength', 1); kb_tap(q, band)  # the same wet band of paint for every brush
            for x in (250, 275, 300): kb_stroke(q, [(x, 60 + 12 * k) for k in range(15)])
            kb_tap(q, pid); kb_slide(q, 'strength', 1); kb_tap(q, 'c-fdd835'); kb_stroke(q, [(60 + 10 * k, 150) for k in range(55)])
            after = [hue(q.evaluate("(p)=>__kb.color(...p)", [x, 150])) for x in range(360, 460, 10)]  # just past the band
            got.append(sum(1 for h, sat, v in after if want[0] < h < want[1] and sat > 0.25))
        if min(got) < 5: kept[pid[2:]] = got
    report(not kept, 'kb_wet_load every wet brush carries what it picked up: green after blue, orange after red', 'of 10 points past the band, (green, orange): %s' % (kept or 'all at least 5'))
FLOWS['kb_wet_load'] = f_kb_wet_load

# Candidates page (owner 1 Dec): "get brushes for all drawing tools, up to 20 each, mark brushes from the same pack"; built with the brushes page (experiments/candidates.html)
KC = KB.parent / 'candidates.html'
def kc_page(b):
    q = b.new_context(viewport={'width': 1280, 'height': 800}, has_touch=True).new_page()
    q.goto(KC.as_uri()); q.wait_for_function("()=>window.__kb&&__kb.ready", timeout=120000); return q  # a big page: its tips load for a while
def kc_choose(q, name, warm=True):  # a brush's tips are read when it is chosen; a big tip's other pictures are made just after (warm)
    kb_tap(q, 'p-' + name); q.wait_for_function("()=>!__kb.loading()&&!__kb.drawing()", timeout=60000)  # owner 2 Dec: a tap paints the six drawings; he looks, then paints
    if warm: q.wait_for_function("()=>!__kb.warming()", timeout=30000)
def kc_line(q, x0, y, x1, n=30): kb_stroke(q, [(x0 + (x1 - x0) * k / n, y) for k in range(n + 1)], (x1 - x0) / n / 550)  # a straight stroke at a finger's usual speed (550 px a second)
def kc_mean(q, x0, x1, y, k='alpha'): return q.evaluate("([x0,x1,y,k])=>{let s=0,n=0;for(let x=x0;x<x1;x+=2){s+=k==='alpha'?__kb.alpha(x,y):__kb.color(x,y);n++}return s/n}", [x0, x1, y, k]) if k == 'alpha' else \
    [round(v) for v in q.evaluate("([x0,x1,y])=>{const s=[0,0,0];let n=0;for(let x=x0;x<x1;x+=2){const c=__kb.color(x,y);for(let i=0;i<3;i++)s[i]+=c[i];n++}return s.map(v=>v/n)}", [x0, x1, y])]
def kc_first(tool, engine):  # the tool's first brush on that engine
    return next(n for d, p, n, *_ in dict(KC_TOOLS)[tool] if ('engine = %s\n' % engine) in (KB.parent / 'krita' / 'candidates' / d / 'presets' / (n + '.txt')).read_text(encoding='utf-8'))
def f_kc_paper(q):  # owner 1 Dec: "your white paper is black": the paper shown is opaque white, so no screen can show see-through pixels as black
    shown = q.evaluate("()=>{const c=document.getElementById('paper'),g=c.getContext('2d');return [g.getContextAttributes().alpha,[...g.getImageData(40,40,1,1).data]]}")
    report(shown[0] is False and shown[1] == [255, 255, 255, 255], 'kc_paper the paper shows opaque white', 'see-through canvas %s, pixel %s' % (shown[0], shown[1]))
def f_kc_keeps(q):  # owner 1 Dec: "when changing brushes the color and the bucket fill shouldn't change" (nor the size: edict 3)
    kb_tap(q, 'f-Pencil_and_charcoal'); kb_tap(q, 'c-e53935'); kb_tap(q, 'size-3')
    q.evaluate("()=>{const b=document.getElementById('c-e53935');b.dispatchEvent(new PointerEvent('pointerdown'))}"); q.wait_for_timeout(1100)  # hold: a third, then two thirds
    q.evaluate("()=>document.getElementById('c-e53935').dispatchEvent(new PointerEvent('pointerup'))")
    before = q.evaluate("()=>[document.querySelector('#side .on[id^=c-]').id, document.querySelector('#side .on[id^=c-]').dataset.level, document.querySelector('#sizes .on').id]")
    kc_choose(q, dict(KC_TOOLS)['Pencil and charcoal'][1][2]); kb_tap(q, 'f-Ink'); kc_choose(q, dict(KC_TOOLS)['Ink'][2][2])
    after = q.evaluate("()=>[document.querySelector('#side .on[id^=c-]').id, document.querySelector('#side .on[id^=c-]').dataset.level, document.querySelector('#sizes .on').id]")
    report(after == before and before[1] != '1', 'kc_keeps another brush keeps colour, bucket and size', 'before %s after %s' % (before, after))
def f_kc_bucket(q):  # owner 1 Dec: "the bucket fill does nothing": the bucket is how much paint (edict 2: a third see-through; full: the preset's own strength, as in Krita, changed 1 Dec: "if i load brushes at krita, will I see what I will see in your software? It should be like that")
    kb_tap(q, 'f-Basic'); kc_choose(q, 'Basic_circle'); kb_tap(q, 'c-1e88e5'); kc_line(q, 100, 120, 400, 75)
    q.evaluate("()=>document.getElementById('c-1e88e5').dispatchEvent(new PointerEvent('pointerdown'))"); q.wait_for_timeout(600)
    q.evaluate("()=>document.getElementById('c-1e88e5').dispatchEvent(new PointerEvent('pointerup'))"); kc_line(q, 100, 220, 400)  # held half a second: a third
    full, third = q.evaluate(KC_SOLID, [150, 350, 110, 130]), kc_mean(q, 150, 350, 220)
    report(full > 0 and 0.2 < third / full < 0.5, 'kc_bucket a full bucket paints at the preset\'s strength, a third see-through', 'paint full %.2f, a third %.2f' % (full, third))
def f_kc_wet(q):  # owner 1 Dec: "make wet brushes work ... so they can mix": a wet brush paints on clean paper to the end, and blue then yellow make green
    for tool in ('Acrylic', 'Impasto', 'Watercolour'):
        name = {'Acrylic': 'F - Blend Clean', 'Watercolour': 'PW5-12-wetonwet-side'}.get(tool) or kc_first(tool, 'colorsmudge'); kb_tap(q, 'f-' + re.sub(r'\W+', '_', tool)); kc_choose(q, name); kb_tap(q, 'clear')  # a wet blend and a wet-on-wet wash that mix (owner 2 Dec: Krita's own wet paint went as a look-alike; a blender now sits first in Watercolour)
        kb_tap(q, 'c-1e88e5'); kc_line(q, 60, 150, 460); kb_tap(q, 'c-fdd835'); kc_line(q, 300, 150, 700)
        end, mix, yellow = kc_mean(q, 400, 450, 150), kc_mean(q, 320, 380, 150, 'colour'), [0xfd, 0xd8, 0x35]  # yellow: the bucket's own colour (c-fdd835)
        report(end > 0.8 and mix[0] < yellow[0] - 30 and mix[1] > mix[2] + 25, 'kc_wet %s wet brush paints and mixes green' % tool[:6], '%s: paint at the end %.2f, blue+yellow %s, yellow %s' % (name, end, mix, yellow))  # green: less red than the yellow, more green than blue
def f_kc_glaze(q):  # owner 1 Dec: "make ... watercolor work, that's extremely important": a watercolour wash over blue mixes to green
    name = 'j)_WaterC_Basic_Round-Grain'; kb_tap(q, 'f-Watercolour'); kc_choose(q, name); kb_tap(q, 'clear')  # Krita's own round watercolour (Round-Fringe was taken out, owner 1 Dec): an even wash (a sponge's random specks cover the blue only here and there)
    kb_tap(q, 'c-1e88e5'); kc_line(q, 60, 150, 460); kb_tap(q, 'c-fdd835'); kc_line(q, 300, 150, 700)
    mix = kc_mean(q, 320, 380, 150, 'colour')
    report(mix[1] > mix[2] + 15 and mix[1] > mix[0] + 15, 'kc_glaze a watercolour wash over blue makes green', '%s: %s' % (name, mix))
def f_kc_impasto(q):  # owner 1 Dec: "make a separate tool for impasto ... when I press the button the page becomes unresponsive"
    cdp = q.context.new_cdp_session(q); cdp.send('Performance.enable'); cpu = lambda: {m['name']: m['value'] for m in cdp.send('Performance.getMetrics')['metrics']}['ThreadTime']  # the page's own processor time (tests share 2 processors)
    kb_tap(q, 'f-Impasto'); slow = {}
    for d, p, name in dict(KC_TOOLS)['Impasto']:
        t = cpu(); kc_choose(q, name, warm=False); s = cpu() - t; q.wait_for_function("()=>!__kb.warming()", timeout=30000)  # ready to paint; its other pictures follow while he does nothing
        if s > 2: slow[name] = round(s, 1)
    cdp.detach()
    report(not slow, 'kc_impasto every impasto brush is ready within 2 s of work', 'slow (s): %s' % (slow or 'none'))
def f_kc_undo(q):  # owner 1 Dec: "make ctrl z delete previous strokes one by one"
    kb_tap(q, 'f-Basic'); kc_choose(q, 'Basic_circle'); kb_tap(q, 'c-1e88e5'); kc_line(q, 100, 120, 400, 75); kc_line(q, 100, 220, 400)
    q.keyboard.press('Control+z'); one = (kc_mean(q, 150, 350, 120), kc_mean(q, 150, 350, 220))
    q.keyboard.press('Control+z'); none = (kc_mean(q, 150, 350, 120), kc_mean(q, 150, 350, 220))
    report(one[0] > 0.9 and one[1] < 0.05 and max(none) < 0.05, 'kc_undo Ctrl+Z takes strokes back one by one', 'after one: %s, after two: %s' % (one, none))
def f_kc_room(q):  # owner 1 Dec: "give more space to the canvas ... there is a big grey gap between canvas and menu"
    menu, paper = q.evaluate("()=>[document.getElementById('krita-menu').getBoundingClientRect().bottom, document.getElementById('paper').getBoundingClientRect().top]")
    report(paper - menu <= 12, 'kc_room the paper starts right under the menu', 'gap %d px' % (paper - menu))
KC_BAND = "([x0,x1,y0,y1])=>{const r=new Array(y1-y0).fill(0),c=new Array(x1-x0).fill(0);let t=0;for(let y=y0;y<y1;y++)for(let x=x0;x<x1;x++){const v=__kb.alpha(x,y);r[y-y0]+=v;c[x-x0]+=v;t+=v}const band=a=>{let s=0,lo=null,hi=null;a.forEach((v,i)=>{s+=v;if(lo===null&&s>=0.02*t)lo=i;if(hi===null&&s>=0.98*t)hi=i});return hi-lo+1};return t<1?[0,0]:[band(r),band(c)]}"  # the bands holding 96% of the paint in a box, down and across
KC_SOLID = "([x0,x1,y0,y1])=>{let s=0,n=0;for(let y=y0;y<y1;y+=3)for(let x=x0;x<x1;x+=4){const v=__kb.alpha(x,y);if(v>12/255){s+=v;n++}}return n?s/n:0}"  # how solid the paint is where it lands
def f_kc_fit(q):  # owner 1 Dec: brushes paint "in their circle, no less no more", "also for single taps" (size remains)
    circle, off = q.evaluate("()=>SIZES[2]"), {}
    for tool, name in [('Acrylic', 'Block_bristles'), ('Marker', 'inkP 15 Marker Medium'), ('Ink', 'Nylnook Ink Large Charlie')]:
        kb_tap(q, 'f-' + tool); kc_choose(q, name); kb_tap(q, 'c-1e88e5'); kb_tap(q, 'size-2'); kb_tap(q, 'clear')
        kc_line(q, 100, 150, 400, 75); stroke = q.evaluate(KC_BAND, [150, 350, 60, 240])[0]
        kb_tap(q, 'clear'); kb_stroke(q, [(550, 150)]); tap = max(q.evaluate(KC_BAND, [460, 640, 60, 240]))
        if not 0.88 < (stroke + tap) / 2 / circle < 1.12: off[name] = (stroke, tap)  # one size for both: a brush whose tap is wider than its stroke fits them on average
    report(not off, 'kc_fit strokes and taps fill the circle (on average)', 'circle %d, off (stroke, tap): %s' % (circle, off or 'none'))
def f_kc_strength(q):  # owner 1 Dec: "add a control for strength so I can export ... the final brushes WITH the default 3 bucket strength. when I set that strength it should become the str of the lvl 3 bucket, and lesser bucket levels should adjust accordingly"
    kb_tap(q, 'f-Basic'); kc_choose(q, 'Basic_circle'); kb_tap(q, 'c-1e88e5'); kb_tap(q, 'size-2'); kb_tap(q, 'clear')
    kc_line(q, 100, 120, 400, 75); full = q.evaluate(KC_SOLID, [150, 350, 110, 130]); half = kb_slide(q, 'full', 0.45)
    kc_line(q, 100, 220, 400, 75); set_full = q.evaluate(KC_SOLID, [150, 350, 210, 230])
    q.evaluate("()=>document.getElementById('c-1e88e5').dispatchEvent(new PointerEvent('pointerdown'))"); q.wait_for_timeout(600)
    q.evaluate("()=>document.getElementById('c-1e88e5').dispatchEvent(new PointerEvent('pointerup'))"); kc_line(q, 100, 320, 400, 75)  # held half a second: a third
    third = q.evaluate(KC_SOLID, [150, 350, 310, 330]); kb_tap(q, 'export'); text = q.evaluate("()=>document.getElementById('export-box').value")
    kc_choose(q, 'Blender_Blur'); other = q.evaluate("()=>+document.getElementById('s-full').value"); kc_choose(q, 'Basic_circle'); own = q.evaluate("()=>+document.getElementById('s-full').value")  # owner 2 Dec: per brush, 100 unless set
    ok = other == 100 and own == half and abs(set_full / full - half / 100) < 0.12 and 0.2 < third / set_full < 0.5 and re.search(r'Basic: [^\n]*\| \d+=%d' % half, text)
    report(bool(ok), 'kc_strength the strength set is the full bucket; a third scales from it; exported', 'full %.2f, set to %d%%: %.2f, a third %.2f; slider on another brush %s, back %s; export %r' % (full, half, set_full, third, other, own, text.split('\n')[[l.startswith('Basic') for l in text.split('\n')].index(True)] if 'Basic' in text else text[:60]))
def f_kc_sets(q):  # owner 1 Dec: every brush back, grouped by set; "color code sets?"; "mark it as I click it, mark the other buttons" (its near-duplicates)
    kb_tap(q, 'f-Acrylic'); tiles = q.evaluate("()=>[...document.querySelectorAll('#presets .tile')].map(t=>[t.id,t.title,getComputedStyle(t).borderLeftColor])")
    colour = {}; mixed = [pk for _, pk, c in tiles if colour.setdefault(pk, c) != c]; order = [pk for _, pk, _ in tiles]; runs = sum(1 for a, b in zip(order, order[1:]) if a != b) + 1
    kb_tap(q, 'f-Marker'); marker = q.evaluate("()=>[...document.querySelectorAll('#presets .tile')].map(t=>t.id)")  # Acrylic's look-alikes were taken out (owner 2 Dec); Marker keeps them marked
    first = next((t for t in marker if q.evaluate("(id)=>(__kb.alike(id)||[]).length", t[2:])), 'p-'); kb_tap(q, first) if first != 'p-' else None
    want = sorted(q.evaluate("(id)=>(__kb.alike(id)||[]).map(k=>'p-'+k.split('/').pop())", first[2:])); got = sorted(q.evaluate("()=>[...document.querySelectorAll('#presets .tile.alike')].map(t=>t.id)"))
    report(not mixed and runs == len(colour) and len(set(colour.values())) == len(colour) and got == want and got, 'kc_sets brushes grouped by set, a colour each; a tap marks its near-duplicates', 'sets %d in %d runs, colours %d; marked %s of %s' % (len(colour), runs, len(set(colour.values())), got[:4], want[:4]))
def f_kc_drawings(q):  # owner 2 Dec: "for every brush that I click, paint this shape I showed you, in smallest, second to biggest size, and then a circle, and then a square
    # that is then filled with diagonal brushstrokes"; "these 6 drawings ... for all brushes you have identified as similar, with their names too and their buttons highlighted";
    # "make the canvas longer if you need to". What he painted himself stays (the paper is kept when another brush is chosen).
    kb_tap(q, 'f-Basic'); kc_choose(q, 'Basic_circle'); kb_tap(q, 'c-1e88e5'); kb_tap(q, 'size-2'); kb_tap(q, 'clear'); kc_line(q, 100, 120, 400)
    kb_tap(q, 'f-Marker'); tiles = q.evaluate("()=>[...document.querySelectorAll('#presets .tile')].map(t=>t.id)")  # Marker keeps its look-alikes (marked, not taken out)
    first = next((t for t in tiles if q.evaluate("(id)=>(__kb.alike(id)||[]).length", t[2:])), None)
    if not first: return report(False, 'kc_drawings a tap paints the six drawings with the brush and each look-alike, named, below his paper', 'no Marker brush has look-alikes')
    kb_tap(q, first); q.wait_for_function("()=>!__kb.drawing()", timeout=60000)
    want = [first[2:]] + q.evaluate("(id)=>__kb.alike(id).map(k=>k.split('/').pop())", first[2:])
    d = q.evaluate("()=>__kb.drawn()")  # the bands painted: each brush's name, where its band starts, where its six drawings are
    empty = [(n, k) for n, y in zip(d['names'], d['bands']) for k, (x, by, b) in enumerate(d['boxes'])
             if q.evaluate("([x,y,b])=>{let n=0;for(let j=y;j<y+b;j+=3)for(let i=x;i<x+b;i+=3)if(__kb.alpha(i,j)>0.1)n++;return n}", [x, y + by, b]) < 5]
    marked = sorted(q.evaluate("()=>[...document.querySelectorAll('#presets .tile.alike')].map(t=>t.id.slice(2))"))
    shown = q.evaluate("()=>[...document.querySelectorAll('#names div')].map(e=>e.textContent)")
    kept = kc_mean(q, 150, 350, 120)
    report(d['names'] == want and not empty and marked == sorted(want[1:]) and len(shown) == len(want) and kept > 0.5 and d['bands'][-1] >= d['room'] and len(d['boxes']) == 6,
           'kc_drawings a tap paints the six drawings with the brush and each look-alike, named, below his paper', 'names %s of %s, empty boxes %s, marked %d, labels %d, his stroke %.2f' % (d['names'][:3], want[:3], empty[:4], len(marked), len(shown), kept))
def f_kc_speed(q):  # owner 1 Dec: Bristles-1 Details and Bristles-2 Flat "start in a way and then quickly become something else"; "the speed effect happens too much": "make it gentler"; "can you make the curve same for every brush?"
    off = {}
    for name in ['f)_Bristles-1_Details', 'f)_Bristles-2_Flat_Rough']:
        kb_tap(q, 'f-Acrylic'); kc_choose(q, name); kb_tap(q, 'c-1e88e5'); kb_tap(q, 'size-2'); kb_tap(q, 'clear')
        kc_line(q, 100, 120, 500, 100); start, middle = q.evaluate(KC_BAND, [105, 145, 40, 200])[0], q.evaluate(KC_BAND, [280, 380, 40, 200])[0]
        usual = q.evaluate(KC_SOLID, [200, 400, 80, 160]); kb_stroke(q, [(100 + 4 * k, 300) for k in range(101)], 4 / 2500)  # a quick stroke, 2500 px a second
        quick = q.evaluate(KC_SOLID, [200, 400, 260, 340])
        if not (0.8 < start / middle < 1.25 and quick / usual > 0.2): off[name] = (start, middle, round(usual, 2), round(quick, 2))
    report(not off, 'kc_speed a stroke keeps its look from start to middle; a quick one is lighter, not gone', 'off (start, middle width, usual, quick solid): %s' % (off or 'none'))
def f_kc_turn(q):  # owner 2 Dec: markers "DO NOT repaint the area where they stop and return back" in a back-and-forth stroke: where the stroke turns is gone over twice, like the rest of the overlap
    off = {}
    for name in ['inkP 15 Marker Medium', 'inkP 16 Marker Bold', 'e)_Marker_Details']:
        kb_tap(q, 'f-Marker'); kc_choose(q, name); kb_tap(q, 'c-1e88e5'); kb_tap(q, 'size-2'); kb_tap(q, 'clear')
        kb_stroke(q, [(100 + 4 * k, 150) for k in range(76)] + [(400 - 4 * k, 150) for k in range(1, 51)], 4 / 550)  # out to 400 and back to 200, one stroke
        once, twice, turn = (q.evaluate(KC_SOLID, [x0, x1, 140, 160]) for x0, x1 in [(120, 170), (250, 330), (375, 395)])
        if not (abs(turn - twice) < 0.05 and twice > once): off[name] = (round(once, 2), round(twice, 2), round(turn, 2))
    for name in ['inkP 16 Marker Bold', 'e)_Marker_Dry']:  # owner 2 Dec: "if I do it fast, then it doesn't register": a quick V whose finger shakes a little where it stops and turns, as his screen sends
        kb_tap(q, 'f-Marker'); kc_choose(q, name); kb_tap(q, 'c-1e88e5'); kb_tap(q, 'size-3'); kb_tap(q, 'clear')
        shake = [(450 + (-2) ** (k % 2), 200 + k % 3) for k in range(8)]
        kb_stroke(q, [(150 + 6 * k, 400 - 4 * k) for k in range(51)] + shake + [(450 - 4 * k, 200 + 6 * k) for k in range(1, 51)], 7.2 / 3000)
        once, twice, turn = (q.evaluate(KC_SOLID, box) for box in [[200, 240, 350, 380], [400, 425, 220, 250], [430, 470, 185, 215]])
        if not (abs(turn - twice) < 0.05 and twice > once): off[name + ' quick'] = (round(once, 2), round(twice, 2), round(turn, 2))
    report(not off, 'kc_turn a back-and-forth stroke paints its turn twice, like the rest of its overlap', 'off (once, twice, at the turn): %s' % (off or 'none'))
FLOWS.update({'kc_undo': f_kc_undo, 'kc_room': f_kc_room})
FLOWS['kc_turn'] = f_kc_turn
FLOWS['kc_speed'] = f_kc_speed
FLOWS.update({'kc_strength': f_kc_strength, 'kc_sets': f_kc_sets, 'kc_drawings': f_kc_drawings})
FLOWS['kc_fit'] = f_kc_fit
FLOWS.update({'kc_paper': f_kc_paper, 'kc_keeps': f_kc_keeps, 'kc_bucket': f_kc_bucket, 'kc_wet': f_kc_wet, 'kc_glaze': f_kc_glaze, 'kc_impasto': f_kc_impasto})
KC_TOOLS = json.loads((KB.parent / 'krita' / 'candidates' / 'list.json').read_text(encoding='utf-8'))  # [tool, [[folder, pack, brush], ...]]
def kc_tool(tool, part, size):  # every candidate of one tool paints where the finger goes, in under 8 ms a frame, and its tile names its pack
    def f(q):
        moves = [(100 + k * 2.4, 150 + 30 * math.sin(k / 8)) for k in range(28)]  # a finger at 0.6 px a ms, four moves a 16 ms frame
        cdp = q.context.new_cdp_session(q); cdp.send('Performance.enable'); script = lambda: {m['name']: m['value'] for m in cdp.send('Performance.getMetrics')['metrics']}['ThreadTime']
        kb_tap(q, 'f-' + re.sub(r'\W+', '_', tool)); blank, busy, unnamed = [], {}, []
        for folder, pack, name, *_ in dict(KC_TOOLS)[tool][size * part:size * part + size]:
            kc_choose(q, name); kb_tap(q, 'clear')
            def frame_ms():  # the middle frame of a stroke, in the page's own processor time
                t = []; kb_stroke(q, moves, 0.004, lambda k: k % 4 or not k or t.append(script())); t.append(script())
                return sorted(b - a for a, b in zip(t, t[1:]))[len(t) // 2 - 1] * 1000
            ms = frame_ms()
            if ms > 8: kb_tap(q, 'clear'); ms = min(ms, frame_ms())  # six test browsers share two processors: one busy moment can push a stroke over; a slow brush is slow twice
            if ms > 8: busy[name] = round(ms, 1)
            far = q.evaluate("()=>__kb.value('randomReach')")  # scattered or random dabs may land anywhere on the paper: look there too
            seen = lambda far: q.evaluate("(far)=>{let n=0;const [x0,x1,y0,y1,st]=far?[0,600,0,400,2]:[90,180,100,200,2];for(let y=y0;y<y1;y+=st)for(let x=x0;x<x1;x+=st)if(Math.min(...__kb.color(x,y))<235)n++;return n}", far)  # the stroke runs from x 100 to 165, y 120 to 180
            if seen(bool(far)) < 10:  # sparse dabs (a stamp's specks, a spray's few particles at a small size) may all miss a short stroke: he would take a bigger size and paint a long one
                kb_tap(q, 'size-3'); kc_line(q, 60, 300, 560); kb_tap(q, 'size-1')
                if seen(True) < 10: blank.append(name)
            if pack not in q.evaluate("(id)=>document.getElementById(id).textContent", 'p-' + name): unnamed.append(name)
        cdp.detach()
        report(not blank, 'kc_%s_%d every candidate paints where the finger went' % (tool[:5], part + 1), 'painted nothing: %s' % (blank or 'none'))
        report(not busy, 'kc_%s_%d every candidate paints a frame of moves in under 8 ms' % (tool[:5], part + 1), 'ms a frame: %s' % (busy or 'none over 8'))
        report(not unnamed, 'kc_%s_%d every candidate tile names its pack' % (tool[:5], part + 1), 'no pack shown: %s' % (unnamed or 'none'))
    return f
for tool, brushes in KC_TOOLS:
    parts = (len(brushes) + 6) // 7
    for part in range(parts): FLOWS['kc_%s_%d' % (re.sub(r'\W+', '', tool)[:5].lower(), part + 1)] = kc_tool(tool, part, -(-len(brushes) // parts))

# SECTION: HIS BRUSHES -- his final brush set in the game (owner 3 Dec): his tools and brushes (experiments/krita/candidates/list.json, his export), each
# brush painting, the size buttons and mouse wheel as the size, the bucket as how much paint, and his speed settings on the game page
LAYOUT = [(t['tool'], [i for r in t['rows'] for i in r]) for t in json.loads((pathlib.Path(__file__).resolve().parent.parent / 'lib' / 'layout.json').read_text(encoding='utf-8')) if t['rows']]  # owner 3 Dec: his tools, each with its brushes in rows (acrylic and basic wet and dry, spray speckles and solid)
def popup_ids(q, prefix): return q.evaluate("(p)=>[...document.querySelectorAll('#pop [data-id^=\"'+p+'\"]')].map(e=>e.dataset.id)", prefix)
def plain(q):  # the plain digital brush: Basic's first brush (owner 3 Dec: Basic is one tool, a dry row then a wet row)
    choose(q, 'Basic', 0)
def choose(q, tool, k):  # his tool, then its brush k in the brush popup; waits until it can paint
    tap(q, q.evaluate("(n)=>__cb.toolId(n)", tool)); tap(q, 'brush-%d' % k)  # tap opens the brush popup first
    q.wait_for_function("()=>__cb.brushReady()", timeout=30000)

def f_cascading_menu(q):  # owner 3 Dec: "one cascading menu, like old Windows submenus": the tools open beside the tools button; a tool's brushes open further out, beside that tool, the tools staying open; popups with arrows
    # owner 5 Dec: the buttons left of the paper, so the menus open to the right
    box = "(id)=>{const b=document.querySelector('[data-id=\"'+id+'\"]');if(!b)return null;const p=b.closest('.popbox')||b,r=b.getBoundingClientRect(),k=p.getBoundingClientRect();return {b:[r.left,r.top,r.right,r.bottom],p:[k.left,k.top,k.right,k.bottom]}}"
    arrows = "()=>[...document.querySelectorAll('#pop .arrow')].map(e=>{const r=e.getBoundingClientRect();return [(r.left+r.right)/2,(r.top+r.bottom)/2]})"
    q.keyboard.press('Escape'); time.sleep(0.1); t0 = q.evaluate(box, 'tools'); tap(q, 'tools'); time.sleep(0.1)
    for tool in [q.evaluate("()=>__cb.toolId(__cb.tools()[1][0])"), q.evaluate("()=>__cb.toolId(__cb.tools()[2][0])")]:
        tools = q.evaluate(box, tool); tap(q, tool); time.sleep(0.2)
        after, sub = q.evaluate(box, tool), q.evaluate(box, 'brush-0')
        ar = q.evaluate(arrows); mid = (after['b'][1] + after['b'][3]) / 2 if after else 0
        ok = (tools and after and tools['p'][0] > t0['b'][2] and after['p'] == tools['p'] and sub and sub['p'][0] > after['p'][2] and sub['p'][1] <= mid <= sub['p'][3]
              and any(abs(a[1] - mid) < 3 and after['p'][2] <= a[0] <= sub['p'][0] for a in ar) and any(t0['b'][2] <= a[0] <= tools['p'][0] for a in ar))
        report(ok, 'cascading menu: %s opens beside its tool, the tools stay open' % tool.split('-', 1)[1], 'tools button %s, tools %s then %s, its popup %s, arrows %s' % (t0 and [round(v) for v in t0['b']], tools and [round(v) for v in tools['p']], after and [round(v) for v in after['p']], sub and [round(v) for v in sub['p']], [[round(v) for v in a] for a in ar]))
    q.keyboard.press('Escape'); time.sleep(0.1)
    tap(q, q.evaluate("()=>__cb.toolId(__cb.tools()[1][0])")); time.sleep(0.2); tap(q, 'brush-0'); time.sleep(0.2)
    report(q.evaluate("()=>document.getElementById('pop').classList.contains('hide')"), 'cascading menu: choosing a brush closes the whole menu', 'menu open: %s' % q.evaluate("()=>!document.getElementById('pop').classList.contains('hide')"))

def f_menu_chosen(q):  # owner 3 Dec: the chosen tool and brush in the menus have a selected border; owner 4 Dec: "when I click the tool menu again, have the current brush preselected, and its brush tooltip expanded"; the border is the yellow of the chosen buttons
    ring = "(sel)=>{const e=document.querySelector(sel);if(!e)return null;const c=getComputedStyle(e);return [c.outlineStyle,c.outlineColor]}"
    tap(q, 'pick'); time.sleep(0.1); on = q.evaluate(ring, '[data-id="pick"]'); tap(q, 'pick'); time.sleep(0.1)  # the yellow of a chosen button (the picker while on)
    tool = q.evaluate("()=>__cb.toolId(__cb.st.tool)"); tap(q, 'tools'); time.sleep(0.2)
    t = q.evaluate(ring, '#pop [data-id="%s"]' % tool); others = q.evaluate("(id)=>[...document.querySelectorAll('#pop [data-id^=\"tool-\"]')].filter(e=>e.dataset.id!==id&&getComputedStyle(e).outlineStyle!=='none').length", tool)
    k = q.evaluate("()=>[...document.querySelectorAll('#pop [data-id^=\"brush-\"]')].findIndex(e=>getComputedStyle(e).outlineStyle!=='none')")
    shown_now = q.evaluate("()=>document.querySelectorAll('#pop [data-id^=\"brush-\"]').length")
    b = q.evaluate(ring, '#pop [data-id="brush-%d"]' % k) if k >= 0 else None; q.keyboard.press('Escape'); time.sleep(0.1)
    report(on and on[0] != 'none' and t == on and b == on and others == 0 and shown_now > 0, 'menus: opened again, the current tool\'s brushes open with its brush chosen; chosen ringed in the chosen buttons\' yellow',
           'chosen button %s, tool %s, brushes open %d, brush %s, other tools ringed %s' % (on, t, shown_now, b, others))
FLOWS['menu_chosen'] = f_menu_chosen

def f_eraser(q):  # owner 3 Dec: "add another tool, the eraser": a stroke with it takes the paint away, back to the bare paper
    plain(q); tap(q, 'color-1'); drag(q, [(40, 100), (360, 100)]); dark = [lum(shown(q, x, 100)) for x in range(80, 330, 25)]
    tap(q, 'tools'); time.sleep(0.1); ids = popup_ids(q, 'tool-'); q.keyboard.press('Escape'); time.sleep(0.1)
    if 'tool-eraser' not in ids: report(False, 'eraser: a tool that takes paint away', 'tools %s' % ids); return
    choose(q, 'Eraser', 0); drag(q, [(40, 100), (360, 100)]); time.sleep(0.3); paper = lum(q.evaluate("()=>__cb.paper"))
    after = [lum(shown(q, x, 100)) for x in range(80, 330, 25)]
    report(max(dark) < 80 and all(abs(v - paper) < 12 for v in after), 'eraser: a tool that takes paint away, back to the paper', 'painted %s, after the eraser %s (paper %d)' % ([round(v) for v in dark], [round(v) for v in after], paper))
FLOWS['eraser'] = f_eraser

def f_sumi_small(q):  # owner 3 Dec: "its not acceptable that at the small brush sizes I cant draw anything visible" (Sumi-e): at the two smallest sizes its line is clearly dark
    k = [t[1] for t in q.evaluate("()=>__cb.tools()") if t[0] == 'Ink'][0].index('d)_Ink-8_Sumi-e'); dark = []
    for size, y in ((0, 80), (1, 170)):
        choose(q, 'Ink', k); tap(q, 'size-%d' % size); tap(q, 'color-1'); drag(q, [(40, y), (360, y)])
        dark.append(min(sum(lum(shown(q, x, y + o)) for x in range(80, 330, 5)) / 50 for o in range(-12, 13)))  # the darkest row along the line, averaged along it
    report(all(d < 128 for d in dark), 'Sumi-e: clearly visible at the smallest sizes', 'darkest row along the line at sizes 1 and 2: %s (paper 248, black 0)' % [round(d) for d in dark])
FLOWS['sumi_small'] = f_sumi_small

def f_brush_set(q):  # owner 3 Dec: his final brush set replaces the game's brushes: his tools, each with his brushes in his order (owner 3 Dec: in the layout's tools and rows)
    tools, seen = [t for t in q.evaluate("()=>__cb.tools()") if t[1]], []
    for name, ids in tools:
        tap(q, q.evaluate("(n)=>__cb.toolId(n)", name)); time.sleep(0.1); seen.append(len(popup_ids(q, 'brush-'))); q.keyboard.press('Escape')
    want = LAYOUT
    report([(n, ids) for n, ids in tools] == [(t, ids) for t, ids in want] and seen == [len(ids) for _, ids in want], 'his brush set: his tools, each with his brushes in the brush popup',
           'tools %s, brushes in each popup %s (his %s)' % ([n for n, _ in tools], seen, [len(ids) for _, ids in want]))

def brushes_paint(t):  # owner 3 Dec: every brush of his tool t paints where the finger goes, on bare paper, with a full bucket
    def f(q):
        name, presets = LAYOUT[t]; bare = []
        for k, p in enumerate(presets):
            x, y = 60 + (k % 9) * 170, 60 + (k // 9) * 140
            choose(q, name, k); tap(q, 'color-6')
            box = "([x,y])=>{const o=[];for(let i=-30;i<110;i+=3)for(let j=-30;j<=30;j+=3)o.push(S(x+i,y+j));return o}"
            b = q.evaluate(box, [x, y]); drag(q, [(x, y), (x + 80, y)]); a = q.evaluate(box, [x, y])
            if sum(sum(abs(u - v) for u, v in zip(c, d)) > 12 for c, d in zip(a, b)) < 20: bare.append(p)
        report(not bare, 'his brushes paint: %s' % name, 'brushes that painted nothing %s of %d' % (bare, len(presets)))
    return f
for t, (name, presets) in enumerate(LAYOUT):
    FLOWS['brushes_%d' % t] = brushes_paint(t); PAPER['brushes_%d' % t] = ('1600x%d' % (140 * ((len(presets) + 8) // 9)), (0, 0))

def f_sizes(q):  # owner 3 Dec: the size buttons are the brush's size; on a PC with a mouse the wheel changes the size smoothly, not in the circle sizes
    sizes = []
    for k in range(5): tap(q, 'size-%d' % k); sizes.append(q.evaluate("()=>__cb.size()"))
    p = q.evaluate("()=>{const r=document.getElementById('paper').getBoundingClientRect();return [r.left+r.width/2,r.top+r.height/2]}"); q.mouse.move(*p); wheel = []  # the middle of the paper, on any test paper
    for dy in (100, 100, -100, -100): q.mouse.wheel(0, dy); time.sleep(0.1); wheel.append(q.evaluate("()=>__cb.size()"))
    report(all(a < b for a, b in zip(sizes, sizes[1:])) and sizes[3] < wheel[1] < wheel[0] < sizes[4] and wheel[1] < wheel[2] and abs(wheel[3] - sizes[4]) < 0.5,
           'size buttons set the brush size; the mouse wheel changes it smoothly between them',
           'brush size at the five buttons %s, wheel down, down, up, up %s' % ([round(v) for v in sizes], [round(v, 1) for v in wheel]))

def f_bucket(q):  # owner's edict (1 Dec): the bucket is how much paint: a third of a bucket lays a third of a full bucket's paint
    tap(q, 'color-6'); drag(q, [(200, 300), (400, 300)]); full = q.evaluate("()=>__cb.opacity()")
    hold(q, 'color-6', 1); drag(q, [(200, 500), (400, 500)]); third = q.evaluate("()=>__cb.opacity()")
    report(abs(third - full / 3) < 0.01, 'bucket: a third of a bucket is a third of the paint', 'opacity with a full bucket %.3f, a third %.3f' % (full, third))

def f_speed_settings(q):  # owner 3 Dec: the speed settings in a settings area on the game page, kept on this PC so he can keep changing them
    tap(q, 'speed'); time.sleep(0.2); r = q.evaluate("()=>{const e=document.querySelector('[data-id=\"speed-low\"]').getBoundingClientRect();return [e.left,e.top+e.height/2,e.width]}")
    q.mouse.move(r[0] + 2, r[1]); q.mouse.down()
    for i in range(1, 11): q.mouse.move(r[0] + 2 + (r[2] + 10) * i / 10, r[1]); time.sleep(0.016)
    q.mouse.up(); time.sleep(0.1); now = q.evaluate("()=>__cb.speedCurve()"); q.keyboard.press('Escape')
    reload(q); kept = q.evaluate("()=>__cb.speedCurve()")
    report(now['low'] == 1 and kept == now and [now[k] for k in ('from', 'to', 'ease')] == [1700, 10100, 1], 'speed settings on the game page, kept after reload',
           'lowest pressure after sliding it %s; after reload %s' % (now, kept))
FLOWS.update({'brush_set': f_brush_set, 'cascading_menu': f_cascading_menu, 'sizes': f_sizes, 'bucket': f_bucket, 'speed_settings': f_speed_settings})


def slide(q, key, frac):  # opens the settings and slides one of his speed sliders to that fraction of its track, as a finger would
    tap(q, 'speed'); time.sleep(0.2); r = q.evaluate("(k)=>{const e=document.querySelector('[data-id=\"speed-'+k+'\"]').getBoundingClientRect();return [e.left,e.top+e.height/2,e.width]}", key)
    q.mouse.move(r[0] + 2, r[1]); q.mouse.down()
    for i in range(1, 11): q.mouse.move(r[0] + 2 + (r[2] * frac - 2) * i / 10, r[1]); time.sleep(0.016)
    q.mouse.up(); time.sleep(0.1); q.keyboard.press('Escape'); time.sleep(0.1)


def timed(q, y, x0, segs):  # one stroke along y: each (x, v, dt) goes on to x at v paper pixels a second, moves dt seconds apart, each with its own time
    cdp = q.context.new_cdp_session(q); t0 = time.time(); t = 0; x = x0
    def ev(typ, extra={}):
        X, Y = scr(q, x, y); cdp.send('Input.dispatchMouseEvent', dict({'type': typ, 'x': X, 'y': Y, 'button': 'left', 'buttons': 1, 'timestamp': t0 + t}, **extra))
    ev('mousePressed', {'clickCount': 1})
    for x1, v, dt in segs:
        while x < x1: x = min(x1, x + v * dt); t += dt; ev('mouseMoved')
    ev('mouseReleased', {'clickCount': 1}); cdp.detach(); time.sleep(0.15)


def f_speed_lift(q):  # owner 5 Dec: "when a brush's speed becomes so much that pressure becomes 0, the brush doesn't touch the paper again with the same stroke, even if it slows down";
    # owner 5 Dec (A): it lifts once the finger passes "Lowest reached at", whatever the lowest pressure is set to (here slid to about a third)
    plain(q); tap(q, 'color-6'); slide(q, 'low', 0.3); top = q.evaluate("()=>__cb.speedCurve().to") * 1.3   # past the lowest, read from his settings
    timed(q, 100, 20, [(120, 550, 0.016), (560, top, 0.008), (780, 550, 0.016)])                           # slow, a flick past the lowest, slow again to the end
    before = lum(shown(q, 70, 100)); after = [round(lum(shown(q, x, 100))) for x in range(640, 781, 20)]
    report(before < 200 and min(after) > 245, 'speed_lift a flick past the lowest lifts the brush for the rest of the stroke',
           'slow start %d; slowed down again after the flick %s' % (before, after))


def f_speed_stairs(q):  # owner 5 Dec: pressure in stairs a finger can hold between the drop's start and the lowest, all equal wide (his settings: 6 stairs, none wider, no flat part)
    c = q.evaluate("()=>__cb.speedCurve()")
    v = [c['from'] + (c['to'] - c['from']) * k / 600 for k in range(601)]; p = q.evaluate("(vs)=>vs.map(v=>__cb.pressureAt(v))", v)
    d = [abs(b - a) for a, b in zip(p, p[1:])]                                   # how much the pressure changes from one speed to the next
    flats = [round(v[i]) for i in range(1, len(d) - 1) if d[i] < d[i - 1] and d[i] <= d[i + 1] and d[i] < max(d) / 20]  # the middle of each flat stretch between climbs
    gaps = [b - a for a, b in zip(flats, flats[1:])] or [0, 99999]
    report(c['steps'] == 6 and len(flats) == c['steps'] - 1 and max(gaps) - min(gaps) <= 2 * (c['to'] - c['from']) / 600 and p[-1] == c['low'],
           'speed_stairs his stairs, all equal wide', 'settings %s; flattest speeds between climbs %s' % (c, flats))


def f_speed_reset(q):  # owner 5 Dec: his settings hardcoded, and a "return to default" button
    start = q.evaluate("()=>__cb.speedCurve()"); slide(q, 'from', 0.9); moved = q.evaluate("()=>__cb.speedCurve()")
    tap(q, 'speed-reset'); time.sleep(0.1); q.keyboard.press('Escape'); back = q.evaluate("()=>__cb.speedCurve()")
    reload(q); kept = q.evaluate("()=>__cb.speedCurve()")
    report(start == {'from': 1700, 'to': 10100, 'low': 0, 'ease': 1, 'steps': 6} and moved != start and back == start and kept == start,
           'speed_reset his settings by default; Return to default brings them back, after reload too', 'start %s, slid %s, after the button %s, after reload %s' % (start, moved['from'], back, kept))


FLOWS.update({'speed_lift': f_speed_lift, 'speed_stairs': f_speed_stairs, 'speed_reset': f_speed_reset})

# SECTION: OUTLINE -- outline pictures (owner 3 Dec): one button going round three modes, each read from what a stroke or a tap paints
def outline_page(q):  # as he does: the pictures button, the first folder, its first picture
    tap(q, 'pages'); q.click('#pages .card.folder >> nth=0'); q.click('#pages .card[data-id^="page-"]:not([data-id="page-import"]) >> nth=0')
    q.wait_for_function("()=>__cb.outline().id && document.getElementById('pages').classList.contains('hide')")

def two_areas(q):  # a row on the test paper where one area meets a line and another area behind it: (area A's middle, a line pixel, area B's middle, y), full-paper points
    at = q.evaluate("""()=>{for(let y=20;y<__cb.CH-20;y+=6){let run=[];for(let x=0;x<__cb.CW;x++){const a=__cb.area(x,y);
      if(run.length&&run[run.length-1][0]===a)run[run.length-1][2]=x;else run.push([a,x,x]);}
      for(let i=0;i+2<run.length;i++){const[A,a0,a1]=run[i],[L,l0,l1]=run[i+1],[B,b0,b1]=run[i+2];
        if(A>0&&L===0&&B>0&&A!==B&&a1-a0>=60&&b1-b0>=60&&l1-l0<=12)return[(a0+a1)>>1,(l0+l1)>>1,(b0+b1)>>1,y];}}return null}""")
    return at and [at[0] + q.ox, at[1] + q.ox, at[2] + q.ox, at[3] + q.oy]

def painted(q, x, y): return sum(abs(a - b) for a, b in zip(shown(q, x, y), q.evaluate("()=>__cb.paper"))) > 60  # full-paper point

def undone(q, xa, xb, y):  # undo, and wait until both areas show bare paper again
    tap(q, 'undo'); q.wait_for_function("""([a,b,y])=>[a,b].every((x)=>{const c=S(x,y),p=__cb.paper;return Math.abs(c[0]-p[0])+Math.abs(c[1]-p[1])+Math.abs(c[2]-p[2])<=60})""", arg=[xa, xb, y], timeout=5000)

def set_mode(q, m):
    for _ in range(3):
        if q.evaluate("()=>__cb.outline().mode") == m: return
        hold(q, 'pages', 1); time.sleep(0.05)  # owner 3 Dec: holding the star page goes round the modes, as a bucket goes round its amounts

def f_outline_modes(q):  # owner 3 Dec: one button going round three: paint anywhere with the lines kept on top; a stroke stays in its area; fill the area (at the chosen brush size)
    plain(q); tap(q, 'color-1'); outline_page(q); at = two_areas(q)
    if not at: report(False, 'outline: a row with two areas on the test paper', 'none found'); return
    xa, xl, xb, y = at; order = []
    pic = "()=>{const c=document.querySelector('[data-id=\"pages\"] canvas');return c.toDataURL().length+':'+c.toDataURL().slice(-40)}"; pics, opened = [], []
    for _ in range(3):  # owner 3 Dec: "only one is needed, the star one. pressing it as one presses the buckets, rotates through the 3 states", each shown by its own picture
        hold(q, 'pages', 1); time.sleep(0.05); order.append(q.evaluate("()=>__cb.outline().mode")); pics.append(q.evaluate(pic)); opened.append(q.evaluate("()=>!document.getElementById('pages').classList.contains('hide')"))
    k = order.index('free') if 'free' in order else 0
    report(order[k:] + order[:k] == ['free', 'lock', 'bucket'] and len(set(pics)) == 3 and not any(opened) and not q.evaluate("(id)=>__cb.btn(id)", 'fillmode'),
           'outline: holding the star page goes round paint anywhere, stay in the area, fill, each its own picture; one button', 'modes after each hold %s, pictures differ %s, pictures opened %s' % (order, len(set(pics)) == 3, opened))
    line_on_top = "([x,y])=>document.getElementById('lines').getContext('2d').getImageData(x-%d,y-%d,1,1).data[3]" % (q.ox, q.oy)
    set_mode(q, 'free'); drag(q, [(xa, y), (xb, y)])
    report(painted(q, xa, y) and painted(q, xb, y) and q.evaluate(line_on_top, [xl, y]) == 255, 'outline, paint anywhere: a stroke crosses the line, the line stays on top',
           'start area painted %s, other area painted %s, line shown %s' % (painted(q, xa, y), painted(q, xb, y), q.evaluate(line_on_top, [xl, y])))
    undone(q, xa, xb, y)
    set_mode(q, 'lock'); drag(q, [(xa, y), (xb, y)])
    report(painted(q, xa, y) and not painted(q, xb, y), 'outline, stay in the area: a stroke paints only the area it starts in',
           'start area painted %s, other area painted %s' % (painted(q, xa, y), painted(q, xb, y)))
    undone(q, xa, xb, y)
    tap(q, 'size-1'); chosen = q.evaluate("()=>__cb.size()"); set_mode(q, 'bucket')
    q.evaluate("()=>{window.FILL=[];const look=()=>{if(__cb.outline().filling)FILL.push(Math.round(__cb.size()));else if(FILL.length)return;requestAnimationFrame(look)};look()}")  # the brush size every frame while it fills (the page is busy painting, so it is read from inside)
    q.mouse.click(*scr(q, xa, y)); q.wait_for_function("()=>FILL.length&&!__cb.outline().filling", timeout=10000); sizes = set(q.evaluate("()=>FILL"))
    area = lambda x, y: q.evaluate("([x,y])=>__cb.area(x,y)", [x - q.ox, y - q.oy])
    pts = q.evaluate("([A,B,ox,oy])=>{const a=[],b=[];for(let y=0;y<__cb.CH;y+=5)for(let x=0;x<__cb.CW;x+=5){const k=__cb.area(x,y);if(k===A)a.push([x+ox,y+oy]);else if(k===B)b.push([x+ox,y+oy]);}return[a,b]}",
                     [area(xa, y), area(xb, y), q.ox, q.oy])
    cover = sum(painted(q, *c) for c in pts[0]) / max(1, len(pts[0])); spill = sum(painted(q, *c) for c in pts[1])
    report(cover >= 0.97 and spill == 0 and sizes == {round(chosen)}, 'outline, fill: a tap fills its whole area at the chosen size, nothing outside',
           'area covered %.0f%%, painted in the other area %d, brush sizes while filling %s (chosen %d)' % (cover * 100, spill, sorted(sizes), chosen))
    # owner 4 Dec: "your color fill strokes are too regular and parallel ... continuous zig zag motions, that are also a bit irregular, not a mechanical zig zag with always same corner radius and line curve (curve, not straight zig zag lines)"
    f = q.evaluate("()=>__cb.lastFill"); P = f['path']
    import math
    head = [math.atan2(P[i + 1][1] - P[i][1], P[i + 1][0] - P[i][0]) for i in range(len(P) - 1)]
    turn = [abs((h2 - h1 + math.pi) % (2 * math.pi) - math.pi) for h1, h2 in zip(head, head[1:])]  # how sharply it turns at each step of the hand
    straight = max((sum(1 for _ in g) for k, g in __import__('itertools').groupby(t < 0.0035 for t in turn) if k), default=0)  # the longest run of steps on a straight line
    corners, run = [], 0
    for t in turn:  # each turn's tightness: how many steps it takes to come round
        if t > 0.05: run += 1
        elif run: corners.append(run); run = 0
    step = sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(P, P[1:])) / (len(P) - 1); round_turn = step / (f['gap'] / 2)  # a smooth U-turn as wide as a band turns this much a step
    report(f['strokes'] == 1 and max(turn) < 2 * round_turn and straight < 20 and len(set(corners)) > 3, 'outline, fill: one continuous zigzag, curved, its turns all different',
           'strokes %d, sharpest turn %.2f rad per step (a round U-turn %.2f), longest straight run %d steps, turn lengths %s' % (f['strokes'], max(turn), round_turn, straight, sorted(set(corners))[:12]))
FLOWS['outline_modes'] = f_outline_modes
PAPER['outline_modes'] = ('400x250', (600, 375))  # the middle of the paper, where a picture's areas are

def paper_shown(q):  # the paper's part on screen: its box minus what is cut off, and the room between the tools and the palette column
    return q.evaluate("""()=>{const e=document.getElementById('paper'),r=e.getBoundingClientRect(),c=getComputedStyle(e).clipPath,m=/inset\\(([^)]*)\\)/.exec(c),v=m?m[1].split(' ').map(parseFloat):[0],t=v[0],rt=v[1]??t,b=v[2]??t,l=v[3]??rt,
      g=parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--g')),L=document.getElementById('right').getBoundingClientRect().right,R=document.getElementById('bottom').getBoundingClientRect().left;
      return {x:r.left+l,y:r.top+t,w:r.width-l-rt,h:r.height-t-b,room:[L,R],g,H:innerHeight}}""")

def f_paper_a4(q):  # owner 3 Dec: the paper is A4 (297 by 210 mm) on every screen, as big as the screen allows; the tools open from one button, so no column on the left
    bad = []
    for w, h in ((1920, 1200), (1920, 1080), (1536, 864), (1366, 768), (1280, 800), (1440, 960)):
        q.set_viewport_size({'width': w, 'height': h}); time.sleep(0.3); r = paper_shown(q)
        a4 = abs(r['w'] / r['h'] - 297 / 210) < 0.005; fills = r['h'] >= r['H'] - 3 * r['g'] or r['w'] >= r['room'][1] - r['room'][0] - 3 * r['g']
        if not (a4 and fills): bad.append('%dx%d: paper %dx%d, room %d wide %d high' % (w, h, r['w'], r['h'], r['room'][1] - r['room'][0], r['H']))
    q.set_viewport_size({'width': 1280, 'height': 800}); time.sleep(0.3)
    report(not bad, 'paper: A4, as big as each screen allows', '%d screens wrong: %s' % (len(bad), bad))
    tap(q, 'tools'); shown = q.evaluate("()=>[...document.querySelectorAll('#tools .btn')].filter(b=>b.getBoundingClientRect().width).length")
    drawn = q.evaluate("()=>[...document.querySelectorAll('#tools .btn')].every(b=>b.querySelector('canvas').width>=b.getBoundingClientRect().width*0.9)")  # owner 3 Dec 18:51: the tools showed as plain squares
    report(drawn, 'tools: the opened tools show their pictures at their size', 'every tool drawn at its size %s' % drawn)
    tap(q, 'tool-watercolor' if q.evaluate("()=>__cb.btn('tool-watercolor')") else q.evaluate("()=>document.querySelectorAll('#tools .btn')[1].dataset.id"))
    after = q.evaluate("()=>[[...document.querySelectorAll('#tools .btn')].filter(b=>b.getBoundingClientRect().width).length, !document.getElementById('pop').classList.contains('hide')]")
    pop = q.evaluate("()=>{const t=document.querySelector('[data-id=\"tools\"]').getBoundingClientRect(),p=document.querySelector('.popbox').getBoundingClientRect(),w=Math.min(...[...document.querySelectorAll('#pop .btn')].map(b=>b.getBoundingClientRect().width)),B=parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--b'));return [p.left>=t.right, Math.abs((p.top+p.bottom)/2-(t.top+t.bottom)/2)<p.height/2+1||p.top<=t.top, w>=B]}")
    report(all(pop), 'tools: its brushes open beside the tools button, each at least a button big (owner 3 Dec 18:51: small and in the wrong place)', 'right of the button %s (owner 5 Dec: the buttons left of the paper), level with it %s, big enough %s' % tuple(pop))
    report(shown > 1 and after == [0, True], 'tools: one button opens them; choosing one closes them and opens its brushes',
           'tools shown after the tap %d; after choosing: tools shown %d, brushes open %s' % (shown, after[0], after[1]))
FLOWS['paper_a4'] = f_paper_a4
PAPER['paper_a4'] = ('1414x1000', (0, 0))  # the paper he paints on

def f_outline_page_paper(q):  # owner 3 Dec: a page whose lines touch its edge gets a paper shaped like the page, as big as it can be; a page whose lines do not becomes one with the standard paper
    seen = {}
    for cat, k in [(c, k) for c in ('nature', 'pets') for k in range(8)]:  # nature: mostly pictures to their edge; pets: mostly pictures inside the page
        tap(q, 'pages'); q.click('[data-id="pagecat-%s"]' % cat); q.click('#pages .card[data-id^="page-"]:not([data-id="page-import"]) >> nth=%d' % k)
        q.wait_for_function("()=>__cb.outline().id && document.getElementById('pages').classList.contains('hide')"); time.sleep(0.1)
        o = q.evaluate("()=>__cb.outline()"); kind = 'edge' if o['frame'] else 'inside'
        if kind in seen: continue
        r = paper_shown(q)
        if o['frame']:
            f = o['frame']; aspect = abs(r['w'] / r['h'] - f[2] / f[3]) / (f[2] / f[3])
            fills = r['h'] >= r['H'] - 3 * r['g'] or r['w'] >= r['room'][1] - r['room'][0] - 3 * r['g']
            seen[kind] = (aspect < 0.01 and fills, '%s: paper %dx%d on screen, page %dx%d, fills the room %s' % (o['id'], r['w'], r['h'], f[2], f[3], fills))
        else:
            reaches = q.evaluate("""()=>{const W=__cb.CW,H=__cb.CH,A=__cb.area(2,2);if(!A)return false;for(let y=1;y<H-1;y+=2)for(let x=1;x<W-1;x++)if(__cb.area(x,y)===A&&(!__cb.area(x+1,y)||!__cb.area(x,y+1)))return true;return false}""")
            seen[kind] = (abs(r['w'] / r['h'] - 297 / 210) < 0.01 and reaches,  # A4: 297 by 210 mm
                          '%s: paper %dx%d on screen, the paper round the page reaches its lines %s' % (o['id'], r['w'], r['h'], reaches))
        if len(seen) == 2: break
    for kind, name in (('edge', 'outline: a page touching its edge is the paper, as big as it fits'), ('inside', 'outline: a page not touching its edge is one with the paper')):
        ok, what = seen.get(kind, (False, 'no such page among the first 8 of nature and pets'))
        report(ok, name, what)
FLOWS['outline_page_paper'] = f_outline_page_paper
PAPER['outline_page_paper'] = ('1414x1000', (0, 0))  # the paper he paints on

# SECTION: WHOLE GAME -- one run in the order the child meets the game: painting, drawing tools, brush popup, buckets, palettes, picker, undo, stickers, guide, canvas, gallery, delete
# Every other flow is a short separate test of how a tool looks or behaves, each on its own fresh paper, run at the same time as this one (owner 25 Nov).
STORY = ['two_fingers', 'start_outside', 'brush_set', 'cascading_menu', 'sizes',                                    # painting on the paper, his tools and brushes, sizes
         'bucket', 'load', 'keep_amount', 'pot_selected', 'pot_on_top', 'pot_ring_inside', 'pots_bw', 'pots_bw_first', 'canvas_bigger', 'buttons_apart',  # the colour buckets
         'palettes', 'pal_stripes', 'pal_dividers', 'pal_order', 'pal_spectrum', 'pal_keep_colours',  # the palette popup
         'picker', 'picker_shows', 'picker_touch',                                                     # the colour picker
         'undo', 'ctrl_z', 'stickers', 'guide_place', 'guide_menu', 'pal_picture_only', 'esc',  # undo, stickers, guide picture, canvases
         'gallery', 'gallery_guide_hidden', 'delete', 'delete_elsewhere', 'speed_settings']            # the gallery, deleting, keeping pictures, his speed settings
STEPS = {n: FLOWS.pop(n) for n in STORY}

def new_page(q):  # between parts, as he would: leave any popup or view (Esc), back to the Basic palette, and a new page
    q.keyboard.press('Escape'); time.sleep(0.1); tap(q, q.evaluate("()=>__cb.toolId(__cb.tools()[0][0])"))  # the drawing tool the game starts with
    q.keyboard.press('Escape'); time.sleep(0.1)  # the menu stays open on the tool's brushes (cascading menu, owner 3 Dec): leave it
    if q.evaluate("()=>__cb.st.palette") != q.evaluate("()=>__cb.palIndex('Basic')"):
        tap(q, 'palette'); time.sleep(0.3); tap(q, 'pal-%d' % q.evaluate("()=>__cb.palIndex('Basic')")); time.sleep(0.1)
    tap(q, 'new'); time.sleep(0.5)

def f_whole_game(q):
    for k, n in enumerate(STORY):
        t0 = time.time()
        if k: new_page(q)
        try: STEPS[n](q)
        except Exception as e: report(False, n, 'error: %s' % str(e).splitlines()[0])
        print('TIME   %-42s %.1f s' % (n, time.time() - t0))
FLOWS = {'whole_game': f_whole_game, **FLOWS}
KC_FLOWS = {n: FLOWS.pop(n) for n in [n for n in FLOWS if n.startswith('kc_')]}  # the tools page's tests time out together (Task list): run by name until they are faster
PAPER['whole_game'] = ('1414x1000', (0, 0))  # the paper he paints on
