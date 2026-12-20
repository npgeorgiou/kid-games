# legion soup: what is special to this faction

Concepts: summon, temporary_buff, attack_gain, buff, damage_reduction, fight_enemy, level_up, merge_attach, sacrifice, stat_multiply, attack_now, friendly_fire, ping, excess_damage
Three Bases: d47c5fded2c7
Cards: 3882 cards of the library carry these concepts. Lines: the library's card-to-card lines between two of them.
Each group: card A does something; card B reacts. Lift 2.0 = twice as common among these cards as among all lines. Only reactions seen in at least 2 games and 20 lines.

## A does: summon

**B counts given_keyword** | lift 2.3 | 3 games, 22 lines
- Summoning Circle (gwent): "Resilience. Deploy: Look at the units in your deck in order from top to bottom, then choose a unit from your deck and set the Counter equal to that unit's provision cost. Before the end of your turn, remove a Counter fro"
  -> Cow Carcass: "Doomed. Disloyal. At the end of your turn, Poison adjacent units and destroy self."
- Vaults of Helia (runeterra): "Keywords: Landmark. Round Start: If you can, kill your most expensive ally to summon an ally from your deck that costs 1 more."
  -> Duskrider: "Keywords: Fearsome. Nightfall: Grant me +1|+0 for each time we've activated Nightfall this game."

**B counts discarded of card** | lift 2.2 | 2 games, 205 lines
- Sandcrafter (runeterra): "Attack: Summon an attacking Sand Soldier."
  -> Sion: "Keywords: Overwhelm. When I'm discarded, grant your strongest ally Overwhelm and place me into your deck. I have +1|+0 for each card you've discarded this game (Max +7|+0). Level up: You've discarded or summoned 35+ Powe"
- Zed (runeterra): "Keywords: Quick Attack. Attack: Summon an attacking Living Shadow with my stats. Level up: I've seen myself or allied Living Shadows strike the enemy Nexus twice."
  -> Sion: "Keywords: Overwhelm. When I'm discarded, grant your strongest ally Overwhelm and place me into your deck. I have +1|+0 for each card you've discarded this game (Max +7|+0). Level up: You've discarded or summoned 35+ Powe"

**B counts played of card** | lift 2.2 | 2 games, 56 lines
- Vaults of Helia (runeterra): "Keywords: Landmark. Round Start: If you can, kill your most expensive ally to summon an ally from your deck that costs 1 more."
  -> The Immortal Fire: "Keywords: Elusive. When I'm summoned, grant me +1|+0 for each Celestial card you played this game. The first time I would die, fully heal me instead."
- Gluttony (runeterra): "Kill an ally with Last Breath to summon a follower from your deck that costs 1 more."
  -> Tenor of Terror: "Keywords: Impact. When I'm summoned, if you've played a created card or killed a unit with a spell this game, summon a Bass of Burden."

## A does: stat_change

**B counts created of unit** | lift 2.3 | 2 games, 59 lines
- Viraxas: Outcast (gwent): "Formation. Order: Reset an allied non-Neutral unit's Order ability and give it Zeal. Devotion: At the start of the round, while in hand or deck, evolve."
  -> King Foltest: "The first time a bronze non-Neutral unit on your side of the battlefield is boosted each turn, Spawn a base copy of it at the bottom of your deck. Devotion: Also boost the Spawned copy by 1. At the end of your turn, boos"
- Kerack Marine (gwent): "Zeal. Order: Boost an allied unit by 2. Devotion: Boost by 4 instead."
  -> King Foltest: "The first time a bronze non-Neutral unit on your side of the battlefield is boosted each turn, Spawn a base copy of it at the bottom of your deck. Devotion: Also boost the Spawned copy by 1. At the end of your turn, boos"

**B fires when recalled** | lift 2.3 | 2 games, 254 lines
- Decisive Maneuver (runeterra): "Stun an enemy. Give all allies +2|+0 this round."
  -> Yasuo (level 2): "Keywords: Quick Attack. When you Stun or Recall an enemy, I strike it."
- Shield Vault (runeterra): "Grant an ally +1|+1 and Stun an enemy."
  -> Yasuo (level 2): "Keywords: Quick Attack. When you Stun or Recall an enemy, I strike it."

**B fires when given_keyword** | lift 2.2 | 2 games, 276 lines
- Voymir (gwent): "Deploy: Boost an allied unit and all its copies by 1 and give them 1 Armor."
  -> Redanian Secret Service: "Zeal. Order: Purify an allied unit. If you do not control Redanian Secret Service, when an allied unit gains a status, Summon self from your deck to its row."
- Shroud of Darkness (runeterra): "The next time you summon an ally this round, give it +1|+0 and SpellShield this round."
  -> Void Abomination: "Keywords: Evolve. When I'm summoned, grant me all positive keywords allies have had this game. When an ally has a new positive keyword, grant it to me."

## A does: attach

**B fires when equipped** | lift 2.3 | 2 games, 139 lines
- Captain Indari (runeterra): "Keywords: Plunder. When I'm summoned, I Improvise. Plunder: Forge other allies."
  -> Innovative Blacksmith: "When I'm summoned, I Improvise. Each round, the first time you Forge or Equip an ally, heal your Nexus 1."
- Piltovan Castaway (runeterra): "Keywords: Attune. When I'm summoned, I Improvise."
  -> Shady Spectacles: "Keywords: Equipment. Pick an allied follower. Transform my bearer into an exact copy of it while I'm equipped."

## A does: copy_keywords

**B fires when given_keyword** | lift 2.3 | 3 games, 33 lines
- Van Moorlehem Servant (gwent): "Deploy: Copy all statuses (excluding Infused) from an enemy unit to another enemy unit. Boost self by the number of status copied that way."
  -> Deithwen Arbalest: "Whenever an enemy unit gains a status during your turn, damage it by 1. Counter: 6"
- Sharesies (runeterra): "Give an ally with an attachment the stats and keywords of its attachment this round and move the attachment to another ally."
  -> Void Abomination: "Keywords: Evolve. When I'm summoned, grant me all positive keywords allies have had this game. When an ally has a new positive keyword, grant it to me."

**B fires when summoned** | lift 2.3 | 2 games, 33 lines
- Sharesies (runeterra): "Give an ally with an attachment the stats and keywords of its attachment this round and move the attachment to another ally."
  -> Legion General: "Keywords: Fearsome. When I'm summoned, grant me +1|+1 for each unit you've Stunned or Recalled this game."
- Hive Herald (runeterra): "Keywords: Evolve. Play: Grant a unit and me each other's positive keywords."
  -> Legion General: "Keywords: Fearsome. When I'm summoned, grant me +1|+1 for each unit you've Stunned or Recalled this game."

**B counts given_keyword of unit** | lift 2.1 | 2 games, 72 lines
- Sharesies (runeterra): "Give an ally with an attachment the stats and keywords of its attachment this round and move the attachment to another ally."
  -> Lux: Illuminated: "Keywords: Spirit, Support. Support: Grant my supported ally Spirit and give me Barrier this round. Level up: Allies have attacked with or have gained while attacking 20+ total positive keywords."
- Sharesies (runeterra): "Give an ally with an attachment the stats and keywords of its attachment this round and move the attachment to another ally."
  -> Legion General: "Keywords: Fearsome. When I'm summoned, grant me +1|+1 for each unit you've Stunned or Recalled this game."

## A does: excess_damage

**B counts damaged** | lift 2.3 | 2 games, 81 lines
- Curse of Wrath (gwent): "Order: Damage an enemy unit by 6. Deathblow: Deal excess damage to adjacent units."
  -> Naval Supremacy: "Create and play a bronze Skellige Ship. While in graveyard, whenever a unit is played, damage it by 1. After 13 damage has been dealt, Banish self."
- Crimson Aristocrat (runeterra): "Play: Deal 1 to an ally and grant it +1|+0 and Overwhelm"
  -> Swain: "Keywords: Fearsome. Nexus Strike: Deal 3 to the enemy Nexus. Level up: You've dealt 14+ non-combat damage."

**B fires when damaged** | lift 2.2 | 2 games, 41 lines
- Curse of Wrath (gwent): "Order: Damage an enemy unit by 6. Deathblow: Deal excess damage to adjacent units."
  -> Dagur Two Blades: "Melee: Whenever an enemy unit takes damage, boost self by 1."
- The Sea's Voice (runeterra): "Attack: Spawn 1 and give your strongest Tentacle Overwhelm this round."
  -> Lord Broadmane: "Keywords: Missing Translation. Play: Deal 2 to an enemy. Your Fast spells, Slow spells, and Skills have "When I damage a Stunned or damaged enemy, kill it.""

**B counts damaged of unit** | lift 1.8 | 2 games, 53 lines
- Curse of Wrath (gwent): "Order: Damage an enemy unit by 6. Deathblow: Deal excess damage to adjacent units."
  -> Ulfhedinn: "Deploy: Damage an enemy unit by half its power. Bloodthirst 3: Damage an enemy unit and units adjacent to it by half their power instead."
- The Sea's Voice (runeterra): "Attack: Spawn 1 and give your strongest Tentacle Overwhelm this round."
  -> Lord Broadmane: "Keywords: Missing Translation. Play: Deal 2 to an enemy. Your Fast spells, Slow spells, and Skills have "When I damage a Stunned or damaged enemy, kill it.""

## A does: strike

**B counts damaged** | lift 2.3 | 2 games, 347 lines
- Dragon's Rage (created) (runeterra): "Keywords: Skill. An ally kicks an enemy into the enemy Nexus, striking both. If the enemy survives, Recall it."
  -> Swain: "Keywords: Fearsome. Nexus Strike: Deal 3 to the enemy Nexus. Level up: You've dealt 14+ non-combat damage."
- Despair (runeterra): "Pick a unit to strike your Nexus, then kill it."
  -> Swain: "Keywords: Fearsome. Nexus Strike: Deal 3 to the enemy Nexus. Level up: You've dealt 14+ non-combat damage."

**B fires when survives_damage** | lift 1.8 | 2 games, 159 lines
- Eternal Gladiator (runeterra): "Keywords: Barrier. When I'm summoned, draw 1. Round End: The Strongest enemy and I strike each other."
  -> Lord Eldred, Mageseeker Leader: "Keywords: Tough, Missing Translation. Other allies and your Nexus have Tough. When an ally survives damage, grant it +1|+1."
- Eternal Gladiator (runeterra): "Keywords: Barrier. When I'm summoned, draw 1. Round End: The Strongest enemy and I strike each other."
  -> Legion Veteran: "When another ally survives damage, grant it +1|+0."

**B fires when strikes** | lift 1.6 | 2 games, 917 lines
- Dragon's Rage (created) (runeterra): "Keywords: Skill. An ally kicks an enemy into the enemy Nexus, striking both. If the enemy survives, Recall it."
  -> Ahri: "Keywords: Quick Attack. Attack: The first time I attack strike, swap me with the ally to my right, then Recall it. Level up: You've Recalled 5+ units."
- Desert Duel (runeterra): "Give an enemy -2|-0 this round. An ally and that enemy strike each other."
  -> Akshan: "Keywords: Quick Attack. When I'm summoned or strike: Summon a Warlord's Palace or advance it 1 round. Level up: Warlord's Palace has finished its Countdown. When I level up, summon a Warlord's Hoard."

## A does: give_ability

**B fires when given_keyword** | lift 2.1 | 2 games, 66 lines
- Bronwen the Bold (gwent): "Immunity. Order (Grace 5): Infuse an allied unit with "Whenever this unit receives a boost from other abilities, boost self by the same amount"."
  -> Redanian Secret Service: "Zeal. Order: Purify an allied unit. If you do not control Redanian Secret Service, when an allied unit gains a status, Summon self from your deck to its row."
- The Undying (runeterra): "Keywords: Can't Block, Last Breath. Last Breath: Revive me at the next Round Start and grant me +1|+1 for each time I've died."
  -> Fae Bladetwirler: "Keywords: Quick Attack. When you Stun or Recall a unit, grant me +2|+0."

**B counts given_keyword** | lift 2.1 | 3 games, 189 lines
- Leticia Charbonneau (gwent): "Patience. Order (Ranged): At the end of this turn, the Patience value of allied units is increased by [1] instead."
  -> Royal Inspiration: "Order: Boost an allied unit by 5. If it triggered an allied unit's Grace ability, refresh the Order and reduce the boost by 1. This ability adds 17 provisions to your deck's provisions limit."
- The Undying (runeterra): "Keywords: Can't Block, Last Breath. Last Breath: Revive me at the next Round Start and grant me +1|+1 for each time I've died."
  -> Storm of Blades: "For the rest of the game, when you Blade Dance, summon another attacking Blade. Blade Dance 1."

**B fires when keyword_used** | lift 1.8 | 3 games, 134 lines
- Monkey Genius (faeria): "Taunt Gift - On your opponent's next turn, this gains +2/+2 whenever an enemy creature harvests faeria."
  -> Fugoro, Captain of the Gagana: "Jump Whenever you discover a Treasure, Fugoro gains +3/+3."
- Leticia Charbonneau (gwent): "Patience. Order (Ranged): At the end of this turn, the Patience value of allied units is increased by [1] instead."
  -> Damsel in Distress: "Doomed. Scenario: Progress whenever you play a Knight. Prologue: Summon a bronze Knight from your deck to this row. Chapter 1: Whenever an allied unit triggers Grace, boost its adjacent units by 2. Chapter 2: Spawn and p"

## A does: give_keyword

**B counts stat_changed of unit** | lift 2.1 | 2 games, 22 lines
- Chamber of Renewal (runeterra): "Keywords: Landmark. When you summon a champion, destroy me to grant it +2|+1 and SpellShield."
  -> Aurelion Sol: "Keywords: Fury, SpellShield. Play: Invoke a Celestial card that costs 7 or more. Round Start: Create a random Celestial card in hand. Level up: Round End: Your allies have 20+ total Power."
- Chamber of Renewal (runeterra): "Keywords: Landmark. When you summon a champion, destroy me to grant it +2|+1 and SpellShield."
  -> Vi: "Keywords: Challenger, Tough. While I'm in play or in hand, grant me +1|+0 when you play another card (max +8|+0). Level up: I've struck for 10+ damage in one strike."

**B fires when keyword_used** | lift 2.0 | 2 games, 57 lines
- Aretuza Student (gwent): "Patience (Ranged). Order (Ranged): Boost an allied unit by [0]."
  -> Aretuza Adept: "Whenever an allied unit's Patience is triggered, boost self by 1."
- Ripper's Bay (runeterra): "Keywords: Lurk, Landmark. When allies attack, before activating Lurk, grant the top ally in your deck Lurk and it becomes a Lurker."
  -> Rek'Sai: "Keywords: Lurk. When I Lurk or Attack: Grant Lurker allies everywhere +1|+0. Round End: Place me into your deck. Level up: I've attacked with 10+ Power."

**B fires when killed** | lift 1.8 | 4 games, 206 lines
- Voymir (gwent): "Deploy: Boost an allied unit and all its copies by 1 and give them 1 Armor."
  -> Kaedweni Revenant: "Order: Damage a unit by 1. Deathblow: Spawn a base copy of Kaedweni Revenant on this row."

## A does: kill

**B counts dies** | lift 2.1 | 2 games, 86 lines
- Splinter Soul (runeterra): "Summon an exact copy of an ally. It's Ephemeral and 1|1."
  -> The Undying: "Keywords: Can't Block, Last Breath. Last Breath: Revive me at the next Round Start and grant me +1|+1 for each time I've died."
- Stirred Spirits (runeterra): "Keywords: Support. Support: Grant my supported ally +2|+0 and Ephemeral."
  -> The Undying: "Keywords: Can't Block, Last Breath. Last Breath: Revive me at the next Round Start and grant me +1|+1 for each time I've died."

**B fires when round_end** | lift 1.9 | 2 games, 270 lines
- Splinter Soul (runeterra): "Summon an exact copy of an ally. It's Ephemeral and 1|1."
  -> Wraith of Echoes: "Round End: For each ally that died this round, grant all allied copies of it everywhere +1|+1."
- Splinter Soul (runeterra): "Summon an exact copy of an ally. It's Ephemeral and 1|1."
  -> Dawnspeakers: "Round End: Grant other allies +1|+1 if an ally died this round."

**B fires when leaves_play** | lift 1.5 | 2 games, 354 lines
- Scorch (gwent): "Destroy the highest-power unit. Initiative: Destroy all highest-power units instead."
  -> Tyr: Master of An Skellig: "Doomed. Deploy: Move a bronze non-Neutral unit from your graveyard to your hand, then Discard a card. The first time a bronze unit leaves your graveyard each allied turn, boost it by its base power."
- Splinter Soul (runeterra): "Summon an exact copy of an ally. It's Ephemeral and 1|1."
  -> Rainbowfish (created): "Keywords: Elusive, Attach. Attach me to an ally to give it my stats and keywords while I'm Attached. When that ally leaves play, Recall me."

## A does: negate_damage

**B fires when survives_damage** | lift 1.9 | 3 games, 164 lines
- Gabrian Warden (faeria): "Gift - Give a creature Protection."
  -> Unlikely Hero: "The first time this fights and survives, it gains +3/+3 and Charge 2."
- Petricite Stag (runeterra): "Keywords: Support. Support: I take all damage for my supported ally this round."
  -> Lord Eldred, Mageseeker Leader: "Keywords: Tough, Missing Translation. Other allies and your Nexus have Tough. When an ally survives damage, grant it +1|+1."

