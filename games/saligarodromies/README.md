# Σαλιγκαροδρομίες

Two snails race along a garden path. Each player draws lines on their own 5x5 board through edge-touching tiles that share a colour or a picture; on release the tiles dissolve and the snail moves 1 step per tile. A whole row or column in a line turns golden and leaves gems that join any line. Picture lines collect resources (leaf, worm, strawberry, stick) that pay the obstacles on the path (stream, bird, gap, frog); the gardener's hoe drops across the path now and then. Each player has one board reset per race. First snail to the finish wins. Three levels (colours only; the bird and strawberries; everything), replay or next at the end of a race. Two players on one touchscreen, or one player against the computer (three speeds). Rules: `design.md`.

## Files
- `design.md`: the design doc.
- `src/index.html`: the game source.
- `tools/make-sounds.py`: makes the game's sounds into `art/sounds/` and brings them to -16 LUFS.
- `art/sounds/`: the game's sounds.
- `art/garden/`: the garden pictures, one file each.
- `lib/`: GSAP (`gsap.min.js`) and canvas-confetti (`canvas-confetti.js`), put into the game by the build.
- `build.py`: builds `saligarodromies.html` (puts the sounds from `art/sounds/` and the libraries from `lib/` in).
- `saligarodromies.html`: the built game.
- `tools/harness.py`, `tools/flows.py`, `tools/checks.txt`: the game's tests and the list the push check runs.

## Checks
`python3 tools/harness.py flows` (the push check runs it).

## Now
Three levels. Race in one garden (grass, plain lanes, plants and small animals along the top), big path on top, each board at its player's edge with tray and reset button inside it; 5x5 boards: lines (also while tiles fall), 1 step per tile, tiles popping and fizzing away, golden rows and columns that leave gems, resources collected into trays, four obstacles paid with resources, the hoe, one board reset per race, at most 4 of each resource, raft and bridge carry the snail across, full screen on first touch, computer player (3 speeds, goes for the resource it needs) with a pointing hand, made sounds, pause, exit, replay. Race is 120 steps.

## Open
- Owner to set the placeholders in `design.md` (how much each obstacle wants, where they stand, hoe timing).
- Owner will supply art for snails, obstacles and tiles.
- Check with the child whether the computer speeds give close races.
- Prototype questions in `design.md` to answer with the child.

## Task list
- Chase gardens and team gardens (gardens to choose from).
