Status: draft

Working folder name `dungeon-solo`. The Greek name and the setting are open (Open questions).

Marks: **owner** = decided by the owner. **new** = suggestion, not decided. **open** = not decided.

## Sources

Read: `docs/design-rules.md` (all); `docs/brief.txt` parts 1, 3, 5, 7 and the headings of part 2; `docs/proposals.md` "What Tower Builder taught"; `docs/sounds.md`.
Not yet read, to read before this draft goes to review: `docs/brief.txt` part 2 text and the catalogue entries it points to; `tools/ui-design/README.md`.
Researched: nothing; the setting is open.
Mechanic families for abilities: Three Bases (`docs/three-bases-source.md`).

## 1. Sheet

You stand on one tile of a 3x3 grid of tiles. Each step moves you onto the tile next to you: up, down, left or right, never diagonally. A step onto a monster starts a fight in which you and the monster hit each other at the same time. The tile you leave is at once filled with a random new tile. After a fixed number of kills the boss tile appears; killing it ends the level. What gets in the way: monsters hit back, your health runs out, and you cannot skip a tile you step on. (owner)

| Row | Content |
|---|---|
| Fantasy | open |
| Toy | open |
| Seconds loop | Step onto a neighbouring tile; it happens (fight, gold, healing, item); the tile you left is refilled. (owner) |
| Minutes loop | One level: steps and kills until the boss appears, then the boss fight; killing the boss ends the level. The run ends when health reaches 0. Retry: open (see Open questions). (owner) |
| Days loop | Gold carries to the next level, where items are bought before it starts; the score of a run is the gold collected. Progress across sessions: open. (owner) |
| Mechanics | See part 2, core mechanics. |
| Dynamics | open; found in the prototype. |
| Kinds of fun | open |
| Competence | open |
| Autonomy | Which neighbouring tile to step onto; which items to buy. (owner) |
| Relatedness | open |
| Mastery | A higher score, which is more gold collected. (owner) |
| What would kill the fun | open |
| Prototype must answer | How many kills before the boss feels right. Whether four sides give enough choice. Whether a fight where both hit at once is understood by the child. (new) |

## 2. Full design

1. **Player role and fantasy.** One hero. The setting and who the hero is are open.
2. **Core loop.** Step, resolve the tile, refill. (owner)
3. **Core mechanics.** (owner unless marked)
   - The board is a 3x3 grid of tiles. There are no cards.
   - The hero stands on one tile. A step goes to a tile next to it: up, down, left or right. Diagonal steps do not exist.
   - The tile the hero leaves is refilled at once with a random tile.
   - A step onto a monster tile is a mutual strike: hero and tile strike each other at the same time, each with its own strength against the other's defence.
   - There are no trap tiles.
   - The hero does not level up. The hero's strength, defence, health and items are shown in a sidebar; how they are shown without numerals is open.
   - Some killed tiles drop an item. The sidebar holds three items.
   - Killed tiles pay gold. Gold carries to the next level; at the start of a level the hero buys items with it.
   - Every ability of a hero, tile or item is a mechanic family from the 12 Three Bases factions and the card library. The number of heroes is open; there are several.
   - The tile kinds and what each pays: open. (new, for the review: monster, healing, gold, item, boss)
4. **Objective and success.** Kill the boss to finish a level. (owner)
5. **Level structure.** The boss comes through the refill: after a fixed number of killed tiles, the next refilled tile is the boss and stays on the grid until killed. The number is found in play. Each level is harder than the one before: the random refill draws more dangerous tiles. (owner)
6. **Difficulty curve.** One new rule at a time: open.
7. **Game elements.** Hero, tiles, boss, items, gold, sidebar. Their pictures: open.
8. **Player feedback.** open
9. **Failure, retry and recovery.** The run ends when the hero's health reaches 0. What the player sees and how retry works: open.
10. **Session length and replayability.** open
- **Quantities.** Health, strength, defence and gold are shown without numerals, by the rules in `docs/design-rules.md`: open.
- **Screens, buttons, cues, voice lines, sounds, period and place:** open.

## 3. Completeness check

1. First minute: open (needs the setting and tile kinds).
2. Actions: step onto a neighbouring tile; buy items at the start of a level. Part 2, core mechanics.
3. Rules for the result of each action: the mutual strike; the rest is open per tile kind.
4. Objective: kill the boss. Part 2, objective.
5. Interesting decisions: which neighbour to step onto; which items to buy. Depth: open.
6. What goes wrong and recovery: health reaches 0; recovery open.
7. Later levels: more dangerous refill. Part 2, level structure.
8. Success, failure, cause and effect: open.
9. Why another attempt: a higher gold score. Detail: open.
10. What to build: open until the rows above are filled.

## 4. Prototype results

None yet.

## Suggestions (new, not decided)

- Every monster tile pays when killed (gold, healing or an item); a harder tile pays more.
- A tile ability can fire when the hero steps onto it, when it is killed, when it appears in a refill, or after each step of the hero.
- A tile ability can hurt the hero by a fixed amount, heal the hero, give gold, give the hero a guard that stops the next hit, swap places with a neighbouring tile, or lower the hero's strength for the next fight.
- A rule gives each tile its strength and defence by what it pays and what its ability is worth, as Three Bases does for units (`docs/three-bases-source.md`, the stat budget).

## Open questions

1. Setting and period (one Greek period and region), the Greek name of the game, and who the hero is.
2. How the sidebar shows health, strength, defence, gold and items without numerals.
3. The monsters: the design rules say conflict is abstract and not frightening, so how a monster looks and what "kill" looks like.
4. The run ends at health 0: the design rules say failure is informative, retry is immediate and unrelated progress is never erased. What a retry keeps.
5. Whether a parent override applies (the rules require one for level unlocks).
6. Number of kills before the boss.
7. The heroes: how many and what each does.
8. The tile kinds, what each pays, and what items do and cost.
9. The idea, the fantasy and the look of the game.
