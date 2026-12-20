# The soup of a family (step 2 of docs/design-rules.md): its shape, and its groups, for tools/check_soup.py and unit_records.py. tools/soup/soup.py makes the file.
import re
MIN_CONCEPTS, MIN_GROUPS, MIN_GAMES, MIN_LINES = 6, 5, 2, 20


def groups(text):  # {effect: {reaction: {'lift': x, 'games': n, 'lines': n, 'examples': [(card A, text A, card B, text B)]}}}
    out = {}
    for effect, body in re.findall(r'^## A does: (.+?)\s*$(.*?)(?=^## |\Z)', text, re.M | re.S):
        out[effect] = {}
        for reaction, lift, games, lines, rest in re.findall(r'^\*\*B (.+?)\*\* \| lift ([\d.]+) \| (\d+) games, (\d+) lines\s*$(.*?)(?=^\*\*B |\Z)', body, re.M | re.S):
            ex = re.findall(r'^- (.+?) \(\w+\): "(.*)"\n  -> (.+?): "(.*)"$', rest, re.M)
            out[effect][reaction] = {'lift': float(lift), 'games': int(games), 'lines': int(lines), 'examples': ex}
    return out


def problems(text):
    bad = []
    m = re.search(r'^Concepts: (.+)$', text, re.M)
    if not m or len(m.group(1).split(',')) < MIN_CONCEPTS: bad.append('no "Concepts:" line with at least %d concepts' % MIN_CONCEPTS)
    if not re.search(r'^Cards: [1-9]\d* cards', text, re.M): bad.append('no "Cards:" line with the number of cards that carry the concepts')
    if not re.search(r'^Three Bases: \S+', text, re.M): bad.append('no "Three Bases:" line with the commit of the library')
    g = groups(text)
    if len(g) < MIN_GROUPS: bad.append('%d groups ("## A does: ..."); at least %d' % (len(g), MIN_GROUPS))
    for e, rs in g.items():
        if not rs: bad.append('group "%s" has no reaction' % e)
        for r, v in rs.items():
            if v['games'] < MIN_GAMES or v['lines'] < MIN_LINES: bad.append('"%s" -> "%s": %d games, %d lines; at least %d and %d' % (e, r, v['games'], v['lines'], MIN_GAMES, MIN_LINES))
            if not any(a and b for _, a, _, b in v['examples']): bad.append('"%s" -> "%s": no example pair with the text of both cards' % (e, r))
    return bad
