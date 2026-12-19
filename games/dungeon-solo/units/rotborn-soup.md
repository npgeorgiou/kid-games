# Rotborn and Devourers soup (step 2 of docs/design-rules.md)

Feeling: A mire brood and an ember cult in one camp: the dead are not wasted. What one loses, the rest eat, and the longer the fight goes the more the room is full of mouths. Killing order is the whole fight.

Game terms: a step and a hit each count as time passing. Triggers used: a death, a wound (hearts lost), time passing, the hero's hearts. No remains, no summons, no marks. The family does not take Menders' first-deadly-hit survival, and no unit hurts the hero when it dies itself.
Concepts: kernel: summon, disruption, sacrifice, permanent_growth, resource_gain, destroy; added: defence_gain, fight_enemy, positional, damage, base_resource_gain, board_wipe, cost_set, information || Devourers side — kernel: stat_multiply, sacrifice, row_effects, positional, banish, revive; added: buff, return_from_board, stat_gain, attack_now, cheat_death, self_destruct, swap, base_resource_gain, return_on_leave, board_wipe, heal
Links: the tightest links between these concepts (level, then games): 8 from Rotborn, 4 from Devourers; texts as in concept_links.tsv
- damage + resource_gain (level 3, 8 games): type: lets you gain the second resource (Bones) / type: damages the enemy player
- destroy + resource_gain (level 3, 8 games): type: lets you gain the second resource (Bones) / waits: kills it for its death effect
- destroy + summon (level 3, 8 games): waits: kills it for its death effect / waits: makes units die
- positional + sacrifice (level 3, 8 games): waits: kills it for its death effect / type: {A} puts your units there, and {B} acts on units in its lane
- base_resource_gain + damage (level 3, 7 games): type: damages the enemy player / waits: kills it for its death effect
- base_resource_gain + destroy (level 3, 7 games): waits: kills it for its death effect / waits: makes enemy units die
- board_wipe + positional (level 3, 7 games): type: {A} puts your units there, and {B} acts on units next to it / waits: kills it for its death effect
- board_wipe + summon (level 3, 7 games): type: puts units into play / type: {A} puts your units there, and {B} acts on units next to it
- positional + sacrifice (level 3, 8 games): waits: kills it for its death effect / type: {A} puts your units there, and {B} acts on units in its lane
- positional + stat_gain (level 3, 8 games): stronger: more power / type: {A} puts your units there, and {B} acts on units in its lane
- sacrifice + stat_gain (level 3, 8 games): stronger: more health / stronger: more power
- board_wipe + positional (level 3, 7 games): type: {A} puts your units there, and {B} acts on units next to it / waits: kills it for its death effect
Keywords: keyword_lift.py Rotborn, top 3 per concept: summon: Frozen Away (inscryption x17), Rebirth (duelyst x8), Summon Dervish (duelyst x8); sacrifice: Summon Dervish (duelyst x45), Eaten (monster_train x13), Slow (runeterra x3); permanent_growth: Fury (runeterra x16), Spirit (runeterra x16), Augment (runeterra x16); resource_gain: Attune (runeterra x36), Orange Mox (inscryption x10), Green Mox (inscryption x10); destroy: Touch of Death (inscryption x33), Deathtouch (faeria x28), Initiative (gwent x13) | keyword_lift.py Devourers, top 3 per concept: stat_multiply: Immobile (runeterra x63), Attach (runeterra x27), Charge (gwent x4); sacrifice: Summon Dervish (duelyst x45), Eaten (monster_train x13), Slow (runeterra x3); row_effects: Deathwish (gwent x4); positional: Provoke (duelyst x3), Frenzy (duelyst x3), Waterborne (inscryption x4); banish: Purge (monster_train x31), Fast (runeterra x5), Skill (runeterra x4); revive: Deathless (runeterra x80), When Discarded (marvel_snap x18), Last Breath (runeterra x10)

Cards read in full (library text), 9 games:

| Game | Card | Query | What it does | Gives | Fits |
|---|---|---|---|---|---|
| monster_train | Primordium | both | Buffet 3. Eaten: Add this unit's Attack and Health to the eater. | the eater takes the dead one's numbers | Primordium unit |
| monster_train | Morsel-Made | both | Hunger: Feed on units with Eaten. Gorge: +2 Attack and +2 Health. | eating pays +2/+2 | Furnace: eating grows it |
| marvel_snap | Venom | both | On Reveal: Destroy your other cards here. Add their Power to this card. | kills its own for their power | Furnace |
| marvel_snap | Kid Omega | both | Activate: Destroy the next card you play this turn to gain its Power. | destroys its own to gain power | Furnace |
| runeterra | Mask Mother | both | Keywords: Fearsome. Play: Kill an ally to grant me its stats and keywords. | kills an ally for its stats | Furnace |
| faeria | Feed the Forest | both | Destroy a friendly creature to gain faeria equal to its Life and draw a card. | a death pays out | sacrifice as a source of gain |
| duelyst | Soul Grimwar | compare | Your General gains, "Deathwatch: Gains +2 Attack." | grows on any death | Swell |
| gwent | Vran Warrior | compare | Whenever a unit is destroyed during your turn, boost self by 1. | +1 on each destruction | Swell |
| gwent | She-Troll of Vergen | compare | Melee: Whenever a unit is destroyed during your turn, boost self by 2. | +2 on each destruction | Swell, Avenger |
| gwent | Junod of Belhaven | compare | Deploy: Destroy a damaged enemy unit. | kills a wounded unit | Furnace and Finisher: weak ones are eaten |
| gwent | Cow Carcass | compare | Doomed. Disloyal. At the end of your turn, Poison adjacent units and destroy self. | a timed body that destroys itself | Fuse |
| duelyst | Amplification | compare | Give a friendly damaged minion +2 Attack and +4 Health. | wounded units are stronger | Rabid |
| faeria | Possessed Ursus | compare | After this creature is dealt damage, double its Attack. | wound makes it stronger | Frenzy |
| runeterra | Cithria, Lady of Clouds | compare | Keywords: Challenger. When I'm summoned, double other allies' Power and Health and grant them Challenger. | doubles the others | Rallier: a one-time lift for all |
| runeterra | Devourer of the Depths | compare | Keywords: Deep. Play: Obliterate an enemy with less Health than me. | kills a weaker one outright | Finisher: weak hero is finished |
| runeterra | Wharf Rat | compare | Keywords: Overwhelm. I have +1\|+0 for each different round you've damaged the enemy Nexus. | grows as the enemy is hurt | Finisher: scales with the hero's wounds |
| sts1 | Gremlin Horn | compare | Whenever an enemy dies, gain energy and draw 1 card. | each death pays | Bonecrier: each death has a price or a reward |

Ten units (each one ability; all different in essence):
- Primordium: when it dies, the strongest monster touching it gets its strength and hearts. Primordium (Eaten), Venom.
- Furnace: each time passes, it destroys one touching monster with 1 heart and gains +2 strength, up to +4. Morsel-Made (Gorge), Mask Mother, Kid Omega.
- Avenger: when a touching monster dies, it hits the hero at once for its strength. She-Troll of Vergen.
- Rabid: every monster that has lost hearts has +1 strength while it stands. Amplification (damaged units are stronger).
- Frenzy: its strength is doubled while it has 1 heart. Possessed Ursus (double after damage), Cithria.
- Swell: +1 strength each time any monster dies, up to +3. Vran Warrior, Soul Grimwar.
- Finisher: its hit deals double damage while the hero has fewer hearts than its strength. Devourer of the Depths, Wharf Rat.
- Rallier: the first time a monster dies on a level, every other monster gains +1 strength for the level. Cithria (a one-time lift for all).
- Fuse: strength 5, and it dies on its own after time has passed 3 times. Cow Carcass (Doomed, destroys self).
- Bonecrier: each time a monster dies, the hero takes 1. Gremlin Horn (a price on every death).
