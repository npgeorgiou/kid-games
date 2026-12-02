# Coloring Book

A painting game for a curious four-year-old, on a touchscreen PC. Not a worksheet: a real paint box. The child paints on a sandbox paper with five tools that behave like the real materials (acrylic, watercolour, oil pastel, marker, and a simple digital brush), each with its own brushes, on three kinds of paper. Wet paint mixes like pigment and dries with time; watercolour runs and dries with darker rims; the pastel smears and blends. Stickers, palettes, a colour picker and a see-through guide picture help. Every picture is kept on the PC and can be opened again. Outline pictures to colour in: the lines stay on top, and paint stays inside one area.

## How to play

- **Start:** open `coloring-book.html` in a browser (one self-contained file). The newest picture opens.
- **Paint:** one finger (or the mouse, or a pen with pressure) paints; other fingers are ignored. A finger or the mouse presses harder the slower it moves. A stroke may start beside the paper and come in. Ctrl+Z takes back the last stroke.
- **Left side, drawing tools:** acrylic, watercolour, crayon (oil pastel), marker, simple brush, spray, shapes, ink, pencil, stickers. The buttons take the colour chosen.
- **Bottom, colours:** the colour buttons are paint buckets. A tap fills the bucket (a full brush); holding goes round a third, two thirds, full, every half second. Choosing another colour keeps the amount. The palette button opens the palettes (Basic and a guide picture's own palette on top, then four columns of 10, each palette a bar of stripes: monochromes, a line, rainbows, a line, then the rest from simple to busy); white and black buckets are added when a palette has none; the pipette picks a colour from the painting: touch, slide onto the colour (a big swatch shows it), lift to pick. With the sticker tool the bottom shows the stickers: drag one onto the paper, drag it off to remove it.
- **Right side:** brush (the brush shape, shown as the brush and as a real stroke of it), size (5 sizes, the same for every brush), canvas (a new picture on watercolour paper, smooth paper or cotton), guide picture (choose, show or hide, remove), outline pictures (a page with a half-coloured star: the categories as folders without names, each showing four of its pictures like thrown sheets; a category shows its pictures; one starts a new picture with it; My pictures: the + imports his own pictures from the PC, made pure black and white and kept on the PC), fill mode (only with an outline picture: the lock, a stroke paints only the area it starts in; the bucket, a tap paints the whole area with the drawing tool chosen, as strokes of the biggest size, one undo step), undo (all the way back), new picture, gallery (every kept picture, with delete), delete (press twice within a few seconds; a touch anywhere else takes the first press back).
- **Esc** closes the gallery and other views.

## Tools and brushes

**Brush EDICTS (owner 1 Dec), unbreakable:** speed is pressure; the bucket is how much paint (solid to see-through, and fresh paint versus mixing on wet brushes); size buttons are size; one row of real Krita brushes per tool, no twin rows. Full text: `experiments/README.md`.

| Tool | Brushes | What it does |
|---|---|---|
| Acrylic | round, flat, filbert, fan, rigger; a second row: the same five with impasto paint (a fuller brush, a thicker coat, deeper ridges) | thick paint pushed by bristles, leaves streaks and leftover paint, mixes while wet, the brush runs dry; the bucket level is how much paint is on the brush |
| Watercolour | round, flat, mop (wetter, softer), dry brush | see-through pigment in water: runs inside the wet area, dries with a darker rim, layers darken, granulates in the paper's dips |
| Crayon (oil pastel) | tip, side | thick and opaque in the paper's raised grain; the bucket level is how hard it presses; passes build up, smear and blend, small lumps |
| Marker | bullet, chisel | see-through ink: each layer darker, crossings and the edge darker |
| Simple | round, square, each sharp or soft | plain digital paint: opacity is the bucket level, the soft row has blurred edges |
| Spray | fine, coarse (droplet size) | an airbrush: puffs many times a second, so a fast hand leaves them further apart; droplets scattered over a round area, thinner at its edge, as far apart at every size |
| Shapes | square, circle, triangle, star, heart, grass | as the Squares Brush: each shape twice as wide across as the hand moved in one frame (the square half that along the stroke, the others in their own proportions), touching the next, turned with the stroke, outlined, each a slightly different colour; a tap makes one shape of his usual speed's size |
| Ink | round, nib | opaque ink of many fine strands, thinner the faster the hand; a quick hand throws splash drops |
| Pencil | sharp, side; a second row: the same, soft | coloured lead only on the paper's raised grain; the bucket level is how hard it presses; each pass lays its mark at once and every new pass (crossing, going back) adds a layer; the soft row lays a thinner see-through layer so colours mix |

Flat brushes are held at one fixed angle, unless the turn switch in the brush popup is on: then every brush turns with the stroke. The lift switch there (off at the start) makes a fast hand lift the brush: above about 55 cm/s it rises, the faster the quicker, and once off it stays off until a new touch. The brush popup shows real strokes of each brush on the chosen canvas (`lib/previews`).

## Where things are

| Path | What it is |
|---|---|
| `coloring-book.html` | **The game.** Built by `build.py`; never edit it by hand. |
| `src/index.html` | The game's code, one file with `SECTION:` markers (`grep -n "SECTION:"`); its model in plain words is in the MODEL section. |
| `build.py` | Inlines Mixbox, the icons, the palettes and the brush previews into the one game file; also builds `experiments/brushes.html`. |
| `lib/mixbox/` | Mixbox pigment mixing (shader `mixbox.glsl`, lookup picture `mixbox_lut.png`, `LICENSE`: CC BY-NC 4.0, Secret Weapons). |
| `lib/phosphor/` | Phosphor icons used on the buttons (`LICENSE`: MIT). |
| `lib/palettes/palettes.txt` | The palettes shown in the four columns (the owner's own), with the divider marks. |
| `lib/owner-palettes/` | The owner's palette files (22 Nov), the source of the four columns. |
| `lib/pages/<folder>/<name>.png` | The outline pictures (black lines on white, 1-bit PNG), built into the game file. |
| `lib/page-order.txt` | The pages from easy to hard (many small areas and busy lines are hard), made by `tools/page_order.py`; each folder shows them in this order. |
| `tools/page_order.py` | Sorts the pages from easy to hard (needs opencv-python). |
| `lib/previews/` | The brush popup's stroke pictures, one file per canvas; made by `tools/previews.py`. |
| `design.md` | The design sheet approved at the start (20 Nov). |
| `WARNINGS.md` | Traps found while working on this game. **Read first.** |
| `owner-shots/` | The owner's pictures, named by date. |
| `tools/harness.py` | Builds the game and runs its play-through tests. |
| `tools/ci-checks.txt` | The list of every check of the game, run on GitHub when a push or pull request changes this game or something shared. |
| `tools/flows.py` | Play-through tests (`SECTION:` markers): the real page, real clicks, keys, drags and touches, at a finger's speed. The whole-game run (`whole_game`, section WHOLE GAME) plus separate short tests of each tool. |
| `tools/backdoors.txt` | What a shortcut through the game's insides looks like; a test containing one is refused. |
| `tools/previews.py` | Paints the brush previews straight through the game's stroke code (under 2 minutes). |
| `experiments/` | New brushes copied from Krita's presets, built here before they go into the game: the presets' settings, tips and textures, Krita's reference pictures, Spectral.js, tools, the shared brush core and its page `experiments/brushes.html`; its own `README.md`. |
| `tools/looks.py`, `tools/looks/` | Saves every brush's normal stroke as a picture; the `brush_looks` test fails when a brush no longer looks like its picture. |

Shared with other games, at the repo root: `.githooks/` (the commit gate), `docs/design-rules.md` (rules for every game).

## Adding outline pictures

1. Put the pages (black and white PNGs) in `lib/pages/<category>/`; the categories and their order are `CATS` in `src/index.html` (OUTLINE).
2. `python3 tools/page_order.py`, then `python3 build.py`.
3. Commit the pages, `lib/page-order.txt` and the built game.

In the game: the outline-picture button on the right (a page with a half-coloured star), then a category, shows them; a tap on one starts a new picture with it.

## Running the checks

From this folder (once per clone: `git config core.hooksPath .githooks`):

- `python3 tools/harness.py flows [names]` -- the play-through tests; a whole-game step can be run alone by its name while it is built.

How the tests are laid out (a sandbox with no levels):
- **Now (owner 30 Nov):** `python3 tools/harness.py flows` runs only the Krita brushes page's tests (`kb_`), all at once over 6 browsers, in under 60 s. The game's own tests rest until the Krita brushes go into the game; each still runs by name (`harness.py flows whole_game`).
- **Krita page tests:** one test per family (up to 7 brushes) tries every brush: paints only where the finger went, a frame of moves in under 8 ms, no stuck move, no growing memory. What depends on shared code (mixing, carrying wet paint, a marker going back over itself, a flick, the game-brush buttons) is tried with one brush.
- **The whole-game run** (`whole_game`, about 2.5 minutes) plays the game on the full paper in the order the child meets it: painting, every drawing tool, the brush popup, the buckets, the palette popup, the colour picker, undo and Ctrl+Z, stickers, the guide picture, canvases, the gallery, deleting, keeping pictures. Each part is checked once, at its place; between parts it does what he would: Esc, back to the Basic palette, a new page. UI and order rules go here.
- **Separate short tests** (every other flow): how one drawing tool or brush looks or behaves (mixing, drying, lifting, splashes, widths, frame times, brush pictures). Each starts on its own fresh paper, often a small test paper, and needs many repeats or a precise start, so they stay out of the long run. They run at the same time as the whole-game run, split over machines on GitHub (`tools/ci-checks.txt`).
- A new owner rule about what he sees in the game's screens goes into the whole-game run at its place; a rule about a tool's look or physics is a separate short test.
- Tests only read the page (where things are drawn, what the paper shows, what is kept); time passes through the page's clock or real waiting, never by a call into the game (`tools/backdoors.txt`).
- `python3 tools/previews.py` -- remake the brush previews after any change to how a tool, brush or canvas looks.
- `python3 tools/looks.py` -- save the brush pictures again, only when a brush's look was meant to change.

Each flow runs on a test paper (`coloring-book.html?paper=400x250@600,375`): that part of the full 1600x1000 paper, with the same canvas grain there, so a flow paints only the paper it needs. The flows that measure speed or the undo room keep the full paper.

How to work on the look: try numbers with direct measurements (strokes painted straight through the game's stroke code, as `tools/previews.py` does, no finger-speed drags); run the real-speed flow only once at the end. After the first version of anything visual, take one full-size screenshot and look at it before tuning anything.

Every check passes. A commit that changes the game must name its flow (`Flow: coloring-book <flow>`); the commit gate runs it and refuses the commit if it does not pass.

## Now

Sandbox paper, paint engine on the graphics card, aiming at Rebelle's look. Words: "drawing tool" = acrylic, watercolour, crayon (oil pastel), marker, simple, spray, shapes, ink, pencil; "brush" = the brush shape inside one drawing tool; "colour button" = a paint bucket filled to the paint amount. Palettes are stripe bars in four columns of 12 with bold dark dividers, a palette that runs along the spectrum runs reddish first, the rest keep their own order; the extras include scene palettes from Coolors he chose: monochromes (Payne's grey between Blue and Purple) and a grey scale, a bit wider than his files, rainbows, then the extras by number of hues (one, two, three, more); no palette colour is ever dropped (a palette's own near-white or near-black is its white or black bucket, always first). The chosen bucket is a little bigger and ringed, and fits between the paper and the screen edge. Brushes and the pointer turn with the stroke (switch in the brush popup). Speed acts as pressure, and with the lift switch on a fast hand lifts the brush (numbers LIFT_FROM 2000, LIFT_FAST 4000, LIFT_TIME 0.17 in src K: paper dots a second, about 36 a cm); once off the paper it stays off until a new touch. Spray is an airbrush puffing on the clock; shapes are the Squares Brush; ink is fine strands that splash at quick (not lifting) speed. Tests include every brush's look (tools/looks) and every brush picture.

## Open

- Outline pictures (30 Nov, no tests by his choice): lines on top, areas numbered when a page opens, lock and bucket modes (OUTLINE section); any brush that paints through pass() is kept inside the area. Wet watercolour that keeps running after a stroke is not kept inside the area. His 1259 pages are in 19 categories, sorted by their names; Ctrl+tap on a page (for him only) takes it out on this PC and logs `DELETE lib/pages/...` in the console, so it can be deleted from the repo; the game file is about 29 MB with them inside.

Do next, in this order (his words are in the Task list):
- Krita brushes page (on main): every Krita page test passes, the slowest brushes (Impasto, Rake) near 7 ms a frame, so a busy test machine can still push one over 8 ms. Next: his final brush set into the game, replacing its brushes, and the speed settings on the game page (Task list); then his 30 Nov list. The game's own tests rest until then (run by name). GitHub's test run is turned off on GitHub, so only the tests here run.
- Watercolour brush library and look (his 25 Nov pages), then 17-21; crayon (22); marker (23); spray other shapes; slow separate tests; drying times; outline pictures later.

## Task list

- Tools page (1 Dec), `experiments/candidates.html`: his final brush set (136 brushes in 13 tools, BRUSHSET bbaa65d5, owner 3 Dec; full-bucket strengths in `list.json`): Acrylic and Basic each split into wet (the smudge engine, mixing with the paint under it) and dry, Impasto, Watercolour, Crayon/chalk, Pencil/charcoal, Marker, Ink, Airbrush/spray, Textures, Effects (Stamps and Shapes merged into these two by him); Basic only brushes copying no material; blenders sit with the paint they push; moves by hand in `moved.txt`), each set its own colour, dragging a brush onto another tool's button moves it there (named in the export as MOVED lines); tapping a brush marks its look-alikes and paints the six drawings (his zigzag crossed by yellow and a circle closing into a tail, speeding up through the speeds that lift the brush, and a wavy line and two short lines, in two rows: smallest and second size, then second-to-biggest and third size; the same line for every brush, squeezed to the paper, a brush wider than its drawing painted at its width) for it and each look-alike, named, each tap under the last (White paper starts again at the top), with room left to draw under them; pencil and ink black instead of blue (owner 2 Dec; look-alikes from those drawings, `experiments/tools/lookalikes.py`; taken out of Acrylic and Basic, marked in the others, compared across tools except Impasto, Stamps, Textures, Shapes and patterns, Effects); sizes fitted to the circle (strokes and taps); strength is the preset's own (as in Krita) times his "Full bucket strength" per brush, exported with the set. He picks with the X and pastes back the "Export final brush set" text (`BRUSHSET <list id>`, per tool the kept places and `| place=%` strengths); then those become the game's brushes.
  - Sizes: measure again (`brush_sheet.py` + `fit_brushes.py`, two rounds, ~30 min each) since every brush got the one shared pressure curve; kc_fit fails until then.
  - A wet brush that touched blue a little turned fully blue (brush unknown: he could not find it again).
  - The kc_ tests time out together (the page is ~240 MB): make them faster so the commit check can run.
  - Unknown: orange bits around a stroke that vanish when it ends (he saw it; brush not named, not reproduced here).
  - Unknown: Memileo dabs too far apart.
  - The tools page tests that name a cut brush (kc_undo, kc_bucket, kc_wet, kc_glaze) need their brushes renamed before the next commit with the check on.
  - Packs he may add to "final brushes": David Revoy Speedpaintings, Soak Ink, CSP-like ink pen, Leafy Watercolor, Zedig, JShinn Smudge and Material and Veg, Raghukamath V2, hard-edge charcoals.
- Krita brushes page (30 Nov): Acrylic (wet) takes up the paper's colour; Chalk details less flow and its texture; going over the same place darkens alike in one stroke and in two; Pencil-3 grain and Marker Dry streaks differ from Krita.
- Next chat (owner 3 Dec): import the final brush set (`experiments/krita/candidates/list.json`, 13 tools, with his full-bucket strengths and size factors) into the drawing game, replacing its brushes: each tool's popup brushes, bucket level as paint, size on the size buttons and mouse wheel.
- Next chat (owner 3 Dec): move the speed settings (drop starts at, lowest reached at, lowest pressure, gentle start; his values 8700 px/s, 15000 px/s, 0, 1.2) into a settings area on the game page, so he can keep changing them.

Numbers are his points of 23 Nov; pictures in `owner-shots/2026-11-23-*`. Acrylic and impasto references of 25 Nov: `owner-shots/2026-11-25-acrylic-*`, `owner-shots/2026-11-25-impasto-*`.

- Acrylic (25 Nov): strokes like his acrylic pictures (`owner-shots/2026-11-25-acrylic-*`): flat opaque paint, scratchy broken dry-brush edges and ends, strokes on top of strokes keep their colour, wet paints mix like fluids (blue and yellow make a rich green), a full brush lasts long but does run out, no outlines when it runs out; then 5 basic brushes, each also as impasto (`owner-shots/2026-11-25-impasto-*`).
- Acrylic 11: more impasto, like the side-by-side picture (https://m.media-amazon.com/images/I/71K2vrgLFRL.jpg).
- Acrylic 12: passes over earlier acrylic make fish scales; must look natural.
- Watercolour brush library (25 Nov): real brushes, and strokes that look like these pages and their "Similar images": https://www.shutterstock.com/image-vector/green-watercolor-splash-stain-paint-brush-2501995219, https://www.shutterstock.com/image-vector/watercolor-paint-textures-set-water-color-2819536941.
- Acrylic 25: brushes by behaviour, not only tip shape (e.g. speckles, many thin lines like pine needles): bristles that move when dragged.
- Watercolour 17: the 3rd brush mixes more.
- Watercolour 18: the second row is the first row's shapes with more water, for softer colour-to-colour mixing.
- Watercolour 19: stroke edges a bit irregular, as a real brush makes them (side-by-side picture).
- Watercolour 20: the dried look (speckles and everything else drying makes) more real and more intense.
- Watercolour 21: the 4th brush is bad.
- Crayon 22: the oil pastel looks like bad 3D; match his oil pastel pictures.
- Marker 23: model it from scratch: takes the paper texture, darkens when a stroke goes back over itself without lifting, darker outer edges (coffee-ring), darker where it crosses dry earlier ink.
- Spray: spray other shapes too, such as stars and other icons.
