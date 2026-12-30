# Helmets: handover

**He counts from 1**: his number is ours plus one; the page shows his. Talk to him in his numbers only.
**Not made** (his word): the standard bearers (29 48 85), Herunautoz (49), Velites (104).

100 helmets of the mod (Europa Barbarorum) made new as clean low-poly models on his own head, from the original's OWN rings. He saw six of them made this way and said "perfect, extremely happy, make all", with these points, all worked in: nose guards down to his longer nose; brims like the one on 5 stick out more; cheek guards without waves, bent round the cheek, placed by his face (nose to nose, mouth to mouth, chin to chin); the tips of smurf hats a bit further forward; the back lower on the neck by turning the lowest ring. All 100 are with him on `output/helmets_old_new.html`. Nothing of it is in the unit maker yet.

## Do next
His second round of notes is turned into tests (`tools/helmets/note_tests.py`); on the helmets as they are now every one of them fails, none is worked in yet. A new chat first repairs the tests, then fixes all helmets in one go; he gives it both rounds of notes as a file.
0. Tests to repair before a helmet changes: the first round of notes has no tests yet; the plume base may ask 1.5 times only on 38 40 42 44 76, not on 47 and 80; `ideal` tries only four tests, the others must be tried on originals too; back, shape and straight lines fail nearly everywhere, so check that they measure the right thing.
1. Keep the domes (rings), corrected; make cheek guards, nose guards, masks, rims, neck guards, crests and knobs new. 101 and 102: the original's own mesh, only stretched.
2. One helmet at a time beside its original, from the side, front and top, until its tests pass. What was compared by eye goes into `data/seen.json` (`is`: ok or bad, `text`), a finished helmet's points into `data/locked.json` (his number: list of points), so that a later change cannot move it unnoticed.
3. All helmets: back as low as on the original by turning the lowest ring; gaps round the ear, cheek guard curves, length, width and lean as on the original; rims and neck guards follow the green line from the top; vertical lines straight; top details with few faces.
4. One helmet each: 1 plume further back; 16 back flat below; 21 neck guard less pointed; 24 two arches in front, neck guard curved; 32 nose guard grows out of the helmet, whose front stands further out; 35 no loose triangles behind the ears; 38 neck guard not bulged; 39 neck guard toned down; 40 metal under the plume; 43 one ball, straight feathers; 46 mask straight, edge not the beard; 52 narrower; 54 forehead covered, two crests higher and wider outwards; 56 small front crest higher; 57 tail grown out of the cap; 63 antennas on the helmet, neck guard; 80 four curved cloth tails; 94 angle front and back from the top; 96 triangular gap at the mouth; 98 no teeth.
5. When he accepts them: into the unit maker with his new head (below).

## The tests on his notes
- Limits: `data/limits.json`; those he agreed to: `data/limits_agreed.json`. Never loosen one; only he changes them. The page shows both, a difference in red.
- `data/noted.json`: which tests must fail on the helmets he wrote about, as they were then. A new note goes in there first; `python3 note_tests.py prove` lists each one a test does not catch: then the test is wrong. It is only true before the helmets are changed.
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
python3 extrude.py 20 39           # some (his numbers)
python3 test_extrude.py 20 39      # their checks. Never loosen a limit
python3 note_tests.py 20 39        # his notes as tests, for the page
python3 view.py out.png 21 40      # pictures from 7 sides, for yourself
python3 show_rings.py out.png 21   # the rings drawn on the originals, for yourself
python3 page.py 5 7 --out f.html   # the page with some only
python3 draft_rings.py 21          # find an original's rings again (needed only when draft_rings.py changes)
```
The first run unpacks models and paints into a work folder (`HELMET_WORK`, default `~/helmet_work`, never in the repo). Results are `c<number - 1>.npz` there: P points, F triangles, role 0 cup, 1 cheek guard, 2 nose guard, mask, mail, 3 second colour, 4 helmet-coloured extras; pc = piece; m0 to m3 = the marks.

## How it works
1. `draft_rings.py` -> `data/rings_found.json`: a model of the mod is a top point (or a ridge) with rings of points round it, one edge away, two edges away and so on. Each ring goes on 7 columns from front to back (half a helmet). The lowest ring, brims and backs come from the edge traced by hand (`data/rims.json`).
2. `rings_by_hand.py`: the same, read off by eye, for the helmets where the draft was wrong, and special parts. It counts before the draft.
3. `extrude.py`: ONE stretch for the whole helmet plus how square it is in front and behind, as small as his head lets it be; the lowest ring turns so that the back comes as low as on the original; deep backs are stretched down instead. No point is ever moved alone. Agreed amounts stand at its top (HAT, PEAK, GUARD, LOOP, STEEP, ROD).
4. Cheek guards: the original's outline on two flat sheets, one beside and one before his cheek, joined to the edge.
5. Crests, plumes, combs, knobs: `standing.py`, or strips in `rings_by_hand.py`.
6. `recognise.py`, `rings.py`, `guards.py`, `slices.py`, `ladder.py`, `crests.py`, `common.py`, `build.py` hold what the steps above still use: which piece is what, where edges and brims are, small tools.

## Traps
- A ray exactly in the middle plane slips through the seam of the half model: look 4 mm beside it.
- `on_face` (by his eyes, nose, mouth, chin) for everything before his face; `T` for the cup.
- Passing checks do not prove a helmet looks right: look at all of them.

## His head
`data/newbody.npz` is `BASE BODY.001` (174 points, 342 triangles) of the `units.blend` he sent on 29 December: narrower, less blocky, longer chin. When he sends another: `python3 tools/helmets/new_head.py units.blend` (needs bpy) reads the head; the eyes are set in `blender/eyes.json` (`bake_fabric.py` paints them); then check that the named points (`spot(...)` in `common.py` and `build.py`) still are the right corners, and build all.
The same body is in `blender/units.blend` and `unit_maker/unit_data.json`.
