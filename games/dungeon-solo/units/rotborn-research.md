# Rotborn and Devourers research (step 2; working copy)
Feeling: Every death feeds the others and wounds make them stronger, so the order of your kills decides how strong the rest become.
Fits is judged at step 4, when each candidate is written.
| R | Game | Card | Query | What it does | Gives | Fits |
| R1 | duelyst | Hydrax | compare | Whenever a friendly Battle Pet dies, draw a card. | other_death_trigger | judged at step 4 |
| R2 | faeria | Bloodfire Wisp | compare | Whenever an enemy creature dies, this gains +2/+1. | other_death_trigger | judged at step 4 |
| R3 | gwent | Vran Warrior | compare | Whenever a unit is destroyed during your turn, boost self by 1. | other_death_trigger | judged at step 4 |
| R4 | duelyst | Deathfire Crescendo | together | Give a friendly minion, "Deathwatch: Gains +2/+2." | other_death_trigger + buff | judged at step 4 |
| R5 | faeria | Bone Collector | together | Whenever an adjacent creature dies, this gains +1/+1. | other_death_trigger + buff | judged at step 4 |
| R6 | gwent | She-Troll of Vergen | together | Melee: Whenever a unit is destroyed during your turn, boost self by 2. | other_death_trigger + buff | judged at step 4 |
| R7 | gwent | Siren | feeds | Order: Consume an allied unit. Deathwish: Boost adjacent allied units by 2. | death_trigger + sacrifice | judged at step 4 |
| R8 | monster_train | Antumbra Morsel | feeds | Eaten: Eater gains +6 Health. | death_trigger + sacrifice | judged at step 4 |
| R9 | runeterra | Amalgamation Of Vile Rites | feeds | Last Breath, Deathless. To play me, kill an ally. Last Breath: Heal your Nexus 2. | death_trigger + sacrifice | judged at step 4 |
| R10 | faeria | Soul Eater | fed | Flying, Charge 3 Gains +1/+1 for each friendly creature that has died this game (while in your deck or hand). | other_death_trigger + death_count | judged at step 4 |
| R11 | gwent | Regis | fed | Deploy: Damage all units on an enemy row by 1. Initiative: If any were destroyed, repeat this ability. | other_death_trigger + death_count | judged at step 4 |
| R12 | marvel_snap | Death | fed | Costs 1 less for each card destroyed this game. | other_death_trigger + death_count | judged at step 4 |
| R13 | duelyst | Dreadnought | chains | Rebirth Egg minions you summon gain +2/+2. | cheat_death | judged at step 4 |
| R14 | faeria | Annoying Gnat | chains | Flying Can't harvest faeria. Last Words - Deal 2 damage to yourself. Summon this in a random space. | cheat_death | judged at step 4 |
| R15 | gwent | Archespore | chains | Deathwish: Summon all copies of self from your deck to this row. | cheat_death | judged at step 4 |
| R16 | duelyst | Azure Horn Shaman | both | Dying Wish: Give +4 Health to friendly minions around it. | death_trigger + stat_gain | judged at step 4 |
| R17 | faeria | Soulbound Sagami | both | Last Words - Give a random friendly creature +3/+5. | death_trigger + stat_gain | judged at step 4 |
| R18 | gwent | Bridge Troll | both | Deathwish: Boost the lowest-power allied unit by 4. | death_trigger + stat_gain | judged at step 4 |
| R19 | faeria | Spirit Spice | cares | Give a creature +3/+3, Charge 3, and Flying. Costs 3 faeria less for each friendly creature that died this turn. | death_count | judged at step 4 |
| R20 | marvel_snap | Knull | cares | Ongoing: Has the combined Power of all cards destroyed this game. | death_count | judged at step 4 |
| R21 | monster_train | Memories of the Melted | cares | Consume. / Gain 1 Ember for each friendly unit death this battle. | death_count | judged at step 4 |
| R22 | duelyst | Trygon Obelysk | makes | Summon Dervish Summon Dervish Summon Dervish | sacrifice | judged at step 4 |
| R23 | faeria | Void Guardian | makes | Gift - Destroy your deck. | sacrifice | judged at step 4 |
| R24 | gwent | Blue Mutagen | makes | Poison an allied unit and gain 5 Coins. | sacrifice | judged at step 4 |
| R25 | duelyst | MECHAZ0R Progression | keyword_lift | Progresses MECHAZ0R build by +20%. | summon | judged at step 4 |
| R26 | faeria | Battle Toads | keyword_lift | Summon two 2/2 Frogs with Jump. | summon | judged at step 4 |
| R27 | gwent | Arachas Nest | keyword_lift | Spawn 4 Drones on an allied row. | summon | judged at step 4 |
| R28 | duelyst | Trygon Obelysk | compare | Summon Dervish Summon Dervish Summon Dervish | sacrifice | judged at step 4 |
| R29 | faeria | Void Guardian | compare | Gift - Destroy your deck. | sacrifice | judged at step 4 |
| R30 | gwent | Blue Mutagen | compare | Poison an allied unit and gain 5 Coins. | sacrifice | judged at step 4 |
| R31 | gwent | Barbegazi | together | Order: Consume an allied unit. Charges: 2 | sacrifice + stat_multiply | judged at step 4 |
| R32 | marvel_snap | Kid Omega | together | Activate: Destroy the next card you play this turn to gain its Power. | sacrifice + stat_multiply | judged at step 4 |
| R33 | monster_train | Primordium | together | Buffet 3. / Eaten: Add this unit's [Attack] and [Health] to the eater. | sacrifice + stat_multiply | judged at step 4 |
| R34 | duelyst | Blood Echoes | feeds | Destroy all friendly minions and resummon them on random spaces at end of turn. | sacrifice + revive | judged at step 4 |
| R35 | gwent | Necromancy | feeds | Play a bronze unit from your graveyard and give it Doomed. | sacrifice + revive | judged at step 4 |
| R36 | marvel_snap | Valley of the Baby Hand | feeds | Destroy your next play here. Snap to revive a card here. | sacrifice + revive | judged at step 4 |
| R37 | duelyst | Nether Summoning | fed | Summon 2 non-token minions destroyed since the end of your last turn nearby. | revive | judged at step 4 |
| R38 | gwent | Experimental Remedy | fed | Play a Bronze unit from your opponent's graveyard. | revive | judged at step 4 |
| R39 | marvel_snap | Valley Of The Hand | fed | After turn 5, your destroyed cards revive here. | revive | judged at step 4 |
| R40 | duelyst | Fireblaze Obelysk | chains | Summon Dervish Your dervishes have +1 Attack. | sacrifice + buff | judged at step 4 |
| R41 | faeria | Death Walker | chains | Deathtouch You must sacrifice another creature to summon this creature. | sacrifice + buff | judged at step 4 |
| R42 | gwent | Kayran | chains | Immunity. Deploy: Consume 3 allied units. | sacrifice + buff | judged at step 4 |
| R43 | duelyst | Windstorm Obelysk | both | Summon Dervish Your dervishes have +1 Health. | sacrifice + buff | judged at step 4 |
| R44 | faeria | Rakoan War Machine | both | Charge 2 Gift - This may Swallow another friendly Rakoan to gain +2/+0. | sacrifice + buff | judged at step 4 |
| R45 | marvel_snap | Carnage | both | On Reveal: Destroy your other cards here. +2 Power for each destroyed. | sacrifice + buff | judged at step 4 |
| R46 | duelyst | Abyssal Juggernaut | cares | This minion has +1/+1 for each friendly Shadow Creep. | variable_stats | judged at step 4 |
| R47 | faeria | Daring Adventurer | cares | Gift - Gains +2/+2 for each adjacent enemy creature. | variable_stats | judged at step 4 |
| R48 | gwent | Imperial Diviner | cares | Assimilate. Deploy: Purify a unit. | variable_stats | judged at step 4 |
| R49 | duelyst | Wasteland Wraith | makes | At the start of your turn, destroy this and all enemy minions. | self_destruct | judged at step 4 |
| R50 | faeria | Wind Soldier | makes | Haste, Charge 3 Wind Soldier dies at end of turn. | self_destruct | judged at step 4 |
| R51 | gwent | Phoenix Hatchling | makes | Doomed. Zeal. Order: Transform into Phoenix. | self_destruct | judged at step 4 |
| R52 | duelyst | Life Coil | keyword_lift | Double a minion's Health. | stat_multiply | judged at step 4 |
| R53 | faeria | Nekomata | keyword_lift | Taunt Corrupt - Double this creature's Attack. | stat_multiply | judged at step 4 |
| R54 | marvel_snap | Human Torch | keyword_lift | When this moves, double its Power. | stat_multiply | judged at step 4 |
