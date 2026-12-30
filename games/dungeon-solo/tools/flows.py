# Flow tests: what he does, in the running game (dungeon-solo.html). The expected numbers are his approved rules.
import pathlib
from playwright.sync_api import sync_playwright
GAME = pathlib.Path(__file__).resolve().parent.parent / 'dungeon-solo.html'
SCREEN = {'width': 1920, 'height': 980}   # the page's size on his screen
NOW = ['']
def report(ok, name, seen=''): print('%-4s [%s] %-52s %s' % ('PASS' if ok else 'FAIL', NOW[0], name, seen))

def f_test_page(br):   # the page: levels easiest first, tapping plays, the board fits the screen, a unit's life reaches the board, shares stay 100%, hero changes mid-game, export
    q = br.new_page(viewport=SCREEN); errors = []; q.on('pageerror', lambda e: errors.append(str(e)))
    q.goto(GAME.as_uri() + '#test')
    levels = q.locator('#levels button').all_inner_texts()
    report(levels[4] == '5 Neutrals' and levels[9] == '10 Growers', 'levels from easiest to hardest', str(levels[:10]))
    cut = []   # nothing in the panels runs past its panel, at any screen size, for any family; and every name is whole
    for w, h in ((1366, 768), (1536, 730), (1707, 860), (1920, 980)):
        q.set_viewport_size({'width': w, 'height': h})
        for k in range(10):
            q.locator('#levels button').nth(k).click()
            cut += [(w, t) for t in q.evaluate("[...document.querySelectorAll('#units, .unit .nm, .tname, #heroPanel, #boardPanel, #unitPanel')].filter(e => e.scrollWidth > e.clientWidth || e.id === 'boardPanel' && e.scrollHeight > e.clientHeight || [...e.children].some(c => c.getBoundingClientRect().right > e.getBoundingClientRect().right + 1)).map(e => e.id || e.textContent)")]
    q.set_viewport_size(SCREEN)
    q.locator('#levels button', has_text='Frostborn').click()   # its Wardens do nothing as time passes
    for kind, pip, what in (('keg', 'fist', 'Powder keg'), ('heal', 'fist', 'Healing'), ('gold', 'gold', 'Gold')):   # the player sets what a tile does: it shows on the board and in its words, and the game uses it
        put = lambda: q.evaluate("k => { E.scene('legion', 'rest,' + cfg.pool[0] + ':5,rest,rest,hero,' + k + ',rest,rest,' + cfg.pool[0] + ':5', cfg, {life: 1}); drawAll(null); }", kind)
        put(); tile = q.locator('.tile').nth(5); was = tile.locator('.pips [data-pip=%s]' % pip).count()
        q.locator('.trow', has_text=what).locator('.stepper button').nth(1).click(); now = tile.locator('.pips [data-pip=%s]' % pip).count()
        tile.hover(); told = q.locator('#tip').inner_text()
        done = q.evaluate("() => { const b = E.state(); const was = [b.tiles[8].life, b.life, b.gold]; const s = E.preview(5, false); return [was[0] - s.tiles[8].life, s.life - was[1], s.gold - was[2]]; }")[('keg', 'heal', 'gold').index(kind)]
        report(now == was + 1 and str(now) in told and done == now, what + ': one more on the tile, in its words and in the game', '%d -> %d, did %d: %s' % (was, now, done, told))
    q.locator('#boardPanel h3 button').click(); report(q.evaluate("['keg', 'heal', 'gold'].map(E.amountOf)") == [2, 2, 1], 'reset board gives the amounts back')
    spawned = '''fam => { const n = {}; for (let g = 0; g < 200; g++) { E.start('frostborn', g, cfg); for (let i = 0; i < 30 && E.state().state === 'play'; i++) { const s = E.state(); s.life = s.armor = 5; const old = new Set(s.tiles.map(t => t && t.id)); const ways = E.near(s.hero).filter(E.legal); E.step(ways[i % ways.length]);
      E.state().tiles.forEach(t => { if (t && t.m && cfg.pool.includes(t.kind) && !old.has(t.id)) n[t.kind] = (n[t.kind] || 0) + 1; }); } } const all = Object.values(n).reduce((a, b) => a + b); return cfg.pool.map(k => Math.round(100 * (n[k] || 0) / all)); }'''
    q.locator('#levels button', has_text='Collision').click(); kinds = set()   # one unit at 100%: no other ever comes, at the start or later
    q.evaluate("() => { for (let k = 0; k < 70; k++) changeShare('cornerer', 1); }")
    for _ in range(20):
        q.locator('#levels button', has_text='Replay').click(); kinds |= set(q.evaluate("E.state().tiles.filter(t => t && t.m).map(t => t.kind)"))
    report(kinds == {'cornerer'} and [r > 0 for r in q.evaluate(spawned)] == [k == 'cornerer' for k in q.evaluate('cfg.pool')], 'Cornerer at 100%: only Cornerers', str(kinds))
    q.locator('#resetFam').click()
    for fam in ('Collision', 'Legion', 'Bastion'):   # Cornerer stands only on edges and corners and Recruiter names the new tiles: the shares hold all the same
        q.locator('#levels button', has_text=fam).click()
        for _ in range(5): q.locator('.unit').nth(1).locator('button').last.click()
        want = [int(t.rstrip('%')) for t in q.locator('.unit .stepper:last-child b').all_inner_texts()]; got = q.evaluate(spawned)
        report(want[1] > 45 and all(abs(a - b) <= 5 for a, b in zip(want, got)), fam + ': monsters appear by the shares he set', 'set %s, came %s' % (want, got))
        first = q.evaluate("() => { const n = Object.fromEntries(cfg.pool.map(k => [k, 0])); for (let g = 0; g < 400; g++) E.start('frostborn', g, cfg).tiles.forEach(t => { if (t && t.m) n[t.kind]++; }); const all = Object.values(n).reduce((a, b) => a + b, 0); return cfg.pool.map(k => Math.round(100 * n[k] / all)); }")
        report(all(abs(a - b) <= 3 for a, b in zip(want, first)), fam + ': the first board has the shares he set', 'set %s, first board %s' % (want, first))
        q.locator('#resetFam').click()
    report(not cut, 'nothing in the panels is cut off', str(cut[:8]))
    q.locator('#levels button', has_text='Rotborn').click()
    box = q.locator('#board').bounding_box()
    report(box['y'] + box['height'] <= SCREEN['height'], 'the board fits the screen', str(box))
    moves = 0
    for _ in range(30):
        if q.locator('#end').is_visible() or not q.locator('.tile.can').count(): break
        q.locator('.tile.can').first.click(); moves += 1
    report(moves > 0 and not errors, 'taps play the game', '%d moves %s' % (moves, errors[:1]))
    q.wait_for_function('() => !busy', timeout=20000)
    (q.locator('#again') if q.locator('#end').is_visible() else q.locator('#levels button', has_text='Replay')).click()
    q.mouse.move(1, 1)
    lives = lambda: [q.locator('.tile[data-kind="ghoul"]').nth(k).locator('.pips.bottom svg').count() for k in range(q.locator('.tile[data-kind="ghoul"]').count())]
    before = lives(); q.locator('.unit', has_text='Ghoul').locator('.stepper').nth(0).locator('button', has_text='+').click()
    report([n + 1 for n in before] == lives(), 'one more fist for Ghoul reaches the Ghouls on the board', '%s -> %s' % (before, lives()))
    q.locator('.unit', has_text='Ghoul').locator('.stepper').nth(1).locator('button', has_text='+').click()
    shares = [int(t.rstrip('%')) for t in q.locator('.unit .stepper:nth-child(4) b').all_inner_texts()]
    report(shares == [39, 30, 30] or sum(shares) in (99, 100), 'one share up, the others down, 100% in all', str(shares))
    q.locator('#resetFam').click(); shares = [t for t in q.locator('.unit .stepper:nth-child(4) b').all_inner_texts()]
    report(shares == ['36%', '36%', '27%'], 'reset family gives his numbers back', str(shares))
    q.locator('#heroes button', has_text='Menders').click(); hero = q.locator('#heroPanel h3 span').inner_text()
    report(hero == 'Menders' and q.locator('.slot svg').count() == 2 and q.locator('#heroPanel .slot').count() == 6, 'hero changes mid-game; his two abilities and 4 empty item slots', hero)
    scene = lambda who: (q.evaluate("who => { E.scene(who, 'keg,' + cfg.pool[0] + ',bolt,poison,hero,dynamite,gold,heal,rest', cfg, {life: 2, armor: 3}); drawAll(null); }", who), q.evaluate("[...document.querySelectorAll('.tile')].map(t => ({fists: t.querySelectorAll('.pips [data-pip=fist]:not(.slot-empty)').length, bonus: [...t.querySelectorAll('.pips svg[data-pip=fist]')].filter(e => getComputedStyle(e).color === 'rgb(255, 210, 63)').length, armor: t.querySelectorAll('svg[data-pip=armor]').length, emptyFists: t.querySelectorAll('.slot-empty[data-pip=fist]').length, emptyArmor: t.querySelectorAll('.slot-empty[data-pip=armor]').length, can: t.classList.contains('can')}))"))[1]
    q.wait_for_function('() => !busy')   # the last tap's events have played
    s = scene('legion')
    report([s[k]['fists'] for k in (0, 2, 3, 5, 6, 8)] == [2, 1, 1, 1, 0, 0], 'tiles that do damage show it in fists', str(s))
    report([s[4][k] for k in ('fists', 'bonus', 'emptyFists', 'armor', 'emptyArmor')] == [3, 1, 2, 3, 2], 'the hero has 5 slots of fists and armor; the bonus fist of his hit is marked', str(s[4]))
    report(q.locator('.pips [data-pip=heart], .stepper [data-pip=heart]').count() == 0, 'no hearts anywhere: fists are both')
    report([k for k in range(9) if s[k]['can']] == [1, 3, 5, 7], 'the tiles he can step to are marked', str([k['can'] for k in s]))
    q.locator('.tile[data-kind=bolt]').hover(); report(q.locator('.changed').count() == 0, 'no preview over a tile he cannot go to')
    q.locator('.tile.can').first.hover(); report(q.locator('.tile[data-kind=hero].changed').count() == 1 and q.locator('.tile[data-kind=hero] svg[data-pip=armor]').count() < 3 and q.locator('.changed').count() > 1, 'over a monster he can hit: it changes, and the hero shows the armor its hit back takes')
    q.locator('#levels button', has_text='Collision').click()
    q.evaluate("() => { E.scene('frostborn', 'shuffler,cornerer,gold,crusher,hero,heal,gold,heal,cornerer', cfg, {life: 5, armor: 3}); drawAll(null); }"); q.mouse.move(1, 1)
    kinds = lambda: q.evaluate("[...document.querySelectorAll('.tile')].map(t => t.dataset.kind)"); now = kinds(); q.locator('.tile').nth(5).hover()
    report(kinds() == now and q.locator('.changed').count() == 0, 'the preview does not tell what the Shuffler will do in its own turn')
    q.locator('#levels button', has_text='Growers').click()
    q.evaluate("() => { E.scene('legion', 'gardener,rest,gold,sprout,hero,root,gold,heal,root', cfg, {life: 5, armor: 3}); drawAll(null); }"); q.mouse.move(1, 1); q.locator('.tile').nth(7).hover()
    changed = q.evaluate("[...document.querySelectorAll('.tile')].flatMap((t, i) => t.classList.contains('changed') ? [i] : [])"); report(not {2, 6} & set(changed) and bool(changed), 'the preview shows time passing (Root feeds what is joined to it), but not which good tile the Gardener will pick', str(changed))
    q.locator('#levels button', has_text='Rotborn').click()
    report(scene('arcanists')[0]['fists'] == 2 and scene('bastion')[4]['emptyFists'] == 1, 'Arcanists: a tile shows what it does each of the two times; Bastion holds 3 fists')
    q.locator('#levels button', has_text='Collision').click()   # Shuffler takes from the hero what he needs most: with 1 fist, the healing beside him
    moved = lambda board, over: q.evaluate("([b, o]) => { E.scene('legion', b, cfg, o); E.tick({emptied: []}); return E.state().tiles.map(t => t && t.kind); }", [board, over])
    a = moved('hero,heal,rest,shuffler:5,crusher:5,rest,rest,rest,rest', {'life': 1, 'armor': 0}); report(a[1] != 'heal', 'Shuffler takes the healing away from a dying hero', str(a))
    # his rules of this version: one number for hitting and living, limits of 5, time on hits, Cornerer's places, Crusher's hit
    act = lambda board, to, over={}, who='frostborn': q.evaluate("([w, b, to, o]) => { E.scene(w, b, cfg, o); const T = () => E.state().tiles; E.step(to); const s = E.state(); return {life: s.life, armor: s.armor, hero: s.hero, clock: s.clock, state: s.state, at: T().map(t => t && t.m ? t.life : null)}; }", [who, board, to, over])
    r = act('rest,shuffler:3,rest,rest,hero,rest,rest,rest,rest', 1, {'life': 5, 'armor': 0}); report((r['life'], r['hero']) == (2, 1), 'the smaller dies; the hero loses as many fists as it had', str(r))
    r = act('rest,shuffler:3,rest,rest,hero,rest,rest,rest,rest', 1, {'life': 3, 'armor': 0}); report(r['state'] == 'lost', 'equal fists: both die', str(r))
    r = act('rest,cornerer:5,rest,rest,hero,rest,rest,rest,rest', 1, {'life': 3, 'armor': 5}); report((r['at'][1], r['life'], r['armor'], r['clock']) == (2, 3, 0, 1), 'armor takes the hit first; the monster keeps what is left; time passes on a hit', str(r))
    r = act('rest,rest,crusher:3,rest,hero,rest,rest,rest,rest', 1, {'life': 5, 'armor': 0}); report((r['life'], r['clock']) == (2, 1), 'Crusher hits for its fists when the hero steps next to it', str(r))
    d = q.evaluate("() => { E.scene('legion', 'rest,rest,rest,knife,hero,rest,rest,rest,rest', cfg, {}); const S = E.state(); S.tiles[3].dir = 0; [S.tiles[1], S.tiles[3]] = [S.tiles[3], S.tiles[1]]; E.settle(); return S.tiles[1].dir; }"); report(d in (1, 2, 3), 'a knife moved to another tile still points onto the board', str(d))
    r = q.evaluate("() => { const a = E.start('devourers', 1, cfg).armor; E.scene('devourers', 'rest,crusher:3,rest,armor,hero,crusher:2,rest,rest,rest', cfg, {life: 3, armor: 0}); E.press(); E.fire(1); const ate = E.state().life; E.state().life = 5; E.step(3); const none = E.state().armor; E.scene('devourers', 'rest,crusher:2,rest,rest,hero,rest,rest,rest,rest', cfg, {life: 3, armor: 0}); E.step(1); return [a, ate, none, E.state().life]; }"); report(r[0] == 0 and r[1] == 6 and r[2] == 0 and r[3] == 2, 'Devourers: no armor, not from armor tiles either; eating a Crusher of 3 gives its 3 fists; killing a monster that had 2 fists gives 1', str(r))
    r = q.evaluate("() => { E.scene('frostborn', 'rest,rest,rest,rest,hero,rest,rest,rest,rest', cfg, {life: 8}); drawBoard(E.state()); const h = () => document.querySelector('.tile[data-kind=hero]'), gold = h().querySelectorAll('.pips.bottom .bonus').length; E.state().life = 0; drawBoard(E.state()); return [gold, h().querySelectorAll('.pips.bottom svg').length]; }"); report(r == [3, 0], 'fists held past 5 are gold; a dead hero shows none', str(r))
    q.locator('#levels button', has_text='Thieves').click(); r = q.evaluate("() => { E.scene('thieves', 'gold,rest,rest,rest,hero,rest,rest,rest,hoarder:9', cfg, {}); const S = E.state(); S.log = []; const out = []; for (const to of [3, 4]) { E.step(to); out.push([S.tiles[0].g, S.tiles[8].life, S.log.filter(e => e.type === 'hoard').length]); } return out; }"); report(r == [[1, 10, 1], [1, 10, 1]], 'Hoarder under 10 fists adds gold and grows; at 10 it does neither', str(r))
    r = q.evaluate("() => { E.scene('thieves', 'gold,rest,rest,rest,hero,rest,rest,rest,hoarder:1', cfg, {}); const S = E.state(); S.tiles[0].g = 3; const out = []; for (const to of [3, 4, 5]) { E.step(to); out.push(E.state().tiles[8].life); } drawBoard(E.state()); return [out, E.state().tiles[0].g, document.querySelectorAll('.tile')[8].querySelectorAll('.pips.bottom .bonus').length]; }"); report(r == [[3, 3, 3], 4, 2], 'Hoarder grows 2 only when it adds gold, gold stops at 5 on a tile, its grown fists are gold', str(r))
    r = q.evaluate("() => { const keep = cfg.odds, n = {}; cfg.odds = Object.fromEntries(cfg.pool.map(k => [k, k === 'hoarder' ? 94 : 3])); for (let g = 0; g < 300; g++) E.start('frostborn', g, cfg).tiles.forEach(t => { if (t && t.m) n[t.kind] = (n[t.kind] || 0) + 1; }); cfg.odds = keep; return Math.round(100 * n.hoarder / Object.values(n).reduce((a, b) => a + b, 0)); }"); report(r >= 85, 'Hoarder at 94%: the first board has its Hoarders, not other units', str(r))
    q.locator('#levels button', has_text='Collision').click()
    r = act('rest,cornerer:2,rest,hero,rest,rest,rest,cornerer:2,rest', 4, {'life': 5, 'armor': 0}); report(r['life'] == 3, 'two Cornerers across the middle: stepping between them hits', str(r))
    r = act('rest,cornerer:5,crusher,rest,hero,rest,rest,rest,rest', 1, {'life': 3, 'armor': 5}); report(r['life'] == 3 and r['hero'] == 4, 'a hit without moving is not a step next to Crusher', str(r))
    places = q.evaluate("() => { const at = new Set(); for (let g = 0; g < 300; g++) E.start('frostborn', g, cfg).tiles.forEach((t, i) => { if (t && t.kind === 'cornerer') at.add(i); }); return [...at].sort(); }")
    q.locator('#levels button', has_text='Neutrals').click()
    r = q.evaluate("() => { E.scene('frostborn', 'brute,rest,rest,rest,hero,rest,rest,rest,rest', cfg, {}); for (let k = 0; k < 9; k++) E.tick({emptied: []}); return E.state().tiles[0].life; }")
    report(set(places) >= {0, 1, 2, 3, 5, 6, 7, 8} and r == 5, 'Cornerer comes on every edge and corner; a growing monster stops at 5', '%s %s' % (places, r))
    q.locator('#levels button', has_text='Frostborn').click(); word = lambda: q.locator('.slot.act b').inner_text()   # the ability tells its state
    def ability(who, board): q.evaluate("([w, b]) => { hero = w; E.scene(w, b, cfg, {}); drawAll(null); }", [who, board]); return word()
    plain = 'rest,rest,rest,rest,hero,rest,rest,rest,rest'; seen_words = [ability('menders', plain)]
    q.locator('.slot.act').click(); q.wait_for_function('() => !busy'); seen_words.append(word())
    ability('legion', plain); q.locator('.slot.act').click(); q.wait_for_function('() => !busy'); seen_words.append(word())
    ability('thieves', plain); q.locator('.slot.act').click(); q.wait_for_function('() => !busy'); seen_words.append(word())
    seen_words.append(ability('menders', plain.replace('rest', 'warden', 1)))
    report(seen_words == ['Ready', 'Used', 'No target', 'Tap a tile', 'Frozen'], 'the ability says if it is ready, used, on or frozen', str(seen_words))
    report('button' not in q.evaluate("Object.values(TIPS).concat(Object.values(X).map(x => [x.text])).flat().join(' ').toLowerCase()"), 'nothing the player reads calls it a button')
    q.locator('#exportBtn').click(); text = q.locator('#export').input_value()
    report(text.count('"fists"') == 39 and '"ghoul":{"fists":2' in text, 'export holds every unit', text[:80])
    q.close()

def f_test_rules(br):   # his rules: how it starts, what a hero can hold, the active, kills, his saved numbers
    import json, shutil, tempfile
    from pathlib import Path
    ctx = br.new_context(viewport=SCREEN); q = ctx.new_page(); errors = []; q.on('pageerror', lambda e: errors.append(str(e))); q.goto(GAME.as_uri() + '#test')
    idle = lambda: q.wait_for_function('() => !busy', timeout=20000)
    level = lambda name: q.locator('#levels button', has_text=name).click()
    def put(who, board, over={}): q.evaluate("([w, b, o]) => { hero = w; E.scene(w, b, cfg, o); drawAll(null); }", [who, board, over])
    def go(i): q.locator('.tile').nth(i).click(); idle()
    ability = lambda: (q.locator('.slot.act').click(), idle())
    st = lambda *k: q.evaluate("k => k.map(x => E.state()[x])", list(k))
    word = lambda: q.locator('.slot.act b').inner_text()
    gold = lambda pip: q.locator('.tile[data-kind=hero] svg.bonus[data-pip=%s]' % pip).count()
    R = 'rest,rest,rest,rest,hero,rest,rest,rest,rest'
    bad = q.evaluate('''() => { const bad = [], keep = cfg.startMonsters, odds = {...cfg.odds}, tiles = cfg.tileOdds;
      for (const [n, h, gold] of [[0, 33, 1], [1, 33, 1], [3, 33, 1], [5, 94, 1], [7, 33, 1], [8, 33, 1], [3, 33, 0]]) { cfg.startMonsters = n; cfg.odds = {saboteur: (100 - h) / 2, hoarder: h, smuggler: (100 - h) / 2}; cfg.tileOdds = gold ? tiles : {...tiles, gold: 0};
        for (let g = 0; g < 200; g++) { const t = E.start('frostborn', g, cfg).tiles, m = t.filter(x => x && x.m); if (m.length !== n || m.some(x => x.kind === 'hoarder') && !t.some(x => x && x.kind === 'gold')) bad.push([n, h, gold, m.length]); } }
      cfg.startMonsters = 3; cfg.odds = odds; cfg.tileOdds = Object.fromEntries(Object.keys(tiles).map(k => [k, 0])); for (let g = 0; g < 50; g++) if (E.start('frostborn', g, cfg).tiles.some(x => x && !x.m && x.kind !== 'rest')) bad.push('tiles at 0% came');
      cfg.startMonsters = keep; cfg.tileOdds = tiles; return bad; }''')
    report(not bad, 'every first board has as many monsters as he set, and Hoarders only with gold', str(bad[:4]))
    q.locator('#levels button', has_text='Replay').click(); q.locator('#heroes button', has_text='Frostborn').click(); q.locator('#heroes button', has_text='Bastion').click()
    q.evaluate("""() => { localStorage.setItem(KEY, JSON.stringify({...tune, heroes: {menders: {life: 4, armor: 4}, bastion: {life: 3, armor: 4}, devourers: {life: 5, armor: 0}}})); }"""); q.reload()
    r = q.evaluate("Object.keys(E.HEROES).map(h => { const s = E.start(h, 1, {...cfg, startMonsters: 0}); return [s.life, s.armor]; })")
    report(r == [[5, 5]] * 4 + [[3, 5]] + [[5, 5]] * 4 + [[5, 0]] and gold('fist') == 0, 'heroes start with 5 fists and 5 armor, Bastion with 3 fists, Devourers without armor, whatever an older file saved', str(r))
    a = q.evaluate("() => { E.scene('bastion', 'rest,armor,armor,rest,hero,armor,rest,rest,rest', cfg, {armor: 5}); for (const to of [1, 2, 5]) { E.state().tiles[to] = E.tile('armor', to); E.step(to); } drawAll(null); return E.state().armor; }")
    fits = q.evaluate("() => { const t = document.querySelector('.tile[data-kind=hero]').getBoundingClientRect(); return [...document.querySelectorAll('.tile[data-kind=hero] .slots svg')].every(s => { const r = s.getBoundingClientRect(); return r.left >= t.left && r.right <= t.right; }); }")
    report(a == 10 and gold('armor') == 5 and fits, 'Bastion holds 10 armor, the last 5 gold, all on his tile', '%s %s' % (a, gold('armor')))
    put('frostborn', R, {}); ability(); on = word(); ability(); report([on, word()] == ['No target', 'Ready'], 'a second tap on the ability takes it back', str([on, word()]))
    level('Thieves'); put('legion', 'smuggler:2,smuggler:1,smuggler:1,rest,hero,rest,rest,rest,rest'); ability(); go(1)
    ready = [word(), q.evaluate("E.state().hero"), set(q.evaluate("can")) >= {0, 2}]; go(2)
    report(ready == ['Tap a monster', 1, True] and st('kills', 'hero') == [2, 1], 'Legion: after the kill he strikes again from his new tile', '%s %s' % (ready, st('kills', 'hero')))
    for who in ('frostborn', 'bastion', 'collision'):
        put(who, R.replace('rest', 'poison'), {'life': 3, 'armor': 3}); go(1); r = st('life', 'armor')
        report(r == [2, 3], who + ': poison takes a fist, no armor', str(r))
    put('frostborn', 'smuggler:1,rest,rest,rest,hero,rest,rest,rest,rest', {'kills': 9, 'uses': 0}); r = [word(), q.locator('.kills .tens').count(), q.locator('.kills > :nth-child(11)').get_attribute('class')]; go(3); go(0)
    one_row = q.evaluate("new Set([...document.querySelectorAll('.kills > svg')].map(s => s.getBoundingClientRect().top)).size")
    report(r + [st('kills'), word(), one_row] == ['Used', 1, 'tens', [10], 'Ready', 1], 'the 10th kill makes the ability ready; a divider after 10 skulls', str(r + [st('kills'), word(), one_row]))
    level('Growers'); put('frostborn', 'rest,sprout:1,rest,rest,hero,rest,rest,rest,rest'); go(1); report(st('kills', 'hero') == [0, 1], 'a killed Sprout is not counted', str(st('kills', 'hero')))
    level('Arcanists'); r = q.evaluate("() => { const out = []; for (const b of ['mage:1,mirror:2,mirror:2,rest,hero,rest,rest,rest,rest', 'rest,mage:1,rest,mirror:2,hero,mirror:2,rest,rest,rest']) { E.scene('frostborn', b, cfg, {life: 5, armor: 5}); E.tick({emptied: []}); out.push(10 - E.state().life - E.state().armor); } return out; }")
    report(r == [3, 1], 'a Mirror gets what a touching Mirror has; one apart gets nothing', str(r))
    r = q.evaluate("() => { E.scene('arcanists', 'rest,mirror:5,rest,rest,hero,keg,rest,rest,mage:5', cfg, {}); const S = E.state(); S.log = []; E.step(5); return [S.log.filter(e => e.type === 'blast').length, S.log.filter(e => e.type === 'hurt').map(e => e.d)]; }"); report(r == [2, [2, 2]], 'Arcanists: the tile works twice, 2 fists each time', str(r))
    q.locator('.unit').nth(0).locator('button', has_text='+').first.click(); q.locator('.trow', has_text='Gold').locator('.stepper button').nth(1).click(); mine = q.evaluate('JSON.stringify(tune)')
    with tempfile.TemporaryDirectory() as d:   # a new file from Claude, in another place under another name
        f = Path(d) / 'dungeon-solo-test (1).html'; shutil.copy(GAME, f); n = ctx.new_page(); n.goto(f.as_uri() + '#test')
        report(n.evaluate('JSON.stringify(tune)') == mine and n.evaluate("E.amountOf('gold')") == 2, 'a new file has the numbers he set in the old one')
    # the end, the uses of the active, chains, what time brings, the first look
    done = lambda who, b, to, o={}: q.evaluate("([w, b, to, o]) => { E.scene(w, b, cfg, o); for (const t of [].concat(to)) E.step(t); const s = E.state(); return [s.state, s.hero]; }", [who, b, to, o])
    level('Thieves'); late = {'bossCame': True, 'kills': 20}
    r = [done('devourers', 'smuggler:1,rest,rest,rest,hero,boss,rest,rest,rest', 5, {**late, 'life': 12})[0], done('devourers', 'rest,rest,rest,rest,hero,boss,rest,rest,rest', 5, {**late, 'life': 12})[0], done('legion', 'rest,rest,rest,rest,hero,smuggler:1,rest,rest,rest', 5, late)[0], done('legion', 'rest,rest,rest,rest,hero,smuggler:1,rest,rest,rest', 5)[0]]
    report(r == ['play', 'won', 'won', 'play'], 'won only when the boss has come and every enemy is dead', str(r))
    r = q.evaluate("() => { const seen = new Set(), keep = cfg.tileOdds; for (let g = 0; g < 150; g++) { E.start('frostborn', g, cfg); const S = E.state(); S.tiles.forEach((t, i) => { if (t) S.tiles[i] = E.tile('rest', i); }); S.tiles[0] = E.tile('boss', 0); S.bossCame = true; S.life = 5; for (const to of [5, 4]) if (E.state().state === 'play' && E.legal(to)) E.step(to); E.state().tiles.forEach(t => { if (t && !t.m) seen.add(t.kind); }); } return [...seen].sort(); }")
    report('rest' in r and set(r) <= {'altar', 'gem', 'lantern', 'overdrive', 'poison', 'rest', 'shrine', 'swap', 'ward'}, 'after the boss came: no healing, armor, gold or damage tiles', str(r))
    put('frostborn', R.replace('rest', 'shrine')); go(1); rings = lambda: q.locator('.slot.act').evaluate("e => [e.dataset.uses, (e.style.boxShadow.match(/rgb\\(95, 209, 106\\)|#5fd16a/g) || []).length]")
    report(rings() == ['2', 2], 'a shrine gives one more use of the ability, one border each', str(rings()))
    ability(); a = rings(); ability(); report([a, rings()] == [['2', 2], ['2', 2]], 'choosing a target and taking it back costs no use', str([a, rings()]))
    log = lambda who, b, do, over={}: q.evaluate("([w, b, d, o]) => { E.scene(w, b, cfg, o); const S = E.state(); (o.dirs || []).forEach(([i, k]) => { S.tiles[i].dir = k; }); S.log = []; E.step(d); return S.log.map(e => e.type === 'blast' ? e.kind + e.at : e.type); }", [who, b, do, over])
    r = log('frostborn', 'fire,hero,rest,keg,smuggler:5,rest,rest,rest,rest', 0, {'dirs': [[0, 1]]}); report(r[:4] == ['move', 'fire0', 'keg3', 'hurt'], 'a fireball sets off the keg it hits, and the keg hits its neighbour', str(r))
    r = log('frostborn', 'keg,dynamite,rest,knife,hero,rest,rest,rest,smuggler:5', 3, {'dirs': [[3, 0]]}); report([x for x in r if x[-1].isdigit()] == ['knife3', 'keg0'], 'a knife sets off the tile it hits; a keg sets off none', str(r))
    r = log('arcanists', 'smuggler:1,keg,rest,rest,hero,rest,rest,rest,rest', 1); order = [x for x in r if x in ('keg1', 'appear')]; report(order[0] == 'keg1' and 'appear' in order[1:order.index('keg1', 1)], 'Arcanists: the second time comes after the new tiles', str(order))
    r = q.evaluate("() => { E.scene('arcanists', 'rest,rest,armor,rest,hero,rest,smuggler:1,rest,rest', cfg, {armor: 0}); E.press(); const t = E.targets(), was = E.state().tiles[2].id; E.fire(2); return [t.includes(2), t.includes(6), E.state().armor, E.state().tiles[2].id === was]; }"); was = True; report(r[:3] == [True, False, 2] and r[3] != was, 'Arcanists: the active works on any tile, anywhere, and a new tile comes in its place', str(r))
    r = q.evaluate("() => { E.scene('thieves', 'rest,rest,rest,rest,hero,rest,rest,rest,smuggler:5', cfg, {life: 3, armor: 0}); E.press(); E.fire(8); const s = E.state(); E.scene('bastion', 'rest,rest,rest,rest,hero,smuggler:5,rest,rest,rest', cfg, {armor: 9}); E.press(); return [s.tiles[8].life, s.life, E.preview(5, true).tiles[5].life]; }"); report(r == [2, 3, 1], 'Thieves: no double hit, nothing hits back; Bastion hits for the armor above 5', str(r))
    level('Legion'); b = 'banner:1,phalanx:1,phalanx:1,rest,hero,rest,rest,recruiter:1,rest'; put('legion', b, {'life': 5}); fists = lambda i: q.locator('.tile').nth(i).locator('.pips.bottom svg').count(); r = [fists(1), fists(2), q.locator('.tile').nth(1).locator('.extra').count(), q.locator('.tile[data-kind=hero] .extra').count()]
    starts = q.evaluate("() => { for (let g = 0; g < 200; g++) { const S = E.start('legion', g, cfg), was = S.tiles.map(t => t && t.life); E.settle(); if (S.tiles.some((t, i) => t && t.life !== was[i])) return g; } return 'same'; }")
    report(r == [5, 3, 0, 0] and starts == 'same', 'Phalanx and Banner count from the first look, in gold; the hero has no violet fists', '%s %s' % (r, starts))
    put('legion', b, {'life': 2}); a = [st('life')[0], gold('fist')]; r = q.evaluate("() => { const f = (b, life, to) => { E.scene('legion', b, cfg, {life, armor: 0}); const n = E.state().life; E.state().tiles[to] = E.tile('rest', to); E.step(to); return [n, E.state().life]; }; return f('rest,phalanx:1,rest,rest,hero,rest,rest,rest,rest', 1, 7); }")
    report(a == [4, 2] and r == [2, 1], 'Legion has 1 more fist for each monster touching him, in gold; they go with the monsters, never his last one', '%s %s' % (a, r))
    level('Neutrals'); put('frostborn', 'brute:1,rest,rest,rest,hero,rest,rest,rest,rest'); q.mouse.move(1, 1); q.locator('.tile').nth(5).hover(); report(q.locator('.tile').nth(0).locator('.pips.bottom svg').count() == 2, 'the preview shows time passing: Brute grows')
    r = q.evaluate("() => { for (let g = 0; g < 200; g++) { E.start('frostborn', g, cfg); for (const to of E.near(4).filter(E.legal)) { const a = JSON.stringify(E.preview(to).tiles.map(t => t && t.kind)); if (JSON.stringify(E.preview(to).tiles.map(t => t && t.kind)) !== a || E.preview(to).hero !== 4 && E.preview(to).tiles[4]) return [g, to]; } } return 'unknown'; }"); report(r == 'unknown', 'the preview never holds a tile for the place he leaves', str(r))
    level('Arcanists'); put('frostborn', 'mage:1,rest,rest,rest,hero,rest,rest,rest,rest'); q.evaluate("() => { window.thrown = 0; const was = throwMagic; throwMagic = (...a) => { thrown++; return was(...a); }; }"); go(5); report(q.evaluate('thrown') == 1, 'Mage throws its hit')
    report(not q.evaluate("document.body.innerHTML.includes('Apple')") and q.evaluate("'die' in X.sprout") is False, 'no apple anywhere')
    level('Thieves'); r = q.evaluate("() => { const out = []; for (let g = 0; g < 100; g++) { E.start('reedstalkers', g, cfg); for (let n = 0; n < 6 && E.state().state === 'play'; n++) { E.state().life = 5; const to = E.near(E.state().hero).find(E.legal); E.step(to); if (E.state().state === 'play') out.push(E.state().tiles.some(t => t && t.kind === 'rest')); } } E.scene('frostborn', 'rest,rest,rest,rest,hero,rest,rest,rest,rest', cfg, {}); E.switchHero('reedstalkers'); return [out.includes(true), E.state().tiles.filter(t => t && t.kind in E.BLASTS).length]; }")
    report(r == [False, 8], 'Reedstalkers: every rest ground is a damage tile', str(r))
    put('reedstalkers', 'fire,rest,rest,rest,hero,rest,smuggler:5,rest,rest'); q.evaluate("() => { E.state().tiles[0].dir = 3; drawAll(null); }"); ability(); first = 0 in q.evaluate('can'); go(0); then = q.evaluate('can'); go(3)
    report([first, then, q.evaluate('E.state().tiles[0].dir'), st('uses')] == [True, [3], 1, [0]], 'Reedstalkers: tap a fireball, then where it should point', str([first, then, st('uses')]))
    r = q.evaluate("() => { E.scene('rotborn', 'smuggler:5,smuggler:5,rest,rest,hero,rest,rest,smuggler:5,smuggler:5', cfg, {}); E.press(); E.fire(8); return E.state().tiles[8].life; }"); report(r == 1, 'Rotborn: the active deals 1 for each monster on the board', str(r))
    r = q.evaluate("() => { const f = b => { E.scene('collision', b, cfg, {life: 3, armor: 5}); E.step(4); const s = E.state(); return [s.hero, ...[4, 7, 6].map(i => s.tiles[i] ? s.tiles[i].life || s.tiles[i].kind : null)]; }; return [f('rest,hero,rest,rest,smuggler:5,rest,rest,smuggler:5,rest'), f('rest,hero,rest,rest,smuggler:5,rest,smuggler:5,keg,rest')]; }"); report(r[0][:3] == [1, 2, 2] and r[1][0] == 1 and r[1][3] == 3, 'Collision: the hit also lands on the monster behind and sets off a damage tile there', str(r))
    r = q.evaluate("() => { E.scene('menders', 'rest,food,rest,heal,hero,rest,rest,rest,rest', cfg, {life: 1}); drawAll(null); const shown = document.querySelectorAll('.tile')[1].querySelectorAll('.pips svg').length; E.step(1); const a = E.state().life; E.state().life = 1; E.press(); return [shown, a, E.state().life]; }"); report(r == [2, 3, 5], 'Menders: a healing tile gives 1 more; the active refills all fists', str(r))
    level('Rotborn'); r = q.evaluate("() => { E.scene('frostborn', 'ghoul:9,maggot:1,rest,rest,hero,rest,rest,rest,rest', cfg, {}); E.step(1); return E.state().tiles[0].life; }"); report(r == 10, 'Ghoul grows up to 10', str(r))
    r = q.evaluate("() => { E.scene('rotborn', 'ghoul:3,poison,rest,rest,hero,rest,ghoul:3,rest,rest', cfg, {life: 4}); drawAll(null); const low = !!document.querySelectorAll('.tile')[1].querySelector('.pips.bottom'); const S = E.state(); S.log = []; E.step(1); return [low, S.life, S.tiles[0].life, S.tiles[6].life, S.log.find(e => e.type === 'blast').kind]; }"); report(r == [True, 4, 2, 2, 'poison'], 'Rotborn: a poison tile hits every monster as dynamite does, not him', str(r))
    put('rotborn', 'ghoul:3,poison,rest,rest,hero,rest,ghoul:3,rest,rest'); go(1); report(st('state') == ['play'], 'the poison drops fly')
    r = q.evaluate("() => { const out = []; for (const k of ['rest', 'gold']) { E.scene('frostborn', 'rest,' + k + ',rest,rest,hero,rest,rest,rest,rest', cfg, {life: 2}); E.step(1); out.push(E.state().life); } return out; }"); report(r == [3, 2], 'Frostborn: rest ground gives 1 fist, gold none', str(r))
    q.evaluate("() => { window.heard = []; sound = name => heard.push(name); }")   # what is played, in order
    level('Thieves'); q.evaluate('heard.length = 0')
    put('frostborn', 'smuggler:1,rest,rest,gold,hero,keg,rest,rest,smuggler:1'); go(5); first = q.evaluate('heard.splice(0)'); ability(); q.evaluate('heard.splice(0)')
    put('devourers', 'rest,rest,rest,rest,hero,smuggler:3,rest,rest,rest', {'life': 2, 'armor': 0}); go(5); end = q.evaluate('heard.splice(0)'); q.locator('#again').click()
    report(first[:4] == ['step', 'boom', 'hit', 'die'] and end[:2] == ['hit', 'hurt'] and end[-1] == 'lose', 'every event is heard: the step, the keg, the hit, the death, the lost game', '%s %s' % (first, end))
    names = q.evaluate("[Object.keys(SOUNDS).sort(), Object.keys(VOLUME).sort()]"); report(names[0] == names[1], 'every sound has its volume')
    import subprocess, re
    for f in sorted((GAME.parent / 'tools/lab/sounds').glob('*.mp3')):
        log = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', str(f), '-af', 'apad=pad_dur=1,ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr; i = float(re.findall(r'I:\s*(-?[\d.]+) LUFS', log)[-1])
        if abs(i + 16) > 0.4: report(False, f.name + ' at -16 LUFS', i)
    saved = {'units': {'sprout': {'life': 3, 'share': 21}, 'gardener': {'life': 2, 'share': 39}, 'root': {'life': 2, 'share': 39}, 'banner': {'life': 1, 'share': 50}}, 'board': None}
    old = ctx.browser.new_context(viewport=SCREEN); n = old.new_page(); n.goto(GAME.as_uri() + '#test'); n.evaluate("s => localStorage.setItem(KEY, JSON.stringify(s))", saved); n.reload(); r = n.evaluate("[tune.units.sprout.life, Math.round(tune.units.sprout.share), Math.round(tune.units.root.share), tune.units.banner.life, tune.units.banner.share]"); old.close()
    report(r == [3, 27, 45, 2, 50], 'numbers he orders in a new file replace his saved ones, all his other numbers stay', str(r))
    level('Thieves'); r = q.evaluate("() => { E.scene('frostborn', 'rest,rest,rest,rest,hero,boss,rest,rest,rest', cfg, {life: 5, armor: 0}); const b = () => { const t = E.state().tiles[5]; return [t.life, t.arm]; }, out = [b()]; E.press(); E.fire(5); out.push(b(), E.state().life, E.state().uses); return out; }")
    report(r == [[5, 5], [5, 0], 5, 0], 'the boss has 5 fists and 5 armor, the armor goes first; Frostborn: tap the active, then the monster: it does not hit back', str(r))
    put('bastion', 'smuggler:1,smuggler:1,rest,rest,hero,gold,rest,rest,rest', {'armor': 8}); ability(); can_go = q.evaluate('can'); report(can_go == [1], 'an active that hits goes only to touching monsters', str(can_go)); ability()
    n = q.locator('button', has_text='Export').count(); q.locator('#exportBtn').click(); out = json.loads(q.locator('#export').input_value()); report(n == 1 and list(out) == ['families', 'tiles'] and len(out['families']) == 10, 'one export button: families, tiles', str(list(out)))
    report(not errors, 'no errors', str(errors[:2])); ctx.close()

def f_journey(br):   # a hero's battles, the gold, the shop, what he carries
    q = br.new_page(viewport=SCREEN); errors = []; q.on('pageerror', lambda e: errors.append(str(e))); q.goto(GAME.as_uri())
    idle = lambda: q.wait_for_function('() => !busy', timeout=20000)
    purse = lambda: int(q.locator('#purse').inner_text()); item = lambda k: q.locator('#shop [data-item="%s"]' % k)
    won = lambda name: q.locator('.hcard', has_text=name).locator('.won').count()
    def fight(name, wins, gold=0):   # the last blow of a battle, on a set board
        q.locator('.hcard', has_text=name).click(); q.locator('#battle').click()
        q.evaluate("([w, g]) => { E.scene(hero, 'rest,rest,rest,rest,hero,' + cfg.pool[0] + ':' + (w ? 1 : 9) + ',rest,rest,rest', cfg, {bossCame: true, kills: 20, gold: g, life: 2, armor: 0}); drawAll(null); }", [wins, gold])
        q.locator('.tile').nth(5).click(); idle()
        for _ in range(3):   # a monster hit but not dead: again
            if q.locator('#end').is_visible(): break
            q.locator('.tile').nth(5).click(); idle()
    alone = q.locator('#road').count() + q.locator('#kit').count(); q.locator('.hcard').first.click(); a, b = q.locator('#party').bounding_box(), q.locator('#road').bounding_box()
    report(alone == 0 and a['x'] == 0 and abs(a['x'] + a['width'] - b['x']) < 1, 'the heroes are a bar at the left; choosing one opens his battles touching it', str([alone, a, b]))
    report(q.locator('.hcard').count() == 10 and q.locator('.stop').count() == 9 and 'Neutrals' not in q.locator('#road').inner_text() and purse() == 0, 'a journey starts free: 10 heroes, 9 battles, no Neutrals, no gold')
    import json
    table = json.loads((GAME.parent / 'tools/lab/families/matrix.json').read_text()); wins = {(r['hero'], r['family']): r['won'] / r['games'] for r in table}; bad = []
    for card in q.locator('.hcard').all():
        card.click(); road = [t.split(' ')[1].lower() for t in q.locator('.stop').all_inner_texts()]; w = [wins[(card.locator('span').inner_text().lower(), f)] for f in road]
        if len(set(road)) != 9 or w != sorted(w, reverse=True): bad.append(road)
    report(not bad, 'each hero meets the 9 families in his own order, the one he wins most against first', str(bad[:1]))
    second = q.evaluate("ORDERS.frostborn[1]")
    fight('Frostborn', False, 7); again = q.locator('#again').is_visible(); q.locator('#toMap').click()
    report([again, purse(), won('Frostborn')] == [True, 0, 0], 'a lost battle pays nothing and is played again', str([again, purse(), won('Frostborn')]))
    fight('Frostborn', True, 7); again = q.locator('#again').is_visible(); q.locator('#toMap').click()
    report([again, purse(), won('Frostborn'), q.locator('.stop.now').inner_text().lower()] == [False, 7, 1, '2 ' + second], 'a won battle pays its gold and opens the next one', str([again, purse(), won('Frostborn')]))
    item('fist1').click(); item('duel').click(); left = purse(); item('fist1').click(); q.locator('.hcard', has_text='Legion').click()
    report([left, purse(), item('fist1').inner_text().count('Bought'), won('Legion')] == [2, 2, 1, 0], 'an item costs 5; too little gold buys nothing; gold and items are shared, what each carries is his own', str([left, purse()]))
    item('fist1').click(); q.locator('#battle').click(); r = q.evaluate("[E.state().life - E.state().band, E.state().items]"); board = lambda: q.evaluate("[hero, level, E.state().tiles.map(t => t && t.id), E.state().items]"); was = board()
    q.locator('#testTab').click(); q.locator('#levels button', has_text='Neutrals').click(); q.locator('#heroes button', has_text='Bastion').click(); test = board(); q.locator('#journeyTab').click(); back = board(); q.locator('#testTab').click(); report([back, board()] == [was, test] and test[1] == 'neutrals' and test[3] == [], 'Journey and Test are two tabs; a battle in either waits until he is back', str([was[:2], back[:2], test[:2]]))
    q.locator('#journeyTab').click(); q.locator('#leave').click()
    report(r == [6, ['fist1']], 'Stronger arm: he starts with 6 fists', str(r))
    q.evaluate("() => { trip.beaten.legion = ORDERS.legion.slice(0, 8); drawMap(); }"); locked = item('legion:a').count(); fight('Legion', True, 3); q.locator('#toMap').click()
    report([locked, item('legion:a').count(), item('legion:p').count(), purse()] == [0, 1, 1, 5], 'a finished journey puts his two abilities in the shop', str([locked, purse()]))
    q.locator('.hcard', has_text='Collision').click(); q.evaluate("() => { trip.owned = Object.keys(E.ITEMS); drawMap(); }")
    for k in ('duel', 'plate', 'copper', 'legion:a', 'trade'): item(k).click()
    n = q.locator('#kit .item.on').count(); item('trade').click(); kept = q.evaluate("trip.worn.collision"); q.reload(); report([n, len(kept), q.evaluate("trip.worn.collision")] == [4, 4, kept], 'he carries 4 at most; all is kept for the next visit', str(kept))
    q.locator('#battle').click(); q.evaluate("() => { E.scene('collision', 'maggot:2,ghoul:5,rest,rest,hero,rest,rest,rest,rest', {...cfg, pool: ['maggot', 'ghoul', 'bloat'], bodies: {maggot: {life: 1}, ghoul: {life: 2}, bloat: {life: 2}}}, {armor: 1, uses: 2}); drawAll(null); }")
    acts = q.locator('.carried .slot.act'); acts.nth(1).click(); idle(); armor = q.evaluate('E.state().armor'); acts.nth(0).click(); idle(); q.locator('.tile').nth(0).click(); idle(); q.locator('.tile').nth(1).click(); idle()
    r = q.evaluate("[E.state().tiles[0].m && E.state().tiles[0].kind === 'maggot' && E.state().tiles[0].life === 2, E.state().tiles[1].life, E.state().uses, E.state().clock]")
    report(armor == 5 and r == [False, 6, 0, 2], 'Armor refill fills it; in a Quarrel both are hit at once; all his abilities share the uses, and time passes with each', '%s %s' % (armor, r))
    q.reload(); over = q.evaluate("[...document.querySelectorAll('#kit, #shop, .item, .stop, .hcard')].filter(e => e.scrollWidth > e.clientWidth || e.scrollHeight > e.clientHeight).map(e => e.id || e.innerText)")
    report(not over and q.locator('#battle').bounding_box()['y'] < 940, 'nothing on the map is cut off', str(over)); report(not errors, 'no errors', str(errors[:2])); q.close()

def f_rules_of_items(br):   # tiles and items that need more than one look
    q = br.new_page(viewport=SCREEN); errors = []; q.on('pageerror', lambda e: errors.append(str(e))); q.goto(GAME.as_uri() + '#test')
    run = lambda who, items, board, do, over={}: q.evaluate("""([w, items, b, act, taps, o]) => { E.scene(w, b, {...cfg, items, pool: ['brute'], bodies: {brute: {life: 2}}, odds: {brute: 1}, startMonsters: 0}, o); const S = E.state(); (o.dirs || []).forEach(([i, d]) => { S.tiles[i].dir = d; }); const was = S.tiles.map(t => t && t.id);
      if (typeof act === 'number') E.step(act); else { E.press(act); taps.forEach(E.fire); } const s = E.state(); return {life: s.life, armor: s.armor, gold: s.gold, uses: E.state().uses, left: s.tiles.map((t, i) => t && t.id === was[i] ? t.m ? t.life : t.kind : i === s.hero ? 'hero' : 'new')}; }""", [who, items, board] + do + [over])
    R = 'rest,rest,rest,rest,hero,rest,rest,rest,rest'
    r = run('devourers', ['trade'], R, ['trade', []], {'life': 4}); report((r['life'], r['uses']) == (4, 1), 'Trade: without armor it is not used', str(r))
    r = [run('frostborn', ['antidote'], R.replace('rest', 'poison'), [1, []], {'life': 3})['life'], q.evaluate("() => { E.scene('frostborn', 'rest,heal,poisoner:3,rest,hero,rest,rest,rest,rest', {...cfg, items: ['antidote'], pool: ['poisoner'], bodies: {poisoner: {life: 2}}}, {life: 3}); E.step(1); return E.state().life; }")]; report(r == [4, 4], 'Antidote: poison gives 1 fist, from a Poisoner too', str(r))
    r = q.evaluate("() => [1, 0].map(a => { E.scene('frostborn', 'rest,rest,rest,rest,hero,rest,rest,rest,rest', {...cfg, items: ['bare']}, {life: 3, armor: a}); return E.power(); })"); report(r == [3, 4], 'Bare chest: 1 more without armor', str(r))
    r = [q.evaluate("n => { E.scene('frostborn', 'rest,ghoul:' + n + ',rest,rest,hero,rest,rest,rest,rest', {...cfg, items: ['big'], pool: ['ghoul'], bodies: {ghoul: {life: 2}}}, {life: 7}); E.step(1); return E.state().uses; }", n) for n in (5, 6)]; report(r == [1, 2], 'Big game: a kill of more than 5 fists gives his ability one more use, 5 does not', str(r))
    r = q.evaluate("() => { E.scene('frostborn', 'rest,mirror:2,rest,rest,hero,rest,rest,rest,rest', {...cfg, items: ['hush'], pool: ['brute', 'mirror'], bodies: {brute: {life: 2}, mirror: {life: 2}}}, {}); E.state().tiles[0] = E.unit('brute'); E.press('hush'); E.fire(0); E.tick({emptied: []}); return E.state().tiles.slice(0, 2).map(t => t.life); }"); report(r == [2, 2], 'Hush: a Brute grows no more, and a Mirror beside it has nothing to copy', str(r))
    r = q.evaluate("() => { E.scene('frostborn', 'brute,brute,rest,rest,hero,rest,rest,rest,rest', {...cfg, items: ['cut'], pool: ['brute'], bodies: {brute: {life: 2}}}, {}); E.tick({emptied: []}); E.tick({emptied: []}); E.state().tiles[1].life = 1; const was = E.state().tiles[0].life; E.press('cut'); return [was, E.state().tiles[0].life, E.state().tiles[1].life]; }"); report(r == [4, 3, 2], 'Cut down: grown fists are gone, a wound stays; then time passes and each Brute grows 1', str(r))
    r = q.evaluate("""() => { const c = {...cfg, items: ['cut'], pool: ['banner', 'phalanx', 'brute'], bodies: {banner: {life: 2}, phalanx: {life: 1}, brute: {life: 2}}}, S = () => E.state(), gold = () => document.querySelectorAll('.tile svg.bonus[data-pip=fist]').length;
      E.scene('legion', 'banner,phalanx,rest,brute,hero,rest,rest,rest,rest', c, {}); drawAll(null); const was = [S().tiles[1].life, S().life, gold()]; E.press('cut'); E.settle(); drawAll(null); const cut = [S().tiles[1].life, S().tiles[3].life, S().life, gold()];
      S().tiles[0] = E.tile('rest', 0); E.settle(); const less = S().tiles[1].life; S().tiles[0] = E.unit('banner'); S().tiles[2] = E.unit('brute'); E.settle(); return [was, cut, less, S().tiles[1].life]; }"""); report(r[0][2] > 0 and r[1] == [1, 3, 5, 1] and r[2] == 1 and r[3] > 1, 'Cut down: no golden fist is left on any monster or the hero (the Brute grew one as time passed); only new ones come back', str(r))
    r = [run('frostborn', ['moment'], 'brute:2,rest,rest,rest,hero,rest,rest,rest,rest', a)['left'][0] for a in ([1, []], ['moment', [1]])]; report(r == [3, 2], 'Frozen moment: a step without time passing', str(r))
    r = [run('frostborn', ['bribe'], 'rest,brute:5,rest,rest,hero,rest,rest,rest,rest', ['bribe', [1] if g > 1 else []], {'gold': g}) for g in (1, 3)]; report([r[0]['gold'], r[0]['uses'], r[1]['gold'], r[1]['uses'], r[1]['left'][1]] == [1, 1, 1, 0, 'new'], 'Bribe: 2 gold, and the monster is gone; with 1 gold it is not used', str(r))
    shown = q.evaluate("() => { trip.worn.legion = ['fist1', 'duel']; openMap(); return [...document.querySelectorAll('.hcard')].map(c => c.querySelectorAll('.has svg').length); }"); report(shown[3] == 2, "a hero's tile shows the items he carries", str(shown))
    r = [run(w, [], R.replace('rest', 'cheese'), [1, []])['life'] for w in ('frostborn', 'bastion', 'devourers')]; report(r == [7, 3, 7], 'Cheese: 2 fists past the limit, but never for Bastion', str(r))
    r = q.evaluate("() => { E.scene('frostborn', 'mage:1,ward,rest,rest,hero,rest,rest,rest,rest', {...cfg, items: [], pool: ['mage'], bodies: {mage: {life: 1}}}, {armor: 0}); const out = [], p = E.near; for (const to of [1, 4, 1, 4, 1]) { const s = E.state(); s.tiles.forEach((t, i) => { if (i && i !== s.hero && !(i === 1 && t && t.kind === 'ward')) s.tiles[i] = E.tile('rest', i); }); E.step(to); out.push(E.state().life); } return out; }"); report(r == [5, 5, 5, 5, 4], 'Protection potion: a Mage does not hurt him on the step that takes it and for 3 turns after it', str(r))
    r = q.evaluate("() => { E.scene('frostborn', 'heal,overdrive,brute:1,rest,rest,hero,rest,rest,rest', {...cfg, items: [], pool: ['brute'], bodies: {brute: {life: 1}}}, {life: 1}); drawAll(null); const S = () => E.state(), lit = [S().tiles[2].life, document.querySelectorAll('.tile')[0].querySelectorAll('[data-pip=fist]').length]; S().tiles[1] = E.tile('rest', 1); E.settle(); return [...lit, S().tiles[2].life, S().tiles[0].plus]; }"); report(r == [3, 4, 1, 0], 'Overdrive generator: 2 more on the tiles touching it for as long as it stands, without a step', str(r))
    q.evaluate("() => E.scene('frostborn', 'rest,imp:1,rest,rest,hero,rest,rest,rest,rest', {...cfg, items: [], pool: ['imp'], bodies: {imp: {life: 1}}}, {life: 1})"); r = q.evaluate("() => { E.step(1); return [E.state().hero, E.state().kills]; }"); report(r == [1, 1], 'a killed monster has no ability any more: a killed Imp does not grow back', str(r))
    r = q.evaluate("() => { E.scene('frostborn', 'rest,mage:1,rest,rest,hero,rest,rest,rest,rest', {...cfg, items: [], pool: ['mage'], bodies: {mage: {life: 1}}}, {}); const before = E.snap(), S = E.state(); S.log = []; E.step(1); const hit = S.log.find(e => e.type === 'struck'); return [soundOf(hit, before), S.log.filter(e => e.how === 'magic').length]; }"); report(r == ['hurt', 0], 'a killed Mage only hits with its fist, no spell', str(r))
    r = q.evaluate("() => { E.scene('frostborn', 'rest,mushroom,rest,rest,hero,rest,rest,rest,rest', {...cfg, items: [], pool: ['brute'], bodies: {brute: {life: 2}}}, {}); const out = []; for (const to of [1, 4, 1, 4, 1]) { E.state().tiles.forEach((t, i) => { if (t && !(i === 1 && t.kind === 'mushroom')) E.state().tiles[i] = E.tile('rest', i); }); E.step(to); out.push(E.state().life); } return out; }"); report(r == [8, 7, 6, 5, 5], 'Mushroom: 3 golden fists, then they go one at a time', str(r))
    r = q.evaluate("() => { const go = (b, o, turns) => { E.scene('frostborn', b, {...cfg, items: [], pool: ['brute', 'mage'], bodies: {brute: {life: 2}, mage: {life: 1}}}, o); for (let k = 0; k < turns; k++) E.tick({emptied: []}); return E.state(); }; const c = E.chestOf(go('rest,chest,rest,rest,hero,rest,rest,rest,rest', {}, 0).tiles[1]), d = E.chestOf(go('rest,chest,rest,rest,hero,rest,rest,rest,rest', {}, 9).tiles[1]); go('rest,chest,rest,rest,hero,rest,rest,rest,rest', {}, 2); E.step(1); const S = E.state(); return [c.gold, c.harm, d.gold, d.harm, S.gold, S.armor, S.life]; }"); report(r == [1, 2, 5, 10, 3, 0, 4], 'Chest: 1 gold and a hit of 2, up to 5 and 10; opening it pays the gold and hits him', str(r))
    r = q.evaluate("() => { E.scene('frostborn', 'banner,brute:2,rest,rest,hero,rest,rest,rest,rest', {...cfg, items: ['frost'], pool: ['brute', 'banner'], bodies: {brute: {life: 2}, banner: {life: 2}}}, {}); const was = E.state().tiles[1].life, out = []; E.press('frost'); out.push(E.state().tiles[1].life); for (let k = 0; k < 4; k++) { E.tick({emptied: []}); out.push(E.state().tiles[1].life); } return [was, ...out]; }"); report(r == [3, 2, 2, 2, 3, 4], 'Frost: no monster has an ability for 3 turns, then all are back', str(r))
    r = run('frostborn', [], 'brute:2,lantern,brute:2,rest,hero,rest,rest,brute:2,rest', [3, []]); report([r['left'][i] for i in (0, 2, 7)] == [2, 2, 3], 'Lantern: monsters touching it have no ability', str(r))
    r = q.evaluate("() => { E.scene('frostborn', 'bloat:5,bloat:2,rest,rest,hero,rest,rest,rest,rest', {...cfg, items: [], pool: ['bloat'], bodies: {bloat: {life: 2}}}, {life: 1, armor: 5}); const S = E.state(); S.tiles[1].life = 3; S.tiles[1].mx = S.tiles[1].raw = 3; S.tiles[0].f = 2; E.step(1); return [E.state().hero, E.state().tiles.map((t, i) => !t && i !== E.state().hero).filter(Boolean).length]; }"); report(r == [4, 0], 'a monster that survives his hit and dies as time passes leaves no empty place', str(r))
    r = q.evaluate("() => [[5, 5], [innerWidth - 5, 5], [5, innerHeight - 5], [innerWidth - 5, innerHeight - 5]].map(([x, y]) => { showTip({clientX: x, clientY: y}, 'Overdrive generator', 'While it stands, each tile touching it has +2 on its number.'); const b = document.getElementById('tip').getBoundingClientRect(), over = b.left < x && x < b.right && b.top < y && y < b.bottom; hideTip(); return b.left >= 0 && b.top >= 0 && b.right <= innerWidth && b.bottom <= innerHeight && !over; })"); report(r == [True] * 4, 'words by the pointer are never cut off at the ends of the screen', str(r))
    r = q.evaluate("() => { E.scene('frostborn', 'rest,shrine,rest,rest,hero,rest,rest,rest,rest', {...cfg, items: ['echo'], pool: ['brute'], bodies: {brute: {life: 2}}}, {}); const why = E.lacks('echo'); E.step(1); const S = () => E.state(), a = [S().uses, E.state().uses]; E.press('echo'); const b = [S().uses, E.state().uses]; S().last = {kind: 'gold', dir: -1}; E.press('echo'); return [why, a, b, S().gold]; }"); report(r == ['No tile', [2, 2], [2, 2], 1], 'Echo stone: the last tile again; a shrine gives back the use it took', str(r))
    r = run('frostborn', ['bastion:p'], R, [1, []]); report(r['life'] == 3, "Bastion's passive brings its limit of 3 fists", str(r))
    r = run('collision', ['legion:a'], 'rest,brute:1,rest,rest,hero,rest,rest,rest,rest', ['legion', [1]]); report(r['uses'] == 0 and r['left'][1] == 'hero', "Legion's ability works for another hero", str(r))
    r = q.evaluate("() => { E.scene('frostborn', 'heal,overdrive,brute:1,rest,rest,hero,rest,rest,rest', {...cfg, items: [], pool: ['brute'], bodies: {brute: {life: 1}}}, {}); drawAll(null); const look = () => [E.state().tiles[2].life, document.querySelectorAll('.tile')[0].querySelectorAll('[data-pip=fist]').length], a = look(); changeAmount('overdrive', 1); const b = look(); changeAmount('overdrive', -1); return [a, b, look()]; }"); report(r == [[3, 4], [4, 5], [3, 4]], 'the number of the Overdrive generator changed in the Board panel: the tiles touching it change at once', str(r))
    r = q.evaluate("() => { E.scene('reedstalkers', 'rest,rest,rest,rest,hero,rest,rest,rest,rest', {...cfg, items: []}, {}); const before = E.state().tiles.filter(t => t && t.kind === 'rest').length; E.scene('reedstalkers', 'rest,rest,rest,rest,hero,rest,rest,rest,rest', {...cfg, items: []}, {}); E.state().bossCame = true; E.state().tiles[0] = E.tile('rest', 0); E.settle(); return [before, E.state().tiles[0].kind]; }"); report(r == [0, 'rest'], 'Reedstalkers: rest ground is a damage tile until the boss comes, then it stays', str(r))
    report(not errors, 'no errors', str(errors[:2])); q.close()

def f_every(br):   # every tile and every item, used with real taps: what it says is what it does. A new one without a line here fails
    q = br.new_page(viewport=SCREEN); errors = []; q.on('pageerror', lambda e: errors.append(str(e))); q.goto(GAME.as_uri())
    # a line: hero, items, board, what is set, taps, what must be there after. b5: a monster with 5 fists and no ability (awake: a Brute that grows 1 each time); taps: a number is a tile, 'own' his ability, 'item' the first item. at: what is on a tile after ('new': another one)
    def play(who, items, board, over, taps):
        q.evaluate("""([w, items, b, o]) => { document.getElementById('end').style.display = 'none'; mode('playing'); hero = w; cfg = {...cfg, items, pool: ['brute'], bodies: {brute: {life: 2}}, odds: {brute: 1}, startMonsters: 0};
          E.scene(w, b.replace(/\\bb(\\d+)/g, 'brute:$1').replace(/\\br\\b/g, 'rest').replace(/\\bh\\b/g, 'hero'), cfg, {}); const S = E.state(), {dirs, n, awake, ...rest} = o; Object.assign(S, rest); S.tiles.forEach(t => { if (t && t.m && !awake) t.hushed = true; });
          for (const [i, d] of dirs || []) S.tiles[i].dir = d; if (n) S.tiles[1].n = n; E.settle(); window.was = S.tiles.map(t => t && t.id); drawAll(null); }""", [who, items, board, over])
        for t in taps:
            (q.locator('.tile').nth(t) if isinstance(t, int) else q.locator('#heroPanel .items .slot.act') if t == 'own' else q.locator('.carried .slot.act').first).click(); q.wait_for_function('() => !busy', timeout=20000)
        return q.evaluate("() => { const S = E.state(); return {life: S.life, armor: S.armor, gold: S.gold, uses: S.uses, ward: S.ward, frost: S.frost, time: S.clock, state: S.state, at: S.tiles.map((t, i) => i === S.hero ? 'hero' : t && t.id === was[i] ? t.m ? t.life : t.kind : 'new'), hushed: S.tiles.map(t => !!(t && t.hushed)), dirs: S.tiles.map(t => t && t.dir)}; }")
    n = q.evaluate("Object.fromEntries(Object.keys(NUMBERS.tiles.shares).map(k => [k, E.amountOf(k)]))"); T = lambda k: 'r,%s,r,r,h,r,r,r,r' % k; F = 'frostborn'; G = {'time': 1}
    tiles = {
        'heal': (F, [], T('heal'), {'life': 1}, [1], {'life': 1 + n['heal']}), 'food': (F, [], T('food'), {'life': 1}, [1], {'life': 1 + n['food']}), 'cheese': (F, [], T('cheese'), {}, [1], {'life': 5 + n['cheese']}),
        'bonfire': (F, [], T('bonfire'), {'life': 1}, [1], {'life': 5}), 'mushroom': (F, [], T('mushroom'), {}, [1], {'life': 5 + n['mushroom']}),
        'armor': (F, [], T('armor'), {'armor': 1}, [1], {'armor': 1 + n['armor']}), 'cloak': (F, [], T('cloak'), {'armor': 1}, [1], {'armor': 1 + n['cloak']}), 'ward': (F, [], T('ward'), {}, [1], {'ward': n['ward']}),
        'keg': (F, [], 'b5,keg,b5,b5,h,r,r,r,r', {}, [1], {'at': {0: 5 - n['keg'], 2: 5 - n['keg'], 3: 5}}), 'dynamite': (F, [], 'b5,dynamite,r,r,h,r,r,r,b5', {}, [1], {'at': {0: 5 - n['dynamite'], 8: 5 - n['dynamite']}}),
        'bolt': (F, [], 'b5,bolt,r,b5,h,r,r,r,b5', {}, [1], {'at': {0: 5 - n['bolt'], 3: 5 - n['bolt'], 8: 5}}),
        'fire': (F, [], 'fire,b5,b5,h,r,r,r,r,r', {'dirs': [[0, 'to 1']]}, [0], {'at': {1: 5 - n['fire'], 2: 5 - n['fire']}}), 'knife': (F, [], 'knife,b5,b5,h,r,r,r,r,r', {'dirs': [[0, 'to 1']]}, [0], {'at': {1: 5 - n['knife'], 2: 5}}),
        'execution': (F, [], 'b2,execution,b3,r,h,r,r,r,r', {}, [1], {'at': {0: 'new', 2: 3}}), 'gold': (F, [], T('gold'), {}, [1], {'gold': n['gold']}), 'chest': (F, [], T('chest'), {'n': 3}, [1], {'gold': 3, 'armor': 0, 'life': 4}),
        'shrine': (F, [], T('shrine'), {}, [1], {'uses': 2}), 'altar': (F, [], T('altar'), {}, [1], {'life': 5 - n['altar'], 'uses': 1 + n['altar']}), 'swap': (F, [], 'b4,swap,b3,r,h,r,r,r,r', {'life': 1}, [1], {'life': 4, 'at': {0: 1, 2: 3}}),
        'overdrive': (F, [], 'b1,overdrive,r,heal,h,r,r,r,r', {}, [5], {'at': {0: 1 + n['overdrive']}}), 'lantern': (F, [], T('lantern'), {}, [5], {'at': {1: 'lantern'}}), 'rest': ('menders', [], T('r'), {'life': 2}, [1], {'life': 2, 'armor': 5}), 'poison': (F, [], T('poison'), {}, [1], {'life': 5 - n['poison'], 'armor': 5}),
    }
    chestsafe = play(F, [], T('chest'), {'n': 5, 'ward': 1, 'life': 1, 'armor': 0}, [1]); report([chestsafe['state'], chestsafe['life'], chestsafe['gold']] == ['play', 1, 5], 'a chest of 10 opened under protection does not hurt him', str(chestsafe))
    B = 'r,b4,r,r,h,r,r,r,r'
    items = {
        'plate': (F, ['plate'], T('r'), {'armor': 1}, ['item'], {'armor': 5}), 'reroll': (F, ['reroll'], B, {}, ['item', 1], {'at': {1: 'new'}}), 'duel': (F, ['duel'], 'b5,b3,r,r,h,r,r,r,r', {}, ['item', 0, 1], {'at': {0: 2, 1: 'new'}}), 'trade': (F, ['trade'], T('r'), {'life': 2, 'armor': 4}, ['item'], {'life': 4, 'armor': 2}),
        **{'make_' + k: (F, ['make_' + k], 'gold,b4,r,r,h,r,r,r,r', {}, ['item', 0], {'kind': [0, k], 'at': {1: 4}}) for k in ('keg', 'fire', 'bolt', 'knife', 'dynamite')},
        'armor1': (F, ['armor1'], T('armor'), {}, [1], {'armor': 6}), 'fist1': (F, ['fist1'], T('heal'), {}, [1], {'life': 6}), 'doctor': (F, ['doctor'], T('heal'), {'armor': 1}, [1], {'life': 5, 'armor': 1 + n['heal']}), 'smith': (F, ['smith'], T('armor'), {'life': 1}, [1], {'armor': 5, 'life': 1 + n['armor']}),
        'antidote': (F, ['antidote'], T('poison'), {'life': 3}, [1], {'life': 3 + n['poison']}), 'bare': (F, ['bare'], 'r,b5,r,r,h,r,r,r,r', {'life': 3, 'armor': 0, 'ward': 1}, [1], {'at': {1: 1}}), 'big': (F, ['big'], 'r,b6,r,r,h,r,r,r,r', {'life': 7}, [1], {'uses': 2}),
        'harvest': (F, ['harvest'], 'gold,gold,heal,r,h,r,r,r,gold', {}, ['item', 0], {'gold': 3 * n['gold'], 'at': {0: 'new', 1: 'new', 2: 'heal', 8: 'new'}}), 'hush': (F, ['hush'], B, {'awake': 1}, ['item', 1], {'hushed': [1], 'at': {1: 4}}), 'cut': (F, ['cut'], 'b2,overdrive,r,r,h,r,r,r,r', {}, ['item'], {'at': {0: 2}}),
        'moment': (F, ['moment'], T('gold'), {}, ['item', 1], {'gold': 1, 'time': 0}), 'bribe': (F, ['bribe'], B, {'gold': 3}, ['item', 1], {'gold': 1, 'kind': [1, 'rest']}), 'grenade': (F, ['grenade'], B, {'life': 2}, ['item'], {'life': 3, 'at': {1: 2}}), 'equal': (F, ['equal'], 'b5,b4,r,r,h,r,r,r,r', {}, ['item'], {'at': {0: 5, 1: 1}}),
        'frost': (F, ['frost'], B, {'awake': 1}, ['item'], {'frost': 3, 'at': {1: 4}}), 'echo': (F, ['echo'], T('gold'), {}, [1, 'item'], {'gold': 2 * n['gold'], 'time': 2}), 'overplate': (F, ['overplate'], T('armor'), {}, [1], {'armor': 5 + n['armor']}), 'scrap': (F, ['scrap'], 'b1,keg,r,r,h,r,r,r,r', {'armor': 1}, [1], {'armor': 2}), 'copper': (F, ['copper'], 'b5,bolt,r,b5,h,r,r,r,r', {}, [1], {'gold': 2}),
        'frostborn:p': ('menders', ['frostborn:p'], T('r'), {'life': 1}, [1], {'life': 2}), 'frostborn:a': (F, [], B, {}, ['own', 1], {'armor': 5, 'life': 5, 'at': {1: 'hero'}}),
        'arcanists:p': (F, ['arcanists:p'], 'b5,keg,r,r,h,r,r,r,r', {}, [1], {'at': {0: 5 - 2 * n['keg']}}), 'arcanists:a': ('arcanists', [], 'r,r,r,r,h,r,r,r,gold', {}, ['own', 8], {'gold': n['gold'], 'at': {4: 'hero', 8: 'new'}}),
        'menders:p': (F, ['menders:p'], T('food'), {'life': 1}, [1], {'life': 2 + n['food']}), 'menders:a': ('menders', [], T('r'), {'life': 1}, ['own'], {'life': 5}),
        'legion:p': (F, ['legion:p'], 'r,b4,r,b4,h,r,r,r,r', {}, [], {'life': 7, 'time': 0}), 'legion:a': ('legion', [], 'r,b1,r,r,h,r,r,b4,r', {}, ['own', 1], {'at': {1: 'hero', 7: 4}}),
        'bastion:p': (F, ['bastion:p'], T('armor'), {}, [1], {'armor': 5 + 2 * n['armor'], 'life': 3}), 'bastion:a': ('bastion', [], 'r,b5,r,r,h,r,r,r,r', {'armor': 9}, ['own', 1], {'at': {1: 1}}),
        'collision:p': (F, ['collision:p'], 'r,b5,r,r,b5,r,r,h,r', {'life': 3}, [4], {'at': {1: 2, 4: 2}}), 'collision:a': ('collision', [], 'gold,b4,r,r,h,r,r,r,r', {}, ['own', 0, 1], {'kind': [1, 'gold']}),
        'thieves:p': (F, ['thieves:p'], T('gold'), {}, [1], {'gold': 1 + n['gold']}), 'thieves:a': ('thieves', [], 'r,r,r,r,h,r,r,r,gold', {}, ['own', 8], {'gold': 1 + n['gold'], 'at': {8: 'hero'}}),
        'rotborn:p': (F, ['rotborn:p'], 'b5,poison,r,r,h,r,r,r,b5', {}, [1], {'life': 5, 'at': {0: 5 - n['dynamite'], 8: 5 - n['dynamite']}}), 'rotborn:a': ('rotborn', [], 'b5,r,r,r,h,r,r,r,b5', {}, ['own', 0], {'at': {0: 3, 8: 5}}),
        'reedstalkers:p': (F, ['reedstalkers:p'], 'gold,gold,gold,gold,h,gold,gold,gold,r', {}, [], {'no rest': 8, 'time': 0}), 'reedstalkers:a': ('reedstalkers', [], 'fire,gold,gold,gold,h,gold,gold,gold,gold', {'dirs': [[0, 'to 1']]}, ['own', 0, 3], {'points': [0, 3]}),
        'devourers:p': (F, ['devourers:p'], 'r,b2,r,r,h,r,r,r,r', {'life': 4, 'ward': 1}, [1], {'life': 5, 'armor': 0}), 'devourers:a': ('devourers', [], 'r,b3,r,r,h,r,r,r,r', {}, ['own', 1], {'life': 8, 'at': {1: 'new'}}),
    }
    kinds, ids = q.evaluate("[Object.keys(NUMBERS.tiles.shares).filter(k => k !== 'monster'), Object.keys(E.ITEMS)]"); report(set(kinds) == set(tiles) and set(ids) == set(items), 'every tile and every item has a line in this test', str(set(kinds) ^ set(tiles) | set(ids) ^ set(items)))
    to = lambda i, j: q.evaluate("([i, j]) => [0, 1, 2, 3].find(d => E.toward(i, d) === j)", [i, j])
    for what, table in (('tile', tiles), ('item', items)):
        for k, (who, carried, board, over, taps, want) in table.items():
            over = {**over, 'dirs': [[i, to(i, int(d[3:]))] for i, d in over.get('dirs', [])]}
            r = play(who, carried, board, over, taps); want = {**G, **want}; bad = []
            for key, v in want.items():
                if key == 'at': ok = all(r['at'][i] == x for i, x in v.items())
                elif key == 'kind': ok = q.evaluate("i => E.state().tiles[i].kind", v[0]) == v[1]
                elif key == 'hushed': ok = all(r['hushed'][i] for i in v)
                elif key == 'no rest': ok = q.evaluate("i => E.blastOf(E.state().tiles[i].kind) !== null", v)
                elif key == 'points': ok = r['dirs'][v[0]] == to(*v)
                else: ok = r[key] == v
                if not ok: bad.append(key)
            if taps and taps[0] in ('own', 'item') and r['uses'] != 0: bad.append('uses')
            report(not bad, '%s %s: does what it says' % (what, k), '' if not bad else 'wrong: %s; wanted %s; got %s' % (bad, want, r))
    colored = q.evaluate("Object.keys(E.ITEMS).filter(id => !itemIcon(id).style.background)"); report(not colored, 'every item stands on the color of what it works with', str(colored))
    report(not errors, 'no errors', str(errors[:2])); q.close()

FLOWS = {'every': f_every, 'items': f_rules_of_items, 'journey': f_journey, 'test_rules': f_test_rules, 'test_page': f_test_page}
def run(names=()):
    with sync_playwright() as p:
        br = p.chromium.launch()
        for n in names or FLOWS:
            NOW[0] = n; FLOWS[n](br)
        br.close()
