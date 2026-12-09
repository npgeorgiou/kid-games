# Σαλιγκαροδρομίες

Two snails race along a garden path. Each player draws lines on their own 5x5 board through edge-touching tiles that share a colour or a picture; on release the tiles dissolve and the snail moves 1 step per tile. A whole row or column in a line turns golden and leaves gems that join any line. Each player has one board reset per race. First snail to the finish wins. Two players on one touchscreen, or one player against the computer (three speeds). Rules: `design.md`.

## Files
- `design.md`: the design doc.
- `src/index.html`: the game source.
- `tools/make-sounds.py`: makes the game's sounds into `art/sounds/` and brings them to -16 LUFS.
- `art/sounds/`: the game's sounds.
- `build.py`: builds `saligarodromies.html` (puts the sounds from `art/sounds/` in).
- `saligarodromies.html`: the built game.
- `tools/harness.py`, `tools/flows.py`, `tools/checks.txt`: the game's tests and the list the push check runs.

## Checks
`python3 tools/harness.py flows` (the push check runs it).

## Now
Prototype of the core race on 5x5 boards: lines (also while tiles fall), 1 step per tile, tiles popping and fizzing away, refilling, golden rows and columns that leave gems, one board reset per race (magic wand), full screen on first touch, snails that just move, computer player (3 speeds) with a pointing hand, sounds, pause, exit, replay. Race is 120 steps.

## Open
- Owner to approve the resources, obstacles and gardens draft in `design.md` (fourth obstacle, amounts).
- Check with the child whether the computer speeds still give close races without pencils.
- Prototype questions in `design.md` to answer with the child.

## Task list
- Pictures become resource symbols; a symbol line moves the snail like a colour line and collects that resource.
- Track obstacles, each paid with a resource (after the owner approves the draft).
- Chase gardens and team gardens (after the owner approves the draft).
