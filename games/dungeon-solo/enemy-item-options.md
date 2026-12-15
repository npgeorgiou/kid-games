# Enemies and items to pick from (dungeon-solo)

Claude's suggestions, built from each faction's idea and mechanisms in `kernel_factions.md` (Three Bases), for the owner to pick. Rules 1-14 in `design.md` hold: tiles never move, no marks, no summons, nobody knows the next tile, every effect changes one thing.

## Rules for families

1. A family is written in this order: its idea (the theme), what it does (its mechanics), then each monster and how it works with the others and against the hero. (owner)
2. A family is a team of 2 or 3 different monsters whose abilities help each other, make the hero's life hard, or build a trap on the grid. (owner)
3. Rules 1-14 of the hero hold for tiles: tiles never move, no marks, no summons, no remains, nobody knows the next tile. (owner)
4. Each ability changes one thing: the tile's own stat or health, the hero's stat, health or gold, or the hero's active. (new)
5. Every stat is 0-10, and a bonus a tile gets from its neighbours is at most +2 in total. (new)
6. The hero's active and each item's active are used once per level, so an ability never counts them as a repeating trigger: at most it reads "the hero has used its active". (owner rule, new use)
7. A trigger is something the child can see on the grid or in the sidebar: neighbours, edge, middle, a kill, a stat, the hero's health or gold. (new)
8. A hit that takes from the hero takes at most 1 of a stat or of gold, and the stat comes back after the next fight; gold never goes below 0. (new)
9. No ability stops the hero from striking when it steps onto a tile. (new)
10. In every team at least one monster can be answered by a hero tool (a far strike, a kill, an item), and at least two monsters work through their neighbours. (new)
11. The boss has two abilities of its family and bigger stats; neither stops the hero from winning. (new)

## Enemy families

| Family | Idea | Mechanics |
|---|---|---|
| Arcanists | Scholars of the Lantern College who write their army in ink. | Lift each other, copy each other, silence. |
| Menders | The Salt Sisters, healers who will not let their own fall. | Heal, drain, survive. |
| Legion | A citizen levy: many bodies, strong together. | Strength and defence from crowds. |
| Bastion | Pass guards who wall the gate. | Walls with no strength, hits with defence, chains. |
| Ascendants | Champions raised in the sheltered back courts. | Grow while sheltered, pass strength on. |
| Collision | Ram crews that fight by shoving. | Immune to side hits, hits through defence. |
| Thieves | The Night Market guild of spies and pickpockets. | Steal gold, slip in from the edges. |
| Rotborn | Fungus folk who spread through the camp. | Starve the hero, spread strength. |
| Reedstalkers | Marsh hunters who weaken before they strike. | Weaken the hero two ways, hide. |
| Frostborn | Ice clans who store everything and march with giants. | Big tiles, hoarded gold, no mending. |
| Devourers | Fire worshippers who feed their own to the furnace. | Strength from wounds, feeding neighbours. |
| Growers | Terrace farmers who raise living walls. | Defence from neighbours, stone guards. |

### Monsters and how they work together

| Family | Monster | Ability | With the others and against the hero |
|---|---|---|---|
| Arcanists | Lector | While it stands, the hero's active does nothing. | Stand next to Apprentices and the hero cannot use its active to break the knot. Kill it first or use an item. |
| | Apprentice | Monsters next to it have +1 strength. | Makes the Lector and Scribe hit harder. A far strike removes it from afar. |
| | Scribe | +1 strength when a neighbouring monster dies. | Killing the tiles around it feeds it; the hero kills it first or from afar. |
| Menders | Sister | Neighbouring monsters take 1 less damage from the hero. | A Sister beside the Unyielding tile makes it a long fight. Kill Sisters first. |
| | Drinker | Its hit heals it by 1. | Gets harder the longer the hero stays. |
| | Unyielding | Survives its first deadly hit with 1 health. | Only a destroy-at-once or kill-any-tile item beats that. |
| Legion | Recruit | +1 strength for each monster next to it. | A full grid makes it strong; killing its neighbours first weakens it. |
| | Shieldman | +1 defence while 2 or more monsters are next to it. | Crowds make it hard; a hit on every neighbour at once helps. |
| | Drummer | Monsters next to it have +1 strength. | Kill the Drummer first. |
| Bastion | Palisade | Strength 0, high defence. | A wall that costs steps and pays little. |
| | Guard | Strikes with its defence; +1 defence for each Palisade next to it. | A Guard behind Palisades hits hard. |
| | Gaoler | Its hit lowers the hero's defence for the next fight. | The fight after it hurts more. |
| Ascendants | Pupil | +1 strength each time it survives a hit. | Hit it hard or not at all. |
| | Mentor | When it dies, a neighbouring monster gains +1 strength. | Kill it where its neighbours are weak. |
| | Elder | +1 strength while it is not on an edge. | The sheltered middle is the Elder's place. |
| Collision | Anchor | Takes no damage except from the hero's step onto it. | Far strikes and side hits do nothing; the hero must step. |
| | Ram | Its hit ignores the hero's defence. | Defence heroes are weak against it. |
| | Bulwark | Neighbouring monsters take 1 less damage from hits that are not a step. | Covers the Anchor and the Ram from far strikes. |
| Thieves | Pickpocket | Its hit takes 1 gold from the hero. | Hurts a rich hero. |
| | Burglar | +2 strength while it is on an edge. | Dangerous at the edges, gentle in the middle. |
| | Smuggler | While it stands, gold tiles pay 1 less. | With the Pickpocket, the purse stays empty. |
| Rotborn | Blight | While it stands, every kill pays 1 less gold. | Starves the hero over a long level. |
| | Spore | When it dies, each neighbouring monster gains +1 strength. | Kill it where no monster is next to it. |
| Reedstalkers | Netter | Its hit lowers the hero's strength for the next fight. | The next fight is harder. |
| | Hook | Its hit lowers the hero's defence for the next fight. | With the Netter, the next fight is much harder. |
| | Skulker | Takes 1 less damage while a monster is next to it. | Hides behind the Netter and the Hook. |
| Frostborn | Giant | Large strength and health. | A long fight. |
| | Hoarder | Pays double gold when killed. | Tempts the hero into a hard fight. |
| | Icecaller | While it stands, healing tiles heal nothing. | With Giants, health only goes down. |
| Devourers | Cultist | +1 strength for each 2 health it is missing. | A wounded Cultist is more dangerous. |
| | Furnace-tender | When it dies, a neighbouring monster gains +2 strength. | Killing it near a Cultist feeds it. |
| Growers | Sprout | +1 defence for each monster next to it. | A cluster of Sprouts is a wall. |
| | Terrace Guard | +1 strength while a monster is next to it. | Strong in company. |
| | Monolith | Strength 0, huge defence. | Shelters the others; use an item that ignores defence. |

Doubts: Rotborn and Devourers have two monsters, not three. Claude is least sure of the Smuggler, the Icecaller and the Furnace-tender.

## Items

How the items are chosen: each hero gets 2 items that work amazingly with it (a), each enemy family gets 2 items that work against it (b), and every part of the game gets at least one item (c). Two kinds only: passive (always on) and active (once per level). Each effect changes one thing. Some items serve several heroes, families and parts.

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
| 24 | A guard stops the next hit on the hero. | Active |
| 25 | The next strike has double strength. | Active |
| 26 | The next strike ignores the tile's defence. | Active |
| 27 | The next strike kills any tile. | Active |
| 28 | The next monster fought deals no damage. | Active |
| 29 | The hero survives one deadly hit. | Active |
| 30 | The next monster stepped onto is destroyed at once. | Active |
| 31 | The next kill pays double gold. | Active |
| 32 | The hero's active can be used once more this level. | Active |
| 33 | The hero steps onto any chosen tile. | Active |
| 34 | Every monster next to the hero takes damage equal to the hero's strength, without a step. | Active |
| 35 | A chosen monster tile is replaced by a fresh tile; no gold. | Active |
| 36 | The next gold or healing tile pays twice. | Active |

### a) Two items for each hero

| Hero | Items | Why |
|---|---|---|
| Arcanists | 7, 25 | A fourth slot fills easily; the refresh doubles the double strike. |
| Menders | 4, 17 | Every heal burns the neighbours, and these make more heals. |
| Legion | 13, 28 | Safe fights keep the streak going. |
| Bastion | 2, 9 | Defence is its damage. |
| Ascendants | 10, 12 | Edges are its home; far strikes hit harder. |
| Collision | 12, 34 | Both are about hitting tiles that were not stepped on. |
| Thieves | 6, 31 | More gold per kill, then a double payout. |
| Rotborn | 5, 31 | Lifesteal pays its health cost; a destroyed tile pays double. |
| Reedstalkers | 12, 34 | The sweep hits more tiles, harder. |
| Frostborn | 9, 17 | Healing keeps health full, and full health gives defence. |
| Devourers | 29, 24 | It plays at low health and needs a safety net. |
| Growers | 2, 19 | More defence, and a crowd hits softer. |

### b) Two items against each enemy family

| Family | Items | Why |
|---|---|---|
| Arcanists | 27, 25 | Kill the Lector first; break a boosted Apprentice. |
| Menders | 25, 30 | Break through the Sisters and the Unyielding tile. |
| Legion | 19, 34 | A crowd hits softer; hit all of them at once. |
| Bastion | 20, 26 | Ignore defence. |
| Ascendants | 27, 25 | Kill a Pupil before it grows. |
| Collision | 1, 33 | Less damage against the Ram; a step reaches the Anchor. |
| Thieves | 6, 15 | Earn more than they steal; the first hit deals 0. |
| Rotborn | 6, 31 | Earn the gold back. |
| Reedstalkers | 3, 28 | More strength for the weakened hero; a free fight. |
| Frostborn | 25, 27 | Break a Giant. |
| Devourers | 28, 24 | No damage from the strongest hit. |
| Growers | 26, 30 | Ignore the wall's defence; destroy the Monolith. |

### c) Every part of the game has an item

| Part of the game | Items |
|---|---|
| Killing | 6, 13, 31 |
| Killing without being close to the target | 12, 34 |
| Moving, stepping | 4, 21, 33 |
| Standing on an edge or corner | 10 |
| Standing in the middle | 11 |
| Using the hero's active | 18, 32 |
| Using an item | 18, 22 |
| Not having other items | 8 |
| A full sidebar | 7 |
| Full health | 9 |
| Low health, a deadly hit | 29 |
| Taking damage | 1, 24 |
| Taking no damage | 15, 28 |
| Carrying gold | 14 |
| Gold tiles | 16, 36 |
| Healing tiles | 17, 36 |
| Starting a level | 15 |
| A fresh refilled tile | 35 |
| Monsters standing next to each other | 19, 34 |
| Defence | 2, 20, 26 |
| Strength | 3, 25 |
| Healing | 4, 5, 23 |
| The boss | no item yet |
| Many kills in a row | 13 |

Special rule (owner): items 27 and 30 beat a monster that survives its first deadly hit. Nothing else does.
