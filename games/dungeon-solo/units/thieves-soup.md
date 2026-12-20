# thieves soup: what is special to this faction

Concepts: steal, information, copy, placement_rules, board_clog, junk_cards, summon, free_play, banish, bounce_enemy, debuff, rule_change, selection, tutor, destroy, merge_attach, self_destruct, strikes_with_defence
Three Bases: d47c5fded2c7
Cards: 2426 cards of the library carry these concepts. Lines: the library's card-to-card lines between two of them.
Each group: card A does something; card B reacts. Lift 2.0 = twice as common among these cards as among all lines. Only reactions seen in at least 2 games and 20 lines.

## A does: summon

**B counts created of card** | lift 6.8 | 2 games, 43 lines
- Summoning Circle (gwent): "Resilience. Deploy: Look at the units in your deck in order from top to bottom, then choose a unit from your deck and set the Counter equal to that unit's provision cost. Before the end of your turn, remove a Counter fro"
  -> Bountiful Harvest: "Create and play a bronze Scoia'tael Elf, then, depending on the position of the chosen unit, boost the leftmost, a random, or the rightmost unit in your hand by 2."
- Gluttony (runeterra): "Kill an ally with Last Breath to summon a follower from your deck that costs 1 more."
  -> Tenor of Terror: "Keywords: Impact. When I'm summoned, if you've played a created card or killed a unit with a spell this game, summon a Bass of Burden."

**B counts created of unit** | lift 4.0 | 2 games, 182 lines
- Rosa and Edna var Attre (gwent): "Deploy: Create a bronze unit from your opponent's faction, then Spawn it on the opposite row and give it Spying. Order: Damage an enemy unit by 0. Increase this value by 1 for each unique Aristocrat in your starting deck"
  -> Imposter: "Order: Lock an enemy unit, then Spawn its base copy on the opposite row and boost it by the number of enemy units with a status on the Locked unit's row. Whenever you play an Aristocrat on your side of the battlefield, i"
- Grand Inquisitor Helveed (gwent): "Profit 4. Fee 2: Spawn a Firesworn Zealot on this row."
  -> Lonely Champion: "Immunity. Zeal. Order: Destroy all Firesworn Tokens on this row, then boost self by their total power. Cooldown: 2"

**B fires when activated** | lift 2.7 | 4 games, 357 lines
- Rosa and Edna var Attre (gwent): "Deploy: Create a bronze unit from your opponent's faction, then Spawn it on the opposite row and give it Spying. Order: Damage an enemy unit by 0. Increase this value by 1 for each unique Aristocrat in your starting deck"
  -> Imposter: "Order: Lock an enemy unit, then Spawn its base copy on the opposite row and boost it by the number of enemy units with a status on the Locked unit's row. Whenever you play an Aristocrat on your side of the battlefield, i"
- Archespore (gwent): "Deathwish: Summon all copies of self from your deck to this row."
  -> Mammuna: "Zeal. Order: Banish a bronze unit from your graveyard and boost self by its power, then Summon a copy of it from your deck to this row. Sabbath: Play the copy instead."

## A does: attach

**B fires when equipped** | lift 6.8 | 2 games, 139 lines
- Captain Indari (runeterra): "Keywords: Plunder. When I'm summoned, I Improvise. Plunder: Forge other allies."
  -> Innovative Blacksmith: "When I'm summoned, I Improvise. Each round, the first time you Forge or Equip an ally, heal your Nexus 1."
- Piltovan Castaway (runeterra): "Keywords: Attune. When I'm summoned, I Improvise."
  -> Shady Spectacles: "Keywords: Equipment. Pick an allied follower. Transform my bearer into an exact copy of it while I'm equipped."

## A does: create

**B counts given_keyword of unit** | lift 6.1 | 2 games, 39 lines
- Runeword (gwent): "Create and play a bronze Northern Realms Mage and give it a Shield."
  -> Practice Makes Perfect: "Shuffle an allied bronze Mage back into your deck, then play a random bronze Mage from your deck and boost it by 0. Increase the boost by 1 for each unit with Patience you played this game."
- Portia the Peculiar (runeterra): "Play: Manifest a Titanic follower and set its stats to 1|1 and cost to 0."
  -> Threshold of the Grey: "Keywords: Landmark. Play: Curse an enemy with Terror. When you summon a Titanic ally, destroy me to draw 2."

**B fires when countdown_done** | lift 4.8 | 2 games, 62 lines
- Gascon: Iron Falcon (gwent): "Deploy: Create and play a bronze Neutral Bandit unit."
  -> Megascope: "Deploy: Choose a bronze allied unit. Timer 2: Spawn a base copy of chosen unit to the right of Megascope."
- Blightmaker (gwent): "Deploy: Move a card in your deck to the top of it. If it was a Mage, Spawn The Guardian on this row. If it was a special card, Spawn and play a Cow Carcass."
  -> Megascope: "Deploy: Choose a bronze allied unit. Timer 2: Spawn a base copy of chosen unit to the right of Megascope."

**B fires when activated** | lift 4.2 | 2 games, 117 lines
- Bribery (gwent): "Create and play a unit from your opponent's starting deck."
  -> Imposter: "Order: Lock an enemy unit, then Spawn its base copy on the opposite row and boost it by the number of enemy units with a status on the Locked unit's row. Whenever you play an Aristocrat on your side of the battlefield, i"
- Dol Dhu Lokke (gwent): "Resilience. Deploy: Spawn and play a Succubus, Phooca, Chimera, or Hybrid. Order: Move the highest-power unit to the top of your deck and Spawn a Drone on each side of this card."
  -> Adda: Striga: "Zeal. Order (Predator): Consume a Token. If it was allied, double the boost from it."

## A does: kill

**B fires when leaves_play** | lift 5.5 | 2 games, 443 lines
- Disgraced Brawler (gwent): "Deploy (Bloodthirst 1): Lock self. Berserk 3: Destroy self."
  -> Tyr: Master of An Skellig: "Doomed. Deploy: Move a bronze non-Neutral unit from your graveyard to your hand, then Discard a card. The first time a bronze unit leaves your graveyard each allied turn, boost it by its base power."
- Splinter Soul (runeterra): "Summon an exact copy of an ally. It's Ephemeral and 1|1."
  -> Rainbowfish (created): "Keywords: Elusive, Attach. Attach me to an ally to give it my stats and keywords while I'm Attached. When that ally leaves play, Recall me."

**B fires when played** | lift 2.9 | 5 games, 1301 lines
- Leo Bonhart (gwent): "Deploy (Melee): Destroy an enemy unit with 9 or more power. Deploy (Ranged): Destroy an enemy Witcher."
  -> Illusionist: "Deploy: Spawn a base copy of a bronze unit from your opponent's graveyard to the right of self and set its power to 1. Bonded: Don't set its power to 1."
- Leo Bonhart (gwent): "Deploy (Melee): Destroy an enemy unit with 9 or more power. Deploy (Ranged): Destroy an enemy Witcher."
  -> Hanmarvyn's Blue Dream: "Play a unit from your opponent's graveyard with a provision cost of 9 or less and give it Doomed."

**B counts dies of unit** | lift 2.3 | 5 games, 2119 lines
- Doomsday (faeria): "Set your faeria to 0 faeria. Halve your Life (rounded down). Destroy ALL creatures and structures. End the turn."
  -> Mother of All Yaks: "Gift - Summon two 4/4 Yak Guards with Taunt and Flying adjacent to Mother of Yaks. Costs 1 faeria less for each friendly yak that has died this game."
- Leo Bonhart (gwent): "Deploy (Melee): Destroy an enemy unit with 9 or more power. Deploy (Ranged): Destroy an enemy Witcher."
  -> Illusionist: "Deploy: Spawn a base copy of a bronze unit from your opponent's graveyard to the right of self and set its power to 1. Bonded: Don't set its power to 1."

## A does: obliterate

**B fires when leaves_play** | lift 5.1 | 2 games, 147 lines
- Yennefer's Illusion (gwent): "Doomed. When this unit takes damage, destroy self."
  -> Tyr: Master of An Skellig: "Doomed. Deploy: Move a bronze non-Neutral unit from your graveyard to your hand, then Discard a card. The first time a bronze unit leaves your graveyard each allied turn, boost it by its base power."
- Brynhir Thundersong (runeterra): "Play: Obliterate a unit in hand to summon a Stormcarved Spire that has Countdown equal to its cost and summons an exact copy of the unit. (minimum 1)"
  -> Rainbowfish (created): "Keywords: Elusive, Attach. Attach me to an ally to give it my stats and keywords while I'm Attached. When that ally leaves play, Recall me."

## A does: copy

**B fires when activated** | lift 4.2 | 2 games, 149 lines
- Duchess' Informant (gwent): "Disloyal. Deploy: Spawn and play a base copy of a non-Disloyal bronze enemy unit."
  -> Imposter: "Order: Lock an enemy unit, then Spawn its base copy on the opposite row and boost it by the number of enemy units with a status on the Locked unit's row. Whenever you play an Aristocrat on your side of the battlefield, i"
- Rosa and Edna var Attre (gwent): "Deploy: Create a bronze unit from your opponent's faction, then Spawn it on the opposite row and give it Spying. Order: Damage an enemy unit by 0. Increase this value by 1 for each unique Aristocrat in your starting deck"
  -> Imposter: "Order: Lock an enemy unit, then Spawn its base copy on the opposite row and boost it by the number of enemy units with a status on the Locked unit's row. Whenever you play an Aristocrat on your side of the battlefield, i"

**B counts created of unit** | lift 4.1 | 3 games, 490 lines
- Duchess' Informant (gwent): "Disloyal. Deploy: Spawn and play a base copy of a non-Disloyal bronze enemy unit."
  -> Imposter: "Order: Lock an enemy unit, then Spawn its base copy on the opposite row and boost it by the number of enemy units with a status on the Locked unit's row. Whenever you play an Aristocrat on your side of the battlefield, i"
- Rosa and Edna var Attre (gwent): "Deploy: Create a bronze unit from your opponent's faction, then Spawn it on the opposite row and give it Spying. Order: Damage an enemy unit by 0. Increase this value by 1 for each unique Aristocrat in your starting deck"
  -> Imposter: "Order: Lock an enemy unit, then Spawn its base copy on the opposite row and boost it by the number of enemy units with a status on the Locked unit's row. Whenever you play an Aristocrat on your side of the battlefield, i"

**B fires when dies** | lift 3.9 | 2 games, 57 lines
- Arachas Queen (gwent): "Deploy: Consume an allied unit. Order: Spawn and play Arachas Nest. Deathwish: Spawn a base copy of the Consumed unit on this row."
  -> Dagon: Risen: "Doomed. At the end of your turn, increase the Counter by 1. Deathwish: Trigger abilities up to the Counter's value: 1 - Summon the lowest-power bronze Deathwish unit from your graveyard to this row. 2 - Boost all allied "
- Chapter of Wizards (gwent): "Resilience. Deploy: Spawn and play Runeword. Order: Spawn on this row a base copy of the last bronze allied Mage you played."
  -> Sabrina Glevissig: "Disloyal. Deathwish: Damage all units on this row by 3."

## A does: give_keyword

**B fires when activated** | lift 3.2 | 2 games, 163 lines
- Lake Guardian: Dawn Aspect (gwent): "Doomed."
  -> Telianyn aep Collen: "Deploy: Shuffle an allied unit with a provision cost of 9 or less into your deck, then play the top Elf with a Deploy ability from your deck. Order: Spawn and play Backup Plan. If this unit is Doomed, damage an enemy uni"
- The Scoundrel (gwent): "Deploy: Summon the top bronze unit from your opponent's deck to the opposite row, then place a Bounty on it. Tribute 2: Choose a bronze unit to Summon instead, then place a Bounty on it. Fee 1: Damage the enemy unit with"
  -> Salamandra Assassin: "Deploy: Place a Bounty on an enemy unit. Order: Poison the enemy unit with a Bounty."

**B counts given_keyword** | lift 1.2 | 2 games, 227 lines
- Kaer Trolde (gwent): "Resilience. Deploy: Create and play a bronze an Craite unit. Order: Give an allied unit 6 Armor, then it Clashes with an enemy unit."
  -> Highwaymen: "When you play a Bonded unit that you already control a copy of, Summon self from your deck to your Melee row. Exposed: Move self to the top of your deck."
- Garrison (gwent): "Resilience. Deploy: Spawn and play a base copy of a bronze Soldier from your starting deck. Order: Boost an allied Soldier and all its copies by 1 and give them 1 Armor."
  -> Highwaymen: "When you play a Bonded unit that you already control a copy of, Summon self from your deck to your Melee row. Exposed: Move self to the top of your deck."

**B fires when damaged** | lift 1.1 | 2 games, 27 lines
- Royal Decree (runeterra): "Give an ally +2|+2 and Challenger this round or summon an Honored Lord."
  -> Kalista (level 2): "Keywords: Fearsome. Each round, the first time I attack revive an attacking Ephemeral copy of the strongest dead allied follower. This round, we're bonded and it takes damage for me."
- Royal Decree (runeterra): "Give an ally +2|+2 and Challenger this round or summon an Honored Lord."
  -> Galio (level 2): "Keywords: Formidable, SpellShield. When I'm summoned, grant other allies +0|+3. Each round, the first time an ally takes damage, Rally."

## A does: choose_card

**B fires when played** | lift 3.1 | 2 games, 84 lines
- Free Company (gwent): "Order: Choose an allied Bonded unit, then play its top copy from your deck. Cooldown: 3"
  -> Highwaymen: "When you play a Bonded unit that you already control a copy of, Summon self from your deck to your Melee row. Exposed: Move self to the top of your deck."
- Starshaping (runeterra): "Invoke a Celestial card that costs 7 or more, then heal an ally or your Nexus 5."
  -> Starlit Epiphany: "Invoke. If you have a Celestial ally, replace your deck with 20 copies of Behold the Infinite."

## A does: give_ability

**B counts dies of unit** | lift 2.9 | 2 games, 26 lines
- Succubus (gwent): "Deathwish: At the end of your turn, if there is another Succubus in your graveyard, Summon self from your graveyard to a random row and gain Doomed. Adrenaline 4: Don't gain Doomed."
  -> Ozzrel: "Deploy (Melee): Consume a unit from your opponent's graveyard. Deploy (Ranged): Consume a unit from your graveyard."
- Blimp-Pack Poacher (runeterra): "Ambush 3 When I transform from Blimp-Pack Poacher's Ambush, the next time I block or am blocked this round, Capture my enemy."
  -> Maokai: "Each round, the first time you summon another ally, Toss 2 and summon a Sapling. Level up: Your units have died or your cards have been Tossed 25+ times."

**B fires when played** | lift 1.3 | 4 games, 45 lines
- Monstrous Hydra (faeria): "Corrupt - Summon a 2/1 Hydra Head with Haste in each adjacent land. They die at end of turn."
  -> Seek Shelter: "Discover a creature with Taunt. It becomes wild land and gets +0/+3."
- Succubus (gwent): "Deathwish: At the end of your turn, if there is another Succubus in your graveyard, Summon self from your graveyard to a random row and gain Doomed. Adrenaline 4: Don't gain Doomed."
  -> Ozzrel: "Deploy (Melee): Consume a unit from your opponent's graveyard. Deploy (Ranged): Consume a unit from your graveyard."

**B counts given_keyword** | lift 1.0 | 2 games, 32 lines
- Saskia (gwent): "Deploy: Spawn an Elven Deadeye, Rowdy Dwarf, or Young Dryad on this row. Gain an Order ability based on the unit you Spawned: Elven Deadeye - Order: Spawn and play Waylay. Rowdy Dwarf - Order: Spawn and play Tempering. Y"
  -> Telianyn aep Collen: "Deploy: Shuffle an allied unit with a provision cost of 9 or less into your deck, then play the top Elf with a Deploy ability from your deck. Order: Spawn and play Backup Plan. If this unit is Doomed, damage an enemy uni"
- Blimp-Pack Poacher (runeterra): "Ambush 3 When I transform from Blimp-Pack Poacher's Ambush, the next time I block or am blocked this round, Capture my enemy."
  -> Storm of Blades: "For the rest of the game, when you Blade Dance, summon another attacking Blade. Blade Dance 1."

## A does: play_card

**B fires when played** | lift 2.7 | 6 games, 9498 lines
- Vabjorn (gwent): "Deploy (Melee): Play a Raid from your deck."
  -> Roach: "When you play a gold card, Summon self from your deck to a random allied row."
- Vabjorn (gwent): "Deploy (Melee): Play a Raid from your deck."
  -> Highwaymen: "When you play a Bonded unit that you already control a copy of, Summon self from your deck to your Melee row. Exposed: Move self to the top of your deck."

**B counts moves** | lift 2.6 | 3 games, 1635 lines
- Dandelion: Poet (gwent): "Deploy: Draw a card, then play a card."
  -> Raffard’s Vengeance: "Order: Play a bronze unit from your hand, then draw a card. Cooldown: 5 Crew: Whenever you play a unit next to this card, damage a random enemy unit by 2. Mages contribute to this card's Crew ability."
- Temple of Melitele: Pilgrimage (gwent): "Doomed. Immunity. Resilience. Deploy: Shuffle an allied unit back into your deck, then shuffle an enemy unit of the same power or less back into your opponent's deck. Order: Play the shuffled unit from your deck."
  -> Raffard’s Vengeance: "Order: Play a bronze unit from your hand, then draw a card. Cooldown: 5 Crew: Whenever you play a unit next to this card, damage a random enemy unit by 2. Mages contribute to this card's Crew ability."

**B counts moves of unit** | lift 1.9 | 3 games, 410 lines
- Dandelion: Poet (gwent): "Deploy: Draw a card, then play a card."
  -> Raffard’s Vengeance: "Order: Play a bronze unit from your hand, then draw a card. Cooldown: 5 Crew: Whenever you play a unit next to this card, damage a random enemy unit by 2. Mages contribute to this card's Crew ability."
- Dandelion: Poet (gwent): "Deploy: Draw a card, then play a card."
  -> Girdle of Giant Strength: "Boost an allied unit by 10. Might: When you play an Ogroid, play self from your graveyard and gain Doomed."

