# The game's tests: one browser, one page; each flow plays through the screen (mouse drags on the drawn tiles)
# and prints PASS or FAIL, its name, what it checks and what was seen. The board is read only to find lines to draw.
import pathlib
from playwright.sync_api import sync_playwright
GAME = pathlib.Path(__file__).resolve().parent.parent / 'saligarodromies.html'
VALUE = {'colour': 1, 'picture': 2, 'both': 3}   # steps per tile, design.md

def report(name, ok, what, seen): print('%s %s: %s (seen: %s)' % ('PASS' if ok else 'FAIL', name, what, seen), flush=True)
def grid(q): return q.evaluate("()=>game.boards[0].grid.map(r=>r.map(t=>[t.colour,t.picture]))")
def shared(g, line):
    a = g[line[0][0]][line[0][1]]
    return [k for i, k in ((0, 'colour'), (1, 'picture')) if all(g[r][c][i] == a[i] for r, c in line)]
def find_line(g, n):  # a line of exactly n edge-touching tiles that share a colour or a picture
    def walk(line):
        if len(line) == n: return line
        r, c = line[-1]
        for R, C in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
            if 0 <= R < 6 and 0 <= C < 6 and (R, C) not in line and shared(g, line + [(R, C)]):
                got = walk(line + [(R, C)])
                if got: return got
    for r in range(6):
        for c in range(6):
            got = walk([(r, c)])
            if got: return got
def value(g, line):
    k = shared(g, line); return VALUE['both' if len(k) == 2 else k[0]] * len(line)
def draw(q, line):
    pts = [q.evaluate("([r,c])=>tileCentre(0,r,c)", [r, c]) for r, c in line]
    q.mouse.move(pts[0]['x'], pts[0]['y']); q.mouse.down()
    for p in pts[1:]: q.mouse.move(p['x'], p['y'], steps=5)
    q.mouse.up()
def settled(q): q.wait_for_function("()=>!game.sparks.length && !game.boards[0].pencilFx.length && performance.now() > game.boards[0].busyUntil", timeout=5000, polling=50)
def start_two_players(q):
    q.goto(GAME.as_uri()); q.wait_for_timeout(300)
    q.locator('#menu .choice').first.dispatch_event('pointerdown')
    q.wait_for_function("()=>game.state==='race'", timeout=5000, polling=50)

def f_lines_and_pencils(q):
    """A short line costs a pencil, a longer one gives it back; the snail moves the line's steps."""
    start_two_players(q)
    g = grid(q); line = find_line(g, 2); want = value(g, line)
    draw(q, line); settled(q)
    s = q.evaluate("()=>({steps: game.snails[0].steps, pencils: game.boards[0].pencils})")
    report('f_lines_and_pencils', s == {'steps': want, 'pencils': 2}, 'a 2-tile line moves the snail its steps and uses a pencil (expected %d steps, 2 pencils)' % want, s)
    g = grid(q); line = find_line(g, 3) or find_line(g, 2); want += value(g, line); pencils = 2 if len(line) == 3 else 1
    draw(q, line); settled(q)
    s = q.evaluate("()=>({steps: game.snails[0].steps, pencils: game.boards[0].pencils})")
    report('f_lines_and_pencils', s == {'steps': want, 'pencils': pencils}, 'a %d-tile line: %d steps in all, %d pencils' % (len(line), want, pencils), s)

FLOWS = {'f_lines_and_pencils': f_lines_and_pencils}
def run(names):
    with sync_playwright() as p:
        b = p.chromium.launch(); q = b.new_page(viewport={'width': 1920, 'height': 1080})
        for n in names: FLOWS[n](q)
        b.close()
