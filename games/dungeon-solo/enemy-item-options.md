# Enemies and items to pick from (dungeon-solo)

Claude's suggestions, built from each faction's idea and mechanisms in `kernel_factions.md` (Three Bases), for the owner to pick. Rules 1-11 in `design.md` hold: tiles never move, no marks, no summons, nobody knows the next tile, every effect changes one thing.

## Enemy families

One faction per family. Each monster has one ability, the boss two. An ability changes one thing: the hero's stat, health or gold, or the tile's own stat.

| Family | Monster ability | Changes | From the faction's idea |
|---|---|---|---|
| Arcanists | While this tile is on the grid, the hero's active does nothing. | Hero active | Silence |
| Menders | The first time it would die, it survives with 1 health. | Own health | Last Stand |
| Legion | +1 strength for each other monster next to it. | Own strength | Muster |
| Bastion | It strikes with its defence instead of its strength. | Own strength | Brace |
| Ascendants | +1 strength each time it survives a hit from the hero. | Own strength | Veteran |
| Collision | It takes no damage from anything except the hero's own step. | Own health | Anchored: can't be pushed, takes no collision damage |
| Thieves | Its hit takes 1 gold from the hero. | Hero gold | Theft |
| Rotborn | While this tile is on the grid, every kill pays 1 less gold. | Hero gold | Blight: lowers the enemy's supply |
| Reedstalkers | Its hit lowers the hero's strength for the next fight. | Hero strength | Make a unit weaker |
| Frostborn | It pays double gold when killed, and has plain big stats. | Own gold | Treasury, Big buys |
| Devourers | +1 strength for each point of health it is missing. | Own strength | Furnace: strength grows as the fire burns down |
| Growers | +1 defence for each other monster next to it, at most 2. | Own defence | Foundations |

Open for the owner: Menders, Ascendants and Devourers need a monster to keep its damage after a fight it survives. Collision's monster only matters against heroes that hit more than one tile.

## Items

Two kinds only: passive (always on) and active (once per level). Each effect changes one thing.

Passive effects (each adds at most +2 to one stat):

| Effect | Changes |
|---|---|
| Each hit on the hero deals 1 less. | Damage taken |
| +1 strength. | Strength |
| +1 defence. | Defence |
| The hero heals 1 at each step. | Health |
| Damage the hero deals heals it. | Health |
| Each kill pays 1 more gold. | Gold |

Active effects (once per level):

| Effect | Changes |
|---|---|
| The hero heals. | Health |
| A guard stops the next hit on the hero. | Damage taken |
| The next strike has double strength. | Strength |
| The next strike ignores the tile's defence. | Defence of the tile |
| The next strike kills any tile. | Strike |
| The next monster fought deals no damage. | Damage taken |
| The hero survives one deadly hit. | Health |
| The next monster stepped onto is destroyed at once. | Strike |

Where they come from: Slay the Spire relics (always on) are the passive effects; its potions (used once) and Three Bases' lists of single-use effects are the active ones.
