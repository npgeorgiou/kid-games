# Helmets: handover

105 helmets of the mod (Europa Barbarorum) made new as clean low-poly models on his own head. The builder is `tools/helmets/`. All 105 are built; **none is accepted yet**. Nothing of it is in the unit maker yet: that still shows the old helmets on the old head.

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
sh all.sh                       # all 105, 4 minutes; says what failed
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
4. `slices.py`: moves the original onto his head's brow, chin and mouth, lowers the back (`BACKDOWN` 1.4), and cuts outlines from the top to the edge (`slice_`), one per column.
5. `build.py` (`sphere`): rows where the outlines bend, columns at brow, cheek edges, ears, back; each column moved in or out to hug his head; then brim, guards, cheeks, nose, crests; `clear` pushes points out where his head comes through.
6. `ladder.py`: crests as strips of squares that follow the outline; curled tips as rings along their own bend.
- `common.py`: his head. `spot(x,y,z)` names a point by where it was on the FIRST head, so if he moves points again (same 152 points, 298 triangles), only `data/newbody.npz` (V, F) has to be replaced and all rebuilt.

## His head
`data/newbody.npz` is `BASE BODY.001` of the `units.blend` he sent on 28 December (99 MB, too big for the repo, on his PC). He moved 40 points, all on the head: more human, less blocky, longer chin. `NEW BODY.001` in the same file is something else (73 points): not used. `blender/units.blend` and `unit_maker/unit_data.json` still hold the OLD head.

## General faults: fix these first, each hits many helmets
Look at every one in the page; the numbers are examples, not the full list.
1. **Neck guards end in wings.** From the front, sharp triangles stand out left and right (24 26 33 41 66 68 69 75 80 91, a little 20). The originals run round and die out against the helmet behind the ear. In `build.py`, "one brim": the width is evened out and lengthened up to the last column, so the end sticks out as far as the middle. It has to taper to nothing at its ends, while brims that go all round (96 99 72) stay even.
2. **Ear openings slant.** The back edge runs in a straight line from the cheek guard down to the nape (0 10 12 14 23 43 49 77 86 98 100), where the original goes straight down behind the ear and then along the bottom. 31 50 51 54 57 89 97 do it right, because there `jump` was found. Between the ear column (about 90 degrees) and `BACK` (129) there is no column: `jump` must be found on these too, or a column added.
3. **Crease of the neck guard lost** where guard and bowl are one mesh: the wall runs smoothly into the guard (0 12 14 60 77 86 100, and 31, which had it when he approved it).
4. **Combs of metal are flat boards** of one thickness that hang over the back like a hook (50 57 89 98, 38 46 97; 36 a little). The original is a sharp ridge that grows out of the bowl and fades into it at both ends.
5. **Things stand off**: plumes that do not touch their knob (12 14 23 42 101), feather holders as arches in the air (41 43 75), front bars like visors (6 19), crest holders (44 78).
6. **Wrong colour**: metal parts in the second colour (0 comb, 12 16 49 61 knobs). `recognise.py`, `like` compares paint colours; check all combs, knobs and holders.
7. **Skin shows or head comes through** at the top of cheek guards and at the ear: 3 5 19 23 31 33 34 35 37 41 47 52 59 75 77 78 80 81 82 91 100 101.
8. **Triangles that face inwards** (dark spots): 5 8 10 18 43 45 49 55 59 76 77 94 97 101.
9. **Cheek guards stand off the face** in one spot in about 25 helmets (`check.py`, "cheek guard to face"), and do not touch the bowl in 19.
10. **Painted-only parts are missing**: cheek guards painted on the head itself (53 55 83), face masks (4 45 84), mail curtain (95), scale guard (37), side pieces (79).
11. **Animal skins** (28 84 103 104) are far too small or simple: they need ears, muzzle and the drape behind; 28 and 84 also have a metal band or mask below. Ask him how he wants them.
12. **Hair or neck taken as helmet**: 32 64 65. Wrong line in `lines.json`.
13. **Curl**: the extra curl he asked for on Thraikioi (96) is applied to every curled top (40 54 74 102): ask if he wants it there.
14. **Crests that still are the original's triangles**, in 17 helmets: 8 14 17 19 20 22 24 27 36 62 63 80 82 94 101 102 104. `ladder.py`, `crest` gives up on several strands, bundles and shapes that are no board, and `build.py` then keeps the old triangles. And small pieces have too many faces: a feather holder of Greek General (39) has 52 triangles. He asked for few clean squares.
Then the rest: `tools/helmets/faults.py` has a line for 96 of the 105. The 9 without a line (7 13 21 29 51 71 73 93 99) had no fault I saw; that is not his approval.

## The five he had seen and liked
2 Aichmetai Leukanoi, 20 Cohortes Reformata, 31 Epilektoi Hoplitai, 39 Greek General, 96 Thraikioi Rhomphaiaphoroi were built with parts picked by hand. The rules changed them a little, for the worse in places. The liked versions are kept in `tools/helmets/data/approved_five.npz` ("HELMET <name>|P" points, "|F" triangles, "CREST ..."): compare, and get the rules to give at least that.
- 2: had a smooth lower edge; now it jumps up at the side and hangs as a tongue behind.
- 31: neck guard had a small flare; now none.
- 39: the foot of the crest is frayed in front.
- 96: the brim was wider behind.
- 20: the same; its knob was red then and is metal now (right).
`check.py` fails 13 of 168 on them; it was 7 of 170 on the liked ones. Two of the 13 are his own wishes on 96 (longer brim, stronger curl).

## Questions for him (ask once, together, after the work)
- 48 Herunautoz: the originals show only hair, in the paints tried. Is it a helmet at all?
- The extra curl on 40 54 74 102 too?
- Animal skins: how detailed?

## When he accepts them: into the unit maker (not begun)
1. The new head first: `body` in `unit_maker/unit_data.json` and his Blender file. Points in the same order as `newbody.npz`, so only positions (and normals) change; weights, UVs and picture stay. Check torcs and shoulder pieces against the longer chin.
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
- Heads in the mod are layers: undersides of brims, inner sheets, a second head under the helmet. An outline must end at the lip and never follow the underside back in (`slice_`).
- Forcing a crease wherever the outline changes piece broke good helmets: the mod's meshes also have seams in the middle of a wall. Only where `recognise` found a separate guard, peak or brim (`flares`).
- Dropping "hidden" triangles made holes in good helmets; it only runs when over 20% is hidden.
- Two builders started at once must not compile `r.so` at the same time (all.sh does it first).
- The tests miss a lot. "0 failed" on a helmet that looks bad has happened; a loosened test has to be told to him.
