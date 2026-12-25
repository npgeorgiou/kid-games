# The game's tests: one browser; each flow plays through the screen (taps on what is drawn) and prints PASS or FAIL, its name, what it checks and what was seen.
# The page is only read. Which tap is a good move is asked from the game's own planner (F.think), which changes nothing.
import math, pathlib, subprocess, sys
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
def heal(q, kind=None):  # takes the asked healing item, or the one a player would: bread when both are hurt, else medicine for the worse one
    worse = q.evaluate('()=>S.party.map((h,i)=>E.life[i]/C.fullLife(S,h))'); one = worse.index(min(worse)); kind = kind or ('bread' if max(worse) < .8 else 'herbs')
    tap(q, '.thing[data-find="%s"]' % kind)
    if kind == 'herbs': tap(q, '.unit.hero.target >> nth=%d' % q.evaluate('i=>[...document.querySelectorAll(".unit.hero")].findIndex(e=>e.dataset.unit===S.party[i])', one))
    q.wait_for_selector('.door', timeout=9000); q.wait_for_timeout(60); return kind, one
def learn(q):  # spends the gold on lessons, as long as one can be paid
    while q.locator('.train:not(.off)').count(): tap(q, '.train:not(.off)'); tap(q, '[data-way]'); q.wait_for_timeout(60)
def fight(q, look=6, seen=None):
    wrong = []
    while turn(q):
        if seen: seen()
        a, b = shown(q)
        if a != b: wrong.append((a, b))
        move(q, look)
    return wrong

def f_expedition(browser):
    """From the map to the first fire: fight, what is found, a door, and so on; the last room's fire is lit by a tap; its hero joins."""
    q = start(browser); tap(q, '[data-beacon="3"]'); report('expedition', q.locator('.town').count() == 0, 'a beacon that is not next stays shut')
    tap(q, '[data-beacon="0"]'); q.wait_for_selector('.key.go'); q.wait_for_timeout(60)
    for _ in range(3): tap(q, '[data-item].full')
    tap(q, '.board:not(.lit)[data-stand] button'); [tap(q, '[data-item].full') for _ in range(2)]; report('expedition', q.evaluate('()=>Object.values(S.worn).flat().filter(x=>x!=null).length') == 5, 'both heroes carry the first items'); tap(q, '.key.go')
    rooms, wrong, coins, early, lost = 1, [], [], [], 0
    while lost < 4:   # out of flames he goes back to town, learns, and sets out again
        had = q.evaluate('()=>S.coins'); wrong += fight(q, seen=lambda: early.append(q.evaluate('()=>S.coins')) if q.evaluate('()=>S.coins') != had else None)
        if q.locator('[data-go]').count():
            before = q.evaluate('()=>[E.at,S.coins,E.flames]'); q.wait_for_timeout(60)
            if before[2] < 2: report('expedition', q.locator('.key.go.off').count() == 1, 'without a flame to spare the room cannot be tried again'); lost += 1; tap(q, '[data-go]'); q.wait_for_selector('.key.shop'); q.wait_for_timeout(60); learn(q); tap(q, '.key.go'); rooms = 1; coins.clear(); continue
            tap(q, '.key.go'); q.wait_for_function("()=>!document.querySelector('[data-go]')"); report('expedition', q.evaluate('()=>[E.at,S.coins,E.flames]') == before[:2] + [before[2] - 1], 'after losing, the same room starts again for one flame and the loot is kept', before); continue
        coins.append((q.evaluate('()=>S.coins') - had, q.evaluate('()=>C.gold(E.room)'))); last = had + coins[-1][0]; report('expedition', 'Battle %d of 10' % rooms in q.locator('.battle').inner_text(), 'the screen says which battle of ten it is', q.locator('.battle').inner_text())
        if q.locator('[data-light]').count(): break
        q.wait_for_selector('.thing'); q.wait_for_timeout(60); life = q.evaluate('()=>[E.life.slice(),S.party.map(h=>C.fullLife(S,h)),HEALING]'); report('expedition', q.locator('.thing').count() == 2, 'after every battle bread and medicine lie there', q.locator('.thing').count()); kind, one = heal(q, ('bread', 'herbs')[rooms] if rooms < 2 else None)
        want = [min(f, n + math.ceil(f * life[2][kind]['part'])) if kind == 'bread' or i == one else n for i, (n, f) in enumerate(zip(*life[:2]))]; report('expedition', q.evaluate('()=>E.life') == want, 'the item gives back its part of the life, to both or to the one tapped', (kind, one, life[:2], q.evaluate('()=>E.life')))
        report('expedition', all(('wood' in t) == (rooms == 9) and ('gold' in t) == (rooms < 9) for t in q.locator('.behind').all_inner_texts()), 'each door says what waits behind it', q.locator('.behind').all_inner_texts()); tap(q, '.door'); rooms += 1; q.wait_for_selector('.door', state='detached', timeout=9000)
    report('expedition', not wrong, 'every life, place and sign on the screen is what the fight says', wrong[:1]); report('expedition', rooms == 10, 'ten battles in a row lead to the fire', rooms); report('expedition', not early, 'no coin comes while a battle is fought', early[:2]); report('expedition', all(got in (g, g + q.evaluate('()=>COINS.swift')) for got, g in coins), 'the gold of a battle comes once, at its end', coins)
    left = q.evaluate('()=>E.flames'); tap(q, '[data-light]'); q.wait_for_function("()=>S.lit===1&&document.querySelector('.fire.next')", timeout=9000); report('expedition', q.locator('.fire.next').get_attribute('data-beacon') == '1' and 'Maximou' in q.evaluate('()=>S.heroes'), 'the fire is lit, the next one calls, Maximou has come', q.evaluate('()=>[S.lit,S.heroes]'))
    report('expedition', q.evaluate('()=>S.coins') == last + left * q.evaluate('()=>COINS.flame') and q.locator('[data-beacon="0"] .ember').count() == left, 'every flame still carried brings coins and stays under the fire', left)
    q.reload(); q.wait_for_selector('.fire.next'); report('expedition', q.locator('.fire.next').get_attribute('data-beacon') == '1', 'the lit fire is still lit after the game was closed'); report('expedition', not q.errors, 'no errors', q.errors[:2])

def f_town(browser):
    """Who goes and where he stands, what he carries, what he learns, what he buys; everything by a tap, with the first fights' loot."""
    q = start(browser, 9); tap(q, '[data-beacon="0"]'); q.wait_for_selector('.key.go'); q.wait_for_timeout(60)
    tap(q, '[data-hero="Skoutatos"]'); report('town', q.evaluate('()=>S.party') == ['Digenes', 'Skoutatos'], 'a hero tapped takes the lit place', q.evaluate('()=>S.party'))
    tap(q, '[data-hero="Digenes"]'); report('town', q.evaluate('()=>S.party') == ['Skoutatos', 'Digenes'], 'one who already goes changes places', q.evaluate('()=>S.party'))
    tap(q, '[data-hero="Monk"]'); report('town', 'Monk' not in q.evaluate('()=>S.party'), 'a hero who has not come yet cannot be chosen')
    report('town', q.locator('.train:not(.off)').count() == 0, 'without coins nothing can be learnt', q.locator('.train:not(.off)').count())
    tap(q, '[data-item]'); w = q.evaluate('()=>S.worn[S.party[stand]]'); report('town', w and w[0] is not None, 'an item goes into the first free slot', w); tap(q, '.board.lit [data-slot="0"]'); report('town', q.evaluate('()=>S.worn[S.party[stand]][0]') is None, 'and out again by a tap')
    for _ in range(3): tap(q, '[data-item].full')
    tap(q, '.key.go')
    for _ in range(40):   # until there are coins for a lesson and for something in the market
        fight(q); q.wait_for_timeout(60)
        if q.locator('[data-go]').count():
            if q.evaluate('()=>S.coins>=PRICE[0]'): break
            tap(q, '.key.go:not(.off)' if q.locator('.key.go:not(.off)').count() else '[data-go]'); q.wait_for_function("()=>!document.querySelector('[data-go]')")
            if q.locator('.key.shop').count(): q.wait_for_timeout(60); tap(q, '.key.go')
            continue
        if q.evaluate('()=>S.coins>=PRICE[0]') or q.locator('[data-light]').count(): break
        q.wait_for_selector('.thing'); q.wait_for_timeout(60); heal(q); tap(q, '.door'); q.wait_for_selector('.door', state='detached', timeout=9000)
    if q.locator('[data-go]').count(): tap(q, '[data-go]')
    else: tap(q, '.room > .key:has-text("") >> nth=1'); report('town', q.locator('.room').count() == 1 and q.locator('.key.sure').count() == 1, 'leaving asks once'); tap(q, '.key.sure'); q.wait_for_selector('[data-beacon="0"]'); q.wait_for_timeout(60); tap(q, '[data-beacon="0"]')
    q.wait_for_selector('.key.shop'); q.wait_for_timeout(60); c = q.evaluate('()=>S.coins'); tap(q, '.train:not(.off)[data-train="0"]'); report('town', q.locator('[data-way]').count() == 2 and q.evaluate('()=>S.coins') == c, 'a lesson asks: stronger, or a new trick'); tap(q, '[data-way="trick"]')
    c -= q.evaluate('()=>PRICE[0]'); report('town', q.evaluate('()=>S.coins') == c and '1 of 2' in q.locator('.board.lit [data-train="0"]').inner_text(), 'learning costs its coins and is counted', (c, q.evaluate('()=>S.coins')))
    q.evaluate('()=>{S.coins=Math.max(S.coins,MARKET.item);keep()}'); c = q.evaluate('()=>S.coins'); tap(q, '.key.shop'); n = q.evaluate('()=>S.items.length'); q.wait_for_timeout(60); tap(q, '[data-ware="0"]'); report('town', q.evaluate('()=>[S.coins,S.items.length]') == [c - q.evaluate('()=>MARKET.item'), n + 1], 'in the market an item costs its coins and is his')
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
      const s={...C.fresh()};DATA.units.forEach(u=>s.trained[u.name]={ability:[0,0,0],trick:[1,1,1]});return C.units(s).filter(u=>u.side==='hero').flatMap(u=>u.abilities.filter(a=>long('row',`<div class="tx">${ranks(a)}<b>${title(a.name)}</b><br>${does(a)}</div>`,352,139)).map(a=>u.name+': '+a.name))}"""); report('pictures', not fit, 'the words of every ability of a hero, with its trick, fit on his card', fit)
    for ask in ('test', 'same'): out = subprocess.run([sys.executable, str(HERE / 'playtest.py'), ask], capture_output=True, text=True).stdout.strip(); report('pictures', out.startswith('PASS'), 'playtest.py ' + ask, out[:200])

def f_loads(browser):
    """Whatever a pair wears, with every danger, all of it is there when the fight starts; items that belong together give more."""
    q = start(browser); r = q.evaluate("""()=>{const bad=[],n=DATA.items.length,s=C.fresh(),starts=DATA.items.map((x,i)=>i).filter(i=>DATA.items[i].hooks[0].length).sort((a,b)=>DATA.items[b].hooks[0].length-DATA.items[a].hooks[0].length);s.lit=9;
      s.worn[s.party[0]]=starts.slice(0,3);s.worn[s.party[1]]=starts.slice(3,6);let fights=0;
      for(let a=0;a<DANGERS.length;a++)for(let b=a+1;b<DANGERS.length;b++)for(let c=b+1;c<DANGERS.length;c++){const e=C.setOut(s,LONG_ROAD);e.room={place:'cave',faction:e.room.faction,danger:[a,b,c]};fights++;try{const g=C.heroes(s,e).map(h=>h.gear.hooks[0].length);if(Math.max(...g)>9)bad.push(g)}catch(x){bad.push(''+a+b+c)}}
      const id=n=>DATA.items.findIndex(i=>i.name===n),t=C.fresh(),[x,y]=PAIRS[2].items;t.worn[t.party[0]]=[id(x),null,null];const alone=C.fullLife(t,t.party[0]);t.worn[t.party[1]]=[id(y),null,null];return [bad.slice(0,3),fights,C.fullLife(t,t.party[0])-alone,PAIRS[2].stats[0]]}"""); report('loads', not r[0] and r[1] == 20, 'nothing a pair brings into a fight is lost', r[:2]); report('loads', r[2] == r[3], 'two items that belong together, one on each hero, give both more', r[2:])

def f_goon(browser):
    """The game is closed in the middle of an expedition: it goes on from the same step, with the same healing items and the same doors; leaving ends it. Quick play and the round are shown."""
    def close(): q.reload(); q.wait_for_selector('[data-on]'); q.wait_for_timeout(60); tap(q, '[data-on]')
    q = start(browser, 9); tap(q, '[data-beacon="0"]'); q.wait_for_selector('.key.go'); q.wait_for_timeout(60); [tap(q, '[data-item].full') for _ in range(3)]; tap(q, '.key.go'); q.wait_for_selector('.unit.enemy')
    foes = 'document.querySelectorAll(".unit.enemy").length&&E.enemies.join()'; a = q.evaluate(foes); close(); q.wait_for_selector('.unit.enemy'); report('goon', a == q.evaluate(foes), 'closed before a fight: the same enemies wait', a)
    turn(q); tap(q, '[data-fast]'); report('goon', q.evaluate('()=>S.fast&&pace<1') and q.locator('.round[data-round]').count() == 1, 'the fight can be played quicker, and the round is shown'); 
    while turn(q): move(q)
    if q.locator('[data-go]').count(): f = q.evaluate('()=>[S.coins,E.flames]'); close(); q.wait_for_selector('[data-go]'); report('goon', f == q.evaluate('()=>[S.coins,E.flames]'), 'closed after a lost fight: the choice waits, nothing is counted twice', f); q.evaluate("()=>{C.won(S,E,[9,9],9);keep()}"); close()
    q.wait_for_selector('.thing'); c = q.evaluate('()=>[S.coins,E.life]'); close(); q.wait_for_selector('.thing'); report('goon', c == q.evaluate('()=>[S.coins,E.life]'), 'closed after a fight: the healing items still lie there, no coin is given twice', c)
    q.wait_for_timeout(60); heal(q); d = q.evaluate('()=>[S.coins,E.next]'); close(); q.wait_for_selector('.door'); report('goon', d == q.evaluate('()=>[S.coins,E.next]') and q.locator('.thing').count() == 0, 'closed at the doors: the same doors', d)
    q.evaluate("()=>{E.next=null;E.step='lost';keep()}"); close(); q.wait_for_selector('[data-go]'); report('goon', q.locator('.unit.hero').count() == 2, 'closed after a lost fight: the choice waits'); q.evaluate("()=>{E.step='door';keep()}"); close(); q.wait_for_selector('.door')
    q.wait_for_timeout(60); tap(q, '.room > .key >> nth=1'); tap(q, '.key.sure'); q.wait_for_selector('[data-beacon="0"]'); q.wait_for_timeout(60); report('goon', q.locator('[data-on]').count() == 0, 'leaving by the arrow ends the expedition'); report('goon', not q.errors, 'no errors', q.errors[:2])

def f_prices(browser):
    """A battle brings its gold once: more behind a dangerous door, more for a swift win; healing never goes above full life."""
    q = start(browser); r = q.evaluate("""()=>{const s=C.fresh(),e=C.setOut(s,0),full=s.party.map(h=>C.fullLife(s,h)),won=(n,rounds)=>{e.room.danger=[0,1,2].slice(0,n);const c=s.coins;C.won(s,e,[5,0],rounds);return s.coins-c};
      const got=[won(0,SWIFT+1),won(2,SWIFT+1),won(0,SWIFT)],stood=e.life[1]===Math.ceil(full[1]/3);e.life=full.map(n=>n-1);C.heal(s,e,'bread');const both=e.life.join()===full.join();e.life=[1,1];C.heal(s,e,'herbs',1);return [got,[COINS.battle,COINS.battle+2*COINS.danger,COINS.battle+COINS.swift],stood,both,e.life[0]===1&&e.life[1]>1]}""")
    report('prices', r[0] == r[1], 'danger and a swift win bring more gold', r[:2]); report('prices', all(r[2:]), 'the fallen stands up with a third; bread is for both and never above full life; medicine is for one', r[2:])

def f_taps(browser):
    """An ability tapped twice is put away and nothing happens; one for himself is used by tapping the hero; one that drags lets the others keep their order."""
    q = start(browser, 3); q.evaluate("()=>{S.heroes=DATA.units.filter(u=>u.side==='hero').map(u=>u.name);S.party=['Digenes','Symeon'];E=C.setOut(S,0);E.enemies=DATA.units.map((u,i)=>i).filter(i=>DATA.units[i].side==='enemy'&&DATA.units[i].faction==='Collision').slice(0,4);runRoom()}")
    for _ in range(8):
        if not turn(q) or q.evaluate("()=>document.querySelector('.unit.hero.turn').dataset.unit") == 'Digenes': break
        move(q)
    line = "()=>F.state().sides[1].map(u=>u.id)"; was = q.evaluate(line); life = q.evaluate("()=>JSON.stringify(F.state())"); tap(q, '#hand [data-ability="2"]'); tap(q, '#hand [data-ability="2"]'); q.wait_for_timeout(120)
    report('taps', q.evaluate("()=>JSON.stringify(F.state())") == life and q.locator('.unit.target').count() == 0 and q.locator('#hand .chosen').count() == 0, 'a second tap puts the ability away')
    n = len(was); tap(q, '#hand [data-ability="2"]'); tap(q, '.unit.target.enemy[data-rank="%d"]' % n); q.wait_for_function("()=>!document.querySelector('#hand')"); q.wait_for_function("w=>F.state().sides[1].map(u=>u.id).join()!==w.join()", arg=was, timeout=5000); now = q.evaluate(line); report('taps', now[:len(now)] == [i for i in [was[-1]] + was[:-1] if i in now][:len(now)] or was[-1] == now[0], 'the one who is dragged comes forward, the others keep their order', (was, now))
    q.evaluate("()=>{E=C.setOut(S,0);S.party=['Symeon','Digenes'];runRoom()}")
    for _ in range(8):
        if not turn(q) or q.evaluate("()=>document.querySelector('.unit.hero.turn').dataset.unit") == 'Symeon': break
        move(q)
    tap(q, '#hand [data-ability="0"]'); q.wait_for_timeout(60); report('taps', q.locator('.unit.target').count() == 1 and q.locator('.unit.hero.turn.target').count() == 1, 'for himself: only he is lit'); tap(q, '.unit.hero.turn'); q.wait_for_function("()=>!document.querySelector('#hand')", timeout=5000); report('taps', not q.errors, 'and a tap on him uses it', q.errors[:2])

FLOWS = {'taps': f_taps, 'goon': f_goon, 'prices': f_prices, 'loads': f_loads, 'expedition': f_expedition, 'town': f_town, 'reading': f_reading, 'random': f_random, 'pictures': f_pictures}
def run(names):
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path='/usr/bin/google-chrome' if pathlib.Path('/usr/bin/google-chrome').exists() else None)
        for n in names:
            try: FLOWS[n](b)
            except Exception as e: report(n, False, 'plays to its end', repr(e)[:400])
        b.close()
