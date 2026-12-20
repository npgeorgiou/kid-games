#!/usr/bin/env python3
# The soup of a family (step 2 of docs/design-rules.md, "Units, heroes and items"):
#   python3 tools/soup/soup.py <family> <three-bases folder> [output file]      e.g. arcanists /path/to/three-bases games/dungeon-solo/units/arcanists-soup.md
# Cards that carry the family's concepts, the library's card-to-card lines between them, and what is special to the family (lift against all lines), with real card texts.
import collections, csv, gzip, os, re, shutil, sqlite3, subprocess, sys, tempfile
fam, TB = sys.argv[1], sys.argv[2]
out = sys.argv[3] if len(sys.argv) > 3 else None
DB = os.path.join(TB, 'library', 'cards_db')
MIN_GAMES, MIN_LINES, GROUPS, REACTIONS, EXAMPLES = 2, 20, 10, 3, 2
row = next(r for r in csv.DictReader(open(os.path.join(TB, 'factions/roster/work/kernel_factions.tsv'), encoding='utf-8'), delimiter='\t') if r['name'].lower() == fam.lower())
cons = row['kernel'].split(',') + row['added'].split(',')
tmp = tempfile.mkdtemp(); links = os.path.join(tmp, 'links.sqlite')
with gzip.open(os.path.join(DB, 'links.sqlite.gz')) as f, open(links, 'wb') as g: shutil.copyfileobj(f, g)
C = sqlite3.connect(os.path.join(DB, 'cards.sqlite')); L = sqlite3.connect(links); LIB = sqlite3.connect(os.path.join(TB, 'library', 'three-bases-library.sqlite'))
S = {r[0] for r in C.execute('select distinct card from flat_concept where concept in (%s)' % ','.join('?' * len(cons)), cons)}
name = {i: (n, g) for i, n, g in C.execute('select id, name, game from card')}
DO, REF = collections.defaultdict(list), collections.defaultdict(list)
for ab, seq, act in C.execute('select ability, seq, act from flat_do'): DO[ab].append((seq, act))
for ab, role, h, k in C.execute('select ability, role, happening, kind from flat_ref'): REF[ab].append((role, h, k))
def parse(x): return [(int(m[1]), None if m[2] is None else int(m[2])) for m in (re.fullmatch(r'(\d+)(?:\.(\d+))?', i.strip()) for i in (x or '').split(';')) if m]
def effect_side(x): return {a for ab, seq in parse(x) for sq, a in DO[ab] if seq is None or seq == sq}
def reaction_side(x):
    r = {('fires when ' + h) if role == 'trigger' else ('counts ' + h + (' of ' + k if k else '')) for ab, seq in parse(x) for role, h, k in REF[ab] if role != 'makes'}
    return r or {'does ' + a for a in effect_side(x)}   # no reading: B's own effect
every, inside, games, example = collections.Counter(), collections.Counter(), collections.defaultdict(set), collections.defaultdict(list)
for g, a, b, aab, bab in L.execute('select game, a, b, a_ab, b_ab from link'):
    A, B = effect_side(aab), reaction_side(bab)
    for x in A:
        for y in B:
            every[(x, y)] += 1
            if a in S and b in S:
                inside[(x, y)] += 1; games[(x, y)].add(g)
                if len(example[(x, y)]) < 40: example[(x, y)].append((a, b, g))
total_all, total_in = sum(every.values()), sum(inside.values())
rows = [((n / total_in) / (every[k] / total_all), n, len(games[k]), k) for k, n in inside.items() if len(games[k]) >= MIN_GAMES and n >= MIN_LINES]
by_effect = collections.defaultdict(list)
for r in rows: by_effect[r[3][0]].append(r)
def text(i):
    t = LIB.execute('select text from entities where id=?', (i,)).fetchone()
    return ' '.join((t[0] if t else '').split())[:220]
commit = subprocess.run(['git', '-C', TB, 'rev-parse', '--short=12', 'HEAD'], capture_output=True, text=True).stdout.strip() or 'unknown'
lines = [f'# {fam} soup: what is special to this faction', '',
         f'Concepts: {", ".join(cons)}', f'Three Bases: {commit}', f'Cards: {len(S)} cards of the library carry these concepts. Lines: the library\'s card-to-card lines between two of them.',
         'Each group: card A does something; card B reacts. Lift 2.0 = twice as common among these cards as among all lines. Only reactions seen in at least 2 games and 20 lines.', '']
def examples_of(key):  # pairs where both cards have a text, one per game first
    good = [e for e in example[key] if text(e[0]) and text(e[1])]; seen = set(); pick = []
    for e in good:
        if e[2] not in seen: seen.add(e[2]); pick.append(e)
    return (pick + [e for e in good if e not in pick])[:EXAMPLES]
shown = {a: [r for r in sorted(rs, key=lambda r: -r[0]) if examples_of(r[3])][:REACTIONS] for a, rs in by_effect.items()}
for a in sorted((a for a in shown if shown[a]), key=lambda a: -shown[a][0][0])[:GROUPS]:
    lines += [f'## A does: {a}', '']
    for lift, n, g, key in shown[a]:
        lines.append(f'**B {key[1]}** | lift {lift:.1f} | {g} games, {n} lines')
        for u, v, gm in examples_of(key): lines.append(f'- {name[u][0]} ({gm}): "{text(u)}"\n  -> {name[v][0]}: "{text(v)}"')
        lines.append('')
text_out = '\n'.join(lines) + '\n'
if out: open(out, 'w', encoding='utf-8').write(text_out)
else: print(text_out)
