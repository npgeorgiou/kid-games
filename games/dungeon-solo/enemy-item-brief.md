# Brief: monster families and item effects for dungeon-solo (for a fresh agent)

You work alone and fresh. Another writer already made monster families and items; you must not read them (do not open `games/dungeon-solo/enemy-item-options.md`). The owner will compare your result with theirs and pick.

## The task

1. For each of the 11 monster families (the 12 Three Bases factions, with Rotborn and Devourers as one family) write one monster family: its idea (theme), what it does (mechanics), and 3 different units, each with one ability and how it works with the other two and against the hero, and the boss on top. Also two boss abilities taken from the family's monsters.
2. Write a list of item effects (passive: always on; active: once per level). Then check three things and show them as tables: every hero has 2 items that work amazingly with it; every family has 2 items that work against it or temper it; every part of the game (killing, killing from afar, moving, standing on an edge or in the middle, using an item, using the hero's active item, having no other items, a full sidebar, full or low health, gold, healing tiles, refill, the boss, and anything else you can think of) has at least one item that does something with it.
3. Finish with a list of ideas that need a new rule.

## The game (read `games/dungeon-solo/design.md` up to the heading "## 3. Completeness check", then the section "Mechanic families": the rules 1-14 and the hero table)

3x3 grid of tiles; the hero steps up, down, left or right onto a neighbour; a step onto a monster is a mutual simultaneous strike; the left cell is refilled at once with a fresh random tile; tiles never move; no marks, no remains, no summons; nobody knows the next tile. After N kills a boss tile appears. Killed tiles pay gold. The hero never levels up. The player is a very capable four-year-old on a touchscreen; no numerals are shown.

## Rules for monsters and families

1. A family is a team of 3 different units, with the boss on top, in which every unit works with every other, whose abilities help each other, make the hero's life hard, or build a trap on the grid.
2. Hero rules 1-14 hold for tiles too: tiles never move, no marks, no summons, no remains, nobody knows the next tile; a monster keeps its damage until it dies; family rules 13 to 19 of `enemy-item-options.md` add what is allowed and not.
3. Each ability changes one thing: the tile's own stat or health, the hero's stat, health or gold, or the hero's active item.
4. Every stat is 0-10; a bonus a tile gets from its neighbours is at most +2 in total.
5. The hero's active item and each item's active are used once per level, so an ability never counts them as a repeating trigger.
6. A trigger is something the child can see on the grid or in the sidebar.
7. A monster that takes from the hero's stats does it as an aura: only while it is alive.
8. No ability stops the hero from striking when it steps onto a tile.
9. In every team at least one monster can be answered by a hero tool, and at least two monsters work through their neighbours.
10. A death can trigger an effect and a tile can survive its first deadly hit; a dead tile never returns as a new tile.

## Rules for items

Two kinds only: passive (always on, adds at most +2 to a stat) and active (once per level). An active happens at once, on a tile the hero chooses (a free target), or stands ready as a guard; "the next fight" bonuses are not wanted. Each effect changes one thing. Write effects only: no names, no flavour, no library numbers in the tables.

## Where to find the Three Bases data

Read `docs/three-bases-source.md` first (how to clone the repo, where each file is). The files that matter:
- `factions/roster/work/kernel_factions.md`: per faction the idea sentence, "Who they are", "Mechanisms of the old idea", "Kernel" and "What of it acts on enemy units".
- `docs/three-bases-keyword-lift.md`: for each faction's concepts, the keywords the cards with the concept also carry; made by `library/cards_db/keyword_lift.py` in the clone.
- Library categories for monsters and items: card table categories `monster` and `boss` (Slay the Spire, Into the Breach, Duelyst) and `relic` and `item` (Slay the Spire, Duelyst, Runeterra, Inscryption, Into the Breach), with `ask.py` in `library/cards_db`.
- `factions/keyword-index.md` and `keyword-index-always.md`: ideas from other card games.

Mark anything not taken from these files as your own idea.

## Output

Write `/home/claude/out/agent-enemies-items.md`: tables only, plain English, one line per cell.
