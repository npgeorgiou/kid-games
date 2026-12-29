# Helmets: handover

**He counts from 1**: his number is ours plus one; the page shows his. Talk to him in his numbers only.
**Not made** (his word): the standard bearers (28 47 84) and Herunautoz (48), listed under `not made` in `data/lines_by_hand.json`.

105 helmets of the mod (Europa Barbarorum) made new as clean low-poly models on his own head. The builder is `tools/helmets/`. All 101 wanted ones are built after his last message and sent to him; **none is accepted yet**. Nothing of it is in the unit maker yet: that still shows the old helmets on the old head.

## His last message, as he wrote it
~~~
my comments: "1 Agema Orditon: front "hat" part and neck guard and top riggon are not pronounced. thre were instructions in palce that things liek that should be pronounced. this is a general issue. cheek guards are not connected fully to the helmet. this is a general issue.
2 Agrianikoi Pelekephoroi + Asturian Axemen: i ve said it before, moron, you failt to dietify the METAL part of the top decoration. also, seen from top the front is not point, moron,  i vesay to compare all views to ame them match the feeling of the original. this is a general problem often.
3 Aichmetai Leukanoi (Lucanian Light Infantry): seen from to its obvious it lacks a bit of length in the front, the original is egg shaped, yours is round
4 Akontistai: again, seen from top, the front is not roudned or even pointy, but flat. seen from front its not angled but flat too.
5 Ambakaro: metal part of plume is not identified, mask cheeks are not angled, mask protrudes isntead of smoothly goinf down. seen from side all these are obvious.
7 Antesignani + Cohortes Praetoriana: hat part and neck guard not pronounced. seen from front, cheeks are not hugging the face.
9 Baktrioi Agema + Indogreek Nobles Hoplites + Agema Hellenikon: not going down enough on the back
10 Balearic Light Infantry + Caetranann + Gestikapoinann: egg loop is a square instead of a loop. front not round enough
11 Basilikon Agema + Thorakitai Hoplitai + Eastern Auxilia + Iphikratous Hoplitai + 2 more: helmet cup not sloping down from front to back, seen from the side yours is straight. seen from the front its not low enough to the eyes.
12 Bataroas + Golberi Curoas: seen from front, obvious its not low enough. nech guard not prnounced.
13 Boii Swordsmen: top detailed completely fucked. if you ahe issues with them, take the original ones and decimate them to get a more low poly version. cheek guards just compeltley other shape. neck guard usual problem
14 Carnute Cingetos + Neitos + Celtic General + Calawre + 1 more: loose on the head, big gaps on front left and right, and on the back
15 Carthaginian and Lusitanian Officer: seen from front, cheek guards not connected, protruding to teh sides, and not hugging mouth.
16 Celtiberian Skirmishers + Lusitanian Skirmishers: seen from front, not curved but flat. missing ears loop." generally you did better, but you comlpletely forgot about pronounving the agreed details, adn you still dont compare the helmets with the references, these are the biggest issues. I dont know why you dont do that. there must be automatic ways to do that. from now on I want you to mark in the ed models  clearly the eyes, ears, nose, mouth, and the lines between them, in both old and new moels, so youc an with scripts see if you mathced the distances to the helmet. I also want you to be marking the helmet edges in the 2 3d models, so you can comapre shapes, rounds, edges, andgles, etch. its crazy that you cant fucking see a front view and see that they differ. I think you shouldnt do any work, so prepare handover, also it should contain my message here as is
~~~

## Do next
All of the message above is worked in, as rules for all 101. Wait for his notes on the page, then fix the rule behind each. Still open:
1. Fold in the top of 57, where the hanging tail begins.
2. Gold trim on the inner side of the crests of 45, 46 and 83: `holder` in `standing.py` only makes metal where a crest stands on the bowl.
3. What `compare.py` still lists. The biggest: rim seen from the front on 33, 53, 54, 64 (3 to 4 cm at one spot, beside a steep step of the edge), ear partly covered on 59, 77, 88 (2 to 3 cm). From above 21 helmets are 1.0 to 1.5 cm off, because his forehead is broader than the mod's.

## How he judges them: MODELS, old and new, never pictures
- Every time helmets change, send him the page made by `tools/helmets/page.py`: each helmet as two models side by side that turn together, the painted original left, ours on his head right, with "Show real faces". It is `output/helmets_old_new.html`.
- Never send him pictures or sheets of pictures of helmets to judge. `view.py` pictures are only for your own check before sending.
- The page's lines must be the real faces. He was angry when lines were going to be hidden to look cleaner.
- Known faults stand in red on the page (`faults.py`). Keep that list honest: he found many errors where the last chat had said "looks right".

## What he wants (his words, put together)
- **Method**: simple shapes changed step by step. One ring of points, extruded, turned, shrunk. No wavy edges, no triangles where squares do, crests like a long strip that is bent. Where a top detail will not come out well, decimate the original's own piece.
- **Pronounced details (cartoon look, agreed)**: peaks, brims and neck guards stick out more than in the original, crests are thicker, knobs bigger, curled tips curl more. Amounts in "Do next" 4. Never drop this.
- **Same feeling as the original from every side**, top and front above all.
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
python3 compare.py [numbers from 1] [-v]   # the marked edges of both models compared in cm; lists what differs too much. Never loosen its limits
python3 view.py out.png 21 40   # pictures from 7 sides for yourself (numbers from 1)
python3 page.py [numbers from 1] [--out f.html]   # the page for him; a field per helmet for his faults, "Copy my notes" gives them as text
```
- Everything is in the repo; his PC is not needed. The first run unpacks models and paints into a work folder (`HELMET_WORK`, default `~/helmet_work`, never in the repo); changed files of `data/` are taken over by themselves. Results are `c<number>.npz` there: P points, F triangles, role 0 bowl, 1 cheek guard, 2 nose guard, 3 second colour, 4 helmet-coloured extras; pc = piece; fit = the even move.
- After any change build all, run `compare.py` on all, and look at all with `view.py`: every rule touches many.

## How it works
1. `which_model.py` -> `data/names.json`: which mod model and paint each helmet comes from.
2. `data/marks.json`: eyes, nose, mouth, chin (heights) and ear (forwards, height) of every original, read off its paint by eye. `Place` in `rings.py` sets the mod's head on his by them. No `ear`: hidden on the original.
3. `edge.py`, `learn.py`, `score_edges.py` -> `data/lines.json`: the painted lower edge, learnt from hand traces. `data/lines_by_hand.json` goes before it (facts read off the originals, never fixes).
4. `recognise.py`: which piece is bowl, neck guard, cheek guard, nose guard, crest, comb, or hair and face.
5. `rings.py`: `Helmet.measure` marks the original's edge in 61 directions, and where a peak or guard leaves the bowl (the hollow above it). `Helmet.build` lays the lowest whole ring, takes every ring from the original's cross-section (`section`: the tightest line round the original and his head), and extrudes what hangs lower and the lips. `swell` widens whole rings where his head would show; `curl` bends tips. The agreed amounts are `BRIM`, `CURLY`, `LONGER` here, `BIGGER`, `THICK` in `standing.py`.
6. `guards.py`: cheek guards and masks: rows of squares that begin on the edge's own points and lie on his face (`face_out`), as wide in every row as the original's.
7. `standing.py`: combs, crests, spikes; knobs are the original's own faces; `holder` makes the metal under a crest; animal hides are the original's own faces.
8. `build.py` puts a helmet together and saves the marks of both models; `page.py` shows them ("Show marks"); `compare.py` measures the finished models. `crests.py`, `ladder.py`, `slices.py`, `common.py` are the small tools below.

## His head
`data/newbody.npz` is `BASE BODY.001` (174 points, 342 triangles) of the `units.blend` he sent on 29 December: narrower, less blocky, longer chin. When he sends another: `python3 tools/helmets/new_head.py units.blend` (needs bpy) reads the head; the eyes are set in `blender/eyes.json` (`bake_fabric.py` paints them); then check that the named points (`spot(...)` in `common.py` and `build.py`) still are the right corners, and build all.
The same body is in `blender/units.blend` and `unit_maker/unit_data.json`.
