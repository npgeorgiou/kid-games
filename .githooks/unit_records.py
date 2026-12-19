# Unit records: the design process of docs/design-rules.md ("Units, heroes and items") made checkable. Run by the commit check (commit-msg) and the push check (pre-push).
# 1. A game with a units/ folder: every unit in its page's KINDS list has a record units/<unit>.md, unless units/legacy.txt names it (made before the process; remove a line when its record exists).
# 2. Research: a table of at least 12 rows from at least 5 library games; each row's card exists in three-bases-cards.tsv (the card database's names, or a tile or monster row of the game's tiles.md or inspiration.md); every query of RESEARCH_QUERIES is the query of some row.
# 3. Situation: the family's one situation, written out. Candidates: 3 for the unit, each from a research row and saying which unit it makes hard to kill, one chosen.
# 4. Test games: with and without numbers, a pick-differs line (no minimum), and the situation appearing on the board.
# 5. Rule check: one row, verdict ok, for every line of WARNINGS.md (W1..) and every numbered family rule of enemy-item-options.md (F1..).
# 5b. Test games: the lines of the Test games section are the lines games/<game>/tools/simulate.py <unit> prints (the game's own rules play); run by the push check, not the commit check.
# 6. Owner yes: a line with his words, committed before the commit that adds the unit to the page.
import os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
INDEX = os.path.join(HERE, 'three-bases-cards.tsv')  # game, card, category of every card of the Three Bases card database (library/cards_db/cards.sqlite: card where is_keyword=0 and is_stub=0)
RESEARCH_QUERIES = ['compare', 'together', 'feeds', 'fed', 'chains', 'both', 'cares', 'makes', 'keyword_lift']
LIBRARY_GAMES = ['duelyst', 'faeria', 'gwent', 'inscryption', 'into_the_breach', 'marvel_snap', 'monster_train', 'runeterra', 'stormbound', 'sts1']
SECTIONS = ['Feeling', 'Research', 'Situation', 'Candidates', 'Test games', 'Rule check', 'Owner yes']
MIN_ROWS, MIN_GAMES, MIN_PICK = 12, 5, 5


def table(body):  # the rows of a markdown table, each as {lower-case header: cell}
    rows = [[c.strip() for c in l.strip().strip('|').split('|')] for l in body.splitlines() if l.strip().startswith('|')]
    rows = [r for r in rows if not all(re.fullmatch(r':?-+:?', c) for c in r)]
    return [dict(zip([h.lower() for h in rows[0]], r)) for r in rows[1:]] if rows else []


def rule_ids(gd):
    ids = []
    w = os.path.join(gd, 'WARNINGS.md')
    if os.path.exists(w): ids += ['W%d' % (i + 1) for i, _ in enumerate(l for l in open(w, encoding='utf-8') if l.startswith('- '))]
    o = os.path.join(gd, 'enemy-item-options.md')
    if os.path.exists(o):
        m = re.search(r'^## Rules for families\s*$(.*?)(?=^## |\Z)', open(o, encoding='utf-8').read(), re.M | re.S)
        ids += ['F' + n for n in re.findall(r'^(\d+)\. ', m.group(1), re.M)] if m else []
    return ids


def check_record(unit, text, gd, cards):
    sec = {h: b.strip() for h, b in re.findall(r'^## (.+?)\s*$(.*?)(?=^## |\Z)', text, re.M | re.S)}
    bad = ['no "## %s" or it is empty' % h for h in SECTIONS if not sec.get(h)]
    if bad: return bad
    ref = ''.join(open(os.path.join(gd, f), encoding='utf-8').read().lower() for f in ('tiles.md', 'inspiration.md') if os.path.exists(os.path.join(gd, f)))
    rows = table(sec['Research'])
    for lab in ('Concepts', 'Links', 'Keywords'):  # the saved results of step 2, not only card rows
        m = re.search(r'^%s:\s*(\S.*)$' % lab, sec['Research'], re.M)
        if not m or len(m.group(1)) < 20: bad.append('research has no "%s:" line with the saved results (faction concepts, tightest concept links, keyword_lift output)' % lab)
    if len(rows) < MIN_ROWS: bad.append('research has %d rows; at least %d' % (len(rows), MIN_ROWS))
    unk = sum(1 for r in rows if not r.get('what it does') or r.get('what it does', '').strip().lower().startswith('unknown'))
    if unk * 4 > len(rows): bad.append('research: %d of %d rows say unknown or are empty; at most 1 in 4' % (unk, len(rows)))
    games = set()
    for n, r in enumerate(rows, 1):
        g, c = r.get('game', '').lower(), r.get('card', '')
        if g in LIBRARY_GAMES:
            games.add(g)
            if (g, c.lower()) not in cards: bad.append('research row %d: "%s" is not a card of %s' % (n, c, g))
        elif g in ('tiles', 'inspiration'):
            if c.lower() not in ref: bad.append('research row %d: "%s" is in neither tiles.md nor inspiration.md' % (n, c))
        else: bad.append('research row %d: game "%s" is not a library game, tiles or inspiration' % (n, g))
        if r.get('query') not in RESEARCH_QUERIES: bad.append('research row %d: query "%s" is not one of %s' % (n, r.get('query'), ', '.join(RESEARCH_QUERIES)))
        for k in ('what it does', 'gives', 'fits'):
            if not r.get(k): bad.append('research row %d: "%s" is empty' % (n, k))
    if len(games) < MIN_GAMES: bad.append('research names %d library games; at least %d' % (len(games), MIN_GAMES))
    bad += ['no research row uses the query "%s"' % q for q in RESEARCH_QUERIES if q not in {r.get('query') for r in rows}]
    cand = [r for r in table(sec['Candidates']) if r.get('unit') == unit]
    if len(cand) != 3: bad.append('%d candidates for the unit; exactly 3' % len(cand))
    for r in cand:
        s = re.fullmatch(r'R(\d+)', r.get('source', ''))
        if not s or not 1 <= int(s.group(1)) <= len(rows): bad.append('candidate "%s": its source is not a research row (R1..R%d)' % (r.get('candidate'), len(rows)))
        if not r.get('makes hard'): bad.append('candidate "%s": "makes hard" is empty' % r.get('candidate'))
    chosen = [r for r in cand if r.get('chosen', '').lower() == 'yes']
    if len(chosen) != 1: bad.append('%d candidates are chosen; exactly 1' % len(chosen))
    t = sec['Test games']
    for k in ('With', 'Without'):
        if not re.search(r'^%s: hearts lost [\d.]+, won \d+%%' % k, t, re.M): bad.append('test games: no line "%s: hearts lost N, won N%%"' % k)
    if not re.search(r'^Pick differs: (\d+)%', t, re.M): bad.append('test games: no line "Pick differs: N%"')
    m = re.search(r'^Situation: (\d+)%', t, re.M)
    if not m or int(m.group(1)) < 1: bad.append('test games: the situation never appears (no line "Situation: N%", N above 0)')
    ok = {r.get('rule') for r in table(sec['Rule check']) if r.get('verdict', '').lower() == 'ok'}
    bad += ['rule check: no row with verdict ok for %s' % i for i in rule_ids(gd) if i not in ok]
    if not re.search(r'^Owner yes: \S+(\s+\S+)+', sec['Owner yes'], re.M): bad.append('no line "Owner yes: <his words>" of at least 2 words')
    return bad


def units_of(page):
    m = re.search(r'const KINDS = \{(.*?)\};', open(page, encoding='utf-8').read(), re.S)
    return re.findall(r'(\w+): \{', m.group(1)) if m else []


def unit_records(game, root=ROOT, index=INDEX):
    gd = os.path.join(root, 'games', game)
    ud, page = os.path.join(gd, 'units'), os.path.join(gd, game + '.html')
    if not os.path.isdir(ud) or not os.path.exists(page): return []
    cards = {(a, b.lower()) for a, b, *_ in (l.rstrip('\n').split('\t') for l in open(index, encoding='utf-8'))}
    lp = os.path.join(ud, 'legacy.txt')
    legacy = {l.strip() for l in open(lp, encoding='utf-8') if l.strip() and not l.startswith('#')} if os.path.exists(lp) else set()
    problems = []
    for u in units_of(page):
        if u in legacy: continue
        p = os.path.join(ud, u + '.md')
        if not os.path.exists(p): problems.append('%s: unit %s has no record units/%s.md' % (game, u, u)); continue
        problems += ['%s: unit %s: %s' % (game, u, b) for b in check_record(u, open(p, encoding='utf-8').read(), gd, cards)]
    return problems


def first_commit(root, *args):  # the oldest commit whose change adds or removes the text (git log -S)
    out = subprocess.run(['git', 'log', '--reverse', '--format=%H'] + list(args), cwd=root, capture_output=True, text=True).stdout.split()
    return out[0] if out else None


def record_order(game, root=ROOT):  # rule 6, from history, so only for what is committed
    gd = os.path.join(root, 'games', game)
    ud, page = os.path.join(gd, 'units'), os.path.join(gd, game + '.html')
    if not os.path.isdir(ud) or not os.path.exists(page): return []
    lp = os.path.join(ud, 'legacy.txt')
    legacy = {l.strip() for l in open(lp, encoding='utf-8') if l.strip() and not l.startswith('#')} if os.path.exists(lp) else set()
    problems = []
    for u in units_of(page):
        if u in legacy: continue
        rel = lambda f: os.path.relpath(f, root)
        added = first_commit(root, '-S%s: {' % u, '--', rel(page))
        yes = first_commit(root, '-SOwner yes:', '--', rel(os.path.join(ud, u + '.md')))
        if not added or not yes: continue
        if yes == added or subprocess.run(['git', 'merge-base', '--is-ancestor', yes, added], cwd=root).returncode:
            problems.append('%s: unit %s was added to the page before (or in the same commit as) his yes in its record' % (game, u))
    return problems


def simulation(game, root=ROOT):  # rule 5b
    gd = os.path.join(root, 'games', game)
    ud, page, sim = os.path.join(gd, 'units'), os.path.join(gd, game + '.html'), os.path.join(gd, 'tools', 'simulate.py')
    if not os.path.isdir(ud) or not os.path.exists(page): return []
    lp = os.path.join(ud, 'legacy.txt')
    legacy = {l.strip() for l in open(lp, encoding='utf-8') if l.strip() and not l.startswith('#')} if os.path.exists(lp) else set()
    problems = []
    for u in units_of(page):
        rec = os.path.join(ud, u + '.md')
        if u in legacy or not os.path.exists(rec): continue
        r = subprocess.run([sys.executable, sim, u], cwd=gd, capture_output=True, text=True)
        if r.returncode: problems.append('%s: unit %s: the test games did not run: %s' % (game, u, (r.stdout + r.stderr).strip().splitlines()[-1:] or r.returncode)); continue
        text = open(rec, encoding='utf-8').read()
        sec = re.search(r'^## Test games\s*$(.*?)(?=^## |\Z)', text, re.M | re.S)
        have = set(sec.group(1).splitlines()) if sec else set()
        problems += ['%s: unit %s: the record lacks the test games line "%s" (run tools/simulate.py %s)' % (game, u, l, u) for l in r.stdout.splitlines() if l not in have]
    return problems
