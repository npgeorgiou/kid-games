# Commit check for unit families: a changed games/<game>/tools/lab/families/<family>.js (the family's units) needs, in the same commit, games/<game>/units/<family>.family.md with
#   Feeling: <what the family should feel like>
#   Owner yes: <his words>
#   Lab: trio harm <n>, synergy <n>                          (printed by games/<game>/tools/lab; the synergy must be above 0: the units reinforce each other)
# A changed games/<game>/units/<family>-soup.md must pass soup_format.py (it is made by tools/soup/soup.py, never by hand).
import os, re, subprocess, sys
import soup_format
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def problems(files, read):
    out = []
    for f in files:
        if re.match(r'games/[^/]+/units/[a-z]+-soup\.md$', f): out += ['%s: %s' % (f, p) for p in soup_format.problems(read(f))]
        m = re.match(r'(games/[^/]+)/tools/lab/families/([a-z]+)\.js$', f)
        if not m: continue
        rec = '%s/units/%s.family.md' % (m.group(1), m.group(2)); r = read(rec) if rec in files else None
        if r is None: out.append('%s: the family record %s must be in the same commit' % (f, rec)); continue
        for lab in ('Feeling', 'Owner yes'):
            if not re.search(r'^%s: \S+(\s+\S+)+' % lab, r, re.M): out.append('%s: no "%s:" line' % (rec, lab))
        lab = re.search(r'^Lab: trio harm (-?[\d.]+), synergy (-?[\d.]+)\s*$', r, re.M)
        if not lab or float(lab.group(2)) <= 0: out.append('%s: no "Lab: trio harm N, synergy N" line with synergy above 0' % rec)
    return out
if __name__ == '__main__':
    staged = subprocess.run(['git', 'diff', '--cached', '--name-only'], capture_output=True, text=True, cwd=ROOT).stdout.split()
    p = problems(staged, lambda f: subprocess.run(['git', 'show', ':' + f], capture_output=True, text=True, cwd=ROOT).stdout)
    if p: sys.exit('commit refused:\n' + '\n'.join(p))
