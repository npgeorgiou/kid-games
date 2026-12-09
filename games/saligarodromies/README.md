# Σαλιγκαροδρομίες

Two snails race along a garden path. Each player draws lines on their own board through edge-touching tiles that share a colour or a picture; on release the tiles melt and the snail moves (colour 1 step per tile, picture 2, both 3). Every line uses a pencil; you start with one and a new one drops in every 2 seconds, up to 3. First snail to the finish wins. Two players on one touchscreen, or one player against the computer (three speeds). Rules: `design.md`.

## Files
- `design.md`: the design doc.
- `src/index.html`: the game source.
- `build.py`: builds `saligarodromies.html` (puts the sounds from `art/sounds/` in).
- `saligarodromies.html`: the built game.
- `tools/harness.py`, `tools/flows.py`, `tools/checks.txt`: the game's tests and the list the push check runs.

## Checks
`python3 tools/harness.py flows` (the push check runs it).

## Now
Prototype of the core race: boards, lines (also while tiles fall), melting and refilling, sparks, snails, computer player (3 speeds) with a pointing hand, pencils (start 1, +1 every 2 seconds, up to 3), pause, exit, replay. Race is 120 steps.

## Open
- Owner to pick rewards for long lines and for a line spanning a full row or column (ideas given in chat).
- Check with the child whether the medium computer is still too easy now that pencils exist.
- Prototype questions in `design.md` to answer with the child.

## Task list
- Board 5x5.
- Remove pencils.
- Sounds.
- Melted tiles dissolve.
- A line filling a whole row or column turns golden, then dissolves, leaving gems that match anything (how many gems: owner to pick).
- One-use button that resets the player's board.
- Pictures become resource symbols; a symbol line moves the snail like a colour line and collects that resource.
- Four track obstacles, each paid with a resource (ideas given in chat, owner to pick).
- Gardens where something chases the snails, and coop gardens where both work together (ideas given in chat, owner to pick).
