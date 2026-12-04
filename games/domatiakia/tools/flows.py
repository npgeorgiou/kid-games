# Flow tests for Δωματιάκια: what the owner does, in the running game, through the screen only (drags and taps with the mouse).
# The page is only read (window.__dm: where things are drawn, what the room holds). Each step prints PASS or FAIL, its name, and what was seen.
# Two flows: the whole game in its own order (game logic only), and a seeded random play that checks the placement rules after every move.
import json, pathlib, random, sys, time
from playwright.sync_api import sync_playwright
GAME = pathlib.Path(__file__).resolve().parent.parent / 'domatiakia.html'
ARGS = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader']   # WebGL on machines without a graphics card
NOW = ['']
def report(ok, name, seen): print('%-4s [%s] %-44s %s' % ('PASS' if ok else 'FAIL', NOW[0], name, seen))

# SECTION: HELPERS -- the page, the shelf, drags, what the room holds
HIS_SCREEN = {'width': 1920, 'height': 980}  # the page's size on his screen (his screenshots, 3 Dec)
def open_page(b, his_size=False, effects=False, speed=8):  # his screen size; every screen effect on with his look settings (the game's defaults)
    ctx = b.new_context(viewport=HIS_SCREEN if his_size else {'width': 1280, 'height': 800}, accept_downloads=True, has_touch=True)
    q = ctx.new_page(); q.goto(GAME.as_uri() + '?speed=%d' % speed + ('' if effects else '&effects=off')); q.wait_for_function("()=>window.__dm&&__dm.ready", timeout=120000); return q   # loading is slow with many pages at once
def items(q): return q.evaluate("()=>__dm.items()")
def item(q, id): return next((i for i in items(q) if i['id'] == id), None)
def builder(q): return q.evaluate("()=>DATA.builder")
def cat(q, id): return q.evaluate("(id)=>DATA.items.find(e=>e.id===id)", id)
def scr(q, p): return q.evaluate("(p)=>__dm.screenOf(p[0],p[1],p[2])", p)
def settle(q, cond="()=>true"): q.wait_for_function(cond, timeout=8000, polling=20); q.wait_for_timeout(60)
def shelf_icon(q, id):  # open the item's group and page on the shelf, as he would, and return the icon's middle
    group = q.evaluate("(id)=>groupOf(DATA.items.find(e=>e.id===id).room)", id)
    q.click('#groups button[data-group="%s"]' % group)
    g, el = q.query_selector('#grid').bounding_box(), q.query_selector('#grid img[data-id="%s"]' % id)
    for _ in range(40):  # scroll the shelf with the finger (wheel) until the picture is fully in view
        r = el.bounding_box()
        if r['y'] >= g['y'] and r['y'] + r['height'] <= g['y'] + g['height']: break
        q.mouse.move(g['x'] + g['width'] / 2, g['y'] + g['height'] / 2); q.mouse.wheel(0, 120 if r['y'] > g['y'] else -120); q.wait_for_timeout(30)
    return (r['x'] + r['width'] / 2, r['y'] + r['height'] / 2)
def drag(q, a, b, steps=14):  # a finger drag: press, move in small steps, let go
    q.mouse.move(*a); q.mouse.down()
    for k in range(1, steps + 1): q.mouse.move(a[0] + (b[0] - a[0]) * k / steps, a[1] + (b[1] - a[1]) * k / steps)
    q.mouse.up()
def place(q, id, world):  # drag a new item from the shelf so its base lands on a point of the room (the finger holds the item's base)
    drag(q, shelf_icon(q, id), scr(q, world)); q.wait_for_timeout(250)
def grab_point(q, it):  # a point on the item itself: its base moved a little up into it
    p = it['pos']; return scr(q, [p['x'], p['y'] + min(0.3, cat(q, it['id'])['height'] / 2), p['z']])
def finger(q, a, b, steps=16):  # a real finger stroke, as his touchscreen sends it: many close moves
    cdp = q.context.new_cdp_session(q); t = lambda kind, pts: cdp.send('Input.dispatchTouchEvent', {'type': kind, 'touchPoints': pts})
    t('touchStart', [{'x': a[0], 'y': a[1]}])
    for k in range(1, steps + 1): t('touchMove', [{'x': a[0] + (b[0] - a[0]) * k / steps, 'y': a[1] + (b[1] - a[1]) * k / steps}]); q.wait_for_timeout(16)
    t('touchEnd', []); q.wait_for_timeout(250); cdp.detach()
def tap_item(q, it): p = grab_point(q, it); q.mouse.click(*p); q.wait_for_timeout(150)
def tap(q, sel): q.click(sel); q.wait_for_timeout(200)
def light(q, name):  # press the light button until it shows that light, as he would
    for _ in range(3):
        if q.get_attribute('#b-light', 'data-light') == name: return
        tap(q, '#b-light')
def hold(q, el):  # a finger pressed and held on an element for the game's own hold time, then lifted
    r = el.bounding_box(); x, y = r['x'] + r['width'] / 2, r['y'] + r['height'] / 2; ms = q.evaluate("()=>HOLD_MS")
    cdp = q.context.new_cdp_session(q); cdp.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [{'x': x, 'y': y}]})
    q.wait_for_timeout(ms / 8 + 150); cdp.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []}); q.wait_for_timeout(150); cdp.detach()

# SECTION: RULES -- what the room must always hold (pack builder rules, read from the game's own data)
def footprint(c, r):
    import math; a = math.radians(r); w, d = c['footprint'][0] / 2, c['footprint'][1] / 2
    return abs(w * math.cos(a)) + abs(d * math.sin(a)), abs(w * math.sin(a)) + abs(d * math.cos(a))
def rule_breaks(q):  # floor things never overlap (rugs may), everything stays in the room, things on tops stay on their top
    its, bad, cats = items(q), [], {}
    for i in its: cats[i['id']] = cats.get(i['id']) or cat(q, i['id'])
    floor = [i for i in its if i['at'] == 'floor' and cats[i['id']]['placement'] != 'Rug']
    for k, a in enumerate(floor):
        ha = footprint(cats[a['id']], a['r']); pa = a['pos']
        if pa['x'] - ha[0] < 0.08 or pa['z'] - ha[1] < 0.08 or pa['x'] + ha[0] > 4.001 or pa['z'] + ha[1] > 4.001: bad.append('%s out of the room' % a['id'])
        for b2 in floor[k + 1:]:
            hb = footprint(cats[b2['id']], b2['r']); pb = b2['pos']
            if abs(pa['x'] - pb['x']) < ha[0] + hb[0] - 0.002 and abs(pa['z'] - pb['z']) < ha[1] + hb[1] - 0.002: bad.append('%s overlaps %s' % (a['id'], b2['id']))
    for i in its:
        if i['at'] == 'wall' and not (0.3 - 1e-6 <= i['pos']['y'] <= 2.4 + 1e-6): bad.append('%s hangs at %.2f m' % (i['id'], i['pos']['y']))
    return bad

# SECTION: FLOWS
def f_whole_game(q):
    B = builder(q)
    # owner 3 Dec: all items of the pack on the shelf, but no ceiling lamps (the room has no ceiling)
    n = q.evaluate("()=>DATA.items.length"); ceil = q.evaluate("()=>DATA.items.filter(e=>e.placement==='Ceiling').length")
    report(n == 288 and ceil == 0, 'all items, no ceiling items', '%d items, %d ceiling' % (n, ceil))
    # owner 3 Dec: "make sidebar scrollable, remove up/down arrows": the whole group is on one scrolling shelf, no arrows
    q.click('#groups button[data-group="Kitchen"]'); shown = q.evaluate("()=>document.querySelectorAll('#grid img').length")
    want = q.evaluate("()=>DATA.items.filter(e=>e.room==='Kitchen').length"); arrows = q.query_selector('#up') or q.query_selector('#down')
    g = q.query_selector('#grid').bounding_box(); mid = (g['x'] + g['width'] / 2, g['y'] + g['height'] * 0.7)
    finger(q, mid, (mid[0], mid[1] - 200)); scrolled = q.evaluate("()=>document.querySelector('#grid').scrollTop") > 0
    report(shown == want and not arrows and scrolled and not items(q), 'the shelf scrolls with a finger, no arrows', (shown, want, bool(arrows), scrolled, len(items(q))))
    # and a finger moving sideways out of the scrolled shelf still carries an item into the room (a floor item, so the floor takes it)
    fl = q.evaluate("()=>DATA.items.filter(e=>e.room==='Kitchen'&&e.placement==='Floor').map(e=>e.id)")
    pic = next(e for e in q.query_selector_all('#grid img') if e.get_attribute('data-id') in fl and e.bounding_box()['y'] > g['y'] and e.bounding_box()['y'] + e.bounding_box()['height'] < g['y'] + g['height'])
    r = pic.bounding_box(); finger(q, (r['x'] + r['width'] / 2, r['y'] + r['height'] / 2), scr(q, [1.0, 0, 3.0])); got = [i['id'] for i in items(q)]
    report(got == [pic.get_attribute('data-id')], 'a finger drags an item out of the scrolled shelf', got)
    drag(q, grab_point(q, items(q)[0]), (g['x'] + g['width'] / 2, g['y'] + g['height'] / 2)); q.wait_for_timeout(300)   # taken away: back onto the shelf
    # owner 4 Dec: "couch and bin button, remove them"
    report(not q.query_selector('#b-all') and not q.query_selector('#b-clear') and not items(q), 'no couch or bin button', len(items(q)))
    # owner 3 Dec: "remove the auto-placement on click, only dragging": a tap on a shelf picture adds nothing
    q.mouse.click(*shelf_icon(q, 'CI_Kitchen_Kettle')); q.wait_for_timeout(250)
    report(len(items(q)) == 0, 'a tap on the shelf adds nothing', [i['id'] for i in items(q)])
    # owner 3 Dec: "I still see items appear on click ... big items like a fridge don't disappear on Clear ... can't drag them":
    # a finger held still on a shelf picture (long enough for the item to load), then lifted, leaves nothing drawn in the room
    finger(q, shelf_icon(q, 'CI_Kitchen_Fridge_Retro'), shelf_icon(q, 'CI_Kitchen_Fridge_Retro'), steps=40)
    report(q.evaluate("()=>__dm.drawnItems()") == 0 and not items(q), 'a held tap on the shelf draws nothing', q.evaluate("()=>__dm.drawnItems()"))
    # a table from the shelf to the floor: it stands on the floor, on the pack's 0.25 m grid
    place(q, 'CI_Kitchen_Table', [2.0, 0, 2.6]); t = item(q, 'CI_Kitchen_Table')
    c = cat(q, 'CI_Kitchen_Table'); h = footprint(c, t['r']) if t else (0, 0)
    on_grid = t and abs(((t['pos']['x'] - h[0] - 0.087) / B['GRID']) - round((t['pos']['x'] - h[0] - 0.087) / B['GRID'])) < 1e-6
    report(bool(t) and t['at'] == 'floor' and on_grid, 'table on the floor, on the grid', t and t['pos'])
    # a kettle onto the table's top: it stands on the table, at the catalog's top height
    top = q.evaluate("(u)=>__dm.topOf(u,0)", t['uid']); place(q, 'CI_Kitchen_Kettle', top); k = item(q, 'CI_Kitchen_Kettle')
    report(bool(k) and k['on'] == 'CI_Kitchen_Table' and abs(k['pos']['y'] - c['surfaces'][0]['height']) < 1e-6, 'kettle on the table top', k and (k['at'], k['on'], k['pos']['y']))
    # a tap on the table turns it a quarter turn (pack: 90 degrees) and the kettle turns with it
    tap_item(q, item(q, 'CI_Kitchen_Table')); t2, k2 = item(q, 'CI_Kitchen_Table'), item(q, 'CI_Kitchen_Kettle')
    report(t2['r'] % 360 == (t['r'] + B['TURN']) % 360 and k2['on'] == 'CI_Kitchen_Table' and k2['pos']['r'] % 360 == (k['pos']['r'] + B['TURN']) % 360, 'tap turns the table, kettle with it', (t2['r'], k2['pos']['r']))
    # a wall clock onto the back wall: it hangs on the wall, between the pack's lowest and highest wall heights
    place(q, 'CI_Kitchen_WallClock', [1.2, 1.6, 0.087]); w = item(q, 'CI_Kitchen_WallClock')
    report(bool(w) and w['at'] == 'wall' and B['WALL_MIN'] <= w['pos']['y'] <= B['WALL_MAX'], 'clock on the wall', w and (w['at'], w['wall'], w['pos']['y']))
    # a cabinet let go against a wall stands against it; owner 4 Dec (rule changed from "a wall-backed item turns its back to a wall within
    # 0.3 m"): "handled like any other object": it keeps its turn and stands on the grid laid from the wall
    cb = cat(q, 'CI_Kitchen_Base_0p6m'); place(q, 'CI_Kitchen_Base_0p6m', [3.4, 0, 0.087 + cb['footprint'][1] / 2 + 0.05]); b = item(q, 'CI_Kitchen_Base_0p6m')
    report(bool(b) and b['r'] % 360 == 0 and abs(b['pos']['z'] - (0.087 + cb['footprint'][1] / 2)) < 1e-6, 'cabinet flush to the wall', b and (b['r'], b['pos']['z']))
    # a stool let go on the table's spot lands next to it, not in it
    tt = item(q, 'CI_Kitchen_Table'); place(q, 'CI_Kitchen_Stool', [tt['pos']['x'], 0, tt['pos']['z']]); s = item(q, 'CI_Kitchen_Stool')
    report(bool(s) and not rule_breaks(q), 'stool on a taken spot lands at a free one', s and (s['pos'], rule_breaks(q)))
    # owner 3 Dec: "no way to put these bottles on the chair ... make an experiment first, with that stool": the Stool's seat is a top (game's
    # own, measured from the model's flat seat), so the bottles stand on it
    place(q, 'CI_Bathroom_Bottle_Set', q.evaluate("(u)=>__dm.topOf(u,0)", s['uid'])); bt = item(q, 'CI_Bathroom_Bottle_Set')
    report(bool(bt) and bt['on'] == 'CI_Kitchen_Stool', 'bottles on the stool', bt and (bt['at'], bt['on']))
    # owner 4 Dec: "stool seat is ok, apply it to other relevant surfaces too": a chair's seat is a top too, so a cup stands on it
    place(q, 'CI_Kitchen_Chair', [3.0, 0, 3.0]); ch = item(q, 'CI_Kitchen_Chair')
    seat = ch and q.evaluate("(u)=>__dm.topOf(u,0)", ch['uid']); place(q, 'CI_Cafe_Cup_Saucer', seat) if seat else None; cup = item(q, 'CI_Cafe_Cup_Saucer')
    report(bool(cup) and cup['on'] == 'CI_Kitchen_Chair', 'a cup on the chair', cup and (cup['at'], cup['on']))
    # owner 4 Dec: "i cant put the ball on top of any of these": a small floor thing (the ball) goes onto a seat it fits, a pouf's
    place(q, 'CI_Living_Pouf', [3.2, 0, 1.6]); pf = item(q, 'CI_Living_Pouf')
    place(q, 'CI_Kids_Ball', q.evaluate("(u)=>__dm.topOf(u,0)", pf['uid'])) if pf else None; ball = item(q, 'CI_Kids_Ball')
    report(bool(ball) and ball['on'] == 'CI_Living_Pouf', 'the ball on the pouf', ball and (ball['at'], ball['on'], pf and pf['pos']))
    # the kettle dragged onto the shelf goes back to the pile
    k = item(q, 'CI_Kitchen_Kettle'); r = q.query_selector('#grid').bounding_box(); drag(q, grab_point(q, k), (r['x'] + r['width'] / 2, r['y'] + r['height'] / 2)); q.wait_for_timeout(300)
    report(item(q, 'CI_Kitchen_Kettle') is None, 'kettle back to the pile', [i['id'] for i in items(q)])
    # undo brings the kettle back, redo takes it away again
    tap(q, '#b-undo'); back = item(q, 'CI_Kitchen_Kettle'); tap(q, '#b-redo'); gone = item(q, 'CI_Kitchen_Kettle') is None
    report(back is not None and back['on'] == 'CI_Kitchen_Table' and gone, 'undo and redo', (back and back['on'], gone))
    # themes, wall and floor finishes, lighting presets: the room takes the one he picks
    # owner 3 Dec: "make tapping on walls and floors rotate through their variations, and remove these options from the top bar"
    walls, floors_all = q.evaluate("()=>DATA.wallFinishes"), q.evaluate("()=>DATA.floorFinishes"); lk0 = q.evaluate("()=>__dm.look()")
    themes = q.evaluate("()=>Object.keys(DATA.themes)"); want_t = themes[(themes.index(lk0['theme']) + 1) % len(themes)]
    tap(q, '#b-theme'); q.mouse.click(*scr(q, [0.5, 2.2, 0.09])); q.wait_for_timeout(300); q.mouse.click(*scr(q, [0.6, 0, 3.4])); q.wait_for_timeout(300)
    lk = q.evaluate("()=>__dm.look()"); floors = set(q.evaluate("()=>__dm.floorPieces()")); nxt = lambda l, v: l[(l.index(v) + 1) % len(l)]
    want_w, want_f = nxt(walls, lk0['wall']), nxt(floors_all, lk0['floor']); in_bar = q.query_selector('[id^="b-wall"],[id^="b-floor"]')
    report(lk['theme'] == want_t and lk['wall'] == want_w and floors == {'Floor_%s_2m' % want_f} and not in_bar, 'the paint pot, a tap on the wall or floor: each brings its next one', (lk, floors, bool(in_bar)))
    # lamps light the room at night only (pack: lamp level 0 by day); a floor lamp is a lamp
    place(q, 'CI_Living_Lamp_Floor', [3.2, 0, 3.0]); light(q, 'Night'); night = q.evaluate("()=>__dm.lampsOn()"); light(q, 'Day'); day = q.evaluate("()=>__dm.lampsOn()")
    report(len(night) > 0 and len(day) == 0, 'lamps on at night, off by day', (night, day))
    # owner 3 Dec: "make night less dark and evening less eveningy": their sun, sky light and sky colours are moved part of the way
    # (the game's TOWARD_DAY) from the pack's preset to its Day; the lamps keep the preset's level
    k, P, S = q.evaluate("()=>TOWARD_DAY"), q.evaluate("()=>DATA.presets"), q.evaluate("()=>OWNER_LOOK.sun"); seen = {}
    for n in ('Evening', 'Night'):
        light(q, n); seen[n] = q.evaluate("()=>__dm.sunIntensity()")
    want = {n: (P[n]['sun_intensity'] + (P['Day']['sun_intensity'] - P[n]['sun_intensity']) * k) * S for n in seen}
    report(0 < k < 1 and all(abs(seen[n] - want[n]) < 1e-6 for n in seen), 'evening and night moved towards day', (k, seen, want))
    light(q, 'Day')
    # owner 3 Dec: "these 3 the same button that rotates per click": one light button, each press the next light, showing it
    # (his yes: Evening's picture is a hand-drawn half sun sinking behind a line)
    steps = []
    for _ in range(3):
        tap(q, '#b-light'); steps.append((q.get_attribute('#b-light', 'data-light'), q.get_attribute('#b-light svg', 'data-icon')))
    lights = [n for n, _ in steps]; evening = dict(steps).get('Evening')
    report(lights == ['Evening', 'Night', 'Day'] and evening == 'hand/sunset' and len(q.query_selector_all('[id^="b-light"]')) == 1,
           'one light button: each press the next light', steps)
    # owner 3 Dec: "evening and night, the lamps have very excessive and unnatural light": each lamp's two lights are the pack's own
    # (its scene: the floor lamp's room light hangs at 1.36 m with energy 2, its shadow light at 1.34 m shines down in a 52.1 degree cone,
    # both fading by the square of the distance, the scene's attenuation 2)
    L = {l['kind']: l for l in q.evaluate("()=>__dm.lampLights('CI_Living_Lamp_Floor')")}; import math
    ok = abs(L['point']['y'] - 1.36) < 1e-3 and L['point']['energy'] == 2 and L['spot']['dirY'] < -0.99 and abs(math.degrees(L['spot']['angle']) - 52.1) < 0.1 and L['point']['decay'] == L['spot']['decay'] == 2
    report(ok, "the floor lamp's lights are the pack's", L)
    # owner 3 Dec: "add button to see library of saved rooms, where you can re-enter rooms" (his pick A: the floppy keeps the room, the folder
    # shows them); "you shouldnt be able to save the same room as 2 saves, each room gets its own save, new rooms get a new save";
    # "there is no way to start a new room"; "wtf is the sidebar and the topbar also at the saved games screen"
    snap = lambda: sorted((i['id'], i['at'], round(i['pos']['x'], 3), round(i['pos']['z'], 3)) for i in items(q))
    rooms = lambda: q.query_selector_all('#library .card[data-room]')
    before = snap(); tap(q, '#b-save'); tap(q, '#b-save'); tap(q, '#b-load'); once = len(rooms()) == 1
    bare = not q.is_visible('#bar') and not q.is_visible('#shelf')
    tap(q, '#library .newroom'); fresh = len(items(q)) == 0 and not q.is_visible('#library')
    place(q, 'CI_Kitchen_Stool', [1.0, 0, 1.0]); tap(q, '#b-save'); tap(q, '#b-load'); two = len(rooms()) == 2
    first = rooms()[0].bounding_box(); q.mouse.click(first['x'] + first['width'] / 2, first['y'] + first['height'] / 2); q.wait_for_timeout(600)
    back, shut = snap() == before, not q.is_visible('#library')
    report(once and bare and fresh and two and back and shut, 'saved rooms: one save per room, a new room, tap one to go back in, nothing else on that screen',
           (once, bare, fresh, two, back, shut))
    # owner 3 Dec: "pressing and holding on a room should give option to delete it, see other game delete icons" (the colouring book's bin:
    # a first press arms it, a second deletes)
    tap(q, '#b-load'); hold(q, rooms()[1]); bins = q.query_selector_all('#library .bin'); tap(q, '#library .bin'); armed = len(rooms()) == 2
    r = q.query_selector('#library .bin').bounding_box(); q.mouse.click(r['x'] + r['width'] / 2, r['y'] + r['height'] / 2); q.wait_for_timeout(300)   # it pulses: a finger just presses it
    left = len(rooms())
    report(len(bins) == 1 and armed and left == 1, 'saved rooms: hold one, its bin, two presses delete it', (len(bins), armed, left))
    tap(q, '#library .back'); shut = not q.is_visible('#library') and q.is_visible('#bar')
    report(shut, 'saved rooms: the back button goes back to the room', shut)
    # owner 4 Dec (rule changed from "a settings panel with sliders", 3 Dec): "these are the settings {...}, hardcode them and remove settings
    # button": the game has his look and no gear; his "walltops":0 is no light wall tops; (owner 4 Dec) "reduce saturation to 1"
    picks = {"sun":2,"sky":1.7,"lamp":1.4,"bounce":0.9,"corners":0.9,"softness":3.5,"exposure":0.7,"colour":1,"glow":0.02,"background":"Grey","walls":2,"plankWidth":2,"plankContrast":0.5,"outline":3,"tint":0.3}
    seen = q.evaluate("()=>({...OWNER_LOOK})"); gear = q.query_selector('#b-settings')
    report(seen == picks and gear is None, "the game has the owner's look, no settings button", (seen, gear))
    # owner 3 Dec: "Exit button with a check before leaving, as the other games have": the first press asks (the button shows a check) and
    # the game stays; unanswered, it goes back to the door; a second press while it asks leaves the game (the page starts again)
    icon = lambda: q.eval_on_selector('#b-exit svg', 'e=>e.dataset.icon'); wait = q.evaluate("()=>CONFIRM_MS/GAME_SPEED")
    door = icon(); tap(q, '#b-exit'); asks = icon(); stays = q.evaluate("()=>!!window.__dm"); q.wait_for_timeout(wait + 200); back = icon()
    q.evaluate("()=>{ window.__still_here=true; }"); tap(q, '#b-exit'); q.click('#b-exit'); q.wait_for_function("()=>window.__dm&&__dm.ready&&!window.__still_here", timeout=60000)   # a fresh load is slow with many pages at once
    report(door != asks and asks.endswith('checkmark') and stays and back == door, 'exit asks first, then leaves', (door, asks, back))

def f_random_play(q):  # seeded: items from random groups dropped at random spots, random taps; the rules hold after every move
    rnd = random.Random(7); ids = q.evaluate("()=>DATA.items.filter(e=>e.placement!=='Wall').map(e=>e.id)"); worst = []
    for m in range(14):
        if rnd.random() < 0.7 or not items(q): place(q, rnd.choice(ids), [rnd.uniform(0.3, 3.7), 0, rnd.uniform(0.3, 3.7)])
        else: tap_item(q, rnd.choice(items(q)))
        worst += rule_breaks(q)
    report(not worst, 'random play keeps the placement rules', '%d items, %s' % (len(items(q)), worst[:3]))

def f_group_buttons(q):  # short look test, owner 3 Dec: "as icons show 4 VERY REPRESENTATIVE items of each category"
    seen = q.evaluate("""()=>[...document.querySelectorAll('#groups button')].map(b=>({g:b.dataset.group,
        ids:[...b.querySelectorAll('img')].map(i=>i.dataset.id), drawn:[...b.querySelectorAll('img')].every(i=>i.naturalWidth>0)}))""")
    rooms = dict(q.evaluate("()=>DATA.items.map(e=>[e.id,e.room])"))
    bad = [b['g'] for b in seen if len(set(b['ids'])) != 4 or not b['drawn'] or any(q.evaluate("(r)=>groupOf(r)", rooms.get(i)) != b['g'] for i in b['ids'])]
    report(len(seen) == 8 and not bad, 'each group button shows 4 of its items', bad)
    # owner 3 Dec: "pick each group's 4 items so each fills its quarter of the icon and is clearly visible, never small": each picture is cut
    # to its item (its long side spans the picture) and the item covers at least 40% of the square on that side (measured: a floor lamp
    # covers 10%, a saucepan 31%, a cooker 74%)
    q.wait_for_function("()=>[...document.querySelectorAll('#groups img')].every(i=>i.complete&&i.naturalWidth>0)", timeout=8000)
    fill = q.evaluate("""()=>[...document.querySelectorAll('#groups img')].map(i=>{ const c=document.createElement('canvas'), w=c.width=i.naturalWidth, h=c.height=i.naturalHeight, g=c.getContext('2d');
        g.drawImage(i,0,0); const a=g.getImageData(0,0,w,h).data; let n=0,x0=w,x1=-1,y0=h,y1=-1; for(let y=0;y<h;y++) for(let x=0;x<w;x++) if(a[(y*w+x)*4+3]>40){ n++; x0=Math.min(x0,x); x1=Math.max(x1,x); y0=Math.min(y0,y); y1=Math.max(y1,y); }
        const side=Math.max(w,h); return [i.dataset.id, Math.max(x1-x0+1,y1-y0+1)/side, n/(side*side)]; })""")
    small = [(i[3:], round(sp, 2), round(cv, 2)) for i, sp, cv in fill if sp < 0.97 or cv < 0.4]
    report(len(fill) == 32 and not small, 'every group picture fills its quarter', small)
    # owner 4 Dec: "the items inside the shelf, order them from biggest to smallest, inside their own sub categories (I see furniture spread
    # around)": in every group the shelf lists furniture on the floor, then rugs, then wall things, then things for tops (the pack's placement
    # kinds), each kind from biggest to smallest (its box: footprint times height, the pack's catalog)
    kind = {'Floor': 0, 'Rug': 1, 'Wall': 2, 'Surface': 3}; cat_ = {e['id']: e for e in q.evaluate("()=>DATA.items")}; disorder = []
    for b in seen:
        q.click('#groups button[data-group="%s"]' % b['g']); ids = q.evaluate("()=>[...document.querySelectorAll('#grid img')].map(i=>i.dataset.id)")
        key = [(kind[cat_[i]['placement']], -cat_[i]['footprint'][0] * cat_[i]['footprint'][1] * cat_[i]['height']) for i in ids]
        if key != sorted(key): disorder.append(b['g'])
    report(not disorder, 'shelf items by kind, biggest first', disorder)
    # owner 4 Dec: "you have 2 drawers in the bedroom one": one tall cabinet (wardrobe or chest of drawers) among the bedroom's pictures
    bed = [i for i in next(b['ids'] for b in seen if b['g'] == 'Bedroom') if any(k in i for k in ('Wardrobe', 'Chest_Tall', 'Drawer'))]
    report(len(bed) == 1, 'the bedroom picture has one tall cabinet', bed)
    # owner 3 Dec: "make cafe and bakery one category"
    q.click('#groups button[data-group="Cafe"]'); shown = {rooms[e] for e in q.evaluate("()=>[...document.querySelectorAll('#grid img')].map(i=>i.dataset.id)")}
    report(shown == {'Cafe', 'Bakery'}, 'cafe and bakery are one group', shown)
    # owner 3 Dec: "for day evening night add icons, not words ... all buttons make icons": every button is a picture, no words,
    # at least the guide's 75 px touch target (tools/ui-design/README.md, section 7)
    btn = q.evaluate("""()=>[...document.querySelectorAll('#bar button, #groups button')].map(b=>{ const r=b.getBoundingClientRect();
        return {id:b.id||b.dataset.group, text:b.textContent.trim(), w:r.width, h:r.height, pic:!!b.querySelector('img,svg')}; })""")
    bad = [b for b in btn if b['text'] or not b['pic'] or min(b['w'], b['h']) < 75]
    report(btn and not bad, 'every button is a big picture, no words', bad[:4])
    # owner 3 Dec: "pick another ui pack, this has weird icons. also icons for ALL buttons": every bar button shows an AT Icons icon
    lib = q.evaluate("()=>[...document.querySelectorAll('#bar button')].map(b=>[b.id,(b.querySelector('svg')||{dataset:{}}).dataset.icon||''])")
    odd = [k for k, i in lib if not i.startswith('at-icons/')]   # the light shows Day here; Evening's own picture: the light button step
    report(not odd, 'every bar button has an AT Icons icon', odd)
    # owner 3 Dec (rule changed from "a left sidebar", by his sketch): top left Exit, Save, Load; top right Undo, Redo; bottom left the
    # settings gear (owner 4 Dec: removed); bottom right the light button; the right ones beside the shelf. Owner 4 Dec (rule changed): "move palette next to the
    # daytime button", "make all buttons 1/3 bigger" (from 76 px: 101 px)
    at = q.evaluate("()=>Object.fromEntries(['b-exit','b-save','b-load','b-undo','b-redo','b-theme','b-light'].map(i=>[i,document.getElementById(i).getBoundingClientRect().toJSON()]))")
    vw, vh0, sl = q.viewport_size['width'], q.viewport_size['height'], q.query_selector('#shelf').bounding_box()['x']
    row = lambda ids: all(abs(at[a]['top'] - at[b]['top']) < 2 and at[a]['right'] < at[b]['left'] for a, b in zip(ids, ids[1:]))
    m24 = lambda v: abs(v - 24) < 2   # owner 4 Dec (rule changed): "give them a bit more margin" from the screen's ends: 24 px, the guide's step
    sketch = (row(['b-exit', 'b-save', 'b-load']) and m24(at['b-exit']['left']) and m24(at['b-exit']['top']) and row(['b-undo', 'b-redo']) and m24(at['b-undo']['top'])
              and m24(sl - at['b-redo']['right'])
              and row(['b-theme', 'b-light']) and m24(vh0 - at['b-light']['bottom']) and m24(sl - at['b-light']['right'])
              and all(round(r['width']) == 101 and round(r['height']) == 101 for r in at.values()))
    report(sketch, 'the buttons where his sketch puts them, the palette by the light, 1/3 bigger', at)
    # owner 4 Dec: the exit picture's "arrow points the wrong way": the pack's picture, mirrored
    flip = q.evaluate("()=>new DOMMatrix(getComputedStyle(document.querySelector('#b-exit svg')).transform).a")
    report(flip == -1, 'the exit arrow points the other way', flip)
    sh, vh = q.query_selector('#shelf').bounding_box(), q.viewport_size['height']
    report(vh - (sh['y'] + sh['height']) <= 16, 'the shelf reaches the bottom of the screen', (round(sh['y'] + sh['height']), vh))

def f_floor_details(q):  # short look test (owner 4 Dec: the check that each floor's pattern varies enough is removed: its limit was a guess)
    # owner 3 Dec: "the floor details are barely visible, make the texture be applied 1/3 bigger"
    scale = q.evaluate("()=>FLOOR_PATTERN_SCALE"); report(abs(scale - 4 / 3) < 1e-9, 'floor patterns drawn 1/3 bigger', scale)

def f_lamp_glow(q):  # short look test, owner 3 Dec: "does this look natural ... the lamps have very excessive light" (a table lamp on the
    # floor burned a white circle into it); his pick A: the brightest light stops at a warm colour, nothing turns pure white
    import io; from PIL import Image
    place(q, 'CI_Living_Lamp_Table', [2.0, 0, 2.0]); light(q, 'Night'); q.wait_for_timeout(300)
    c = scr(q, [2.0, 0, 2.0]); shot = Image.open(io.BytesIO(q.screenshot(clip={'x': c[0] - 150, 'y': c[1] - 60, 'width': 300, 'height': 160}))).convert('RGB')
    white = sum(1 for p in shot.getdata() if min(p) >= 250)
    report(white == 0, 'no pure white around a lamp at night', '%d white pixels' % white)
    # owner 3 Dec: "the light is still too focused, as if it is thick light ... normal light": a shaded lamp lights the whole room
    # (most of a room's lamp light is light bounced off its walls), so the floor 1.5 m away keeps a good part of the brightness at 0.5 m
    # (measured here: 0.33 of it with the bulb's light alone, 0.46 with the bounced light)
    lum = lambda w: (lambda c: sum(Image.open(io.BytesIO(q.screenshot(clip={'x': c[0] - 6, 'y': c[1] - 6, 'width': 12, 'height': 12}))).convert('L').getdata()) / 144)(scr(q, w))
    near, far = lum([2.5, 0, 2.0]), lum([3.5, 0, 2.0])
    report(far >= near * 0.4, 'a lamp lights the whole room, not a pool', 'near %.0f, far %.0f' % (near, far))

def f_saved_rooms_hive(q):  # short look test, owner 3 Dec: the saved rooms stacked "like the owner's hex-room picture": every room is a
    # hexagon (its outline seen from the corner), packed like a beehive, one beside and above the other; his picture: each room sits in an
    # even light frame (the game's own width) and neighbouring frames touch: no two overlap, each shares an edge with another;
    # "only 4 per row at the saved screen, so increase size of cells", then (rule changed) "make saved rooms area only 3 wide per row":
    # the top row holds three and spans the screen
    tap(q, '#b-save')
    for k in range(2):
        tap(q, '#b-load'); tap(q, '#library .newroom'); place(q, 'CI_Kitchen_Stool', [1.0 + k, 0, 1.0]); tap(q, '#b-save')
    tap(q, '#b-load')
    tiles = q.eval_on_selector_all('#library .card', "cs=>cs.map(c=>{const r=c.getBoundingClientRect(); return [Math.round(r.top), r.left, r.right]})")
    lib = q.evaluate("()=>document.getElementById('library').getBoundingClientRect().width")
    top = [t for t in tiles if t[0] == min(x[0] for x in tiles)]
    row3 = len(top) == 3 and (max(t[2] for t in top) - min(t[1] for t in top)) >= 0.8 * lib
    poly = lambda sel: q.eval_on_selector_all(sel, """cs=>cs.map(c=>{ const r=c.getBoundingClientRect(), m=getComputedStyle(c).clipPath.match(/[-+\\d.e]+%/g)||[];
        const v=m.map(x=>parseFloat(x)/100); const pts=[]; for(let i=0;i+1<v.length;i+=2) pts.push([r.left+v[i]*r.width, r.top+v[i+1]*r.height]); return pts; })""")
    hexes, rooms, frame = poly('#library .card[data-room]'), poly('#library .card[data-room] img'), q.evaluate("()=>HEX_FRAME")
    def clip(P, Q):  # the part of convex polygon P inside convex polygon Q (Sutherland-Hodgman), Q counter-clockwise or clockwise
        sgn = 1 if area(Q) > 0 else -1
        for i in range(len(Q)):
            a, b = Q[i], Q[(i + 1) % len(Q)]; side = lambda p: sgn * ((b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]))
            out = []
            for j in range(len(P)):
                c, d = P[j], P[(j + 1) % len(P)]; sc, sd = side(c), side(d)
                if sc >= 0: out.append(c)
                if sc * sd < 0: t = sc / (sc - sd); out.append([c[0] + (d[0] - c[0]) * t, c[1] + (d[1] - c[1]) * t])
            P = out
            if not P: break
        return P
    def area(P): return sum(P[i][0] * P[(i + 1) % len(P)][1] - P[(i + 1) % len(P)][0] * P[i][1] for i in range(len(P))) / 2 if len(P) > 2 else 0
    six = all(len(h) == 6 for h in hexes)
    overlap = max([abs(area(clip(hexes[i], hexes[j]))) / abs(area(hexes[i])) for i in range(len(hexes)) for j in range(i + 1, len(hexes))] or [1]) if six else 1
    near = lambda h, g: sum(1 for p in h if any(abs(p[0] - o[0]) < 2 and abs(p[1] - o[1]) < 2 for o in g)) >= 2   # a shared edge: two corners in common
    def to_line(p, a, b): return abs((b[0] - a[0]) * (a[1] - p[1]) - (a[0] - p[0]) * (b[1] - a[1])) / ((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2) ** 0.5
    even = frame > 0 and len(rooms) == len(hexes) and all(len(r) == 6 and all(abs(to_line(r[i], h[i], h[(i + 1) % 6]) - frame) < 1 and abs(to_line(r[i], h[i - 1], h[i]) - frame) < 1 for i in range(6)) for r, h in zip(rooms, hexes))
    touch = six and all(any(near(h, g) for g in hexes if g is not h) for h in hexes)
    # owner 3 Dec: "the delete button should be bigger, and centered": a held room's bin sits in its middle, a third of its width at least
    hold(q, q.query_selector_all('#library .card[data-room]')[0]); c, b = q.query_selector('#library .card[data-room]').bounding_box(), q.query_selector('#library .bin').bounding_box()
    mid = lambda r: (r['x'] + r['width'] / 2, r['y'] + r['height'] / 2)
    bin_ok = abs(mid(c)[0] - mid(b)[0]) < 2 and abs(mid(c)[1] - mid(b)[1]) < 2 and b['width'] >= c['width'] / 3
    report(bin_ok, 'saved rooms: the bin is big and in the middle', (mid(c), mid(b), b['width'], c['width']))
    report(len(hexes) == 3 and six and overlap < 0.01 and touch and even and row3, 'saved rooms: hexagons in a beehive, each in an even frame, three a row',
           (len(hexes), six, round(overlap, 3), touch, even, len(top)))

def f_walls_meet(q):  # short look test, owner 3 Dec (his picture of the back corner, a notch between the wall tops): the two walls meet at
    # the outer corner too, at any thickness: some wall piece fills the corner square behind both walls
    hole = q.evaluate("""()=>{ const walls=room.children.filter(o=>/^Wall_/.test(o.userData.piece)).map(o=>new THREE.Box3().setFromObject(o));
        const outer=Math.min(...walls.map(b=>b.min.x)), p=new THREE.Vector3(outer+0.01, 1, outer+0.01); return walls.some(b=>b.containsPoint(p)) ? null : outer; }""")
    report(hole is None, 'the walls meet at the outer corner', hole)

def f_no_seams(q):  # short look test, owner 3 Dec: the seam where wall pieces meet still shows on his screen, with his look: where two room
    # pieces meet (wall A at 2 m, wall B at 1 and 2 m, the floor's middle joint) the picture has no line darker than the plain surface either side
    import io; from PIL import Image
    joints = {'wall A at 2 m': [[2, y, 0.09] for y in (0.5, 1.3, 2.1)], 'wall B at 1 m': [[0.09, y, 3] for y in (2.3, 2.5)],
              'wall B at 2 m': [[0.09, y, 2] for y in (0.5, 1.3, 2.1)]}
    fx = q.evaluate("()=>Math.min(...room.children.filter(o=>/^Floor_/.test(o.userData.piece)).map(o=>new THREE.Box3().setFromObject(o).max.x))")
    joints['floor where its pieces meet'] = [[fx, 0.001, z] for z in (0.8, 3.2)]
    shot = Image.open(io.BytesIO(q.screenshot())).convert('L'); lines = []
    for name, pts in joints.items():
        for pt in pts:
            x, y = map(round, scr(q, pt)); row = [shot.getpixel((x + d, y)) for d in range(-12, 13)]
            plain = sorted(row[:6] + row[-6:])[6]; dip = plain - min(row[9:16])  # the joint's darkest pixel against the surface 6 to 12 px either side
            if dip > 3: lines.append('%s %s: %d' % (name, pt[1] or pt[2], dip))  # measured: a plain wall varies by 1 in 255; his seam dips 5
    report(not lines, 'no line where room pieces meet', lines)

def f_wall_ends(q):  # short look test, owner 3 Dec: "strange line by the door" on the door wall's end, near the frame: each wall's open end is
    # one plain face, its top runs on without a line, and nothing pokes out of it (luminance along each, with his screen and look)
    import io; from PIL import Image
    back, top = q.evaluate("()=>{ const b=room.children.filter(o=>/^Wall_/.test(o.userData.piece)).map(o=>new THREE.Box3().setFromObject(o)); return [Math.min(...b.map(x=>x.min.x)), Math.max(...b.map(x=>x.max.y))]; }")
    end = q.evaluate("()=>[W, D]"); IN = q.evaluate("()=>IN")
    shot = Image.open(io.BytesIO(q.screenshot())).convert('L'); bad = []
    def run(name, a, b, inset=4, n=40):
        pa, pb = scr(q, a), scr(q, b); L = max(abs(pb[0] - pa[0]), abs(pb[1] - pa[1])); t0 = inset / L
        lum = [shot.getpixel((round(pa[0] + (pb[0] - pa[0]) * t), round(pa[1] + (pb[1] - pa[1]) * t))) for t in [t0 + (1 - 2 * t0) * k / n for k in range(n + 1)]]
        if max(lum) - min(lum) > 6: bad.append('%s: %d..%d' % (name, min(lum), max(lum)))  # measured: a plain lit face varies by 1 to 2 in 255
    mid = (back + IN) / 2
    for y in (0.5, 1.3, 2.0): run('door wall end at %.1f m' % y, [back, y, end[1] + IN], [IN, y, end[1] + IN])
    run('door wall top over its end', [mid, top, end[1] - 0.3], [mid, top, end[1] + IN])
    for y in (0.5, 1.3, 2.0): run('window wall end at %.1f m' % y, [end[0] + IN, y, back], [end[0] + IN, y, IN])
    run('window wall top over its end', [end[0] - 0.3, top, mid], [end[0] + IN, top, mid])
    report(not bad, 'wall ends plain, no line by the door', bad)

def f_floor_thickness(q):  # short look test, owner 3 Dec: "floor as thick as the walls"; owner 4 Dec (rule changed from "under the whole
    # room"): "the floor goes UNDER THE WALL": the floor's slab is as deep as a wall is thick, its top where things
    # stand (y 0), between the walls' inner faces and on to the walls' ends; each wall runs down to the slab's bottom
    # (owner 4 Dec: in the doorway the floor runs on through the wall: f_doorway_floor)
    off = []
    t = q.evaluate("""()=>{ const box=f=>room.children.filter(o=>f.test(o.userData.piece)).map(o=>new THREE.Box3().setFromObject(o));
        const w=box(/^Wall_2m$/).find(b=>b.max.z-b.min.z<1), fl=box(/^(Floor|Slab)_/), wa=box(/^Wall_/), e=(f,k,a,s)=>f(...s.map(b=>b[k][a]));
        return [w.max.z-w.min.z, e(Math.min,'min','y',fl), e(Math.max,'max','y',fl), e(Math.min,'min','x',fl)-IN, e(Math.min,'min','z',fl)-IN,
          e(Math.max,'max','x',fl)-e(Math.max,'max','x',wa), e(Math.max,'max','z',fl)-e(Math.max,'max','z',wa), e(Math.min,'min','y',wa)-e(Math.min,'min','y',fl)]; }""")
    if abs(-t[1] - t[0]) > 0.005 or max(abs(v) for v in t[2:]) > 0.005: off.append([round(v, 3) for v in t])
    report(not off, 'the floor as thick as the walls, between them, the walls down to its bottom', off)

def f_save_look(q):  # short look test, owner 3 Dec: saving: "first a black outline round the room, then it shrinks into the floppy as now,
    # and the room stays visible the whole time": every frame from the press until the copy is gone is read; the page's clock is the
    # test's (Playwright's clock), stepped a frame (16 ms) at a time, so a busy machine still sees every frame
    q.clock.install(); q.clock.pause_at(q.evaluate("()=>Date.now()") + 1000)   # installed time still runs with the machine's; paused, only the steps move it
    q.evaluate("""()=>{ window.__saw=[]; const cv=document.querySelector('canvas'); const look=()=>{ const f=document.querySelector('.flycard'), o=f&&f.querySelector('.outline');
        __saw.push([getComputedStyle(cv).opacity, !!f, !!o&&getComputedStyle(o).opacity>0.5, f? new DOMMatrix(getComputedStyle(f).transform).a : 0, f? f.getBoundingClientRect().toJSON() : null]);
        if(__saw.length<400) requestAnimationFrame(look); }; requestAnimationFrame(look); }""")
    q.click('#b-save')
    for _ in range(400):
        q.clock.run_for(16)
        if q.evaluate("()=>__saw.length>=400||(__saw.some(s=>s[1])&&!__saw[__saw.length-1][1])"): break
    saw = q.evaluate("()=>__saw"); flying = [s for s in saw if s[1]]
    hidden = sum(1 for s in saw if float(s[0]) < 1)
    first_outline = next((k for k, s in enumerate(flying) if s[2]), None); first_shrink = next((k for k, s in enumerate(flying) if s[3] < 0.99), None)
    report(hidden == 0, 'saving: the room stays visible the whole time', hidden)
    report(first_outline is not None and first_shrink is not None and first_outline < first_shrink and all(s[2] for s in flying[first_outline:first_shrink]),
           'saving: first a black outline round the room, then it shrinks', (first_outline, first_shrink, len(flying)))
    # into the floppy: frames come as the machine draws them, so the copy's middle is followed: it heads straight for the floppy's middle
    # (on the line from its first to its last middle seen) and gets nearer and smaller
    c = lambda r: (r['x'] + r['width'] / 2, r['y'] + r['height'] / 2); b = c(q.query_selector('#b-save').bounding_box())
    p0, p1 = (c(flying[0][4]), c(flying[-1][4])) if flying else ((0, 0), (0, 0)); d = lambda p: ((p[0] - b[0]) ** 2 + (p[1] - b[1]) ** 2) ** 0.5
    off = abs((p1[0] - p0[0]) * (b[1] - p0[1]) - (p1[1] - p0[1]) * (b[0] - p0[0])) / max(1e-9, ((p1[0] - p0[0]) ** 2 + (p1[1] - p0[1]) ** 2) ** 0.5)
    report(len(flying) > 1 and off < 8 and d(p1) < d(p0) and flying[-1][3] < flying[0][3], 'saving: it shrinks into the floppy', (p0, p1, b, round(off, 1)))

def f_shelf_look(q):  # short look test, owner 3 Dec: "shelf: fixed size, flush to the right edge and top to bottom (no gaps), never grows or
    # turns red when items are dragged onto it; no browser scroll bar" (the test browser draws no scroll bars, so the shelf's list is read for none)
    look = lambda: q.evaluate("()=>{ const s=document.getElementById('shelf'), g=document.getElementById('grid'), r=s.getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom, getComputedStyle(s).backgroundColor, getComputedStyle(g).scrollbarWidth, innerWidth, innerHeight]; }")
    rest = look()
    report(rest[2] == rest[6] and rest[1] == 0 and rest[3] == rest[7] and rest[5] == 'none', 'the shelf flush right, top to bottom, no scroll bar', rest)
    place(q, 'CI_Kitchen_Stool', [2.0, 0, 2.0]); it = items(q)[0]; a = grab_point(q, it); g = q.query_selector('#grid').bounding_box()
    q.mouse.move(*a); q.mouse.down(); seen = []
    for k in range(1, 13):
        q.mouse.move(a[0] + (g['x'] + g['width'] / 2 - a[0]) * k / 12, a[1] + (g['y'] + g['height'] / 2 - a[1]) * k / 12); q.wait_for_timeout(30); seen.append(look())
    q.mouse.up()
    report(all(v[:5] == rest[:5] for v in seen), 'the shelf never grows or turns red under a dragged item', [v[:5] for v in seen if v[:5] != rest[:5]][:2])

def drag_out(q, id, at):  # a finger drag of a new item out of the shelf to a room point: where it is still over the shelf's edge or beside
    # it, is his picture under the finger with its base (pivot) there? Then the last such picture's size less the placed item's drawn box
    a = shelf_icon(q, id); b = scr(q, at); q.mouse.move(*a); q.mouse.down(); out = []
    for k in range(1, 15):
        x, y = a[0] + (b[0] - a[0]) * k / 14, a[1] + (b[1] - a[1]) * k / 14; q.mouse.move(x, y); q.wait_for_timeout(40)
        r = q.evaluate("()=>__saw[__saw.length-1]"); inroom = item(q, id) is not None; out.append((k, r, (x, y), inroom))
    q.mouse.up(); q.wait_for_timeout(300)
    box = q.evaluate("(id)=>{ const o=placed.find(p=>p.id===id).obj, b=new THREE.Box3().setFromObject(o), xs=[], ys=[]; for(const x of [b.min.x,b.max.x]) for(const y of [b.min.y,b.max.y]) for(const z of [b.min.z,b.max.z]){ const s=__dm.screenOf(x,y,z); xs.push(s[0]); ys.push(s[1]); } const p=__dm.screenOf(o.position.x,o.position.y,o.position.z); return [p[0]-Math.min(...xs), p[1]-Math.min(...ys), Math.max(...xs)-Math.min(...xs), Math.max(...ys)-Math.min(...ys)]; }", id)
    held = [(k, bool(r) and abs(r['x'] + box[0] - f[0]) < 3 and abs(r['y'] + box[1] - f[1]) < 3, i) for k, r, f, i in out]
    last = [r for _, r, _, i in out if r and not i][-1]; return held, (round(last['width'] - box[2], 1), round(last['height'] - box[3], 1))

def f_items_fly(q):  # short look test, owner 3 Dec: "items visibly fly from the shelf into the room and back to the shelf (now they just
    # appear)": every frame is read; out of the shelf the item's picture is under the finger until the item stands in the room; dragged
    # back onto the shelf and let go, its picture flies from the finger to its own picture on the shelf, seen on the way, and lands there
    q.evaluate("""()=>{ window.__saw=[]; const look=()=>{ const f=[...document.querySelectorAll('.fly')].find(f=>getComputedStyle(f).display!=='none'&&+getComputedStyle(f).opacity>0.9); __saw.push(f? f.getBoundingClientRect().toJSON() : null);
        requestAnimationFrame(look); }; requestAnimationFrame(look); }""")
    # owner 4 Dec: "wtf do you change the size of objects when I drag them??"; "some object, when dragged FROM the pile, get a size that is
    # not their real, placed size": the picture under the finger is the item as placed: its box as drawn, the finger at its base (pivot);
    # the stool, and the train set (its shelf picture's shape the most unlike its placed shape, measured over every floor item)
    for id, at in (('CI_Kids_TrainSet', [1.0, 0, 3.0]), ('CI_Kitchen_Stool', [2.0, 0, 2.0])):
        held, size = drag_out(q, id, at)
        report(all(h != i for _, h, i in held) and any(h for _, h, _ in held) and held[-1][2], 'the picture follows the finger out of the shelf until the item is in the room', (id, held))
        report(all(abs(v) < 3 for v in size), 'the dragged picture is the item\'s placed size', (id, size))
    it = item(q, 'CI_Kitchen_Stool'); c = grab_point(q, it); t = q.query_selector('#grid img[data-id="CI_Kitchen_Stool"]').bounding_box()
    q.evaluate("()=>{ __saw.length=0; }"); drag(q, c, (t['x'] + t['width'] / 2, t['y'] + t['height'] / 2 + 30)); q.wait_for_timeout(100)
    q.wait_for_function("()=>document.querySelectorAll('.fly').length===1&&!__saw[__saw.length-1]", timeout=5000)  # only the finger's own picture left, hidden
    after = q.evaluate("()=>{ const k=__saw.length-1-[...__saw].reverse().findIndex(r=>r); return __saw.slice(Math.max(0,k-60),k+1).filter(r=>r); }")
    mids = [(r['x'] + r['width'] / 2, r['y'] + r['height'] / 2) for r in after]; tm = (t['x'] + t['width'] / 2, t['y'] + t['height'] / 2)
    # owner 4 Dec: "when objects are left to go back to the pile they do some weird size expanding and the disappearing ... sometimes on the
    # pile object, sometimes around it": the flight changes size one way only (no swelling, then shrinking) and ends exactly on the shelf
    # picture's drawn part
    pic = q.evaluate("()=>{ const el=document.querySelector('#grid img[data-id=\"CI_Kitchen_Stool\"]'), r=el.getBoundingClientRect(), k=Math.min(r.width/el.naturalWidth,r.height/el.naturalHeight); return [r.left+r.width/2, r.top+r.height/2, el.naturalWidth*k, el.naturalHeight*k]; }")
    steps = lambda k: [b_[k] - a_[k] for a_, b_ in zip(after, after[1:])]; e = after[-1]
    swells = [k for k in ('width', 'height') if not (all(v >= -1 for v in steps(k)) or all(v <= 1 for v in steps(k)))]
    lands = abs(mids[-1][0] - pic[0]) < 3 and abs(mids[-1][1] - pic[1]) < 3 and abs(e['width'] - pic[2]) < 3 and abs(e['height'] - pic[3]) < 3
    report(len(mids) >= 3 and lands and not swells and item(q, 'CI_Kitchen_Stool') is None, 'back on the shelf it flies to its own picture, one way in size', (len(mids), swells, mids[-1:], (round(e['width']), round(e['height'])), [round(v) for v in pic]))

def f_page_layout(q):  # short look test, owner 3 Dec: "room pushed fully to the left; the free space on the right lets the shelf grow to 3 items
    # a row with bigger group icons; a proper page layout for different screen sizes": at his size and at other screens the room's picture
    # starts at the left edge, the shelf takes the rest beside it (never over it), 3 items a row, group buttons bigger than before (84 px)
    bad = []
    for size in [HIS_SCREEN, {'width': 1920, 'height': 1200}, {'width': 1280, 'height': 800}, {'width': 1366, 'height': 768}, {'width': 1024, 'height': 768}]:
        q.set_viewport_size(size); q.wait_for_timeout(300)
        v = q.evaluate("""()=>{ const b=new THREE.Box3().setFromObject(room), xs=[]; for(const x of [b.min.x,b.max.x]) for(const y of [b.min.y,b.max.y]) for(const z of [b.min.z,b.max.z]) xs.push(__dm.screenOf(x,y,z)[0]);
            const imgs=[...document.querySelectorAll('#grid img')].slice(0,6).map(i=>Math.round(i.getBoundingClientRect().top)), g=document.querySelectorAll('#groups button')[1].getBoundingClientRect();
            const ys=[]; for(const x of [b.min.x,b.max.x]) for(const y of [b.min.y,b.max.y]) for(const z of [b.min.z,b.max.z]) ys.push(__dm.screenOf(x,y,z)[1]);
            const it=document.querySelector('#grid img').getBoundingClientRect(), tb=Math.max(...[...document.querySelectorAll('#bar .tl button')].map(b=>b.getBoundingClientRect().bottom));
            const gb=[...document.querySelectorAll('#groups button')].map(b=>{ const r=b.getBoundingClientRect(), k=new DOMMatrix(getComputedStyle(b).transform).a; return [r.top+r.height*(1-1/k)/2, r.bottom-r.height*(1-1/k)/2]; }), sr=document.getElementById('shelf').getBoundingClientRect();
            const fills=gb[0][0]-sr.top<=9 && sr.bottom-gb[gb.length-1][1]<=9, gaps=Math.min(...gb.slice(1).map((g,i)=>g[0]-gb[i][1]));
            return {fills, gaps, top:Math.min(...ys), bottom:Math.max(...ys), buttons:tb, item:it.width, left:Math.min(...xs), right:Math.max(...xs), shelf:document.getElementById('shelf').getBoundingClientRect().left, row:imgs.filter(t=>t===imgs[0]).length, group:g.width}; }""")
        # 3 a row on his screen; elsewhere as many as keep each item a 76 px touch target (tools/ui-design/README.md); where the screen is
        # taller than the room needs, the room lies below the top buttons
        free = size['height'] - (v['bottom'] - v['top']) * q.evaluate('()=>ROOM_MARGIN') >= v['buttons'] + 8  # the room's own margin round it
        # owner 4 Dec: "make the category buttons big enough to cover all the sidebar height ... give them some padding in between" (16 px, the guide's spacing step)
        ok = (v['fills'] and v['gaps'] >= 15.5 and v['left'] < 40 and v['right'] <= v['shelf'] and (v['row'] == 3 if size == HIS_SCREEN else v['row'] >= 2) and v['item'] >= 76 and v['group'] >= (85 if size == HIS_SCREEN else 76)
              and size['width'] - v['shelf'] >= 300 and (not free or v['top'] >= v['buttons']))
        if not ok: bad.append((size['width'], size['height'], v))
    report(not bad, 'room at the left, shelf beside it, 3 a row, bigger group icons, at every screen size', bad)

def f_floor_joins(q):  # short look test, owner 4 Dec: "tiles have a seam" (square and hex tiles): every floor finish is one pattern across
    # the floor: a point and the point one pattern repeat further along look the same, also where floor pieces meet (luminance, his look)
    import io; from PIL import Image
    fx = q.evaluate("()=>Math.min(...room.children.filter(o=>/^Floor_/.test(o.userData.piece)).map(o=>new THREE.Box3().setFromObject(o).max.x))")
    bad = []
    for _ in q.evaluate("()=>DATA.floorFinishes"):
        f = q.evaluate("()=>__dm.look().floor"); per = q.evaluate("()=>__dm.floorRepeat()")
        shot = Image.open(io.BytesIO(q.screenshot())).convert('L'); diffs = []
        for z in (1.0, 1.6, 2.4, 3.0):
            for k in range(24):
                x = fx - per + per * k / 24   # each pair spans the joint (fx between x and x + per)
                a, b = scr(q, [x, 0, z]), scr(q, [x + per, 0, z]); diffs.append(abs(shot.getpixel((round(a[0]), round(a[1]))) - shot.getpixel((round(b[0]), round(b[1])))))
        m = sum(diffs) / len(diffs)
        if m > 6: bad.append('%s %.1f' % (f, m))  # measured: a continuous pattern differs by about 2 to 3 in 255 (pixel rounding); a seam by 10 or more
        q.mouse.click(*scr(q, [3.3, 0, 3.3])); q.wait_for_timeout(300)
    report(not bad, 'every floor is one pattern where its pieces meet', bad)
    # owner 4 Dec: "planks and tile should have size so that half patterns dont appear at the edge of the floor": the floor (inner face to the
    # walls' ends) holds a whole number of repeats, laid from the inner corner
    whole = []
    for _ in q.evaluate("()=>DATA.floorFinishes"):
        f = q.evaluate("()=>__dm.look().floor"); per = q.evaluate("()=>__dm.floorRepeat()"); n = q.evaluate("()=>W") / per
        if f in ('Planks', 'SquareTile') and abs(n - round(n)) > 0.001: whole.append((f, round(n, 3)))
        q.mouse.click(*scr(q, [3.3, 0, 3.3])); q.wait_for_timeout(300)
    report(not whole, 'planks and tiles fill the floor in whole ones', whole)

def f_floor_cover(q):  # short look test, owner 4 Dec: "make 1/3 of the floor thickness be the floor cover ... as if the floor material is thick":
    # down the slab's front side, the top third shows the floor's own colour, the rest the slab's base, with the step at a third
    import io; from PIL import Image
    thick = q.evaluate("()=>IN-Math.min(...room.children.filter(o=>/^Wall_/.test(o.userData.piece)).map(o=>new THREE.Box3().setFromObject(o).min.x))")
    end = q.evaluate("()=>Math.max(...room.children.filter(o=>/^(Floor|Slab)_/.test(o.userData.piece)).map(o=>new THREE.Box3().setFromObject(o).max.z))")
    shot = Image.open(io.BytesIO(q.screenshot())).convert('RGB'); bad = []
    lum = lambda p: sum(shot.getpixel((round(p[0]), round(p[1])))) / 3
    for x in (1.0, 2.0, 3.0):
        col = [lum(scr(q, [x, -thick * k / 30, end])) for k in range(1, 30)]
        top = lum(scr(q, [x, 0, end - 0.3])); cover, base = col[2:8], col[12:28]
        step = max(range(1, 28), key=lambda k: abs(col[k] - col[k - 1])) + 1  # where the colour changes most, in thirtieths
        if abs(step - 10) > 1 or abs(sum(base) / len(base) - sum(cover) / len(cover)) < 15: bad.append((x, step, round(sum(cover) / 6), round(sum(base) / 16), round(top)))
    report(not bad, 'the top third of the floor is its cover', bad)
    # owner 4 Dec: "the black subfloor ... has to have the same color as the wall thickness": the slab below its cover, on the front side,
    # has the colour of the door wall's end (the same side, the same light)
    back = q.evaluate("()=>Math.min(...room.children.filter(o=>/^Wall_/.test(o.userData.piece)).map(o=>new THREE.Box3().setFromObject(o).min.x))")
    px = lambda p: shot.getpixel(tuple(round(v) for v in scr(q, p)))
    wall = px([(back + 0.0) / 2, 1.5, end]); base = px([1.5, -thick * 0.8, end])
    report(sum(abs(a - b) for a, b in zip(wall, base)) < 24, 'the slab below the cover has the wall thickness colour', (wall, base))

def f_planks_seen(q):  # short look test, owner 4 Dec: "the planks are not visible"; "making planks more WIDE and more CONTRASTED": on the
    # planks floor the boards are his plank width times the pack's (a quarter of the pattern's repeat) and boards differ in tone (luminance
    # averaged along each board, across ten boards); (owner 4 Dec: "half patterns dont appear") the floor holds whole boards
    import io; from PIL import Image
    shot = Image.open(io.BytesIO(q.screenshot())).convert('L'); board = q.evaluate("()=>__dm.floorRepeat()") / 4
    lum = lambda x, z: shot.getpixel(tuple(round(v) for v in scr(q, [x, 0, z])))
    means = [sum(lum(1.0 + 0.1 * k, 0.6 + board * (b + 0.5)) for k in range(20)) / 20 for b in range(min(10, int(2.8 / board)))]
    m = sum(means) / len(means); sd = (sum((v - m) ** 2 for v in means) / len(means)) ** 0.5
    pack, width = q.evaluate("()=>[DATA.periods[__dm.floorSlice()]*FLOOR_PATTERN_SCALE/4, OWNER_LOOK.plankWidth]"); n = q.evaluate("()=>W/__dm.floorRepeat()")
    report(abs(n - round(n)) < 0.001, 'the planks fill the floor in whole boards', round(n, 3))
    report(abs(board - pack * width) < 0.002 and sd > 4, 'planks wide and contrasted', (round(board, 3), round(pack, 3), width, round(sd, 1)))

def f_cover_pattern(q):  # short look test, owner 4 Dec: the slab's side "is wrong, continue the pattern": on the cover band of the front
    # side, each tile or board meeting the edge carries straight down: across the side, light and dark are the same high and low in the band
    # (correlation of two rows, a quarter and three quarters down)
    import io; from PIL import Image
    tap_floor = lambda: (q.mouse.click(*scr(q, [3.3, 0, 3.3])), q.wait_for_timeout(300))
    while q.evaluate("()=>__dm.look().floor") != 'HexTile': tap_floor()
    end = q.evaluate("()=>Math.max(...room.children.filter(o=>/^(Floor|Slab)_/.test(o.userData.piece)).map(o=>new THREE.Box3().setFromObject(o).max.z))")
    cover = q.evaluate("()=>__dm.floorCover()"); shot = Image.open(io.BytesIO(q.screenshot())).convert('L')
    lum = lambda p: shot.getpixel(tuple(round(v) for v in scr(q, p)))
    xs = [1.0 + 2.0 * k / 120 for k in range(121)]; top = [lum([x, -cover * 0.25, end]) for x in xs]; side = [lum([x, -cover * 0.75, end]) for x in xs]
    mt, ms = sum(top) / len(top), sum(side) / len(side); cov = sum((a - mt) * (b - ms) for a, b in zip(top, side))
    r = cov / max(1e-9, (sum((a - mt) ** 2 for a in top) * sum((b - ms) ** 2 for b in side)) ** 0.5)
    report(r > 0.5, 'the floor pattern carries on down its side', round(r, 2))  # measured: a pattern drawn sideways about 0, carried down near 1
    # owner 4 Dec: "look at the mosaic lines" (streaks down the side of the speckled floor): a poured floor (Terrazzo) shows its own specks on
    # its side, not its top's edge drawn down: the two rows are unlike
    while q.evaluate("()=>__dm.look().floor") != 'Terrazzo': tap_floor()
    shot = Image.open(io.BytesIO(q.screenshot())).convert('L')
    top = [lum([x, -cover * 0.25, end]) for x in xs]; side = [lum([x, -cover * 0.75, end]) for x in xs]
    mt, ms = sum(top) / len(top), sum(side) / len(side); cov = sum((a - mt) * (b - ms) for a, b in zip(top, side))
    r2 = cov / max(1e-9, (sum((a - mt) ** 2 for a in top) * sum((b - ms) ** 2 for b in side)) ** 0.5)
    report(r2 < 0.4, 'a poured floor shows its own specks down its side', round(r2, 2))  # measured: streaks 0.9, own specks about 0

def f_hover_outline(q):  # short look test, owner 4 Dec: "make the outline not pixelated" (a white jagged line across a lamp): the line round
    # an item under the mouse lies only round what is seen of it: none of it is drawn over a thing in front (it is drawn by the black line's
    # own smooth drawing, checked in f_black_outline); owner 4 Dec: "hover makes these stupid
    # white dashes, make hover give 2 borders, an inner white of the same thickness as the black one, and outside the white one, the black
    # one": the black line turns white (pixels black before, white now) and a black one lies round it (pixels light before, black now, about
    # as many as the white ones: the outer ring is a little longer), and nothing clearly light before turns white
    import io; from PIL import Image, ImageChops
    place(q, 'CI_Living_Lamp_Floor', [1.6, 0, 1.6]); place(q, 'CI_Living_Armchair_Wingback', [2.2, 0, 2.2])
    lamp, chair = item(q, 'CI_Living_Lamp_Floor'), item(q, 'CI_Living_Armchair_Wingback')
    q.mouse.move(5, 500); q.wait_for_timeout(200); a = Image.open(io.BytesIO(q.screenshot())).convert('L')
    q.mouse.move(*scr(q, [1.6, 1.4, 1.6])); q.wait_for_timeout(200); b = Image.open(io.BytesIO(q.screenshot())).convert('L')
    d = ImageChops.difference(a, b).point(lambda v: 255 if v > 30 else 0); px, pa, pb = d.load(), a.load(), b.load()
    box = q.evaluate("(u)=>{ const o=placed.find(p=>p.uid===u).obj, b=new THREE.Box3().setFromObject(o), xs=[], ys=[]; for(const x of [b.min.x,b.max.x]) for(const y of [b.min.y,b.max.y]) for(const z of [b.min.z,b.max.z]){ const s=__dm.screenOf(x,y,z); xs.push(s[0]); ys.push(s[1]); } return [Math.min(...xs),Math.min(...ys),Math.max(...xs),Math.max(...ys)]; }", chair['uid'])
    cx0, cy0, cx1, cy1 = box; mx, my = (cx1 - cx0) * 0.25, (cy1 - cy0) * 0.3
    over = sum(1 for y in range(int(cy0 + my), int(cy1 - my)) for x in range(int(cx0 + mx), int(cx1 - mx)) if px[x, y])
    W_, H_ = d.size; white = black = stray = 0
    for y in range(H_):
        for x in range(W_):
            if pb[x, y] > 200 and pa[x, y] < 40: white += 1
            elif pb[x, y] < 25 and pa[x, y] > 60: black += 1
            elif pb[x, y] > pa[x, y] + 60 and pa[x, y] > 120: stray += 1
    report(over == 0, 'the hover line only round what is seen', over)
    report(white > 50 and 0.8 < black / max(1, white) < 2.5 and stray < white * 0.1, 'hover: a white line inside a black one', (white, black, stray))

def f_wall_finish_end(q):  # short look test, owner 4 Dec: "why is the wall texture/details stopping before the end of the wall": the window
    # wall's finish (Stripes) varies on its last strip as on the rest, and its dado rail (PaintDado) runs to the wall's end
    import io; from PIL import Image
    end = q.evaluate("()=>[W, IN]"); W_, IN_ = end
    while q.evaluate("()=>__dm.look().wall") != 'Stripes': q.mouse.click(*scr(q, [1.0, 1.8, IN_])); q.wait_for_timeout(300)
    shot = Image.open(io.BytesIO(q.screenshot())).convert('L'); lum = lambda x: shot.getpixel(tuple(round(v) for v in scr(q, [x, 1.8, IN_])))
    sd = lambda xs: (lambda v: (sum((a - sum(v) / len(v)) ** 2 for a in v) / len(v)) ** 0.5)([lum(x) for x in xs])
    last, mid = sd([W_ + 0.005 + k * (IN_ - 0.01) / 20 for k in range(21)]), sd([2.0 + k * (IN_ - 0.01) / 20 for k in range(21)])
    while q.evaluate("()=>__dm.look().wall") != 'PaintDado': q.mouse.click(*scr(q, [1.0, 1.8, IN_])); q.wait_for_timeout(300)
    rail = q.evaluate("()=>Math.max(...room.children.filter(o=>/^Trim_Dado/.test(o.userData.piece)).map(o=>new THREE.Box3().setFromObject(o).max.x))")
    report(last > mid * 0.5 and rail >= W_ + IN_ - 0.005, 'the wall finish and rail run to the wall end', (round(last, 1), round(mid, 1), round(rail, 3)))

def f_black_outline(q):  # short look test, owner 4 Dec: "the black outline ... its pixelated": with his outline setting on, the black line round
    # an item has soft edge pixels (partly black) as a smooth line does, not only all-or-nothing ones (share of partial pixels among those
    # at least half darkened)
    import io; from PIL import Image, ImageChops
    # (owner 4 Dec: the outline is always on, at his width): the same room without the screen effects is the picture without the line
    def lamp_shot(page):
        place(page, 'CI_Living_Lamp_Table', [2.0, 0, 2.0]); page.mouse.move(5, 500); page.wait_for_timeout(300); return Image.open(io.BytesIO(page.screenshot())).convert('L')
    bare = open_page(q.context.browser, True, False); a = lamp_shot(bare); bare.context.close(); b = lamp_shot(q)
    da, db = a.load(), b.load(); W_, H_ = a.size; full = part = 0
    for y in range(H_):
        for x in range(W_):
            if da[x, y] > 40 and db[x, y] < da[x, y] * 0.5: part += 1 if db[x, y] > 15 else 0; full += 1
    report(full > 50 and part / full > 0.1, 'the black outline is smooth', (full, round(part / max(1, full), 2)))  # measured: stepped 0.02, smooth 0.18
    # owner 4 Dec: "some (all?) objects sink on the floor"; "now the rug cut is the object": a box standing on a rug looks as on the bare
    # floor: no more black pixels on and round it (the rug touches it: no step in depth to outline)
    # owner 4 Dec: "the black outline is sunk into the floor": the line runs round a thing's foot where it stands (up from below its bottom
    # front corner the first dark pixel), and no second line crosses the thing just above it (where a rug meets it)
    place(q, 'CI_Decor_Rug_Round', [1.2, 0, 2.6]); place(q, 'CI_Kids_ToyChest', [1.2, 0, 2.6]); ch = item(q, 'CI_Kids_ToyChest'); q.mouse.move(5, 500); q.wait_for_timeout(300)
    cols, wide = foot_line(q, ch, 40); report(cols > wide * 0.7, 'the outline runs round a thing\'s foot', (cols, round(wide)))

def foot_line(q, it, up):  # columns across a thing's foot (its base's screen width) with the black line from up px above its lowest front point
    import io; from PIL import Image
    box = q.evaluate("(u)=>{ const b=new THREE.Box3().setFromObject(placed.find(p=>p.uid===u).obj), xs=[], ys=[]; for(const x of [b.min.x,b.max.x]) for(const z of [b.min.z,b.max.z]){ const s=__dm.screenOf(x,b.min.y,z); xs.push(s[0]); ys.push(s[1]); } return [Math.min(...xs),Math.max(...xs),Math.max(...ys)]; }", it['uid'])
    im = Image.open(io.BytesIO(q.screenshot())).convert('L'); x0, x1, yb = box
    return sum(1 for x in range(int(x0), int(x1)) if any(im.getpixel((x, y)) < 20 for y in range(int(yb) - up, int(yb) + 4))), x1 - x0

def f_on_top_outline(q):  # short look test, owner 4 Dec: "some object black outlines are hidden by the surface under them" (a duck on a
    # table): a thing standing on a top has its line round its foot there, as on the floor (measured: hidden 0 columns, seen 20 of 34)
    place(q, 'CI_Kitchen_Table', [2.0, 0, 2.0]); t = item(q, 'CI_Kitchen_Table')
    place(q, 'CI_Bathroom_RubberDuck', q.evaluate("(u)=>__dm.topOf(u,0)", t['uid'])); d = item(q, 'CI_Bathroom_RubberDuck'); q.mouse.move(5, 500); q.wait_for_timeout(300)
    cols, wide = foot_line(q, d, 8) if d and d['on'] == 'CI_Kitchen_Table' else (0, 1)   # 8 px: below the small duck's own top line
    report(cols > wide * 0.4, 'the outline runs round a thing\'s foot on a top', (d and d['on'], cols, round(wide)))

def f_doorway_floor(q):  # short look test, owner 4 Dec: "fix weird shit under the door, floor should continue there normally": across the
    # doorway (the wall's back to its inner face, the hole's middle; not where the door itself stands) the first thing seen from above is the
    # floor at the floor's height
    seen = q.evaluate("""()=>{ const h=HOLES.find(h=>h.wall==='B'), back=new THREE.Box3().setFromObject(room).min.x, rc=new THREE.Raycaster(), out=[];
        for(const x of [back+0.01, back/2, -0.05, 0.05, IN-0.005]){ rc.set(new THREE.Vector3(x,1.5,(h.u0+h.u1)/2),new THREE.Vector3(0,-1,0)); const hit=rc.intersectObject(room,true)[0];
          let o=hit&&hit.object; while(o&&!o.userData.piece) o=o.parent; out.push([+x.toFixed(3), o&&o.userData.piece, !!hit&&/Floor/.test(o.userData.piece)&&Math.abs(hit.point.y)<0.002]); } return out; }""")
    report(all(ok for _, _, ok in seen), 'the floor runs on under the door', seen)

def f_page_opens_grey(q):  # short look test, owner 4 Dec: "when the page opens, a blue gradient is shown, replace with the game grey
    # background": the page's background from its first moment is the grey the game shows once ready
    ctx = q.context.browser.new_context(viewport={'width': 1280, 'height': 800})
    ctx.add_init_script("document.addEventListener('DOMContentLoaded',()=>{ window.__first=getComputedStyle(document.body).backgroundImage; })")
    p = ctx.new_page(); p.goto(GAME.as_uri() + '?speed=8&effects=off'); p.wait_for_function("()=>window.__dm&&__dm.ready", timeout=120000)
    first, ready = p.evaluate("()=>[__first, getComputedStyle(document.body).backgroundImage]"); ctx.close()
    report(first == ready and 'rgb(120, 170, 220)' not in first, 'the page opens on the game\'s grey', (first, ready))

def f_save_sound(q):  # short test, owner 4 Dec: "change the save sound to a photo camera click sound"; "use this sound for camera" (his
    # recording, sounds/shutter.mp3): pressing the floppy plays his recording (what the page starts playing is read)
    import base64
    q.evaluate("()=>{ window.__played=[]; const play=HTMLMediaElement.prototype.play; HTMLMediaElement.prototype.play=function(){ __played.push(this.src); return play.call(this); }; }")
    place(q, 'CI_Kitchen_Stool', [2.0, 0, 2.0]); tap(q, '#b-save'); q.wait_for_timeout(300)
    his = 'data:audio/mpeg;base64,' + base64.b64encode((GAME.parent / 'sounds' / 'shutter.mp3').read_bytes()).decode()
    played = q.evaluate("()=>__played")
    report(played == [his], 'saving plays his camera click', [len(s) for s in played])

def f_corner_fit(q):  # short test, owner 4 Dec: "they should be able to be positioned in a corner"; (rule changed from beds turning to a wall)
    # "bed, and anything else ... should be handled like any other object, not have special rules, rotate, drag, and nothing special": a bed
    # keeps the turn he gave it wherever it is dragged, against a wall or into the corner; a tap turns it; turned, it goes into the corner too
    IN_ = q.evaluate("()=>IN"); fp = cat(q, 'CI_Bedroom_Bed_Single')['footprint']; hh = min(0.3, cat(q, 'CI_Bedroom_Bed_Single')['height'] / 2); got = []
    place(q, 'CI_Bedroom_Bed_Single', [2.4, 0, 2.2]); bed = item(q, 'CI_Bedroom_Bed_Single'); got.append(('placed', bed['r']))
    drag(q, grab_point(q, bed), scr(q, [IN_ + 0.1, hh, 2.2])); bed = item(q, 'CI_Bedroom_Bed_Single'); got.append(('to the door wall', bed['r']))
    for turn in (0, 90):
        drag(q, grab_point(q, bed), scr(q, [IN_, hh, IN_])); bed = item(q, 'CI_Bedroom_Bed_Single'); p = bed['pos']
        hx, hz = (fp[0] / 2, fp[1] / 2) if bed['r'] % 180 == 0 else (fp[1] / 2, fp[0] / 2)
        got.append(('corner', bed['r'], round(p['x'] - IN_ - hx, 3), round(p['z'] - IN_ - hz, 3)))
        if turn == 0: q.mouse.click(*grab_point(q, bed)); q.wait_for_timeout(300); bed = item(q, 'CI_Bedroom_Bed_Single'); got.append(('tapped', bed['r']))
    report(got == [('placed', 0), ('to the door wall', 0), ('corner', 0, 0.0, 0.0), ('tapped', 90), ('corner', 90, 0.0, 0.0)], 'a bed moves and turns like any item, into a corner either way', got)

def f_stacking(q):  # short test, owner 4 Dec: "I should be able to position these stools on top of each other, I noticed other inabilities
    # to position stuff on top of other stuff too": a stool goes on a stool's seat (wider than the seat: it stands over it), and a wall-backed
    # floor thing (a bedside table) on a table
    place(q, 'CI_Kitchen_Stool', [2.0, 0, 2.0]); s1 = items(q)[0]
    place(q, 'CI_Kitchen_Stool', q.evaluate("(u)=>__dm.topOf(u,0)", s1['uid'])); s2 = [i for i in items(q) if i['uid'] != s1['uid']]
    place(q, 'CI_Kitchen_Table', [2.6, 0, 3.2]); t = item(q, 'CI_Kitchen_Table')
    small = q.evaluate("()=>Object.keys(CAT).filter(k=>CAT[k].wall_backed&&CAT[k].placement==='Floor').sort((a,b)=>CAT[a].footprint[0]*CAT[a].footprint[1]-CAT[b].footprint[0]*CAT[b].footprint[1])[0]")
    place(q, small, q.evaluate("(u)=>__dm.topOf(u,0)", t['uid'])) if t else None; r = item(q, small)
    report(bool(s2) and s2[0]['on'] == 'CI_Kitchen_Stool' and bool(r) and r['on'] == 'CI_Kitchen_Table', 'a stool on a stool, a wall-backed thing on a table',
           (s2 and s2[0]['on'], small, r and r['on']))

def f_rug_under(q):  # short test, owner 4 Dec: "objects are as if they sink on the floor a bit" (a box on a rug): a floor thing over a rug
    # stands on the rug: raised by the rug's height (the catalog's)
    place(q, 'CI_Decor_Rug_Round', [2.0, 0, 2.0]); rug = item(q, 'CI_Decor_Rug_Round'); place(q, 'CI_Kids_ToyChest', [2.0, 0, 2.0]); box = item(q, 'CI_Kids_ToyChest')
    h = cat(q, 'CI_Decor_Rug_Round')['height']
    report(bool(rug) and bool(box) and abs(box['pos']['y'] - h) < 0.001, 'a box on a rug stands on it', (box and box['pos']['y'], h))

def f_rail_front(q):  # short look test, owner 4 Dec: "the wall horizontal decoration is making this black line at objects": a picture hung over
    # the dado rail hangs in front of it (its back at the rail's front), one away from the rail stays on the wall
    while q.evaluate("()=>__dm.look().wall") != 'PaintDado': q.mouse.click(*scr(q, [1.0, 1.8, 0.09])); q.wait_for_timeout(300)
    rail = q.evaluate("()=>{ const b=room.children.filter(o=>/^Trim_Dado/.test(o.userData.piece)&&!o.rotation.y).map(o=>new THREE.Box3().setFromObject(o)); return [Math.max(...b.map(x=>x.max.z)), Math.min(...b.map(x=>x.min.y)), Math.max(...b.map(x=>x.max.y))]; }")
    place(q, 'CI_Decor_Frame_Medium', [2.3, (rail[1] + rail[2]) / 2, 0.09]); place(q, 'CI_Decor_Frame_Small', [1.0, 2.2, 0.09])
    back = lambda id: q.evaluate("(i)=>new THREE.Box3().setFromObject(placed.find(p=>p.id===i).obj).min.z", id)
    report(back('CI_Decor_Frame_Medium') >= rail[0] - 0.001 and back('CI_Decor_Frame_Small') < rail[0] - 0.005, 'a picture over the rail hangs in front of it',
           (round(back('CI_Decor_Frame_Medium'), 3), round(back('CI_Decor_Frame_Small'), 3), round(rail[0], 3)))

FLOWS = {'page_opens_grey': f_page_opens_grey, 'save_sound': f_save_sound, 'doorway_floor': f_doorway_floor, 'on_top_outline': f_on_top_outline, 'corner_fit': f_corner_fit, 'stacking': f_stacking, 'rug_under': f_rug_under, 'rail_front': f_rail_front, 'wall_finish_end': f_wall_finish_end, 'black_outline': f_black_outline, 'hover_outline': f_hover_outline, 'cover_pattern': f_cover_pattern, 'planks_seen': f_planks_seen, 'floor_joins': f_floor_joins, 'floor_cover': f_floor_cover, 'page_layout': f_page_layout, 'items_fly': f_items_fly, 'shelf_look': f_shelf_look, 'save_look': f_save_look, 'floor_thickness': f_floor_thickness, 'wall_ends': f_wall_ends, 'no_seams': f_no_seams, 'walls_meet': f_walls_meet, 'saved_rooms_hive': f_saved_rooms_hive, 'whole_game': f_whole_game, 'random_play': f_random_play, 'group_buttons': f_group_buttons, 'floor_details': f_floor_details, 'lamp_glow': f_lamp_glow}
AS_HE_SEES = {'no_seams', 'wall_ends', 'floor_joins', 'floor_cover', 'planks_seen', 'cover_pattern', 'hover_outline'}  # look tests that need his screen and his look
HIS_SIZE = {'shelf_look', 'page_layout'}  # look tests of the page's layout at his screen size
MOVES = {'save_look', 'items_fly'}
HIS_SIZE |= {'items_fly', 'wall_finish_end'}
AS_HE_SEES |= {'black_outline', 'on_top_outline'}   # his outline is drawn only with the screen effects on  # look tests of a movement, read frame by frame: a slower game (still above 1) so a busy machine still draws enough frames
def run(names):
    with sync_playwright() as p:
        b = p.chromium.launch(args=ARGS)
        for n in (names or FLOWS):
            NOW[0] = n; t0 = time.time(); q = open_page(b, n in AS_HE_SEES or n in HIS_SIZE, n in AS_HE_SEES, 2 if n in MOVES else 8)
            try: FLOWS[n](q)
            except Exception as e: report(False, n, 'error: %s' % str(e).splitlines()[0][:140])
            print('     [%s] %.1f s' % (n, time.time() - t0)); q.context.close()
        b.close()
