# The game's tests: one browser; each flow plays through the screen (taps on what is drawn) and prints PASS or FAIL, its name, what it checks and what was seen.
# The page is only read. Which tap is a good move is asked from the game's own planner (F.think), which changes nothing.
import pathlib, subprocess, sys
from playwright.sync_api import sync_playwright
HERE = pathlib.Path(__file__).resolve().parent; GAME = HERE.parent / 'dungeon-coop.html'; SPEED = 60
SEEDED = "(()=>{let x=%d;Math.random=()=>((x=(x*16807)%%2147483647)-1)/2147483646})()"

def report(name, ok, what, seen=''): print('%s %s: %s (seen: %s)' % ('PASS' if ok else 'FAIL', name, what, seen), flush=True)
def tap(q, sel):  # a finger down and up on the middle of the first one drawn
    b = q.locator(sel).first.bounding_box(); q.mouse.click(b['x'] + b['width'] / 2, b['y'] + b['height'] / 2)
def start(browser, seed=5):
    q = browser.new_page(viewport={'width': 1920, 'height': 1080}); q.errors = []; q.on('pageerror', lambda e: q.errors.append(str(e))); q.add_init_script(SEEDED % seed)
    q.goto(GAME.as_uri() + '#speed=%d' % SPEED); q.wait_for_selector('[data-beacon="0"]'); q.wait_for_timeout(60); return q
def shown(q):  # every life bar, rank and sign on the screen, and what the fight itself says
    return q.evaluate("""()=>{const s=F.state(), t={};document.querySelectorAll('.unit[data-unit]').forEach(e=>t[(e.classList.contains('enemy')?1:0)+':'+e.dataset.rank]=[e.dataset.unit,Math.round(parseFloat(e.querySelector('.life i').style.width)),e.querySelectorAll('.states span').length]);
      const w={};s.sides.flat().forEach(u=>w[u.side+':'+(u.rank+1)]=[DATA.units[u.kind].name,Math.round(100*u.life/u.max),['stun','next','block','save','ward','doom'].filter(n=>u[n]>0).length+Object.keys(u.states).length]);return [t,w]}""")
def turn(q):  # waits for a hero's turn or the end of the fight
    q.wait_for_selector('#hand .key:not(.off), .thing, [data-light], [data-go]', timeout=30000); return q.locator('#hand').count() > 0
def move(q, look=6):  # one hero's turn by taps: the ability, then whom
    o = q.evaluate("n=>{const r=+document.querySelector('.unit.hero.turn').dataset.rank-1,a=F.options(0,r),o=n?F.think(0,r,n):a[Math.floor(Math.random()*a.length)];return [o,o.ab<0?'own':ON[DATA.units[F.state().sides[0][r].kind].abilities[o.ab].on]]}", look)
    tap(q, '#hand [data-ability="%s"]' % (o[0]['ab'] if o[0]['ab'] >= 0 else 'move')); foe = o[1] in ('foe', 'foes'); r = o[0]['to'] + 1
    sel = '.unit.target.%s[data-rank="%d"]' % ('enemy' if foe else 'hero', r); tap(q, sel if o[1] in ('foe', 'own', 'friend') and q.locator(sel).count() else '.unit.target'); q.wait_for_function("()=>!document.querySelector('#hand')", timeout=5000)
def fight(q, look=6):
    wrong = []
    while turn(q):
        a, b = shown(q)
        if a != b: wrong.append((a, b))
        move(q, look)
    return wrong

def f_expedition(browser):
    """From the map to the first fire: fight, one find of three, a door, and so on; the last room's fire is lit by a tap; its hero joins."""
    q = start(browser); tap(q, '[data-beacon="3"]'); report('expedition', q.locator('.town').count() == 0, 'a beacon that is not next stays shut')
    tap(q, '[data-beacon="0"]'); q.wait_for_selector('.key.go'); tap(q, '.key.go'); rooms, wrong, finds, tries, coins = 1, [], [], 0, []
    while True:
        wrong += fight(q)
        if q.locator('[data-go]').count():
            tries += 1; before = q.evaluate('()=>[E.at,S.coins]'); q.wait_for_timeout(60); tap(q, '.key.go'); q.wait_for_function("()=>!document.querySelector('[data-go]')"); report('expedition', q.evaluate('()=>[E.at,S.coins]') == before, 'after losing, the same room starts again and the loot is kept', before)
            if tries > 6: break
            continue
        coins.append(q.evaluate('()=>S.coins'))
        if q.locator('[data-light]').count(): break
        q.wait_for_timeout(60); finds.append(q.locator('.thing').count()); had = q.evaluate('()=>[S.items.length,S.coins]'); kind = q.locator('.thing').first.get_attribute('data-find'); tap(q, '.thing'); q.wait_for_selector('.door', timeout=9000)
        now = q.evaluate('()=>[S.items.length,S.coins]'); report('expedition', (now[0] == had[0] + (kind == 'chest')) and now[1] == had[1] + (5 if kind == 'jar' else 0), 'the find gives what it shows', (kind, had, now))
        q.wait_for_timeout(60); tap(q, '.door'); rooms += 1; q.wait_for_selector('.door', state='detached', timeout=9000)
    report('expedition', not wrong, 'every life, place and sign on the screen is what the fight says', wrong[:1]); report('expedition', set(finds) == {3} and rooms == 3, 'three rooms, three things to choose from after each', (rooms, finds)); report('expedition', coins[0] >= 4, 'each fallen enemy leaves a coin', coins)
    tap(q, '[data-light]'); q.wait_for_function("()=>S.lit===1&&document.querySelector('.fire.next')", timeout=9000); report('expedition', q.locator('.fire.next').get_attribute('data-beacon') == '1' and 'Maximou' in q.evaluate('()=>S.heroes'), 'the fire is lit, the next one calls, Maximou has come', q.evaluate('()=>[S.lit,S.heroes]'))
    q.reload(); q.wait_for_selector('.fire.next'); report('expedition', q.locator('.fire.next').get_attribute('data-beacon') == '1', 'the lit fire is still lit after the game was closed'); report('expedition', not q.errors, 'no errors', q.errors[:2])

def f_town(browser):
    """Who goes and where he stands, what he carries, what he learns; everything by a tap, with the first fight's loot."""
    q = start(browser, 9); tap(q, '[data-beacon="0"]'); q.wait_for_selector('.key.go'); q.wait_for_timeout(60)
    tap(q, '[data-hero="Skoutatos"]'); report('town', q.evaluate('()=>S.party') == ['Digenes', 'Skoutatos'], 'a hero tapped takes the lit place', q.evaluate('()=>S.party'))
    tap(q, '[data-hero="Digenes"]'); report('town', q.evaluate('()=>S.party') == ['Skoutatos', 'Digenes'], 'one who already goes changes places', q.evaluate('()=>S.party'))
    tap(q, '[data-hero="Monk"]'); report('town', 'Monk' not in q.evaluate('()=>S.party'), 'a hero who has not come yet cannot be chosen')
    report('town', q.locator('.train:not(.off)').count() == 0, 'without coins nothing can be learnt', q.locator('.train:not(.off)').count())
    tap(q, '.key.go')
    for _ in range(9):   # until a chest and the price of one lesson are won
        fight(q); q.wait_for_timeout(60)
        if q.locator('[data-go]').count(): tap(q, '.key.go'); q.wait_for_function("()=>!document.querySelector('[data-go]')"); continue
        if q.locator('[data-light]').count(): break
        tap(q, '[data-find="chest"]' if q.locator('[data-find="chest"]').count() else '.thing'); q.wait_for_selector('.door', timeout=9000)
        if q.evaluate('()=>S.items.length&&S.coins>=PRICE'): break
        q.wait_for_timeout(60); tap(q, '.door'); q.wait_for_selector('.door', state='detached', timeout=9000)
    b = q.locator('.room > .key').nth(1); tap(q, '.room > .key:has-text("") >> nth=1'); report('town', q.locator('.room').count() == 1 and q.locator('.key.sure').count() == 1, 'leaving asks once'); tap(q, '.key.sure'); q.wait_for_selector('[data-beacon="0"]'); q.wait_for_timeout(60); tap(q, '[data-beacon="0"]'); q.wait_for_selector('.key.go'); q.wait_for_timeout(60)
    c = q.evaluate('()=>S.coins'); tap(q, '.train:not(.off)[data-train="0"]'); report('town', q.evaluate('()=>S.coins') == c - q.evaluate('()=>PRICE') and '1 of 2' in q.locator('.board.lit [data-train="0"]').inner_text(), 'learning costs its coins and is counted', (c, q.evaluate('()=>S.coins')))
    tap(q, '[data-item]'); w = q.evaluate('()=>S.worn[S.party[stand]]'); report('town', w and w[0] is not None, 'an item goes into the first free slot', w); tap(q, '.board.lit [data-slot="0"]'); report('town', q.evaluate('()=>S.worn[S.party[stand]][0]') is None, 'and out again by a tap')
    report('town', not q.errors, 'no errors', q.errors[:2])

def f_reading(browser):
    """What the player reads in a fight: order dots, places and damage on the abilities, a card at a tap on an enemy, the number of a hit."""
    q = start(browser, 7); tap(q, '[data-beacon="0"]'); q.wait_for_selector('.key.go'); tap(q, '.key.go'); turn(q); q.wait_for_timeout(60)
    dots = q.evaluate("()=>[[...document.querySelectorAll('.unit')].map(e=>[(e.classList.contains('enemy')?1:0)+':'+(e.dataset.rank-1),e.querySelectorAll('.dots i').length]).filter(x=>x[1]).sort((a,b)=>a[1]-b[1]).map(x=>x[0]),F.order().map(o=>o.side+':'+F.state().sides[o.side].find(u=>u.id===o.id).rank)]"); report('reading', dots[0] == dots[1] and len(dots[0]) > 0, 'dots above the heads give the order of turns', dots)
    n = q.locator('#hand [data-ability]:not([data-ability="move"]) .ranks').count(); report('reading', n == 3, 'all three abilities show their places, also those that cannot be used now', n)
    tap(q, '.unit.enemy .states'); report('reading', q.locator('#card').count() == 0, 'a tap under an enemy opens nothing')
    tap(q, '.unit.enemy .body'); name = q.locator('.unit.enemy').first.get_attribute('data-unit'); report('reading', q.locator('#card h2').inner_text() == name and q.locator('#card .ranks').count() >= 1, 'a tap on an enemy shows its abilities', name); q.mouse.click(960, 30); report('reading', q.locator('#card').count() == 0, 'the next tap closes it')
    q.evaluate("()=>{window.said=[];window.lost=[];const f=float,g=setLife;new MutationObserver(l=>l.forEach(m=>m.addedNodes.forEach(n=>n.classList&&n.classList.contains('hurt')&&said.push(+n.textContent.slice(1))))).observe(stage,{childList:true,subtree:true});const h=F.happened;F.happened=()=>{const r=h();r.forEach(x=>x.what==='lose'&&lost.push(x.b));return r}}")
    for _ in range(3):
        if turn(q): move(q)
    turn(q); q.wait_for_timeout(200); a, b = q.evaluate('()=>[said,lost]'); report('reading', len(b) > 0 and sorted(a) == sorted(b), 'every loss of life rises as its number', (a, b)); report('reading', not q.errors, 'no errors', q.errors[:2])

def f_random(browser):
    """Fights played with random taps on what may be tapped: the screen always shows the fight, and every fight ends."""
    wrong, ended, q = [], 0, None
    for seed in (3, 11):
        q = start(browser, seed); tap(q, '[data-beacon="0"]'); q.wait_for_selector('.key.go'); tap(q, '.key.go'); wrong += fight(q, 0); ended += q.locator('.thing, [data-go]').count() > 0; wrong += q.errors; q.close()
    report('random', ended == 2 and not wrong, 'two random fights end and are shown rightly', (ended, wrong[:1]))

def f_pictures(browser):
    """Everyone has a picture, icons and words; no ability repeats; the fight keeps the rules of design.md."""
    q = start(browser); bad = q.evaluate("()=>[...DATA.units.filter(u=>!LOOKS[u.name]||!figure(u.name).includes('</svg>')||u.abilities.some(a=>!a.name||/undefined|NaN/.test(does(a))||u.side==='hero'&&!ICONS[a.icon])).map(u=>u.name),...DATA.items.filter(i=>!ICONS[i.icon]||/undefined|NaN/.test(aboutItem(i))).map(i=>i.name)]")
    n = q.evaluate("()=>[DATA.units.filter(u=>u.side==='hero').length,DATA.units.filter(u=>u.side==='enemy').length,new Set(DATA.units.map(u=>u.faction)).size]"); report('pictures', not bad and n == [12, 60, 12], '12 heroes and 60 enemies of 12 factions, each with picture and names', (n, bad))
    fit = q.evaluate("""()=>{const long=(cls,html,w,h)=>{const e=el(cls,html,{left:0,top:0,width:w+'px',height:h+'px'});stage.append(e);const t=e.querySelector('.tx');const bad=t.offsetTop+t.scrollHeight>h;e.remove();return bad}
      return DATA.units.filter(u=>u.side==='hero').flatMap(u=>u.abilities.filter(a=>long('row',`<div class="tx">${ranks(a)}<b>${title(a.name)}</b><br>${does(a)}</div>`,352,139)).map(a=>u.name+': '+a.name))}"""); report('pictures', not fit, 'the words of every ability of a hero fit on his card', fit)
    for ask in ('test', 'same'): out = subprocess.run([sys.executable, str(HERE / 'playtest.py'), ask], capture_output=True, text=True).stdout.strip(); report('pictures', out.startswith('PASS'), 'playtest.py ' + ask, out[:200])

FLOWS = {'expedition': f_expedition, 'town': f_town, 'reading': f_reading, 'random': f_random, 'pictures': f_pictures}
def run(names):
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path='/usr/bin/google-chrome' if pathlib.Path('/usr/bin/google-chrome').exists() else None)
        for n in names:
            try: FLOWS[n](b)
            except Exception as e: report(n, False, 'plays to its end', repr(e)[:400])
        b.close()
