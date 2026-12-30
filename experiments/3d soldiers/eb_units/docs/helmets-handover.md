# Helmets: handover

**He counts from 1**: his number is ours plus one; the page shows his. Talk to him in his numbers only.
**Not made** (his word): the standard bearers (29 48 85), Herunautoz (49), Velites (104).

100 helmets of the mod (Europa Barbarorum) on his own head: the original's own mesh is cut off its head, its cut edge cleaned, and the whole helmet scaled once to his head. Nothing is rebuilt from scratch; he chose this over the rebuilt domes.

## Do next
1. He judges the page. A new note first goes into `data/noted.json`, then the helmet changes.
2. Red on the page and still open: neck guard and rim amounts, ear gaps, cheek guard place and lean, room round the head, overlapping faces at the lower corner of the neck guard of 32 and 44, uneven tails on 80, 21's neck guard, 24's front, 38, 56 and 63 (their own tests).
3. `data/seen.json` is not renewed for the cut helmets: its 12 entries are from the older ones. Write an entry only for a helmet compared on the build that is shown.
4. The limits for top, shape and crest outline (5 mm), cheek guards (3 mm, 1.5 degrees) fail on most helmets, his head being boxier than the mod's. Only he changes them.
5. When he accepts them: into the unit maker with his new head (below).

## The tests on his notes
- Limits: `data/limits.json`; those he agreed to: `data/limits_agreed.json`. Never loosen one; only he changes them. The page shows both, a difference in red.
- `data/noted.json`: which tests must fail on the helmets he wrote about, as they were then (second round). `python3 note_tests.py prove` lists each one a test does not catch, on that older build only; 26 back, 28 neck guard, 57 back and 96 mask are not caught. `data/noted_first.json`: the tests of his first round, never proved on the helmets of that time.
- `python3 note_tests.py ideal 20 39`: the original laid on his head must pass the outline tests; if not, the test is wrong.
- `page.py` takes a result only when it belongs to the very build that is shown; anything else shows as "not run".

## How he judges them: MODELS, old and new, never pictures
- Every time helmets change, send him the page made by `tools/helmets/page.py`: each helmet as two models side by side that turn together, the painted original left, ours on his head right, with "Show real faces". It is `output/helmets_old_new.html`.
- Never send him pictures or sheets of pictures of helmets to judge. `view.py` pictures are only for your own check before sending.
- The page's lines must be the real faces. He was angry when lines were going to be hidden to look cleaner.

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
sh all.sh                          # builds all, runs the checks, makes the page; prints only what is wrong
python3 cut.py 20 39               # some (his numbers)
python3 note_tests.py 20 39        # his notes as tests, for the page
python3 view.py out.png 21 40      # pictures from 7 sides, for yourself
python3 page.py 5 7 --out f.html   # the page with some only
```
The first run unpacks models and paints into a work folder (`HELMET_WORK`, default `~/helmet_work`, never in the repo). Results are `c<number - 1>.npz` there: P points, F triangles, role 0 cup, 1 cheek guard, 2 nose guard, mask, mail, 3 second colour, 4 helmet-coloured extras; pc = piece; m0 to m3 = the marks.

## How it works
1. `recognise.py`: which piece of the original is what; `data/parts.json` adds the pieces it misses. `data/rims.json`: the edge traced by hand.
2. `cut.py`, CUT: the helmet's own faces, cut along that edge, the edge with few corners.
3. SCALE: one stretch for the whole helmet plus how square it is in front and behind, as small as his head lets it be.
4. WISHES: what he wants different from the original, per helmet or for all: `data/wishes.json` (rims, neck guards, plume bases further out).
5. FACE: cheek guards and masks are the original's own, moved and scaled whole; a guard bends once, at the corner of his face.
6. TOP: crests, plumes, combs, knobs from the original's own pieces, with fewer faces.
7. `rings.py`, `guards.py`, `slices.py`, `ladder.py`, `crests.py`, `standing.py`, `common.py`, `build.py` hold what these steps still use.

## Traps
- A ray exactly in the middle plane slips through the seam of the half model: look 4 mm beside it.
- `on_face` (by his eyes, nose, mouth, chin) for everything before his face; `T` for the cup.
- Passing checks do not prove a helmet looks right: look at all of them.

## His head
`data/newbody.npz` is `BASE BODY.001` (174 points, 342 triangles) of the `units.blend` he sent on 29 December: narrower, less blocky, longer chin. When he sends another: `python3 tools/helmets/new_head.py units.blend` (needs bpy) reads the head; the eyes are set in `blender/eyes.json` (`bake_fabric.py` paints them); then check that the named points (`spot(...)` in `common.py` and `build.py`) still are the right corners, and build all.
The same body is in `blender/units.blend` and `unit_maker/unit_data.json`.
