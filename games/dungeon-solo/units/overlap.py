"""Overlap check: each unit has an effect (what it changes) and a trigger (when). Two units with the same effect and the same
trigger are the same ability in essence (family rule 12): that is a failure, in a family or across families. Units with the same
effect in one family are listed as similar. Usage: python3 overlap.py"""
import collections, glob, re, sys
K = {
'arcanists': 'Lector silence_active|always; Backlash hero_dmg|tool_used; Censor items_off|always; Redactor fists_down|touch_hero; Stage whisper hero_dmg|step_touch; Annotator armor_down|time_touch; Reciter hero_dmg|hit_hero; Ghost silence_passive|touch_hero; Gagger silence_passive|hero_hits_it; Chorus str_double|age',
'menders': 'Sister heal_touch|time; Unyielding survive_first|hit; Tidewatcher heal_full|hero_step; Warder sacrifice_for|neighbor_deadly; Burrower heal_full|hero_hits_it; Suntide heal_full|time; Bitter herb hero_dmg|hero_heals; Salt sister heal_off|hit_hero; Stitch heal_full|step_touch',
'legion': 'Gang-up hero_dmg|step_into_crowd; Opportunist hit|step_non_monster_adjacent; Pursuit hit|step_away; Sentry hit|hero_in_row; Rank dmg_from_line|hit; Skirmisher hit|hero_hits_neighbor; Horn str_up|touch_aura; Lone wolf str_up|alone; Remembrance str_up|any_death',
'bastion': 'Thorn hero_dmg|hero_hits_it; Spikes hero_dmg|neighbor_hit; Guard armor_give|time; Hammer armor_eat|hit_hero; Tower shield str_from_hero_armor|always; Barrier nullify|first_hit; Shell dmg_shield|first_hit; Breaker armor_down|hit_hero; Iron maiden str_up|hero_low; Spiked collar armor_down|hero_hits_it',
'ascendants': 'Penance hero_dmg|kill; Veil tool_immune|always; Cloister fist_dmg_down|row_col; Ripen str_up|time; Mantle dmg_cap|always; Giago str_up|hero_hits_it; Redsteel str_up|hero_hurt; Siege str_up|hit_hero; Lightchaser str_up|hero_gains',
'collision': 'Anvil hero_vuln|hero_near; Cornerstone hero_dmg|corner_hit; Ambusher hero_dmg|edge_touching_time; Wedge fists_down|hero_corner; Slingshot hero_dmg|leave_corner; Pit hero_dmg|step_corner; Boulder str_up|time_hero_edge; Corner boss str_up|hero_corner; Edge rider armor_down|hit_hero_edge',
'thieves': 'Pickpocket silence_passive|always; Mimic str_copy_fists|always; Tollkeeper step_cost_gold|adjacent_step; Sneak first_hit_bonus|first_hit; Impostor str_from_hero_hearts|always; Loaded dice armor_ignore|armor_over_hearts; Bandit fists_down|hit_hero_stays; Informant str_up|step_touch; Shoplifter fists_down|step_touch',
'rotborn': 'Primordium inherit|own_death; Furnace eat|time; Avenger hit|neighbor_death; Frenzy str_double|one_heart; Scab dmg_from_missing|hit; Wake armor_loss|any_death; Bonecrier hero_dmg|any_death; Ursus str_double|hero_hits_it; Scavenger str_from_hero_lost|always',
'reedstalkers': 'Stinger fists_down|always; Rust armor_down|always; Poisoner dot|hit_hero; Envy str_from_items|always; Frail armor_tile_down|always; Twin double_hit|hit_hero; Burr armor_loss|adjacent_step; Fangs dot|step_touch',
'frostborn': 'Thaw heal_self|time; Hoarfrost str_up|active_spent; Hunger hero_dmg|time_no_armor; Whiteout str_up|level_clock; Ice crown str_up|hero_armor_full',
'growers': 'Rooted dmg_reduce|touch; Zealot str_up|hero_adjacent; Kudzu str_double|hero_armor_zero; Thicket tool_stop_neighbors|always; Hive str_from_count|always; Bramble hero_dmg|time_touch; Hothouse str_up|hero_full; Seedling hearts_up|time; Pavise str_up|above_below',
}
units = {}
for fam, s in K.items():
    for item in s.split('; '):
        name, key = item.rsplit(' ', 1)
        units[(fam, name)] = tuple(key.split('|'))
names = set()
for f in glob.glob('*-soup.md'):
    fam = f[:-8]
    for line in open(f, encoding='utf-8').read().split('Ten units', 1)[1].splitlines():
        m = re.match(r'- ([^:]+): ', line)
        if m: names.add((fam, m.group(1)))
if names != set(units):
    print('keys do not match the soup files:', sorted(names ^ set(units))); sys.exit(1)
bad = 0
by = collections.defaultdict(list)
for u, k in units.items(): by[k].append(u)
for k, us in by.items():
    if len(us) > 1: bad += 1; print('SAME EFFECT AND TRIGGER', k, us)
for fam in K:
    fx = collections.defaultdict(list)
    for (f, n), (e, t) in units.items():
        if f == fam: fx[e].append(n + ' (' + t + ')')
    for e, l in fx.items():
        if len(l) > 1: print('similar in', fam, '-', e + ':', ', '.join(l))
allfx = collections.defaultdict(list)
for (f, n), (e, t) in units.items(): allfx[e].append(f + ':' + n)
for e, l in allfx.items():
    if len({x.split(':')[0] for x in l}) > 1: print('same effect in several families -', e + ':', ', '.join(l))
print('overlaps:', bad)
sys.exit(1 if bad else 0)
