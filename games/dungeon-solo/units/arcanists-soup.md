# arcanists soup: what is special to this faction

Concepts: spell_power, draw, cost_reduction, generate_cards, repeat_trigger, aoe_damage, copy, free_play, high_cost, return_from_board, junk_cards, multi_target_attack, bounce_enemy, silence
Three Bases: d47c5fded2c7
Cards: 3420 cards of the library carry these concepts. Lines: the library's card-to-card lines between two of them.
Each group: card A does something; card B reacts. Lift 2.0 = twice as common among these cards as among all lines. Only reactions seen in at least 2 games and 20 lines.

## A does: copy

**B fires when drawn** | lift 4.2 | 2 games, 30 lines
- Shimmering Mirage (runeterra): "Keywords: Burst. Summon an exact copy of an ally. It's Ephemeral. Draw 1."
  -> Chemtech Drake: "When you play a spell, draw 1. When you draw while you have a full hand, deal 1 to the enemy Nexus."
- Blood for Blood (runeterra): "Deal 1 to an allied follower. If it survives, create a copy of it in hand."
  -> Chemtech Drake: "When you play a spell, draw 1. When you draw while you have a full hand, deal 1 to the enemy Nexus."

**B fires when created** | lift 4.1 | 4 games, 175 lines
- Hen Gaidth Sword (gwent): "Echo. Damage an enemy unit by 5, then Spawn and play a base copy of the stored unit and give it Doomed. Deathblow: Banish the unit and store its soul in the Hen Gaidth Sword."
  -> Ignatius Hale: "At the start of the game, or when Spawned, set own power to 1. While in hand, deck, or on the battlefield, whenever an enemy unit with a Bounty is destroyed, Heal self by its base power."
- Stalking Shadows (runeterra): "Pick a follower from the top 4 cards in your deck. Draw it, place the rest into your deck, then create an exact Ephemeral copy in hand."
  -> Hextech Anomaly: "When you draw or create me in hand or each Round Start: while I'm in hand, transform me into a random 6+ cost spell."

**B counts created** | lift 3.9 | 2 games, 421 lines
- Arachas Queen (gwent): "Deploy: Consume an allied unit. Order: Spawn and play Arachas Nest. Deathwish: Spawn a base copy of the Consumed unit on this row."
  -> Dagon: Risen: "Doomed. At the end of your turn, increase the Counter by 1. Deathwish: Trigger abilities up to the Counter's value: 1 - Summon the lowest-power bronze Deathwish unit from your graveyard to this row. 2 - Boost all allied "
- Hen Gaidth Sword (gwent): "Echo. Damage an enemy unit by 5, then Spawn and play a base copy of the stored unit and give it Doomed. Deathblow: Banish the unit and store its soul in the Hen Gaidth Sword."
  -> Dagon: Risen: "Doomed. At the end of your turn, increase the Counter by 1. Deathwish: Trigger abilities up to the Counter's value: 1 - Summon the lowest-power bronze Deathwish unit from your graveyard to this row. 2 - Boost all allied "

## A does: create

**B does cost_change** | lift 4.2 | 2 games, 46 lines
- Aurelion Sol (runeterra): "Keywords: Fury, SpellShield. Play: Invoke a Celestial card that costs 7 or more. Round Start: Create a random Celestial card in hand. Level up: Round End: Your allies have 20+ total Power."
  -> The Skies Descend: "I cost 2 less for each Dragon or Celestial ally you have. Deal 15 to all enemies."
- Eclipse Dragon (runeterra): "Keywords: Fury. Daybreak: The next Dragon or Celestial unit you play costs 2 less. Nightfall: Create a random Dragon and Celestial follower in hand."
  -> The Skies Descend: "I cost 2 less for each Dragon or Celestial ally you have. Deal 15 to all enemies."

**B fires when dies** | lift 4.2 | 2 games, 51 lines
- Elf and Onion Soup (gwent): "Destroy 2 allied units of the same border color, then Create and play a unit of the same color from your faction or neutrals."
  -> Dagon: Risen: "Doomed. At the end of your turn, increase the Counter by 1. Deathwish: Trigger abilities up to the Counter's value: 1 - Summon the lowest-power bronze Deathwish unit from your graveyard to this row. 2 - Boost all allied "
- Elf and Onion Soup (gwent): "Destroy 2 allied units of the same border color, then Create and play a unit of the same color from your faction or neutrals."
  -> Arachas Queen: "Deploy: Consume an allied unit. Order: Spawn and play Arachas Nest. Deathwish: Spawn a base copy of the Consumed unit on this row."

**B fires when created** | lift 4.2 | 4 games, 751 lines
- Gascon: Iron Falcon (gwent): "Deploy: Create and play a bronze Neutral Bandit unit."
  -> Fallen Knight: "Veil. Intimidate. Whenever you Spawn a unit on your side of the battlefield, boost self by 1 for each unit Spawned."
- Desert Treasure (gwent): "Doomed. Zeal. Order: Spawn and play a random legendary unit from any faction."
  -> Fallen Knight: "Veil. Intimidate. Whenever you Spawn a unit on your side of the battlefield, boost self by 1 for each unit Spawned."

## A does: keyword_action

**B does cost_change** | lift 4.2 | 2 games, 39 lines
- Aurelion Sol (runeterra): "Keywords: Fury, SpellShield. Play: Invoke a Celestial card that costs 7 or more. Round Start: Create a random Celestial card in hand. Level up: Round End: Your allies have 20+ total Power."
  -> The Skies Descend: "I cost 2 less for each Dragon or Celestial ally you have. Deal 15 to all enemies."
- Aurelion Sol (level 2) (runeterra): "Keywords: Fury, SpellShield, Missing Translation. Play: Invoke a Celestial card that costs 7 or more. Round Start: Create a random Celestial card in hand. Your Celestial cards cost 0."
  -> The Skies Descend: "I cost 2 less for each Dragon or Celestial ally you have. Deal 15 to all enemies."

**B counts dies of unit** | lift 2.4 | 2 games, 156 lines
- God-Willow Seedling (runeterra): "Keywords: Landmark, Countdown. Play: Recall an ally to summon an Ephemeral copy of it. Countdown 3: Summon another Ephemeral copy of it."
  -> Rhasa the Sunderer: "Keywords: Fearsome. Play: Kill the 2 weakest enemies if an ally died this round."
- Go Get It (runeterra): "Recall an ally to summon an exact Ephemeral copy in its place. Reduce its cost to 0 this round."
  -> Rhasa the Sunderer: "Keywords: Fearsome. Play: Kill the 2 weakest enemies if an ally died this round."

**B fires when played** | lift 2.2 | 3 games, 4245 lines
- Buried Sun Disc (runeterra): "Keywords: Countdown, Landmark. Start of Game: Summon 1 of me from your deck if it's all Shuriman. Countdown 25: Restore the Sun Disc. I advance 9 rounds for each time an Ascended ally has leveled up this game."
  -> The Absolver: "Give an ally +2|+1 this round. If you have leveled a champion this game, create a The Absolver's Return in hand."
- God-Willow Seedling (runeterra): "Keywords: Landmark, Countdown. Play: Recall an ally to summon an Ephemeral copy of it. Countdown 3: Summon another Ephemeral copy of it."
  -> Rhasa the Sunderer: "Keywords: Fearsome. Play: Kill the 2 weakest enemies if an ally died this round."

## A does: play_card

**B counts given_keyword of keyword** | lift 4.0 | 2 games, 26 lines
- The Last Wish (gwent): "Look at the top 2 cards from your deck, then play one and Banish the other."
  -> Eredin Bréacc Glas: "Deploy: Spawn Frost on an enemy row for 2 turns. Dominance: Increase the damage dealt by Frost by 1"
- Decoy (gwent): "Shuffle an allied unit on the battlefield into your deck, then play the top unit from your deck."
  -> Eredin Bréacc Glas: "Deploy: Spawn Frost on an enemy row for 2 turns. Dominance: Increase the damage dealt by Frost by 1"

**B counts discarded of unit** | lift 3.8 | 2 games, 26 lines
- The Last Wish (gwent): "Look at the top 2 cards from your deck, then play one and Banish the other."
  -> Imlerith: "Deploy (Melee): Draw a card, then Discard a card. If the Discarded card was a unit, boost self by its power."
- Decoy (gwent): "Shuffle an allied unit on the battlefield into your deck, then play the top unit from your deck."
  -> Imlerith: "Deploy (Melee): Draw a card, then Discard a card. If the Discarded card was a unit, boost self by its power."

**B counts played** | lift 3.4 | 2 games, 78 lines
- Sentinel's Hoard (runeterra): "Keywords: Fleeting, Focus. Play a The Absolver's Resurrection, a Fount of Power, or a Shield of the Sentinels."
  -> Samira (level 2): "Keywords: Quick Attack, Plunder. Plunder or strike: Create a Flair in hand if you don't already have one. When you play 6 cards, Rally. Resets when you start a round with the attack token."
- Sentinel's Hoard (runeterra): "Keywords: Fleeting, Focus. Play a The Absolver's Resurrection, a Fount of Power, or a Shield of the Sentinels."
  -> Aphelios (level 2): "Keywords: Quick Attack, Missing Translation. Nightfall: Pick a Moon Weapon to create in hand. Each round, the first time you play 2 other cards or Round Start: Create the Phased Moon Weapon in hand if you don't already h"

## A does: repeat

**B counts given_keyword of keyword** | lift 4.0 | 2 games, 57 lines
- Syanna (gwent): "Order: Repeat the Deploy ability of the next unit you play during this turn."
  -> Eredin Bréacc Glas: "Deploy: Spawn Frost on an enemy row for 2 turns. Dominance: Increase the damage dealt by Frost by 1"

**B counts given_keyword of unit** | lift 3.7 | 3 games, 68 lines
- Syanna (gwent): "Order: Repeat the Deploy ability of the next unit you play during this turn."
  -> Artaud Terranova: "Assimilate. Deploy: Spawn and play a base copy of any non-Disloyal unit you gave Spying to during this game, excluding self."
- Syanna (gwent): "Order: Repeat the Deploy ability of the next unit you play during this turn."
  -> The Brute: "Profit 0. Deploy: Boost self by boost. The boost is equal to the base power of the highest-power enemy unit with a Bounty you destroyed this game. Whenever you place a Bounty on an enemy unit, increase the Profit by 1."

**B fires when played** | lift 2.0 | 5 games, 1287 lines
- Syanna (gwent): "Order: Repeat the Deploy ability of the next unit you play during this turn."
  -> Land of a Thousand Fables: "Resilience. Deploy: Play a special card from your deck. Order: Transform a special card in your hand into a random unit of the same provision cost from the same faction."
- Syanna (gwent): "Order: Repeat the Deploy ability of the next unit you play during this turn."
  -> Lady of the Lake: "Deploy: Play an Echo card from your deck."

## A does: return_to_hand

**B fires when leaves_play** | lift 3.9 | 2 games, 182 lines
- Bjorn Stormursson (gwent): "Veteran. Deploy: Clash with an enemy unit. Order (Bloodthirst 2): Discard a card, then move self back to your hand."
  -> Tyr: Master of An Skellig: "Doomed. Deploy: Move a bronze non-Neutral unit from your graveyard to your hand, then Discard a card. The first time a bronze unit leaves your graveyard each allied turn, boost it by its base power."
- Recall (runeterra): "Recall an ally."
  -> Rainbowfish (created): "Keywords: Elusive, Attach. Attach me to an ally to give it my stats and keywords while I'm Attached. When that ally leaves play, Recall me."

**B counts played of card** | lift 3.3 | 2 games, 34 lines
- Defiant Dance (runeterra): "Recall a unit. Blade Dance 1."
  -> Subpurrsible: "Keywords: Elusive. When I'm summoned, draw 1. Then, if you've played at least 10 other new cards this game, grant me +4|+0."
- Defiant Dance (runeterra): "Recall a unit. Blade Dance 1."
  -> The Scourge: "Keywords: Challenger, Overwhelm. When I'm summoned, grant me +1|+0 for each Celestial card you played this game. Attack: Give other allies +2|+2 and Overwhelm this round."

**B fires when recalled** | lift 1.8 | 2 games, 135 lines
- Recall (runeterra): "Recall an ally."
  -> Dancing Droplet: "Keywords: Elusive. When I'm Recalled, draw 1."
- Recall (runeterra): "Recall an ally."
  -> Tail-Cloak Matriarch: "Each round, the first time you Recall a follower, summon an exact Ephemeral copy of it."

## A does: increase_effect

**B fires when played** | lift 3.8 | 5 games, 263 lines
- Runemage (gwent): "Deploy: For the rest of the game, your Create effects show you 5 options instead of 3. Create and play a Runestone."
  -> Ragh Nar Roog: "Doomed. Scenario: Progress whenever you play a gold unit. Prologue: Spawn Cataclysm on both enemy rows for 2 turns. Chapter 1: Damage an enemy unit by 5. Chapter 2: Spawn and play Clear Skies."
- Runemage (gwent): "Deploy: For the rest of the game, your Create effects show you 5 options instead of 3. Create and play a Runestone."
  -> Dagon: Promised: "Doomed. Deploy: Infuse 5 units in your deck with "Deathwish: Boost the lowest-power allied unit by 2 and worship Dagon" and Spawn Call of the Depths in your graveyard. Order: Consume an allied unit. Whenever you play a D"

## A does: draw

**B counts drawn** | lift 3.0 | 2 games, 1528 lines
- Protective Broodfather (runeterra): "Keywords: Fury. Attack: Draw a unit. If it's a Dragon, summon it attacking."
  -> Nilah: "Keywords: Brash. Attack: Create a Slipstream in the top 6 cards of your deck. Level up: You've drawn 15+ cards."
- King Jarvan III (runeterra): "Keywords: Tough. When I'm summoned, draw Jarvan IV. If he's already in play, instead give allies Challenger and Scout this round."
  -> Nilah: "Keywords: Brash. Attack: Create a Slipstream in the top 6 cards of your deck. Level up: You've drawn 15+ cards."

## A does: damage

**B counts created** | lift 2.6 | 2 games, 44 lines
- Forktail (gwent): "Deploy: Damage all other units by 1."
  -> Dagon: Risen: "Doomed. At the end of your turn, increase the Counter by 1. Deathwish: Trigger abilities up to the Counter's value: 1 - Summon the lowest-power bronze Deathwish unit from your graveyard to this row. 2 - Boost all allied "
- Forktail (gwent): "Deploy: Damage all other units by 1."
  -> Arachas Queen: "Deploy: Consume an allied unit. Order: Spawn and play Arachas Nest. Deathwish: Spawn a base copy of the Consumed unit on this row."

**B counts given_keyword of unit** | lift 2.0 | 2 games, 461 lines
- Tavern Brawl (gwent): "Force an enemy unit to Duel an adjacent unit."
  -> The Brute: "Profit 0. Deploy: Boost self by boost. The boost is equal to the base power of the highest-power enemy unit with a Bounty you destroyed this game. Whenever you place a Bounty on an enemy unit, increase the Profit by 1."
- Tavern Brawl (gwent): "Force an enemy unit to Duel an adjacent unit."
  -> Blood Money: "Order: Damage an enemy unit by 6, then gain Coins equal to any excess damage dealt. Whenever an enemy unit with Bounty is destroyed, increase the damage by 1. If the Order is used up, refresh it and set its damage to 1 i"

**B counts nexus_damaged of player** | lift 1.2 | 4 games, 2748 lines
- Seifer's Wrath (faeria): "Deal 2 damage to a creature. If it dies, deal 2 damage to its controller."
  -> Volcanic Colossus: "Ranged Attack Costs 1 faeria less for each turn you dealt damage to your opponent this game. (minimum cost: 5 faeria)."
- Seifer's Wrath (faeria): "Deal 2 damage to a creature. If it dies, deal 2 damage to its controller."
  -> Radiance, Imperial Airship: "Flying, Dash 3 Radiance's faeria cost equals your Life. Gift - Gain 1 Life for each card in your hand."

## A does: obliterate

**B fires when leaves_play** | lift 2.1 | 2 games, 99 lines
- Harald an Craite (gwent): "Deploy: Play a bronze Warrior from your graveyard, give it Doomed and damage self by 2. At the start of the round, while in hand or deck, evolve."
  -> Tyr: Master of An Skellig: "Doomed. Deploy: Move a bronze non-Neutral unit from your graveyard to your hand, then Discard a card. The first time a bronze unit leaves your graveyard each allied turn, boost it by its base power."
- Salvage (runeterra): "Toss 2. Draw 2."
  -> Rainbowfish (created): "Keywords: Elusive, Attach. Attach me to an ally to give it my stats and keywords while I'm Attached. When that ally leaves play, Recall me."

