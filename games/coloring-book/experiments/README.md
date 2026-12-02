# Brush experiments: Krita's brushes

New brushes for the coloring book are built here first, one at a time, copying Krita's own brush presets (Krita 4 bundle), then moved into the game.

## EDICTS (owner 1 Dec): unbreakable, above every other rule here

1. **Speed is pressure.** A finger has no pressure, so slow = pressing hard. Each brush reacts to it as its Krita file says (mostly wider; wet brushes lay more fresh paint).
2. **The bucket is how much paint is on the brush.** Full = solid, a third = see-through (Krita's opacity); on wet brushes it is also how much new colour goes on versus mixing with what is there (Krita's colour rate).
3. **The size buttons are the size.**
4. **No twin rows.** One row of brushes per tool; the fourth control is the choice of brush. (Replaces the strong and soft rows.)
5. **Every brush is a real Krita brush** (Krita's own or a Krita brush pack), with its own settings, tip and texture, on our copy of Krita's engine, named by its Krita name. Nothing invented.

## Brushes we make (owner, 26 Nov)

The Krita families below, each with its own presets, listed on the page in Krita's order. Blender and the rest are out.

| Family | Krita presets (`krita/presets/`) | Krita engine | Reference picture |
|---|---|---|---|
| Eraser | `a)_Eraser_*` (3) | pixel brush (`paintbrush`) | `references/krita/a-erasers.png` |
| Basic | `b)_*` (8) | pixel brush (7), quick brush (`roundmarker`, 1) | none in the manual: each preset's own picture (`krita/icons/`) |
| Ink | `d)_Ink-*` (6) | pixel brush (5), bristle brush (`hairybrush`, 1) | none in the manual: each preset's own picture |
| Pencils | `c)_Pencil-*` (6) | pixel brush | `references/krita/c-pencils.png` |
| Markers | `e)_Marker_*` (3) | pixel brush | `references/krita/e-markers.png` |
| Dry Painting | `f)_*` (7) | pixel brush | `references/krita/f-dry-painting.png` |
| Dry Painting Textured | `g)_*` (4) | pixel brush | `references/krita/g-dry-painting-textured.png` |
| Chalk, Pastel and Charcoal | `h)_*` (6) | pixel brush | `references/krita/h-chalk-pastel-charcoal.png` |
| Wet painting | `i)_*` (8) | color smudge (`colorsmudge`) | `references/krita/i-wet-painting.png` |
| Watercolors | `j)_*` (4) | color smudge (1), pixel brush (3) | `references/krita/j-watercolors.png` |
| Thick paint | `m)_RGBA_*` (6), Krita's RGBA bundle | pixel brush with colour tips that keep their light and shade | none in the manual: each preset's own picture |
| Stamps | `z)_Stamp_*` (13) | pixel brush (11), spray (2) | `references/krita/z-stamps.png` (shrunk; the page's picture is 900x2210) |


## Where we are (30 Nov)

- **On the page:** every family above on ported code, as tiles with Krita's picture of each preset ("All Krita brushes"); the game brush set he said yes to (30 Nov) in its own menu ("Game brushes", opens first): per tool a strong and a soft row of the same brushes, each tile naming its Krita brush, and the colour buttons as buckets (tap full; hold a third, two thirds, full) that set the strength, or the paint of a wet brush. Markers are dye: a stroke darkens where it comes back over itself (owner 30 Nov), at any strength.
- **Game brush set** (`GAME_BRUSHES` in `src/brushes.html`): acrylic flat wet, round wet, knife, flat dry, textured dry, thick / impasto; watercolour soft wash, hard wash, fringe, texture; oil pastel grainy, soft, detail; pencil hard, soft, side shade, charcoal; marker bullet, chisel, dry; simple round (Krita Basic-1); ink fine pen, pen, brush (Sumi-e); stickers leaves, grass, hearts, sparkles, bokeh. Soft row: half the opacity and flow, half the edge hardness on round tips, half the colour on wet brushes (by eye). No eraser.
- **Not like the pictures, cause unknown:** Pencil-3 Large 4B's grain is finer than in its picture, and Marker Dry lays solid paint where its picture is streaky; both follow Krita's code and numbers (Krita 4.0's presets and texture code are the same).
- **Next:** bring the game brushes into the game (each tool's popup, bucket level as strength or paint, size on the size buttons and mouse wheel), after his look at the page.

## The tools page's own parts (owner 1 Dec)

The page shows the layer on the paper's colour itself (an opaque canvas: a low-latency canvas showed see-through pixels black on his PC). Three parts are the game's, not Krita's, each named in the code:
1. **Wet brushes over clean paper** lay the paint they hold; what they smear lies over it and the fresh paint over both (Krita smears the empty layer in, so its wet brushes fade to nothing on a new layer).
2. **Watercolour washes glaze**: a wash over paint mixes with it as pigment (Mixbox), over bare paper it is Krita's over.
3. **Impasto** (Krita 5's lightness-map brushes on the colour smudge engine) paints a height map that lights and shades the colour, as Krita 5 does (KisColorSmudgeStrategyLightness).

## How we work

1. **Krita's settings, not guesses.** Each brush starts from its preset's own numbers (`krita/presets/<name>.txt`), its own tip (`krita/tips/`) and texture (`krita/patterns/`), and Krita's engine code for how those numbers are used (`tools/get_krita.sh`). Nothing is invented; anything Krita does not say is tuned by eye.
2. **One shared core.** Krita's pixel brush is one engine: dabs of a tip stamped along the stroke (spacing, size, opacity, flow, rotation, scatter, each with its pressure/speed curve), multiplied by a paper texture. The color smudge engine adds picking up the canvas colour under each dab. Built once; a brush is a preset (numbers + tip + texture).
3. **Krita's code, not tuning.** Every part of a brush is ported from Krita's engine code. The page has only the everyday settings (owner 26 Nov): size, softness, opacity, flow and strength. No pen: the strength setting is the pen pressure of the whole stroke; tilt and the other pen sensors are left out. Each preset opens at the strength its picture shows (`krita/picture-strength.txt`, by eye); "Like the picture" goes back to it.
4. **Judged by eye, beside Krita's picture**, at the same scale. No similarity scores.
5. **One brush at a time, two rounds at most.** Still wrong after two: keep it as it is or drop it.
6. **Mixing** (wet painting, watercolour): Spectral.js (`vendor/spectral/`, MIT, pigment-like mixing; blue + yellow make green), or Mixbox (`../lib/mixbox/`, CC BY-NC).

## Where things are

| Path | What it is |
|---|---|
| `candidates.html` | **The tools page** (owner 1 Dec), built by `build.py` with the brushes page, not kept in git (too big; rebuild it): per tool every brush of every pack read, each tile naming its pack, painting as the game will (speed is pressure, buckets, five sizes, Ctrl+Z takes strokes back one by one; changing brush keeps colour, bucket and size), for him to pick the game's brushes. A brush's tips are read when it is chosen. |
| `krita/candidates/` | Every pack read: per pack a folder with `pack.txt` (its name), `presets/`, `tips/`, `patterns/`, `icons/` (read by `tools/kpp.py`), and `list.json` (per tool: folder, pack, name, the five size factors, its near-duplicates), made by `tools/import_packs.py sort`, then `fit_brushes.py` and `pick_brushes.py`; `moved.txt`: brushes moved by hand to a tool. |
| `tools/import_packs.py` | Reads every preset of a pack into `krita/candidates/` (`read <folder> <pack> <presets folder> <tips folders>...`) and sorts all of them into the tools (`sort`): a pack of one kind by its pack, a pack's own prefixes (Rakurri's), then the words in the name, a picture tip with its own colours as a stamp; erasers, colour adjusters, guides, repeats, missing tips and engines the core does not run are left out, and `krita/candidates/left-out.txt` lists brushes left out by hand with why. |
| `tools/brush_sheet.py` | Paints every brush of one tool the same way (strokes and taps at each size, fast, a third of a bucket, yellow over blue) and saves what it painted. |
| `tools/fit_brushes.py` | Fits each brush's size factors from a sheet so its strokes and taps fill the circle; run with `brush_sheet.py` until nothing moves. |
| `tools/pick_brushes.py` | From a sheet: takes out brushes that paint nothing and lists each brush's near-duplicates (marked when he taps it). |
| `tools/lookalikes.py` | Paints every brush of a tool with his two strokes (a blue zigzag and a yellow diagonal, slow to 15000 px a second) and lists each brush's look-alikes from the pictures (owner 2 Dec); brushes that mix colours and those that do not are never alike. |
| `krita/packs.md` | The brush packs collected and where each came from. |
| `brushes.html` | **The brushes page.** Built by `build.py`; never edit it by hand. Two menus: the game brushes (per tool a strong and a soft row, each naming its Krita brush; colour buttons are buckets) and all Krita brushes (each family's presets as tiles with Krita's picture); Krita's picture of the chosen preset; a paper as big as the window allows; the picture's colours and colours to mix; the everyday settings and a Paint slider for wet brushes, with "Like the picture"; picture, white or grey paper (an empty layer over the paper's colour; grey paint for the erasers). |
| `build.py` | Inlines the core, each family's presets, its Krita picture (where each preset's strip is in it) and the tips and textures the presets name into `brushes.html`. The game's `build.py` runs it. |
| `src/brush-core.js` | The shared core, ported from Krita's code: the freehand tool (no smoothing: straight from finger point to finger point; basic smoothing bent lines off the finger's path on a touchscreen), dab spacing and airbrush timing, fan corners, the pixel brush (Krita's mask generators and image pyramid, sub-pixel dabs and the dab cache's precision, sensors and curves, rotation, ratio, scatter, mirror, softness, textures, build-up and wash with average opacity, erase, masking brush), colour tips used as lightness maps, the sharpness and hue / saturation / value options, the quick brush (round marker), the bristle brush (hairy), the game's dye passes for markers, the colour smudge engine (legacy mask strategy, its colours mixed as pigment through Mixbox instead of Krita's RGB, and, in place of Krita's fresh paint at every dab, a load of paint on the brush that is used up and takes up the paint it passes over: the game's two-way paint transfer) and the spray engine (its distributions). |
| `src/brushes.html` | The brushes page's source. |
| `krita/presets/` | Every preset of the families above, read from Krita's bundle: one setting per line (`name = value`; pressure curves on one line as `x,y;` points). |
| `krita/tips/` | The brush tips the presets name (Krita `.gbr`, `.gih` animated tips, `.png`, `.svg`). |
| `krita/icons/` | Each preset's own picture (the image of its `.kpp` file: Krita's picture of its stroke), 96 pixels, for the page's tiles and for families with no picture in the manual. |
| `krita/picture-strength.txt` | The strength (pen pressure) each preset opens at: what its picture shows, chosen by eye. |
| `krita/picture-palettes.txt` | Each preset's colours in its strip of Krita's picture, the paper first; made by `tools/picture_palettes.py`. |
| `krita/patterns/` | The paper textures the presets name (taken out of the presets, where Krita keeps them). |
| `references/krita/` | The pictures of each family from the Krita manual page (docs.krita.org, Krita 4 Preset Bundle Overview; GNU FDL 1.3+). |
| `vendor/spectral/` | Spectral.js and its shader (`LICENSE`: MIT). |
| `tools/picture_palettes.py` | Makes `krita/picture-palettes.txt` from Krita's pictures (needs Pillow). |
| `tools/beside_pictures.py` | Paints every preset of a family in its picture's colours under its strip of Krita's picture, into one image to judge by eye (`python3 tools/beside_pictures.py "Wet painting" out.png [strength]`). |
| `tools/kpp.py` | Reads Krita presets (`.kpp`) into `krita/presets/`, `krita/tips/`, `krita/patterns/`, `krita/icons/` (`--bundle` takes several bundle folders, searched in order). |
| `tools/get_krita.sh` | Fetches Krita's source (GPL) for the brush engines and the preset bundle, at the commit these presets come from, into the temp folder. |

Tests: the `kb_` flows in `../tools/flows.py` (section KRITA BRUSHES): presets' numbers, eraser strokes, settings, the game brushes (strong and soft rows, their Krita brushes, buckets) and the page's room, every Krita preset as a tile, markers darkening where they go back over themselves, wet mixing, wet brushes carrying what they pick up, long strokes (time and memory), lines only where the finger went (moves as his touchscreen sends them), the painting time of a frame.

To read the presets again: `sh tools/get_krita.sh`, unzip `krita/data/bundles/Krita_4_Default_Resources.bundle` and `RGBA_brushes.bundle` from it into two folders, then `python3 tools/kpp.py <folder>/paintoppresets/<presets>.kpp --out krita/presets --bundle <folder> <Krita 4 folder>`.

Krita is GPL: code ported from it keeps that licence.
