# Ascendants soup (step 2 of docs/design-rules.md)

Feeling: Champions raised in the sheltered back courts grow stronger every time the world touches them, so the hero must decide whether to strike a champion now or leave it to grow.

Game terms: a step and a hit each count as time passing. Triggers used: a hit it survives, being swapped, a step, a hit on another monster, the hero's damage, the middle of the grid. No summons, no marks, tiles never move (two may swap).
Concepts: kernel: permanent_growth, stat_gain, ranged, attack_gain, shield, damage_reduction; added: immunity, movement, excess_damage, forced_movement, temporary_buff, return_from_board, copy, immobilize, stat_fixed
Links: the 12 tightest links between these concepts (level, then games); texts as in concept_links.tsv
- movement + stat_gain (level 3, 9 games): type: {A} moves your units, and {B} acts on units in its lane / type: {A} moves {B}, and {B} acts on units in the back row or in the front row
- attack_gain + movement (level 3, 8 games): type: {A} moves your units, and {B} acts on units in its lane / waits: moves it for its effect
- copy + stat_gain (level 3, 8 games): waits: puts it into play: its summon effect goes off / waits: creates a card, which sets off its Augment
- forced_movement + stat_gain (level 3, 8 games): type: {A} moves {B}, and {B} acts on units in the back row or in the front row / type: {A} moves enemy units, and {B} acts on units in its lane
- movement + permanent_growth (level 3, 8 games): waits: moves it for its effect / type: {A} moves your units, and {B} acts on units in its lane
- attack_gain + copy (level 3, 7 games): waits: puts it into play: its summon effect goes off / waits: creates a card, which sets off its Augment
- attack_gain + forced_movement (level 3, 7 games): type: {A} moves {B}, and {B} acts on units in the back row or in the front row / type: {A} moves enemy units, and {B} acts on units in its lane
- attack_gain + permanent_growth (level 3, 7 games): stronger: more power / type: changes your units' stats
- attack_gain + stat_gain (level 3, 7 games): stronger: more health / stronger: more power
- forced_movement + movement (level 3, 7 games): type: {A} moves units, and {B} acts on units in a line from it / type: {A} moves units, and {B} acts on units next to it
- forced_movement + permanent_growth (level 3, 7 games): type: {A} moves enemy units, and {B} acts on units in its lane / waits: moves it for its effect
- permanent_growth + stat_gain (level 3, 7 games): stronger: more power / type: changes your units' stats
Keywords: keyword_lift.py Ascendants, top 3 per concept: permanent_growth: Fury (runeterra x16), Spirit (runeterra x16), Augment (runeterra x16); stat_gain: Orange Mox (inscryption x10), Green Mox (inscryption x10), Fury (runeterra x4); ranged: Ranged (duelyst x34), Ranged Attack (faeria x48); attack_gain: Orange Mox (inscryption x14), Fury (runeterra x4), Lurk (runeterra x4); shield: Forcefield (duelyst x53), Shield (gwent x55), SpellShield (runeterra x27); damage_reduction: Forcefield (duelyst x35), Tough (runeterra x29), Protection (faeria x37)

Cards read in full (library text), 7 games:

| Game | Card | Query | What it does | Gives | Fits |
|---|---|---|---|---|---|
| duelyst | Impervious Giago | compare | Provoke. Whenever this minion is attacked, it gains +2 Attack. | growth when hit | Pupil: stronger each time it is hit and survives |
| faeria | Unlikely Hero | compare | The first time this fights and survives, it gains +3/+3 and Charge 2. | growth after surviving a fight | Pupil: survival is the trigger |
| duelyst | Redsteel Minos | compare | Blood Surge: Gains +2/+2. | growth on a trigger | growth as a plain effect |
| marvel_snap | Medusa | compare | On Reveal: If this is at the middle location, +3 Power. | strength from the middle place | Elder: stronger in the middle |
| duelyst | Gate to the Undervault | compare | Build: (3). Invulnerable. Deathwatch: Summon a random Demon nearby. | immunity (Invulnerable; the keyword Anti-Magic Field reads: cannot be targeted or damaged by spells) | Veil: tools do nothing to it |
| duelyst | Lightchaser | compare | Whenever anything is healed, this minion gains +1/+1. | growth when something happens to others | Disciple: grows when another gains strength |
| faeria | Bloodfire Wisp | compare | Whenever an enemy creature dies, this gains +2/+1. | growth on a death | kept for Rotborn: death feeds |
| faeria | Lord of Terror | compare | Whenever a god is dealt damage, this gains that much Attack. | growth from the foe's damage | Blooded: strength from the hero's damage |
| marvel_snap | Vulture | compare | When this card moves, +4 Power. | growth when moved | the swapped unit |
| inscryption | The Moon | compare | Sigils: Mighty Leap, Omni Strike, Tidal Lock. Traits: Uncuttable, Giant (Increases its Power by 1 every turn after all cards are drawn). | growth each turn | Wanderer: stronger as the hero steps |
| gwent | Townsfolk | compare | Whenever you gain Coins, boost self by 1. | growth when gold is gained | a growth tied to the hero's gold |
| faeria | Siege Engine | compare | Ranged Attack. After this attacks, it gains +1/+0. | growth after it attacks | Siege: grows as the hero fights others |
| faeria | Boulder Thrower | compare | Ranged Attack. When this attacks, it also damages each enemy adjacent to the target. | a hit that also spreads | ranged reach: not used |
| faeria | Flowersilk Faerie | compare | Flying. The first time you draw an event, this gains +1/+4, Taunt and Charge 2. | growth of hearts and strength once | Tempered: toughness that grows |
| marvel_snap | Luke Cage | compare | Ongoing: Your front-row cards can't have their Power reduced. | strength that cannot be lowered | strength fixed in a place |
| runeterra | Taric (level 2) | compare | Keywords: Support. Support: My supported ally and I can't take damage or die this round. Copy the last spell you played on only me this round onto that ally (It can't be copied again). | immunity for a round | immunity that is given for a time: not used |
| monster_train | Shattered Shell | compare | Sweep. Slay: +3 Attack. | growth on a kill | kept: a kill trigger |
| duelyst | Silverguard Knight | compare | Provoke. Zeal: Gains +2 Attack | growth by zeal | zeal as a trigger |

Ten units (kept apart; the owner picks 3). Each says the link or card it comes from.
- Drift: when the hero steps onto a tile that is not a monster, it swaps places with the monster above it. Chaos Elemental (teleports), link movement + permanent_growth.
- Fumes: poison tiles hurt the hero 1 more while it is alive. Fangs of the Empire (poison), Medusa.
- Veil: powder kegs, dynamite, fireballs, lightning and knives do nothing to it. Gate to the Undervault (Invulnerable).
- Overflow: when a hit on it does more damage than it has hearts, the extra damage hits the monster touching it on the opposite side. Wharf Rat and Scarmaiden Reaver (Overwhelm).
- Sealed: the abilities of monsters touching it cannot be copied, silenced or changed by other monsters. Anti-Magic Field and Gate to the Undervault (Invulnerable), link immunity.
- Idol: killing it pays the hero 3 gold more. Conjurer's Candle (Profit), Townsfolk.
- Aerial: only a fireball or knife can kill it; the hero's fists do nothing to it. Air Elemental and Binky (Flying), Untargetable.
- Tempered: each time it survives a hit it takes 1 less damage, up to 3 less. Flowersilk Faerie; link permanent_growth + protection.
- Shrine: gold tiles give the hero no gold while it is alive. Townsfolk (gold gain), Medusa.
- Granary: pays 1 more gold while it is not on an edge. Townsfolk (gold gain), Medusa (the sheltered place); link stat_gain + positional.
