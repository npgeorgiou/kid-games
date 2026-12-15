# Enemies and items to pick from (dungeon-solo)

Claude's suggestions, built from each faction's idea and mechanisms in `kernel_factions.md` (Three Bases), for the owner to pick. Rules 1-14 in `design.md` hold: tiles never move, no marks, no summons, nobody knows the next tile, every effect changes one thing.

## Enemy families

One faction per family. A family is a team of 2 or 3 different monsters whose abilities work together on the grid; the boss has two of the family's abilities. Each ability changes one thing.

| Family | Monster | Ability | How the team works together |
|---|---|---|---|
| Arcanists | Apprentice | Its hit has +1 strength for each active the hero has used this level. | The Lector shuts the hero's active; the Warden grows when the hero does use one; the Apprentice punishes it. The hero loses either way. |
| | Warden | +1 defence each time the hero uses an active. | |
| | Lector | While it stands, the hero's active does nothing. | |
| Menders | Sister | A neighbouring monster the hero fights takes 1 less damage. | Sisters stand next to the others and soften every hit; the Drinker heals itself; the Unyielding one comes back from a deadly hit. Killing the front costs many steps. |
| | Drinker | Its hit heals it by what it dealt. | |
| | Unyielding | Survives its first deadly hit with 1 health. | |
| Legion | Recruit | +1 strength for each other monster next to it. | A full grid makes every Recruit strong and every Shieldman hard; the Drummer lifts the Recruits next to it. Kill the Drummer first. |
| | Shieldman | +1 defence while 2 or more monsters are next to it. | |
| | Drummer | Monsters next to it have +1 strength. | |
| Bastion | Palisade | Strength 0, high defence. | The Palisade wall hides the Guard behind it; the Guard hits hard for its defence; the Gaoler lowers the hero's defence so the next fight hurts. |
| | Guard | Strikes with its defence instead of its strength. | |
| | Gaoler | Its hit lowers the hero's defence for the next fight. | |
| Ascendants | Pupil | +1 strength each time it survives a hit. | Hitting a Pupil without killing it makes it grow; the Mentor passes a dead tile's strength on; the Elder is strong in the sheltered middle. |
| | Mentor | When it dies, a neighbouring monster gains its strength. | |
| | Elder | +1 strength while it is in the middle cell. | |
| Collision | Anchor | Takes no damage except from the hero's step onto it. | The Anchor is safe from the hero's far strikes and double hits; the Ram strikes through defence; the Bulwark covers its neighbours. |
| | Ram | Its hit ignores the hero's defence. | |
| | Bulwark | Neighbouring monsters take 1 less damage from hits that were not a step. | |
| Thieves | Pickpocket | Its hit takes 1 gold from the hero. | The Pickpocket empties the purse; the Burglar hits hard when it sits on an edge; the Fence pays nothing, so a rich hero gains nothing from it. |
| | Burglar | +2 strength while it is on an edge or corner. | |
| | Fence | Pays no gold when killed; hits for 1 less. | |
| Rotborn | Blight | While it stands, every kill pays 1 less gold. | The Blight starves the hero; the Spore feeds its neighbours when it dies, so killing it in the middle of a crowd helps the rest. |
| | Spore | When it dies, each neighbouring monster gains +1 strength. | |
| Reedstalkers | Netter | Its hit lowers the hero's strength for the next fight. | The Netter and the Hook weaken the hero in two ways; the Skulker hides behind them and is hard to reach. |
| | Hook | Its hit lowers the hero's defence for the next fight. | |
| | Skulker | Takes 1 less damage while a monster is next to it. | |
| Frostborn | Giant | Plain big strength and health. | A Giant is a long fight; the Hoarder pays double gold, tempting the hero into a hard fight; the Icecaller makes the hero's strike weak after it. |
| | Hoarder | Pays double gold when killed. | |
| | Icecaller | Its hit halves the hero's strength for the next fight. | |
| Devourers | Cultist | +1 strength for each point of health it is missing. | A wounded Cultist is the most dangerous; the Furnace-tender makes a dying tile feed its neighbour. |
| | Furnace-tender | When it dies, a neighbouring monster doubles its strength. | |
| Growers | Sprout | +1 defence for each other monster next to it, at most 2. | The Sprouts make a wall of defence; the Terrace Guard hits hard in company; the Monolith has no strength but a huge defence and shelters its neighbours. |
| | Terrace Guard | +1 strength while a monster is next to it. | |
| | Monolith | Strength 0, huge defence. | |

The Fence, Icecaller and Furnace-tender are the weakest fits with the faction; Claude is unsure of them.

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
| Arcanists | 27, 26 | Kill the Lector; cut through the Warden's defence. |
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

Open: whether "destroyed at once" and "kills any tile" beat a monster that survives its first deadly hit (the Unyielding tile).
