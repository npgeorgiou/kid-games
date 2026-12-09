# The game's tests: one browser, one page; each flow plays through the screen (mouse drags on the drawn tiles)
# and prints PASS or FAIL, its name, what it checks and what was seen. The board is read only to find lines to draw.
import pathlib
N = 5
ROW_SEED = 2
from playwright.sync_api import sync_playwright
GAME = pathlib.Path(__file__).resolve().parent.parent / 'saligarodromies.html'
SEED = "(()=>{let x=Number(location.hash.slice(1))||1;Math.random=()=>((x=(x*16807)%2147483647)-1)/2147483646})()"   # a seeded board, so a whole row can be drawn

def report(name, ok, what, seen): print('%s %s: %s (seen: %s)' % ('PASS' if ok else 'FAIL', name, what, seen), flush=True)
def grid(q): return q.evaluate("()=>{const n=performance.now();return game.boards[0].grid.map(r=>r.map(t=>[t.colour,t.picture,fallLeft(t,n)===0,t.gem]))}")  # colour, picture, landed, gem
def shared(g, line):  # gems join any line
    tiles = [g[r][c] for r, c in line if not g[r][c][3]]
    return [k for i, k in ((0, 'colour'), (1, 'picture')) if all(t[i] == tiles[0][i] for t in tiles)] if tiles else ['colour', 'picture']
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
        if all(g[r][c][2] for c in range(N)) and shared(g, line): return line
def draw(q, line):
    pts = [q.evaluate("([r,c])=>tileCentre(0,r,c)", [r, c]) for r, c in line]
    q.mouse.move(pts[0]['x'], pts[0]['y']); q.mouse.down()
    for p in pts[1:]: q.mouse.move(p['x'], p['y'], steps=5)
    q.mouse.up()
def settled(q): q.wait_for_function("()=>{const n=performance.now();return !game.melting.length && game.boards[0].grid.every(r=>r.every(t=>fallLeft(t,n)===0))}", timeout=5000, polling=50)
def start_two_players(q, hash=''):
    q.goto(GAME.as_uri() + hash); q.wait_for_timeout(300)
    q.locator('#menu .choice').first.dispatch_event('pointerdown')
    q.wait_for_function("()=>game.state==='race'", timeout=5000, polling=50)

def f_lines(q):
    """Every tile moves the snail one step; a whole row turns into gems in place; a gem joins any line; a line can be
    drawn while tiles still fall; the reset button gives a new board once."""
    global N
    q.add_init_script(SEED); start_two_players(q, '#%d' % ROW_SEED)
    N, per = q.evaluate("()=>[N, STEP_PER_TILE]")
    row = whole_row(grid(q))
    draw(q, row); settled(q)
    g = grid(q); s = q.evaluate("()=>game.snails[0].steps")
    report('f_lines', s == per * N, 'a whole row moves the snail one step per tile', s)
    report('f_lines', all(g[r][c][3] for r, c in row), 'the whole row turned into gems in place', [g[r][c][3] for r, c in row])
    r, c = row[0]; other = (r - 1, c) if r else (r + 1, c)
    draw(q, [(r, c), other])   # a gem and any tile beside it
    falling = q.evaluate("()=>{const n=performance.now();return game.boards[0].grid.some(r=>r.some(t=>fallLeft(t,n)>0))}")
    line = find_line(grid(q), 2)
    draw(q, line); settled(q)
    s = q.evaluate("()=>game.snails[0].steps"); want = per * (N + 2 + len(line))
    report('f_lines', falling and s == want, 'a gem joins any tile; a line drawn while tiles fall counts too: %d steps in all' % want, {'falling': falling, 'steps': s})
    before = grid(q); q.locator('#reset0').dispatch_event('pointerdown'); settled(q)
    shown = q.evaluate("()=>getComputedStyle(document.getElementById('reset0')).visibility")
    report('f_lines', grid(q) != before and shown == 'hidden', 'the reset button gives a new board, then goes away', shown)

def f_sound_levels(q):
    """Every sound file is at -16 LUFS (docs/sounds.md)."""
    import subprocess, re
    for f in sorted((GAME.parent / 'art' / 'sounds').glob('*.mp3')):
        log = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', str(f), '-af', 'apad=pad_dur=1,ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
        i = float(re.findall(r'I:\s*(-?[\d.]+) LUFS', log)[-1])
        report('f_sound_levels', abs(i + 16) <= 0.4, '%s at -16 LUFS' % f.name, i)

def collects(g, line):  # the resource a line collects: its shared picture, or None
    tiles = [g[r][c] for r, c in line if not g[r][c][3]]
    return tiles[0][1] if tiles and 'picture' in shared(g, line) else None
def any_line(g, ok):
    for n in (4, 3, 2):
        got = find_line(g, n, ok)
        if got: return got
def f_obstacles(q):
    """A player keeps at most 4 of each resource; at the stream the snail gives the leaves it has and waits; leaves
    collected there go to the stream; with all it wants, the leaf raft takes the snail across at once."""
    q.add_init_script(SEED); start_two_players(q, '#%d' % ROW_SEED)
    at, wants, most, cross, leaf = q.evaluate("()=>[OBSTACLES[0].at, WANTS, RES_MAX, CROSS, RESOURCES.indexOf(OBSTACLES[0].wants)]")
    state = lambda: q.evaluate("()=>({steps: game.snails[0].steps, leaves: game.lanes[0].res.leaf, got: game.lanes[0].obstacles[0].got, most: Math.max(...Object.values(game.lanes[0].res))})")
    kept = 0
    for _ in range(30):   # lines until the snail stands at the stream
        st = state(); kept = max(kept, st['most'])
        if st['steps'] >= at: break
        g = grid(q); draw(q, any_line(g, lambda l: True)); settled(q)
    report('f_obstacles', kept <= most, 'no more than %d of a resource is kept' % most, kept)
    st = state()
    report('f_obstacles', st['steps'] == at and st['leaves'] == 0 and st['got'] < wants, 'at the stream the snail gives the leaves it has and waits', st)
    for _ in range(30):   # leaf lines at the stream until it has all it wants
        g = grid(q); line = any_line(g, lambda l: collects(g, l) == leaf) or any_line(g, lambda l: True)
        draw(q, line); settled(q); st = state()
        if st['steps'] > at: break
    report('f_obstacles', st['steps'] >= at + cross, 'with all the leaves the raft takes the snail across the stream at once', st)

FLOWS = {'f_lines': f_lines, 'f_obstacles': f_obstacles, 'f_sound_levels': f_sound_levels}
def run(names):
    with sync_playwright() as p:
        b = p.chromium.launch(); q = b.new_page(viewport={'width': 1920, 'height': 1080})
        for n in names: FLOWS[n](q)
        b.close()
