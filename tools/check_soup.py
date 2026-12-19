#!/usr/bin/env python3
# Run before showing the owner any unit, family or hero design: python3 tools/check_soup.py games/<game>/units/<family>-soup.md
# Checks step 2 of docs/design-rules.md: the lines Concepts:, Links:, Keywords:, a table of at least 12 read cards from at least 5 library games, every card in the card database, at most 1 row in 4 "unknown".
import os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '.githooks'))
import unit_records as u
text = open(sys.argv[1], encoding='utf-8').read()
bad = []
for lab in ('Concepts', 'Links', 'Keywords'):
    m = re.search(r'^%s:\s*(\S.*)$' % lab, text, re.M)
    if not m or len(m.group(1)) < 20: bad.append('no "%s:" line with results' % lab)
rows = u.table(text)
if len(rows) < u.MIN_ROWS: bad.append('%d rows; at least %d' % (len(rows), u.MIN_ROWS))
if len({r.get('game') for r in rows}) < u.MIN_GAMES: bad.append('rows come from fewer than %d games' % u.MIN_GAMES)
cards = {(l.split('\t')[0], l.split('\t')[1].lower()) for l in open(u.INDEX, encoding='utf-8') if '\t' in l}
for n, r in enumerate(rows, 1):
    if (r.get('game', ''), r.get('card', '').lower()) not in cards: bad.append('row %d: card "%s" (%s) is not in the card database' % (n, r.get('card'), r.get('game')))
unk = sum(1 for r in rows if not r.get('what it does') or r['what it does'].lower().startswith('unknown'))
if unk * 4 > len(rows): bad.append('%d of %d rows say unknown or are empty' % (unk, len(rows)))
print('\n'.join(bad) if bad else 'soup ok')
sys.exit(1 if bad else 0)
