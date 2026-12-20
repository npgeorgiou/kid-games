# Legion soup (step 2 of docs/design-rules.md)

Feeling: A levy that is brave only in ranks: each one is weak alone and strong in a line, a cluster or a crowd, so the hero must break the rank at the right place.

Game terms: a step and a hit each count as time passing. Triggers used: neighbours (touching), rows and columns, a hit on a neighbour, the hero touching a monster. No summons, no marks, tiles never move.
Concepts: kernel: summon, temporary_buff, attack_gain, buff, damage_reduction, fight_enemy; added: level_up, merge_attach, sacrifice, stat_multiply, attack_now, friendly_fire, ping, excess_damage
Links: the 12 tightest links between these concepts (level, then games); texts as in concept_links.tsv
- friendly_fire + summon (level 3, 9 games): waits: kills it for its death effect / type: {A} puts your units there, and {B} acts on units next to its target
- attack_gain + friendly_fire (level 3, 8 games): type: makes your units die / type: damages your units or players
- attack_gain + sacrifice (level 3, 8 games): stronger: more health / stronger: more power
- attack_gain + summon (level 3, 7 games): waits: puts your units into play / type: puts your units into play
- friendly_fire + sacrifice (level 3, 7 games): waits: kills it for its death effect / waits: damages it: its own effect goes off
- sacrifice + summon (level 3, 7 games): waits: kills it for its death effect / type: {A} puts your units there, and {B} acts on units in its lane
- attack_gain + buff (level 3, 6 games): stronger: more health / stronger: more power
- attack_gain + stat_multiply (level 3, 6 games): stronger: more health / stronger: more power
- friendly_fire + ping (level 3, 6 games): stronger: its damage gets 1 more / type: damages enemy units or players
- ping + summon (level 3, 6 games): waits: puts your units into play / type: damages the enemy player
- attack_gain + attack_now (level 3, 5 games): stronger: more health / stronger: can give it more power and health
- attack_gain + ping (level 3, 5 games): type: damages the enemy player / waits: more health or protection: survives damage
Keywords: keyword_lift.py Legion, top 3 per concept: summon: Frozen Away (inscryption x17), Rebirth (duelyst x8), Summon Dervish (duelyst x8); temporary_buff: Hallowed (runeterra x16), Burst (runeterra x4), Support (runeterra x4); attack_gain: Orange Mox (inscryption x14), Fury (runeterra x4), Lurk (runeterra x4); buff: Immobile (runeterra x22), Evolve (runeterra x12), Attach (runeterra x9); damage_reduction: Forcefield (duelyst x35), Tough (runeterra x29), Protection (faeria x37); fight_enemy: Fast (runeterra x7), Lurk (runeterra x7), Slow (runeterra x2)

Cards read in full (library text), 6 games:

| Game | Card | Query | What it does | Gives | Fits |
|---|---|---|---|---|---|
| faeria | Kobold Barracks | both | Adjacent friendly creatures have +2/+0. | strength to touching | Drummer |
| gwent | Commander's Horn | both | Boost 5 adjacent units by 2. Boost bronze units by an additional 1 for each gold unit adjacent to them. | strength to touching | Drummer: the same lift, by kind |
| duelyst | Vigilator | both | Build: (1). When this minion is built, give nearby friendly minions +3 Health. | hearts to touching | defence belongs to other families (owner): not used |
| faeria | Emerald Salamander | both | Gift - Deal 2 damage to adjacent enemy creatures. Give adjacent friendly creatures +2/+2. | damage and a lift together | two things in one card: a unit takes one of them |
| duelyst | Red Synja | cares | Whenever your General takes damage, deal 7 damage to a random nearby enemy minion. | hits the foe when another is hit | Skirmisher: a hit on a neighbour is answered |
| duelyst | Earth Sister Taygete | cares | Whenever this minion takes damage, deal that much damage to all nearby enemies. | hits the foe when it is hit | the answer to its own hit |
| gwent | Heymaey Protector | cares | Whenever an adjacent unit takes damage, boost self by 1. | grows when a neighbour is hit | the grower of a rank |
| faeria | Rakoan Champion | compare | Dash 2. Gift - Gains +1/+1 for each other friendly Rakoan in play. | strength from counting its family | Spearman |
| gwent | Wolf Pack | compare | Deploy: Boost self by 1 for each allied unit on this row. | strength from the row | Rank captain: strength from a line |
| marvel_snap | Goliath | compare | Ongoing: +1 Power for each other Ongoing card you have in play. | strength from what else is present | Captain: what is around it |
| marvel_snap | Snowguard Wolf | compare | Ongoing: -2 Power for each other card you have here. | weaker in company | the opposite of the rank: a lone strong one |
| runeterra | Taric | compare | Keywords: Support. Support: Give me and my supported ally Tough this round. Copy the last spell you played on only me this round onto that ally (It can't be copied again). Level up: I've seen you target or support allies 7+ times. | toughness shared with the neighbour | defence: not used |
| gwent | Prophet Lebioda | compare | Whenever you play a unit next to Prophet Lebioda, give it a Shield. | a shield for the neighbour | defence: not used |
| duelyst | Night Watcher | compare | Forcefield. Whenever ANY player summons a minion with Rush, exhaust it. | absorbs the first damage | defence: not used |
| duelyst | Bonereaper | compare | Provoke. At the end of your turn, deal 2 damage to each enemy minion around this one. | hits what touches it | Pikeman: the hero beside it is hurt over time |
| faeria | Devouring Plant | compare | Taunt. Production - Deal 2 damage to all adjacent enemy creatures. | hits what touches it | the same, from a guard |
| gwent | Wagenburg | compare | Barricade: At the end of your turn, give 1 Armor to adjacent units. | armor to touching | defence: not used |
| monster_train | Memories of the Melted | compare | Consume. Gain 1 Ember for each friendly unit death this battle. | a gain counted from the deaths of its own side | Grudge: strength from the Legion monsters killed |
| runeterra | Remembrance | compare | I cost 1 less for each ally that died this round. Summon a random 5 cost follower from Demacia. | a gain counted from deaths of allies | the same count, as a payoff |
| marvel_snap | Atlantis | compare | If you only have one card here, it has +5 Power. | strength when alone | the opposite of a rank; Levy is its reverse |
| duelyst | Sunstrike | compare | Deal 3 damage to enemies and restore 3 Health to friendly minions and Generals in a row. | an effect along a line | rows and columns as the way units reach each other |
| stormbound | Snowmasons | compare | On death, give 4/5/6/7/8 strength spread randomly among all surrounding friendly units | strength on death | kept for Rotborn: death feeds the rest |
| stormbound | Blizzard Bombs | compare | On death, freeze all surrounding units | a switch-off on death | not used here: a death effect |

Ten units (kept apart; the owner picks 3). Legion keeps to strength, counting the family and what is present; defence, healing and death belong to other families (owner).
- Gang-up: when the hero steps onto a tile, each other monster touching that tile hits him for 1. Wolf Pack, Goliath (strength from the crowd).
- Quick: when the hero steps onto it, it hits him before his hit. Scroll Bandit (Backstab).
- Mass: its hit deals damage equal to the number of monsters touching it. Wolf Pack, Goliath (strength from what is around).
- Pincer: the hero takes 1 extra damage when he fights a monster that has monsters touching it on two opposite sides. Wolf Pack, Sunstrike (rows and columns).
- Opportunist: when the hero steps onto a tile that is not a monster and touches it, it hits him. Dancing Blade (hits all adjacent enemies).
- Last stand: when the hero kills it, it still hits him once. Gnasher (Dying Wish damage).
- Sentry: when the hero steps onto a tile in its row, it hits him. Boomstick Officers (damage to the closest enemy in line), Lacerate.
- Skirmisher: when the hero hits a monster touching it, it hits the hero for 1. Red Synja, Earth Sister Taygete.
- Rank: its hit deals 1 more for each other monster in its row or column. Wolf Pack, Sunstrike (rows and columns).
- Pursuit: when the hero steps away from a tile touching it, it hits him for 1. Fire (damage as a unit moves on).
