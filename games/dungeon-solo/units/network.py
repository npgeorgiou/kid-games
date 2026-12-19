"""Builds ../units-network.html: one dot per monster idea in the *-soup.md files, one arrow per interaction.
Usage: python3 network.py   (run in games/dungeon-solo/units)
Each unit has `emits` (what its ability does or causes) and `reads` (what its ability waits for); an arrow A -> B means A emits
something B reads. `blocks` means A stops something B emits. Event names are listed in EVENTS."""
import glob, json, os, re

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
 'Lector': ('', 'active', ''), 'Scribe': ('', 'aura trigger ability', ''), 'Apprentice': ('', 'aura trigger', ''),
 'Bellringer': ('', 'trigger', ''), 'Warden': ('', 'active', ''), 'Patient': ('str', 'time wound', ''),
 'Archivist': ('str', 'death ability', ''), 'Censor': ('', '', ''), 'Collector': ('str', 'count', ''), 'Gloss': ('str', 'str aura', '')},
'menders': {
 'Sister': ('heal aura', 'time', ''), 'Unyielding': ('', 'hit', ''), 'Drinker': ('heal', 'hithero', ''), 'Brightheart': ('str', 'heal', ''),
 'Salt': ('herodmg', 'heal', ''), 'Tidewatcher': ('heal', 'step', ''), 'Warder': ('death', 'hit', ''), 'Pilgrim': ('heal', 'gold', ''),
 'Midwife': ('heal trigger', 'death', ''), 'Anchorite': ('', 'herohearts', '')},
'legion': {
 'Drummer': ('str aura', 'touch', ''), 'Spearman': ('str', 'count', ''), 'Rank captain': ('str', 'count', ''), 'Captain': ('str', 'touch', ''),
 'Levy': ('str', 'touch', ''), 'Heymaey': ('str', 'wound', ''), 'Grudge': ('str', 'kill', ''), 'Skirmisher': ('hithero', 'hit', ''),
 'Pikeman': ('herodmg', 'time near', ''), 'Press-gang': ('str', 'touch', '')},
'bastion': {
 'Thorn': ('herodmg', 'hit', ''), 'Shield pusher': ('', 'wound', ''), 'Crumble': ('death', 'hit', ''), 'Guard': ('armor aura', 'time', ''),
 'Anchor': ('', '', 'swap'), 'Bulwark': ('', 'tools', ''), 'Aegis': ('str', 'armor', ''), 'Dummy': ('', '', ''),
 'Gatekeeper': ('', 'step', ''), 'Siege wall': ('', 'heroarmor', '')},
'ascendants': {
 'Pupil': ('str', 'hit', ''), 'Elder': ('str', 'where', ''), 'Veil': ('', 'tools', ''), 'Disciple': ('str', 'str', ''), 'Vulture': ('str', 'swap', ''),
 'Wanderer': ('str', 'step', ''), 'Siege': ('str', 'hit', ''), 'Tempered': ('', 'wound', ''), 'Blooded': ('str', 'herodmg', ''), 'Granary': ('gold', 'where', '')},
'collision': {
 'Rammer': ('str', 'where', ''), 'Pinner': ('', 'where', ''), 'Crusher': ('herofists', 'where', ''), 'Wrecker': ('wound', 'death', ''),
 'Polarity': ('str', 'near', ''), 'Substitution': ('swap', 'hit', ''), 'Exchange': ('str swap', 'near', ''), 'Ambusher': ('herodmg', 'where time', ''),
 'Prankster': ('swap', 'near', ''), 'Shove': ('swap', 'kill', '')},
'thieves': {
 'Pickpocket': ('', '', ''), 'Cutpurse': ('gold', 'hithero', ''), 'Mimic': ('str', 'herofists', ''), 'Tollkeeper': ('gold', 'near', ''),
 'Fence': ('gold', '', ''), 'Hoarder': ('', 'gold', ''), 'Customs': ('gold', 'active', ''), 'Sneak': ('', 'hithero', ''),
 'Looter': ('gold', 'death', ''), 'Embezzler': ('gold', 'kill', '')},
'rotborn': {
 'Primordium': ('str hearts', 'death', ''), 'Furnace': ('death str', 'time wound', ''), 'Avenger': ('hithero', 'death', ''), 'Rabid': ('str', 'wound', ''),
 'Frenzy': ('str', 'wound', ''), 'Swell': ('str', 'death', ''), 'Finisher': ('', 'herohearts', ''), 'Rallier': ('str', 'death', ''),
 'Fuse': ('death', 'time', ''), 'Bonecrier': ('herodmg', 'death', '')},
'reedstalkers': {
 'Stinger': ('herofists', '', ''), 'Rust': ('heroarmor', '', ''), 'Poisoner': ('herodmg', 'hithero', ''), 'Spore': ('herodmg', 'death', ''),
 'Wilt': ('', 'tools', ''), 'Stunner': ('', 'hithero', ''), 'Wasting': ('', 'time', ''), 'Tangle': ('time', 'step', ''), 'Twin': ('hithero', '', ''), 'Brittle': ('', 'hit', '')},
'frostborn': {
 'Thaw': ('heal', 'time', ''), 'Numb': ('', '', 'heal'), 'Sleeper': ('str', 'near', ''), 'Slow giant': ('', 'time', ''), 'Shatter': ('herodmg', 'death', ''),
 'Cracking': ('', 'wound', ''), 'Aloof': ('', 'death', ''), 'Hearth': ('hearts aura', '', ''), 'Rising': ('str', 'time', ''), 'Rimefall': ('wound', 'hit', '')},
'growers': {
 'Rooted': ('', 'touch', ''), 'Snare': ('', '', 'swap'), 'Ensnare': ('', 'near', ''), 'Fixed': ('', '', 'str hearts'), 'Kudzu': ('str', 'heroarmor', ''),
 'Moss': ('hearts', 'near', ''), 'Blossom': ('str', 'active', ''), 'Provoke': ('', '', ''), 'Sapling': ('str hearts', 'time', ''), 'Caretaker': ('hearts', '', '')},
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
        units.append({'id': fam + ':' + name, 'fam': fam, 'name': name, 'text': rest, 'emits': e.split(), 'reads': r.split(), 'blocks': b.split()})
assert len(units) == 110 and all(len([u for u in units if u['fam'] == f]) == 10 for f in D)
edges = []
for a in units:
    for b in units:
        if a is b: continue
        for e in a['emits']:
            if e in b['reads']: edges.append({'s': a['id'], 't': b['id'], 'k': e})
        for e in a['blocks']:
            if e in b['emits']: edges.append({'s': a['id'], 't': b['id'], 'k': 'blocks:' + e})
data = json.dumps({'units': units, 'edges': edges, 'events': EVENTS}, ensure_ascii=False)
page = open('network_page.html.in', encoding='utf-8').read().replace('/*DATA*/', data)
open('../units-network.html', 'w', encoding='utf-8').write(page)
print(len(units), 'units', len(edges), 'arrows')
