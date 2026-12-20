# collision soup: what is special to this faction

Concepts: forced_movement, damage, movement, friendly_fire, positional, swap, attack_now, cant_attack, damage_over_time, damage_reduction, destroy, ping, multi_target_attack, attack_lock, disruption, heal, repeat_trigger, row_effects, silence, steal, draw, placement_rules, ranged
Three Bases: d47c5fded2c7
Cards: 5125 cards of the library carry these concepts. Lines: the library's card-to-card lines between two of them.
Each group: card A does something; card B reacts. Lift 2.0 = twice as common among these cards as among all lines. Only reactions seen in at least 2 games and 20 lines.

## A does: damage

**B counts created** | lift 2.1 | 2 games, 71 lines
- Forktail (gwent): "Deploy: Damage all other units by 1."
  -> Dagon: Risen: "Doomed. At the end of your turn, increase the Counter by 1. Deathwish: Trigger abilities up to the Counter's value: 1 - Summon the lowest-power bronze Deathwish unit from your graveyard to this row. 2 - Boost all allied "
- Forktail (gwent): "Deploy: Damage all other units by 1."
  -> Arachas Queen: "Deploy: Consume an allied unit. Order: Spawn and play Arachas Nest. Deathwish: Spawn a base copy of the Consumed unit on this row."

**B counts dies** | lift 2.1 | 2 games, 70 lines
- Xerath's Rite of the Arcane (created) (runeterra): "Keywords: Slow. Destroy one of your mana gems to deal 4 to a unit."
  -> The Undying: "Keywords: Can't Block, Last Breath. Last Breath: Revive me at the next Round Start and grant me +1|+1 for each time I've died."
- Fracture (runeterra): "Deal 1 to EVERYTHING or destroy a unit's equipment."
  -> The Undying: "Keywords: Can't Block, Last Breath. Last Breath: Revive me at the next Round Start and grant me +1|+1 for each time I've died."

**B fires when countdown_done** | lift 2.1 | 2 games, 143 lines
- Moreelse (gwent): "Deploy: Damage an enemy unit by 4. Tribute 6: Destroy it instead."
  -> Eternal Fire Inquisitor: "Deploy: Destroy an allied Firesworn Token, then boost self by 4. Timer 2: Spawn a base copy of the destroyed Token on this row."
- Payday (gwent): "Damage an enemy unit by 5. Gain a Coin for each point of excess damage dealt."
  -> Eternal Fire Inquisitor: "Deploy: Destroy an allied Firesworn Token, then boost self by 4. Timer 2: Spawn a base copy of the destroyed Token on this row."

## A does: strike

**B counts moves of unit** | lift 2.1 | 2 games, 40 lines
- Boulder Thrower (faeria): "Ranged Attack When this attacks, it also damages each enemy adjacent to the target."
  -> Flying Piranha: "Flying When an adjacent creature dies, this gains Deathtouch and Jump."
- Boulder Thrower (faeria): "Ranged Attack When this attacks, it also damages each enemy adjacent to the target."
  -> Bone Collector: "Whenever an adjacent creature dies, this gains +1/+1."

**B counts moves** | lift 2.1 | 2 games, 24 lines
- Boulder Thrower (faeria): "Ranged Attack When this attacks, it also damages each enemy adjacent to the target."
  -> Flying Piranha: "Flying When an adjacent creature dies, this gains Deathtouch and Jump."
- Boulder Thrower (faeria): "Ranged Attack When this attacks, it also damages each enemy adjacent to the target."
  -> Bone Collector: "Whenever an adjacent creature dies, this gains +1/+1."

**B counts damaged of unit** | lift 1.6 | 2 games, 212 lines
- Strafing Strike (runeterra): "An ally and an enemy strike each other. Then, if the ally is a Dragon, heal it 5."
  -> Soraka (level 2): "Keywords: Support. Each round, the first time you heal a damaged ally, draw 1. Support: Fully heal me and my supported ally."
- Strafing Strike (runeterra): "An ally and an enemy strike each other. Then, if the ally is a Dragon, heal it 5."
  -> Soraka: "Keywords: Support. Support: Heal me and my supported ally 4. Level up: You've healed damaged allies 4+ times."

## A does: move

**B counts moves of anything** | lift 2.1 | 2 games, 264 lines
- Shifting Tide (faeria): "Choose one: Move a land / Draw a card. - Move a land. - Draw a card."
  -> Thyrian Globe: "Charge 5, Flying Last Words - Deal 5 damage to all adjacent enemies."
- Shifting Tide (faeria): "Choose one: Move a land / Draw a card. - Move a land. - Draw a card."
  -> Sorocco, First Mate: "Jump Deal 3 damage to all adjacent enemies where this lands."

**B fires when moves_onto** | lift 2.1 | 4 games, 545 lines
- Shifting Tide (faeria): "Choose one: Move a land / Draw a card. - Move a land. - Draw a card."
  -> Monstrous Hydra: "Corrupt - Summon a 2/1 Hydra Head with Haste in each adjacent land. They die at end of turn."
- Shifting Tide (faeria): "Choose one: Move a land / Draw a card. - Move a land. - Draw a card."
  -> Rotting Boar: "Dash 1 Corrupt - Draw the top creature with 5 or more life in your deck. Give it +2/+2."

**B counts summoned of unit** | lift 2.1 | 2 games, 54 lines
- Philippa Eilhart (gwent): "Deploy: Spend a number of Coins equal to an enemy unit's power, then Seize it."
  -> Lonely Champion: "Immunity. Zeal. Order: Destroy all Firesworn Tokens on this row, then boost self by their total power. Cooldown: 2"
- Hen Gaidth Sword (gwent): "Echo. Damage an enemy unit by 5, then Spawn and play a base copy of the stored unit and give it Doomed. Deathblow: Banish the unit and store its soul in the Hen Gaidth Sword."
  -> Lonely Champion: "Immunity. Zeal. Order: Destroy all Firesworn Tokens on this row, then boost self by their total power. Cooldown: 2"

## A does: summon

**B fires when turn_start** | lift 2.1 | 2 games, 52 lines
- Bloody Mistress (gwent): "Sabbath: At the end of your turn, Spawn a Gernichora's Fruit on each sides of this unit and transform self into Gernichora without changing power."
  -> Fruits of Ysgith: "Order: Spawn a Gernichora's Fruit on an allied row. At the start of your turn, if you do not control any Gernichora's Fruits, reset this ability. This ability adds 15 provisions to your deck's provisions limit."

**B fires when killed** | lift 2.0 | 2 games, 333 lines
- Summoning Circle (gwent): "Resilience. Deploy: Look at the units in your deck in order from top to bottom, then choose a unit from your deck and set the Counter equal to that unit's provision cost. Before the end of your turn, remove a Counter fro"
  -> Samum: "Damage a unit by 3. Deathblow: Move the adjacent units to the other row."
- Summoning Circle (gwent): "Resilience. Deploy: Look at the units in your deck in order from top to bottom, then choose a unit from your deck and set the Counter equal to that unit's provision cost. Before the end of your turn, remove a Counter fro"
  -> Arachas Venom: "Damage a unit by 3. Deathblow: Also damage adjacent units by 3."

**B fires when damaged** | lift 1.9 | 3 games, 88 lines
- Tears of Siren (gwent): "Spawn Rain on an enemy row for 2 turns, then Spawn a Deafening Siren on the opposite row."
  -> Heymaey Protector: "Whenever an adjacent unit takes damage, boost self by 1."
- Tears of Siren (gwent): "Spawn Rain on an enemy row for 2 turns, then Spawn a Deafening Siren on the opposite row."
  -> Yoana: "Order: Heal an allied unit by 2. Charge: 1 Whenever an adjacent unit takes damage, gain 1 Charge."

## A does: give_keyword

**B counts moves of anything** | lift 2.1 | 2 games, 103 lines
- Khalim's Training (faeria): "Give a creature +1/+0, Flying and Charge 2."
  -> Thyrian Globe: "Charge 5, Flying Last Words - Deal 5 damage to all adjacent enemies."
- Khalim's Training (faeria): "Give a creature +1/+0, Flying and Charge 2."
  -> Sorocco, First Mate: "Jump Deal 3 damage to all adjacent enemies where this lands."

**B fires when turn_start** | lift 2.1 | 4 games, 51 lines
- Khalim's Training (faeria): "Give a creature +1/+0, Flying and Charge 2."
  -> Devouring Plant: "Taunt Production - Deal 2 damage to all adjacent enemy creatures."
- Triton Banquet (faeria): "Give a creature +1/+1 and Jump."
  -> Devouring Plant: "Taunt Production - Deal 2 damage to all adjacent enemy creatures."

**B fires when moves** | lift 2.0 | 3 games, 67 lines
- Khalim's Training (faeria): "Give a creature +1/+0, Flying and Charge 2."
  -> Sorocco, First Mate: "Jump Deal 3 damage to all adjacent enemies where this lands."
- Khalim's Training (faeria): "Give a creature +1/+0, Flying and Charge 2."
  -> Oversky Towship: "Flying, Dash 1 Whenever this would leave land, it brings its land with it."

## A does: cant

**B counts moves** | lift 2.1 | 2 games, 61 lines
- Stygga Castle (gwent): "Resilience. Deploy: Spawn and play a Cat Witcher Adept, Cat Witcher, Cat Witcher Mentor, or Cat Witcher Saboteur. Order: Move 3 allied units to the other row."
  -> Doppler: "Deploy (Melee): Choose a unit in your hand, then boost self by the number of units in your hand with the same primary category. Deploy (Ranged): Boost self by 1 for each unique primary category among units in your hand."
- Stygga Castle (gwent): "Resilience. Deploy: Spawn and play a Cat Witcher Adept, Cat Witcher, Cat Witcher Mentor, or Cat Witcher Saboteur. Order: Move 3 allied units to the other row."
  -> Carlo Varese: "Deploy (Melee): Damage an enemy unit by 1 for each card in your hand."

**B fires when damaged** | lift 2.1 | 2 games, 51 lines
- Harrowing Return (runeterra): "Revive the strongest dead allied follower and grant it Ephemeral and Fearsome. Give enemies -1|-0 this round."
  -> Lord Broadmane: "Keywords: Missing Translation. Play: Deal 2 to an enemy. Your Fast spells, Slow spells, and Skills have "When I damage a Stunned or damaged enemy, kill it.""
- Mihira, Aspect of Justice (runeterra): "Round End: Grant allies in play and in hand +1|+1. Empowered 5: Elusive, Lifesteal, and Overwhelm."
  -> Lord Broadmane: "Keywords: Missing Translation. Play: Deal 2 to an enemy. Your Fast spells, Slow spells, and Skills have "When I damage a Stunned or damaged enemy, kill it.""

**B fires when drawn** | lift 2.1 | 2 games, 72 lines
- The Swindler's Den (runeterra): "Keywords: Landmark. Your cards in hand have Fleeting. When you play a card, draw 1."
  -> Chemtech Drake: "When you play a spell, draw 1. When you draw while you have a full hand, deal 1 to the enemy Nexus."
- Augmented Clockling (runeterra): "Keywords: Elusive. Play: Predict, then draw 1 and reduce its cost by 1."
  -> Chemtech Drake: "When you play a spell, draw 1. When you draw while you have a full hand, deal 1 to the enemy Nexus."

## A does: start_attack

**B fires when damaged** | lift 2.1 | 2 games, 91 lines
- The Darkin Fan (runeterra): "Keywords: Equipment. Attack: Summon an attacking Dragonling. You may spend 9 mana to play me as Praa the Breachwalker."
  -> Kalista (level 2): "Keywords: Fearsome. Each round, the first time I attack revive an attacking Ephemeral copy of the strongest dead allied follower. This round, we're bonded and it takes damage for me."
- Protective Broodfather (runeterra): "Keywords: Fury. Attack: Draw a unit. If it's a Dragon, summon it attacking."
  -> Sett: "Keywords: Challenger. The first time I would drop below 1 Health while attacking, give me Barrier instead. Level up: You've spent 40+ mana."

**B counts given_keyword of unit** | lift 2.1 | 2 games, 40 lines
- Protective Broodfather (runeterra): "Keywords: Fury. Attack: Draw a unit. If it's a Dragon, summon it attacking."
  -> Morgana (level 2): "Keywords: Lifesteal. Play: Curse an enemy with Shackles twice. Attack: Curse the strongest enemy that isn't Cursed with Shackles and deal 3 to Cursed enemies and 2 to the enemy Nexus."
- Eternal Dancers (runeterra): "Keywords: Hallowed. Attack: Revive an attacking Ephemeral copy of the strongest dead ally other than Eternal Dancers with my power or less."
  -> Morgana (level 2): "Keywords: Lifesteal. Play: Curse an enemy with Shackles twice. Attack: Curse the strongest enemy that isn't Cursed with Shackles and deal 3 to Cursed enemies and 2 to the enemy Nexus."

**B fires when played** | lift 1.2 | 2 games, 306 lines
- Hunt Down (faeria): "Give a friendly beast +2/+0. Then it fights an enemy creature."
  -> Khalim's Prayer: "Gain 2 faeria and draw a card. Play only if you attacked a god this turn. You may pray only once each turn."
- The Darkin Fan (runeterra): "Keywords: Equipment. Attack: Summon an attacking Dragonling. You may spend 9 mana to play me as Praa the Breachwalker."
  -> Crimson Pact: "Keywords: Skill. For each attacking ally on Vladimir's right, deal 1 to it and drain 1 from the enemy Nexus."

## A does: swap

**B fires when turn_end** | lift 2.1 | 2 games, 38 lines
- Imperial Formation (gwent): "Order: Boost 2 allied units by 1 and swap their positions, then give 1 Armor to each targeted Soldier. Charges: 4 This ability adds 16 provisions to your deck's provision limit."
  -> Ard Feainn Crossbowman: "Flanking. Deploy: Damage an enemy unit by 1. Barricade: At the end of your turn, damage a random enemy unit by 1 if you played a Soldier this turn."
- Imperial Formation (gwent): "Order: Boost 2 allied units by 1 and swap their positions, then give 1 Armor to each targeted Soldier. Charges: 4 This ability adds 16 provisions to your deck's provision limit."
  -> Ard Feainn Light Cavalry: "Flanking. Barricade: At the end of your turn, damage the last unit played by your opponent by 1."

**B fires when activated** | lift 2.1 | 3 games, 48 lines
- Baccalà (gwent): "Resilience. Deploy: Spawn Imperial Fleet to the left of self and Imperial Marine to the right of self. Order: Boost 2 allied units by 2 and swap their positions."
  -> Damien de la Tour: "Order (Melee): Reset your leader ability."
- Baccalà (gwent): "Resilience. Deploy: Spawn Imperial Fleet to the left of self and Imperial Marine to the right of self. Order: Boost 2 allied units by 2 and swap their positions."
  -> Isbel of Hagge: "Order: (Ranged): If your opponent's hand is not full, look at the top card from both decks. Keep one and give the other to your opponent."

**B counts given_keyword of unit** | lift 2.1 | 2 games, 21 lines
- Baccalà (gwent): "Resilience. Deploy: Spawn Imperial Fleet to the left of self and Imperial Marine to the right of self. Order: Boost 2 allied units by 2 and swap their positions."
  -> Cow Carcass: "Doomed. Disloyal. At the end of your turn, Poison adjacent units and destroy self."
- Baccalà (gwent): "Resilience. Deploy: Spawn Imperial Fleet to the left of self and Imperial Marine to the right of self. Order: Boost 2 allied units by 2 and swap their positions."
  -> Vanhemar: "Deploy (Ranged): Destroy a Locked enemy unit."

## A does: set_terrain

**B fires when played** | lift 2.1 | 2 games, 43 lines
- Tarum, the Forest World (faeria): "Taunt Last Words - Fill the world with forests."
  -> Leaping Fugu: "Jump Gift - If you control 8 or more special lands, this gains +3/+3."
- Tarum, the Forest World (faeria): "Taunt Last Words - Fill the world with forests."
  -> Oak Father: "Gift - This gains +0/+1 for each forest you control."

## A does: repeat

**B counts moves** | lift 2.1 | 3 games, 160 lines
- Regis (gwent): "Deploy: Damage all units on an enemy row by 1. Initiative: If any were destroyed, repeat this ability."
  -> Madman Lugos: "Deploy (Melee): Damage an enemy unit by twice the number of damaged enemies."
- Necromancer's Tome (gwent): "Zeal. Order: Trigger a bronze allied unit's Deathwish ability. Whenever you play a bronze unit, Summon a random copy of it from your graveyard to the same row and give it Doomed."
  -> Dagon: Risen: "Doomed. At the end of your turn, increase the Counter by 1. Deathwish: Trigger abilities up to the Counter's value: 1 - Summon the lowest-power bronze Deathwish unit from your graveyard to this row. 2 - Boost all allied "

**B counts moves of unit** | lift 2.1 | 3 games, 245 lines
- Necromancer's Tome (gwent): "Zeal. Order: Trigger a bronze allied unit's Deathwish ability. Whenever you play a bronze unit, Summon a random copy of it from your graveyard to the same row and give it Doomed."
  -> Dagon: Risen: "Doomed. At the end of your turn, increase the Counter by 1. Deathwish: Trigger abilities up to the Counter's value: 1 - Summon the lowest-power bronze Deathwish unit from your graveyard to this row. 2 - Boost all allied "
- Necromancer's Tome (gwent): "Zeal. Order: Trigger a bronze allied unit's Deathwish ability. Whenever you play a bronze unit, Summon a random copy of it from your graveyard to the same row and give it Doomed."
  -> Siren: "Order: Consume an allied unit. Deathwish: Boost adjacent allied units by 2."

**B counts given_keyword of keyword** | lift 2.1 | 2 games, 58 lines
- Syanna (gwent): "Order: Repeat the Deploy ability of the next unit you play during this turn."
  -> Eredin Bréacc Glas: "Deploy: Spawn Frost on an enemy row for 2 turns. Dominance: Increase the damage dealt by Frost by 1"

