# Test rules shared by the commit check (commit-msg) and the push check (pre-push).
# 1. A game on the strict rules (listed in strict-games.txt) whose code (its page, src/ or lib/) changes must add or change a flow (a def f_... in tools/flows.py) in the same commit.
# 2. Flows never make moves through the game's insides: no flow may contain a pattern listed in the game's tools/backdoors.txt.
# 3. A strict game's whole flow set passes within its time limit, browser start included: the seconds in its tools/time-limit.txt, else 20.
# 4. A game with a units/ folder: every unit in the page's KINDS list has a complete record units/<unit>.md, whose research names every query of RESEARCH_QUERIES (the design process in docs/design-rules.md, "Units, heroes and items"), unless it is named in units/legacy.txt (made before the process; remove a line when its record exists).
import os, re, subprocess, sys, time
LIMIT_S = 20  # when a game has no tools/time-limit.txt
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)


def strict_games():
    p = os.path.join(HERE, 'strict-games.txt')
    return {l.strip() for l in open(p, encoding='utf-8') if l.strip() and not l.startswith('#')} if os.path.exists(p) else set()


def flows_of(text):  # each flow's name and its source
    out, name = {}, None
    for line in (text or '').splitlines():
        m = re.match(r'def (f_\w+)\(', line)
        if m: name = m.group(1); out[name] = []
        elif line and not line[0].isspace(): name = None
        if name: out[name].append(line)
    return {k: '\n'.join(v) for k, v in out.items()}


def test_first(game, old_flows, new_flows):  # rule 1
    old, new = flows_of(old_flows), flows_of(new_flows)
    return [] if any(new.get(k) != old.get(k) for k in new) else ['%s: the game code changed but no flow was added or changed (test first)' % game]


def backdoors(game, flows_text):  # rule 2
    bd = os.path.join(ROOT, 'games', game, 'tools', 'backdoors.txt')
    if not os.path.exists(bd): return []
    pats = [l.strip() for l in open(bd, encoding='utf-8') if l.strip() and not l.startswith('#')]
    return ['%s: flow %s makes moves through the game\'s insides (%s); play through the screen' % (game, k[2:], p)
            for k, src in flows_of(flows_text).items() for p in pats if p in src]


def run_check(game, args, timeout=1800):
    """Runs one harness check of a game; (passed, seconds, result lines). Passes when it exits 0, prints a PASS or OK line and no FAIL line."""
    env = dict(os.environ, GIT_DIR=os.path.join(ROOT, '.git'))  # so the harness finds the repo from its own folder
    t0 = time.time()
    try:
        r = subprocess.run([sys.executable, os.path.join('tools', 'harness.py')] + args, cwd=os.path.join(ROOT, 'games', game), capture_output=True, text=True, timeout=timeout, env=env)
        lines, code = (r.stdout + r.stderr).splitlines(), r.returncode
    except subprocess.TimeoutExpired:
        lines, code = ['FAIL timed out after %d s' % timeout], 1
    result = [l for l in lines if re.search(r'\b(PASS|FAIL|OK)\b', l)]
    fails = [l for l in result if re.search(r'\bFAIL\b', l)]
    ok = code == 0 and not fails and any(re.search(r'\b(PASS|OK)\b', l) for l in result)
    return ok, time.time() - t0, (fails or result or lines[-30:]) if not ok else []


def time_limit(game):  # rule 3
    p = os.path.join(ROOT, 'games', game, 'tools', 'time-limit.txt')
    return float(open(p).read().split()[0]) if os.path.exists(p) else LIMIT_S


RECORD_SECTIONS = ['Feeling', 'Research', 'Situations', 'Candidates', 'Test games', 'Rule check', 'Owner yes']  # rule 4
RESEARCH_QUERIES = ['compare', 'together', 'feeds', 'fed', 'chains', 'both', 'cares', 'makes', 'keyword_lift']  # every query of the research step
LIBRARY_GAMES = ['duelyst', 'faeria', 'gwent', 'inscryption', 'into_the_breach', 'marvel_snap', 'monster_train', 'runeterra', 'stormbound', 'sts1']  # games of the Three Bases card database


def unit_records(game, root=ROOT):  # rule 4
    gd = os.path.join(root, 'games', game)
    ud = os.path.join(gd, 'units')
    page = os.path.join(gd, game + '.html')
    if not os.path.isdir(ud) or not os.path.exists(page): return []
    m = re.search(r'const KINDS = \{(.*?)\};', open(page, encoding='utf-8').read(), re.S)
    units = re.findall(r'(\w+): \{', m.group(1)) if m else []
    lp = os.path.join(ud, 'legacy.txt')
    legacy = {l.strip() for l in open(lp, encoding='utf-8') if l.strip() and not l.startswith('#')} if os.path.exists(lp) else set()
    problems = []
    for u in units:
        if u in legacy: continue
        p = os.path.join(ud, u + '.md')
        if not os.path.exists(p): problems.append('%s: unit %s has no record units/%s.md (design process)' % (game, u, u)); continue
        text = open(p, encoding='utf-8').read()
        body = {h: b.strip() for h, b in re.findall(r'^## (.+?)\s*$(.*?)(?=^## |\Z)', text, re.M | re.S)}
        for h in RECORD_SECTIONS:
            if not body.get(h): problems.append('%s: unit %s record has no "## %s" or it is empty' % (game, u, h))
        research = body.get('Research', '').lower()
        if body.get('Research'):
            if sum(g in research for g in LIBRARY_GAMES) < 3: problems.append('%s: unit %s research names fewer than 3 library games' % (game, u))
            for q in RESEARCH_QUERIES:
                if q not in research: problems.append('%s: unit %s research has no "%s" query' % (game, u, q))
        if body.get('Owner yes') and not re.search(r'^Owner yes: \S', text, re.M): problems.append('%s: unit %s record has no line "Owner yes: <his words>"' % (game, u))
    return problems
