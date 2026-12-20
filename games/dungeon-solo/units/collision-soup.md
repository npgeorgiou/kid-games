# Collision soup (step 2 of docs/design-rules.md)

Feeling: A wrecking crew that uses the walls of the grid: it punishes the hero for the tile he stands on (edge, corner, middle) and swaps tiles about, so the hero must choose where to stand and what to leave in place.

Game terms: a step and a hit each count as time passing. Triggers used: the hero's tile (edge, corner, middle), a swap, a step next to it, a death. Tiles never move except that two may swap. No summons, no marks.
Concepts: kernel: forced_movement, damage, movement, friendly_fire, positional, swap; added: attack_now, cant_attack, damage_over_time, damage_reduction, destroy, ping, multi_target_attack, attack_lock, disruption, heal, repeat_trigger, row_effects, silence, steal, draw, placement_rules, ranged
Links: the 12 tightest links between these concepts (level, then games); texts as in concept_links.tsv
- damage + friendly_fire (level 3, 8 games): type: damages enemy units or players / waits: kills it for its death effect
- damage + movement (level 3, 8 games): type: {A} moves units, and {B} acts on units in a line from it / type: {A} moves enemy units, and {B} acts on units next to it
- forced_movement + positional (level 3, 8 games): type: {A} moves units, and {B} acts on units in a line from it / type: {A} moves enemy units, and {B} acts on units next to it
- friendly_fire + positional (level 3, 8 games): waits: kills it for its death effect / type: {A} moves units, and {B} acts on units in a line from it
- movement + positional (level 3, 8 games): type: {A} moves units, and {B} acts on units in a line from it / type: {A} moves units, and {B} acts on units next to it
- damage + forced_movement (level 3, 7 games): type: {A} moves units, and {B} acts on units in a line from it / type: {A} moves enemy units, and {B} acts on units next to it
- damage + ping (level 3, 7 games): stronger: its damage gets 1 more / type: damages enemy units or players
- damage + positional (level 3, 7 games): type: damages enemy units or players / type: {A} moves units, and {B} acts on units in a line from it
- destroy + positional (level 3, 7 games): waits: kills it for its death effect / waits: makes units die
- draw + positional (level 3, 7 games): type: damages enemy units or players / waits: fills your hand
- forced_movement + movement (level 3, 7 games): type: {A} moves units, and {B} acts on units in a line from it / type: {A} moves units, and {B} acts on units next to it
- movement + ping (level 3, 7 games): type: {A} moves units, and {B} acts on units in a line from it / type: {A} moves enemy units, and {B} acts on units in a line from it
Keywords: keyword_lift.py Collision, top 3 per concept: forced_movement: Dash (faeria x13), Sprinter (inscryption x11), Burrower (inscryption x11); damage: Sharp Quills (inscryption x21), Sentry (inscryption x21), Impact (runeterra x7); movement: Flying (duelyst x15), Sprinter (inscryption x11), Burrower (inscryption x11); friendly_fire: Initiative (gwent x7), Berserk (gwent x4), Disloyal (gwent x4); positional: Provoke (duelyst x3), Frenzy (duelyst x3), Waterborne (inscryption x4)

Cards read in full (library text), 8 games:

| Game | Card | Query | What it does | Gives | Fits |
|---|---|---|---|---|---|
| duelyst | Envybaer | compare | Whenever this minion damages an enemy, teleport that enemy to a random corner. | forced movement to a corner after a hit | the corner as the place where the crew works |
| duelyst | Chaos Elemental | compare | Whenever this minion takes damage, it randomly teleports. | it moves when hit | Substitution: it moves after a hit |
| duelyst | Substitution | compare | Switch positions between a friendly minion and your General. | a swap of two places | the swap itself |
| duelyst | Polarity | compare | Switch ANY minion's Attack and Health. | swap of strength and hearts | Polarity unit |
| duelyst | Gnasher | compare | Dying Wish: This minion deals 3 damage to all enemies around it. | damage to the tiles around it on death | Wrecker: touching tiles take damage |
| gwent | Lacerate | compare | Damage all units on a row by 2. | an effect along a row | rows as a way to reach |
| gwent | Ivar Evil-Eye | compare | Deploy: Swap this unit's power with an enemy unit. Adrenaline 2: Damage an enemy unit by 4 instead. | power swapped with another unit | Exchange |
| gwent | Vlodimir von Everec | compare | Deploy: Swap a unit's power with Armor. | power swapped with armor | a swap of two stats |
| gwent | Golden Froth | compare | Boost 3 adjacent units by 2. | an effect on touching units | the touching tile as the reach |
| marvel_snap | Mysterio | compare | On Reveal: Add an Illusion to another location. Activate: Swap Power with it. | power swapped with another tile | Exchange |
| marvel_snap | Medusa | compare | On Reveal: If this is at the middle location, +3 Power. | strength from a place | the place as a rule |
| marvel_snap | Transia | compare | Swap the positions of each location. | swap of places | swap at the largest scale: not used |
| marvel_snap | Lady Deathstrike | compare | On Reveal: Destroy each card here with 3 or less Power. | a kill by a number | a kill of the weak around: not used |
| runeterra | Defective Swapbot | compare | Play: Swap my stats with another unit. | stats swapped with another unit | Exchange |
| monster_train | Adaptive Mutation | compare | Consume. Restore a friendly unit to full health and then swap [Attack] and [Health]. | heal and swap of stats | Polarity: the swap of strength and hearts |
| stormbound | Absorbing Varmints | compare | Before moving, make all friendly ancients on the board pull enemy units from behind, then deal 1/2/2/3/3 damage to all pulled units | a pull, then damage | forced movement with damage |
| into_the_breach | Sidewinder Fist | compare | Punch an adjacent tile, damaging and pushing it to the left. Damage 2. Upgrade: +1 Damage - Increases damage by 1. (cost 2); Upgrade: +1 Damage (cost 2). | a push of the touching tile | the push as the crew's move |
| faeria | Azarai, Wrath of the Desert | compare | Flying, Charge 2. Gift - Azarai drains 2 Attack from each enemy creature. | a loss of strength for all the foes | Crusher: the hero's fists lower in one place |

Ten units (kept apart; the owner picks 3). Each says the link or card it comes from.
- Knockback: when it hits the hero, the hero's tile swaps places with the tile on the opposite side from it. Envybaer, Hammond (an enemy moved by a hit).
- Pinner: while the hero stands on a corner tile, its hit goes through the hero's armor. Envybaer (the corner), Vlodimir von Everec (armor and power).
- Crusher: while the hero stands in the middle, the hero's fists are 1 lower in the fight with it. Azarai, Medusa.
- Anvil: while the hero stands on a tile touching it, he takes 1 more from every hit. Hammond (an enemy moved by a hit), Vlodimir von Everec.
- Squeeze: while the hero stands in the middle tile and all four tiles touching him are monsters, he takes 1 each time passes. Sidewinder Fist (a hit on the touching tile), Lacerate.
- Substitution: when the hero hits it and it survives, it swaps places with the monster touching it on the opposite side from the hero. Substitution, Chaos Elemental.
- Cornerstone: while the hero stands on a corner tile, he takes 1 each time he hits a monster. Envybaer (the corner), Vlodimir von Everec.
- Ambusher: while the hero stands on an edge tile touching it, the hero takes 1 each time time passes. Sidewinder Fist (a hit on the touching tile), Lacerate.
- Eddy: each time passes, the hero's tile swaps places with a tile touching it in its row. Chaos Elemental (moves things).
- Crossfire: when two tiles swap, the hero takes 1. Substitution, Sidewinder Fist (a swap that hurts).
