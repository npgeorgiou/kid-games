# Psifides: design doc

Status: approved

Sources: `docs/design-rules.md`, `docs/brief.txt` parts 1, 2, 3, 5, 7 (no catalogue entry: owner's game), `docs/proposals.md` (Tower Builder lessons), `docs/sounds.md`, `tools/ui-design/README.md`, El Greco's README and `lib/layout.json`, the owner's paper-mosaics script and palettes. Researched: glass is scored then snapped ([Bullseye](https://www.bullseyeglass.com/glass-cutting-basics/)); impact makes radial and concentric cracks ([NIST C1256](https://www.nist.gov/document/glassfracturespdf)); smalti are cut with hammer and hardy and set at angles to catch light ([Ravenna](https://www.ravennacittadelmosaico.it/en/story/the-words-of-mosaic/)); Middle Byzantine mosaics at Hosios Loukas, Nea Moni, Daphni, 11th century ([UNESCO 537](https://whc.unesco.org/en/list/537)).

## 1. Sheet

You are a mosaic maker. You take coloured glass or smalti, break it, keep the pieces in drawers, magnify and cut them, and lay them on a drawing that stays in view.

| Row | Content |
|---|---|
| Fantasy | A mosaic maker of 11th-century Byzantine Greece (period: owner). |
| Toy | Breaking glass, cutting along a line, turning and sliding shards. |
| Seconds loop | Pick colour, take material, break it, drag a piece, turn it, drop it on the mosaic, in a drawer or in the bin. |
| Minutes loop | Pick a drawing (El Greco's pages or own pencil drawing), fill it, tap done. No failing; undo. |
| Days loop | Mosaic and drawers stay between sessions; no gallery. |
| Mechanics | Part 2. |
| Dynamics | Big shards cover fast but fit badly; small ones fit but take tries; neighbouring shards continue the glass swirl. |
| Kinds of fun | Sensation, expression, discovery, fantasy. Not challenge, narrative, fellowship. |
| Competence | The break starts where he tapped or drew; the piece follows his finger. |
| Autonomy | Colour, where to break, where to place, how to turn. |
| Relatedness | Showing the finished mosaic. |
| Mastery | Optional: cover a drawing with thin gaps. |
| What would kill the fun | Pieces too small to grab; random-looking breaks; turning fighting dragging; clutter; lag with many pieces. |
| Prototype must answer | Is the break fun and the shards big enough? Does he turn with two fingers and the wheel? Does he find the drawers? Is the dark work surface clear? Does he fill a drawing? |

## 2. Full design

1. **Role.** Mosaic maker; appeal: glass breaking and the picture growing.
2. **Core loop.** As the seconds loop.
3. **Mechanics.**
   - Colour shelf: owner's palette, 12 groups, tap group then shade.
   - Material: glass sheet (flat colour with the owner's glass texture blended in Overlay mode; a shard keeps its part of the texture) or smalti (small chunky square, solid colour with a gleam). Unlimited.
   - Tap on a piece: it breaks with radial cracks from the tap and ring cracks joining them; each area is a piece. Same for glass and smalti.
   - Drag starting on a piece: moves it. Drag starting on empty surface: draws a cut line; every piece it crosses splits along the line, extended to the edges. No mode button.
   - Drawers: one per colour; drop a piece on its colour's drawer to put it away; tap a drawer to open it and see its pieces on the work surface; drag pieces out. Kept between sessions.
   - Work surface: a slight dark layer over the mosaic while a drawer is open or pieces are loose; the mosaic stays visible. Dropping on the mosaic places the piece; the layer goes when nothing is loose.
   - Magnify: Ctrl + wheel, or two-finger pinch; over a piece it magnifies the piece, over the board the board.
   - Turn: wheel over a piece, or two-finger twist.
   - Bin: drop a piece on it; it dissolves; undo brings it back.
   - Placing: no snapping; a placed piece can be picked up again.
   - Pencil: El Greco's Pencil and charcoal tool, 4th brush (`c)_Pencil-3_Large_4B`), copied alone.
   - Undo; Clear is a grown-up control.
4. **Objective.** Free creation; optional: cover the drawing; he taps done.
5. **Levels.** The drawings, easy to hard as in El Greco's `page-order.txt`; his own drawings.
6. **Difficulty.** No forced steps; all tools open; the ghost hand shows the next.
7. **Elements.** Glass, smalti, work surface, mosaic, colour shelf, drawers, bin, buttons (Pencil, Drawings, Undo, Done).
8. **Feedback.** Cracks spread from the tap; lifted pieces cast bigger shadows; clink on placing; every sound starts with its picture.
9. **Failure.** None; undo, move again, undo a throw.
10. **Session.** Stops at done; new drawings and colours.

**Quantities:** no numbers; unlimited material.
**Screen:** mosaic in the middle, colours and drawers left, buttons and bin right, nothing at the bottom edge; icons from `tools/icons/`; no text.
**Cues and sounds:** cues in `cues.json` (colour chosen, sheet appears, break, cut, lift, place, turn, throw, done); sounds from the owner (glass touch, break, scratch, smalti tap, place, done); no voice needed.
**Period and place:** 11th-century Byzantine Greece; El Greco's drawings are modern (owner's decision).

Owner exceptions to the rules: two-finger gestures (`design-rules.md` says no multi-touch-only gestures).

## 3. Completeness check

1 to 10 are answered in the part 2 items above: first minute (3), actions (3), rules (3), objective (4), decisions (Sheet: Dynamics), going wrong (9), later levels (5), cause and effect (8), another try (10), what to build (3, 7).

## 4. Prototype results

(none yet)

## 5 Redesign (owner change)
- Art area: 30 cm tall, full screen height, from the shelf edge to the right bar; glass sheet 5 x 5 cm, smalti 2 x 1 cm (owner photos), all drawn at true relative size.
- Right side: one master icon per colour family; drag left opens the drawer of its colours, looking like the chosen material (glass or smalti).
- Materials are dragged from the drawer; the first drag opens the left 1/3-screen shelf (separate work surface) with a memory strip of used colours.
- Break and cut happen only on the shelf; pieces show 2.5x bigger there and take real size on the board; the shelf closes when a piece is dragged out.
- Glass breaks as irregular shards, smaller near the tap. Clear-all button (undoable). Replaces per-colour drawers and the dark overlay.
- Glass break: cracks radiate from the tap point, with straight concentric segments ending in radial cracks (NIST C1256).
