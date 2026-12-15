# Hero ideas to pick from (dungeon-solo)

Three sets: the current ideas in `design.md`, Claude's new ideas, and a fresh agent's ideas (it saw only the rules and the Three Bases files in `hero-brief.md`; its evidence is in `hero-agent-notes.md`). Pick per faction. Sizes are set in the prototype.

## Current ideas

| Faction | Passive | Active |
|---|---|---|
| Arcanists | Items cost 1 less in the shop. | The last active item used this level can be used once more. |
| Menders | Whenever the hero is healed, every tile next to it takes a little damage. | The hero heals. |
| Legion | Strength rises with each kill in a row until a step is not a kill. | If the next strike kills, the hero strikes a neighbouring tile again without stepping. |
| Bastion | The hero strikes with its defence instead of its strength. | The next hit on the hero is absorbed. |
| Ascendants | +1 strength while the hero has a guard. | The hero gets a guard that stops the next hit. |
| Collision | When the hero fights a tile, the tile behind it in line takes a little damage. With no tile behind: nothing. | The hero shoves a chosen neighbouring tile into the cell behind it: both tiles take damage equal to the hero's strength, and the hero is not hit. |
| Thieves | None yet: Foresight is out (rule 11). | The hero jumps to any chosen tile and fights it, with extra damage. |
| Rotborn | Every tile on the grid has 1 less strength. | The hero loses health; a chosen tile is destroyed at once. Whether it pays gold: open. |
| Reedstalkers | A tile that takes damage from the hero and survives loses 1 strength for the level. | Every tile next to the hero takes a little damage. |
| Frostborn | The hero heals a little at each step. | The next monster the hero fights deals no damage. |
| Devourers | +1 strength for each point of health missing. | The hero loses health; its strength doubles for the next fight. |
| Growers | +1 defence while 3 or more tiles are next to the hero (everywhere but a corner). | The hero's defence doubles for the next fight. |

## Claude's new ideas

| Faction | Passive | Active |
|---|---|---|
| Arcanists | +1 strength while the sidebar holds 3 items. | The last active item used this level can be used once more. (Repeat trigger: Defect 35% of cards.) |
| Menders | Whenever the hero is healed, every tile next to it takes 1 damage. | The next deadly hit leaves the hero with 1 health. |
| Legion | Same as current | Same as current |
| Bastion | Each hit on the hero deals 1 less. | The next fight is struck with defence instead of strength. |
| Ascendants | Same as current | Same as current |
| Collision | Same as current | Same as current |
| Thieves | When the sidebar is full, a dropped item turns into gold. | The hero jumps to any chosen tile and fights it with extra damage. |
| Rotborn | Same as current | Same as current |
| Reedstalkers | Same as current | Same as current |
| Frostborn | Same as current | Same as current |
| Devourers | Same as current | Same as current |
| Growers | Same as current | Same as current |

## Fresh agent's ideas

| Faction | Passive | Active |
|---|---|---|
| Arcanists | The fight right after a step onto a non-monster tile has +1 strength. | The next gold or healing tile pays or heals a second time. |
| Menders | Killing a tile heals 1 health. | In the next fight the hero cannot fall below 1 health. |
| Legion | +1 defence per 2 monsters among the neighbours. | The next fight the hero strikes first; a tile that dies never strikes back. |
| Bastion | +1 defence for each fight in a row without losing health; resets when health is lost. | The next fight is struck with defence instead of strength. |
| Ascendants | +1 strength on an edge tile, +2 on a corner, nothing in the middle. | Strike a chosen monster in the hero's row or column that is not next to it; it does not strike back (the teleporting strike). |
| Collision | When the hero hits a monster, the tile straight behind it takes the same hit (a tile beside it at the edge); it does not strike back. | Tap two touching monsters; each takes one hit with the hero's strength. |
| Thieves | Every kill pays 1 more gold. | Step onto any tile, not only a neighbour; a fight follows as usual. |
| Rotborn | A monster that is already hurt strikes 1 weaker. | Pay 1 health; in the next fight any hit that wounds the tile kills it. |
| Reedstalkers | +1 strength against a monster that has no other monster next to it. | The hero hits every monster in its row once, without stepping; they do not strike back. |
| Frostborn | Stepping onto a gold tile also heals 1 health. | A chosen neighbour monster has strength 0 in the fight with it. |
| Devourers | +1 strength for every 2 health missing, up to 10. | Pay 2 health; in the next fight strength doubles, up to 10. |
| Growers | +1 strength while at least 2 of the neighbours are not monsters. | In the next fight, defence +2. |
## Collision passive: five suggestions (Claude's, from the faction's ideas)

| Passive | Faction idea it comes from |
|---|---|
| +1 strength when the step goes in the same direction as the last step. | Rams: roll straight down the lane |
| When the hero kills a monster, each monster next to the dead tile takes 1 damage. | Hits my own side too |
| When one hit of the hero damages two or more tiles, the hero heals 1. | Push draw: a reward when a push moves 2 or more |
| +1 defence while the hero stands in the middle cell. | Anchored: can't be pushed |
| +1 strength against a monster that has 2 or more monsters next to it. | Collision: crowds crash into each other |
