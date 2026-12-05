# El Greco (Ελ Γκρέκο)

A painting game for a curious four-year-old, on a touchscreen PC. Not a worksheet: a real paint box. The child paints on a sandbox paper with five tools that behave like the real materials (acrylic, watercolour, oil pastel, marker, and a simple digital brush), each with its own brushes, on three kinds of paper. Wet paint mixes like pigment and dries with time; watercolour runs and dries with darker rims; the pastel smears and blends. Stickers, palettes, a colour picker and a see-through guide picture help. Every picture is kept on the PC and can be opened again. Outline pictures to colour in: the lines stay on top, and paint stays inside one area.

## How to play

- **Start:** open `el-greco.html` in a browser (one self-contained file). The newest picture opens.
- **Paint:** one finger (or the mouse, or a pen with pressure) paints; other fingers are ignored. A finger or the mouse presses harder the slower it moves. A stroke may start beside the paper and come in. Ctrl+Z takes back the last stroke.
- **Left side, drawing tools:** his tools (see Tools and brushes) and stickers, one column. A tap chooses the tool and opens its brushes beside it; drag one to move it. The buttons take the colour chosen.
- **Top right:** the settings: his speed settings and the export of his tools and brushes.
- **Bottom, colours:** the colour buttons are paint buckets. A tap fills the bucket (a full brush); holding goes round a third, two thirds, full, every half second. Choosing another colour keeps the amount. The palette button opens the palettes (Basic and a guide picture's own palette on top, then four columns of 10, each palette a bar of stripes: monochromes, a line, rainbows, a line, then the rest from simple to busy); white and black buckets are added when a palette has none; the pipette picks a colour from the painting: touch, slide onto the colour (a big swatch shows it), lift to pick. With the sticker tool the bottom shows the stickers: drag one onto the paper, drag it off to remove it.
- **Right side:** brush (the brush shape, shown as the brush and as a real stroke of it), size (6 sizes, the same for every brush), canvas (a new picture on watercolour paper, smooth paper or cotton), guide picture (choose, show or hide, remove), outline pictures (a page with a half-coloured star: the categories as folders without names, each showing four of its pictures like thrown sheets; a category shows its pictures; one starts a new picture with it; My pictures: the + imports his own pictures from the PC, made pure black and white and kept on the PC), fill mode (only with an outline picture: the lock, a stroke paints only the area it starts in; the bucket, a tap paints the whole area with the drawing tool chosen, as strokes of the biggest size, one undo step), undo (all the way back), new picture, gallery (every kept picture, with delete), delete (press twice within a few seconds; a touch anywhere else takes the first press back).
- **Esc** closes the gallery and other views.

## Tools and brushes

**Brush EDICTS (owner 1 Dec), unbreakable:** speed is pressure; the bucket is how much paint (solid to see-through, and fresh paint versus mixing on wet brushes); size buttons and the mouse wheel are size, and at a finger's usual speed every brush paints the circle's width, the middle of its widths across, down and diagonally (owner 3 Dec); one row of real Krita brushes per tool, except acrylic (dry, wet, impasto rows), basic (dry, wet) and airbrush and spray (speckles, solid) (owner 3 Dec). Full text: `experiments/README.md`.

His final brush set (owner 3 Dec, `experiments/krita/candidates/list.json`, 136 brushes) in 10 tools on the left, one column, plus stickers, in the order of `lib/layout.json` (acrylic: dry, wet and impasto rows, watercolour, crayon and chalk, pencil and charcoal, marker, ink, airbrush and spray, textures, basic: dry and wet rows, effects). He rearranges them (owner 3 Dec): drag a tool to another tool's place, drag a brush in the brush popup to another brush's place or to a row's empty end, X deletes a brush; kept on the PC. The export (in the settings, top right) shows the layout as text (`LAYOUT [...]`) to paste back; it then becomes `lib/layout.json`. The brush popup shows each brush as its own stroke, twice a button's width, a drop on wet brushes: his zigzag painted by the brush at size 4, slow at the top, speeding up to where his speed settings reach their lowest pressure at the bottom, sprays three times over, cut to what it painted (`lib/previews.json`, made by `tools/previews.py`). The finger's points are painted a frame's share at a time, so the screen keeps moving; a brush slower than the hand finishes after the finger lifts. They paint on the shared Krita core (`experiments/src/brush-core.js`). The settings button opens his speed settings (drop starts at, lowest reached at, lowest pressure, gentle start), kept on the PC. Plain paper: no paper textures (owner 3 Dec).

## Where things are

| Path | What it is |
|---|---|
| `el-greco.html` | **The game.** Built by `build.py` (`python3 build.py`); never edit it by hand; not kept in git (over GitHub's 100 MB limit with his brushes). |
| `src/index.html` | The game's code, one file with `SECTION:` markers (`grep -n "SECTION:"`); its model in plain words is in the MODEL section. |
| `build.py` | Inlines the icons, the palettes, the outline pictures and his brush set (presets, tips, textures, the Krita core, Mixbox's table) into the one game file; also builds the experiments pages. |
| `lib/mixbox/` | Mixbox pigment mixing (lookup picture `mixbox_lut.png`, `LICENSE`: CC BY-NC 4.0, Secret Weapons). |
| `lib/phosphor/` | Phosphor icons used on the buttons (`LICENSE`: MIT). |
| `lib/palettes/palettes.txt` | The palettes shown in the four columns (the owner's own), with the divider marks. |
| `lib/owner-palettes/` | The owner's palette files (22 Nov), the source of the four columns. |
| `lib/pages/<folder>/<name>.png` | The outline pictures (black lines on white, 1-bit PNG), built into the game file. |
| `lib/page-order.txt` | The pages from easy to hard (many small areas and busy lines are hard), made by `tools/page_order.py`; each folder shows them in this order. |
| `lib/layout.json` | His tools' order and each tool's brush rows (by brush name), the layout a new PC starts with; his export replaces it. |
| `tools/fit_sizes.py` | Fits every brush's size factors (in `list.json`) so its stroke, across, down and diagonally, is as wide as the size circle (about 15 minutes; build before and after, then `tools/previews.py`). |
| `tools/previews.py`, `lib/previews.json` | The brush popup's pictures, painted by the game's own stroke (a few minutes; build before and after). |

**Brush pictures, rule (owner 5 Dec):** every brush picture is painted in one colour, his Payne's grey palette's 42586D (one shade darker than the Payne's grey swatch #536878), on plain paper. Textures fill their whole picture with rows back and forth, each row's edge seen over the next, at the size their pattern reads; effects that are not a line show a patch of rows with its edges in the picture; every other brush shows his zigzag. Pictures are never zoomed in past what was painted. A picture is checked at the button's size: a person must see its details there.

| `tools/page_order.py` | Sorts the pages from easy to hard (needs opencv-python). |
| `design.md` | The design sheet approved at the start (20 Nov). |
| `WARNINGS.md` | Traps found while working on this game. **Read first.** |
| `owner-shots/` | The owner's pictures, named by date. |
| `tools/harness.py` | Builds the game and runs its play-through tests. |
| `tools/ci-checks.txt` | The list of every check of the game, run on GitHub when a push or pull request changes this game or something shared. |
| `tools/flows.py` | Play-through tests (`SECTION:` markers): the real page, real clicks, keys, drags and touches, at a finger's speed. The whole-game run (`whole_game`, section WHOLE GAME) plus separate short tests of each tool. |
| `tools/backdoors.txt` | What a shortcut through the game's insides looks like; a test containing one is refused. |
| `experiments/` | New brushes copied from Krita's presets, built here before they go into the game: the presets' settings, tips and textures, Krita's reference pictures, Spectral.js, tools, the shared brush core and its page `experiments/brushes.html`; its own `README.md`. |
| `experiments/wet_brushes_page.py` | Builds the wet-brushes test page (only the wet brushes, nothing painted on tapping a brush, left half of the paper blue): `python3 experiments/wet_brushes_page.py /tmp/wet-brushes.html`. |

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

Each flow runs on a test paper (`el-greco.html?paper=400x250@600,375`): that part of the full 1600x1000 paper, with the same canvas grain there, so a flow paints only the paper it needs. The flows that measure speed or the undo room keep the full paper.

How to work on the look: try numbers with direct measurements (strokes painted straight through the game's stroke code, as `tools/previews.py` does, no finger-speed drags); run the real-speed flow only once at the end. After the first version of anything visual, take one full-size screenshot and look at it before tuning anything.

Every check passes. A commit that changes the game must name its flow (`Flow: el-greco <flow>`); the commit gate runs it and refuses the commit if it does not pass.

## Now

His final Krita brush set is the game's brushes, on plain paper, in tools and brush rows he arranges; every brush paints the size circle's width. Wet brushes are Krita's own colour smudge: the bucket is the whole stroke's opacity, pressure is the finger's speed, a brush never runs dry; every smudge brush of his set lays its own colour, each at his colour rate (fresh colour against mixing).

## Open

- Outline pictures (30 Nov, no tests by his choice): lines on top, areas numbered when a page opens, lock and bucket modes (OUTLINE section); any brush that paints through pass() is kept inside the area. Wet watercolour that keeps running after a stroke is not kept inside the area. His 1259 pages are in 19 categories, sorted by their names; Ctrl+tap on a page (for him only) takes it out on this PC and logs `DELETE lib/pages/...` in the console, so it can be deleted from the repo; the game file is about 29 MB with them inside.

Do next, in this order (his words are in the Task list): his colour values per wet brush (he sends the export's COLOUR lines from the wet-brushes page); the 7 markers, modelled from scratch (none is right yet); every brush as on the candidates page; faster wet brushes.

## Task list

- Wet brushes' colour (5 Dec): with colour switched on (4 Dec), Squaredisplace and Fyrverkeri stopped smudging, the Rakurri textures lose their sharpness when they blend, the Basic wets do not mix at full opacity. The wet-brushes page (`experiments/wet_brushes_page.py`) has a Colour slider per brush; he sends the values (export: `COLOUR <percent>% | <brush>`), then they go into the brush set.
- Brushes (3 Dec): every brush must paint as on `experiments/candidates.html` (where he chose them), only at its circle size. Check all 136 against the candidates page at every speed setting and every size.
- Markers (3 Dec; 4 Dec: still no marker right): all 7 brushes of the marker tool paint wrongly; each must take the paper texture, darken when a stroke goes back over itself without lifting, have darker outer edges (coffee ring) and darken where it crosses dry earlier ink.
- Fast strokes (3 Dec): the heaviest brushes (memileo knives, Fur Comb Blend, Clooms fine dry drawing) paint slower than a fast hand and finish after the lift; make the wet-brush painting faster.
- The game's tests are not yet updated to his brush set (old tool tests removed, new ones written in tools/flows.py but not run; the paper-size rule fails with two tool columns).
- Tools page (1 Dec), `experiments/candidates.html`: his final brush set (136 brushes in 13 tools, BRUSHSET bbaa65d5, owner 3 Dec; full-bucket strengths in `list.json`): Acrylic and Basic each split into wet (the smudge engine, mixing with the paint under it) and dry, Impasto, Watercolour, Crayon/chalk, Pencil/charcoal, Marker, Ink, Airbrush/spray, Textures, Effects (Stamps and Shapes merged into these two by him); Basic only brushes copying no material; blenders sit with the paint they push; moves by hand in `moved.txt`), each set its own colour, dragging a brush onto another tool's button moves it there (named in the export as MOVED lines); tapping a brush marks its look-alikes and paints the six drawings (his zigzag crossed by yellow and a circle closing into a tail, speeding up through the speeds that lift the brush, and a wavy line and two short lines, in two rows: smallest and second size, then second-to-biggest and third size; the same line for every brush, squeezed to the paper, a brush wider than its drawing painted at its width) for it and each look-alike, named, each tap under the last (White paper starts again at the top), with room left to draw under them; pencil and ink black instead of blue (owner 2 Dec; look-alikes from those drawings, `experiments/tools/lookalikes.py`; taken out of Acrylic and Basic, marked in the others, compared across tools except Impasto, Stamps, Textures, Shapes and patterns, Effects); sizes fitted to the circle (strokes and taps); strength is the preset's own (as in Krita) times his "Full bucket strength" per brush, exported with the set. He picks with the X and pastes back the "Export final brush set" text (`BRUSHSET <list id>`, per tool the kept places and `| place=%` strengths); then those become the game's brushes.
  - The kc_ tests time out together (the page is ~240 MB): make them faster so the commit check can run.
  - Unknown: orange bits around a stroke that vanish when it ends (he saw it; brush not named, not reproduced here).
  - Unknown: Memileo dabs too far apart.
  - The tools page tests that name a cut brush (kc_undo, kc_bucket, kc_wet, kc_glaze) need their brushes renamed before the next commit with the check on.
  - Packs he may add to "final brushes": David Revoy Speedpaintings, Soak Ink, CSP-like ink pen, Leafy Watercolor, Zedig, JShinn Smudge and Material and Veg, Raghukamath V2, hard-edge charcoals.
- Krita brushes page (30 Nov): Acrylic (wet) takes up the paper's colour; Chalk details less flow and its texture; going over the same place darkens alike in one stroke and in two; Pencil-3 grain and Marker Dry streaks differ from Krita.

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
- Spray: spray other shapes too, such as stars and other icons.
