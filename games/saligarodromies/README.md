# Σαλιγκαροδρομίες

Two snails race along a garden path. Each player draws lines on their own board through edge-touching tiles that share a colour or a picture; on release the tiles melt and the snail moves (colour 1 step per tile, picture 2, both 3). Every line uses one of 3 pencils; a line of 3+ tiles gives one back. First snail to the finish wins. Two players on one touchscreen, or one player against the computer (three speeds). Rules: `design.md`.

## Files
- `design.md`: the design doc.
- `src/index.html`: the game source.
- `build.py`: builds `saligarodromies.html` (puts the sounds from `art/sounds/` in).
- `saligarodromies.html`: the built game.
- `tools/harness.py`, `tools/flows.py`, `tools/checks.txt`: the game's tests and the list the push check runs.

## Checks
`python3 tools/harness.py flows` (the push check runs it).

## Now
Prototype of the core race: boards, lines, melting and refilling, sparks, snails, computer player (3 speeds), pencils, pause, exit, replay. Race is 120 steps.

## Open
- Owner to decide what happens when a player has no pencils (now: one comes back after 3 s).
- Check with the child whether the medium computer is still too easy now that pencils exist.
- Prototype questions in `design.md` to answer with the child.

## Task list
- Ghost hand showing the first line.
- Sounds (owner supplies files).
