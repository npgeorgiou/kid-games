# growers soup: what is special to this faction

Concepts: defence_gain, attack_gain, taunt, immobilize, in_hand_buff, stat_multiply, multi_attack, revive, stat_fixed, buff, strikes_with_defence, high_cost
Three Bases: d47c5fded2c7
Cards: 3239 cards of the library carry these concepts. Lines: the library's card-to-card lines between two of them.
Each group: card A does something; card B reacts. Lift 2.0 = twice as common among these cards as among all lines. Only reactions seen in at least 2 games and 20 lines.

## A does: stat_change

**B counts summoned of unit** | lift 3.6 | 2 games, 304 lines
- Ship Ballista (gwent): "Order: Damage an enemy unit by 2, then boost a random non-boosted unit in your deck by the excess damage dealt. Increase the damage for each time you used an Order ability this turn."
  -> Smoke Them Out!: "Spawn 2 Volunteers on an allied row. If you control a boosted unit, also boost Spawned Volunteers by 1."
- Mad Kiyan (gwent): "Formation. Order: Damage an enemy unit by the amount Mad Kiyan is boosted. Deathblow: Reset own power."
  -> Smoke Them Out!: "Spawn 2 Volunteers on an allied row. If you control a boosted unit, also boost Spawned Volunteers by 1."

**B counts moves of anything** | lift 3.6 | 2 games, 58 lines
- Khalim's Training (faeria): "Give a creature +1/+0, Flying and Charge 2."
  -> Boulder Thrower: "Ranged Attack When this attacks, it also damages each enemy adjacent to the target."
- Triton Banquet (faeria): "Give a creature +1/+1 and Jump."
  -> Boulder Thrower: "Ranged Attack When this attacks, it also damages each enemy adjacent to the target."

**B counts created of unit** | lift 3.6 | 2 games, 59 lines
- Viraxas: Outcast (gwent): "Formation. Order: Reset an allied non-Neutral unit's Order ability and give it Zeal. Devotion: At the start of the round, while in hand or deck, evolve."
  -> King Foltest: "The first time a bronze non-Neutral unit on your side of the battlefield is boosted each turn, Spawn a base copy of it at the bottom of your deck. Devotion: Also boost the Spawned copy by 1. At the end of your turn, boos"
- Kerack Marine (gwent): "Zeal. Order: Boost an allied unit by 2. Devotion: Boost by 4 instead."
  -> King Foltest: "The first time a bronze non-Neutral unit on your side of the battlefield is boosted each turn, Spawn a base copy of it at the bottom of your deck. Devotion: Also boost the Spawned copy by 1. At the end of your turn, boos"

## A does: stat_set

**B fires when summoned** | lift 3.6 | 3 games, 38 lines
- Gabrian Enchantress (faeria): "Gift - Another creature's Attack becomes equal to its Life."
  -> Firebringer: "This gains +1/+1 whenever you summon a creature with higher Attack than Life (while in your deck or hand)."
- The Sudden Surge (runeterra): "Once you've Equipped an ally this game, I cost 2 less. Grow an ally to 4|4 this round."
  -> Camphor, the Doubt: "When I'm summoned, if you've targeted allies in 4 different rounds, grant me Spellshield, Overwhelm, and Challenger."

**B counts given_keyword** | lift 3.6 | 2 games, 30 lines
- Teleportation (gwent): "Reset an allied unit's power. If it's a bronze unit, replay it instead."
  -> Royal Inspiration: "Order: Boost an allied unit by 5. If it triggered an allied unit's Grace ability, refresh the Order and reduce the boost by 1. This ability adds 17 provisions to your deck's provisions limit."
- The Sudden Surge (runeterra): "Once you've Equipped an ally this game, I cost 2 less. Grow an ally to 4|4 this round."
  -> Arbiter of the Peak: "Keywords: Overwhelm. I cost 1 less for each time you've targeted or supported allies this game."

**B fires when round_end** | lift 3.2 | 2 games, 38 lines
- The Sudden Surge (runeterra): "Once you've Equipped an ally this game, I cost 2 less. Grow an ally to 4|4 this round."
  -> Arrel the Tracker: "Round End: If you played a spell on me this round, I strike the weakest enemy."
- Monstrous Eruption (created) (runeterra): "Keywords: Burst. Grow an ally's Health to 5 this round."
  -> Arrel the Tracker: "Round End: If you played a spell on me this round, I strike the weakest enemy."

## A does: copy_keywords

**B fires when summoned** | lift 3.6 | 2 games, 33 lines
- Sharesies (runeterra): "Give an ally with an attachment the stats and keywords of its attachment this round and move the attachment to another ally."
  -> Legion General: "Keywords: Fearsome. When I'm summoned, grant me +1|+1 for each unit you've Stunned or Recalled this game."
- Hive Herald (runeterra): "Keywords: Evolve. Play: Grant a unit and me each other's positive keywords."
  -> Legion General: "Keywords: Fearsome. When I'm summoned, grant me +1|+1 for each unit you've Stunned or Recalled this game."

**B fires when given_keyword** | lift 3.5 | 3 games, 32 lines
- Van Moorlehem Servant (gwent): "Deploy: Copy all statuses (excluding Infused) from an enemy unit to another enemy unit. Boost self by the number of status copied that way."
  -> Thirsty Dame: "Whenever an enemy unit receives a status, boost self by 1."
- Sharesies (runeterra): "Give an ally with an attachment the stats and keywords of its attachment this round and move the attachment to another ally."
  -> Void Abomination: "Keywords: Evolve. When I'm summoned, grant me all positive keywords allies have had this game. When an ally has a new positive keyword, grant it to me."

**B counts given_keyword of unit** | lift 3.3 | 2 games, 69 lines
- Sharesies (runeterra): "Give an ally with an attachment the stats and keywords of its attachment this round and move the attachment to another ally."
  -> Lux: Illuminated: "Keywords: Spirit, Support. Support: Grant my supported ally Spirit and give me Barrier this round. Level up: Allies have attacked with or have gained while attacking 20+ total positive keywords."
- Sharesies (runeterra): "Give an ally with an attachment the stats and keywords of its attachment this round and move the attachment to another ally."
  -> Legion General: "Keywords: Fearsome. When I'm summoned, grant me +1|+1 for each unit you've Stunned or Recalled this game."

## A does: revive

**B counts stat_changed of unit** | lift 3.4 | 3 games, 35 lines
- Shani (gwent): "Zeal. Order: Summon a bronze Human unit from your graveyard to this row and give it Doomed. Cooldown: 7"
  -> Knight-Errant: "At the end of your turn, boost self by 1 for each adjacent boosted unit and damage self by 1 for each adjacent damaged unit. Grace 9: Give adjacent units Shield, then Infuse them with "Whenever this unit loses Shield, bo"
- Anivia (runeterra): "Keywords: Last Breath. Attack: Deal 1 to all enemies and the enemy Nexus. Last Breath: Revive me transformed into Eggnivia. Level up: You're Enlightened."
  -> Xolaani the Bloodweaver: "Keywords: Overwhelm. I have +2|+2 for each ally that died with its power increased. Empowered 16: Transform me into Xolaani, Aspect's Bane."

**B counts played of card** | lift 3.1 | 2 games, 51 lines
- Eternal Dancers (runeterra): "Keywords: Hallowed. Attack: Revive an attacking Ephemeral copy of the strongest dead ally other than Eternal Dancers with my power or less."
  -> The Scourge: "Keywords: Challenger, Overwhelm. When I'm summoned, grant me +1|+0 for each Celestial card you played this game. Attack: Give other allies +2|+2 and Overwhelm this round."
- Kalista (level 2) (runeterra): "Keywords: Fearsome. Each round, the first time I attack revive an attacking Ephemeral copy of the strongest dead allied follower. This round, we're bonded and it takes damage for me."
  -> The Scourge: "Keywords: Challenger, Overwhelm. When I'm summoned, grant me +1|+0 for each Celestial card you played this game. Attack: Give other allies +2|+2 and Overwhelm this round."

**B fires when activated** | lift 2.6 | 2 games, 74 lines
- Dettlaff: Higher Vampire (gwent): "Deathwish: Summon self from your graveyard to the same row. This ability is limited to 2 uses and does not refresh when leaving the battlefield."
  -> Mammuna: "Zeal. Order: Banish a bronze unit from your graveyard and boost self by its power, then Summon a copy of it from your deck to this row. Sabbath: Play the copy instead."
- Ruehin (gwent): "Deathwish: Summon self from your graveyard to your Melee row and Consume your lowest-power unit, excluding self."
  -> Mammuna: "Zeal. Order: Banish a bronze unit from your graveyard and boost self by its power, then Summon a copy of it from your deck to this row. Sabbath: Play the copy instead."

## A does: give_keyword

**B counts stat_changed of unit** | lift 3.0 | 2 games, 20 lines
- Shamanic Dance (faeria): "Give a creature +0/+4 and Taunt."
  -> Seedling: "Production - If this has less than 5 Life, it gains +1/+1."
- Chamber of Renewal (runeterra): "Keywords: Landmark. When you summon a champion, destroy me to grant it +2|+1 and SpellShield."
  -> Aurelion Sol: "Keywords: Fury, SpellShield. Play: Invoke a Celestial card that costs 7 or more. Round Start: Create a random Celestial card in hand. Level up: Round End: Your allies have 20+ total Power."

**B fires when keyword_used** | lift 2.5 | 2 games, 46 lines
- Aretuza Student (gwent): "Patience (Ranged). Order (Ranged): Boost an allied unit by [0]."
  -> Aretuza Adept: "Whenever an allied unit's Patience is triggered, boost self by 1."
- Ripper's Bay (runeterra): "Keywords: Lurk, Landmark. When allies attack, before activating Lurk, grant the top ally in your deck Lurk and it becomes a Lurker."
  -> Rek'Sai: "Keywords: Lurk. When I Lurk or Attack: Grant Lurker allies everywhere +1|+0. Round End: Place me into your deck. Level up: I've attacked with 10+ Power."

**B fires when summoned** | lift 2.0 | 3 games, 711 lines
- Fugoro, Captain of the Gagana (faeria): "Jump Whenever you discover a Treasure, Fugoro gains +3/+3."
  -> Triton Trainer: "Jump Gift - Give the next Jump creature you summon +1/+1."
- Amnesty (gwent): "Seize an enemy unit with 3 or less power. Conspiracy: Also boost it by 2. Devotion: Always trigger the Conspiracy ability."
  -> Duny: "Immunity. When entering the battlefield, boost self by 1 for each Spying enemy unit."

## A does: give_ability

**B fires when given_keyword** | lift 2.4 | 2 games, 46 lines
- Tainted Ale (gwent): "Zeal. Order: Damage an enemy unit by 2 and Infuse it with "Whenever this unit receives a boost, damage self by 1"."
  -> Thirsty Dame: "Whenever an enemy unit receives a status, boost self by 1."
- The Undying (runeterra): "Keywords: Can't Block, Last Breath. Last Breath: Revive me at the next Round Start and grant me +1|+1 for each time I've died."
  -> Fae Bladetwirler: "Keywords: Quick Attack. When you Stun or Recall a unit, grant me +2|+0."

**B fires when keyword_used** | lift 2.2 | 3 games, 103 lines
- Monkey Genius (faeria): "Taunt Gift - On your opponent's next turn, this gains +2/+2 whenever an enemy creature harvests faeria."
  -> Fugoro, Captain of the Gagana: "Jump Whenever you discover a Treasure, Fugoro gains +3/+3."
- Leticia Charbonneau (gwent): "Patience. Order (Ranged): At the end of this turn, the Patience value of allied units is increased by [1] instead."
  -> Damsel in Distress: "Doomed. Scenario: Progress whenever you play a Knight. Prologue: Summon a bronze Knight from your deck to this row. Chapter 1: Whenever an allied unit triggers Grace, boost its adjacent units by 2. Chapter 2: Spawn and p"

**B counts dies of unit** | lift 2.2 | 3 games, 36 lines
- Ruunin, the Relentless (faeria): "Dash 2 Last Words - Return Ruunin to your hand at the end of the turn. She gains +2/+2."
  -> Soul Eater: "Flying, Charge 3 Gains +1/+1 for each friendly creature that has died this game (while in your deck or hand)."
- Succubus (gwent): "Deathwish: At the end of your turn, if there is another Succubus in your graveyard, Summon self from your graveyard to a random row and gain Doomed. Adrenaline 4: Don't gain Doomed."
  -> Necromancer's Tome: "Zeal. Order: Trigger a bronze allied unit's Deathwish ability. Whenever you play a bronze unit, Summon a random copy of it from your graveyard to the same row and give it Doomed."

## A does: kill

**B fires when turn_end** | lift 2.3 | 2 games, 29 lines
- Overwhelming Hunger (gwent): "Order: Destroy an allied unit, then Spawn an Ekimmara on its row and boost it by the destroyed unit's power. Charges: 2 This ability adds 16 provisions to your deck's provision limit."
  -> Mysterious Puzzle Box: "Disloyal. Deploy: Spawn a 7-power Lamp Djinn on the opposite row. If neither player has passed, choose a card from your hand. Adrenaline 2: Spawn a 7-power Lamp Djinn on the opposite row and destroy self instead. Order: "
- Barbegazi (gwent): "Order: Consume an allied unit. Charges: 2"
  -> Mysterious Puzzle Box: "Disloyal. Deploy: Spawn a 7-power Lamp Djinn on the opposite row. If neither player has passed, choose a card from your hand. Adrenaline 2: Spawn a 7-power Lamp Djinn on the opposite row and destroy self instead. Order: "

**B fires when round_end** | lift 1.5 | 2 games, 133 lines
- Splinter Soul (runeterra): "Summon an exact copy of an ally. It's Ephemeral and 1|1."
  -> Wraith of Echoes: "Round End: For each ally that died this round, grant all allied copies of it everywhere +1|+1."
- Splinter Soul (runeterra): "Summon an exact copy of an ally. It's Ephemeral and 1|1."
  -> Dawnspeakers: "Round End: Grant other allies +1|+1 if an ally died this round."

**B fires when leaves_play** | lift 1.4 | 3 games, 206 lines
- Villentretenmerth (gwent): "Lineage. Timer 3: Destroy the highest-power unit(s) on the battlefield, excluding Dragons you control."
  -> Tyr: Master of An Skellig: "Doomed. Deploy: Move a bronze non-Neutral unit from your graveyard to your hand, then Discard a card. The first time a bronze unit leaves your graveyard each allied turn, boost it by its base power."
- Splinter Soul (runeterra): "Summon an exact copy of an ally. It's Ephemeral and 1|1."
  -> Rainbowfish (created): "Keywords: Elusive, Attach. Attach me to an ally to give it my stats and keywords while I'm Attached. When that ally leaves play, Recall me."

## A does: copy

**B fires when stat_changed** | lift 2.1 | 2 games, 22 lines
- Chapter of Wizards (gwent): "Resilience. Deploy: Spawn and play Runeword. Order: Spawn on this row a base copy of the last bronze allied Mage you played."
  -> Knight-Errant: "At the end of your turn, boost self by 1 for each adjacent boosted unit and damage self by 1 for each adjacent damaged unit. Grace 9: Give adjacent units Shield, then Infuse them with "Whenever this unit loses Shield, bo"
- Splinter Soul (runeterra): "Summon an exact copy of an ally. It's Ephemeral and 1|1."
  -> Riven (level 2): "When I'm summoned, if you have the attack token, or when you gain the attack token, Reforge. Each round, the first time you increase my Power, grant me that much Power."

**B counts stat_changed of unit** | lift 1.8 | 3 games, 30 lines
- Garrison (gwent): "Resilience. Deploy: Spawn and play a base copy of a bronze Soldier from your starting deck. Order: Boost an allied Soldier and all its copies by 1 and give them 1 Armor."
  -> Farseer: "Deploy: Boost an unboosted unit in your hand by the number of boosted units in your hand."
- Dawn and Dusk (runeterra): "Summon 2 exact copies of an ally. They're Ephemeral."
  -> Nagakabouros: "Keywords: Fearsome. When I'm summoned or Round Start: Spawn 2. Then, if your strongest Tentacle has 12+ Power, create a Nagakabouros' Tantrum in hand."

**B fires when activated** | lift 1.2 | 2 games, 82 lines
- Chapter of Wizards (gwent): "Resilience. Deploy: Spawn and play Runeword. Order: Spawn on this row a base copy of the last bronze allied Mage you played."
  -> War Elephant: "Order: Damage adjacent units by 4, then boost self by 4 for each unit damaged. Crew: Boost self by 8 instead. Cooldown: 6"
- Chapter of Wizards (gwent): "Resilience. Deploy: Spawn and play Runeword. Order: Spawn on this row a base copy of the last bronze allied Mage you played."
  -> Stockpile: "Order: Spawn a Volunteer on an allied row, then reduce the Cooldown of each non-Neutral unit on that row by 1. Charges: 3 This ability adds 16 provisions to your deck's provisions limit."

## A does: grow

**B fires when survives_damage** | lift 2.0 | 2 games, 23 lines
- Give It All (runeterra): "Grow all allies' Power and Health to the highest Power or Health among allies. Grant all allies allied keywords."
  -> Legion Veteran: "When another ally survives damage, grant it +1|+0."
- Lulu (runeterra): "Keywords: Support. Support: My supported ally grows up to 4|4 this round. Level up: Allies have been supported 3+ times."
  -> Legion Veteran: "When another ally survives damage, grant it +1|+0."

## A does: remove_keyword

**B counts given_keyword** | lift 1.7 | 2 games, 23 lines
- Cintrian Artificer (gwent): "Formation. Order: Give an allied unit a Shield."
  -> Immortals: "Shield. Melee: Whenever this unit loses its Shield, boost it by 2. At the end of your turn, gain Shield."
- Indestructible (runeterra): "Grant an ally Deathless."
  -> Arbiter of the Peak: "Keywords: Overwhelm. I cost 1 less for each time you've targeted or supported allies this game."

