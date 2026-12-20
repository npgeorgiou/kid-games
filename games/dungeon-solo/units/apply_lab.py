"""Applies the lab verdicts to the soup files and the network data: failing ideas go, passing candidates (candidates.json) come in until a family has 10.
Usage: python3 apply_lab.py verdicts.json candidates.json   (run in games/dungeon-solo/units; then python3 network.py)"""
import ast, glob, json, re, sys
V = json.load(open(sys.argv[1])); C = json.load(open(sys.argv[2]))
idof = lambda n: re.sub(r'[ -]', '_', n.lower())
src = open('network.py', encoding='utf-8').read()
i = src.index('\nD = {') + 1; j = src.index('\n}\n', i) + 3
D = ast.literal_eval(src[i + 4:j])
K = None
ov = open('overlap.py', encoding='utf-8').read()
ki = ov.index('\nK = {') + 1; kj = ov.index('\n}\n', ki) + 3
K = ast.literal_eval(ov[ki + 4:kj])
removed = set(); added = []
for f in sorted(glob.glob('*-soup.md')):
    fam = f[:-8]; txt = open(f, encoding='utf-8').read(); head, tail = txt.split('Ten units', 1)
    lines = tail.split('\n'); out = []; kept = 0; first = None
    for n, line in enumerate(lines):
        m = re.match(r'- ([^:]+): ', line)
        if not m: out.append(line); continue
        if first is None: first = len(out)
        if V.get(idof(m[1]), {}).get('verdict', 'pass') == 'pass': out.append(line); kept += 1
        else: removed.add((fam, m[1]))
    new = sorted([c for c in C if c['fam'] == fam and V.get(c['id'], {}).get('verdict') == 'pass'], key=lambda c: -V[c['id']]['mean'])[:10 - kept]
    last = max(k for k, l in enumerate(out) if re.match(r'- [^:]+: ', l)) if kept else first
    for c in new: out.insert(last + 1, '- %s: %s' % (c['name'], c['text'])); last += 1; added.append((fam, c))
    open(f, 'w', encoding='utf-8').write(head + 'Ten units' + '\n'.join(out))
for fam, n in removed: D[fam].pop(n, None); K[fam] = '; '.join(x for x in K[fam].split('; ') if not x.startswith(n + ' ') or x.rsplit(' ', 1)[0] != n)
for fam, c in added: D[fam][c['name']] = (' '.join(c['emits']), ' '.join(c['reads']), ''); K[fam] += '; %s %s' % (c['name'], c['tag'])
def dump(name, d, fmt):
    return name + ' = {\n' + ''.join(fmt(f, d[f]) for f in d) + '}\n'
fmtD = lambda f, u: "'%s': {\n %s},\n" % (f, ',\n '.join(', '.join('%r: %r' % (n, tuple(v)) for n, v in list(u.items())[k:k + 4]) for k in range(0, len(u), 4)))
open('network.py', 'w', encoding='utf-8').write(src[:i] + dump('D', D, fmtD) + src[j:])
open('overlap.py', 'w', encoding='utf-8').write(ov[:ki] + dump('K', K, lambda f, s: '%r: %r,\n' % (f, s)) + ov[kj:])
# written combos that name a removed unit go
cb = open('combos.py', encoding='utf-8').read(); names = {n for _, n in removed}
cb = '\n'.join(l for l in cb.split('\n') if not (' > ' in l and any(re.match(r'(.+?) > (.+?):', l) and (m in (re.match(r'(.+?) > (.+?):', l).group(1), re.match(r'(.+?) > (.+?):', l).group(2))) for m in names)))
open('combos.py', 'w', encoding='utf-8').write(cb)
print('removed', len(removed), 'added', len(added))
for fam in sorted({f for f, _ in added} | {f for f, _ in removed}): print(fam, 'removed', sorted(n for f, n in removed if f == fam), 'added', [c['name'] for f, c in added if f == fam])
