# Game design rules

What every game must be, and the process for designing one. Sounds: `docs/sounds.md`. Code: `docs/tech.md`. How Claude works: `CLAUDE.md`.

## Product rules

- All player-facing text in natural, correct Modern Greek. Design docs and code comments in English.
- Never require reading or spoken instructions: short labels, clear icons, visual demonstration. Not babyish.
- Touch and mouse are both first-class (development is on a PC without a touchscreen): Pointer Events, large targets, no hover, no tiny controls, no required keyboard, no multi-touch-only gestures.
- Proposals fit the player: a four-year-old placing things roughly. No precision demands.
- No numerals for gameplay quantities; see Quantities below.
- Real-time games must offer pause-and-plan or turn-based play.
- Level unlocks always have a parent override that opens any level.
- One coherent Greek period and region per game or campaign; do not mix eras.
- Conflict is abstract and non-graphic. No frightening imagery, ads, monetization, streaks or punitive timers.
- Failure is informative, retry is immediate, unrelated progress is never erased.
- Things of one kind behave alike: one model, one drawing, one set of numbers for all map alerts, all pieces, all voice lines, all impact sounds. A difference needs the owner's reason. Equal quantities by the owner's measure (weight in blocks, size, strength) behave equally everywhere they are used.
- Introduce one new rule at a time; difficulty comes from combining known rules, not from unfair controls.
- Sounds follow `docs/sounds.md`.

## Quantities without numbers

Amounts, prices, capacities and strengths are shown as things to see and compare, not digits:

- Countable objects drawn individually (coins, sacks, soldiers, amphorae), few enough to take in at a glance, grouped when larger.
- Size for magnitude: small and big coins, small and big loads.
- Slots for capacity: a donkey has visible saddlebag places; a full one has no empty place.
- Fill levels for continuous amounts: water, time, stamina, progress.
- Comparison by placing side by side or pairing off, so "more" is seen, not calculated.
- Change shown as objects moving: coins leave the purse and goods arrive.

Exact representations per game are set in its design doc. A numeral may appear only as a secondary label.

## Periods

The brief's period list also includes the Greco-Italian War of 1940-1941 (Women of Pindus). These settings replace the brief's, so that 1821 and the Balkan Wars are covered. Mechanics are unchanged; historical details are researched in step 2 of the design process.

| Game | Setting |
|---|---|
| 11. Castle Defense | War of Independence, 1821: defending a mountain pass or fortified position |
| 13. Island Conquest | War of Independence, 1821: the island fleets in the Aegean |
| 39. Treasure Hunt | First scenario: 1821-era historic house |
| 10. Cargo Train Routing | Balkan Wars, 1912-1913: supply railway |
| 6. Bridge Builder | Second campaign: Balkan Wars, 1912-1913, army engineers |
| 7. Little Fighters | Open; not tied to a historical sport (for example an all-heroes roster). Decided in its design doc |

Kept as written in the brief: Lost Mine (Byzantine mine with carts on rails) and Women of Pindus content. Siege Engineer: check which throwing machines fit which period before use.

Exception: the Architects of the Ancient World campaign spans the ancient Mediterranean and Middle East up to late Roman Constantinople, ten famous buildings in time order (owner decision).

## Design process

Every new game, and every change to a game's rules, goes through these steps in order; they override the brief where they differ. A step is done only when its check is met; nothing is skipped or merged.

1. **Read.** All of this file; `docs/brief.txt` parts 1 (project brief), 2 (game design expectations), 3 (global design principles), 5 (overlaps), 7 (instructions for design work) and the game's catalogue entry in part 4 (`grep -n "^<N>\. " docs/brief.txt`); in `docs/proposals.md` "What Tower Builder taught" and the game's entry; `docs/sounds.md`; `tools/ui-design/README.md`. Check: the design doc lists what was read.
2. **Research.** The period, places, objects, machines and people the game shows, from real sources. Check: every historical detail in the design doc names its source; nothing invented.
3. **Write the design doc** at `games/<game>/design.md` in the shape below, as a draft. Check: every row and part is filled in concrete terms; anything not from the brief or the owner is marked "new"; open questions are listed, never guessed.
4. **Owner review.** He marks each row and part keep, change or cut; changes go back to step 3. Check: he says it is approved; then its Status line reads "approved".
5. **Prototype.** A rough build of the core mechanic only, made to answer "Prototype must answer", tested by the owner with the child. Check: each question has an answer from that test, written into the design doc; a design change goes back to step 4.
6. **Build.** Only what the approved design doc says. A rule found missing or wrong while building is added to the design doc and approved before it is built.

## The design doc

`games/<game>/design.md`. Starts with `Status: draft` or `Status: approved`, then a list of the sources read and researched, then three parts.

**1. Sheet.** First one concrete paragraph: who you are, what your hands do, the goal, what gets in the way. Then this table:

| Row | Content |
|---|---|
| Fantasy | One sentence: who the player is and what they achieve |
| Toy | What is fun to do with no goal at all |
| Seconds loop | What the player repeats every few seconds |
| Minutes loop | One level or session from start to end, including failure and retry |
| Days loop | What changes and accumulates across sessions |
| Mechanics | The rules |
| Dynamics | The behaviour and decisions that emerge from the rules |
| Kinds of fun | Which of the eight this game aims at, and which it does not: sensation, fantasy, narrative, challenge, fellowship, discovery, expression, pastime |
| Competence | How the player sees that they caused the result |
| Autonomy | Where the player chooses how |
| Relatedness | What they can show or share with someone |
| Mastery | Optional goals for a player who wants more |
| What would kill the fun | The specific risks |
| Prototype must answer | The questions the prototype is built to test with the child |

Sources: MDA for mechanics and dynamics, nested loops for the loop rows, self-determination theory for competence, autonomy and relatedness.

**2. Full design.** The ten parts of the brief's part 2, each in concrete terms: player role and fantasy; core loop; core mechanics (every action and its exact result); objective and success; level structure (with example levels); difficulty curve (one new rule at a time); game elements; player feedback; failure, retry and recovery; session length and replayability. Plus: how quantities are shown (see above), every screen and button, the cues and voice lines, the sounds, and the period and place.

**3. Completeness check.** The ten questions of the brief's part 7, each answered in one or two lines pointing to where the doc says it. A question that cannot be answered means the design is not done.

**4. Prototype results.** Each "Prototype must answer" question with what the test showed.

## Cues (voice, glows, the ghost hand, teaching)

Shared event system in `tools/cues/` (engine `engine.js`, pattern `README.md`, doc tool `cues_doc.py`). Each game's cues live in one table, `games/<game>/cues.json`; the readable `cues.md` is written from it, never by hand. Every cue, and every ordering between cues and game events, is in the table, never in code only. The owner records from `games/<game>/voice-lines.md`, written by the build from the table; when a line is added or reworded, send him that file with the new numbers, and delete a changed line's old recording.

## Game folders

Each game has `games/<game>/` holding everything a chat needs: `design.md` (the design doc), `README.md` (what the game is and how to play it, where every file is, how to run its checks, "Now", "Open" and "Task list"), `WARNINGS.md` (the game's traps as instructions), `src/`, `lib/`, `tools/` and the built single HTML file. A chat on a game reads nothing outside its folder unless a file there says so.

## Units, heroes and items

For a family of units, a hero or an item, these steps in order; nothing is skipped or merged.

1. **Feeling.** One sentence on what it should feel like; the owner approves it.
2. **Research (the soup).** From the feeling, with Three Bases cloned (`npgeorgiou/three-bases`; `library/README.md` and `library/cards_db/QUERIES.md` say how to ask). Four parts, all saved in the record:
   - `Concepts:` the faction's core concepts and its added concepts, from `factions/roster/work/kernel_factions.tsv` (columns `kernel` and `added`). A hero or item takes the concepts of its feeling from `library/concept_tree.txt`.
   - `Links:` the tightest links between those concepts from `library/cards_db/roster/concept_links.tsv` (columns a, b, level, games, texts): highest level first, then most games, at least 10, each with its `texts` line.
   - Cards: for every saved link read real card examples with `ask.py all feeds|together|both|chains|cares|makes <a> <b>` (from `library/cards_db`), the card rows and not only names, from at least 5 games, at least 12 rows in one table `| Game | Card | Query | What it does | Gives | Fits |` (each card must exist in the card database).
   - `Keywords:` the output of `keyword_lift.py <Faction>` (library/cards_db) for the faction; the cards of the best keywords are read too, and a keyword that carries a good ability is used in step 4.
   Read in full: the text of every card you cite is read in full (never only names; `ask.py concept` prints names, so open each card's text in `library/three-bases-library.sqlite`); at least 3 cards per saved link; for every concept, the cards of its top 3 keywords. A row whose "What it does" is "unknown" counts against the table: at most 1 in 4 rows may say it. Before designing, read the game's own rules for the fight, time and the hero in `design.md` and `enemy-item-options.md`; a trigger the game does not have is not used. Time in this game: a step and a hit each count as time passing, so any "each time" trigger fires on both.
   No script may fill the table; every row is read. Effects that cannot be found say "unknown". Nothing invented.
3. **Situation.** From the soup, imagine the family's three units and their one situation: the kill-order loop. Rules: every unit works with every other unit (say through which link or card); every ability names the link or card it comes from, and the loop is built only from the `Links:` lines of the soup and their cards (a unit whose link is not in the soup is refused); no monster has the same ability in essence as another monster, in this family or any other (family rule 12); every unit is hard to kill because of another unit's trick, so the best first kill changes with the board. Before the owner sees it, it is checked against every numbered family rule and every line of `WARNINGS.md`, written out one by one, and then by a fresh agent that has not seen the work. A design that fails a rule is never shown; if a rule blocks it, say which rule and why. Give the owner 10 different designs for each family (3 units each, one line per unit, ability and the link or card it comes from) to pick from, never one. The owner approves it.
4. **Units and candidates.** Each unit's trick is the reason the unit before it is hard to kill, and the loop closes. The feeling decides how the units reach each other. 3 candidates per unit, taken from the research and told in this game's terms. A monster states the rule it changes, which unit it makes hard to kill and which tile to kill first; a hero or item states which tile it makes good.
5. **Rule check.** The game's `WARNINGS.md` and family rules, every one.
6. **Test games.** With and without it: how often the picked tile differs, hearts lost, games won, and how often the situation appears on the board. One that changes neither the pick nor the best kill order is cut.
7. **Owner picks.** Only then it is built. Its record is `games/<game>/units/<unit>.md`, checked by `.githooks/unit_records.py`:
   - **Feeling.**
   - **Research:** the lines `Concepts:`, `Links:` and `Keywords:` (step 2; the push check refuses a record without them), then a table `| Game | Card | Query | What it does | Gives | Fits |` of at least 12 rows from at least 5 library games; each card must exist in the card database (`.githooks/three-bases-cards.tsv`), or be a row of `tiles.md` or `inspiration.md` (Game `tiles` or `inspiration`); every query of step 2 is the query of some row.
   - **Situation:** the family's one sentence, the loop.
   - **Candidates:** `| Unit | Candidate | Source | Makes hard | Chosen |`; exactly 3 for the unit, each with a research row (R1..) as source, one chosen.
   - **Test games:** the lines `python3 tools/simulate.py <unit>` prints, copied as they are: `With: hearts lost N, won N%`, `Without: hearts lost N, won N%`, `Pick differs: N%` (at least 5), and `Situation: N%` (above 0). The game's own rules play. The situation's test is one line, a JS expression, in `units/<unit>.situation.txt`. The push check runs the simulator again and refuses a record whose lines differ.
   - **Rule check:** `| Rule | Verdict |` with `ok` for every line of `WARNINGS.md` (W1..) and every numbered family rule of `enemy-item-options.md` (F1..).
   - **Owner yes:** a line `Owner yes: <his words>`, committed before the commit that adds the unit to the page.

   A family is one team, and the lab tests the team:
   - The three units of a family reinforce each other: each unit's text names the unit it makes stronger or harder to kill, and a unit is never judged, kept or replaced alone.
   - Every unit is also tested alone, on all heroes, against plain monsters: it must not help the hero (harm below 0 by more than the noise is a failure). Harming nothing alone is allowed, because a unit may only work with its family; those units go to the trio test, and the trio decides.
   - The team test is `node family.js <games> <ids>` in the lab: every unit alone, then every trio of the family, on all heroes against plain monsters. A family that fails is redone from step 2 and only that family.
   - The lab (`games/<game>/tools/lab`) runs the family's trio on every hero against plain monsters: trio harm is how far the hero's result drops, synergy is trio harm minus the average of the three units' solo harms. A family is built only when its synergy is above 0.
   - A unit or family that fails is redone from step 2 for that family (new soup rows, new loop, 3 candidates, owner picks); never swapped for a one-line idea, never filled up to a count.
   - An interaction between two units is mechanical and coded: A's effect changes something B's trigger or number reads (a death, a hit on the hero, a stat, a tile, time, a position), as in "gives X when Y". The network page draws exactly these as the black arrows, computed from the units' coded effects and triggers, never typed as prose; a unit with no black arrow to a unit of its family is not part of the loop.
   - Any board element is open to a family by its feeling: tiles (heal, armor, food, cloak, gold, tools, shrine, poison, rest), gold, the hero's stats, passive item and active item, time, positions.
   - The commit check refuses a changed `<family>-soup.md` without `<family>.family.md` in the same commit: `Feeling:`, `Owner yes:`, one `Loop: X is hard to kill because Y` line per unit, and `Lab: trio harm N, synergy N` with synergy above 0 (`.githooks/family_records.py`).

   How to think about a family:
   - A situation is the family's game plan, as Noxus is a fast win, never a picture of the board.
   - The units are one loop: for every unit ask "why is it hard to kill?"; the answer is the next unit's trick, and the first unit's is the last one's.
   - The loop is built from the library's loops and its cards, never from the unit names of an old design.
   - A family uses only its own kinds of effect; the owner says which kinds belong to which family (Legion: strength, counting the family, what is present; defence, healing and death belong to other families).
   - How units reach each other comes from the family's feeling (Legion: touching, in rows and columns); the process assumes none.
   - Each unit is hard to kill for a different reason, so at every board a different unit is the best first kill.

   The commit and push checks refuse a unit in the page's `KINDS` list without a record that passes, unless `units/legacy.txt` names it (made before the process). A commit that changes `.githooks/` or this file carries a line `Owner approved: <his words>`.
- Bonuses stack with no cap for units and items; a hero's life, armor, fists and defence stop at 10 (dungeon-solo).
