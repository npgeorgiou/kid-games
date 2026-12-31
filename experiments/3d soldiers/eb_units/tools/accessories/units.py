"""What the mod's files say about each foot unit: its cultures, its factions, and the soldier type (animation set) of its first and second weapon.
Run alone, it writes to ../../unit_maker/unit_factions.json the factions each unit belongs to: those that own it and share one of its cultures
(the mod lets every faction own most units, to hire them where it holds land).

1. Culture: the group in the unit's name in export_descr_unit.txt; OTHER lists the units whose group is only the mod's filing, after the mod's own descriptions.
   The game's cultures are CULTURES: the steppe, Arabian and Indian peoples of the mod stay named here, so pieces are chosen as from the whole mod,
   and 5_build leaves them out (a unit with none of the game's cultures is not in the game).
2. Type: the unit's skeletons in descr_model_battle.txt (first and second weapon) say how it fights; for one-handed swings the weapon class tells swords from axes and clubs.
3. Factions: the game's factions among the unit's owners (`ownership`), an officer's those of the units he leads; rebels and mercenaries are none.
"""
import collections, functools, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paint import E, OFFICER, strip
CULTURES = ['hellenic', 'celtic', 'thracian', 'eastern', 'germanic', 'iberian', 'carthaginian', 'italic', 'african',
            'galatian', 'illyrian', 'anatolian', 'caucasian']                                # the last four: peoples of Europa Barbarorum 2 only
GROUP = dict(greek='hellenic', hellenistic='hellenic', hellenic='hellenic', celtic='celtic', belgae='celtic', galatian='celtic', goidilic='celtic', dacian='thracian', illyrian='thracian', eastern='eastern', germanic='germanic',
             iberian='iberian', carthaginian='carthaginian', roman='italic', samnite='italic', italic='italic', steppe='steppe', arabian='arabian', african='african', indian='indian')
OTHER = {
    'eastern': 'Uazali|Mercenary Uazali|Iudaioi Taxeis|Hallatamti|Mardian|Caucasian Archers|Aspet|Zradha Pahlavans|Pahlava Shivatir|Grivpanvar|Sphanvade|Hye Sparapet|Sahigan Pahr|Persian|Pontos Late',
    'indian': 'Indian|Parasu Pattya|Taxilan|Kambojas|Bactrian Kambojas|Armored Indian', 'hellenic': 'Agema Hellenikon|Parthohellenikoi|Red Sea Hoplites', 'steppe': 'Scythian Axemen|Saka Spearmen|Daha|Yuezhi',
    'thracian': 'Agrianikoi|Illyrian|Illyrioi|Thrakioi|Thraikioi|Phyletichoi', 'italic': 'Aichmetai Leukanoi', 'germanic': 'Lugoae|Lugian', 'arabian': 'Ethiopian Spearmen', 'african': 'Ethiopian Archers|Machimoi$|Numidian',
    'hellenic eastern': 'Pantodapoi', 'thracian celtic': 'Galathraikes|Regional Galathraikes', 'carthaginian iberian': 'Dorkei Hatkafa', 'italic carthaginian': 'Nuraghi',
    'celtic hellenic': 'Keltohellenikoi|Mistophoroi Kelto', 'germanic thracian': 'Druhtiz Bastarnisku', 'african carthaginian': 'Maures', 'carthaginian iberian ': 'Carthaginian and Lusitanian', 'thracian eastern steppe': 'Draco Bearer'}
FACTION = {'Makedonia': 'hellenic', 'Epeiros': 'hellenic', 'Koinon Hellenon': 'hellenic', 'Arche Seleukeia': 'hellenic', 'Ptolemaioi': 'hellenic', 'Baktria': 'hellenic', 'Arverni': 'celtic', 'Aedui': 'celtic', 'Pritanoi': 'celtic',
           'Getai': 'thracian', 'Pontos': 'eastern', 'Hayasdan': 'eastern', 'Pahlava': 'eastern', 'Swêboz': 'germanic', 'Lusotannan': 'iberian', 'Carthage': 'carthaginian', 'Rome': 'italic',
           'Pergamon': 'hellenic', 'Bosporos': 'hellenic', 'Boii': 'celtic', 'Belgai': 'celtic', 'Lugia': 'germanic', 'Arevaci': 'iberian', 'Numidia': 'african'}      # these seven: Europa Barbarorum 2 only
OFFICERS = dict(roman='italic', hellenic='hellenic', greek='hellenic', celtic='celtic', germanic='germanic', sweboz='germanic', getai='thracian', eastern='eastern', pontos='eastern', hayasdan='eastern', lusitanian='iberian', saba='arabian', steppe='steppe',
                saka='steppe', sarmatian='steppe', parthian='eastern', carthage='carthaginian', rebel='hellenic')
# the mod's faction names in export_descr_unit.txt -> the factions as the game and the unit maker name them
OWNER = dict(macedon='Makedonia', thrace='Epeiros', greek_cities='Koinon Hellenon', romans_julii='Arche Seleukeia', numidia='Ptolemaioi', romans_brutii='Baktria',
             scythia='Arverni', gauls='Aedui', britons='Pritanoi', germans='Swêboz', dacia='Getai', spain='Lusotannan', egypt='Carthage', seleucid='Rome',
             carthage='Pontos', romans_scipii='Hayasdan', parthia='Pahlava')
clean = lambda n: re.sub(r'\s+', ' ', re.sub(r'[^\x20-\x7e\xa0-\xff]', '', n)).strip()
def soldier_type(skeleton, weapon):
    s = re.sub('_(fast|semi|slow|big|verybig)', '', skeleton)
    if 'archer' in s: return 'archer'
    if 'javelin' in s or 'pilum' in s: return 'javelinman'
    if '2h' in s or '2handed' in s: return 'two_hander'
    if 'spearman_p' in s: return 'pikeman'
    if 'spearman' in s: return 'spearman'
    if 'slinger' in s: return None
    return 'axeman' if weapon in ('axe', 'mace') else 'swordsman'
@functools.lru_cache(None)
def units():
    """unit name -> dict(cultures, types=(first weapon, second weapon or None))"""
    skel = {}
    for b in re.split(r'(?m)^type\s+', '\n'.join(map(strip, open(E + 'descr_model_battle.txt', encoding='latin-1').read().split('\n'))))[1:]:
        m = re.search(r'(?m)^skeleton\s+(.*)', b)
        if m: skel[b.split('\n')[0].strip().lower()] = [x.strip() for x in m[1].split(',')]
    out = {}
    for b in re.split(r'(?m)^type\s+', open(E + 'export_descr_unit.txt', encoding='latin-1').read())[1:]:
        if not re.search(r'(?m)^category\s+(infantry|cavalry)', b): continue
        d = re.search(r'(?m)^dictionary\s+(\S+)\s*(?:;\s*(.*))?$', b); n = clean(d[2] or '') or d[1].replace('_', ' ').title(); g = GROUP.get(b.split()[0])
        c = next((k.split() for k, p in OTHER.items() if re.match(f'(?:{p})', n)), [g] if g else []); sk = skel.get(re.search(r'(?m)^soldier\s+([^,]+)', b)[1].strip().lower(), [])
        w = [strip(re.search(rf'(?m)^{k}\s+(.*)', b)[1]).split(',')[8].strip() for k in ('stat_pri', 'stat_sec')]
        t = [soldier_type(s, w[i]) for i, s in enumerate(sk[:2])] if 'infantry' in b[:900] else []
        f = [OWNER[x.strip()] for x in strip(re.search(r'(?m)^ownership\s+(.*)', b)[1]).split(',') if x.strip() in OWNER]
        o = out.setdefault(n, dict(cultures=[], types=[], factions=[])); o['cultures'] += [x for x in c if x not in o['cultures']]; o['types'] = o['types'] or (t + [None, None])[:2]
        o['factions'] += [x for x in f if x not in o['factions']]
        for m in re.findall(r'(?m)^officer\s+(\S+)', b):                          # an officer serves the factions of the units he leads
            if m in OFFICER: k = out.setdefault(OFFICER[m], dict(cultures=[], types=[], factions=[])); k['factions'] += [x for x in f if x not in k['factions']]
    for o in out.values(): o['types'] = o['types'] or [None, None]           # an officer has no unit line of his own
    return out
def cultures(names):
    """The cultures of a list of units, most frequent first."""
    c = collections.Counter()
    for n in names:
        u = units().get(n)
        if u and u['cultures']: c.update(u['cultures'])                          # an officer has only factions: his cultures come from his name
        else: c.update(next((k.split() for k, p in OTHER.items() if re.match(f'(?:{p})', n)), [v for k, v in OFFICERS.items() if k in n.lower()][:1]))
    return [k for k, _ in c.most_common()]


if __name__ == '__main__':
    import json
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'unit_maker', 'unit_factions.json')
    json.dump({n: [f for f in u['factions'] if FACTION[f] in u['cultures']] for n, u in sorted(units().items()) if not cultures([n]) or set(cultures([n])) & set(CULTURES)}, open(path, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
