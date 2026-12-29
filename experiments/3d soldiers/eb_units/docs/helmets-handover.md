# Helmets: handover

**He counts from 1**: his number is ours plus one; the page shows his. Talk to him in his numbers only.
**Not made** (his word): the standard bearers (28 47 84) and Herunautoz (48), listed under `not made` in `data/lines_by_hand.json`.

105 helmets of the mod (Europa Barbarorum) made new as clean low-poly models on his own head. The builder is `tools/helmets/`. All 101 wanted ones are built; **none is accepted yet**. The page of the last build is with him; wait for his faults. Nothing of it is in the unit maker yet: that still shows the old helmets on the old head.

## How he judges them: MODELS, old and new, never pictures
- Every time helmets change, send him the page made by `tools/helmets/page.py`: each helmet as two models side by side that turn together, the painted original left, ours on his head right, with "Show real faces". It is `output/helmets_old_new.html`.
- Never send him pictures or sheets of pictures of helmets to judge. `view.py` pictures are only for your own check before sending.
- The page's lines must be the real faces. He was angry when lines were going to be hidden to look cleaner.
- Known faults stand in red on the page (`faults.py`). Keep that list honest: he found many errors where the last chat had said "looks right".

## What he wants (his words, put together)
- **Method**: simple shapes changed step by step. One ring of points, extruded, turned, shrunk. No wavy edges, no triangles where squares do, crests like a long strip that is bent, knobs very simple.
- Follow the original's shape. The surface may leave his head only where the helmet wants it: neck guard, front brim, the top.
- **Backs**: must reach far enough down; his head is longer than the mod's.
- Height, width and length in the same proportion to the head as the original; ears placed by human anatomy and left free where the original shows them; the back always covers the back of the head and the top of the neck; masks straight from the side; crest holders are metal.
- **Brims even in width** all the way round. "Horrendously uneven" ones were refused (`references/todo/helmets_his_brim_uneven_from_above.png`).
- **Cheek guards**: faithful outline, joined to the rim; a straight sheet stays straight, never bent.
- **Nose guards** fit his nose, which is longer than the mod's.
- **Crests**: exact shape, few faces; a painted sheet's cut-out triangles are "a lot of unneeded spam".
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
sh all.sh                       # all 101, 1 minute; says what failed
python3 build.py 20 39          # some (counted from 0)
python3 check.py [numbers from 1] [-v]   # tests against the original, half a minute for all
python3 check.py --prove        # spoils good helmets on purpose and says whether every test notices; run it after changing a test
python3 view.py out.png 21 40   # pictures from 7 sides for yourself (numbers from 1)
python3 page.py [numbers from 1] [--out f.html]   # the page for him; a field per helmet for his faults, "Copy my notes" gives them as text
```
- Everything is in the repo; his PC is not needed. The first run unpacks models and paints into a work folder (`HELMET_WORK`, default `~/helmet_work`, never in the repo); changed files of `data/` are taken over by themselves. Results are `c<number>.npz` there: P points, F triangles, role 0 bowl, 1 cheek guard, 2 nose guard, 3 second colour, 4 helmet-coloured extras; pc = piece; fit = the even move.
- After any change build all, run `check.py` on all, and look at all with `view.py`: every rule touches many.

## How it works
1. `which_model.py` -> `data/names.json`: which mod model and paint each helmet comes from.
2. `edge.py`, `learn.py`, `score_edges.py` -> `data/lines.json`: the painted lower edge, learnt from hand traces.
3. `recognise.py`: which piece is bowl, neck guard, cheek guard, nose guard, crest, comb, or hair and face. `data/lines_by_hand.json` goes before it (facts read off the originals, never fixes): `eyes` = how many cm the eyes on the original are above or below the usual place. Every height hangs on it.
4. `rings.py`: the method he asked for. `Place` puts the mod's face on his (eyes, nose, mouth, chin, crown, width, length). `Helmet` measures the original's outline from the side and its widths, then builds: one flat ring round the head, extruded upwards, each next ring moved, turned and shrunk; edges extruded once more, down behind the ears or out as peak, brim and neck guard. A ring grows only where his head needs room.
5. `guards.py`: cheek guards (flat sheet, few corners, hung from the edge), nose guards, masks (one straight row extruded down).
6. `standing.py`: combs and crests (one bent strip), knobs and spikes (a ring of six), the metal holder found in the crest's paint, forehead bars, animal hides (the original's own faces).
7. `build.py` puts a helmet together; `crests.py`, `ladder.py`, `slices.py`, `common.py` are the small tools below.
8. `check.py` measures ours and the original each on its own head and compares; it uses nothing of the builder.

## His head
`data/newbody.npz` is `BASE BODY.001` (174 points, 342 triangles) of the `units.blend` he sent on 29 December: narrower, less blocky, longer chin. When he sends another: `python3 tools/helmets/new_head.py units.blend` (needs bpy) reads the head; the eyes are set in `blender/eyes.json` (`bake_fabric.py` paints them); then check that the named points (`spot(...)` in `common.py` and `build.py`) still are the right corners, and build all.
The same body is in `blender/units.blend` and `unit_maker/unit_data.json`.

## Faults left
`check.py` fails 13 of 2075: rim from above rounder than the original on 3, 10, 32, 39, 41, 52, 54; wider than the original high up on 9, 53, 93 (his forehead is square); outline of 41 from above and 53 from the front; the ears of 105 sit a little off the hide. The tests for the outline from above and for the neck guard notice only some spoilt helmets.
Wait for his notes from the page.
