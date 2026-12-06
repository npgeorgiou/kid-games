# Δύο Νήσοι (Dyo Nisoi, "Two Islands")

A two-player tile-drafting game built on the loop of the board game Dragomino: each player builds his own land from two-half terrain tiles; each connection gives a jar and lights up the connected land for materials; jars hold gold coins and bonuses. Drawn in the new look: a sea board in isometric view, land pictures where tiles lie, material pictures; the full design is in `design.md`.

## How to play

- Open `dyo-nisoi.html` in a browser (one self-contained file). A loading screen (2 s), then a slab over the board with two stone buttons (stick men carved in them): two people, or a person against the PC; the choice starts the game. The settings button opens a slab with the same two buttons (the chosen one down; a press switches at once and closes it). Play again keeps the choice; a new page always plays the PC. You are green (left area), the PC (or the second person) is red (right area); you share one board: a square of sea, 16 x 16 squares, seen in isometric view; land is only where tiles lie.
- Top, in a band: the pile (a layer per tile) and the market, where 4 tiles are dealt one by one each round. Tap a tile to pick it. Tiles you can't place are lightly greyed; if none fits you, your turn passes (a sound) and the other player plays again.
- The tile you win stays where it is: tap it to turn it, drag it and leave it anywhere, as often as you like. It is placed when you leave it near a place it fits (the place is shown first): two free squares with a matching edge with your own land. Left on its own market place it goes back, and you pick again.
- Each connection (a matching edge, with any land) glows and drops a jar from the top; it also lights the connected land of its colour, yours and the PC's, and each lit square sends one material to your area. 5 of a colour become a jar at once. Materials stay from round to round.
- Jars stand in lines of up to 5; when the lines would reach below the screen they move up, then overlap a little. Tap them as fast as you like: each breaks and its prize pops up above it, then flies to its place: coins, the first-player bee, another jar, one of each material, a random tile or a land changer.
- What you keep: up to 2 extra tiles (from jars), each in its place on your face stone along the pool's edge, and one land changer (a square striped with the 6 lands, in its place above your materials; you start with one). On your turn, before you pick, use them for free: drag an extra tile onto the board as any tile (or leave it on an empty extra place); tap the land changer to turn it through the lands, then drag it onto a square of your own land (a tile you placed) of another land to change it: its new matching edges give jars and light land. A jar gives a coin instead of a tile when both extra places are full, and instead of a land changer when you have one.
- Each area is the two triangles beside the board on your side; their thin ends at the screen's middle are grey and empty (for later UI); materials in a row of 5 places per land, from the top, beside the screen edge (a full row flies into a jar), your face beside them; coins in 8 stacks of 10 along the bottom, from the materials to the board's bottom corner, one stack filled at a time; the star is the first-player token. The 6 lands and their materials: wheat field (grain), pomegranate orchard (pomegranates), vineyard (grapes), forest (timber), mountain (rubies), town (little statues). A hand does every PC move: it points to tap, grabs to carry a tile, opens to let go, and is raised when the PC passes.
- While a person holds a piece, the other player's land (ground and all on it) is lit in that player's colour, with a line round it. A piece in hand casts a shadow on the board.
- The game ends when no tile left can be placed by either player and no one keeps an extra tile that fits (each such player first places his). Two stone slabs stand up over the board, one per player: each player's coins fly onto his; once counted, the ruby leaves the winner's bottom stone and forms over his pile; then the winner jumps for joy, with a fanfare and ribbons. Then a smaller stone with the play button comes under the slabs: it starts again.

## Where things are

- `design.md`: the full design (draft): rules, jars, slot machine, points, tensions, sheet rows, everything open.
- `WARNINGS.md`: traps found in this game.
- `areas-sketch.png`: the areas sketch (each player's side split into areas, the board's border), to build from.
- `shots/`: pictures shown to the owner (`avatars-screens.png`: the stickers on 15 screen sizes; `pool-end-*.png`: the pool at the end of 5 games; `coins-80-*.png`: 80 coins in each player's stacks at 16:10, 16:9 and 21:9).
- `SOUNDS.md`: every sound's name and when it plays; the owner's own sound files go in `art/sounds/<name>.mp3` (or wav, ogg) and replace the built-in one.
- `src/index.html`: the game source; `build.py` makes `dyo-nisoi.html` from it, with the hand, land, material and sea pictures put in.
- `art/sea/`: the owner's water pack (sea and shore pictures, 6 colours); the game uses `water-c` (chosen in `build.py`), its open-water diamond only; the ripples, foam and glints moving over it are drawn by the game.
- `art/lands/`: the 6 land pictures, each as its ground (`-ground`, one square's diamond and its two front walls of earth) and the things standing on it (`-things`); made by `tools/make_lands.py` (run it after changing it).
- `art/materials/`: the 6 material pictures, made for the game.
- `art/things/stone-slab-1.png`, `stone-slab-2.png`: the owner's two stone slab pictures (free to use, he says), cut from their background (`tools/cut_pictures.py`); every area's stone top is one of them.
- `art/things/loading.jpg`: the owner's loading picture (30 Nov), covering the screen while the game loads.
- `art/things/apple.png`: the owner's bitten apple (his 28 Nov transparent file, trimmed by `tools/cut_pictures.py`): a jar with nothing.
- `art/things/bee.png`: the first-player bee, the owner's picture (cut from its background); `art/things/ruby.png`: the owner's ruby (his transparent file, trimmed), on the bottom stone of whoever has the most coins, beside his materials.
- `art/avatars/<animal>-<face>.png`: the players' stickers, 6 animals x 5 faces (neutral, happy, excited, surprised, sad), cut from the owner's two sheets by `tools/cut_stickers.py` (a clean black edge, no blur; `--edges` remakes only the edge; all look right, toward the pool).
- `art/sounds/watertap.mp3`: the water tap sound, taken from the architects game (`map-tap-water`, at its volume).
- `art/sounds/turn.mp3`, `dawn.mp3`: the owner's grandfather clock ticking (a turn changes) and chime (a round changes, with the morning light).
- `src/hands/`: the hand pictures (Microsoft Fluent Emoji, MIT license in `src/hands/LICENSE`).
- `tools/flows.py`: the tests (only the rules he plays by): one whole-game run on the short deck with set seeds for the tiles and the jars, checking every rule after every move, then short tests for rules that need a set start or many samples, and seeded random play; `tools/harness.py` builds and runs them (two browsers side by side, about 15 s on a 2-core machine).
- `tools/test_page.py`: a test copy of the built game with other jar odds, to try a rule by hand (`python3 tools/test_page.py out.html coins=50 tile=50`).
- `tools/sim.py`: the simulation: plays seeded games through the screen and reports, per player, jars and where they came from, coins (lowest, highest, mean) and what the jars held (`python3 tools/sim.py [games] [random|best]`, the kid playing at random or for the most connections). Run it before every rule change and tell the owner the numbers.
- `tools/test-settings.json`: the test games' settings (`deck`: how many tiles the pile holds, a short game).
- `tools/time-limit.txt`: the most seconds the full test run may take (owner 25 Nov: 30).
- `tools/ci-checks.txt`: the list of every check of the game, run on GitHub when a push or pull request changes this game or something shared.
- `tools/backdoors.txt`: what a flow may never contain (moves through the game's insides); the commit check refuses it.

## Running the checks

`python3 tools/harness.py flows` (all) or `python3 tools/harness.py flows <name>`; each prints PASS or FAIL. Before a rule change: `python3 tools/sim.py` (see above).

## Now

A person against the PC, or two people, on one shared sea board in isometric view (16 x 16 squares): 6 lands, 28 tiles; connections give jars and light land for materials; jars hold coins, the bee, another jar, materials, an extra tile or a land changer, both kept and used for free; animal stickers whose faces follow the game; the coin leader's ruby; the end on two stone slabs. Rules and look choices are in `design.md`.

## Open

- The owner's own sound files, when they come, replace the built-in sounds (names in `SOUNDS.md`).

## Task list

- [ ] Sound files to the common loudness, played as loud as now (`docs/design-rules.md`, Sounds); button clicks at the shared click level.

Future features:
- Settings: tutorial on/off.
- A tutorial that explains the game and the first-time events.
