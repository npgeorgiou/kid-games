# Commit check for unit families: a changed games/<game>/units/<family>-soup.md needs, in the same commit, games/<game>/units/<family>.family.md with
#   Feeling: <what the family should feel like>
#   Owner yes: <his words>
#   Loop: <Unit> is hard to kill because <Other unit>      (one line per unit of the family: each unit is named once as the first and once as the second)
#   Lab: trio harm <n>, synergy <n>                          (printed by games/<game>/tools/lab; the synergy must be above 0: the units reinforce each other)
# and the soup file passes tools/check_soup.py.
import os, re, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def units_of(text): return re.findall(r'^- ([^:]+): ', text.split('Ten units', 1)[-1], re.M)
def problems(files, read):
    out = []
    for f in files:
        m = re.match(r'(games/[^/]+/units)/([a-z]+)-soup\.md$', f)
        if not m: continue
        rec = '%s/%s.family.md' % (m.group(1), m.group(2)); soup = read(f); r = read(rec) if rec in files else None
        if r is None: out.append('%s: the family record %s must be in the same commit' % (f, rec)); continue
        for lab in ('Feeling', 'Owner yes'):
            if not re.search(r'^%s: \S+(\s+\S+)+' % lab, r, re.M): out.append('%s: no "%s:" line' % (rec, lab))
        names = units_of(soup); loop = re.findall(r'^Loop: (.+?) is hard to kill because (.+?)\s*$', r, re.M)
        if len(loop) != len(names) or sorted(a for a, b in loop) != sorted(names) or sorted(b for a, b in loop) != sorted(names):
            out.append('%s: the Loop lines must give every unit of the soup (%s) once as "X is hard to kill because Y" and once as Y' % (rec, ', '.join(names)))
        lab = re.search(r'^Lab: trio harm (-?[\d.]+), synergy (-?[\d.]+)\s*$', r, re.M)
        if not lab or float(lab.group(2)) <= 0: out.append('%s: no "Lab: trio harm N, synergy N" line with synergy above 0' % rec)
    return out
if __name__ == '__main__':
    staged = subprocess.run(['git', 'diff', '--cached', '--name-only'], capture_output=True, text=True, cwd=ROOT).stdout.split()
    p = problems(staged, lambda f: subprocess.run(['git', 'show', ':' + f], capture_output=True, text=True, cwd=ROOT).stdout)
    if p: sys.exit('commit refused:\n' + '\n'.join(p))
