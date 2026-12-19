# Growers soup (step 2 of docs/design-rules.md)

Feeling: A hedge and an orchard: slow things that dig in. They are hard to hurt among their own, they pin the hero where he stands, and some of them keep growing while he hesitates.

Game terms: a step and a hit each count as time passing. Triggers used: neighbours, a step next to it, the hero's armor and active, time passing, swapping. Monsters have armor only from a Guard. No summons, no marks.
Concepts: kernel: defence_gain, attack_gain, taunt, immobilize, in_hand_buff, stat_multiply; added: multi_attack, revive, stat_fixed, buff, strikes_with_defence, high_cost
Links: the 12 tightest links between these concepts (level, then games); texts as in concept_links.tsv
- attack_gain + buff (level 3, 6 games): stronger: more health / stronger: more power
- attack_gain + defence_gain (level 3, 6 games): stronger: more health / stronger: more power
- attack_gain + high_cost (level 3, 6 games): waits: is a spell whose playing sets off its effect / type: is a spell it needs played for its count
- attack_gain + stat_fixed (level 3, 6 games): stronger: more power / stronger: more health
- attack_gain + stat_multiply (level 3, 6 games): stronger: more health / stronger: more power
- attack_gain + in_hand_buff (level 3, 5 games): stronger: more health / stronger: more power
- attack_gain + revive (level 3, 5 games): waits: puts your units into play / waits: brings it back: its summon effect goes off
- buff + defence_gain (level 3, 5 games): stronger: more health / type: changes its stats for its effect
- buff + in_hand_buff (level 3, 5 games): stronger: more health / keyword: gives it Overwhelm, which it passes to its allies
- defence_gain + high_cost (level 3, 5 games): waits: is a spell whose playing sets off its effect / type: is a spell it needs played for its count
- defence_gain + stat_fixed (level 3, 5 games): stronger: more health / stronger: more power
- defence_gain + stat_multiply (level 3, 5 games): stronger: more health / stronger: more power
Keywords: keyword_lift.py Growers, top 3 per concept: defence_gain: Green Mox (inscryption x23), Fury (runeterra x6), Spirit (runeterra x6); attack_gain: Orange Mox (inscryption x14), Fury (runeterra x4), Lurk (runeterra x4); taunt: Provoke (duelyst x25), Taunt (faeria x16), Celerity (duelyst x5); immobilize: Provoke (duelyst x18), Taunt (faeria x15), Celerity (duelyst x3); in_hand_buff: Allegiance (runeterra x7), Spirit (runeterra x7), Brash (runeterra x5); stat_multiply: Immobile (runeterra x63), Attach (runeterra x27), Charge (gwent x4)

Cards read in full (library text), 8 games:

| Game | Card | Query | What it does | Gives | Fits |
|---|---|---|---|---|---|
| duelyst | Surgeforger | compare | Whenever you summon a minion nearby this minion, give them both +1/+1. | strength shared by being near | Rooted: gain from neighbours |
| duelyst | Lightchaser | compare | Whenever anything is healed, this minion gains +1/+1. | grows on an event | Blossom: grows on an event |
| duelyst | Silverguard Knight | compare | Provoke Zeal: Gains +2 Attack | enemies must hit it first | Provoke |
| duelyst | Sunbond Pavise | compare | Friendly minions directly above and below your General gain +2 Attack and Provoke. | provoke given by place | Provoke |
| duelyst | Crystallize | compare | Stun a nearby enemy minion. | an enemy cannot act | Ensnare |
| faeria | Seedling | compare | Production - If this has less than 5 Life, it gains +1/+1. | grows while small | Sapling |
| faeria | Tiki Caretaker | compare | Gift - Give a creature +2/+2. | a gift of numbers to another | Caretaker |
| faeria | Devouring Plant | compare | Taunt Production - Deal 2 damage to all adjacent enemy creatures. | taunt with a bite | Provoke |
| faeria | Vine Wall | compare | Taunt Last Words - Create forest at random. | a wall that forces fights | Provoke |
| marvel_snap | Mercury | compare | Moveable once. Ongoing: Enemy cards here can't move. | enemy cards cannot move | Snare |
| marvel_snap | Colossus | compare | Ongoing: Can't be destroyed, moved, or have its Power reduced. | its Power cannot be changed | Fixed |
| monster_train | Ensnare | compare | Apply Rooted 1 to an enemy unit. Draw +1 next turn. | an enemy rooted for a time | Ensnare |
| monster_train | Symphony of the Soul | compare | Extract 5. Double buffs and Armor on a unit. | doubles buffs and armor | Kudzu |
| runeterra | Thrashing Husk | compare | Keywords: Immobile, Overwhelm. When you play an ally, kill me to grant it my stats and positive keywords. | cannot move; strong | Snare: immobile |
| runeterra | Cithria, Lady of Clouds | compare | Keywords: Challenger. When I'm summoned, double other allies' Power and Health and grant them Challenger. | doubling | Kudzu |
| gwent | Hamadryad | compare | Symbiosis. At the end of your turn, if this unit has Vitality, boost self by 1. | growth each turn under a condition | Moss |
| gwent | Watchman | compare | Shield. Order: Give an allied unit a Shield. | defence given to a neighbour | Rooted |
| gwent | Shaping Nature | compare | Boost: Boost an allied unit by 9. | a large boost | the grow idea |

Ten units (each one ability; all different in essence):
- Rooted: it takes 1 less damage for each monster touching it, up to 2. Surgeforger (gains from being near), Watchman.
- Snare: while it stands, the hero cannot swap tiles. Mercury (enemy cards cannot move), Thrashing Husk (Immobile).
- Zealot: its strength is 2 more while the hero's tile touches it. Silverguard Knight (Provoke, Zeal +2).
- Fixed: its strength and hearts cannot be raised or lowered by other monsters. Colossus (its Power cannot be reduced).
- Kudzu: its strength is doubled while the hero has 0 armor. Symphony of the Soul (double buffs and Armor), Cithria.
- Dewdrop: when the hero uses its active, it is healed fully. Self-Repairing (heals itself), Seedling.
- Blossom: its strength doubles the first time the hero uses its active. Lightchaser (grows on an event), Cithria.
- Provoke: while it stands, the hero cannot hit any other monster touching it. Silverguard Knight, Sunbond Pavise, Devouring Plant.
- Thicket: fireballs and knives used on monsters touching it do nothing. Vine Wall, Mercury (Ongoing: enemy cards here can't move).
- Pollen: the monster touching it with the most hearts has double strength. Cithria (doubles the others), Symphony of the Soul.
