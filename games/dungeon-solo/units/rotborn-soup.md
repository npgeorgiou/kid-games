# rotborn soup: what is special to this faction

Concepts: summon, disruption, sacrifice, permanent_growth, resource_gain, destroy, defence_gain, fight_enemy, positional, damage, base_resource_gain, board_wipe, cost_set, information
Three Bases: d47c5fded2c7
Cards: 5162 cards of the library carry these concepts. Lines: the library's card-to-card lines between two of them.
Each group: card A does something; card B reacts. Lift 2.0 = twice as common among these cards as among all lines. Only reactions seen in at least 2 games and 20 lines.

## A does: move

**B fires when round_start** | lift 1.9 | 3 games, 40 lines
- Drowner (gwent): "Thrive. Deploy: Move an enemy unit to the other row and damage it by 2."
  -> Ard Gaeth: "Echo. Spawn Frost on both enemy rows for 3 turns."
- Tahm Kench (runeterra): "When I'm summoned or Round Start: Create an An Acquired Taste in hand. Level up: I've Captured 3+ units. When I level up, Obliterate my Captured enemies and release my allies."
  -> Monkey Business: "Keywords: Plunder. Summon a Powder Monkey. Plunder: Summon another at the next Round Start."

**B counts summoned of unit** | lift 1.9 | 2 games, 54 lines
- Philippa Eilhart (gwent): "Deploy: Spend a number of Coins equal to an enemy unit's power, then Seize it."
  -> Lonely Champion: "Immunity. Zeal. Order: Destroy all Firesworn Tokens on this row, then boost self by their total power. Cooldown: 2"
- Hen Gaidth Sword (gwent): "Echo. Damage an enemy unit by 5, then Spawn and play a base copy of the stored unit and give it Doomed. Deathblow: Banish the unit and store its soul in the Hen Gaidth Sword."
  -> Lonely Champion: "Immunity. Zeal. Order: Destroy all Firesworn Tokens on this row, then boost self by their total power. Cooldown: 2"

**B counts played of unit** | lift 1.8 | 2 games, 229 lines
- Emhyr var Emreis (gwent): "Deploy: Play a bronze Soldier or Aristocrat from your hand, then draw a card. Whenever your opponent plays a unit, give it Spying. Order: Seize a 1-power enemy unit with Spying. Devotion: At the end of your turn, refresh"
  -> Colossal Ifrit: "Zeal. Order: Damage 3 adjacent enemy units by [0]. Increase this value by 1 for each Construct you played this game. Cooldown: 3"
- Hen Gaidth Sword (gwent): "Echo. Damage an enemy unit by 5, then Spawn and play a base copy of the stored unit and give it Doomed. Deathblow: Banish the unit and store its soul in the Hen Gaidth Sword."
  -> Colossal Ifrit: "Zeal. Order: Damage 3 adjacent enemy units by [0]. Increase this value by 1 for each Construct you played this game. Cooldown: 3"

## A does: summon

**B fires when turn_start** | lift 1.9 | 2 games, 52 lines
- Bloody Mistress (gwent): "Sabbath: At the end of your turn, Spawn a Gernichora's Fruit on each sides of this unit and transform self into Gernichora without changing power."
  -> Fruits of Ysgith: "Order: Spawn a Gernichora's Fruit on an allied row. At the start of your turn, if you do not control any Gernichora's Fruits, reset this ability. This ability adds 15 provisions to your deck's provisions limit."

**B fires when stat_changed** | lift 1.9 | 2 games, 58 lines
- The Maiden's Shield (gwent): "Shield. Grace 8: Spawn Bronwen the Bold to the right of self. Grace 14: Boost the allied Bronwen the Bold by 3. Deathwish: Lock the allied Bronwen the Bold."
  -> Knight-Errant: "At the end of your turn, boost self by 1 for each adjacent boosted unit and damage self by 1 for each adjacent damaged unit. Grace 9: Give adjacent units Shield, then Infuse them with "Whenever this unit loses Shield, bo"
- Roche: Merciless (gwent): "Deploy: Damage an enemy unit by 2. Deathblow: Gain Zeal. Order: Spawn a Blue Stripes Commando on this row."
  -> Knight-Errant: "At the end of your turn, boost self by 1 for each adjacent boosted unit and damage self by 1 for each adjacent damaged unit. Grace 9: Give adjacent units Shield, then Infuse them with "Whenever this unit loses Shield, bo"

**B counts created of card** | lift 1.9 | 2 games, 43 lines
- Summoning Circle (gwent): "Resilience. Deploy: Look at the units in your deck in order from top to bottom, then choose a unit from your deck and set the Counter equal to that unit's provision cost. Before the end of your turn, remove a Counter fro"
  -> Bountiful Harvest: "Create and play a bronze Scoia'tael Elf, then, depending on the position of the chosen unit, boost the leftmost, a random, or the rightmost unit in your hand by 2."
- Gluttony (runeterra): "Kill an ally with Last Breath to summon a follower from your deck that costs 1 more."
  -> Tenor of Terror: "Keywords: Impact. When I'm summoned, if you've played a created card or killed a unit with a spell this game, summon a Bass of Burden."

## A does: sacrifice

**B counts moves of unit** | lift 1.9 | 2 games, 30 lines
- Death Walker (faeria): "Deathtouch You must sacrifice another creature to summon this creature."
  -> Flying Piranha: "Flying When an adjacent creature dies, this gains Deathtouch and Jump."
- Death Walker (faeria): "Deathtouch You must sacrifice another creature to summon this creature."
  -> Bone Collector: "Whenever an adjacent creature dies, this gains +1/+1."

**B counts moves** | lift 1.9 | 2 games, 36 lines
- Death Walker (faeria): "Deathtouch You must sacrifice another creature to summon this creature."
  -> Flying Piranha: "Flying When an adjacent creature dies, this gains Deathtouch and Jump."
- Death Walker (faeria): "Deathtouch You must sacrifice another creature to summon this creature."
  -> Bone Collector: "Whenever an adjacent creature dies, this gains +1/+1."

**B counts dies of unit** | lift 1.7 | 2 games, 41 lines
- Shaytan Assassin (faeria): "Deathtouch Gift - You may sacrifice another creature to give this creature Protection."
  -> Soul Eater: "Flying, Charge 3 Gains +1/+1 for each friendly creature that has died this game (while in your deck or hand)."
- Shaytan Assassin (faeria): "Deathtouch Gift - You may sacrifice another creature to give this creature Protection."
  -> Mother of All Yaks: "Gift - Summon two 4/4 Yak Guards with Taunt and Flying adjacent to Mother of Yaks. Costs 1 faeria less for each friendly yak that has died this game."

## A does: mana_gain

**B counts moves of unit** | lift 1.9 | 3 games, 395 lines
- Grand Inquisitor Helveed (gwent): "Profit 4. Fee 2: Spawn a Firesworn Zealot on this row."
  -> Boris: "At the start of your turn, wherever this card is, randomly change own Fee to a different cost between 1 and 9. Fee 1: Move self to the other row, then boost self by the Fee cost. If you have 0 Coins, also gain 1 Coin for"
- Grand Inquisitor Helveed (gwent): "Profit 4. Fee 2: Spawn a Firesworn Zealot on this row."
  -> Oxenfurt Guard: "Fee 2: Boost adjacent units by 1. If this reduced your Coins to 0, boost by 2 instead."

**B fires when resource_gained** | lift 1.9 | 2 games, 256 lines
- Vivaldi Bank (gwent): "Profit 4. Look at the top card from your deck plus an additional card for each Coin you have. Play the top card for free, or play another card for a Coin cost equal to its distance from the top, then shuffle the remainin"
  -> Bincy Blumerholdt: "Ranged: Whenever you gain Coins, boost self by 1 for each Coin gained."
- Vivaldi Bank (gwent): "Profit 4. Look at the top card from your deck plus an additional card for each Coin you have. Play the top card for free, or play another card for a Coin cost equal to its distance from the top, then shuffle the remainin"
  -> Townsfolk: "Whenever you gain Coins, boost self by 1."

**B counts moves** | lift 1.9 | 3 games, 998 lines
- Caleb Menge (gwent): "Profit 3. Fee 3 (Melee): Place a Bounty on an enemy unit. Cooldown: 1"
  -> Graden: "Deploy (Melee): Destroy the enemy unit with a Bounty. Tribute 5: Boost self by that unit's base power."
- Fabian Hale (gwent): "Intimidate. Deploy: Place a Bounty on an enemy unit. If there already was an enemy unit with a Bounty, gain Coins equal to its base power."
  -> Graden: "Deploy (Melee): Destroy the enemy unit with a Bounty. Tribute 5: Boost self by that unit's base power."

## A does: kill

**B fires when turn_end** | lift 1.9 | 2 games, 47 lines
- Overwhelming Hunger (gwent): "Order: Destroy an allied unit, then Spawn an Ekimmara on its row and boost it by the destroyed unit's power. Charges: 2 This ability adds 16 provisions to your deck's provision limit."
  -> Mysterious Puzzle Box: "Disloyal. Deploy: Spawn a 7-power Lamp Djinn on the opposite row. If neither player has passed, choose a card from your hand. Adrenaline 2: Spawn a 7-power Lamp Djinn on the opposite row and destroy self instead. Order: "
- Barbegazi (gwent): "Order: Consume an allied unit. Charges: 2"
  -> Mysterious Puzzle Box: "Disloyal. Deploy: Spawn a 7-power Lamp Djinn on the opposite row. If neither player has passed, choose a card from your hand. Adrenaline 2: Spawn a 7-power Lamp Djinn on the opposite row and destroy self instead. Order: "

**B counts dies** | lift 1.9 | 2 games, 95 lines
- Splinter Soul (runeterra): "Summon an exact copy of an ally. It's Ephemeral and 1|1."
  -> The Undying: "Keywords: Can't Block, Last Breath. Last Breath: Revive me at the next Round Start and grant me +1|+1 for each time I've died."
- Stirred Spirits (runeterra): "Keywords: Support. Support: Grant my supported ally +2|+0 and Ephemeral."
  -> The Undying: "Keywords: Can't Block, Last Breath. Last Breath: Revive me at the next Round Start and grant me +1|+1 for each time I've died."

**B fires when activated** | lift 1.7 | 3 games, 86 lines
- Overwhelming Hunger (gwent): "Order: Destroy an allied unit, then Spawn an Ekimmara on its row and boost it by the destroyed unit's power. Charges: 2 This ability adds 16 provisions to your deck's provision limit."
  -> Mammuna: "Zeal. Order: Banish a bronze unit from your graveyard and boost self by its power, then Summon a copy of it from your deck to this row. Sabbath: Play the copy instead."
- Scorch (gwent): "Destroy the highest-power unit. Initiative: Destroy all highest-power units instead."
  -> Mammuna: "Zeal. Order: Banish a bronze unit from your graveyard and boost self by its power, then Summon a copy of it from your deck to this row. Sabbath: Play the copy instead."

## A does: revive

**B fires when turn_end** | lift 1.9 | 2 games, 67 lines
- Incubus (gwent): "Deploy: Summon a bronze unit from your opponent's graveyard to the opposite row, then Summon a bronze unit of equal or less provisions from your graveyard to this row."
  -> Wagenburg: "Barricade: At the end of your turn, give 1 Armor to adjacent units."
- Dagon: Risen (gwent): "Doomed. At the end of your turn, increase the Counter by 1. Deathwish: Trigger abilities up to the Counter's value: 1 - Summon the lowest-power bronze Deathwish unit from your graveyard to this row. 2 - Boost all allied "
  -> Iron Falcon Infantry: "At the end of your turn, boost self by 1 if this is the only card on its row. Bonded: At the end of your turn, boost self by 1 instead."

**B counts moves** | lift 1.9 | 3 games, 279 lines
- Dettlaff: Higher Vampire (gwent): "Deathwish: Summon self from your graveyard to the same row. This ability is limited to 2 uses and does not refresh when leaving the battlefield."
  -> Ozzrel: "Deploy (Melee): Consume a unit from your opponent's graveyard. Deploy (Ranged): Consume a unit from your graveyard."
- Dettlaff: Higher Vampire (gwent): "Deathwish: Summon self from your graveyard to the same row. This ability is limited to 2 uses and does not refresh when leaving the battlefield."
  -> She-Troll of Vergen: "Melee: Whenever a unit is destroyed during your turn, boost self by 2."

**B fires when activated** | lift 1.9 | 2 games, 103 lines
- Dettlaff: Higher Vampire (gwent): "Deathwish: Summon self from your graveyard to the same row. This ability is limited to 2 uses and does not refresh when leaving the battlefield."
  -> Mammuna: "Zeal. Order: Banish a bronze unit from your graveyard and boost self by its power, then Summon a copy of it from your deck to this row. Sabbath: Play the copy instead."
- Ruehin (gwent): "Deathwish: Summon self from your graveyard to your Melee row and Consume your lowest-power unit, excluding self."
  -> Mammuna: "Zeal. Order: Banish a bronze unit from your graveyard and boost self by its power, then Summon a copy of it from your deck to this row. Sabbath: Play the copy instead."

## A does: give_keyword

**B counts moves of anything** | lift 1.9 | 2 games, 103 lines
- Khalim's Training (faeria): "Give a creature +1/+0, Flying and Charge 2."
  -> Thyrian Globe: "Charge 5, Flying Last Words - Deal 5 damage to all adjacent enemies."
- Khalim's Training (faeria): "Give a creature +1/+0, Flying and Charge 2."
  -> Sorocco, First Mate: "Jump Deal 3 damage to all adjacent enemies where this lands."

**B fires when turn_end** | lift 1.6 | 3 games, 456 lines
- Manta Rider (faeria): "Flying Last Words - Summon a 2/2 Manta with Flying and Charge 2 where this died."
  -> Tiki Adventurer: "Dash 1 At the end of your turn, give +1/+1 to all adjacent friendly creatures if this is on an enemy land."
- Manta Rider (faeria): "Flying Last Words - Summon a 2/2 Manta with Flying and Charge 2 where this died."
  -> Animated Banquet: "Dash 1 At the end of your turn, a random adjacent friendly creature swallows this and gains +1/+1."

**B counts dies of unit** | lift 1.5 | 2 games, 25 lines
- Hysteria (gwent): "Place a Bounty on an enemy unit and damage it by 3. If it already has a Bounty, damage by 6 instead."
  -> The Brute: "Profit 0. Deploy: Boost self by boost. The boost is equal to the base power of the highest-power enemy unit with a Bounty you destroyed this game. Whenever you place a Bounty on an enemy unit, increase the Profit by 1."
- Voidling (runeterra): "Keywords: Evolve. While in hand, I have a random keyword that changes each round. When I'm summoned, grant me this keyword."
  -> Maokai: "Each round, the first time you summon another ally, Toss 2 and summon a Sapling. Level up: Your units have died or your cards have been Tossed 25+ times."

## A does: stat_change

**B fires when turn_end** | lift 1.9 | 2 games, 578 lines
- Ship Ballista (gwent): "Order: Damage an enemy unit by 2, then boost a random non-boosted unit in your deck by the excess damage dealt. Increase the damage for each time you used an Order ability this turn."
  -> Dandelion: "Order: Boost a unit in your deck by 2. Cooldown: 2 Inspired: At the end of your turn, boost the top unit in your deck by 1."
- Ship Ballista (gwent): "Order: Damage an enemy unit by 2, then boost a random non-boosted unit in your deck by the excess damage dealt. Increase the damage for each time you used an Order ability this turn."
  -> Anna Strenger: "At the end of your turn, boost the unit to the right by 1. Inspired: Boost adjacent units by 1 instead."

**B counts created of unit** | lift 1.9 | 2 games, 59 lines
- Viraxas: Outcast (gwent): "Formation. Order: Reset an allied non-Neutral unit's Order ability and give it Zeal. Devotion: At the start of the round, while in hand or deck, evolve."
  -> King Foltest: "The first time a bronze non-Neutral unit on your side of the battlefield is boosted each turn, Spawn a base copy of it at the bottom of your deck. Devotion: Also boost the Spawned copy by 1. At the end of your turn, boos"
- Kerack Marine (gwent): "Zeal. Order: Boost an allied unit by 2. Devotion: Boost by 4 instead."
  -> King Foltest: "The first time a bronze non-Neutral unit on your side of the battlefield is boosted each turn, Spawn a base copy of it at the bottom of your deck. Devotion: Also boost the Spawned copy by 1. At the end of your turn, boos"

**B counts moves of anything** | lift 1.8 | 2 games, 56 lines
- Khalim's Training (faeria): "Give a creature +1/+0, Flying and Charge 2."
  -> Boulder Thrower: "Ranged Attack When this attacks, it also damages each enemy adjacent to the target."
- Triton Banquet (faeria): "Give a creature +1/+1 and Jump."
  -> Boulder Thrower: "Ranged Attack When this attacks, it also damages each enemy adjacent to the target."

## A does: set_terrain

**B fires when played** | lift 1.9 | 2 games, 43 lines
- Tarum, the Forest World (faeria): "Taunt Last Words - Fill the world with forests."
  -> Leaping Fugu: "Jump Gift - If you control 8 or more special lands, this gains +3/+3."
- Tarum, the Forest World (faeria): "Taunt Last Words - Fill the world with forests."
  -> Oak Father: "Gift - This gains +0/+1 for each forest you control."

## A does: remove_keyword

**B fires when played** | lift 1.8 | 4 games, 94 lines
- Tourney Joust (gwent): "Remove an enemy unit's Shield and damage it by 4, or give an allied unit a Shield and boost it by 4."
  -> Ornate Censer: "Boost an allied unit by the amount of damage dealt to enemy units this turn, or damage an enemy unit by the amount of boost given to allied units this turn."
- Tourney Joust (gwent): "Remove an enemy unit's Shield and damage it by 4, or give an allied unit a Shield and boost it by 4."
  -> Menagerie Keeper: "Deploy: Damage an enemy unit by 2. If you have a Tactic in your hand, also give it Bleeding (2)."

