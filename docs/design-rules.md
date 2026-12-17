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
2. **Research.** At once, from the feeling, with Three Bases cloned (`npgeorgiou/three-bases`; read `library/README.md` and `library/cards_db/QUERIES.md` first). Pick the concepts of the feeling from `library/concept_tree.txt`. Run `ask.py` from `library/cards_db` on every card of every game, never only monsters or bosses: `compare`, `together`, `feeds` and `fed`, `chains`, `both`, `cares` and `makes` (what reacts to something being present or happening), and `partners` or `combo` for named cards. Read the card rows behind each answer. `keyword_lift.py <concept>` shows the keywords the concept's cards carry; those keywords are searched too, and their cards read. Then read the monsters and tiles in `tiles.md` and `inspiration.md`. Result: one table; each row has its source, what it does, the concept, which board situation it could build, and whether it fits our rules (or the rule it breaks); effects that cannot be found say "unknown". Nothing invented.
3. **Situations.** Name 3 or 4 board situations the family's theme and feeling should create, each from the research (a wall you must break from one end, a tile that is safe only while another stands). A situation may come from neighbours, from which tiles are on the grid, or from the hero's items.
4. **Units and candidates.** Each unit is a part of at least two situations, so its trick matters beside the others. 3 candidates per unit, taken from the research and told in this game's terms. A monster states the rule it changes and which tile to kill first; a hero or item states which tile it makes good.
5. **Test games.** With and without it: how often the picked tile differs, hearts lost, games won, and how often each situation appears on the board. One that changes neither the pick nor the best kill order is cut.
6. **Rule check.** The game's `WARNINGS.md` and family rules, every one.
7. **Owner picks.** Only then it is built. Its record is `games/<game>/units/<unit>.md`, checked by `.githooks/unit_records.py`:
   - **Feeling.**
   - **Research:** a table `| Game | Card | Query | What it does | Situation | Fits |` of at least 12 rows from at least 5 library games; each card must exist in the card database (`.githooks/three-bases-cards.tsv`), or be a row of `tiles.md` or `inspiration.md` (Game `tiles` or `inspiration`); every query of step 2 is the query of some row.
   - **Situations:** `| Id | Situation |`, S1 to Sn, at least 3.
   - **Candidates:** `| Unit | Candidate | Source | Situations | Chosen |`; exactly 3 for the unit, each with a research row (R1..) as source, one chosen, the chosen one in at least 2 situations.
   - **Test games:** the lines `python3 tools/simulate.py <unit>` prints, copied as they are: `With: hearts lost N, won N%`, `Without: hearts lost N, won N%`, `Pick differs: N%` (at least 5), and `Situation S1: N%` for every situation (above 0). The game's own rules play. Each situation is a line `Sn | <JS test>` in `units/<unit>.situations.txt`. The push check runs the simulator again and refuses a record whose lines differ.
   - **Rule check:** `| Rule | Verdict |` with `ok` for every line of `WARNINGS.md` (W1..) and every numbered family rule of `enemy-item-options.md` (F1..).
   - **Owner yes:** a line `Owner yes: <his words>`, committed before the commit that adds the unit to the page.

   The commit and push checks refuse a unit in the page's `KINDS` list without a record that passes, unless `units/legacy.txt` names it (made before the process). A commit that changes `.githooks/` or this file carries a line `Owner approved: <his words>`.
