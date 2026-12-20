# Frostborn soup (step 2 of docs/design-rules.md)

Feeling: Giants out of the ice: very strong, slow to wake, hard to get rid of and unkind to healing. They come with big numbers and a price in time: they sleep, they hit slowly, they crack, they mend themselves.

Game terms: a step and a hit each count as time passing. Triggers used: time passing, a step, a hit, a death, healing tiles, the order of kills. Hero stats go 0 to 10. Monsters have armor only from a Guard. No summons, no marks.
Concepts: kernel: high_cost, attack_zero, aoe_damage, regeneration, in_hand_buff, base_resource_gain; added: resource_gain, block_armor, cant_attack, free_play, multi_attack, level_up, friendly_fire, board_wipe, bounce_enemy
Links: the 12 tightest links between these concepts (level, then games); texts as in concept_links.tsv
- aoe_damage + friendly_fire (level 3, 8 games): waits: kills it for its death effect / type: damages enemy units or players
- aoe_damage + resource_gain (level 3, 7 games): type: lets you gain the second resource (Bones) / waits: makes enemy units die
- friendly_fire + resource_gain (level 3, 7 games): type: lets you gain the second resource (Bones) / waits: kills it for its death effect
- high_cost + resource_gain (level 3, 7 games): cheaper: pays for it: more mana or a lower cost / type: is a card it asks for
- aoe_damage + base_resource_gain (level 3, 6 games): waits: makes enemy units die / waits: kills it for its death effect
- base_resource_gain + friendly_fire (level 3, 6 games): waits: kills it for its death effect / waits: makes your units die
- base_resource_gain + high_cost (level 3, 6 games): cheaper: pays for it: more mana or a lower cost / type: is a card it asks for
- board_wipe + resource_gain (level 3, 6 games): type: lets you gain the second resource (Bones) / waits: kills it for its death effect
- aoe_damage + free_play (level 3, 5 games): waits: plays it: its effect goes off / waits: is played
- cant_attack + in_hand_buff (level 3, 5 games): stronger: can give it more power and health / waits: damages the enemy player
- free_play + friendly_fire (level 3, 5 games): waits: plays it: its effect goes off / waits: is played
- friendly_fire + in_hand_buff (level 3, 5 games): waits: kills it for its death effect / waits: damages units or players
Keywords: keyword_lift.py Frostborn, top 3 per concept: high_cost: Offering (monster_train x11), Transformer (inscryption x8), Overwhelm (runeterra x3); attack_zero: Burst (runeterra x3), Overwhelm (runeterra x3); aoe_damage: Frenzy (duelyst x14), Blast (duelyst x14), Skill (runeterra x5); regeneration: Regeneration (runeterra x104), Bonded (gwent x9), Challenger (runeterra x5); in_hand_buff: Allegiance (runeterra x7), Spirit (runeterra x7), Brash (runeterra x5); base_resource_gain: Attune (runeterra x37), Orange Mox (inscryption x10), Green Mox (inscryption x10)

Cards read in full (library text), 9 games:

| Game | Card | Query | What it does | Gives | Fits |
|---|---|---|---|---|---|
| runeterra | Scarmaiden Reaver | compare | Keywords: Overwhelm, Regeneration. | a strong body that mends itself | Thaw |
| runeterra | Trundle | compare | Keywords: Regeneration. When I'm summoned, create an Ice Pillar in hand. Level up: I've seen you play Ice Pillar. | regeneration on a big body | Thaw |
| runeterra | Troll Ravager | compare | When I'm summoned, if you Behold an 8+ cost card, grant me Regeneration. | regeneration tied to being big | Thaw: the big ones mend |
| sts1 | Lagavulin | compare | Actions: Siphon Soul (strong debuff); Strong Atk (attack, 18 damage); Open (stun); Idle (sleep) | sleeps, then hits very hard | Sleeper and Slow giant |
| inscryption | Frozen Opossum | compare | Sigils: Frozen Away. Traits: Cannot be sacrificed. A frozen opossum is created in your hand. A frozen opossum is defined as: 0 Power, 5 Health, Frozen Away. | a frozen body with 0 Power | Sleeper |
| into_the_breach | Cryo-Launcher | compare | Freeze yourself and the target. | freezes itself too | Slow giant: the hit freezes it |
| into_the_breach | Ice Storm | compare | The storm causes anything present to become Frozen. | everything frozen | the frozen idea |
| gwent | Yennefer of Vengerberg | compare | Deploy (Melee): Damage all other units by 2. Deploy (Ranged): Boost all other units by 2. | a boost to all other units | Hearth |
| faeria | Famine | compare | Deal 1 damage to ALL creatures. | damage to every creature | Rimefall: harm that reaches the camp |
| gwent | Lacerate | compare | Damage all units on a row by 2. | an effect along a row | Rimefall: along its row |
| faeria | Emperor Kaios | compare | Production - Give all enemy creatures -1/-0. Then destroy all enemy creatures with 0 Attack. | 0 Attack means death | Cracking: strength as a thing that is lost |
| duelyst | Crystallize | compare | Stun a nearby enemy minion. | stun | Sleeper |
| duelyst | Flash Freeze | compare | Deal 1 damage to a minion and Stun it. | damage and stun | Slow giant |
| duelyst | Iceshatter Gauntlet | compare | Whenever your General attacks a Stunned minion, destroy it instantly. | a frozen one is destroyed in one hit | Shatter |
| duelyst | Structure | compare | This minion cannot move or attack. | a body that does not attack | Aloof: it does nothing at first |
| marvel_snap | Wolverine | compare | When Discarded or Destroyed: Regenerate this with +2 Power at a random location. | comes back stronger | the regeneration idea |
| runeterra | Fading Husk | compare | Keywords: Immobile, Elusive. When you play an ally, kill me to grant it my stats and positive keywords. | cannot be reached | Aloof |
| gwent | Greater Brothers | compare | Insanity. Fee 2: Gain 2 Armor. Exposed: Destroy self. | armor as a cost | the high-cost idea |

Ten units (each one ability; all different in essence):
- Thaw: it heals 1 each time passes. Scarmaiden Reaver, Trundle, Troll Ravager.
- Numb: healing tiles heal 1 less while it is alive. Source for "less healing" is not in the library as text; this is the owner's assignment of the family, flagged.
- Sleeper: strength 0 until the hero steps onto a tile touching it, then strength 6. Frozen Opossum (0 Power), Lagavulin (sleep).
- Slow giant: strength 7, but after it hits the hero its strength is 0 until the hero hits it. Cryo-Launcher (freezes itself), Lagavulin.
- Shatter: when it dies, the hero takes 2. Iceshatter Gauntlet (a frozen one is destroyed in one hit).
- Cracking: strength 8, and it loses 2 strength each time it survives a hit, down to 2. Emperor Kaios (0 Attack is a loss).
- Aloof: it cannot be hit until another monster has died on the level. Fading Husk (cannot be reached), Structure.
- Frostbound: a monster with strength 0 takes no damage. Frozen Opossum (0 Power, 5 Health), Iceshatter Gauntlet.
- Titan: strength 9 and hearts 9, but its strength is 0 while the hero's fists are 5 or more. Frozen Opossum (0 Power), Trundle.
- Ice shell: a fireball or knife kills it outright; the hero's fists do half. Iceshatter Gauntlet (a frozen one is destroyed in one hit).
