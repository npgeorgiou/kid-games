# Psifides: design doc

Status: approved

Sources: `docs/design-rules.md`, `docs/brief.txt` parts 1, 2, 3, 5, 7 (no catalogue entry: owner's game), `docs/proposals.md` (Tower Builder lessons), `docs/sounds.md`, `tools/ui-design/README.md`, El Greco's README and `lib/layout.json`, the owner's paper-mosaics script and palettes. Researched: glass is scored then snapped ([Bullseye](https://www.bullseyeglass.com/glass-cutting-basics/)); impact makes radial and concentric cracks ([NIST C1256](https://www.nist.gov/document/glassfracturespdf)); smalti are cut with hammer and hardy and set at angles to catch light ([Ravenna](https://www.ravennacittadelmosaico.it/en/story/the-words-of-mosaic/)); Middle Byzantine mosaics at Hosios Loukas, Nea Moni, Daphni, 11th century ([UNESCO 537](https://whc.unesco.org/en/list/537)).

## 1. Sheet

You are a mosaic maker. You take coloured glass or smalti, break it, keep the spare ones on the shelf, magnify and cut them, and lay them on a drawing that stays in view.

| Row | Content |
|---|---|
| Fantasy | A mosaic maker of 11th-century Byzantine Greece (period: owner). |
| Toy | Breaking glass, cutting along a line, turning and sliding shards. |
| Seconds loop | Drag a colour out, break it, drag a piece, turn it, lay it on the art area or send it to the shelf. |
| Minutes loop | Pick a drawing (El Greco's pages or own pencil drawing), fill it by hand or with the autofill button. No failing; undo. |
| Days loop | Mosaic and shelf stay between sessions; no gallery. |
| Mechanics | Part 2. |
| Dynamics | Big shards cover fast but fit badly; small ones fit but take tries; neighbouring shards continue the glass swirl. |
| Kinds of fun | Sensation, expression, discovery, fantasy. Not challenge, narrative, fellowship. |
| Competence | The break starts where he tapped or drew; the piece follows his finger. |
| Autonomy | Colour, where to break, where to place, how to turn. |
| Relatedness | Showing the finished mosaic. |
| Mastery | Optional: cover a drawing with thin gaps. |
| What would kill the fun | Pieces too small to grab; random-looking breaks; turning fighting dragging; clutter; lag with many pieces. |
| Prototype must answer | Is the break fun and the shards big enough? Does he turn with two fingers and the wheel? Does he find the shelf? Does he fill a drawing? |

## 2. Full design

1. **Role.** Mosaic maker; appeal: glass breaking and the picture growing.
2. **Core loop.** As the seconds loop.
3. **Mechanics.**
   - Colour column (right): one button picks glass, small smalti or big smalti; below it one icon per colour family; drag left opens the drawer of its shades.
   - Material: glass 10 x 10 cm (the owner's glass texture) or smalti 2 x 1 and 7.5 x 7.5 cm (faces cut from the owner's photos: pits, glints, thickness; the see-through ones gather light on the side away from the lamp). Unlimited.
   - Tap on a piece: glass breaks into irregular shards, smaller near the tap; smalti splits cleanly in two.
   - Drag on a piece moves it; it stops at other pieces (never overlapping). Left drag on empty ground cuts. Right-button drag draws a loop that picks pieces (a finger draws the loop directly).
   - Shelf (pull the strip left, any width): on top 15 storage boxes, one per colour family; below, a work area. Picked pieces go to their box; a box opens in the air and one piece is taken to the work area. Kept between sessions.
   - Art area: 30 cm tall, between the tool column and the shelf strip; breaking and cutting work there and on the work area.
   - Magnify: Ctrl + wheel, or two-finger pinch; over a piece it magnifies the piece, over the board the board.
   - Turn: wheel over a piece, or two-finger twist.
   - Bin (work area): empties it; undo brings it back.
   - Placing: no snapping; a placed piece can be picked up again.
   - Pencil: El Greco's 4B pencil, speed is pressure. A colour tapped in a drawer while the pencil is on marks areas; eraser in four sizes.
   - Autofill (two buttons): lines laid in black pieces, or the areas grown to each line's middle. Every area but a thin one gets a row round its outline and then straight rows along its length (the background two rows and then level ones); thin and small round shapes are rows round their outline; a leaf is a stack of pieces lying across it; a coloured pencil line of 1.5 cm or more stacks the pieces of its area along it, lying across the line; each piece is a whole tile of the material in hand, or one cut from it (small smalti 2 x 1 cm whole; big smalti cut to 2.5 x 2.5 and glass to 1.5 x 1.5 cm, to be confirmed), trimmed with straight cuts only, as with the line tool; the pieces and appear one after another. A pencilled colour marks its area. Auto-laid pieces vary a little in shade and tilt.
   - Undo; Clear is a grown-up control.
4. **Objective.** Free creation; optional: cover the drawing.
5. **Levels.** The drawings, easy to hard as in El Greco's `page-order.txt`; his own drawings.
6. **Difficulty.** No forced steps; all tools open; the ghost hand shows the next.
7. **Elements.** Glass, smalti, art area, colour column, shelf, bin, buttons (Pencil, Eraser, Autofill, Drawings, Undo, Clear).
8. **Feedback.** Cracks spread from the tap; lifted pieces cast shadows; every sound starts with its picture.
9. **Failure.** None; undo, move again, undo a throw.
10. **Session.** Stops at done; new drawings and colours.

**Quantities:** no numbers; unlimited material.
**Screen:** tools left, art area in the middle, shelf strip and colour column right; icons from `tools/icons/`; no text.
**Cues and sounds:** cues in `cues.json` (colour chosen, break, cut, lift, place, turn, throw); sounds from the owner (glass touch, break, scratch, smalti tap, place); no voice needed.
**Period and place:** 11th-century Byzantine Greece; El Greco's drawings are modern (owner's decision).

Owner exceptions to the rules: two-finger gestures (`design-rules.md` says no multi-touch-only gestures).

## 3. Completeness check

1 to 10 are answered in the part 2 items above: first minute (3), actions (3), rules (3), objective (4), decisions (Sheet: Dynamics), going wrong (9), later levels (5), cause and effect (8), another try (10), what to build (3, 7).

## 4. Prototype results

(none yet)
