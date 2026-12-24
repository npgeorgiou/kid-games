# Σαλιγκαροδρομίες

Two snails race along a zig-zag isometric track. Each player draws lines on their own 5x5 board through edge-touching tiles that share a colour or a picture; on release the tiles dissolve and the snail moves 1 spot per tile and 2 from the 4th on (2:2, 3:3, 4:5, 5:7, 6:9), twice that when they share both. A whole row or column in a line leaves gems that join any line. Five levels: colours only; then one obstacle is added per level: two bird obstacles (strawberries) at level 2, then one bird obstacle plus water (leaves), a gap in the ground (sticks), a frog (worms). A line with a picture sends it to the marks on the next obstacle that wants it; full marks let the snail pass. Every line drops a tile into the player's nitro column; five alike turn it golden, and a tap dashes the snail 36 spots. At the end of a race: replay, or next level. Two players on one touchscreen, or one player against the computer (three speeds). A snail's hidden part shows as an outline in its colour. On a chase level the chicken pecks the snail it catches. Rules: `design.md`.

## Files
- `design.md`: the design doc.
- `src/index.html`: the game source.
- `tools/make-sounds.py`: makes the game's sounds into `art/sounds/` and brings them to -16 LUFS.
- `art/sounds/`: the game's sounds.
- `art/garden/`: the garden pictures, one file each.
- `art/tiles/`: the owner's flat ground pictures (top faces of his isometric tiles, cut square): dirt 1 and 4 for the track, the bend picture (art/tiles/tile-dirt2) for its bends, the extra tile for the meadow tiles in its notches, grass 6 far from the track, the other grasses near it.
- `art/snail/`: the snail pictures, one per colour and heading.
- `art/model/`: the owner's models. `tools/render-bird.py` renders the animated bird into `art/bird/`; `tools/render-models.py` renders the frog, the bridge planks and the green turning gem into `art/frog/`, `art/bridge/` and `art/gem/` (both use `tools/raster.py` and `tools/fbx.py`); `tools/render-chicken.py` renders the chicken walking and pecking (`art/model/chicken.blend`, read by `tools/blend.py`) into `art/chicken/`.
- `lib/`: GSAP (`gsap.min.js`) and canvas-confetti (`canvas-confetti.js`), put into the game by the build.
- `build.py`: builds `saligarodromies.html` (puts the sounds from `art/sounds/` and the libraries from `lib/` in).
- `saligarodromies.html`: the built game.
- `tools/harness.py`, `tools/flows.py`, `tools/checks.txt`: the game's tests and the list the push check runs.

## Checks
`python3 tools/harness.py flows` (the push check runs it).

## Now
It is in the library page. The track and the meadow are drawn with the owner's tiles.
Eight levels on the 3D isometric track (6 to 8: a race with a walking chicken chasing the snails): snails turning with the track, the owner's animated bird, what obstacles want marked as a vertical line of spots on their tile, start lights that fill one a second, a nitro column beside each board, pause, a back button to the library; at the end of a race the snails travel from the track to a joined two-block podium, with confetti (the winner higher, on gold, with a star). The computer-against-computer race is for the tests only.

## Open
- Owner to set the placeholders in `design.md` (how much each obstacle wants, where they stand, hoe timing).
- Owner will supply art for obstacles.
- The script and model that render the snail pictures are not in the repo.
- `art/garden/` is unused by the 3D race.
- Check with the child whether the computer speeds give close races.
- Prototype questions in `design.md` to answer with the child.

## Task list
- Chase gardens (gardens to choose from).
- A level whose track also goes up onto a higher level (snails climbing), for variety.
