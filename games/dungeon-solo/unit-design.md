# How units, heroes and items are made in dungeon-solo

For a family of units, a hero or an item, these steps in order; nothing is skipped or merged. Units are judged as a family team, never one by one.

1. **Feeling.** One sentence on what it should feel like; the owner approves it.
2. **Research (the soup).** From the feeling, with Three Bases cloned (`npgeorgiou/three-bases`). The soup is one file, `games/<game>/units/<family>-soup.md`, made by `python3 tools/soup/soup.py <family> <the Three Bases folder> <the soup file>`. It follows this method and is never filled by hand:
   - `Concepts:` the faction's core and added concepts, from `factions/roster/work/kernel_factions.tsv` (columns `kernel` and `added`). A hero or item takes the concepts of its feeling from `library/concept_tree.txt`.
   - Cards: every card of the 10 library games that carries one of the concepts (`flat_concept` of `library/cards_db/cards.sqlite`).
   - Lines: the library's card-to-card lines (`library/cards_db/links.sqlite.gz`) between two of those cards. Each line says what card A does and what card B reacts to, and names the rows of both cards that made it. A's side is its effect (`flat_do`). B's side is what it fires on or counts (`flat_ref`), or its own effect when it reads nothing.
   - Special to the faction: every pair of A's effect and B's reaction is counted among those cards and among all lines of the library; lift is its share among those cards divided by its share among all lines. Only pairs seen in at least 2 games and 20 lines count. The soup shows the 10 effects of A with the highest lift, and under each the 3 reactions with the highest lift.
   - Real texts: under each reaction, 2 example pairs (from different games when possible) with the full text of both cards; only pairs where both texts exist.
   Before designing, read the game's own rules for the fight, time and the hero in `design.md` and `enemy-item-options.md`; a trigger the game does not have is not used. Time in this game: a step and a hit each count as time passing, so any "each time" trigger fires on both.
   `python3 tools/check_soup.py <the soup file>` must print `soup ok` before any unit is built from it. The soup states the Three Bases commit it was made from; the script is the method, so make a soup by running it, never by hand. The soup is in card-game words; `games/<game>/translation.md` says what each word is in the game (tiles, steps, refill, hero numbers), and which words are refused; the allowed and refused new rules are family rules 13 to 19 of `enemy-item-options.md`. Nothing in it is invented: every group is a count of the library's own lines.
3. **Units.** From the soup, write the family's 3 units, made to interact with each other. Rules: every ability names the link or card it comes from, and the units are built only from the groups of the soup, an effect and a reaction to it with their example cards (a unit whose effect and reaction are not a group of the soup is refused); no monster has the same ability in essence as another monster, in this family or any other (family rule 12). Each unit is checked against every numbered family rule and every line of `WARNINGS.md`, written out one by one; a unit that fails a rule is dropped, and if a rule blocks it, say which rule and why. The lab then finds the strongest interactions between the 3 units (step 6).
4. **Interactions.** Each unit interacts with other units of its family: its text names them and the mechanical reason (A takes the hero's armor; B hits harder for each armor missing: it makes B hit harder). Each interaction is coded in the units' js with that reason. A unit states the rule it changes, the units it interacts with and which tile to kill first; a hero or item states which tile it makes good. The feeling decides how the units reach each other.
5. **Rule check.** The game's `WARNINGS.md` and family rules, every one.
6. **Lab.** A family is one team of 3 units, and the lab tests the team:
   - The units interact: each unit's text names the units it interacts with and why, and a unit is never judged, kept or replaced alone.
   - An interaction is mechanical and coded: A's effect changes something B's trigger or number reads (a death, a hit on the hero, a stat, a tile, time, a position), as in "gives X when Y". Each is coded in the family's js (`tools/lab/families/<family>.js`, `interacts`) with its reason ("makes B hit harder"). The network page draws exactly these as the black arrows, computed from the coded effects and triggers, never typed as prose.
   - `node family.js <games> <ids>` in `games/<game>/tools/lab` plays every unit alone and every trio of the given units, on all heroes against plain monsters. Harm is how far the hero's result drops. A unit must not help the hero alone (harm below 0 by more than the noise is a failure); harming nothing alone is allowed. A trio's synergy is its harm minus the average of its three units' solo harms; the strongest trios and pairs are the family's strongest interactions, and `families/<family>.lab.json` holds the team's harm and synergy.
   - A unit or family that fails is redone from step 2 for that family (new soup rows, new units); never swapped for a one-line idea, never filled up to a count.
   - Any board element is open to a family by its feeling: tiles (heal, armor, food, cloak, gold, tools, shrine, poison, rest), gold, the hero's stats, passive item and active item, time, positions; within family rules 13 to 19.

   How to think about a family:
   - A family has one game plan, as Noxus is a fast win, never a picture of the board.
   - For every unit ask which other units it interacts with and what in the code connects them.
   - The interactions are built from the soup's groups, never from unit names.
   - A family uses only its own kinds of effect; the owner says which kinds belong to which family (Legion: strength, counting the family, what is present; defence, healing and death belong to other families).
   - How units reach each other comes from the family's feeling (Legion: touching, in rows and columns); the process assumes none.
   - Each unit is hard to kill for a different reason, so at every board a different unit is the best first kill.

- Bonuses stack with no cap for units and items; a hero's fists and armor stop at 5 (Bastion's armor at 10).
- When a family or hero is changed, the order of the battles is old: tell the owner; it is measured only when he asks (first line of `WARNINGS.md`).
