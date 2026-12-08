# The game's tests: one browser, one page; each flow plays through the screen (mouse drags on the drawn tiles)
# and prints PASS or FAIL, its name, what it checks and what was seen. The board is read only to find lines to draw.
import pathlib
from playwright.sync_api import sync_playwright
GAME = pathlib.Path(__file__).resolve().parent.parent / 'saligarodromies.html'
VALUE = {'colour': 1, 'picture': 2, 'both': 3}   # steps per tile, design.md

def report(name, ok, what, seen): print('%s %s: %s (seen: %s)' % ('PASS' if ok else 'FAIL', name, what, seen), flush=True)
def grid(q): return q.evaluate("()=>{const n=performance.now();return game.boards[0].grid.map(r=>r.map(t=>[t.colour,t.picture,fallLeft(t,n)===0]))}")  # colour, picture, landed
def shared(g, line):
    a = g[line[0][0]][line[0][1]]
    return [k for i, k in ((0, 'colour'), (1, 'picture')) if all(g[r][c][i] == a[i] for r, c in line)]
def find_line(g, n):  # a line of exactly n edge-touching landed tiles that share a colour or a picture
    def walk(line):
        if len(line) == n: return line
        r, c = line[-1]
        for R, C in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
            if 0 <= R < 6 and 0 <= C < 6 and g[R][C][2] and (R, C) not in line and shared(g, line + [(R, C)]):
                got = walk(line + [(R, C)])
                if got: return got
    for r in range(6):
        for c in range(6):
            got = g[r][c][2] and walk([(r, c)])
            if got: return got
def value(g, line):
    k = shared(g, line); return VALUE['both' if len(k) == 2 else k[0]] * len(line)
def draw(q, line):
    pts = [q.evaluate("([r,c])=>tileCentre(0,r,c)", [r, c]) for r, c in line]
    q.mouse.move(pts[0]['x'], pts[0]['y']); q.mouse.down()
    for p in pts[1:]: q.mouse.move(p['x'], p['y'], steps=5)
    q.mouse.up()
def settled(q): q.wait_for_function("()=>{const n=performance.now();return !game.sparks.length && game.boards[0].grid.every(r=>r.every(t=>fallLeft(t,n)===0))}", timeout=5000, polling=50)
def pencils(q): return q.evaluate("()=>game.boards[0].pencils")
def start_two_players(q):
    q.goto(GAME.as_uri()); q.wait_for_timeout(300)
    q.locator('#menu .choice').first.dispatch_event('pointerdown')
    q.wait_for_function("()=>game.state==='race'", timeout=5000, polling=50)

def f_lines_and_pencils(q):
    """Start with one pencil, a new one every second up to the slots; every line uses one; the snail moves the
    line's steps; a line can be drawn while tiles still fall."""
    start_two_players(q)
    every, most = q.evaluate("()=>[PENCIL_EVERY_MS, PENCILS]")
    report('f_lines_and_pencils', pencils(q) == 1, 'the race starts with one pencil', pencils(q))
    t0 = q.evaluate("()=>performance.now()")
    q.wait_for_function("()=>game.boards[0].pencils===2", timeout=5000, polling=20)
    gap = q.evaluate("()=>performance.now()") - t0
    report('f_lines_and_pencils', every * 0.8 < gap < every * 1.4, 'a second pencil drops in after about %d ms' % every, round(gap))
    q.wait_for_function("()=>game.boards[0].pencils===%d" % most, timeout=5000, polling=20)
    q.wait_for_timeout(every * 1.3)
    report('f_lines_and_pencils', pencils(q) == most, 'no more than %d pencils' % most, pencils(q))
    g = grid(q); line = find_line(g, 2); want = value(g, line)
    draw(q, line)
    report('f_lines_and_pencils', pencils(q) == most - 1, 'a line uses a pencil', pencils(q))
    falling = q.evaluate("()=>{const n=performance.now();return game.boards[0].grid.some(r=>r.some(t=>fallLeft(t,n)>0))}")
    g = grid(q); line = find_line(g, 2); want += value(g, line)
    draw(q, line); settled(q)
    s = q.evaluate("()=>game.snails[0].steps")
    report('f_lines_and_pencils', falling and s == want, 'a second line drawn while tiles fall counts too: %d steps in all' % want, {'falling': falling, 'steps': s})

FLOWS = {'f_lines_and_pencils': f_lines_and_pencils}
def run(names):
    with sync_playwright() as p:
        b = p.chromium.launch(); q = b.new_page(viewport={'width': 1920, 'height': 1080})
        for n in names: FLOWS[n](q)
        b.close()
