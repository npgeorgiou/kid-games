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
- **Method** (his idea): take the original's upper part, lay reduced geometry on it, stretch it to match the lower part. Columns and rows of squares; brim, neck guard, cheek guards and nose guard share the rim's points. No loose sheets, no layers, no gaps, a surface without thickness.
- Follow the original's shape. The surface may leave his head only where the helmet wants it: neck guard, front brim, the top.
- **Backs**: must reach far enough down; his head is longer than the mod's.
- **Cartoon look**: brims and neck guards stick out more than in the original, crests are thicker, a curled "smurf hat" tip curls more. The amounts are `BRIM` (build.py), `THICK`, `BIGGER` (crests.py), `CURLY`, `LONGER` (parts.py); he called the result on the five test helmets "amazing".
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
sh all.sh                       # all 101, 5 minutes; says what failed
python3 build.py 20 39          # some (counted from 0)
python3 check.py [numbers from 1] [-v]   # tests against the original, 3 minutes for all
python3 check.py --prove        # spoils good helmets on purpose and says whether every test notices; run it after changing a test
python3 view.py out.png 21 40   # pictures from 7 sides for yourself (numbers from 1)
python3 page.py [numbers from 1] [--out f.html]   # the page for him; a field per helmet for his faults, "Copy my notes" gives them as text
```
- Everything is in the repo; his PC is not needed. The first run unpacks models and paints into a work folder (`HELMET_WORK`, default `~/helmet_work`, never in the repo); changed files of `data/` must be copied there by hand. Results are `c<number>.npz` there: P points, F triangles, role 0 bowl, 1 cheek guard, 2 nose guard, 3 second colour, 4 helmet-coloured extras; pc = piece; fit = the even move.
- After any change build all, run `check.py` on all, and look at all with `view.py`: every rule touches many.

## How it works
1. `which_model.py` -> `data/names.json`: which mod model and paint each helmet comes from.
2. `edge.py`, `learn.py`, `score_edges.py` -> `data/lines.json`: the painted lower edge, learnt from hand traces.
3. `recognise.py`: which piece is bowl, neck guard, cheek guard, nose guard, crest, ridge, or hair and face. `pieces_of(n)['note']` says what it decided: read it first when something is missing or wrong. `data/lines_by_hand.json` goes before it (facts of the originals, not fixes): `edge`, `skirt`, `mask`, `skin`, `cloth`, `tail` (a cap's hanging tip), `eye holes`.
4. `mould.py`, `Fit`: the WHOLE original goes onto his head by one even move (width, wider in front, length, height, front edge just above his eyes, back drawn down in proportion to his longer face). The smallest move that has his head inside is worked out exactly. No spot is moved alone, so no dents or waves can come in.
5. `mould.py`, `Net`: the outside of the moved original seen from a point low under his chin, in 61 directions; the best rows and columns of squares are chosen exactly and their points lie on the original. `build.py` puts the parts together; `flared` widens brims (`BRIM`).
6. Cheek guards: the original's own sheet and outline; it is moved out and swung as a stiff sheet until it clears his face, never bent. Only one that is wrapped round the face in the original follows his face.
7. `crests.py`: bodies keep the original's triangles, painted sheets become boards with the same outline, thin combs keep their upper edge. Animal hides are the original's own triangles.

## His head
`data/newbody.npz` is `BASE BODY.001` (174 points, 342 triangles) of the `units.blend` he sent on 29 December: narrower, less blocky, longer chin. When he sends another: `python3 tools/helmets/new_head.py units.blend` (needs bpy) reads the head and finds his painted eyes on it; then check that the named points (`spot(...)` in `common.py` and `build.py`) still are the right corners, and build all.
Its points are not those of `blender/units.blend` and `unit_maker/unit_data.json`: these still hold the first body.

## Faults left
Wait for his notes from the page (its field per helmet). `check.py` still fails 60 of 1576 tests; 101 and 102 (the helmet pushed up with eye holes) fail most, then small unevenness of edges.
His words on the round before (29 December): shapes not matched, bumps and waves on the cup, top decorations wrong, lower edge not followed, straight cheek guards bent, looked at from too few sides, bad tests. All are tests in `check.py` now.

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
- Heads in the mod are layers (linings, a second head, a face or strap in the helmet's own mesh): when a helmet is fitted wildly wrong, look first at what `recognise` handed over.
- A test that measures from the builder's own reading of the original is blind to reading faults: compare with the raw model too (`WHOLE`).
- Two builders started at once must not compile `r.so` at the same time (all.sh does it first).
- A loosened test has to be told to him.
