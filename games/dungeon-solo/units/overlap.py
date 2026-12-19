"""Overlap check: each unit has an effect (what it changes) and a trigger (when). Two units with the same effect and the same
trigger are the same ability in essence (family rule 12): that is a failure, in a family or across families. Units with the same
effect in one family are listed as similar. Usage: python3 overlap.py"""
import collections, glob, re, sys
K = {
'arcanists': 'Lector silence_active|always; Scribe copy_ability|touch; Apprentice numbers_up|touch; Bellringer trigger_twice|touch; Backlash hero_dmg|tool_used; Counterspell hero_dmg|tool_on_it; Quiet silence_monsters|touch; Dearth hero_dmg|active_used; Prism tool_splash|tool_used; Censor items_off|always',
'menders': 'Sister heal_touch|time; Unyielding survive_first|hit; Drinker lifesteal|hit_hero; Brightheart str_up|heal; Salt hero_dmg|heal; Tidewatcher heal_full|hero_step; Warder sacrifice_for|neighbor_deadly; Pilgrim heal_wounded|hero_gold; Midwife heal_full_touch|own_death; Shared meal heal_self|hero_heal',
'legion': 'Gang-up hero_dmg|step_into_crowd; Quick first_strike|fight; Pincer hero_dmg|fight_pincer; Opportunist hit|step_non_monster_adjacent; Pursuit hit|step_away; Last stand hit|own_death_by_hero; Sentry hit|hero_in_row; Mass hit_scaled|touch_count; Recruit attack_zero|full_hearts; Skirmisher hit|hero_hits_neighbor',
'bastion': 'Thorn hero_dmg|hero_hits_it; Shield pusher str_is_hearts|always; Crumble dies|third_hit; Guard armor_give|time; Anchor no_swap|always; Bulwark tool_stop_line|always; Aegis str_from_armor|touch; Pillar dmg_fixed|always; Gatekeeper step_restrict|always; Hammer armor_eat|hit_hero',
'ascendants': 'Drift swap|hero_step_non_monster; Fumes poison_tile_up|always; Veil tool_immune|always; Tempered dmg_reduce|survived_hits; Granary gold_pay|position; Aerial fists_immune|always; Shrine gold_tile_off|always; Idol kill_pay_up|own_death_by_hero; Overflow overkill_splash|overkill; Sealed no_copy_silence|touch',
'collision': 'Knockback hero_swap|hit_hero; Pinner armor_ignore|hero_corner; Crusher hero_fists_down|hero_middle; Wrecker touch_dmg|own_death; Polarity self_stat_swap|hero_near; Substitution swap|hit_survive; Exchange strength_swap|hero_near; Ambusher hero_dmg|edge_touching_time; Pulverize opposite_dmg|hero_hits_it; Crossfire hero_dmg|tiles_swap',
'thieves': 'Pickpocket silence_passive|always; Cutpurse gold_loss|hit_hero; Mimic str_copy_fists|always; Tollkeeper step_cost_gold|adjacent_step; Fence item_cost_up|always; Hoarder gold_cap|always; Customs gold_loss|active_used; Sneak first_hit_bonus|first_hit; Looter gold_loss|own_death; Embezzler kill_pay_down|kill',
'rotborn': 'Primordium inherit|own_death; Furnace eat|time; Avenger hit|neighbor_death; Famished attack_zero|until_death; Frenzy str_double|one_heart; Cannibal friendly_fire|time; Finisher dmg_double|hero_low; Dirge neighbor_dmg|any_death; Fuse dies|neighbor_death; Bonecrier hero_dmg|any_death',
'reedstalkers': 'Stinger fists_down|always; Rust armor_down|always; Poisoner dot|hit_hero; Spore vulnerable|own_death; Wilt tool_weak|always; Envy str_from_items|always; Frail armor_tile_down|always; Tangle step_double_time|adjacent_step; Twin double_hit|hit_hero; Brittle dmg_taken_up|always',
'frostborn': 'Thaw heal_self|time; Numb heal_tile_down|always; Sleeper attack_zero|hero_near; Slow giant attack_zero|after_hit; Shatter hero_dmg|own_death; Cracking str_loss|survived_hit; Aloof untargetable|until_death; Frostbound immune_zero_str|always; Titan attack_zero|hero_fists_high; Ice shell tool_kill|always',
'growers': 'Rooted dmg_reduce|touch; Snare no_swap_hero|always; Zealot str_up|hero_adjacent; Fixed stats_locked|always; Kudzu str_double|hero_armor_zero; Pollen str_double|touch; Dewdrop heal_full|active_used; Provoke untargetable_others|always; Thicket tool_stop_neighbors|always; Blossom str_double|active_used',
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
