# El Greco (Ελ Γκρέκο)

A painting game for a curious four-year-old, on a touchscreen PC. Not a worksheet: a real paint box. The child paints on a sandbox paper with five tools that behave like the real materials (acrylic, watercolour, oil pastel, marker, and a simple digital brush), each with its own brushes, on three kinds of paper. Wet paint mixes like pigment and dries with time; watercolour runs and dries with darker rims; the pastel smears and blends. Stickers, palettes, a colour picker and a see-through guide picture help. Every picture is kept on the PC and can be opened again. Outline pictures to colour in: the lines stay on top, and paint stays inside one area.

## How to play

- **Start:** open `el-greco.html` in a browser (one self-contained file). The newest picture opens.
- **Paint:** the stroke follows a smooth curve through the finger's points; every finger paints its own stroke at once (or the mouse, or a pen with pressure); strokes made together are one undo step. A finger or the mouse presses harder the slower it moves. A stroke may start beside the paper and come in. Ctrl+Z takes back the last stroke.
- **Left side, drawing tools:** his tools (see Tools and brushes) and stickers, one column. A tap chooses the tool and opens its brushes beside it; drag one to move it. The buttons take the colour chosen.
- **Top right:** the settings: his speed settings, Move and delete brushes (on or off, off at first), and the export of his tools and brushes.
- **Bottom, colours:** the colours are one column of wide rectangles, the chosen one ringed; a rectangle's empty part is a darker brown. A tap on a colour chooses it; a tap on the chosen colour goes round a third, two thirds, full, shown as the rectangle filling sideways (still shown while a lighter or darker step of it is chosen). Under the palette colours and the palette button come one lightness box and 7 harmonies of the chosen colour, a line between them. The box is split by a vertical line: the left half one step lighter, the right half one step darker, in equal steps of how light the eye sees them, the same both ways (smaller on a side without room for them), four steps towards white and four towards black, never reaching them, so every colour has lighter and darker steps; a tap on a half chooses that step and moves the scale one step that way; the scale starts from the master colour (the last palette colour, harmony or pipette pick); it is an adjustment, so it shows no amount. The 7 harmonies are of the 9: analogous, tetradic, triadic, split complementary and complementary, with two left out for each colour: where two share a colour name, the one nearest the chosen colour goes; the complementary is always shown; a tap on a harmony chooses it; the harmonies change only when a palette colour is chosen; the chosen harmony is ringed inside its box and shows its amount like a palette colour. The rectangles touch, the column is as tall as the paper, and the palette button is taller, with a margin around it. Choosing another colour keeps the amount. The palette button opens the palettes (Basic and a guide picture's own palette on top, then four columns of 10, each palette a bar of stripes: monochromes, a line, rainbows, a line, then the rest from simple to busy); white and black are added when a palette has none; the pipette picks a colour from the painting: touch, slide onto the colour (a big swatch shows it), lift to pick. With the sticker tool the bottom shows the stickers: drag one onto the paper, drag it off to remove it.
- **Right side:** brush (the brush shape, shown as the brush and as a real stroke of it), size (6 sizes, the same for every brush), canvas (a new picture on watercolour paper, smooth paper or cotton), guide picture (choose, show or hide, remove), outline pictures (a page with a half-coloured star: the categories as folders without names, each showing four of its pictures like thrown sheets; a category shows its pictures; one starts a new picture with it; My pictures: the + imports his own pictures from the PC, made pure black and white and kept on the PC), the modes button (only with an outline picture, a tap goes round the modes: the lock, a stroke paints only the area it starts in; the bucket, a tap colours the area with the drawing tool chosen as a right hand does: one curved zigzag covering it, its legs steeply up to the right (a drag gives them its own way), fastest in the middle of each leg, one undo step), undo (all the way back), new picture, gallery (every kept picture, with delete), delete (press twice within a few seconds; a touch anywhere else takes the first press back).
- **Esc** closes the gallery and other views.

## Tools and brushes

**Brush EDICTS (owner 1 Dec), unbreakable:** speed is pressure; the bucket is how much paint (solid to see-through, and fresh paint versus mixing on wet brushes); size buttons and the mouse wheel are size, and at a finger's usual speed every brush paints the circle's width, the middle of its widths across, down and diagonally (owner 3 Dec); one row of real Krita brushes per tool, except acrylic (dry, wet, impasto rows), basic (dry, wet) and airbrush and spray (speckles, solid) (owner 3 Dec). Full text: `experiments/README.md`.

His final brush set (owner 3 Dec, `experiments/krita/candidates/list.json`, 136 brushes) in 10 tools on the left, one column, plus stickers, in the order of `lib/layout.json` (acrylic: dry, wet and impasto rows, watercolour, crayon and chalk, pencil and charcoal, marker, ink, airbrush and spray, textures, basic: dry and wet rows, effects). He rearranges them (owner 3 Dec): drag a tool to another tool's place, with Move and delete brushes on in the settings, drag a brush in the brush popup to another brush's place or to a row's empty end, X deletes a brush (off: a brush is only chosen); kept on the PC. The export (in the settings, top right) shows the layout as text (`LAYOUT [...]`) to paste back; it then becomes `lib/layout.json`. The brush popup shows each brush as its own stroke, twice a button's width, a drop on wet brushes: his zigzag painted by the brush at size 4, slow at the top, speeding up to where his speed settings reach their lowest pressure at the bottom, sprays three times over, cut to what it painted (`lib/previews.json`, made by `tools/previews.py`). The finger's points are painted a frame's share at a time, so the screen keeps moving; a brush slower than the hand finishes after the finger lifts. They paint on the shared Krita core (`experiments/src/brush-core.js`). The settings button opens his speed settings (drop starts at, lowest reached at, lowest pressure, gentle start), kept on the PC. Plain paper: no paper textures (owner 3 Dec).

## Where things are

| Path | What it is |
|---|---|
| `el-greco.html` | **The game.** Built by `build.py` (`python3 build.py`); never edit it by hand; kept in git for the library page, so it must stay under GitHub's 100 MB limit (brush tips and pictures are stored lossless as WebP for that). |
| `src/index.html` | The game's code, one file with `SECTION:` markers (`grep -n "SECTION:"`); its model in plain words is in the MODEL section. |
| `build.py` | Inlines the icons, the palettes, the outline pictures and his brush set (presets, tips, textures, the Krita core, Mixbox's table) into the one game file; also builds the experiments pages. |
| `lib/mixbox/` | Mixbox pigment mixing (lookup picture `mixbox_lut.png`, `LICENSE`: CC BY-NC 4.0, Secret Weapons). |
| `lib/phosphor/` | Phosphor icons used on the buttons (`LICENSE`: MIT). |
| `lib/palettes/palettes.txt` | The palettes shown in the four columns (the owner's own), with the divider marks. |
| `lib/owner-palettes/` | The owner's palette files (22 Nov), the source of the four columns. |
| `lib/pages/<folder>/<name>.png` | The outline pictures (black lines on white, 1-bit PNG), built into the game file. |
| `lib/page-order.txt` | The pages from easy to hard (many small areas and busy lines are hard), made by `tools/page_order.py`; each folder shows them in this order. |
| `lib/layout.json` | His tools' order and each tool's brush rows (by brush name), the layout a new PC starts with; his export replaces it. |
| `tools/fit_sizes.py` | Fits every brush's size factors (in `list.json`, one per size) so its stroke, across, down and diagonally, is as wide as the size circle; `--widest` with brush names: never wider in any direction (about 15 minutes; build before and after, then `tools/previews.py`). |
| `tools/previews.py`, `lib/previews.json` | The brush popup's pictures, painted by the game's own stroke (a few minutes; build before and after). |
| `lib/my-previews.json` | His own brush pictures (settings, Make brush pictures, Export my pictures), put in the game over the painted ones by `build.py`. |

**Brush pictures, rule (owner 5 Dec):** his own pictures come first; every brush picture is painted in one colour, his Payne's grey palette's 42586D (one shade darker than the Payne's grey swatch #536878), on plain paper. Textures fill their whole picture with a diagonal zigzag, each stroke's edge seen over the next, at the size their pattern reads; effects that are not a line show a patch of rows with its edges in the picture; every other brush shows his zigzag. Pictures are never zoomed in past what was painted. A picture is checked at the button's size: a person must see its details there.

| `tools/page_order.py` | Sorts the pages from easy to hard (needs opencv-python). |
| `design.md` | The design sheet approved at the start (20 Nov). |
| `WARNINGS.md` | Traps found while working on this game. **Read first.** |
| `owner-shots/` | The owner's pictures, named by date. |
| `tools/harness.py` | Builds the game and runs its play-through tests. |
| `tools/checks.txt` | Every check of the game, run by the push check before a push that changes this game or something shared. |
| `tools/flows.py` | Play-through tests (`SECTION:` markers): the real page, real clicks, keys, drags and touches, at a finger's speed. The whole-game run (`whole_game`, section WHOLE GAME) plus separate short tests of each tool. |
| `tools/backdoors.txt` | What a shortcut through the game's insides looks like; a test containing one is refused. |
| `experiments/` | New brushes copied from Krita's presets, built here before they go into the game: the presets' settings, tips and textures, Krita's reference pictures, Spectral.js, tools, the shared brush core and its page `experiments/brushes.html`; its own `README.md`. |
| `experiments/wet_brushes_page.py` | Builds the wet-brushes test page (only the wet brushes, nothing painted on tapping a brush, left half of the paper blue): `python3 experiments/wet_brushes_page.py /tmp/wet-brushes.html`. |

Shared with other games, at the repo root: `.githooks/` (the commit and push checks), `docs/design-rules.md` (rules for every game).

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
- **Separate short tests** (every other flow): how one drawing tool or brush looks or behaves (mixing, drying, lifting, splashes, widths, frame times, brush pictures). Each starts on its own fresh paper, often a small test paper, and needs many repeats or a precise start, so they stay out of the long run. They run at the same time as the whole-game run, and the push check runs all of them (`tools/checks.txt`).
- A new owner rule about what he sees in the game's screens goes into the whole-game run at its place; a rule about a tool's look or physics is a separate short test.
- Tests only read the page (where things are drawn, what the paper shows, what is kept); time passes through the page's clock or real waiting, never by a call into the game (`tools/backdoors.txt`).

Each flow runs on a test paper (`el-greco.html?paper=400x250@600,375`): that part of the full 1600x1000 paper, with the same canvas grain there, so a flow paints only the paper it needs. The flows that measure speed or the undo room keep the full paper.

How to work on the look: try numbers with direct measurements (strokes painted straight through the game's stroke code, as `tools/previews.py` does, no finger-speed drags); run the real-speed flow only once at the end. After the first version of anything visual, take one full-size screenshot and look at it before tuning anything.

Every check passes. The push check (`.githooks/pre-push`) runs every flow before a push that changes the game.

## Now

His final Krita brush set in tools and brush rows he arranges, on plain paper; every brush paints the size circle's width, in six sizes. Wet brushes are Krita's colour smudge at his colour rate per brush; markers paint as Krita's. Pressure is the finger's speed, in his six equal stairs (his settings are the defaults; Return to default in the settings brings them back); a finger past "Lowest reached at" lifts the brush until it is lifted. Buttons left of the paper in his groups, as tall as the paper, the colours (palette and related) in one column on its right. Outline pictures with lock and fill, palettes, gallery with download and delete, zoom (Ctrl + wheel). Brush pictures are painted by the game, or made by him (settings, Make brush pictures).

## Open

- The settings button is hidden; its tests (speed settings, arrange, speed lift, stairs, reset) run only by name until it shows again.
- Big brushes are slow because each dab is big work; Krita's answer is Instant Preview (a low-resolution stroke while the finger moves, sharp after): waiting for his yes.

## Task list

- (none)
