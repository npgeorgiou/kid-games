# The game's tests: one browser, one page; each flow plays through the screen (mouse drags on the drawn tiles)
# and prints PASS or FAIL, its name, what it checks and what was seen. The board is read only to find lines to draw.
import pathlib
N = 5
ROW_SEED = 76
from playwright.sync_api import sync_playwright
GAME = pathlib.Path(__file__).resolve().parent.parent / 'saligarodromies.html'
SEED = "(()=>{let x=Number(location.hash.slice(1))||1;Math.random=()=>((x=(x*16807)%2147483647)-1)/2147483646})()"   # a seeded board, so a whole row can be drawn

def report(name, ok, what, seen): print('%s %s: %s (seen: %s)' % ('PASS' if ok else 'FAIL', name, what, seen), flush=True)
def grid(q): return q.evaluate("()=>{const n=performance.now();return game.boards[0].grid.map(r=>r.map(t=>[t.colour,t.picture,fallLeft(t,n)===0,t.gem]))}")  # colour, picture, landed, gem
def shared(g, line):  # gems join any line
    tiles = [g[r][c] for r, c in line if not g[r][c][3]]
    return [k for i, k in ((0, 'colour'), (1, 'picture')) if all(t[i] >= 0 and t[i] == tiles[0][i] for t in tiles)] if tiles else ['colour', 'picture']
def find_line(g, n, ok=lambda line: True):  # a line of exactly n edge-touching landed tiles that share a colour or a picture
    def walk(line):
        if len(line) == n: return line if ok(line) else None
        r, c = line[-1]
        for R, C in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
            if 0 <= R < N and 0 <= C < N and g[R][C][2] and (R, C) not in line and shared(g, line + [(R, C)]):
                got = walk(line + [(R, C)])
                if got: return got
    for r in range(N):
        for c in range(N):
            got = g[r][c][2] and walk([(r, c)])
            if got: return got
def whole_row(g):  # a whole row whose tiles share a colour or a picture
    for r in range(N):
        line = [(r, c) for c in range(N)]
        if all(g[r][c][2] and not g[r][c][3] for c in range(N)) and shared(g, line): return line
def draw(q, line):
    pts = [q.evaluate("([r,c])=>tileCentre(0,r,c)", [r, c]) for r, c in line]
    q.mouse.move(pts[0]['x'], pts[0]['y']); q.mouse.down()
    for p in pts[1:]: q.mouse.move(p['x'], p['y'], steps=5)
    q.mouse.up()
def settled(q): q.wait_for_function("()=>{const n=performance.now();return !game.melting.length && game.boards[0].grid.every(r=>r.every(t=>fallLeft(t,n)===0))}", timeout=5000, polling=50)
def start_two_players(q, hash=''):
    q.goto(GAME.as_uri() + hash); q.wait_for_timeout(300)
    q.locator('#menu .choice').first.dispatch_event('pointerdown')
    q.wait_for_function("()=>game.state==='race'", timeout=9000, polling=50)

def brought(q):   # what the level on screen brings: tile pictures, obstacles
    return q.evaluate("()=>[[...new Set(game.boards.flatMap(b=>b.grid.flat()).map(t=>t.picture).filter(i=>i>=0).map(i=>RESOURCES[i]))].sort(), game.lanes[0].obstacles.map(o=>o.kind)]")

def wanted(level):   # tile pictures and obstacles of level 0..7 (levels 6 to 8, the chase: every picture)
    kinds = [[], ['bird', 'bird'], ['bird', 'stream'], ['gap', 'bird', 'stream'], ['bird', 'frog', 'stream'], ['gap', 'stream'], ['frog', 'stream', 'bird'], ['bird', 'gap', 'frog']][level]
    pictures = {{'bird': 'strawberry', 'stream': 'leaf', 'gap': 'stick', 'frog': 'worm'}[k] for k in kinds} if level < 5 else {'leaf', 'stick', 'strawberry', 'worm'}
    return [sorted(pictures), kinds]

DOTS = {2: 2, 3: 3, 4: 5, 5: 7, 6: 9}   # the owner's rule: how many dots a line of so many tiles is worth; from the 4th tile on each gives 2
def f_lines(q):
    """A line moves the snail by the dots of its length (DOTS); a whole row turns into gems in place; a gem joins any line; a line can be
    drawn while tiles still fall."""
    global N
    q.add_init_script(SEED); start_two_players(q, '#%d' % ROW_SEED)
    N = q.evaluate("()=>N")
    row = whole_row(grid(q))
    draw(q, row); settled(q)
    g = grid(q); s = q.evaluate("()=>game.snails[0].steps")
    report('f_lines', s == DOTS[N], 'a whole row of %d moves the snail %d dots' % (N, DOTS[N]), s)
    report('f_lines', all(g[r][c][3] for r, c in row), 'the whole row turned into gems in place', [g[r][c][3] for r, c in row])
    r, c = row[-1]; other = (r - 1, c) if r else (r + 1, c)
    draw(q, row + [other])   # the five gems and any tile beside the last: a line of 6
    falling = q.evaluate("()=>{const n=performance.now();return game.boards[0].grid.some(r=>r.some(t=>fallLeft(t,n)>0))}")
    line = find_line(grid(q), 2)
    draw(q, line); settled(q)
    s = q.evaluate("()=>game.snails[0].steps"); want = DOTS[N] + DOTS[N + 1] + DOTS[2]
    report('f_lines', falling and s == want, 'gems join any tile, in a line of 6; a line drawn while tiles fall counts too: %d steps in all' % want, {'falling': falling, 'steps': s})
    has_colour = lambda line: any(not g[r][c][3] for r, c in line)   # a line of gems only shares both and counts double
    for n in (3, 4):
        while True:   # pairs low on the board change the tiles above them until it has a line of n
            g = grid(q); line = find_line(g, n, has_colour)
            if line: break
            draw(q, next(pair for low in range(N - 1, -1, -1) if (pair := find_line(g, 2, lambda line: has_colour(line) and max(r for r, c in line) >= low)))); settled(q)
        before = q.evaluate("()=>game.snails[0].steps"); draw(q, line); settled(q)
        moved = q.evaluate("()=>game.snails[0].steps") - before
        report('f_lines', moved == DOTS[n], 'a line of %d moves the snail %d dots' % (n, DOTS[n]), moved)

def f_falling(q):
    """Drawing a new line while tiles are dropping does not stop them: not the finger going down, not the line's release."""
    q.add_init_script(SEED); start_two_players(q, '#%d' % ROW_SEED); settled(q)
    draw(q, find_line(grid(q), 2, lambda line: line[0][0] == line[1][0] == N - 1) or find_line(grid(q), 2, lambda line: min(r for r, c in line) >= N - 2))   # low on the board: many tiles above drop
    q.wait_for_timeout(560)   # the tiles have popped and the ones above are in the air
    line = find_line(grid(q), 2)
    watch = "()=>{const n=performance.now();window.air=game.boards[0].grid.flat().map(t=>({t,left:fallLeft(t,clock()),start:t.fallStart,full:t.fall})).filter(a=>a.left>0.3 && a.t.fallStart<clock());return window.air.length}"
    seen = q.evaluate(watch); draw(q, line); q.wait_for_timeout(60)
    stopped = q.evaluate("()=>window.air.filter(a=>{const g=game.boards[0].grid.flat(); if(!g.includes(a.t)) return false; return a.t.fallStart>clock() || (a.t.fallStart===a.start && fallLeft(a.t,clock())>a.left-0.05)}).length")
    report('f_falling', seen > 0 and line and stopped == 0, 'tiles in the air keep dropping when a new line is drawn', [seen, stopped])

def f_depth(q):
    """At the start the two snails stand side by side: the farther one (higher on screen) is drawn first, so the nearer one covers it."""
    start_two_players(q)
    drawn = q.evaluate("""()=>new Promise(done=>{const real=ctx.drawImage, snails=[0,1].map(p=>Object.keys(PICTURES).filter(n=>n.startsWith('snail-'+p)).map(n=>PICTURES[n])), seen=[];
        ctx.drawImage=function(im,...a){const p=snails.findIndex(set=>set.includes(im)); if(p>=0) seen.push([p,a[1]]); return real.call(this,im,...a)};
        setTimeout(()=>{ctx.drawImage=real; done(seen.slice(-2))},200)})""")
    report('f_depth', len(drawn) == 2 and drawn[0][1] < drawn[1][1], 'the farther snail is drawn before the nearer one', drawn)

def f_back(q):
    """Opened the way the library opens it (written into the library's own page): the back button, pressed twice, shows the library again."""
    import tempfile
    page = pathlib.Path(tempfile.mkdtemp()) / 'library.html'; page.write_text('<p id="shelf">library</p>')
    q.goto(page.as_uri())
    q.evaluate("(html)=>setTimeout(()=>{document.open(); document.write(html); document.close()})", GAME.read_text(encoding='utf-8'))
    q.locator('#menu .choice').first.dispatch_event('pointerdown', timeout=5000)
    q.locator('#exitBtn').dispatch_event('pointerdown'); q.locator('#exitBtn').dispatch_event('pointerdown')
    q.wait_for_timeout(600)
    report('f_back', q.locator('#shelf').count() == 1, 'the library is back', q.locator('#shelf').count())

def f_sound_levels(q):
    """Every sound file is at -16 LUFS (docs/sounds.md)."""
    import subprocess, re
    for f in sorted((GAME.parent / 'art' / 'sounds').glob('*.mp3')):
        log = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', str(f), '-af', 'apad=pad_dur=1,ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
        i = float(re.findall(r'I:\s*(-?[\d.]+) LUFS', log)[-1])
        report('f_sound_levels', abs(i + 16) <= 0.4, '%s at -16 LUFS' % f.name, i)

def finished(q): q.wait_for_selector('#finished.on', timeout=60000); return q.locator('#finished .choice').count()
def tap(q, i):
    q.locator('#finished .choice').nth(i).dispatch_event('pointerdown')
    q.wait_for_function("()=>game.state!=='finished'", timeout=5000, polling=50)

def gridp(q, p): return q.evaluate("(p)=>{const n=performance.now();return game.boards[p].grid.map(r=>r.map(t=>[t.colour,t.picture,fallLeft(t,n)===0,t.gem]))}", p)
def f_two_fingers(q):
    """Both players put a finger down and drag a line at the same time (their moves interleaved): both lines are drawn and both snails move."""
    q.add_init_script(SEED); straight = lambda line: line[0][0] == line[1][0] == line[2][0] or line[0][1] == line[1][1] == line[2][1]
    for seed in range(ROW_SEED, ROW_SEED + 40):   # a board with a straight line of 3 on both sides
        start_two_players(q, '#%d' % seed); settled(q); q.wait_for_timeout(600)
        lines = [find_line(gridp(q, p), 3, straight) for p in (0, 1)]
        if all(lines): break
    cdp = q.context.new_cdp_session(q); cdp.send('Emulation.setTouchEmulationEnabled', {'enabled': True})
    pts = [[q.evaluate("([p,r,c])=>tileCentre(p,r,c)", [p, r, c]) for r, c in lines[p]] for p in (0, 1)]
    touch = lambda kind, ps: cdp.send('Input.dispatchTouchEvent', {'type': kind, 'touchPoints': [{'x': pt['x'], 'y': pt['y'], 'id': i + 1} for i, pt in ps]})
    touch('touchStart', [(0, pts[0][0]), (1, pts[1][0])])
    touch('touchMove', [(0, pts[0][2]), (1, pts[1][2])])   # one report per finger, two tiles away: the tile between must count
    q.wait_for_timeout(200); seen = [q.evaluate("()=>game.boards.map(b=>b.line.length)")]
    touch('touchEnd', []); q.wait_for_timeout(800)
    steps = q.evaluate("()=>game.snails.map(s=>s.steps)")
    report('f_two_fingers', seen[-1] == [3, 3], 'both lines get all 3 tiles when each finger reports only once, two tiles away', seen)
    report('f_two_fingers', all(v > 0 for v in steps), 'both snails move after both lines are lifted', steps)
    cdp.send('Emulation.setTouchEmulationEnabled', {'enabled': False})

def f_podium(q):
    """When a race ends, a podium stands: the winner's block is higher than the other's, a tie stands level, and the replay button is on screen."""
    start_two_players(q); q.evaluate("()=>finish([1])"); q.wait_for_function("()=>game.podiumAt!==null", timeout=5000, polling=50)
    high = q.evaluate("()=>[podiumSpot(0).high, podiumSpot(1).high]")
    apart = q.evaluate("()=>Math.abs(podiumSpot(1).x - podiumSpot(0).x) - podiumSpot(0).wide")
    report('f_podium', abs(apart) < 0.5, 'the two blocks touch', apart)
    report('f_podium', high[1] > high[0], 'the winner (player 2) stands on the higher block', high)
    report('f_podium', q.locator('#finished .btn, #finished button').count() >= 1, 'the replay button shows', q.locator('#finished button').count())
    q.evaluate("()=>{game.winners=[0,1]}"); tie = q.evaluate("()=>[podiumSpot(0).high, podiumSpot(1).high]")
    report('f_podium', tie[0] == tie[1], 'a tie stands level', tie)

def f_each_level(q):
    """Each level, started on its own, brings its pictures and obstacles; no level numbers are on screen."""
    q.goto(GAME.as_uri()); q.wait_for_timeout(300); q.locator('#menu .choice').first.dispatch_event('pointerdown')
    for n in (4, 3, 2, 1, 0):
        q.evaluate('(n)=>startRace(game.mode, game.speed, n)', n); q.wait_for_timeout(200); seen = brought(q)
        report('f_each_level', seen == wanted(n), 'level %d brings its own' % (n + 1), seen)
    report('f_each_level', q.locator('#dev').count() == 0, 'no level numbers above the track', q.locator('#dev').count())

def f_levels(q):
    """Level 1 has colours only; each next one adds an obstacle, last on the path. At the end of a race: replay or go
    to the next; the last level has replay only. In the speedrun the computer plays both snails, through every level."""
    q.goto(GAME.as_uri()); q.wait_for_timeout(300)
    report('f_levels', q.locator('#menu .choice').count() == 2, 'the menu has two buttons: two players, against the computer', q.locator('#menu .choice').count())
    q.evaluate("()=>startRace('speedrun', 'fast', 0)")   # the computer plays both snails, to go through every level
    seen = brought(q); report('f_levels', seen == wanted(0), 'level 1: no pictures, no obstacles', seen)
    gems = q.evaluate("()=>game.boards.map(b=>b.grid.flat().filter(t=>t.gem).length)")
    report('f_levels', gems == [0, 0], 'level 1: no gems at the start', gems)
    n = finished(q); report('f_levels', n == 2, 'replay and next only', n)
    tap(q, 0); seen = brought(q); report('f_levels', seen == wanted(0), 'replay stays on level 1', seen)
    for level in range(1, 8):
        finished(q); tap(q, 1); seen = brought(q); report('f_levels', seen == wanted(level), 'next: level %d' % (level + 1), seen)
        n = finished(q); winners, passed = q.evaluate("()=>[game.winners, game.eaten !== null || game.winners.every(p=>game.lanes[p].obstacles.every(o=>o.paidAt!==null))]")
        report('f_levels', passed and len(winners) == 1 and n == (1 if level == 7 else 2), 'level %d: the winner got past everything, or the chicken ate the other snail' % (level + 1), [n, winners, passed])

def f_dots(q):
    """Every tile of a lane, from its first to its last, has the same dots in the same places between its dividers."""
    q.goto(GAME.as_uri()); q.wait_for_timeout(300); q.locator('#menu .choice').first.dispatch_event('pointerdown'); q.wait_for_timeout(200)
    xs, want = q.evaluate("""()=>{ const c = CanvasRenderingContext2D.prototype, real = c.ellipse, xs = [], h = L.cell / 2, want = [];
        c.ellipse = function (x, y, rx) { if (Math.abs(rx - L.cell * 0.018) < 1e-6) xs.push(x); return real.apply(this, arguments); };
        paintBackground(); c.ellipse = real;
        for (let p = 0; p < 2; p++) for (let col = cellCol(0, p); col <= cellCol(TILES - 1, p); col++) for (let k = 0; k < SPOTS; k++) want.push(L.x0 + (col + (k + 0.5) / SPOTS) * h);
        return [xs, want]; }""")
    off = [round(a - b, 1) for a, b in zip(xs, want) if abs(a - b) > 0.5]
    report('f_dots', len(xs) == len(want) and not off, 'the same dots in every tile', [len(xs), len(want), off[:3]])

G = [None]
def f_nitro(q):
    """Every line drops a tile of what it shared into the nitro column at the top; the bottom one leaves when it is
    full. Five that share a colour turn its border golden; a tap sends the snail NITRO spots and spends the column."""
    q.add_init_script(SEED); start_two_players(q)
    drawn = []; tries = 0   # the colour of each line drawn (-1: gems only); it keeps to one colour while the board has a line of it, else the commonest colour
    while not q.evaluate("()=>nitroFull(0)") and len(drawn) < 40 and tries < 80:
        tries += 1; G[0] = grid(q); g = G[0]
        plain = lambda line: [g[r][c][0] for r, c in line if not g[r][c][3]]
        of = lambda colour: find_line(g, 2, lambda line: plain(line)[:1] == [colour] and len(plain(line)) == 2 and 'colour' in shared(g, line))   # a line that shares a picture only drops a picture tile, not a colour
        colours = [t[0] for row in g for t in row if t[2] and not t[3]]
        line = (drawn and of(drawn[-1])) or (colours and of(max(set(colours), key=colours.count)))
        if not line: q.wait_for_timeout(300); continue
        draw(q, line); settled(q); drawn.append(plain(line)[0])
    column = q.evaluate("()=>game.lanes[0].nitro.map(t=>t.gem?-1:t.colour)")
    report('f_nitro', len(drawn) >= 5 and column == drawn[-5:] and len(set(column)) == 1, 'each line drops its colour in at the top, the oldest leaves at the bottom; five of one colour turn it golden', [drawn, column])
    steps, nitro, at = q.evaluate("()=>[game.snails[0].steps, NITRO, nitroCentre(0, 2)]")
    q.mouse.click(at['x'], at['y']); q.wait_for_timeout(100)
    after, left = q.evaluate("()=>[game.snails[0].steps, game.lanes[0].nitro.length]")
    report('f_nitro', after == steps + nitro and left == 0, 'a tap on the golden column: %d spots at once, the column spent' % nitro, [steps, after, left])

def f_marks(q):
    """A picture line's resources fly to the marks of the next obstacle on the track when it wants them; a colour line gives none."""
    q.add_init_script(SEED); start_two_players(q, '#%d' % ROW_SEED)
    q.evaluate('()=>startRace(game.mode, game.speed, 4)')
    q.wait_for_function("()=>game.state==='race'", timeout=9000, polling=50); settled(q)
    G[0] = grid(q); res = q.evaluate("()=>RESOURCES")
    first = q.evaluate("()=>game.lanes[0].obstacles[0].wants")
    pict = lambda line: res[[G[0][r][c][1] for r, c in line if not G[0][r][c][3]][0]]
    line = find_line(G[0], 2, lambda line: 'picture' in shared(G[0], line))   # any picture line (it may share the colour as well): only the next obstacle takes it, and only if it wants that picture
    if not line: report('f_marks', False, 'the seeded board has a picture line', None); return
    before = q.evaluate("()=>game.lanes[0].obstacles.map(o=>o.got)")
    draw(q, line); settled(q)
    pic = res[[G[0][r][c][1] for r, c in line if not G[0][r][c][3]][0]]
    got, wants = q.evaluate("()=>[game.lanes[0].obstacles.map(o=>o.got), game.lanes[0].obstacles.map(o=>o.wants)]")
    want = [b + (2 if k == 0 and w == pic else 0) for k, (b, w) in enumerate(zip(before, wants))]
    report('f_marks', got == want, 'two %s go to the marks of the next obstacle if it wants them, else nowhere' % pic, got)
    G[0] = grid(q); line = find_line(G[0], 2, lambda line: shared(G[0], line) == ['colour'])
    draw(q, line); settled(q)
    report('f_marks', q.evaluate("()=>game.lanes[0].obstacles.map(o=>o.got)") == got, 'a colour line gives nothing', None)

def f_stacks(q):
    """Every ticket mark has the same size in every level, a stack stands centred on its tile, and no stack leaves the top of the screen or covers the other lane's stack."""
    q.add_init_script(SEED); start_two_players(q, '#%d' % ROW_SEED)
    for vw, vh in [tuple(q.evaluate('()=>[innerWidth, innerHeight]'))]:
        sizes, tops, centred, overlap = set(), [], True, False
        for lv in range(8):
            r = q.evaluate("""(lv)=>{ startRace('two', 'fast', lv); const out = { sizes: [], tops: [], centred: true, overlap: false };
              for (const p of [0, 1]) for (const o of game.lanes[p].obstacles) { const m = markLayout(o, p); out.sizes.push(+m.size.toFixed(3)); out.tops.push(markSpot(o, p, o.need - 1).y - m.size / 2); if (Math.abs(m.x - obstacleX(o, p)) > 0.01) out.centred = false; }
              for (const a of game.lanes[0].obstacles) { const b = game.lanes[1].obstacles.find(x => x.tile === a.tile); if (b && Math.abs(markLayout(a, 0).x - markLayout(b, 1).x) < markLayout(a, 0).size) out.overlap = true; }
              return out; }""", lv)
            sizes.update(r['sizes']); tops += r['tops']; centred &= r['centred']; overlap |= r['overlap']
        report('f_stacks', len(sizes) == 1 and min(tops) >= 4 and centred and not overlap, 'at %dx%d one mark size, every stack under the top of the screen, centred, the two lanes apart' % (vw, vh), [sorted(sizes), round(min(tops)), centred, overlap])

def f_chase(q):
    """Level 6: a chicken follows the track from the start; the snail it reaches first is eaten and its player loses."""
    q.add_init_script(SEED); start_two_players(q)
    q.evaluate('()=>startRace(game.mode, game.speed, 5)')
    q.wait_for_function("()=>game.state==='race'", timeout=9000, polling=50); settled(q)
    pictures = q.evaluate("()=>new Set(game.boards.flatMap(b=>b.grid.flat()).map(t=>t.picture)).size")
    for _ in range(3):
        G[0] = grid(q); draw(q, find_line(G[0], 2, lambda line: True)); settled(q)
    q.wait_for_function("()=>game.state==='finished'", timeout=30000, polling=100)
    report('f_chase', q.evaluate("()=>[game.eaten, game.winners]") == [1, [0]] and pictures == 4, 'the chicken eats the snail that stayed behind; its player loses and the other wins', q.evaluate("()=>[game.eaten, game.winners, game.chaser]"))

FLOWS = {'f_lines': f_lines, 'f_levels': f_levels, 'f_each_level': f_each_level, 'f_sound_levels': f_sound_levels, 'f_dots': f_dots, 'f_nitro': f_nitro, 'f_chase': f_chase, 'f_stacks': f_stacks, 'f_marks': f_marks, 'f_podium': f_podium, 'f_two_fingers': f_two_fingers, 'f_falling': f_falling, 'f_depth': f_depth, 'f_back': f_back}
def run(names):
    with sync_playwright() as p:
        b = p.chromium.launch(); q = b.new_page(viewport={'width': 1920, 'height': 1080})
        errors = []; q.on('pageerror', lambda e: errors.append(str(e)))
        for n in names: FLOWS[n](q)
        report('errors', not errors, 'the game throws no error in any flow', sorted(set(errors)))
        b.close()
