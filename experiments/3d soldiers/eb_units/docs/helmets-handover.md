# Helmets: handover

**He counts from 1**: his number is ours plus one; the page shows his. Talk to him in his numbers only.
**Not made** (his word): the standard bearers (28 47 84) and Herunautoz (48), listed under `not made` in `data/lines_by_hand.json`.

105 helmets of the mod (Europa Barbarorum) made new as clean low-poly models on his own head. The builder is `tools/helmets/`. All 105 are built; **none is accepted yet**. The page of the last build is with him; wait for his faults. Nothing of it is in the unit maker yet: that still shows the old helmets on the old head.

## How he judges them: MODELS, old and new, never pictures
- Every time helmets change, send him the page made by `tools/helmets/page.py`: each helmet as two models side by side that turn together, the painted original left, ours on his head right, with "Show real faces". It is `output/helmets_old_new.html`.
- Never send him pictures or sheets of pictures of helmets to judge. `view.py` pictures are only for your own check before sending.
- The page's lines must be the real faces. He was angry when lines were going to be hidden to look cleaner.
- Known faults stand in red on the page (`faults.py`). Keep that list honest: he found many errors where the last chat had said "looks right".

## What he wants (his words, put together)
- **Method**: "start with a ring, grow it upwards, subdivide when details like nose and cheeks are needed": a half sphere of columns and rows, all squares, rows where the original bends; brim, neck guard, cheek guards and nose guard are pulled out of its rim and share its points. No loose sheets, no layers, no gaps, a surface without thickness.
- Follow the original's shape. The surface may leave his head only where the helmet wants it: neck guard, front brim, the top.
- **Backs**: must reach far enough down; his head is longer than the mod's.
- **Cartoon look**: brims and neck guards stick out more than in the original, crests are thicker, a curled "smurf hat" tip curls more. The last amounts are `BRIM`, `GUARD`, `CREST`, `CURLY`, `LONGER` at the top of `build.py`; he called the result on the five test helmets "amazing".
- **Brims even in width** all the way round. "Horrendously uneven" ones were refused (`references/todo/helmets_his_brim_uneven_from_above.png`).
- **Cheek guards**: faithful outline, bent round the face and close to it, joined to the rim, never hiding nose or mouth.
- **Nose guards** fit his nose, which is longer than the mod's.
- **Crests**: made of few clean squares too, not the original's triangles ("a lot of unneeded spam").
- **Normals** right everywhere: no dark bands.
- **Rules, not patches**: nothing written for one helmet. A fault is fixed by changing the rule that made it, for all.
- Triangle count does not matter now: he will pass them through a decimate modifier when he is happy with all.
- Crests, plumes, feathers and horns in the faction's second colour; metal parts (combs, knobs, holders) in the helmet's colour. Smooth shading.
- Explain in plain words, no code names, and explain a new method before building it.
- His pictures: `references/todo/helmets_his_*.png` (this round), `helmets_now_*`, `helmets_first_*`, `helmets_test_*` (older helmets, refused).

## Run it
```
pip install --break-system-packages numpy scipy opencv-python-headless pillow shapely mapbox_earcut scikit-learn     # gcc is needed too
cd "experiments/3d soldiers/eb_units/tools/helmets"
sh all.sh                       # all 105, 2 minutes; says what failed
python3 build.py 20 39          # some
python3 check.py [numbers] [-v] # tests against the original
python3 view.py 20 39           # pictures for yourself: v0.png in the work folder
python3 page.py [numbers] [--out f.html]   # the page for him
```
- Everything is in the repo; his PC is not needed. The first run unpacks models and paints into a work folder (`HELMET_WORK`, default `~/helmet_work`, never in the repo). Results are `c<number>.npz` there: P points, F triangles, role 0 bowl/guards, 1 cheek guard, 2 nose guard, 3 second colour, 4 helmet-coloured extras; pc = piece; diag = the lines that split a square in two (`faces.py` joins them again).
- After changing `recognise.py`, `slices.py`, `ladder.py` or `build.py`, build ALL 105 and look at all: every rule touches many. Compare with the build before.
- Copy the folder's `c*.npz` before a risky change, so you can go back.

## How it works
1. `which_model.py` -> `data/names.json`: which mod model and paint each helmet comes from, read from the mod's own tables. By hand only: 3 Akontistai and 48 Herunautoz use another paint of theirs, because their first shows hair.
2. `edge.py`, `learn.py`, `score_edges.py` -> `data/lines.json`: the head is rolled out flat, a small model (`data/edge_model.pkl`) says for each spot helmet or not, `path` draws the lower edge. It learnt from the edges traced by hand in `../accessories/helmet_edges.py`; `SKIP` (traces that were wrong) and `HAIR` (heads with hair below) are the answer key's corrections, only used for learning. Middle error 4 rows (1 row = 2.7 mm). The builder only reads `lines.json`.
3. `recognise.py`: which piece is bowl, neck guard, cheek guard, nose guard, crest, ridge, or hair and face. By position, size, how much of the way round it covers, paint colour. `pieces_of(n)['note']` says what it decided: read it first when something is missing or wrong.
   `data/lines_by_hand.json` goes before it where the model was wrong, read off the original by eye: `edge` (direction, row), `skirt` (mail, scales, leather that hangs below the edge), `mask` (a metal face), `skin` (animal hides), `skin over a helmet`. These are facts of the originals, not fixes.
4. `slices.py`: puts the original on his head, eyes on eyes and chin on chin (`base`), lowers the back (`BACKDOWN`), and cuts outlines from the top to the edge (`slice_`).
5. `build.py`: `Slices` looks at 61 directions: where the wall ends (`root`), what sticks out beyond it (`lip`, `runs`: brims and guards), where the edge drops (`jump`: a wall hangs down behind the ear or beside the face). `columns` sets the columns where the edges need them. `sphere` builds: every front edge goes just above his eyes (`FRZ`), every back at least `BACKLOW` lower; a brim with open ends runs out against the wall; a guard steeper than 1.6 down per 1 out is a hanging wall that bends out in a crease; then cheeks (never over the eyes, `EYESIDE`), nose, `mask`, `muzzle`; `clear` and `clear_top` push points out where his head comes through.
6. `crests.py`: what lies on the bowl (combs, low crests, holders, brow bars) is a blade on OUR bowl with the original's height; knobs are turned; plumes and boards are ladders (`ladder.py`); what touched something in the original is put against it again.
- `common.py`: his head, its named points, his eyes.

## His head
`data/newbody.npz` is `BASE BODY.001` (174 points, 342 triangles) of the `units.blend` he sent on 29 December: narrower, less blocky, longer chin. When he sends another: `python3 tools/helmets/new_head.py units.blend` (needs bpy) reads the head and finds his painted eyes on it; then check that the named points (`spot(...)` in `common.py` and `build.py`) still are the right corners, and build all.
Its points are not those of `blender/units.blend` and `unit_maker/unit_data.json`: these still hold the first body.

## Faults left
`tools/helmets/faults.py` holds what is still seen, by helmet; the page shows it in red. No line is not his approval.
His words on this round (pictures `references/todo/helmets_his_2_*.png`): backs still too high for his long head; no bump behind where a curled top begins; no waves in the bowl; cloth below a helmet in the second colour; the front edge a smooth curve; combs clean; edges straight; knobs and spikes bigger. All are rules in `build.py` and `crests.py` (`BACKDOWN`, `NAPE`, `BACKLOW`, `rounded`, `even_edge`, `BIGGER`; `cloth` in the data file). Do not list him general faults: fix them.
His words on the round before: helmets started in the middle of the forehead instead of just above the eyes ("small caps"), and backs did not reach down enough. Both are rules now and `check.py` tests them on all.

## The five he had seen and liked
2 Aichmetai Leukanoi, 20 Cohortes Reformata, 31 Epilektoi Hoplitai, 39 Greek General, 96 Thraikioi Rhomphaiaphoroi were built with parts picked by hand. The rules changed them a little, for the worse in places. The liked versions are kept in `tools/helmets/data/approved_five.npz` ("HELMET <name>|P" points, "|F" triangles, "CREST ..."): compare, and get the rules to give at least that.
They were built before the eye rule, so their edges are higher than today's.

## When he accepts them: into the unit maker (not begun)
1. The new head first: `body` in `unit_maker/unit_data.json` and his Blender file. It has other points and triangles than the one there, so points, triangles, weights, UVs, normals and the baked picture all come new from his Blender file. Check torcs and shoulder pieces against the longer chin.
2. The old helmets are the objects with `kind: helmet`; `names.json` has the same order (0..104 = the 105 helmet objects in `objects`, in order), so each new one replaces one, keeping name, units, cultures, bone 6. `second` lists the triangles of role 3. See the header of `unit_maker/export_data.py` for the format.
3. The old pipeline made helmets 10% bigger (README, weapons and armour, 4): do not do that to these, they fit the head as they are.
4. `python3 unit_maker/build.py`, then send him `unit_maker.html`.
5. Then delete `tools/accessories/4_helmets.py`'s part in the pipeline and what only it uses, and this file's old parts. `helmet_edges.py` stays as long as `learn.py` needs it.

## Tried and refused: do not go back to these
- One smooth stretch of the original until no skin shows: a third too wide.
- The original's own triangles, cut off and bent onto his head, with guards joined, tears zipped, slits filled: gaps, layers, wrong normals, always new broken spots (the old `4_helmets.py`, and this round's first two tries: raised backs, rounded cones, huge cheeks).
- A solid from small cubes, then made coarser: refused before building.
- Even triangles over the original; an even outline: loose cheeks, short nose guard, messy triangles.
- An 8-sided base shape moulded ring by ring: fat and angular behind.
- Widening a neck guard by making it longer: it hangs steeply. It has to stick OUT; slope at most 0.75 down per 1 out.

## Traps
- His eyes are only painted, so they moved with the head's points: take them from `EYES` in `common.py`, never the nose's root. The view and the page show them; an edge can only be judged with them.
- The cut through the mod's coarse triangles ends too high behind the ear: the edge line says how low the wall goes.
- Heads in the mod are layers: undersides of brims, inner sheets, a second head under the helmet. An outline must end at the lip and never follow the underside back in (`slice_`).
- Forcing a crease wherever the outline changes piece broke good helmets: the mod's meshes also have seams in the middle of a wall. Only where `recognise` found a separate guard, peak or brim (`flares`).
- Dropping "hidden" triangles made holes in good helmets; it only runs when over 20% is hidden.
- Two builders started at once must not compile `r.so` at the same time (all.sh does it first).
- The tests miss a lot. "0 failed" on a helmet that looks bad has happened; a loosened test has to be told to him.
