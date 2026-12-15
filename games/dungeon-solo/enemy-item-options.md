# Enemies and items (dungeon-solo)

Monster families are chosen by the owner; built from each faction's idea and mechanisms in `kernel_factions.md` (Three Bases). Rules 1-14 in `design.md` hold: tiles never move, no marks, no summons, nobody knows the next tile, every effect changes one thing.

## Rules for families

1. A family is written in this order: its idea (the theme), what it does (its mechanics), then each monster and how it works with the others and against the hero. (owner)
2. A family is a team of 5 different monsters whose abilities help each other, make the hero's life hard, or build a trap on the grid. (owner)
3. The hero rules 1-14 hold for tiles: tiles never move, no marks, no summons, no remains, nobody knows the next tile; a monster keeps its damage until it dies. (owner)
4. Each ability changes one thing: the tile's own stat or health, the hero's stat, health or gold, or the hero's active. (new)
5. Every stat is 0-10, and a bonus a tile gets from its neighbours is at most +2 in total. (new)
6. The hero's active and each item's active are used once per level, so an ability never counts them as a repeating trigger; at most it reads "the hero has used its active". (owner)
7. A trigger is something the child can see on the grid or in the sidebar: neighbours, edge, middle, a kill, a death, a stat, the hero's health or gold. (new)
8. A hit that takes from the hero takes at most 1 of a stat or of gold, and the stat comes back after the next fight; gold never goes below 0. (new)
9. No ability stops the hero from striking when it steps onto a tile. (new)
10. In every team at least one monster can be answered by a hero tool (a far strike, a kill, an item), and at least two monsters work through their neighbours. (new)
11. The boss has two abilities of its family and bigger stats; neither stops the hero from winning. (new)
12. Death and coming back are done only by what rules 3 and 4 allow: a death can trigger an effect, and a tile can survive its first deadly hit. A dead tile never returns as a new tile. (new)

## Enemy families

| Family | Idea | Mechanics | Boss abilities (two of its monsters) |
|---|---|---|---|
| Arcanists | Scholars of the Lantern College who write their army in ink. | Lift each other, copy each other, silence the hero. | Lector, Apprentice |
| Menders | The Salt Sisters, healers who will not let their own fall. | Heal, drain, survive. | Unyielding, Nurse |
| Legion | A levy that is brave only in ranks. | Lines and clusters give strength and toughness; a lone one is weak. | Shield bearer, Rank captain |
| Bastion | A wall that hurts to break. | High defence, one-hit shells, pricks on the way in. | Barrel shell, Stake |
| Ascendants | Champions raised in the sheltered back courts. | Grow while sheltered, pass strength on. | Elder, Mentor |
| Collision | A wrecking crew that uses the walls of the grid. | Punishes the hero for where it stands. | Pinner, Rammer |
| Thieves | The Night Market guild of spies and pickpockets. | Steal gold, slip in from the edges. | Pickpocket, Burglar |
| Rotborn | Fungus folk of the drowned forests, who live from the dead. This is the family of death and coming back. | Deaths feed the others; a tile rises once; the hero is starved. | Risen, Spore |
| Reedstalkers | Marsh hunters who weaken before they strike. | Weaken the hero two ways, hide, wait for the wounded. | Netter, Stalker |
| Frostborn | Ice clans who store everything and march with giants. | Very strong monsters, hoarded gold, no mending. | Giant, Icecaller |
| Devourers | Fire worshippers who feed their own to the furnace. | Strength from wounds, deaths that feed others, one who warms the dead. | Cultist, Rekindler |
| Growers | Terrace farmers who raise living walls. | Defence from neighbours, stone guards. | Monolith, Orchard |

### Monsters and how they work together

| Family | Monster | Ability | Against the hero and with the team |
|---|---|---|---|
| Arcanists | Lector | While it stands, the hero's active does nothing. | Kill it first, or from afar. |
|  | Apprentice | Monsters next to it have +1 strength. | Makes the Lector and the Scribe hit harder. |
|  | Scribe | +1 strength when a neighbouring monster dies. | Killing its neighbours feeds it. |
|  | Warden | +1 defence once the hero has used its active this level. | Punishes the hero for using the active. |
|  | Reader | +1 strength for each other Arcanist monster on the grid, at most +2. | Strong while the team is whole. |
| Menders | Sister | Neighbouring monsters take 1 less damage from the hero. | Beside the Unyielding tile it makes a long fight. |
|  | Drinker | Its hit heals it by 1. | Gets harder the longer the hero stays. |
|  | Unyielding | Survives its first deadly hit with 1 health. | Only a free kill beats that. |
|  | Nurse | After each fight of the hero, a wounded monster next to it heals 1. | Undoes the hero's work on the Sisters' side. |
|  | Pilgrim | Pays 1 more gold when killed. | Tempts the hero toward the healers. |
| Legion | Spearman | +1 strength for each monster of its family beside it, up to 2. | Punishes a late attack on the cluster. Any of its family makes it dangerous. |
|  | Shield bearer | +1 defence while a monster of its family is beside it. | The cluster is hard to open. Screens the Spearman and the Drummer. |
|  | Rank captain | +1 strength while it and two monsters of its family fill a row or column. | Makes full lines a threat. Three in a line arm it. |
|  | Captain | +2 strength while all its neighbours are monsters. | Strong in the middle of a full grid. |
|  | Drummer | Monsters next to it have +1 strength. | Kill it first. |
| Bastion | Palisade | Strength 0, high defence. | A wall that costs steps and pays little. |
|  | Gatekeeper | While it stands, the hero cannot jump onto a tile that is not a neighbour. | Shuts the Thieves hero and jump items. |
|  | Barrel shell | The first hit on it does no damage. | Wastes the first strike. Buys time beside its family. |
|  | Stake | The hero loses 1 health when fighting it, even if the hero's defence stops the strike. | Every fight with it costs. Its hurt softens the hero for the Shield pusher. |
|  | Shield pusher | Strikes with its defence instead of its strength. | A wall that hits as hard as it holds. The Barrel shell and Stake stall and soften the hero before the hero gets to it. |
| Ascendants | Pupil | +1 strength each time it survives a hit. | Hit it hard or not at all. |
|  | Mentor | When it dies, a neighbouring monster gains +1 strength. | Kill it where its neighbours are weak. |
|  | Elder | +1 strength while it is not on an edge. | The sheltered middle is its place. |
|  | Heir | +1 defence when a neighbouring monster dies. | Killing around it makes it harder. |
|  | Granary | Pays 1 more gold while it is not on an edge. | Tempts the hero into the middle. |
| Collision | Rammer | +1 strength while the hero stands on an edge or corner. | Edges are dangerous. The Pinner weakens the same hero there. |
|  | Pinner | The hero has -1 defence while on an edge and in its row or column. | Pins the hero to the wall. Makes the Rammer and Battering pair hit harder. |
|  | Wedge | +1 defence while monsters of its family stand on two opposite sides of it. | The centre of a line is tough. Any two of its family in a line with it. |
|  | Wrecker | When it dies, each neighbouring monster takes 1 damage. | Kill it among weak tiles. |
|  | Battering pair | +1 strength while a monster of its family is straight behind it, seen from the hero beside it. | The side of approach matters. One of its family in line pushes it. |
| Thieves | Pickpocket | Its hit takes 1 gold from the hero. | Hurts a rich hero. |
|  | Burglar | +2 strength while it is on an edge. | Dangerous at the edges, gentle in the middle. |
|  | Smuggler | While it stands, gold tiles pay 1 less. | With the Pickpocket the purse stays empty. |
|  | Lock-picker | Its hit ignores the hero's guard. | The guard item is weak against it. |
|  | Sneak | +1 strength while no monster is next to it. | Strong when alone. |
| Rotborn | Blight | While it stands, every kill pays 1 less gold. | Starves the hero over a long level. |
|  | Spore | When it dies, each neighbouring monster gains +1 strength. | Kill it where no monster is next to it. |
|  | Risen | Survives its first deadly hit with half its health and pays no gold for that death. | It must be killed twice. |
|  | Mourner | When it dies, the hero loses 1 health. | Kill it with health to spare. |
|  | Carrion | When a neighbouring monster dies, it heals 1. | Killing around it feeds it. |
| Reedstalkers | Netter | Its hit lowers the hero's strength for the next fight. | The next fight is harder. |
|  | Hook | Its hit lowers the hero's defence for the next fight. | With the Netter, much harder. |
|  | Skulker | Takes 1 less damage while a monster is next to it. | Hides behind the Netter and the Hook. |
|  | Bait | Pays 1 more gold and has strength 0. | A free kill that pulls the hero toward the hunters. |
|  | Stalker | +1 strength while the hero is not at full health. | Finishes a wounded hero. |
| Frostborn | Giant | Large strength and health. | A long fight. |
|  | Hoarder | Pays double gold when killed. | Tempts the hero into a hard fight. |
|  | Icecaller | While it stands, healing tiles heal nothing. | With Giants, health only goes down. |
|  | Glacier | Strength 0, huge defence. | A wall of ice. |
|  | Ice giant | +1 strength while at full health. | The first fight is the worst. |
| Devourers | Cultist | +1 strength for each 2 health it is missing. | A wounded Cultist is more dangerous. |
|  | Kindled | Its strength doubles while it is damaged. | A half kill is very dangerous. Kin around it tempt the hero to hit many. |
|  | Ash-priest | +1 strength while a monster next to it is wounded. | Hit its neighbours last. |
|  | Ember | +1 strength while another Devourer monster is next to it. | Strong in a pair. |
|  | Rekindler | When it dies, the most wounded monster next to it heals fully. | Kill it before the wounded. |
| Growers | Sprout | +1 defence for each monster next to it. | A cluster of Sprouts is a wall. |
|  | Terrace Guard | +1 strength while a monster is next to it. | Strong in company. |
|  | Monolith | Strength 0, huge defence. | Shelters the others; ignore its defence. |
|  | Hedge | +1 defence while it is on an edge. | Strongest at the walls. |
|  | Orchard | +1 strength while 2 or more monsters are next to it. | Strong in a crowd. |

Doubts: the Warden, Reader, Mourner, Bait, Ember and Rekindler are the weakest fits with their factions. The Gatekeeper only matters against the Thieves hero and jump items.

## Items

How the items are chosen: each hero gets 2 items that work amazingly with it (a), each enemy family gets 2 items that work against it (b), and every part of the game gets at least one item (c). Two kinds only: passive (always on) and active (once per level). An active happens at once, on a tile the hero chooses, or stands ready as a guard; none is a "next fight" bonus. Each effect changes one thing.

| No. | Effect | Kind |
|---|---|---|
| 1 | Each hit on the hero deals 1 less. | Passive |
| 2 | +1 defence. | Passive |
| 3 | +1 strength. | Passive |
| 4 | The hero heals 1 at each step. | Passive |
| 5 | Damage the hero deals heals it. | Passive |
| 6 | Each kill pays 1 more gold. | Passive |
| 7 | +1 strength while the sidebar is full. | Passive |
| 8 | +1 strength while the sidebar holds no other item. | Passive |
| 9 | +1 defence while the hero has full health. | Passive |
| 10 | On an edge or corner, hits on the hero deal 1 less. | Passive |
| 11 | +1 strength while the hero is in the middle cell. | Passive |
| 12 | A hit on a tile the hero did not step on deals +1 damage. | Passive |
| 13 | After a kill, the next hit on the hero deals 1 less. | Passive |
| 14 | +1 defence for each 5 gold carried, at most +2. | Passive |
| 15 | The first hit on the hero in each level deals 0. | Passive |
| 16 | Gold tiles pay 1 more. | Passive |
| 17 | Healing tiles heal 1 more. | Passive |
| 18 | When the hero uses an active (its own or an item's), it heals 1. | Passive |
| 19 | Monsters with another monster next to them hit the hero for 1 less. | Passive |
| 20 | The hero's strikes ignore 1 of the tile's defence. | Passive |
| 21 | +1 strength for a step in the same direction as the last step. | Passive |
| 22 | When the hero picks up an item, it heals 1. | Passive |
| 23 | The hero heals. | Active |
| 24 | Free hit: a chosen tile takes damage equal to the hero's strength; no strike back. | Active |
| 25 | Free kill: a chosen monster, not the boss, dies at once and pays gold. | Active |
| 26 | Free double hit: a chosen tile takes damage equal to double the hero's strength; no strike back. | Active |
| 27 | Every tile next to the hero takes damage equal to the hero's strength; no strike back. | Active |
| 28 | A chosen monster is replaced by a fresh tile; no gold. | Active |
| 29 | A guard stands ready and stops the next hit on the hero. | Active |
| 30 | The hero survives one deadly hit. | Active |
| 31 | The hero steps onto any chosen tile; a fight follows as usual. | Active |
| 32 | The hero gains gold. | Active |
| 33 | The hero's own active can be used once more this level. | Active |
| 34 | A chosen tile and the tile behind it each take damage equal to the hero's strength; no strike back. | Active |
| 35 | Stepping onto a tile that is not a monster heals a little. | Passive |
| 36 | +1 strength against a monster already damaged. | Passive |
| 37 | +1 strength against the boss. | Passive |
| 38 | +1 strength once the hero's active has been used. | Passive |
| 39 | +1 defence while the hero's active is still unused. | Passive |
| 40 | +1 defence once any item's active has been used. | Passive |
| 41 | The monster the hero steps onto gets no bonus from its neighbours. | Passive |
| 42 | Monsters cannot lower the hero's strength or defence. | Passive |
| 43 | Monsters cannot take the hero's gold. | Passive |
| 44 | A monster that has just arrived in the refill takes 1 damage. | Passive |
| 45 | A guard stands ready and stops the next loss from a monster's ability. | Active |
| 46 | The hero gets a chosen gold or healing tile from where it stands. | Active |
| 47 | A chosen tile takes damage equal to the hero's defence; no strike back. | Active |
| 48 | The hero pays gold: a chosen monster takes a big hit. | Active |
| 49 | +2 defence while every sidebar slot is full. | Passive |
| 50 | +1 strength while health is full. | Passive |
| 51 | Each hit on the hero deals 1 less while health is low. | Passive |
| 52 | +1 strength on an edge or corner. | Passive |
| 53 | +1 defence in the middle. | Passive |
| 54 | Every monster in the hero's column takes damage; no strike back. | Active |
| 55 | Every monster on the grid takes a little damage; no strike back. | Active |

### a) Two items for each hero

| Hero | Items | Why |
|---|---|---|
| Arcanists | 7, 24 | A fourth slot fills easily; the refresh gives the free hit twice. |
| Menders | 4, 17 | Every heal burns the neighbours, and these make more heals. |
| Legion | 13, 25 | A free kill keeps the streak going. |
| Bastion | 2, 9 | Defence is its damage. |
| Ascendants | 10, 12 | Edges are its home; far strikes hit harder. |
| Collision | 12, 34 | Both are about hitting two tiles. |
| Thieves | 6, 14 | More gold per kill, and gold becomes defence. |
| Rotborn | 5, 25 | Lifesteal pays its health cost; a free kill pays gold. |
| Reedstalkers | 12, 27 | The sweep hits more tiles, harder. |
| Frostborn | 9, 17 | Healing keeps health full, and full health gives defence. |
| Devourers | 29, 30 | It plays at low health and needs a safety net. |
| Growers | 2, 19 | More defence, and a crowd hits softer. |

### b) Two items against each enemy family

| Family | Items | Why |
|---|---|---|
| Arcanists | 25, 24 | Kill the Lector, hit the Apprentice from afar. |
| Menders | 25, 26 | A free kill beats the Unyielding tile; a double hit beats the Sisters' softening. |
| Legion | 19, 27 | A crowd hits softer; hit all neighbours at once. |
| Bastion | 20, 25 | Ignore defence; kill the Shield pusher. |
| Ascendants | 24, 25 | Hit or kill a Pupil before it grows. |
| Collision | 1, 31 | Less damage from the Rammer; a step reaches the Pinner. |
| Thieves | 6, 15 | Earn more than they steal; the first hit deals 0. |
| Rotborn | 6, 25 | Earn the gold back; a free kill beats the Risen tile. |
| Reedstalkers | 3, 29 | More strength for the weakened hero; a guard against the Netter. |
| Frostborn | 26, 25 | Break a Giant. |
| Devourers | 29, 30 | A guard and a safety net against the strongest hits. |
| Growers | 20, 28 | Ignore the wall's defence; replace the Monolith. |

### c) Every part of the game has an item

| Part of the game | Items |
|---|---|
| Killing | 6, 13, 25 |
| Killing without being close to the target | 12, 24, 26, 34 |
| Moving, stepping | 4, 21, 31 |
| Standing on an edge or corner | 10 |
| Standing in the middle | 11 |
| Using the hero's active | 18, 33 |
| Using an item | 18, 22 |
| Not having other items | 8 |
| A full sidebar | 7 |
| Full health | 9 |
| Low health, a deadly hit | 30 |
| Taking damage | 1, 29 |
| Taking no damage | 15 |
| Carrying gold | 14, 32 |
| Gold tiles | 16 |
| Healing tiles | 17 |
| Starting a level | 15 |
| A fresh refilled tile | 28 |
| Monsters standing next to each other | 19, 27 |
| Defence | 2, 20 |
| Strength | 3 |
| Healing | 4, 5, 23 |
| The boss | 24, 26 |
| Many kills in a row | 13 |

Special rule (owner): item 25 beats a monster that survives its first deadly hit (the Unyielding and Risen tiles). Nothing else does.

## Evidence from the card library

For each mechanic used above, the keywords that library cards with it also carry, and how many times more often than the game's average (made with `keyword_lift.py` in Three Bases). Keywords are source labels only and are never used in the game.

| Mechanic | Monsters | Items | Keywords |
|---|---|---|---|
| Lifts its neighbours | Apprentice, Drummer | none | Support (lifts the ally beside it): Runeterra x67 |
| Stronger in company | Spearman, Shield bearer, Rank captain, Captain, Wedge, Battering pair, Reader, Ember, Sprout, Terrace Guard, Orchard | 19 | Support: Runeterra x67; Flanking, Crew: Gwent x14 |
| A death does something | Scribe, Mentor, Heir, Wrecker, Spore, Mourner, Carrion, Rekindler | none | Last Breath (acts on death): Runeterra x34; Deathwish: Gwent x28 |
| Healing | Drinker, Nurse | 4, 5, 17, 22, 23 | Regeneration (heals by itself): Runeterra x37 |
| Takes less damage | Sister, Skulker, Barrel shell | 1, 10, 13, 15, 19 | Forcefield (stops the first damage): Duelyst x35; Tough (takes 1 less): Runeterra x29 |
| Survives a deadly hit | Unyielding, Risen | 30 | Rebirth (comes back once): Duelyst x74; Deathless: Runeterra x108 |
| Strikes with defence | Shield pusher | none | Formidable (strikes with its defence): Runeterra x226 |
| Cannot be harmed some ways | none | 29 | Divine: Faeria x53; Veil, Immunity: Gwent x25 |
| Takes gold | Pickpocket, Smuggler, Blight | none | Devotion: Gwent x11 (few cards) |
| Turns off an ability | Lector, Gatekeeper, Icecaller | none | Fast: Runeterra x5 (weak link) |
| Hits many tiles | none | 27, 34 | Frenzy (also hits the units beside the target): Duelyst x14 |
| Kills outright | none | 25 | Touch of Death: Inscryption x33; Deathtouch: Faeria x28 |
| Hits from afar | none | 24, 26 | Overwhelm (extra damage goes past the target): Runeterra x7 (weak link) |
| Moves | none | 31 | Flying (moves over things): Duelyst x15 |

No clear keyword: lowering the hero's stat (Netter, Hook, Pinner), defence gain (Palisade, Glacier, Hedge, Monolith, Wedge; items 2, 9, 14), gold gain (Hoarder, Bait, Pilgrim, Granary; items 6, 16, 32).
