# Enemies and items to pick from (dungeon-solo)

All of this is Claude's suggestion built from the Three Bases files, for the owner to pick. Rules 1-11 in `design.md` hold: tiles never move, no marks, no summons, nobody knows the next tile, every effect changes one thing.

## How many enemies per level

What the sources say:

| Source | What it shows |
|---|---|
| Slay the Spire | The first 3 monster fights of the first act are drawn from an easy pool; the rest from a hard pool. Boss at the end of each act. |
| Into the Breach | Missions ask to kill 5 (easy) or 7 (normal) enemies; about 7 enemies are on the board at once. Every island has 4 missions, then the headquarters fight. |
| Mini Rogue (3x3 room grid) | 4 floors, a boss on each floor. |

Suggestion (Claude's; the owner said the number is found in play):

| Level | Kills before the boss | Enemy families on the grid |
|---|---|---|
| 1 | 6 | 1 family |
| 2 | 8 | 2 families |
| 3 | 10 | 3 families |
| 4 and later | +2 per level, up to 14 | 3 families, the strongest of each |

Why: a 3x3 grid holds 8 other tiles, so level 1 needs fewer kills than one full grid; each level adds one new family, like the easy-then-hard pools of Slay the Spire.

## Enemy families (one faction per family)

Each monster has one ability, the boss two. The ability comes from the faction's "acts on enemy units" list in `kernel_factions.md`. Abilities that move tiles, summon, mark or work over time are left out.

| Family | Monster ability | From the faction's list | Usable here |
|---|---|---|---|
| Arcanists | While this tile is on the grid, the hero's active does nothing. | Silence | Yes |
| Menders | Its hit heals it by what it dealt. | Lifesteal / drain | Needs a rule: a monster keeps its health after a fight |
| Legion | Many small tiles: low strength, low health, little gold. | Small repeatable damage | Yes, stats only |
| Bastion | Its hit lowers the hero's defence for the next fight. | Stat loss | Yes |
| Ascendants | Large strength and health, no ability. | Ranged, Move, Can't move | Stats only: tiles never move |
| Collision | Its hit ignores the hero's defence. | Deal damage | Claude's reading |
| Thieves | Its hit takes 1 gold from the hero. | Steal from the opponent | Yes |
| Rotborn | Large strength, no ability. | Destroy outright, Board wipe | Stats only |
| Reedstalkers | Its hit lowers the hero's strength for the next fight. | Make a unit weaker | Yes |
| Frostborn | The hero's strength is 0 in the fight with it. | Attack set to 0 | Doubtful: the hero cannot kill it |
| Devourers | None found. | Banish | Stats only |
| Growers | High defence, no ability. | Can't move | Stats only |

Next step for enemies, if picked: the keyword script on these concepts, and a fresh agent that sees only the rules.

## Items

Two kinds only: passive (always on) and active (once per level). Evidence from the card library, counted by what the cards do:

| Source | Cards | What they do most |
|---|---|---|
| Slay the Spire relics (always on) | 179 | 22 act when the hero is hit; 16 take less damage; 24 give a resource |
| Slay the Spire potions (used once) | 42 | 40 are one-shot; 11 raise power; 5 give block; 5 deal damage |
| Duelyst items | 62 | 31 give attack; 5 take less damage; 4 give defence |
| Runeterra items | 56 | all are activated |

Passive items (each adds at most +2 to one stat):

| Item | Effect | Evidence |
|---|---|---|
| Plate | Each hit on the hero deals 1 less. | Slay the Spire relics 16 of 179, Duelyst items 5 of 62 |
| Whetstone | +1 strength. | Duelyst items 31 of 62 |
| Shield | +1 defence. | Duelyst items 4 of 62, Runeterra items 7 of 56 |
| Herb | The hero heals 1 at each step. | Slay the Spire relics: act each turn 38 of 179 |
| Leech | Damage the hero deals heals it. | Three Bases faction list: lifesteal |
| Purse | Each kill pays 1 more gold. | Slay the Spire relics: resource gain 24 of 179 |

Active items (once per level):

| Item | Effect | Evidence |
|---|---|---|
| Healing potion | The hero heals. | Three Bases faction list: restore health |
| Guard | A guard stops the next hit. | Slay the Spire potions: block 5 of 42 |
| Fury | The next strike has double strength. | Slay the Spire potions: power 11 of 42 |
| Sunder | The next strike ignores the tile's defence. | No faction has it |
| Blow | The next strike kills any tile. | No faction has it |
| Frost | The next monster fought deals no damage. | Three Bases faction list: attack set to 0 |
| Last breath | The hero survives one deadly hit. | Cheat death: Rebirth x75, Deathless x108 |
| Purge | The next monster stepped onto is destroyed at once. | Destroy outright: Touch of Death x33, Deathtouch x28 |

Next step for items, if picked: the keyword script on these concepts, and a fresh agent that sees only the rules.
