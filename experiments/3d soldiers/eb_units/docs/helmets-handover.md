# Helmets: handover

**He counts from 1**: his number is ours plus one; the page shows his. Talk to him in his numbers only.
**Not made** (his word): the standard bearers (28 47 84) and Herunautoz (48), listed under `not made` in `data/lines_by_hand.json`.

105 helmets of the mod (Europa Barbarorum) made new as clean low-poly models on his own head. The builder is `tools/helmets/`. All 101 wanted ones are built after his last message and sent to him; **none is accepted yet**. Nothing of it is in the unit maker yet: that still shows the old helmets on the old head.

## The new way, on trial (6 helmets: 5 32 39 53 54 97)
He was asked: start over or repair? Answer given: cups and cheek guards of all are made again from the original's OWN rings, picked by eye; colours, page and the split into parts stay. He asked for a test of the smurf hat and 5 complex ones first. **Wait for his word on `output/helmets_rings_test.html`; then make all 100 this way** (104 is dropped, "remove, dont make again").
- `rings_by_hand.py`: per helmet the original's rings, brim, lower rows, cheek guards, mask, crests as points in mm on the original. To add one: list and picture the original's points, group them into rings of 7 (front to back, half the helmet), write them down.
- `extrude.py [numbers from 1]`: one stretch for the whole helmet and one amount for how square it is, found so that his head just fits; no point is pushed alone. Writes the same files as `build.py`, so `page.py` and `view.py` work. `all.sh` overwrites them with the old way: run `extrude.py` after it.
- `test_extrude.py`: his faults as checks. A new kind of fault gets a check first.

## His notes on the last build of all (by his numbers), to work in when all are made
General: cheek guards joined to the rim, starting close to the ear, straight where the original is, exaggerated less | too long front to back: shrink the metal, never the plumes, even room all round | hats and brims pronounced | small parts and the metal under crests higher, but not too thick (47, 80) | antennas wider, the feather comes out of them | hair never through metal | plume ends closed | no small corners or triangles at the face opening | smurf hats end flat, with their crests | the tops of the ears reach above the rim.
1 marked as a triangle from above, it is not | 5 46 eye slits longer and narrower, mask nearer the face | 5 mask's lower edge follows the golden paint | 8 105 too wide and long, fit the head | 9 too wide from the front | 10 ear loop bent smoothly | 14 18 too long | 16 back cuts into the neck | 21 folds at the ends of the cheek guards | 32 like a pumpkin; nose guard straight | 33 two triangles at the face opening are wrong; the beige ribbon needs its own clean faces (he will colour it) | 35 triangle behind one ear | 36 bends at the top of the cheekbones | 38 ear loop far too high, plume sticks out of the metal in front | 47 metal crest too wide; hair wide above, narrow below; round corners at the eyes; nose guard | 53 crest wrong from the side, front too far out, cloth rests on his shoulders | 54 bulges; two short combs, pronounced | 55 75 crest wrong | 56 hair goes into metal | 68 green area behind is no triangle; bumps over the eyes: the edge starts further out in front | 73 brim not found, behind above all | 96 triangle and straight line below are wrong; round eye holes; black ringmail comes out from UNDER the helmet | 98 no toothy edge | 101 102 the red eyes are decorative eye holes, the straight line a decorative nose (https://i.ebayimg.com/images/g/5Y8AAOSwiRpnxKMi/s-l1600.webp), triangles above them wrong | 103 no black ring on top, feathers at the sides.

## His message before that, as he wrote it
He wrote it on the build before this one, with 14 pictures (`references/todo/helmets_his_3_*.png`). He stopped at 41.
~~~
you dont mark helmets correctly.  you dont match originals dimentions (length to heights to width). you amake straight lines be not straight.  you dont pronouce hats.  you dont close masks and make uneven surfaces.  you nees to look at thign smroe carefully, also mark fronts, and cheeks of the helmet, in general what you did in muber 5 mask is shit, look how it dents inwards instead of outwards.  also from 5, shit cheeks, you need to kakr green lines there too and follow them.  shit geometry on crest. number 4, how can you look at it from above and thin its the same shape? generally I think you accept that helmets will be more flat in the front than they should. 2:  for the fuckign upteenth time, you fail to find the metal in the crest base, cant you fucking write code against a fucking test fucking whore moron, agaisnt that helmet? and hat not pronounced. nu,ber 1, crest not pronounces, hat either. 17 too wide back. 18  thsi was supposed to be a fucking flat line, how the fuck is it possible to make these rrors dont you ahve fucking tets? why did you amke teh green lines? I dont care whore, there are rhetorical questiosn to maybe wake you up moron whore. 20 too wide back. anse generally your cheek guards are too close to teh face, clsoer than the fucking originals. 28, cheek guards not faithfull, how hard is it to just fuckong take the original ones if you cant fucking amke it, and adjust them to my faces mouth and face shape? 30  fucking sigzags. 33, do you see how far the original protrudes from the face? more than yours (from the side, front).  on the crest moron you decides to be economical with polys? and for the fucking helmet you did vertex bonanza unecesserily? fucking brick crest and spending like a vertex whore on the helemts. make fucking limits of helmet cup geomtetry. I see no reasn the righs should ahve more than 12 vertices.  39 moron whore, what is that? youa re NOT comapring sideviews. make fuckign tests that sideviews must match on the aprts that deal with no head shape, barring some elongation etch, i dont know i dont care, I expect to see THE SAME SHAPES JUST STRETCHED A BIT. 41  wtf is this failure, look at ears noting to go with teh original side vew, YOU NEED TESTS WHORE; ANS BETTER METHID PRIMARILY. I stop here, thre is no point to go on. fucking whore
~~~

## Open in the old way of building (only if he refuses the new one)
1. What stands in red on the page (`faults.py`): 5 6 19 24 26 27 39 54 61 67 89 95 101 102.
2. What `compare.py` lists: 40 of 1481 checks fail, on 29 of 101. Never loosen its limits.
3. The comb of 1 looks split at its tail, seen from behind.

## How he judges them: MODELS, old and new, never pictures
- Every time helmets change, send him the page made by `tools/helmets/page.py`: each helmet as two models side by side that turn together, the painted original left, ours on his head right, with "Show real faces". It is `output/helmets_old_new.html`.
- Never send him pictures or sheets of pictures of helmets to judge. `view.py` pictures are only for your own check before sending.
- The page's lines must be the real faces. He was angry when lines were going to be hidden to look cleaner.
- Known faults stand in red on the page (`faults.py`). Keep that list honest: he found many errors where the last chat had said "looks right".

## What he wants (his words, put together)
- **Method**: simple shapes changed step by step. No wavy edges, no triangles where squares do, crests like a long strip that is bent. Where a top detail will not come out well, decimate the original's own piece.
- **Pronounced details (cartoon look, agreed)**: peaks, brims and neck guards stick out more than in the original, crests are thicker, knobs bigger, curled tips curl more. Never drop this.
- **Same feeling as the original from every side**, top and front above all.
- Follow the original's shape. The surface may leave his head only where the helmet wants it: neck guard, front brim, the top.
- **Backs**: must reach far enough down; his head is longer than the mod's.
- Height, width and length in the same proportion to the head as the original; ears placed by human anatomy and left free where the original shows them; the back always covers the back of the head and the top of the neck; crest holders are metal.
- **The same shape as the original, only stretched a bit**: same length : height : width. Side views must match wherever his head does not decide the shape. A straight edge stays straight.
- **Rings of the cup have at most 12 points.** Crests may have more, never brick-like.
- **Masks** closed, bulging outwards, even.
- **Brims even in width** all the way round. "Horrendously uneven" ones were refused (`references/todo/helmets_his_brim_uneven_from_above.png`).
- **Cheek guards**: faithful outline, joined to the rim; as far from the face as the original's, never closer; the original's own ones fitted to his face and mouth. Bent only at the corner of his boxy face.
- **Nose guards** fit his nose, which is longer than the mod's.
- **Crests**: exact shape, clean strips with enough points to look round, never a brick; a painted sheet's cut-out triangles are "a lot of unneeded spam".
- **Normals** right everywhere: no dark bands.
- **Rules, not patches**: nothing written for one helmet. A fault is fixed by changing the rule that made it, for all.
- Crests, plumes, feathers and horns in the faction's second colour; metal parts (combs, knobs, holders) in the helmet's colour. Smooth shading.
- Explain in plain words, no code names, and explain a new method before building it.
- His pictures: `references/todo/helmets_his_*.png` (all rounds; `his_3` is the last), `helmets_first_*`, `helmets_test_*` (older helmets, refused).

## Run it
```
pip install --break-system-packages numpy scipy opencv-python-headless pillow shapely mapbox_earcut scikit-learn     # gcc is needed too
cd "experiments/3d soldiers/eb_units/tools/helmets"
sh all.sh                       # all 101, 1 minute; says what failed
python3 build.py 20 39          # some (counted from 0)
python3 compare.py [numbers from 1] [-v]   # the marked edges of both models compared in cm; lists what differs too much. Never loosen its limits
python3 view.py out.png 21 40   # pictures from 7 sides for yourself (numbers from 1)
python3 page.py [numbers from 1] [--out f.html]   # the page for him; a field per helmet for his faults, "Copy my notes" gives them as text
```
- Everything is in the repo; his PC is not needed. The first run unpacks models and paints into a work folder (`HELMET_WORK`, default `~/helmet_work`, never in the repo); changed files of `data/` are taken over by themselves. Results are `c<number>.npz` there: P points, F triangles, role 0 bowl, 1 cheek guard, 2 nose guard, 3 second colour, 4 helmet-coloured extras; pc = piece; size = how much the original is enlarged; m0 to m3 = the marks.
- After any change build all, run `compare.py` on all, and look at all with `view.py`: every rule touches many.

## How it works
1. `which_model.py` -> `data/names.json`: which mod model and paint each helmet comes from.
2. `data/marks.json`: eyes, nose, mouth, chin (heights) and ear (forwards, height) of every original, read off its paint by eye. `Place` in `rings.py` sets the mod's head on his by them. No `ear`: hidden on the original.
3. `data/rims.json`: the lower edge of every original, traced by hand from the side. `data/metal.json`: the metal line in the crest's base (2 5 32 38 45 46 47 80 83 84 101), also by hand. `data/lines_by_hand.json`: other facts read off the originals, never fixes. `data/lines.json` (guessed by `edge.py`, `learn.py`, `score_edges.py`) now only helps `recognise.py`.
4. `recognise.py`: which piece is bowl, neck guard, cheek guard, nose guard, crest, comb, or hair and face.
5. `rings.py`: `Place` enlarges the original by ONE factor in all directions, eyes on eyes, until his head fits (1.05 to 1.17), and leans only the edge: up from the eyes, down at the back. `Helmet` reads the enlarged shape and lays rings of 12 points on it. Peaks, brims and neck guards are lips that begin at the hollow above them. `swell` and `room` push single spots out where his head would show; `curl` bends tips. Agreed amounts: `BRIM`, `CURLY`, `LONGER` here, `BIGGER`, `THICK`, `COMB` in `standing.py`.
6. `guards.py`: cheek guards are the original's own sheets with the original's outline, folded at the corner of his boxy face and joined to the cup. Masks: rows measured on the original's mask, bulging outwards, with eye holes.
7. `standing.py`: combs, crests, spikes, and the metal under a crest (`metal`); knobs and animal hides are the original's own faces.
8. `build.py` puts a helmet together and saves the marks of both models (edge, middle line, cheek guards, mask, crest metal); `page.py` shows them ("Show marks"); `compare.py` measures side, front, top, edge, straightness, peaks, cheek guards, masks, crests, metal and the 12-point limit. `crests.py`, `ladder.py`, `slices.py`, `common.py` are the small tools below.

## Traps
- Trace edges by hand from the original's picture; edges found by script were wrong on many.
- Do not build a shape around his head: it loses the original's proportions. Enlarge evenly, then push out single spots only.
- A peak is a thin sheet a little above or below the traced edge. Loosening the search for it (`rings.py`, "a peak is a thin sheet") tore 7 and 9: look at 1 7 9 51 58 67 after touching it.
- The edge's height on a peak comes from the peak, at the back from the traced line; mixing them broke the tail of 39.
- Combs, masks and necks that are part of the bowl's own mesh must be left out when the bowl is measured.
- Crest and crest metal must not be pulled onto the bowl (`touching`).
- Passing checks do not prove a helmet looks right: look at all of them with `view.py`.

## His head
`data/newbody.npz` is `BASE BODY.001` (174 points, 342 triangles) of the `units.blend` he sent on 29 December: narrower, less blocky, longer chin. When he sends another: `python3 tools/helmets/new_head.py units.blend` (needs bpy) reads the head; the eyes are set in `blender/eyes.json` (`bake_fabric.py` paints them); then check that the named points (`spot(...)` in `common.py` and `build.py`) still are the right corners, and build all.
The same body is in `blender/units.blend` and `unit_maker/unit_data.json`.
