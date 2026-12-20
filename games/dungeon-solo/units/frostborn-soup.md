# frostborn soup: what is special to this faction

Concepts: high_cost, attack_zero, aoe_damage, regeneration, in_hand_buff, base_resource_gain, resource_gain, block_armor, cant_attack, free_play, multi_attack, level_up, friendly_fire, board_wipe, bounce_enemy
Three Bases: d47c5fded2c7
Cards: 3362 cards of the library carry these concepts. Lines: the library's card-to-card lines between two of them.
Each group: card A does something; card B reacts. Lift 2.0 = twice as common among these cards as among all lines. Only reactions seen in at least 2 games and 20 lines.

## A does: mana_gain

**B fires when resource_gained** | lift 3.4 | 2 games, 256 lines
- Vivaldi Bank (gwent): "Profit 4. Look at the top card from your deck plus an additional card for each Coin you have. Play the top card for free, or play another card for a Coin cost equal to its distance from the top, then shuffle the remainin"
  -> Bincy Blumerholdt: "Ranged: Whenever you gain Coins, boost self by 1 for each Coin gained."
- Vivaldi Bank (gwent): "Profit 4. Look at the top card from your deck plus an additional card for each Coin you have. Play the top card for free, or play another card for a Coin cost equal to its distance from the top, then shuffle the remainin"
  -> Townsfolk: "Whenever you gain Coins, boost self by 1."

**B fires when activated** | lift 2.6 | 3 games, 3283 lines
- The Acherontia (gwent): "Profit 6. Vice 12: Play the top card from your deck."
  -> Jacques: Grand Master: "Veil. Profit 4. Tribute 4: Spawn 2 Flaming Rose Footmen on this row. Fee 1: Boost self by 1. Whenever you play a Firesworn card, gain 1 Coin."
- The Acherontia (gwent): "Profit 6. Vice 12: Play the top card from your deck."
  -> Tunnel Drill: "Profit 2. Fee 2: Damage an enemy unit by 3. Cooldown: 1 Whenever you play a Crime, reduce the Cooldown by 1."

**B fires when played** | lift 2.5 | 6 games, 2795 lines
- The Acherontia (gwent): "Profit 6. Vice 12: Play the top card from your deck."
  -> Jacques: Grand Master: "Veil. Profit 4. Tribute 4: Spawn 2 Flaming Rose Footmen on this row. Fee 1: Boost self by 1. Whenever you play a Firesworn card, gain 1 Coin."
- Vivaldi Bank (gwent): "Profit 4. Look at the top card from your deck plus an additional card for each Coin you have. Play the top card for free, or play another card for a Coin cost equal to its distance from the top, then shuffle the remainin"
  -> Jacques: Grand Master: "Veil. Profit 4. Tribute 4: Spawn 2 Flaming Rose Footmen on this row. Fee 1: Boost self by 1. Whenever you play a Firesworn card, gain 1 Coin."

## A does: create

**B counts given_keyword of unit** | lift 3.1 | 2 games, 39 lines
- Runeword (gwent): "Create and play a bronze Northern Realms Mage and give it a Shield."
  -> Practice Makes Perfect: "Shuffle an allied bronze Mage back into your deck, then play a random bronze Mage from your deck and boost it by 0. Increase the boost by 1 for each unit with Patience you played this game."
- Portia the Peculiar (runeterra): "Play: Manifest a Titanic follower and set its stats to 1|1 and cost to 0."
  -> Threshold of the Grey: "Keywords: Landmark. Play: Curse an enemy with Terror. When you summon a Titanic ally, destroy me to draw 2."

**B fires when activated** | lift 2.0 | 2 games, 112 lines
- Naval Supremacy (gwent): "Create and play a bronze Skellige Ship. While in graveyard, whenever a unit is played, damage it by 1. After 13 damage has been dealt, Banish self."
  -> Crach an Craite: "Deploy: Give 3 Pirates or Ships in your hand 2 Armor. Order: Damage a unit by 1. Cooldown: 2 Whenever you play a Pirate or Ship next to Crach, it Clashes with the lowest-power enemy unit."
- Bribery (gwent): "Create and play a unit from your opponent's starting deck."
  -> Imposter: "Order: Lock an enemy unit, then Spawn its base copy on the opposite row and boost it by the number of enemy units with a status on the Locked unit's row. Whenever you play an Aristocrat on your side of the battlefield, i"

**B counts stat_changed of unit** | lift 1.6 | 2 games, 34 lines
- Mysteries of Loc Feainn (gwent): "Doomed. Scenario: Progress whenever you play a unit with Harmony. Prologue: Spawn Lake Guardian: Dawn Aspect on this row and set its power to the number of non-Neutral units with unique primary categories in your startin"
  -> Farseer: "Deploy: Boost an unboosted unit in your hand by the number of boosted units in your hand."
- The Pit Champion (runeterra): "Keywords: Landmark. I: An ally and an enemy Strike each other. They can't drop below 1 Health from this Strike. II: Fully heal an ally. III: Create 3 Coins in hand."
  -> Vi: "Keywords: Challenger, Tough. While I'm in play or in hand, grant me +1|+0 when you play another card (max +8|+0). Level up: I've struck for 10+ damage in one strike."

## A does: play_card

**B fires when turn_end** | lift 3.0 | 2 games, 51 lines
- Dandelion: Poet (gwent): "Deploy: Draw a card, then play a card."
  -> Ard Feainn Crossbowman: "Flanking. Deploy: Damage an enemy unit by 1. Barricade: At the end of your turn, damage a random enemy unit by 1 if you played a Soldier this turn."
- Torres var Emreis: Highest Priest (gwent): "Doomed. Assimilate. Deploy: Move a non-Doomed allied unit that is not from your starting deck, excluding self, back to your hand, boost it by 2 and give it Doomed, then play a card. If there is no valid target, Create an"
  -> Ard Feainn Crossbowman: "Flanking. Deploy: Damage an enemy unit by 1. Barricade: At the end of your turn, damage a random enemy unit by 1 if you played a Soldier this turn."

**B fires when summoned** | lift 2.6 | 2 games, 95 lines
- Fucusya (gwent): "Deploy: Play a non-Neutral unit from your graveyard with a provision cost of 10 or less and give it Doomed, then Spawn Rain on the opposite row with a duration equal to unused provisions."
  -> Rioghan the Undying: "This card starts in your graveyard. When played or Summoned from the graveyard, trigger all remaining Rain and Storm on your opponent's side of the battlefield."
- The Last Wish (gwent): "Look at the top 2 cards from your deck, then play one and Banish the other."
  -> Tibor Eggebracht: "Immunity. At the end of your turn, Infuse a random enemy unit with "Whenever this unit receives a status, damage self by 1". Whenever this card enters the battlefield, your opponent draws a card. If your opponent has alr"

**B counts stat_changed of unit** | lift 2.1 | 3 games, 107 lines
- Bountiful Harvest (gwent): "Create and play a bronze Scoia'tael Elf, then, depending on the position of the chosen unit, boost the leftmost, a random, or the rightmost unit in your hand by 2."
  -> Farseer: "Deploy: Boost an unboosted unit in your hand by the number of boosted units in your hand."
- Bountiful Harvest (gwent): "Create and play a bronze Scoia'tael Elf, then, depending on the position of the chosen unit, boost the leftmost, a random, or the rightmost unit in your hand by 2."
  -> Hawker Support: "Deploy: Boost a unit in your hand by 1. If that unit was already boosted, boost by 3 instead."

## A does: excess_damage

**B counts damaged** | lift 2.3 | 2 games, 56 lines
- Curse of Wrath (gwent): "Order: Damage an enemy unit by 6. Deathblow: Deal excess damage to adjacent units."
  -> Naval Supremacy: "Create and play a bronze Skellige Ship. While in graveyard, whenever a unit is played, damage it by 1. After 13 damage has been dealt, Banish self."
- Crimson Aristocrat (runeterra): "Play: Deal 1 to an ally and grant it +1|+0 and Overwhelm"
  -> Swain: "Keywords: Fearsome. Nexus Strike: Deal 3 to the enemy Nexus. Level up: You've dealt 14+ non-combat damage."

**B counts damaged of unit** | lift 1.6 | 2 games, 32 lines
- Curse of Wrath (gwent): "Order: Damage an enemy unit by 6. Deathblow: Deal excess damage to adjacent units."
  -> Wild Boar of the Sea: "Deploy (Melee): Damage all damaged enemy units by 1, then damage all enemy units by 1."
- The Scourge (runeterra): "Keywords: Challenger, Overwhelm. When I'm summoned, grant me +1|+0 for each Celestial card you played this game. Attack: Give other allies +2|+2 and Overwhelm this round."
  -> Lord Broadmane: "Keywords: Missing Translation. Play: Deal 2 to an enemy. Your Fast spells, Slow spells, and Skills have "When I damage a Stunned or damaged enemy, kill it.""

**B fires when played** | lift 0.9 | 2 games, 350 lines
- Curse of Wrath (gwent): "Order: Damage an enemy unit by 6. Deathblow: Deal excess damage to adjacent units."
  -> Wild Boar of the Sea: "Deploy (Melee): Damage all damaged enemy units by 1, then damage all enemy units by 1."
- The Scourge (runeterra): "Keywords: Challenger, Overwhelm. When I'm summoned, grant me +1|+0 for each Celestial card you played this game. Attack: Give other allies +2|+2 and Overwhelm this round."
  -> Strong-arm: "Keywords: Plunder. Plunder: Recall ANY follower into your hand."

## A does: damage

**B counts given_keyword** | lift 2.2 | 2 games, 163 lines
- Surrender (gwent): "Remove 2 Armor from all units on a row and damage them by 2."
  -> Armored Drakkar: "At the end of your turn, if Armored Drakkar has no Armor, gain 2 Armor. Exposed: Boost self by 1. Bloodthirst 2: Boost by 2 instead."
- Onslaught (gwent): "Order: Damage an enemy unit by 3. Charges: 2 Whenever an enemy unit becomes damaged, give all Pirates and Ships in your hand 1 Armor. This ability adds 16 provisions to your deck's provisions limit."
  -> Armored Drakkar: "At the end of your turn, if Armored Drakkar has no Armor, gain 2 Armor. Exposed: Boost self by 1. Bloodthirst 2: Boost by 2 instead."

**B fires when targeted** | lift 2.1 | 2 games, 73 lines
- Ceremonial Dagger (gwent): "Order: Damage an enemy unit by 3 and give it Bleeding (2)."
  -> Prism Pendant: "Whenever you target an allied unit with a special, give it Vitality equal to the special's provision cost. Whenever you target an enemy unit with a special, give it Bleeding equal to the special's provision cost."
- Basilisk Bloodseeker (runeterra): "Keywords: Overwhelm. Play: Deal 1 to an ally and an enemy 4 times."
  -> Warlord's Palace: "Keywords: Countdown, Landmark. Countdown 8: Create a Relic of Power in hand. When you target allies advance me 1."

**B counts damaged** | lift 1.6 | 3 games, 821 lines
- Drummond Warmonger (gwent): "Deploy: Damage 3 adjacent enemies by 1. Bloodthirst 5: Damage all enemies on a row by 1 instead."
  -> Naval Supremacy: "Create and play a bronze Skellige Ship. While in graveyard, whenever a unit is played, damage it by 1. After 13 damage has been dealt, Banish self."
- Tuirseach Veteran (gwent): "Deploy: Damage self by 3. Berserk 3: Heal self."
  -> Naval Supremacy: "Create and play a bronze Skellige Ship. While in graveyard, whenever a unit is played, damage it by 1. After 13 damage has been dealt, Banish self."

## A does: cant

**B fires when round_end** | lift 1.9 | 2 games, 883 lines
- Kalista (level 2) (runeterra): "Keywords: Fearsome. Each round, the first time I attack revive an attacking Ephemeral copy of the strongest dead allied follower. This round, we're bonded and it takes damage for me."
  -> Gnar: "Keywords: Quick Attack. Strike: Create a Pokey Stick in hand or, if you have one, reduce its cost by 2. Level up: Round End: You've damaged the enemy Nexus this round."
- Divine Judgment (runeterra): "Give an ally "I can't take damage or die" this round. Give all allies +1|+0 this round."
  -> Arrel the Tracker: "Round End: If you played a spell on me this round, I strike the weakest enemy."

**B fires when played** | lift 1.5 | 5 games, 837 lines
- Flash Salmon (faeria): "Divine, Flying, Haste, Charge 2 Can't harvest faeria. At the end of your turn, destroy this creature and draw a card."
  -> Radiance, Imperial Airship: "Flying, Dash 3 Radiance's faeria cost equals your Life. Gift - Gain 1 Life for each card in your hand."
- Garrison (gwent): "Resilience. Deploy: Spawn and play a base copy of a bronze Soldier from your starting deck. Order: Boost an allied Soldier and all its copies by 1 and give them 1 Armor."
  -> Farseer: "Deploy: Boost an unboosted unit in your hand by the number of boosted units in your hand."

## A does: summon

**B counts damaged of unit** | lift 1.8 | 2 games, 67 lines
- Svalblod (gwent): "Deploy: Damage all units by 1. Whenever a Bear Abomination enters your side of the battlefield, repeat the Deploy ability. The first time you deal 8 damage to units each turn, Spawn Svalblod Fanatic on this row."
  -> Ulfhedinn: "Deploy: Damage an enemy unit by half its power. Bloodthirst 3: Damage an enemy unit and units adjacent to it by half their power instead."
- Svalblod (gwent): "Deploy: Damage all units by 1. Whenever a Bear Abomination enters your side of the battlefield, repeat the Deploy ability. The first time you deal 8 damage to units each turn, Spawn Svalblod Fanatic on this row."
  -> Dire Bear: "Units on this row and the opposite row can't be boosted. Berserk 7: Affects only the opposite row."

**B counts discarded of card** | lift 1.5 | 2 games, 90 lines
- Zed (runeterra): "Keywords: Quick Attack. Attack: Summon an attacking Living Shadow with my stats. Level up: I've seen myself or allied Living Shadows strike the enemy Nexus twice."
  -> Sion: "Keywords: Overwhelm. When I'm discarded, grant your strongest ally Overwhelm and place me into your deck. I have +1|+0 for each card you've discarded this game (Max +7|+0). Level up: You've discarded or summoned 35+ Powe"
- Braum (runeterra): "Keywords: Challenger, Regeneration. The first time I survive damage, summon a Mighty Poro. Level up: I've survived 10+ total damage."
  -> Sion: "Keywords: Overwhelm. When I'm discarded, grant your strongest ally Overwhelm and place me into your deck. I have +1|+0 for each card you've discarded this game (Max +7|+0). Level up: You've discarded or summoned 35+ Powe"

**B counts played of card** | lift 1.2 | 2 games, 21 lines
- Vaults of Helia (runeterra): "Keywords: Landmark. Round Start: If you can, kill your most expensive ally to summon an ally from your deck that costs 1 more."
  -> The Immortal Fire: "Keywords: Elusive. When I'm summoned, grant me +1|+0 for each Celestial card you played this game. The first time I would die, fully heal me instead."
- Warmother's Call (runeterra): "Summon the top ally from your deck now and EACH Round Start."
  -> Subpurrsible: "Keywords: Elusive. When I'm summoned, draw 1. Then, if you've played at least 10 other new cards this game, grant me +4|+0."

## A does: give_keyword

**B counts killed of unit** | lift 1.8 | 2 games, 23 lines
- Laurent Duelist (runeterra): "Play: Grant Challenger to an ally in hand."
  -> Kindred: "Keywords: Quick Attack. Each round, the first time you slay a unit, I mark the weakest enemy. Round End: Kill units with my mark. Level up: I've seen you slay 2+ units with my mark."
- Roiling Sands (runeterra): "Keywords: Landmark. When an enemy is summoned, destroy me to grant it Vulnerable."
  -> Kindred: "Keywords: Quick Attack. Each round, the first time you slay a unit, I mark the weakest enemy. Round End: Kill units with my mark. Level up: I've seen you slay 2+ units with my mark."

**B fires when turn_start** | lift 1.8 | 3 games, 28 lines
- Majinata, Spirit of Everlife (faeria): "Protection, Divine Gift - A friendly creature swallows Majinata. Give it +5/+5, Flying and Charge 2."
  -> Devouring Plant: "Taunt Production - Deal 2 damage to all adjacent enemy creatures."
- Spirit Spice (faeria): "Give a creature +3/+3, Charge 3, and Flying. Costs 3 faeria less for each friendly creature that died this turn."
  -> Devouring Plant: "Taunt Production - Deal 2 damage to all adjacent enemy creatures."

**B fires when strikes_nexus** | lift 1.8 | 2 games, 1171 lines
- Spirit Spice (faeria): "Give a creature +3/+3, Charge 3, and Flying. Costs 3 faeria less for each friendly creature that died this turn."
  -> Flame Thrower: "Ranged Attack Whenever this creature attacks a god, deal 1 damage to all enemy creatures."
- Scavenged Camocloaker (runeterra): "Grant an ally Elusive and "Nexus Strike: Draw 1.""
  -> Teemo: "Keywords: Elusive. Nexus Strike: Plant 5 Poison Puffcaps on random cards in the enemy deck. Level up: You've planted 15+ Poison Puffcaps."

## A does: first_strike

**B fires when strikes** | lift 1.8 | 2 games, 36 lines
- Flurry of Fists (runeterra): "Grant an ally +1|+0 and Quick Attack. If it already has it, grant it Double Attack instead."
  -> Akshan: "Keywords: Quick Attack. When I'm summoned or strike: Summon a Warlord's Palace or advance it 1 round. Level up: Warlord's Palace has finished its Countdown. When I level up, summon a Warlord's Hoard."
- Flurry of Fists (runeterra): "Grant an ally +1|+0 and Quick Attack. If it already has it, grant it Double Attack instead."
  -> Katarina (level 2): "Keywords: Quick Attack. When I'm summoned, Rally and create a Fleeting Blade's Edge in hand. It costs 0. Strike: Recall me."

## A does: keyword_action

**B counts keyword_used** | lift 1.6 | 2 games, 84 lines
- Lord Riptide (gwent): "Deploy (Melee): Clash with the highest-power enemy unit. Might: At the end of your turn, while in hand, gain 1 Armor."
  -> Call of the Depths: "After Dagon has been worshipped 4 times, Spawn Dagon: Promised on your Melee row and Banish self."
- Vial of Forbidden Knowledge: Unsealed (gwent): "Doomed. Zeal. Order: Look at your opponent's starting deck. Cooldown: 1"
  -> Call of the Depths: "After Dagon has been worshipped 4 times, Spawn Dagon: Promised on your Melee row and Banish self."

**B counts dies of unit** | lift 1.2 | 2 games, 95 lines
- The Slaughter Docks (runeterra): "Keywords: Landmark. Round Start: Toss 1. If you are Deep, destroy me to summon a random Sea Monster."
  -> Maokai: "Each round, the first time you summon another ally, Toss 2 and summon a Sapling. Level up: Your units have died or your cards have been Tossed 25+ times."
- Undergrowth (runeterra): "Toss 3. Drain 2 from a unit."
  -> Maokai: "Each round, the first time you summon another ally, Toss 2 and summon a Sapling. Level up: Your units have died or your cards have been Tossed 25+ times."

**B counts given_keyword of unit** | lift 1.1 | 2 games, 41 lines
- The Family Reunion (runeterra): "Keywords: Landmark. I: Grant a unit Gloom. II: Grant an ally Impact. III: Boost 2 units."
  -> Lux: Illuminated: "Keywords: Spirit, Support. Support: Grant my supported ally Spirit and give me Barrier this round. Level up: Allies have attacked with or have gained while attacking 20+ total positive keywords."
- The Family Reunion (runeterra): "Keywords: Landmark. I: Grant a unit Gloom. II: Grant an ally Impact. III: Boost 2 units."
  -> Legion General: "Keywords: Fearsome. When I'm summoned, grant me +1|+1 for each unit you've Stunned or Recalled this game."

