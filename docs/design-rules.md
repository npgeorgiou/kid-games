# Game design rules

What the games must be and how a game is designed. How Claude works is in `CLAUDE.md`.

Authoritative brief: `docs/brief.txt`. Read only the section a task needs:

| Lines | Section |
|---|---|
| 10-60 | 1. Project brief (setting, authenticity, language, platform) |
| 61-98 | 2. What every game design must specify |
| 99-130 | 3. Global design principles |
| 131-1311 | 4. Ranked catalogue; find a game with `grep -n "^<N>\. " docs/brief.txt` |
| 1312-1345 | 5. Overlaps: how similar games stay distinct |
| 1346-1421 | 6. Development order, GDD contents, shared library, tech foundation |
| 1422-1458 | 7. Instructions for design work |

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
- Sounds (owner 6 Dec), the same in every game and on the main page:
  - The owner supplies voice and sound files; code provides hooks. Every file goes through `tools/normalize-sounds.php` (-16 LUFS, peaks at most -1.5 dBTP) before it goes into a game, voice included; trim silence first. Each game's tests check that every one of its files is at -16 LUFS.
  - Fine-tuning by ear happens only in the game's code: one volume per sound, never by editing the file. A file brought to -16 LUFS later gets its volume changed so it sounds as before.
  - Background music plays at the Architects' map music level (their master volume 0.5 x music 0.144 = 0.072) in every game and on the main page, so switching never changes how loud the music is. Button clicks play at one level shared by every game, the Architects' button click (0.5 x 0.512). A game's own music or click level is a copy of that number in its own code, its tests compare it with the Architects' number.
  - The main page's music stops when a game opens; the game starts its own.

## Quantities without numbers

Amounts, prices, capacities and strengths are shown as things to see and compare, not digits:

- Countable objects drawn individually (coins, sacks, soldiers, amphorae), few enough to take in at a glance, grouped when larger.
- Size for magnitude: small and big coins, small and big loads.
- Slots for capacity: a donkey has visible saddlebag places; a full one has no empty place.
- Fill levels for continuous amounts: water, time, stamina, progress.
- Comparison by placing side by side or pairing off, so "more" is seen, not calculated.
- Change shown as objects moving: coins leave the purse and goods arrive.

Exact representations per game are set in its GDD. A numeral may appear only as a secondary label.

## Period coverage

The brief's period list also includes the Greco-Italian War of 1940-1941 (Women of Pindus). These settings replace the brief's, so that 1821 and the Balkan Wars are covered. Mechanics are unchanged; historical details are researched at GDD time.

| Game | Setting |
|---|---|
| 11. Castle Defense | War of Independence, 1821: defending a mountain pass or fortified position |
| 13. Island Conquest | War of Independence, 1821: the island fleets in the Aegean |
| 39. Treasure Hunt | First scenario: 1821-era historic house |
| 10. Cargo Train Routing | Balkan Wars, 1912-1913: supply railway |
| 6. Bridge Builder | Second campaign: Balkan Wars, 1912-1913, army engineers |
| 7. Little Fighters | Open; not tied to a historical sport (for example an all-heroes roster). Decided in its GDD |

Kept as written in the brief: Lost Mine (Byzantine mine with carts on rails) and Women of Pindus content. Siege Engineer: check which throwing machines fit which period before use.

## Tech

- HTML, CSS, JavaScript. Canvas for game scenes, physics, animation; DOM for menus and UI.
- LocalStorage or IndexedDB for progress and settings; Web Audio API; fullscreen support.
- No backend. Runs locally on the PC.
- Each game independently playable and testable, launched from one library page.
- Landscape screens of any size: layouts scale, nothing assumes a fixed resolution.
- Art is replaceable: every visible thing is drawn through a named skin entry with a simple code-drawn default. Gameplay shapes and sizes do not depend on the art.
- Light on the graphics card (learned in Δύο Νήσοι, 30 Nov): cap the frame rate (30 a second when nothing is held or flying, the screen's own rate only while something is dragged or flies); draw what does not change into cached layer canvases, remade only when what they show changes; size every scratch canvas to what it holds, never a whole-screen canvas cleared and composited each frame for a few small things (that alone was over half the frame's cost); no blur filters, shadows or full-screen gradients per frame: bake them into cached pictures. Measure before guessing: time `render()` and wrap its drawing functions to find the costliest.

## Design sheet

Describe a game first as one concrete paragraph: who you are, what your hands do, the goal, what gets in the way. Tables come after it.


Every game starts as a one-page sheet at `games/<game>/design.md` with exactly these rows. The owner marks each row keep, change or cut; nothing is built that is not on an approved sheet. The prototype exists only to answer the last row. Anything not from the brief is marked "new".

| Row | Content |
|---|---|
| Pitch | One plain paragraph a non-designer understands at once: who you are, what you do, the goal, what gets in the way |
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

Sources: MDA for the middle rows, nested loops for the loop rows, self-determination theory for competence, autonomy and relatedness.

## Game folders

Each game has `games/<game>/` holding everything a chat needs: `design.md` (approved sheet), `README.md` (what the game is and how to play it, where every file is, how to run its checks, "Now", "Open" and "Task list"), `WARNINGS.md` (the game's traps as instructions), `src/`, `lib/`, `tools/` and the built single HTML file. A chat on a game reads nothing outside its folder unless a file there says so.

## Process

These override the brief where they differ.

- Per game: design sheet, then a rough prototype of the core mechanic tested with the child, then the full GDD at `games/<game>/gdd.md` (brief lines 1367-1385), then the full build.
- Build one game to a genuinely playable standard before starting others. Shared code is extracted from finished games, not built in advance.
- First game: Tower Builder.
- Priority after it: Waterworks, Mechanical Workshop, Siege Engineer, Cargo Train Routing and Robot Programming move up; the trade and conquest games (Donkey Caravan Trader, Merchant Shipping, Castle Conquest, Island Conquest) move down.
- Games that need on-screen run and jump buttons (Women of Pindus, Adventure Platformer, Beat-'em-up, Little Fighters) get a control prototype before any commitment.
- Tiers C and D are a backlog, not a commitment. Nothing is discarded.

## Cues (voice, glows, the ghost hand, teaching)

Shared event system in `tools/cues/` (engine `engine.js`, pattern `README.md`, doc tool `cues_doc.py`). Each game's cues live in one table, `games/<game>/cues.json`; the readable `cues.md` is written from it, never by hand. Every cue, and every ordering between cues and game events, is in the table, never in code only. The owner records from `games/<game>/voice-lines.md`, written by the build from the table; when a line is added or reworded, send him that file with the new numbers, and delete a changed line's old recording.

## Status

- Αρχιτέκτονες του αρχαίου κόσμου, was Tower Builder (`games/arxitektones-tou-arxaiou-kosmou`): done (owner, 18 Nov 2026; cue and tutorial fixes, framework separation, 21 Nov 2026; test button, headpiece line, map edges, 23 Nov 2026); what it is: its `README.md`. Open (25 Nov): on GitHub 3 of its flows fail (the first-site build turning the button green; the test running and passing; the test button grey/green/red) with no change to the game.
- El Greco (`games/el-greco`): done (owner 5 Dec 2026), on the main page; what it is: its `README.md`.
- Δύο Νήσοι (`games/dyo-nisoi`), Dragomino-like: playable against the PC or by two people on a sea board in isometric view (6 lands, 28 tiles; connections give jars and light their land for materials; extra tiles and a land changer kept and used for free; the end on two stone slabs with a stone play button). Done (owner 30 Nov). Tests: one whole-game run of the game logic plus short tests, about 18 s. Task list: future features only (settings with tutorial on/off; a tutorial).
- Δωματιάκια (`games/domatiakia`): 3D room decorating with the Cozy Interiors + Builder pack (owner 3 Dec 2026): done (owner 4 Dec 2026), on the main page: 288 items in 9 groups, drag-only placement, buttons in the corners by his sketch, room flush left with a wide shelf, owner look settings, saved rooms as a beehive; PR #63 for the owner to merge.

## Decided

- File layout: one self-contained HTML file per game (opens by double-click) plus a library page. Shared code lives once in the repo; a build script copies it into each game file. Test saved progress on the target PC early.
- Tower Builder campaign (owner decision, an exception to the one-period rule): ancient Mediterranean and Middle East up to late Roman Constantinople, ten famous buildings in chronological order (list in its design.md).
- Shared code: `tools/physics/` (steady clock, the hand, contacts and weight, what rests on what, breaking; `tools/physics/README.md`) and `tools/cues/` are included in each game's script by its build (`// @include ../../../tools/...` lines in `src/index.html`). A game never copies them; changes go into the shared file and every game using it is checked.
- Physics: Planck.js 1.4.2 (MIT) embedded in the game file; Matter.js only if stacking proves unstable in play.
