# Bastion soup (step 2 of docs/design-rules.md)

Feeling: A wall that hurts to break: it costs steps, hits back, and strikes with what it still has, so the hero must decide which part of the wall to take down first.

Game terms: a step and a hit each count as time passing. Triggers used: a hit on it, the hero touching it, armor, hearts, rows and columns of tools. No summons, no marks, tiles never move (two may swap). A monster has armor only from a Guard touching it.
Concepts: kernel: defence_gain, taunt, cant_attack, strikes_with_defence, shield, regeneration; added: forced_movement, stat_gain, placement_rules, stat_loss, self_destruct
Links: the 12 tightest links between these concepts (level, then games); texts as in concept_links.tsv
- forced_movement + stat_gain (level 3, 8 games): type: {A} moves {B}, and {B} acts on units in the back row or in the front row / type: {A} moves enemy units, and {B} acts on units in its lane
- defence_gain + stat_gain (level 3, 6 games): stronger: more health / stronger: more power
- stat_gain + stat_loss (level 3, 6 games): stronger: more power / waits: changes its stats for its effect
- cant_attack + forced_movement (level 3, 5 games): type: {A} moves {B}, and {B} acts on units behind its target / type: {A} moves enemy units, and {B} acts on units in its lane
- cant_attack + stat_gain (level 3, 5 games): stronger: can give it more power and health / type: damages the enemy player
- defence_gain + forced_movement (level 3, 5 games): type: {A} moves {B}, and {B} acts on units in the back row or in the front row / type: {A} moves enemy units, and {B} acts on units next to it
- defence_gain + stat_loss (level 3, 5 games): stronger: can give it more strength / waits: changes its stats for its effect
- regeneration + stat_gain (level 3, 5 games): type: changes its stats for its effect / stronger: can give it more strength
- self_destruct + stat_gain (level 3, 5 games): stronger: more health / stronger: more power
- cant_attack + defence_gain (level 3, 4 games): stronger: can give it more power and health / stronger: gives it more power and health
- cant_attack + shield (level 3, 4 games): stronger: keeps it alive in the fights it takes on / keyword: gives it Forcefield
- defence_gain + regeneration (level 3, 4 games): type: changes its stats for its effect / stronger: can give it more strength
Keywords: keyword_lift.py Bastion, top 3 per concept: defence_gain: Green Mox (inscryption x23), Fury (runeterra x6), Spirit (runeterra x6); taunt: Provoke (duelyst x25), Taunt (faeria x16), Celerity (duelyst x5); cant_attack: Retain (sts1 x27), Provoke (duelyst x10), Waterborne (inscryption x15); strikes_with_defence: Formidable (runeterra x226); shield: Forcefield (duelyst x53), Shield (gwent x55), SpellShield (runeterra x27); regeneration: Regeneration (runeterra x104), Bonded (gwent x9), Challenger (runeterra x5)

Cards read in full (library text), 8 games:

| Game | Card | Query | What it does | Gives | Fits |
|---|---|---|---|---|---|
| faeria | Battle Rager | compare | Whenever this is dealt damage, deal that much damage back to your opponent. | damage back to the attacker | Thorn: the hero is hurt for hitting it |
| duelyst | Jade Monk | compare | Whenever this minion takes damage, deal 1 damage to a random enemy minion. | 1 damage back when hit | the fixed-size answer |
| inscryption | Good Fish | compare | Sigils: Sentry, Sharp Quills, Sniper, Mighty Leap. (Sharp Quills: the bearer deals 1 damage to an attacker of it. Sentry: a creature that moves into the space opposing it is dealt 1 damage. Mighty Leap: it blocks an opposing Airborne creature. Armored, a sigil of other cards: the first damage is prevented.) | quills, a proximity hit, a block of flyers | Thorn; Pikeman-like hit by proximity; Gatekeeper |
| duelyst | Divine Bond | compare | Give a minion +Attack equal to its Health. | strength from hearts | Shield pusher: it strikes with its hearts |
| duelyst | Wind Stopper | compare | Ranged attackers must attack this minion first. | a block on ranged attackers | Bulwark: tools stop at it |
| duelyst | Silverguard Knight | compare | Provoke. Zeal: Gains +2 Attack | Provoke: the foe must hit it | Taunt |
| faeria | Key of the Guardians | compare | Summon two 5/5 Guardians with Taunt and Divine. | taunt with immunity to spells | taunt as the centre of a wall |
| duelyst | Prism Barrier | compare | Give a friendly minion Forcefield. | a shield on a neighbour | defence given to others |
| gwent | Watchman | compare | Shield. Order: Give an allied unit a Shield. | a shield given to another | shield passed on |
| gwent | Wagenburg | compare | Barricade: At the end of your turn, give 1 Armor to adjacent units. | armor to touching, each turn | Guard |
| gwent | Greater Brothers | compare | Insanity. Fee 2: Gain 2 Armor. Exposed: Destroy self. | armor, and a drawback when it is gone | armor that must be paid for |
| monster_train | Alloy of the Ancients | compare | Consume. Apply Armor 25. | armor | armor as a plain stat |
| monster_train | Enflame | compare | Apply Rage 4 and Armor 5. | armor with a strength gain | armor beside strength: two things, not used |
| monster_train | Thorned Hollow | compare | Summon: Gain 60 max health. Rejuvenate: Gain Spikes 3. | many hearts and thorns | a wall with thorns |
| monster_train | Crucible Warden | compare | Gorge: Gain Damage Shield 1. | a damage shield | defence that comes from a trigger |
| marvel_snap | Colossus | compare | Ongoing: Can't be destroyed, moved, or have its Power reduced. | cannot be moved | Anchor: it cannot be swapped |
| runeterra | Taric | compare | Keywords: Support. Support: Give me and my supported ally Tough this round. Copy the last spell you played on only me this round onto that ally (It can't be copied again). Level up: I've seen you target or support allies 7+ times. | toughness for a neighbour | defence shared with the neighbour |
| runeterra | Greenfang Warden | compare | Barrier, Scout. | a barrier | the first hit blocked: not used (Menders own the first deadly hit) |

Ten units (kept apart; the owner picks 3). Each says the link or card it comes from.
- Thorn: when the hero hits it, the hero takes 1 damage (armor first). Battle Rager, Jade Monk, Good Fish (Sharp Quills).
- Shield pusher: it strikes with its remaining hearts instead of its strength. Divine Bond; keyword lift: Formidable (Runeterra).
- Crumble: it is destroyed by the third hit it takes, however many hearts it has. Cow Carcass (destroys itself); kernel concept self_destruct.
- Guard: each time time passes, each touching monster gains 1 armor, up to 2; armor is lost before hearts. Wagenburg, Watchman.
- Anchor: it and the monsters touching it cannot be swapped. Colossus (cannot be moved).
- Bulwark: a fireball or knife aimed along its row or column stops at it. Wind Stopper.
- Aegis: its strength is the total armor of the monsters touching it. Divine Bond (strength from a defence stat), Wagenburg.
- Dummy: strength 0 and 8 hearts, it never hits. Structure (cannot move or attack); kernel concept cant_attack.
- Gatekeeper: while it stands, the hero cannot step onto a tile that is not touching him. Good Fish (Mighty Leap blocks the one who jumps).
- Siege wall: takes 1 less damage while the hero has armor. Crucible Warden (Damage Shield), Alloy of the Ancients; link defence_gain + stat_loss.
