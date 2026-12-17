# Test rules shared by the commit check (commit-msg) and the push check (pre-push).
# 1. A game on the strict rules (listed in strict-games.txt) whose code (its page, src/ or lib/) changes must add or change a flow (a def f_... in tools/flows.py) in the same commit.
# 2. Flows never make moves through the game's insides: no flow may contain a pattern listed in the game's tools/backdoors.txt.
# 3. A strict game's whole flow set passes within its time limit, browser start included: the seconds in its tools/time-limit.txt, else 20.
# 4. Unit records: see unit_records.py.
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
