# Psifides

Mosaic game: take glass or smalti from the colour column, break and cut it on the art area (30 cm tall), keep unused pieces in the shelf, lay pieces on a drawing or on your own pencil drawing. Design: `design.md`.

## How to play
- Right column: one button cycles glass (10x10 cm), small smalti (1x2 cm), big smalti (7.5x7.5 cm); below it one line of colours. Tap a colour for a drawer of shades; drag a shade out: the piece comes at real size. With the pencil on, a tap on a shade colours the pencil.
- Tap a piece: it breaks. Drag a piece: it moves and stops at contact with other pieces. Left drag on empty ground: cuts. Right-button drag: a closed loop picks the pieces inside (a finger draws the loop directly). Middle button drag: moves the view.
- Picked pieces: right-button drag from them to the right, or tap the arrow that appears, sends them to the shelf.
- Shelf: pull the strip left to open it as wide as wanted. Top: 15 storage boxes, one per colour family; drag down or tap a box to see its pieces in the air, pick one to the work area. Bottom: work area, same loop works.
- Wheel over a piece turns it; Ctrl + wheel or pinch magnifies its surface. Ctrl+Z undoes.
- Pencil (speed is pressure; four sizes; the grey dot returns it to graphite), eraser with four sizes.
- Magic wand with a black bar: autofill with the lines in black pieces. Plain wand: the areas meet in the middle of each line. Both cut tight pieces of the material in hand and lay them one by one; areas marked with a coloured pencil take that colour, and a longer coloured line stacks the pieces along it, lying across it.

## Files
- `psifides.html`: the game (palette, textures, 6 drawings, smalti faces, El Greco's brush core and pencil embedded).
- `design.md`: the design doc.
- `refs/art/`: finished mosaics to imitate; `links.md` there lists examples still to save.
- `refs/tesserae/`: what a tessera looks like (smalti with ruler).
- `refs/pencil-line-leaf.png`: the owner's pencil-line example.
- `WARNINGS.md`: traps.
- `tools/checks.txt`: no checks yet.
- `tools/embed.py`: puts the smalti faces, the pencil and the icons into the game.

## Now
Real-size pieces without overlap, shelf, loop selection, undo, eraser, El Greco pencil, autofill (whole tiles trimmed with straight cuts), smalti faces from the photos.

## Open
- The owner judges the autofill bad; only its outline rows work reasonably.
- Smalti look waits for his judgement; no sounds.

## Task list
- Autofill: lay one tile at a time, with a fit check that decides whether it stays or is cut, and how; no needless fragments or wide gaps; compare with `refs/art/`.
- Pencil line gives the general direction of placement: a leaf is parallel pieces stacked from top to bottom, one stack each side (`refs/pencil-line-leaf.png`).
- Save the smalti tiling examples in `refs/art/links.md` into `refs/art/` (he attaches them, or allows their hosts in Claude's network settings).
- Ask him the cut sizes for glass (now 1.5 cm) and big smalti (now 2.5 cm).
- Tests.
