"""Builds ../units-network.html: one dot per monster idea in the *-soup.md files, one arrow per interaction.
Usage: python3 network.py   (run in games/dungeon-solo/units)
Each unit has `emits` (what its ability does or causes) and `reads` (what its ability waits for); an arrow A -> B means A emits
something B reads. `blocks` means A stops something B emits. Event names are listed in EVENTS."""
import glob, json, os, re
from combos import COMBOS

EVENTS = {
 'death': 'a monster dies', 'kill': 'the hero kills a monster', 'hit': 'the hero hits a monster', 'wound': 'a monster loses hearts',
 'hithero': 'a monster hits the hero', 'herodmg': 'the hero takes damage', 'heal': 'a monster is healed', 'str': 'strength goes up',
 'hearts': 'hearts go up', 'swap': 'tiles swap', 'step': 'the hero steps', 'near': 'the hero steps next to it', 'active': 'the hero uses its active',
 'gold': 'the hero gains or loses gold', 'time': 'time passes', 'aura': 'a lasting effect on touching monsters', 'armor': 'a monster gets armor',
 'trigger': 'a trigger that can fire again', 'tools': 'fireballs and knives', 'heroarmor': 'the hero\'s armor', 'herofists': 'the hero\'s fists',
 'herohearts': 'the hero\'s hearts', 'where': 'where the hero or the monster stands', 'touch': 'monsters touching it', 'count': 'how many monsters are on the grid',
 'ability': 'another monster\'s ability',
}
# family file -> {unit: (emits, reads, blocks)}
D = {
'arcanists': {
 'Lector': ('', 'active', ''), 'Backlash': ('herodmg', 'tools', ''), 'Censor': ('', '', ''), 'Redactor': ('herofists', '', ''),
 'Stage whisper': ('herodmg', 'near', ''), 'Annotator': ('heroarmor', 'time', ''), 'Reciter': ('herodmg', 'hithero', ''), 'Ghost': ('', '', ''),
 'Gagger': ('', 'hit', ''), 'Chorus': ('str', 'time', '')},
'menders': {
 'Sister': ('heal aura', 'time', ''), 'Unyielding': ('', 'hit', ''), 'Tidewatcher': ('heal', 'step', ''), 'Warder': ('death', 'hit', ''),
 'Burrower': ('heal', 'hit', ''), 'Suntide': ('heal', 'time', ''), 'Bitter herb': ('herodmg', 'heal', ''), 'Salt sister': ('', 'hithero', ''),
 'Stitch': ('heal', 'near', '')},
'legion': {
 'Gang-up': ('herodmg', 'step', ''), 'Opportunist': ('hithero', 'step', ''), 'Sentry': ('hithero', 'step', ''), 'Skirmisher': ('hithero', 'hit', ''),
 'Rank': ('hithero', 'where', ''), 'Pursuit': ('hithero', 'step', ''), 'Horn': ('str aura', '', ''), 'Lone wolf': ('str', '', ''),
 'Remembrance': ('str', 'death', '')},
'bastion': {
 'Thorn': ('herodmg', 'hit', ''), 'Spikes': ('herodmg', 'hit', ''), 'Guard': ('armor aura', 'time', ''), 'Hammer': ('', '', ''),
 'Tower shield': ('str', '', ''), 'Barrier': ('', '', ''), 'Shell': ('', 'time', ''), 'Breaker': ('heroarmor', 'hithero', ''),
 'Iron maiden': ('str', '', ''), 'Spiked collar': ('heroarmor', 'hit', '')},
'ascendants': {
 'Penance': ('herodmg', 'kill', ''), 'Veil': ('', 'tools', ''), 'Ripen': ('', 'time', ''), 'Mantle': ('', '', ''),
 'Cloister': ('', 'where', ''), 'Giago': ('str', 'hit', ''), 'Redsteel': ('str', 'hithero', ''), 'Siege': ('str', 'hithero', ''),
 'Lightchaser': ('str', 'heal', '')},
'collision': {
 'Anvil': ('herodmg', 'near', ''), 'Cornerstone': ('herodmg', 'where hit', ''), 'Ambusher': ('herodmg', 'where time', ''), 'Wedge': ('herofists', '', ''),
 'Slingshot': ('herodmg', 'step', ''), 'Pit': ('herodmg', 'step', ''), 'Boulder': ('str', 'time', ''), 'Corner boss': ('str', '', ''),
 'Edge rider': ('heroarmor', 'hithero', '')},
'thieves': {
 'Pickpocket': ('', '', ''), 'Mimic': ('str', 'herofists', ''), 'Tollkeeper': ('gold', 'near', ''), 'Sneak': ('', 'hithero', ''),
 'Impostor': ('str', '', ''), 'Loaded dice': ('', 'hithero', ''), 'Bandit': ('herofists', 'hithero', ''), 'Informant': ('str', 'near', ''),
 'Shoplifter': ('herofists', 'near', '')},
'rotborn': {
 'Primordium': ('str hearts', 'death', ''), 'Furnace': ('death str', 'time wound', ''), 'Avenger': ('hithero', 'death', ''), 'Scab': ('hithero', 'wound', ''),
 'Frenzy': ('str', 'wound', ''), 'Wake': ('heroarmor', 'death', ''), 'Bonecrier': ('herodmg', 'death', ''), 'Ursus': ('str', 'hit', ''),
 'Scavenger': ('str', '', '')},
'reedstalkers': {
 'Stinger': ('herofists', '', ''), 'Rust': ('heroarmor', '', ''), 'Poisoner': ('herodmg', 'hithero', ''), 'Envy': ('str', '', ''),
 'Frail': ('', '', ''), 'Twin': ('hithero', '', ''), 'Burr': ('heroarmor', 'near', ''), 'Fangs': ('herodmg', 'near', '')},
'frostborn': {
 'Thaw': ('heal', 'time', ''), 'Hoarfrost': ('str', 'active', ''), 'Hunger': ('herodmg', 'time', ''), 'Whiteout': ('str', 'time', ''),
 'Ice crown': ('str', '', '')},
'growers': {
 'Rooted': ('', 'touch', ''), 'Zealot': ('str', 'near', ''), 'Kudzu': ('str', 'heroarmor', ''), 'Hive': ('', 'count', ''),
 'Thicket': ('', '', 'tools'), 'Bramble': ('herodmg', 'time', ''), 'Hothouse': ('str', '', ''), 'Seedling': ('hearts', 'time', ''),
 'Pavise': ('str aura', '', '')},
}
# kinds of effect, shown on the arrow: amplifiers read what other units emit
AMPLIFY = {'Apprentice': 'aura', 'Bellringer': 'trigger', 'Scribe': 'aura', 'Gloss': 'aura'}

units = []
for f in sorted(glob.glob('*-soup.md')):
    fam = f[:-8]; txt = open(f, encoding='utf-8').read().split('Ten units', 1)[1]
    for line in txt.splitlines():
        m = re.match(r'- ([^:]+): (.*)', line)
        if not m: continue
        name, rest = m.group(1), m.group(2)
        assert name in D[fam], (fam, name)
        e, r, b = D[fam][name]
        units.append({'id': fam + ':' + name, 'fam': fam, 'name': name, 'text': rest, 'ability': rest.split('. ')[0] + '.', 'emits': e.split(), 'reads': r.split(), 'blocks': b.split()})
assert all(3 <= len([u for u in units if u['fam'] == f]) <= 10 for f in D)
edges = []
for a in units:
    for b in units:
        if a is b: continue
        for e in a['emits']:
            if e in b['reads']: edges.append({'s': a['id'], 't': b['id'], 'k': e})
        for e in a['blocks']:
            if e in b['emits']: edges.append({'s': a['id'], 't': b['id'], 'k': 'blocks:' + e})
byname = {(u['fam'], u['name']): u['id'] for u in units}
for fam, block in COMBOS.items():
    for line in block.strip().splitlines():
        m = re.match(r'(.+?) > (.+?): (.+)', line)
        edges.append({'s': byname[(fam, m.group(1))], 't': byname[(fam, m.group(2))], 'k': 'combo', 't2': m.group(3)})
for u in units: u.pop('text')
def key(i):
    f, n = i.split(':', 1); return f + ':' + re.sub(r'[ -]', '_', n.lower())
lab = {'units': {}, 'triads': [], 'heroes': []}
if os.path.exists('lab-results.json'):
    L = json.load(open('lab-results.json')); back = {key(u['id']): u['id'] for u in units}
    lab = {'heroes': L['heroes'], 'bar': L['bar'], 'units': {back[k]: v for k, v in L['units'].items() if k in back},
           'triads': [dict(t, ids=[back[i] for i in t['ids']]) for t in L['triads'] if all(i in back for i in t['ids'])]}
data = json.dumps({'units': units, 'edges': edges, 'events': EVENTS, 'lab': lab}, ensure_ascii=False)
page = open('network_page.html.in', encoding='utf-8').read().replace('/*DATA*/', data)
open('../units-network.html', 'w', encoding='utf-8').write(page)
print(len(units), 'units', len(edges), 'arrows')
