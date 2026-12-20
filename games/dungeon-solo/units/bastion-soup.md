# bastion soup: what is special to this faction

Concepts: defence_gain, taunt, cant_attack, strikes_with_defence, shield, regeneration, forced_movement, stat_gain, placement_rules, stat_loss, self_destruct
Three Bases: d47c5fded2c7
Cards: 3564 cards of the library carry these concepts. Lines: the library's card-to-card lines between two of them.
Each group: card A does something; card B reacts. Lift 2.0 = twice as common among these cards as among all lines. Only reactions seen in at least 2 games and 20 lines.

## A does: stat_change

**B counts healed of unit** | lift 3.1 | 2 games, 440 lines
- Animated Banquet (faeria): "Dash 1 At the end of your turn, a random adjacent friendly creature swallows this and gains +1/+1."
  -> Doomgate, Door to Oblivion: "When Doomgate has 13 Life or more, destroy it and summon Ostregoth in its place. Activate - Sacrifice a creature, draw a card and Doomgate gains +0/+2."
- Garen (runeterra): "Keywords: Regeneration. When I'm summoned, give other allies +1|+1 this round. Level up: I've struck twice."
  -> Galio: "Keywords: Formidable, SpellShield. When I'm summoned, grant other allies +0|+3. Level up: Round End: Your allies have 25+ total Health."

**B fires when killed** | lift 3.0 | 2 games, 321 lines
- Voymir (gwent): "Deploy: Boost an allied unit and all its copies by 1 and give them 1 Armor."
  -> Kaedweni Revenant: "Order: Damage a unit by 1. Deathblow: Spawn a base copy of Kaedweni Revenant on this row."
- Hothead (runeterra): "Attack: Grant the top champion in your deck +1|+1 and a random keyword."
  -> Pyke (level 2): "Keywords: Lurk, Quick Attack. When I Lurk, transform me into Death From Below. When I kill an enemy, I strike the weakest enemy."

**B counts created of unit** | lift 3.0 | 2 games, 58 lines
- Viraxas: Outcast (gwent): "Formation. Order: Reset an allied non-Neutral unit's Order ability and give it Zeal. Devotion: At the start of the round, while in hand or deck, evolve."
  -> King Foltest: "The first time a bronze non-Neutral unit on your side of the battlefield is boosted each turn, Spawn a base copy of it at the bottom of your deck. Devotion: Also boost the Spawned copy by 1. At the end of your turn, boos"
- Kerack Marine (gwent): "Zeal. Order: Boost an allied unit by 2. Devotion: Boost by 4 instead."
  -> King Foltest: "The first time a bronze non-Neutral unit on your side of the battlefield is boosted each turn, Spawn a base copy of it at the bottom of your deck. Devotion: Also boost the Spawned copy by 1. At the end of your turn, boos"

## A does: stat_set

**B counts moves** | lift 2.8 | 2 games, 37 lines
- Gabrian Enchantress (faeria): "Gift - Another creature's Attack becomes equal to its Life."
  -> Bone Collector: "Whenever an adjacent creature dies, this gains +1/+1."
- Mad Kiyan (gwent): "Formation. Order: Damage an enemy unit by the amount Mad Kiyan is boosted. Deathblow: Reset own power."
  -> Lyrian Scytheman: "Deploy: Boost self by 1 for each boosted unit on this row."

**B counts moves of unit** | lift 2.3 | 2 games, 28 lines
- Gabrian Enchantress (faeria): "Gift - Another creature's Attack becomes equal to its Life."
  -> Bone Collector: "Whenever an adjacent creature dies, this gains +1/+1."
- Mad Kiyan (gwent): "Formation. Order: Damage an enemy unit by the amount Mad Kiyan is boosted. Deathblow: Reset own power."
  -> Lyrian Scytheman: "Deploy: Boost self by 1 for each boosted unit on this row."

**B counts damaged of unit** | lift 2.2 | 3 games, 66 lines
- Gabrian Enchantress (faeria): "Gift - Another creature's Attack becomes equal to its Life."
  -> Seedling: "Production - If this has less than 5 Life, it gains +1/+1."
- Mad Kiyan (gwent): "Formation. Order: Damage an enemy unit by the amount Mad Kiyan is boosted. Deathblow: Reset own power."
  -> Ornate Censer: "Boost an allied unit by the amount of damage dealt to enemy units this turn, or damage an enemy unit by the amount of boost given to allied units this turn."

## A does: copy_keywords

**B fires when summoned** | lift 2.6 | 2 games, 28 lines
- Sharesies (runeterra): "Give an ally with an attachment the stats and keywords of its attachment this round and move the attachment to another ally."
  -> Legion General: "Keywords: Fearsome. When I'm summoned, grant me +1|+1 for each unit you've Stunned or Recalled this game."
- Hive Herald (runeterra): "Keywords: Evolve. Play: Grant a unit and me each other's positive keywords."
  -> Legion General: "Keywords: Fearsome. When I'm summoned, grant me +1|+1 for each unit you've Stunned or Recalled this game."

**B fires when given_keyword** | lift 2.5 | 3 games, 27 lines
- Van Moorlehem Servant (gwent): "Deploy: Copy all statuses (excluding Infused) from an enemy unit to another enemy unit. Boost self by the number of status copied that way."
  -> Thirsty Dame: "Whenever an enemy unit receives a status, boost self by 1."
- Sharesies (runeterra): "Give an ally with an attachment the stats and keywords of its attachment this round and move the attachment to another ally."
  -> Void Abomination: "Keywords: Evolve. When I'm summoned, grant me all positive keywords allies have had this game. When an ally has a new positive keyword, grant it to me."

**B counts given_keyword of unit** | lift 2.4 | 2 games, 58 lines
- Sharesies (runeterra): "Give an ally with an attachment the stats and keywords of its attachment this round and move the attachment to another ally."
  -> Lux: Illuminated: "Keywords: Spirit, Support. Support: Grant my supported ally Spirit and give me Barrier this round. Level up: Allies have attacked with or have gained while attacking 20+ total positive keywords."
- Sharesies (runeterra): "Give an ally with an attachment the stats and keywords of its attachment this round and move the attachment to another ally."
  -> Legion General: "Keywords: Fearsome. When I'm summoned, grant me +1|+1 for each unit you've Stunned or Recalled this game."

## A does: give_keyword

**B counts stat_changed of unit** | lift 2.6 | 2 games, 20 lines
- Shamanic Dance (faeria): "Give a creature +0/+4 and Taunt."
  -> Seedling: "Production - If this has less than 5 Life, it gains +1/+1."
- Chamber of Renewal (runeterra): "Keywords: Landmark. When you summon a champion, destroy me to grant it +2|+1 and SpellShield."
  -> Aurelion Sol: "Keywords: Fury, SpellShield. Play: Invoke a Celestial card that costs 7 or more. Round Start: Create a random Celestial card in hand. Level up: Round End: Your allies have 20+ total Power."

**B fires when activated** | lift 2.2 | 2 games, 254 lines
- Morkvarg (gwent): "When this unit enters your graveyard during the round, Summon it to your Melee row and give it Doomed."
  -> Draig Bon-Dhu: "Deploy: Move a bronze Warrior from your deck to your graveyard. Zeal. Order: Trigger the Veteran ability of a unit in your graveyard. Cooldown: 1"
- Lake Guardian: Dawn Aspect (gwent): "Doomed."
  -> Telianyn aep Collen: "Deploy: Shuffle an allied unit with a provision cost of 9 or less into your deck, then play the top Elf with a Deploy ability from your deck. Order: Spawn and play Backup Plan. If this unit is Doomed, damage an enemy uni"

**B fires when strikes_nexus** | lift 2.0 | 2 games, 1467 lines
- Khalim's Training (faeria): "Give a creature +1/+0, Flying and Charge 2."
  -> Flame Thrower: "Ranged Attack Whenever this creature attacks a god, deal 1 damage to all enemy creatures."
- Spirit Spice (faeria): "Give a creature +3/+3, Charge 3, and Flying. Costs 3 faeria less for each friendly creature that died this turn."
  -> Flame Thrower: "Ranged Attack Whenever this creature attacks a god, deal 1 damage to all enemy creatures."

## A does: negate_damage

**B fires when targeted** | lift 2.3 | 2 games, 31 lines
- Armorer's Workshop (gwent): "Boost 3 adjacent units by 2 and give them 2 Armor. If you have an Armorer's Workshop in your graveyard, boost 3 adjacent units by 3 and give them 3 Armor instead."
  -> Prism Pendant: "Whenever you target an allied unit with a special, give it Vitality equal to the special's provision cost. Whenever you target an enemy unit with a special, give it Bleeding equal to the special's provision cost."
- Sacred Protector (runeterra): "Keywords: Missing Translation. Play: Give an ally Barrier this round and draw a Shen. Allies with Barrier have Double Attack."
  -> Warlord's Palace: "Keywords: Countdown, Landmark. Countdown 8: Create a Relic of Power in hand. When you target allies advance me 1."

**B fires when survives_damage** | lift 1.8 | 3 games, 111 lines
- Gabrian Warden (faeria): "Gift - Give a creature Protection."
  -> Unlikely Hero: "The first time this fights and survives, it gains +3/+3 and Charge 2."
- Kalista (level 2) (runeterra): "Keywords: Fearsome. Each round, the first time I attack revive an attacking Ephemeral copy of the strongest dead allied follower. This round, we're bonded and it takes damage for me."
  -> Lord Eldred, Mageseeker Leader: "Keywords: Tough, Missing Translation. Other allies and your Nexus have Tough. When an ally survives damage, grant it +1|+1."

## A does: move

**B counts stat_changed of unit** | lift 2.2 | 2 games, 90 lines
- Kerack City Guard (gwent): "Veil. Order: Move an enemy unit to the other row. At the end of your turn, if the Order is not used, boost self by 1."
  -> Lyrian Scytheman: "Deploy: Boost self by 1 for each boosted unit on this row."
- Siege Ladder (gwent): "Zeal. Order: Move an allied unit to the other row. Crew: Also boost it by 2."
  -> Lyrian Scytheman: "Deploy: Boost self by 1 for each boosted unit on this row."

**B fires when damaged** | lift 2.2 | 2 games, 259 lines
- Whale Harpooner (gwent): "Deploy: Move an enemy unit to the other row, then damage it by the number of units on that row."
  -> Heymaey Protector: "Whenever an adjacent unit takes damage, boost self by 1."
- Kraken (gwent): "Disloyal. Deploy: Move 3 enemy units to this row, damage them by 2 and Spawn Storm for 3 turns on this row. Deathwish: At the end of this turn, Summon self to the opposite row and boost self by the number of unique allie"
  -> Heymaey Protector: "Whenever an adjacent unit takes damage, boost self by 1."

**B fires when activated** | lift 2.1 | 3 games, 713 lines
- Emhyr var Emreis (gwent): "Deploy: Play a bronze Soldier or Aristocrat from your hand, then draw a card. Whenever your opponent plays a unit, give it Spying. Order: Seize a 1-power enemy unit with Spying. Devotion: At the end of your turn, refresh"
  -> Madoc: "Whenever you play a Bomb, Summon self from your deck or graveyard to random allied row. Order: Spawn Cataclysm on the opposite row for 1 turn, then destroy self."
- Emhyr var Emreis (gwent): "Deploy: Play a bronze Soldier or Aristocrat from your hand, then draw a card. Whenever your opponent plays a unit, give it Spying. Order: Seize a 1-power enemy unit with Spying. Devotion: At the end of your turn, refresh"
  -> Imposter: "Order: Lock an enemy unit, then Spawn its base copy on the opposite row and boost it by the number of enemy units with a status on the Locked unit's row. Whenever you play an Aristocrat on your side of the battlefield, i"

## A does: summon

**B fires when stat_changed** | lift 2.0 | 2 games, 37 lines
- The Maiden's Shield (gwent): "Shield. Grace 8: Spawn Bronwen the Bold to the right of self. Grace 14: Boost the allied Bronwen the Bold by 3. Deathwish: Lock the allied Bronwen the Bold."
  -> Knight-Errant: "At the end of your turn, boost self by 1 for each adjacent boosted unit and damage self by 1 for each adjacent damaged unit. Grace 9: Give adjacent units Shield, then Infuse them with "Whenever this unit loses Shield, bo"
- Priestess Of Desert Light (runeterra): "Round Start: Deal 4 to me. Draw a champion and grant it +2|+2. If your deck started with 6+ different champions, summon it instead."
  -> Riven (level 2): "When I'm summoned, if you have the attack token, or when you gain the attack token, Reforge. Each round, the first time you increase my Power, grant me that much Power."

**B fires when damaged** | lift 1.4 | 3 games, 44 lines
- Bear Witcher Quartermaster (gwent): "Zeal. Order: Damage an allied unit by 1, then Spawn a Witcher Student on this row. Charges: 2"
  -> Heymaey Protector: "Whenever an adjacent unit takes damage, boost self by 1."
- Bear Witcher Quartermaster (gwent): "Zeal. Order: Damage an allied unit by 1, then Spawn a Witcher Student on this row. Charges: 2"
  -> Yoana: "Order: Heal an allied unit by 2. Charge: 1 Whenever an adjacent unit takes damage, gain 1 Charge."

**B counts stat_changed of unit** | lift 1.4 | 3 games, 119 lines
- Ronvid the Incessant (gwent): "Deploy: Boost self by 5. When you play a Soldier, Summon self from your graveyard to a random allied row."
  -> Smoke Them Out!: "Spawn 2 Volunteers on an allied row. If you control a boosted unit, also boost Spawned Volunteers by 1."
- Poor Fucking Infantry (gwent): "Deploy: Spawn a Left Fucking Flank and a Right Fucking Flank on each side of this unit. Bonded: Also boost self by 3."
  -> Smoke Them Out!: "Spawn 2 Volunteers on an allied row. If you control a boosted unit, also boost Spawned Volunteers by 1."

## A does: kill

**B fires when countdown_done** | lift 2.0 | 2 games, 109 lines
- Eyck of Denesle (gwent): "Deploy: If you have a Dragon in your hand, gain Zeal. Order: Destroy an enemy unit with 9 or more power."
  -> Eternal Fire Inquisitor: "Deploy: Destroy an allied Firesworn Token, then boost self by 4. Timer 2: Spawn a base copy of the destroyed Token on this row."
- Splinter Soul (runeterra): "Summon an exact copy of an ally. It's Ephemeral and 1|1."
  -> Haunted Tomb: "Keywords: Landmark, Countdown. Countdown 2: Revive the strongest dead ally."

**B fires when leaves_play** | lift 1.8 | 2 games, 316 lines
- Disgraced Brawler (gwent): "Deploy (Bloodthirst 1): Lock self. Berserk 3: Destroy self."
  -> Tyr: Master of An Skellig: "Doomed. Deploy: Move a bronze non-Neutral unit from your graveyard to your hand, then Discard a card. The first time a bronze unit leaves your graveyard each allied turn, boost it by its base power."
- Splinter Soul (runeterra): "Summon an exact copy of an ally. It's Ephemeral and 1|1."
  -> Rainbowfish (created): "Keywords: Elusive, Attach. Attach me to an ally to give it my stats and keywords while I'm Attached. When that ally leaves play, Recall me."

**B fires when round_end** | lift 1.8 | 2 games, 180 lines
- Splinter Soul (runeterra): "Summon an exact copy of an ally. It's Ephemeral and 1|1."
  -> Wraith of Echoes: "Round End: For each ally that died this round, grant all allied copies of it everywhere +1|+1."
- Splinter Soul (runeterra): "Summon an exact copy of an ally. It's Ephemeral and 1|1."
  -> Dawnspeakers: "Round End: Grant other allies +1|+1 if an ally died this round."

## A does: give_ability

**B fires when given_keyword** | lift 1.9 | 2 games, 43 lines
- Bronwen the Bold (gwent): "Immunity. Order (Grace 5): Infuse an allied unit with "Whenever this unit receives a boost from other abilities, boost self by the same amount"."
  -> Redanian Secret Service: "Zeal. Order: Purify an allied unit. If you do not control Redanian Secret Service, when an allied unit gains a status, Summon self from your deck to its row."
- The Undying (runeterra): "Keywords: Can't Block, Last Breath. Last Breath: Revive me at the next Round Start and grant me +1|+1 for each time I've died."
  -> Fae Bladetwirler: "Keywords: Quick Attack. When you Stun or Recall a unit, grant me +2|+0."

**B fires when summoned** | lift 1.6 | 2 games, 41 lines
- Monkey Genius (faeria): "Taunt Gift - On your opponent's next turn, this gains +2/+2 whenever an enemy creature harvests faeria."
  -> Triton Trainer: "Jump Gift - Give the next Jump creature you summon +1/+1."
- The Undying (runeterra): "Keywords: Can't Block, Last Breath. Last Breath: Revive me at the next Round Start and grant me +1|+1 for each time I've died."
  -> Deathgrasp Cultist: "Keywords: Fearsome. When I'm summoned or you summon a Titanic ally, Curse the strongest enemy with Terror."

**B fires when keyword_used** | lift 1.6 | 3 games, 86 lines
- Monkey Genius (faeria): "Taunt Gift - On your opponent's next turn, this gains +2/+2 whenever an enemy creature harvests faeria."
  -> Fugoro, Captain of the Gagana: "Jump Whenever you discover a Treasure, Fugoro gains +3/+3."
- Aglaïs (gwent): "Deploy: At the end of this turn, double the amount of boost on self."
  -> Naiad Fledgling: "Whenever your Symbiosis is triggered, give the unit to the left Vitality (2). Order: Remove all Vitality from an allied unit, then boost self by the same amount."

## A does: keyword_action

**B counts moves** | lift 1.9 | 2 games, 139 lines
- Free Company (gwent): "Order: Choose an allied Bonded unit, then play its top copy from your deck. Cooldown: 3"
  -> Kikimore Queen: "Thrive. Whenever this unit's Thrive is triggered, boost all allied Insectoids on this row by 1. Whenever you play an Organic card, trigger own Thrive."
- Mammuna (gwent): "Zeal. Order: Banish a bronze unit from your graveyard and boost self by its power, then Summon a copy of it from your deck to this row. Sabbath: Play the copy instead."
  -> Kikimore Queen: "Thrive. Whenever this unit's Thrive is triggered, boost all allied Insectoids on this row by 1. Whenever you play an Organic card, trigger own Thrive."

**B fires when keyword_used** | lift 1.8 | 2 games, 126 lines
- Free Company (gwent): "Order: Choose an allied Bonded unit, then play its top copy from your deck. Cooldown: 3"
  -> Kikimore Queen: "Thrive. Whenever this unit's Thrive is triggered, boost all allied Insectoids on this row by 1. Whenever you play an Organic card, trigger own Thrive."
- Mammuna (gwent): "Zeal. Order: Banish a bronze unit from your graveyard and boost self by its power, then Summon a copy of it from your deck to this row. Sabbath: Play the copy instead."
  -> Kikimore Queen: "Thrive. Whenever this unit's Thrive is triggered, boost all allied Insectoids on this row by 1. Whenever you play an Organic card, trigger own Thrive."

**B counts moves of unit** | lift 1.7 | 2 games, 142 lines
- Free Company (gwent): "Order: Choose an allied Bonded unit, then play its top copy from your deck. Cooldown: 3"
  -> Kikimore Queen: "Thrive. Whenever this unit's Thrive is triggered, boost all allied Insectoids on this row by 1. Whenever you play an Organic card, trigger own Thrive."
- Mammuna (gwent): "Zeal. Order: Banish a bronze unit from your graveyard and boost self by its power, then Summon a copy of it from your deck to this row. Sabbath: Play the copy instead."
  -> Kikimore Queen: "Thrive. Whenever this unit's Thrive is triggered, boost all allied Insectoids on this row by 1. Whenever you play an Organic card, trigger own Thrive."

