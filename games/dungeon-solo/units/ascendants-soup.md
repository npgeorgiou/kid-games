# ascendants soup: what is special to this faction

Concepts: permanent_growth, stat_gain, ranged, attack_gain, shield, damage_reduction, immunity, movement, excess_damage, forced_movement, temporary_buff, return_from_board, copy, immobilize, stat_fixed
Three Bases: d47c5fded2c7
Cards: 3322 cards of the library carry these concepts. Lines: the library's card-to-card lines between two of them.
Each group: card A does something; card B reacts. Lift 2.0 = twice as common among these cards as among all lines. Only reactions seen in at least 2 games and 20 lines.

## A does: stat_change

**B fires when drawn** | lift 3.2 | 3 games, 161 lines
- Campfire (faeria): "Give a creature +1/+1."
  -> Flowersilk Faerie: "Flying The first time you draw an event, this gains +1/+4, Taunt and Charge 2."
- Court Jester (faeria): "Taunt Gift - Give a random creature in your hand +2/+2."
  -> Flowersilk Faerie: "Flying The first time you draw an event, this gains +1/+4, Taunt and Charge 2."

**B counts summoned of unit** | lift 3.2 | 2 games, 304 lines
- Ship Ballista (gwent): "Order: Damage an enemy unit by 2, then boost a random non-boosted unit in your deck by the excess damage dealt. Increase the damage for each time you used an Order ability this turn."
  -> Smoke Them Out!: "Spawn 2 Volunteers on an allied row. If you control a boosted unit, also boost Spawned Volunteers by 1."
- Mad Kiyan (gwent): "Formation. Order: Damage an enemy unit by the amount Mad Kiyan is boosted. Deathblow: Reset own power."
  -> Smoke Them Out!: "Spawn 2 Volunteers on an allied row. If you control a boosted unit, also boost Spawned Volunteers by 1."

**B counts created of unit** | lift 3.2 | 2 games, 59 lines
- Viraxas: Outcast (gwent): "Formation. Order: Reset an allied non-Neutral unit's Order ability and give it Zeal. Devotion: At the start of the round, while in hand or deck, evolve."
  -> King Foltest: "The first time a bronze non-Neutral unit on your side of the battlefield is boosted each turn, Spawn a base copy of it at the bottom of your deck. Devotion: Also boost the Spawned copy by 1. At the end of your turn, boos"
- Kerack Marine (gwent): "Zeal. Order: Boost an allied unit by 2. Devotion: Boost by 4 instead."
  -> King Foltest: "The first time a bronze non-Neutral unit on your side of the battlefield is boosted each turn, Spawn a base copy of it at the bottom of your deck. Devotion: Also boost the Spawned copy by 1. At the end of your turn, boos"

## A does: copy

**B fires when stat_changed** | lift 3.2 | 2 games, 39 lines
- Chapter of Wizards (gwent): "Resilience. Deploy: Spawn and play Runeword. Order: Spawn on this row a base copy of the last bronze allied Mage you played."
  -> Knight-Errant: "At the end of your turn, boost self by 1 for each adjacent boosted unit and damage self by 1 for each adjacent damaged unit. Grace 9: Give adjacent units Shield, then Infuse them with "Whenever this unit loses Shield, bo"
- Splinter Soul (runeterra): "Summon an exact copy of an ally. It's Ephemeral and 1|1."
  -> Riven (level 2): "When I'm summoned, if you have the attack token, or when you gain the attack token, Reforge. Each round, the first time you increase my Power, grant me that much Power."

**B counts stat_changed of unit** | lift 2.9 | 3 games, 56 lines
- Garrison (gwent): "Resilience. Deploy: Spawn and play a base copy of a bronze Soldier from your starting deck. Order: Boost an allied Soldier and all its copies by 1 and give them 1 Armor."
  -> Farseer: "Deploy: Boost an unboosted unit in your hand by the number of boosted units in your hand."
- Dawn and Dusk (runeterra): "Summon 2 exact copies of an ally. They're Ephemeral."
  -> Nagakabouros: "Keywords: Fearsome. When I'm summoned or Round Start: Spawn 2. Then, if your strongest Tentacle has 12+ Power, create a Nagakabouros' Tantrum in hand."

**B fires when activated** | lift 2.4 | 2 games, 181 lines
- Duchess' Informant (gwent): "Disloyal. Deploy: Spawn and play a base copy of a non-Disloyal bronze enemy unit."
  -> Imposter: "Order: Lock an enemy unit, then Spawn its base copy on the opposite row and boost it by the number of enemy units with a status on the Locked unit's row. Whenever you play an Aristocrat on your side of the battlefield, i"
- Rosa and Edna var Attre (gwent): "Deploy: Create a bronze unit from your opponent's faction, then Spawn it on the opposite row and give it Spying. Order: Damage an enemy unit by 0. Increase this value by 1 for each unique Aristocrat in your starting deck"
  -> Imposter: "Order: Lock an enemy unit, then Spawn its base copy on the opposite row and boost it by the number of enemy units with a status on the Locked unit's row. Whenever you play an Aristocrat on your side of the battlefield, i"

## A does: stat_set

**B counts given_keyword** | lift 3.2 | 2 games, 30 lines
- Teleportation (gwent): "Reset an allied unit's power. If it's a bronze unit, replay it instead."
  -> Royal Inspiration: "Order: Boost an allied unit by 5. If it triggered an allied unit's Grace ability, refresh the Order and reduce the boost by 1. This ability adds 17 provisions to your deck's provisions limit."
- The Sudden Surge (runeterra): "Once you've Equipped an ally this game, I cost 2 less. Grow an ally to 4|4 this round."
  -> Arbiter of the Peak: "Keywords: Overwhelm. I cost 1 less for each time you've targeted or supported allies this game."

**B fires when summoned** | lift 3.1 | 2 games, 36 lines
- The Sudden Surge (runeterra): "Once you've Equipped an ally this game, I cost 2 less. Grow an ally to 4|4 this round."
  -> Camphor, the Doubt: "When I'm summoned, if you've targeted allies in 4 different rounds, grant me Spellshield, Overwhelm, and Challenger."
- Monstrous Eruption (created) (runeterra): "Keywords: Burst. Grow an ally's Health to 5 this round."
  -> Camphor, the Doubt: "When I'm summoned, if you've targeted allies in 4 different rounds, grant me Spellshield, Overwhelm, and Challenger."

**B counts moves of unit** | lift 2.2 | 2 games, 26 lines
- Mad Kiyan (gwent): "Formation. Order: Damage an enemy unit by the amount Mad Kiyan is boosted. Deathblow: Reset own power."
  -> Lyrian Scytheman: "Deploy: Boost self by 1 for each boosted unit on this row."
- Teleportation (gwent): "Reset an allied unit's power. If it's a bronze unit, replay it instead."
  -> Lyrian Scytheman: "Deploy: Boost self by 1 for each boosted unit on this row."

## A does: give_keyword

**B counts stat_changed of unit** | lift 2.7 | 2 games, 20 lines
- Shamanic Dance (faeria): "Give a creature +0/+4 and Taunt."
  -> Seedling: "Production - If this has less than 5 Life, it gains +1/+1."
- Chamber of Renewal (runeterra): "Keywords: Landmark. When you summon a champion, destroy me to grant it +2|+1 and SpellShield."
  -> Aurelion Sol: "Keywords: Fury, SpellShield. Play: Invoke a Celestial card that costs 7 or more. Round Start: Create a random Celestial card in hand. Level up: Round End: Your allies have 20+ total Power."

**B fires when moves** | lift 2.5 | 3 games, 53 lines
- Khalim's Training (faeria): "Give a creature +1/+0, Flying and Charge 2."
  -> Sorocco, First Mate: "Jump Deal 3 damage to all adjacent enemies where this lands."
- Khalim's Training (faeria): "Give a creature +1/+0, Flying and Charge 2."
  -> Oversky Towship: "Flying, Dash 1 Whenever this would leave land, it brings its land with it."

**B fires when attacks** | lift 2.3 | 4 games, 294 lines
- Khalim's Training (faeria): "Give a creature +1/+0, Flying and Charge 2."
  -> Boulder Thrower: "Ranged Attack When this attacks, it also damages each enemy adjacent to the target."
- Triton Banquet (faeria): "Give a creature +1/+1 and Jump."
  -> Boulder Thrower: "Ranged Attack When this attacks, it also damages each enemy adjacent to the target."

## A does: return_to_hand

**B counts played of card** | lift 2.6 | 2 games, 34 lines
- Defiant Dance (runeterra): "Recall a unit. Blade Dance 1."
  -> Subpurrsible: "Keywords: Elusive. When I'm summoned, draw 1. Then, if you've played at least 10 other new cards this game, grant me +4|+0."
- Defiant Dance (runeterra): "Recall a unit. Blade Dance 1."
  -> The Scourge: "Keywords: Challenger, Overwhelm. When I'm summoned, grant me +1|+0 for each Celestial card you played this game. Attack: Give other allies +2|+2 and Overwhelm this round."

**B fires when leaves_play** | lift 2.5 | 2 games, 152 lines
- Bjorn Stormursson (gwent): "Veteran. Deploy: Clash with an enemy unit. Order (Bloodthirst 2): Discard a card, then move self back to your hand."
  -> Tyr: Master of An Skellig: "Doomed. Deploy: Move a bronze non-Neutral unit from your graveyard to your hand, then Discard a card. The first time a bronze unit leaves your graveyard each allied turn, boost it by its base power."
- Recall (runeterra): "Recall an ally."
  -> Rainbowfish (created): "Keywords: Elusive, Attach. Attach me to an ally to give it my stats and keywords while I'm Attached. When that ally leaves play, Recall me."

**B fires when recalled** | lift 1.4 | 2 games, 136 lines
- Ahri (level 2) (runeterra): "Keywords: Quick Attack, Elusive, Missing Translation. When you Recall an ally, reduce its cost by 1. Attack: Each time I attack strike, swap me with the ally to my right, then Recall it."
  -> Fae Bladetwirler: "Keywords: Quick Attack. When you Stun or Recall a unit, grant me +2|+0."
- Ahri (runeterra): "Keywords: Quick Attack. Attack: The first time I attack strike, swap me with the ally to my right, then Recall it. Level up: You've Recalled 5+ units."
  -> Fae Bladetwirler: "Keywords: Quick Attack. When you Stun or Recall a unit, grant me +2|+0."

## A does: swap

**B fires when turn_end** | lift 2.6 | 2 games, 30 lines
- Imperial Formation (gwent): "Order: Boost 2 allied units by 1 and swap their positions, then give 1 Armor to each targeted Soldier. Charges: 4 This ability adds 16 provisions to your deck's provision limit."
  -> Ard Feainn Crossbowman: "Flanking. Deploy: Damage an enemy unit by 1. Barricade: At the end of your turn, damage a random enemy unit by 1 if you played a Soldier this turn."
- Imperial Formation (gwent): "Order: Boost 2 allied units by 1 and swap their positions, then give 1 Armor to each targeted Soldier. Charges: 4 This ability adds 16 provisions to your deck's provision limit."
  -> Ard Feainn Light Cavalry: "Flanking. Barricade: At the end of your turn, damage the last unit played by your opponent by 1."

**B fires when moves** | lift 2.3 | 3 games, 62 lines
- Baccalà (gwent): "Resilience. Deploy: Spawn Imperial Fleet to the left of self and Imperial Marine to the right of self. Order: Boost 2 allied units by 2 and swap their positions."
  -> Albrich: "When moved to the top of your deck, boost a random allied unit by 2 and boost self by 2."
- Imperial Formation (gwent): "Order: Boost 2 allied units by 1 and swap their positions, then give 1 Armor to each targeted Soldier. Charges: 4 This ability adds 16 provisions to your deck's provision limit."
  -> Albrich: "When moved to the top of your deck, boost a random allied unit by 2 and boost self by 2."

**B counts moves of unit** | lift 2.2 | 4 games, 260 lines
- Imperial Formation (gwent): "Order: Boost 2 allied units by 1 and swap their positions, then give 1 Armor to each targeted Soldier. Charges: 4 This ability adds 16 provisions to your deck's provision limit."
  -> Ard Feainn Crossbowman: "Flanking. Deploy: Damage an enemy unit by 1. Barricade: At the end of your turn, damage a random enemy unit by 1 if you played a Soldier this turn."
- Imperial Formation (gwent): "Order: Boost 2 allied units by 1 and swap their positions, then give 1 Armor to each targeted Soldier. Charges: 4 This ability adds 16 provisions to your deck's provision limit."
  -> Ard Feainn Light Cavalry: "Flanking. Barricade: At the end of your turn, damage the last unit played by your opponent by 1."

## A does: copy_keywords

**B fires when summoned** | lift 2.6 | 2 games, 26 lines
- Sharesies (runeterra): "Give an ally with an attachment the stats and keywords of its attachment this round and move the attachment to another ally."
  -> Legion General: "Keywords: Fearsome. When I'm summoned, grant me +1|+1 for each unit you've Stunned or Recalled this game."
- Hive Herald (runeterra): "Keywords: Evolve. Play: Grant a unit and me each other's positive keywords."
  -> Legion General: "Keywords: Fearsome. When I'm summoned, grant me +1|+1 for each unit you've Stunned or Recalled this game."

**B fires when given_keyword** | lift 2.5 | 3 games, 25 lines
- Van Moorlehem Servant (gwent): "Deploy: Copy all statuses (excluding Infused) from an enemy unit to another enemy unit. Boost self by the number of status copied that way."
  -> Thirsty Dame: "Whenever an enemy unit receives a status, boost self by 1."
- Sharesies (runeterra): "Give an ally with an attachment the stats and keywords of its attachment this round and move the attachment to another ally."
  -> Void Abomination: "Keywords: Evolve. When I'm summoned, grant me all positive keywords allies have had this game. When an ally has a new positive keyword, grant it to me."

**B counts given_keyword of unit** | lift 2.3 | 2 games, 55 lines
- Sharesies (runeterra): "Give an ally with an attachment the stats and keywords of its attachment this round and move the attachment to another ally."
  -> Lux: Illuminated: "Keywords: Spirit, Support. Support: Grant my supported ally Spirit and give me Barrier this round. Level up: Allies have attacked with or have gained while attacking 20+ total positive keywords."
- Sharesies (runeterra): "Give an ally with an attachment the stats and keywords of its attachment this round and move the attachment to another ally."
  -> Legion General: "Keywords: Fearsome. When I'm summoned, grant me +1|+1 for each unit you've Stunned or Recalled this game."

## A does: move

**B counts given_keyword** | lift 2.3 | 2 games, 32 lines
- Paulie Dahlberg (gwent): "Deploy: Move a unit to the other row. Order: Give an allied unit 2 Armor."
  -> Brouver Hoog: "Deploy: Gain 1 Armor for each Dwarf in your hand. Barricade: At the end of your turn, boost all Dwarves with Armor on this row by 1, then lose 1 Armor."
- Sugary Snare (runeterra): "Place an ally on the bottom of your deck to summon the top ally of your deck."
  -> Arbiter of the Peak: "Keywords: Overwhelm. I cost 1 less for each time you've targeted or supported allies this game."

**B counts created of unit** | lift 2.3 | 2 games, 67 lines
- Emhyr var Emreis (gwent): "Deploy: Play a bronze Soldier or Aristocrat from your hand, then draw a card. Whenever your opponent plays a unit, give it Spying. Order: Seize a 1-power enemy unit with Spying. Devotion: At the end of your turn, refresh"
  -> Imposter: "Order: Lock an enemy unit, then Spawn its base copy on the opposite row and boost it by the number of enemy units with a status on the Locked unit's row. Whenever you play an Aristocrat on your side of the battlefield, i"
- Hen Gaidth Sword (gwent): "Echo. Damage an enemy unit by 5, then Spawn and play a base copy of the stored unit and give it Doomed. Deathblow: Banish the unit and store its soul in the Hen Gaidth Sword."
  -> Imposter: "Order: Lock an enemy unit, then Spawn its base copy on the opposite row and boost it by the number of enemy units with a status on the Locked unit's row. Whenever you play an Aristocrat on your side of the battlefield, i"

**B fires when damaged** | lift 2.2 | 2 games, 253 lines
- Whale Harpooner (gwent): "Deploy: Move an enemy unit to the other row, then damage it by the number of units on that row."
  -> Heymaey Protector: "Whenever an adjacent unit takes damage, boost self by 1."
- Kraken (gwent): "Disloyal. Deploy: Move 3 enemy units to this row, damage them by 2 and Spawn Storm for 3 turns on this row. Deathwish: At the end of this turn, Summon self to the opposite row and boost self by the number of unique allie"
  -> Heymaey Protector: "Whenever an adjacent unit takes damage, boost self by 1."

## A does: remove_keyword

**B counts given_keyword** | lift 2.1 | 2 games, 31 lines
- Cintrian Artificer (gwent): "Formation. Order: Give an allied unit a Shield."
  -> Immortals: "Shield. Melee: Whenever this unit loses its Shield, boost it by 2. At the end of your turn, gain Shield."
- Indestructible (runeterra): "Grant an ally Deathless."
  -> Arbiter of the Peak: "Keywords: Overwhelm. I cost 1 less for each time you've targeted or supported allies this game."

## A does: negate_damage

**B fires when survives_damage** | lift 1.9 | 3 games, 110 lines
- Gabrian Warden (faeria): "Gift - Give a creature Protection."
  -> Unlikely Hero: "The first time this fights and survives, it gains +3/+3 and Charge 2."
- Petricite Stag (runeterra): "Keywords: Support. Support: I take all damage for my supported ally this round."
  -> Lord Eldred, Mageseeker Leader: "Keywords: Tough, Missing Translation. Other allies and your Nexus have Tough. When an ally survives damage, grant it +1|+1."

