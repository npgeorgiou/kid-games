# Arcanists soup (step 2 of docs/design-rules.md)

Feeling: Scholars of the Lantern College write their army in ink: they borrow each other's tricks, read them twice, and silence the hero's active, so the hero must cut the lender or the reader first.

Game terms: a step and a hit each count as time passing. Triggers used: neighbours, a death, a stat, the hero having used its active. No summons, no marks, tiles never move (two may swap).
Concepts: kernel: spell_power, draw, cost_reduction, generate_cards, repeat_trigger, aoe_damage; added: copy, free_play, high_cost, return_from_board, junk_cards, multi_target_attack, bounce_enemy, silence
Links: the 12 tightest links between these concepts (level, then games); texts as in concept_links.tsv
- cost_reduction + high_cost (level 3, 7 games): cheaper: can make it cheaper / cheaper: pays for it: more mana or a lower cost
- draw + generate_cards (level 3, 7 games): type: creates cards: more different cards to play / waits: fills your hand
- draw + high_cost (level 3, 7 games): puts: draws it from the deck / waits: is a spell whose playing sets off its effect
- aoe_damage + copy (level 3, 6 games): waits: kills it for its death effect / type: makes your units die: {B} copys them
- aoe_damage + draw (level 3, 6 games): waits: makes enemy units die / waits: kills it for its death effect
- aoe_damage + generate_cards (level 3, 6 games): waits: kills it for its death effect / waits: makes your units die
- copy + draw (level 3, 6 games): waits: puts it into play: its summon effect goes off / waits: makes you draw cards
- copy + generate_cards (level 3, 6 games): waits: puts it into play: its summon effect goes off / type: creates cards
- generate_cards + high_cost (level 3, 6 games): waits: is a spell whose playing sets off its effect / type: is a spell it needs played for its count
- high_cost + repeat_trigger (level 3, 6 games): repeats: repeats its effects / stronger: plays it again
- aoe_damage + free_play (level 3, 5 games): waits: plays it: its effect goes off / waits: is played
- cost_reduction + generate_cards (level 3, 5 games): type: creates cards: more different cards to play / cheaper: creates cards
Keywords: keyword_lift.py Arcanists, top 3 per concept: spell_power: Patience (gwent x51), Attuned (monster_train x31), Skill (runeterra x3); draw: Enlightened (runeterra x5), Brash (runeterra x4), Burst (runeterra x2); cost_reduction: Blue Mox (inscryption x30), Worthy Sacrifice (inscryption x30), Reputation (runeterra x15); generate_cards: Gift Bearer (inscryption x23), Resilience (gwent x7), Fast (runeterra x3); repeat_trigger: Flanking (gwent x57), Landmark (runeterra x7), Innate (sts1 x3); aoe_damage: Frenzy (duelyst x14), Blast (duelyst x14), Skill (runeterra x5)

Cards read in full (library text), 10 games:

| Game | Card | Query | What it does | Gives | Fits |
|---|---|---|---|---|---|
| runeterra | Hush | compare | Silence a unit this round. | silence | an ability switched off: Lector |
| stormbound | Stoic Protectors | compare | Before moving, disable the ability of surrounding enemy units. | silence of the units around it | the switch-off reaches its touching tiles |
| gwent | Aguara | compare | Deploy (Melee): Lock a unit. Deploy (Ranged): Remove a unit's Lock. | silence and its undoing | silence belongs to a position |
| duelyst | Ironclad | compare | Dying Wish: Dispel all enemy minions. | silence on death | silence tied to a death |
| duelyst | Tethermancer | compare | Provoke. Dispel any minion that deals damage to this one. | silence when hit | silence as an answer to a hit |
| monster_train | Unnamed Tome | compare | Apply Silence to enemy units. | silence | the same switch-off, as a plain effect |
| marvel_snap | Prodigy | compare | On Reveal: If this is in the back row, copy the text of the card in front of it. | copy of the neighbour's text | Scribe: copies a touching monster |
| marvel_snap | Mystique | compare | On Reveal: If the last card you played has an Ongoing, copy its text. (if able) | copy of an ongoing effect | copy works on lasting effects: auras |
| gwent | Slave Hunter | both | Deploy: Damage an enemy unit by 1. Increase the damage by 1 for each adjacent Soldier. If the target is left at 1 power, Spawn a 1-power Locked copy of it to the right of self. | copy and silence in one card | copy of a tile that is also switched off |
| gwent | Vattier de Rideaux | fed | Order: Lock an enemy unit. Conspiracy: Seize it instead. | silence, then take it | silence feeds a taking |
| marvel_snap | Tao Mandala | fed | On Reveal: Copy the text of one of your Ongoing cards here onto your other characters here. | copy of an aura onto the rest | one aura given to all around |
| marvel_snap | Ghost | fed | On Reveal: Remove the abilities from all End of Turn cards here. | silence of lasting effects | silence aimed at a kind of ability |
| gwent | Golden Froth | compare | Boost 3 adjacent units by 2. | spell power to neighbours | Apprentice: neighbours stronger |
| faeria | Kodama Beast Tender | compare | Jump Adjacent friendly Beasts gain +2/+0. | strength to neighbours | Apprentice |
| marvel_snap | Flatman | compare | Ongoing: Adjacent locations have +1 Power. | aura to neighbours | the aura form of the boost |
| monster_train | Molluscmage | makes | +10 Magic Power on this floor. | spell power everywhere on a floor | a boost that lasts while it is alive |
| monster_train | Crypt Builder | makes | Offering. Attuned. Deal 60 damage to the front enemy unit and push it to the back. | spell power used on a hit | the hit grows with the power |
| duelyst | Bluetip Scorpion | compare | Deals double damage to minions. | double damage to one kind | a doubling that depends on what is hit |
| marvel_snap | Valhalla | compare | After turn 4, cards here repeat their On Reveal abilities. | repeat of every ability | Bellringer: abilities work twice |
| monster_train | Transcendimp | compare | When played, repeat all Summon effects triggered so far this battle. | repeat of earlier effects | the repeat reads what already happened |
| gwent | Syanna | compare | Order: Repeat the Deploy ability of the next unit you play during this turn. | repeat of a neighbour's ability | one unit makes another act twice |
| stormbound | Doctor Mia | compare | On play, trigger the ability of all bordering friendly structures. | repeat on the touching ones | the repeat reaches touching tiles |
| gwent | Ban Ard Student | keyword_lift | Patience (Melee). Order (Melee): Damage an enemy unit by [0]. (Patience: at the end of your turn, if Order is not used, increase the card's value by 1 for the rest of the game.) | growth while it waits | Patient: stronger the longer it is left |
| gwent | Ducal Guard | keyword_lift | Flanking. At the end of your turn, boost self by 1 if you used your leader ability this turn. (Flanking: next to only one card, its end of turn ability is triggered twice.) | double effect when it has one neighbour | repeat that needs company of exactly one |
| monster_train | Ice and Pyre | keyword_lift | Pyrebound. Attuned. Deal 90 damage to the front enemy unit. | spell power on a hit | Attuned: the hit grows with the power |
| runeterra | Blinded Mystic | compare | Play: Grant an ally +1/+1 and Silence an enemy follower. | boost and silence together | a team card that lifts one and switches off another |
| stormbound | Blizzard Bombs | compare | On death, freeze all surrounding units | switch-off on death for neighbours | silence tied to a death, reaching neighbours |

Ten units (kept apart; the owner picks 3). Each says the link or card it comes from.
- Lector: while it is alive, the hero's active does nothing (a tap still counts as used). Silence: Hush, Stoic Protectors, Aguara.
- Scribe: has the ability of the touching monster with the most strength. Copy: Prodigy, Mystique, Slave Hunter.
- Apprentice: every number in the ability of a touching monster is 1 higher (an aura +1 becomes +2, a heal of 1 heals 2). Spell power: Molluscmage, Crypt Builder, Bluetip Scorpion.
- Bellringer: a trigger of a touching monster fires twice (a death effect, a heal, a gain on a hit). Repeat: Valhalla, Doctor Mia, Syanna.
- Siphon: each time the hero uses a fireball or knife, each monster touching it is healed 2. Energy Siphon, Lucent Beam.
- Backlash: while it is alive, each fireball or knife the hero uses costs him 1 heart. Faulty Blasting Sigil (double damage, but it costs more).
- Counterspell: a fireball or knife used on it is struck back: the hero takes its strength. Desert Duel (an ally and an enemy strike each other).
- Censor: while it is alive, the hero's items give no bonus. Silence of lasting effects: Ghost, Ironclad, Tethermancer.
- Retort: each time the hero uses a fireball or knife, the monster touching its target hits him for 1. Desert Duel (an ally and an enemy strike each other).
- Drought: a shrine tile does not give the hero his active back while it is alive. Isle of Silence (a rule switched off), Hush.
