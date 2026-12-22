"""The rank games' lists (corpus/games/*.tsv) as a database: corpus/games/lists.sqlite, made here and made again whenever a list changes; never committed.
Tables: thing (the 12 columns, plus game, num fields: damage, rel = damage against the same character's usual, life, speed, cooldown, uses), tag (thing, tag)."""
import collections, csv, glob, os, re, sqlite3, statistics

HERE = os.path.dirname(os.path.abspath(__file__)); LISTS = os.path.normpath(os.path.join(HERE, '..', 'corpus', 'games')); DB = os.path.join(LISTS, 'lists.sqlite')
SHORT = {'darkest_dungeon': 'dd', 'darkest_dungeon_2': 'dd2', 'black_reliquary': 'br', 'iratus': 'ir', 'legend_of_keepers': 'lok', 'circus_electrique': 'ce', 'warsaw': 'wa', 'vambrace_cold_soul': 'va'}
TAGGED = {  # plain word: the tags it stands for, any of them
    'poison': 'blight', 'move': 'push pull swap shuffle move_ally step_forward step_back', 'step': 'step_forward step_back', 'charge': 'step_forward', 'retreat': 'step_back', 'hurt': 'hurt_condition', 'shield': 'block armour',
    'strength': 'strengthen', 'grow': 'strengthen', 'weak': 'weaken', 'everyone': 'many', 'freeze': 'frost stun', 'root': 'hold', 'combo': 'uses_mark', 'again': 'extra_action', 'helper': 'summon', 'eat': 'eat_ally', 'survive': 'survive', 'faster': 'sooner', 'slower': 'later', 'ground': 'rank_effect', 'defence': 'block armour dodge',
}
LIBRARY = {'disease': 'weaken', 'control': 'steal', 'flee': 'move', 'blight': 'poison', 'bleed': 'poison', 'block': 'armor', 'armour': 'armor', 'shield': 'armor', 'riposte': 'thorns', 'charge': 'move', 'retreat': 'move', 'shuffle': 'move', 'swap': 'move', 'step_forward': 'move', 'step_back': 'move', 'move_ally': 'move', 'hold': 'root',
           'strengthen': 'grow', 'summon': 'helper', 'taunt': 'guard', 'eat_ally': 'eat', 'many': 'everyone', 'extra_action': 'again', 'rank_effect': 'ground', 'frost': 'freeze', 'uses_mark': 'mark'}  # a tag: the library's word

def known_tags():
    return [t for l in open(os.path.join(LISTS, 'FORMAT.md'), encoding='utf-8').read().split('## Tags')[1].splitlines() if re.match(r'\| [a-z]', l) for t in l.split('|')[1].split()]

def rows():
    for f in sorted(glob.glob(os.path.join(LISTS, '*.tsv'))):
        for r in csv.DictReader([l for l in open(f, encoding='utf-8') if l.strip() and l[0] != '#'], delimiter='\t', quoting=csv.QUOTE_NONE): yield os.path.basename(f)[:-4], r

def fits(word, r, tags):
    mine = set(r['tags'].split())
    if word in tags or word in TAGGED: return bool(mine & set(TAGGED.get(word, word).split()))
    return re.search(re.escape(word), ' '.join((r['name'], r['who'], r['group'], r['does'])), re.I) is not None

def main(args):
    opt = {}
    for k in ('kind', 'side', 'from', 'on', 'game', 'who'):
        if '--' + k in args: i = args.index('--' + k); opt[k] = args[i + 1]; del args[i:i + 2]
    every, full = '--all' in args, '--full' in args; words = [a.lower() for a in args if not a.startswith('--')]
    if '--tags' in args: print(open(os.path.join(LISTS, 'FORMAT.md'), encoding='utf-8').read().split('## Tags')[1].strip()); return
    if '--games' in args: subprocess.run([sys.executable, os.path.join(HERE, 'check_lists.py')]); return
    if not words and not opt: sys.exit(__doc__)
    tags, found = set(known_tags()), collections.OrderedDict()
    for g, r in rows():
        if opt.get('game', g) != g or opt.get('kind', r['kind']) != r['kind'] or opt.get('side', r['side']) != r['side']: continue
        if 'who' in opt and opt['who'].lower() not in (r['who'].lower(), r['name'].lower() if r['kind'] == 'character' else ''): continue
        if 'from' in opt and opt['from'] not in r['from']: continue
        if 'on' in opt:
            side, _, rank = opt['on'].partition(':')
            if not any(p.split(':')[0] in (side, 'anyone' if side != 'self' else side) and rank in p.partition(':')[2] for p in r['on'].split('+')): continue
        if all(fits(w, r, tags) for w in words): found.setdefault(g, []).append(r)
    print(f"RANK GAMES: {sum(map(len, found.values()))} in {len(found)} games")
    for g, rs in found.items():
        print(f'[{g}, {len(rs)}]')
        show = rs if every or 'who' in opt else rs[::max(1, len(rs) // 6)][:6]
        for r in show:
            ranks = f" ({r['from']} > {r['on']}{', all' if r['targets'] == 'all' else ''})" if r['kind'] == 'ability' else ''
            if r['group'] == 'camp': ranks = ' (at camp)'
            who = r['who'] if r['who'] != '-' else r['group'] if r['group'] != '-' else r['kind']
            print(f"  {who} / {r['name']}{ranks}: {r['does']}" + (f"  | {r['numbers']} | {r['source']}" if full else ''))
    if 'game' in opt or 'who' in opt or not words or opt.get('kind', 'ability') not in ('ability', 'item', 'passive', 'effect'): return
    asked = list(dict.fromkeys(LIBRARY.get(w, w) for w in words)); print('\nCARD LIBRARY, ' + ' '.join(asked)); sys.stdout.flush()
    subprocess.run([sys.executable, os.path.join(HERE, 'library.py'), 'cards'] + asked + (['--all'] if every else []))

if __name__ == '__main__': main(sys.argv[1:])

def known_tags():
    return [t for l in open(os.path.join(LISTS, 'FORMAT.md'), encoding='utf-8').read().split('## Tags')[1].splitlines() if re.match(r'\| [a-z]', l) for t in l.split('|')[1].split()]

def one(pattern, s): m = re.search(pattern, s); return float(m.group(1)) if m else None

def damage(n):  # (value, True when it is a share of the user's own strength)
    m = re.search(r'\bdamage ([+-]?)(\d+(?:\.\d+)?)(?:-(\d+(?:\.\d+)?))?(%?)', n)
    if not m: return None, False
    sign, lo, hi, share = m.groups(); v = (float(lo) + float(hi or lo)) / 2
    if share: v = (100 + v if sign == '+' else 100 - v if sign == '-' else v) / 100
    t = re.search(r'(\d+) times', n); return v * (int(t.group(1)) if t and int(t.group(1)) < 7 else 1), bool(share)

def build():
    if os.path.exists(DB): os.remove(DB)
    c = sqlite3.connect(DB); cols = 'game kind side grp who name froms reach targets does numbers tags source'.split()
    c.execute(f"create table thing (id integer primary key, {', '.join(cols)}, damage real, rel real, life real, speed real, cooldown real, uses real)")
    c.execute('create table tag (thing integer, tag text)'); n, hits = 0, collections.defaultdict(list)
    for f in sorted(glob.glob(os.path.join(LISTS, '*.tsv'))):
        for r in csv.DictReader([l for l in open(f, encoding='utf-8') if l.strip() and l[0] != '#'], delimiter='\t', quoting=csv.QUOTE_NONE):
            n += 1; g = SHORT[os.path.basename(f)[:-4]]; v = r['numbers'].lower(); d, share = damage(v) if r['kind'] == 'ability' else (None, False)
            c.execute(f"insert into thing values ({','.join('?' * 20)})", [n, g] + [r[k] for k in 'kind side group who name from on targets does numbers tags source'.split()] +
                      [d, d if share else None, one(r'\blife (\d+)', v), one(r'\bspeed (\d+)', v), one(r'cooldown (\d+)', v), one(r'(\d+) uses?\b', v)])
            c.executemany('insert into tag values (?,?)', [(n, t) for t in r['tags'].split() if t != '-'])
            if d and not share: hits[g, r['side'], r['who']].append((n, d))
    for v in hits.values():
        m = statistics.median(d for _, d in v)
        if len(v) > 1 and m: c.executemany('update thing set rel=? where id=?', [(d / m, i) for i, d in v])
    c.execute('create index t1 on tag(tag)'); c.execute('create index t2 on tag(thing)'); c.commit(); return c

def db():
    src = glob.glob(os.path.join(LISTS, '*.tsv')) + [os.path.abspath(__file__)]
    c = sqlite3.connect(DB) if os.path.exists(DB) and os.path.getmtime(DB) > max(map(os.path.getmtime, src)) else build()
    c.row_factory = sqlite3.Row; return c
