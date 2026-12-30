# Helmets: handover

100 helmets of the mod (Europa Barbarorum) on his own head, as plain copies of the originals. **None is made yet**: the 100 on `output/helmets_old_new.html` are bent and redrawn, all of them fail the copy check, and he refused them.

He counts from 1: his number is the file's number plus one. Talk to him in his numbers only. Not made, by his word: 29 48 49 85 104.

## The job
Make all 100 in one run, by the process below, then make the page, look at every helmet beside its original, send him the page, and only then commit and push.

## The copy process
1. **Cut**: take the original's own triangles of the helmet off its head: metal, cheek guards, nose guard or mask, knobs, crests, plumes. Face, hair, beard and neck stay behind. The paint shows where the helmet ends where the mesh does not.
2. **Scale**: one single number for length, width and height, the same for every piece of the helmet, then move it onto his head. The number is as small as covers his head.
3. **Change only the parts he ordered** (next section), on those helmets only, keeping the outline of the part.

Nothing else: no bending, squaring, smoothing, straightening, thickening, redrawing, no fewer triangles, no piece of your own. If a helmet cannot be done this way, stop and tell him before building anything else.

Measured: with one scale every dome covers the top and back of his head, at about 1.16 times the original, at most 1.26. Not tried yet: cheek guards and masks at that scale; they may go into his face.

## The parts he wants changed
| Part | More than the original | Less |
|---|---|---|
| Neck guard further out | 12 (a bit), 13, 19, 20, 21 (and less pointed), 28 (a tiny bit), 34, 35, 36, 37, 43, 46 | 39 |
| Front rim further out | 5, 7, 20, 51, 67 | |
| Metal under the plume higher and wider | 38 (height, a bit), 42, 44 (a bit), 76 | |
| The two low crests on top higher, a bit wider on their outer sides | 54 | |

How much: he was shown 1.5 times the original for rims, neck guards and the metal, 1.2 for the neck guard of 28.
The metal under the plume stays as on the original on 47 and 80: thicker was refused.
His pictures for this, in `references/todo/`: `helmets_his_front_brim_more.png`, `helmets_his_brim_more.png`, `helmets_his_neck_guard_more.png`. The other `helmets_*` pictures there are about earlier, refused helmets.

## Asked before he ordered plain copies, not allowed by the check
Do not build these until he says they still count. He said them about the earlier helmets, and each needs more than a copy.
- All helmets with a front rim: further out, not only the five above. All with metal under a crest: more pronounced where it is small.
- All: back as far down the neck as on the original; nose guards down to his longer nose; plume ends closed; knobs and feathers with few triangles.
- Narrower: 52. Narrower and shorter: 105.
- Pointed soft hats (37, 39 and alike): the curl on top a bit further forward.
- 5, 46: eye slits longer and narrower. 46: mask straight, one slight curve over the nose.
- 32: nose guard straight and part of the helmet. 47: a nose guard, a rounder opening round the eyes.
- 33: edges along the beige ribbon, so that it can be coloured.
- 45: the two antennas wider, the feathers coming out of them.
- 53: the cloth rests on his shoulders. 56: the small ridge in front a bit stronger. 57: the tail grows out of the cap, no separate piece.
- 98: no teeth on the edge. 103: no black ring on top, feathers on the sides.
- 101, 102: the red eyes and the nose are decoration; width and length may be scaled apart until it fits.

## The checks
- **Copy check**, `.githooks/helmet_copy.py`: finds the best single scale and move, then every spot of the helmet must lie on the original. It runs when the page is made and when a changed page is pushed; one failing helmet stops both. By hand: `python3 .githooks/helmet_copy.py <page> [numbers]`.
- **What may differ**: `.githooks/helmet_orders.json`, his number and the part. Only his order adds to it; the commit then needs `Owner approved: <his words>`.
- **It does not see a missing piece.** Compare every helmet with its original by eye for lost knobs, crests, plumes, cheek guards.
- **Every commit** needs `Order: <what he asked>` and `Not ordered: nothing`.
- `tools/helmets/note_tests.py` is from the bent helmets; its results stand on the page beside each helmet. Never change a helmet away from its original to turn one of them green. Its limits (`data/limits.json`) are his: never loosen one, never ask him to.

## The page
`output/helmets_old_new.html`, made by `tools/helmets/page.py`: the painted original left, ours on his head right, turning together, with "Show real faces". He judges helmets only there, as models, never on pictures. Hair, plumes, feathers and horns are in the second colour, metal in the helmet's colour.

## Tools
```
pip install --break-system-packages numpy scipy opencv-python-headless pillow shapely mapbox_earcut scikit-learn     # gcc is needed too
cd "experiments/3d soldiers/eb_units/tools/helmets"
python3 cut.py 20 39               # builds some (his numbers)
python3 view.py out.png 20 39      # pictures from 7 sides, for yourself
python3 page.py 20 39 --out f.html # the page with some only
sh all.sh                          # builds all, runs note_tests.py, makes the page
```
Work folder: `HELMET_WORK`, default `~/helmet_work`, filled on the first run, never in the repo. A helmet is `c<number - 1>.npz` there: P points, F triangles, role (0 metal, 1 cheek guard, 2 nose guard or mask, 3 hair and feathers, 4 metal on top), pc piece, sec second colour, m0 to m3 marks.

`cut.py` still holds the refused way. Of it:
- **Usable, for the cut**: `pieces` (which piece is what), `own_faces` (the original's triangles up to the edge), `above_edge`. They use `recognise.py`, `rings.py`, `data/rims.json` (the edge traced by hand) `data/parts.json`, and three entries of `data/wishes.json` (`trimmed`, `closed ridge`, `cut as recognised`).
- 4 and 73 have a brim painted on a square card: cut the card along its paint. `round_brim` lays a new ring instead, so it is no copy.
- **Goes**: everything after the cut (`upright`, `one_skin`, `seams`, `Fit`, `rims_measured`, `cheek`, `mask`, `nose_guard`, `top`, `standing`, `knob`, `ball`, `flaps`, `cover`) and the other entries of `data/wishes.json`.

## His head
`data/newbody.npz`: `BASE BODY.001` of his `units.blend` (174 points, 342 triangles). When he sends another: `python3 tools/helmets/new_head.py units.blend` (needs bpy), set the eyes in `blender/eyes.json`, check that the named points (`spot(...)` in `common.py` and `build.py`) are still the right corners.

## After he accepts them
Into the unit maker, with his new head.
