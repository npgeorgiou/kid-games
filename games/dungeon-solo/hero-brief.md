# Brief: ideas for the 12 heroes of dungeon-solo

You work alone and fresh. Another writer already made hero ideas; you must not read them (do not open the section "Mechanic families" of `games/dungeon-solo/design.md`, and do not open `hero-options.md`). The owner will compare your ideas with theirs.

## The task

The game has 12 heroes, one per Three Bases faction. Each hero has one passive ability and one active ability. For every faction write one idea (two if you have a really different second one): the passive, the active, how they help each other, and the evidence. Plain English, short.

## The game (read nothing else about the game)

Read `games/dungeon-solo/design.md` from the top down to the line "## 3. Completeness check" only. The facts that matter:
- A 3x3 grid of tiles. The hero stands on one tile and steps up, down, left or right onto a neighbour. No diagonals.
- A step onto a monster is a fight: hero and monster strike each other at the same time, each with its own strength against the other's defence. Every fight is a step.
- The tile the hero leaves is refilled at once with a fresh random tile. Nothing knows or shows which tile comes next.
- Tiles never move; they sit and wait. Some killed tiles drop an item; killed tiles pay gold. The sidebar holds 3 items. An item is a passive bonus, or an active used once per level.
- The hero does not level up. Health, strength, defence and items are in a sidebar with little room. After a fixed number of kills a boss tile appears; killing it ends the level.
- A touchscreen game for a four-year-old who is very capable: no numerals shown, no frightening content.

## Hero rules (all must hold)

1. The passive and the active do different kinds of things and help each other. A passive may depend on a condition.
2. Every stat is from 0 to 10.
3. A hero's stat is never only growing over a level (no room to show it). A bonus comes from a state the player already sees (health, the tiles next to the hero), or from an effect on tiles or fights, or it resets (a streak).
4. Each effect changes one thing: one stat, or health, or gold.
5. "When the hero steps onto a tile" is not a trigger by itself, because every fight is that.
6. The active is one tap on the hero's button in the sidebar. It may cost health. It may need a tap on a tile. It works at once or on the next fight. Once per level.
7. The only new tiles are the refill's fresh random tiles: no remains, no summons, no tokens.
8. Nothing strikes twice and nothing gives items for free. Effects are small; sizes are set later.
9. A passive that stays on adds at most +2 to a stat. A streak or "health missing" can add more, up to 10.
10. A passive never takes away a monster's strike in a fight. An active may, once per level.
11. No ability sees, picks or uses the next refilled tile.
12. Do not invent rules, stats or mechanics. If an idea needs a rule that is not above, say so and mark it "needs a rule".

Also: the owner wants at least one hero to have a strike that jumps to a tile that is not next to the hero (a "teleporting strike"), and wants a hero whose strength rises as its health is missing. Collision's identity is that its damage nearly always hits two tiles.

## What Three Bases is (the model)

A card game of 12 factions on a 3x3 camp. Each faction is made from "concepts" (library words like heal, taunt, forced_movement) and has an idea sentence. The files are in the clone at `/home/claude/three-bases` (it has the card library).
- `factions/roster/work/kernel_factions.md`: each faction: its idea, "Who they are", "Mechanisms of the old idea", "Kernel" (its concepts), and "What of it acts on enemy units". Read the sections of all 12 factions. A faction's signature is what these say.
- `factions/keyword-index.md` and `factions/keyword-index-always.md`: mechanic ideas from other card games, grouped by when they act.
- `library/cards_db`: the card database of 10 games (Runeterra, Stormbound, Monster Train, Duelyst, Faeria, Inscryption, Into the Breach, Slay the Spire, Gwent, Marvel Snap). Run from `library/cards_db`:
  - `python3 keyword_lift.py <faction letter or name> [concept ...]`: the keywords that the cards of a concept also carry, compared with the average of their game (lift). All 12 factions are already run in `/home/claude/kid-games/docs/three-bases-keyword-lift.md`; run it again for any concept you want to check.
  - `python3 ask.py all factions <concept>`: which real factions are built on a concept (share of their cards). `ask.py all compare <concept>`: how each game does it. `ask.py all both <A> <B>`: cards that do two things. `ask.py all list concepts`: all concepts.
  - `library/games/<game>.md`: what each game's keywords mean. Read it before using a keyword from that game.
- Games that are not in the library (for example Magic: The Gathering): read their cards and keywords for inspiration through web search, and mark the idea as from outside the library.

## How to work

1. Read every faction's section in `kernel_factions.md`. For each faction note its signature in one sentence.
2. For each faction look at the lift results of its kernel concepts, and what real factions are built on them. Look for keywords that appear with the concept far more than average; they are the real "ways" a concept is played. Ask what that way would be as one passive and one active on a hero who steps around a 3x3 grid and fights one tile at a time.
3. Keep only ideas that follow all the hero rules. Strong rules to remember: no accumulating stats, no knowledge of the next tile, no summons, nothing extra strong.
4. Write the result.

## Output

Write `/home/claude/out/agent-heroes.md`: for each of the 12 factions, in this order: Arcanists, Menders, Legion, Bastion, Ascendants, Collision, Thieves, Rotborn, Reedstalkers, Frostborn, Devourers, Growers. One block per faction, with:
- Signature: one sentence.
- Passive: what it does, in plain words.
- Active: what it does, in plain words.
- Help: how they help each other.
- Evidence: the concepts and keywords (with lift and game) and what each keyword does in plain words, or the outside source.
- Doubts: any rule you are unsure it follows.

Plain English, short sentences. Explain every game word (Taunt, Overwhelm...) in plain words the first time. Never invent a word. End with a list of ideas that need a new rule.
