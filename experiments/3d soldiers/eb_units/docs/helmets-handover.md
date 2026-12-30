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
Only these, and each only this way. First cut and scale, then move the part; its outline stays.

**On every helmet that has the part**
- Front rim: further out.
- Back: as far down his neck as on the original's.
- Top details (knobs, crests, plumes, feathers, antennas, metal under a plume): bigger, few triangles, plume ends closed, feathers coming out of what holds them, nothing cutting through the metal. Not on 47 and 80: their metal on top stays as on the original.
- Nose guard: down to his longer nose.

**On these helmets**
| Part | Helmets |
|---|---|
| Neck guard further out | 12 (a bit), 13, 19, 20, 21 (and less pointed), 28 (a tiny bit), 34, 35, 36, 37, 43, 46 |
| Neck guard less far out | 39 |
| Metal under the plume higher and wider | 38 (height, a bit), 42, 44 (a bit), 76 |
| The two low crests higher, a bit wider on their outer sides | 54 |
| Antennas wider | 45 |
| Curl of the soft hat a bit further forward | 37, 39 and alike: 26, 41, 55, 75, 97, 103 |
| Narrower | 52; 105 also shorter |
| Eye slits longer and narrower | 5, 46 |
| Mask straight, one slight curve over the nose | 46 |
| Nose guard straight and part of the helmet | 32 |
| A nose guard, and a rounder opening round the eyes | 47 |
| Edges along the beige ribbon, so that it can be coloured | 33 |
| The cloth rests on his shoulders | 53 |
| The small ridge in front a bit stronger | 56 |
| The tail grows out of the cap, no separate piece | 57 |
| No teeth on the edge | 98 |
| No black ring on top, feathers on the sides | 103 |
| Red eyes and nose are decoration; width and length may be scaled apart until it fits | 101, 102 |

How much: he was shown 1.5 times the original for rims, neck guards and the metal under a plume, 1.2 for the neck guard of 28. He gave no number for the other top details: take 1.5 too.
His pictures for this, in `references/todo/`: `helmets_his_front_brim_more.png`, `helmets_his_brim_more.png`, `helmets_his_neck_guard_more.png`, `helmets_his_crest_thicker.png`, `helmets_his_back_not_low_enough.png`. The other `helmets_*` pictures there are about earlier, refused helmets.

## The checks
- **Copy check**, `.githooks/helmet_copy.py`: finds the best single scale and move, then every spot of the helmet must lie on the original. An ordered part may differ only the way he ordered it. It runs when the page is made and when a changed page is pushed; one failing helmet stops both. By hand: `python3 .githooks/helmet_copy.py <page> [numbers]`.
- **What may differ**: `.githooks/helmet_orders.json` (`all`, `helmets`, `refused`). Only his order adds to it; the commit then needs `Owner approved: <his words>`.
- **It does not see** a missing piece, or an order that was not carried out. Compare every helmet with its original by eye, with the list above beside it.
- **Every commit** needs `Order: <what he asked>` and `Not ordered: nothing`.
- `tools/helmets/note_tests.py`: older tests on his notes; their results stand on the page beside each helmet. Never change a helmet away from its original to turn one green. The limits (`data/limits.json`) are his: never loosen one, never ask him to.

## The page
`output/helmets_old_new.html`, made by `tools/helmets/page.py`: the painted original left, ours on his head right, turning together, with "Show real faces". He judges helmets only there, as models, never on pictures. Hair, plumes, feathers and horns are in the second colour, metal in the helmet's colour.

## Tools
```
pip install --break-system-packages numpy scipy opencv-python-headless pillow shapely mapbox_earcut scikit-learn     # gcc is needed too
cd "experiments/3d soldiers/eb_units/tools/helmets"
python3 view.py out.png 20 39      # pictures from 7 sides, for yourself
python3 note_tests.py 20 39        # the older tests, for the page
python3 page.py 20 39 --out f.html # the page with some only; without numbers all 100
```
- `cut.py` does step 1 and nothing else: `own_faces(n)` is the metal up to its edge, `pieces(n)` all pieces with their role. n is his number minus one. Its pieces at one scale pass the copy check on the 15 helmets tried.
- **Steps 2 and 3 are not written yet.** Write them into `cut.py`; the code that bent and rebuilt helmets is deleted, do not bring it back from git.
- 4 and 73 have a brim painted on a square card: cut the card along its paint.
- Eyes, nose, mouth, chin and ears of every original: `MARKS` in `build.py`; of his head: `common.py` and `build.py`.
- Work folder: `HELMET_WORK`, default `~/helmet_work`, filled on the first run, never in the repo. The page, the pictures and the tests read a helmet from `c<number - 1>.npz` there: P points, F triangles, role of every triangle (0 metal, 1 cheek guard, 2 nose guard or mask, 3 hair and feathers, 4 metal on top), pc its piece, sec whether it takes the second colour, diag empty (0 by 2), m0 to m3 lines for "Show marks" as pairs of points (m0 the original's face, `face_lines`; m1 the original's edge; m2 his face; m3 our edge).

## His head
`data/newbody.npz`: `BASE BODY.001` of his `units.blend` (174 points, 342 triangles). When he sends another: `python3 tools/helmets/new_head.py units.blend` (needs bpy), set the eyes in `blender/eyes.json`, check that the named points (`spot(...)` in `common.py` and `build.py`) are still the right corners.

## After he accepts them
Into the unit maker, with his new head.
