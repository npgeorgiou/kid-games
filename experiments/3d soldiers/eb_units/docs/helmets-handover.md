# Helmets: handover

## What he wants
- The original helmets of the mod are fine: copy them as they are onto his soldiers. Do not imitate them with shapes of your own.
- No gaps, cracks, notches, layers over each other, grooves or odd shading, and no spot where his head shows through, on any helmet, from any side.
- Not bigger than needed: moulded to his head's shape, not scaled up until it covers it.
- A simple surface, no thickness. Few triangles (his whole head has 68, six sides around at helmet height; 16 sides around was too many for him).
- Painted details need not be modelled.
- Crests, plumes, feathers and horns in the faction's second colour. Smooth shading.
- No helmet lost.

## What the originals are
Most are not objects: the mod's head itself is deformed into the helmet's shape and painted. Cheek pieces are mostly flat cards with a painted outline and see-through paint around it. Brims and neck guards are partly pieces of their own, partly the head's mesh flaring out. A few helmets are whole objects over a head. See them painted, beside ours: `tools/accessories/look_helmets.py`.
His head against theirs at the scale of `MOD_HEAD`: as wide (0.27 m), 0.87 as long from brow to back, its crown 6 cm lower, and boxy seen from above where theirs is round. Its bends: corners at x 0.137 / z 1.66 (y 0.152 and -0.052), at x 0.109-0.126 / z 1.748, crown at z 1.791.

## The solution in the unit maker now (`4_helmets.py`, `helmet_edges.py`)
1. Hair, face and neck are cut off the mod's head along an edge traced by hand; islands of the mesh (cheek cards, brims, flaps) are taken whole, see-through paint is cut away.
2. Points in one place are joined, every sheet is wound outward.
3. The whole gets his head's proportions, long triangles are halved, and it swells smoothly where a corner of his head shows (`mould`).

## Its problems (his pictures: `references/todo/helmets_now_1.png` to `_6.png`; the round before: `helmets_first_1.png` to `_5.png`)
- His head still shows through in spots, parts of helmets go into it.
- Grooves and dark folds in the shading.
- Sheets that lay on each other in the mod come apart or cross after moulding: layers, gaps, cracks.
- Notches and torn bits along the edges, where the cut runs across the mod's big triangles. They are not in the originals.
- Which step makes which fault has not been traced picture by picture. The checks so far were small pictures by eye, too small to show them: look at every helmet close up, and find skin spots and holes by script.

## Tried and refused
- One smooth stretch of the whole until no skin shows: helmets a third too wide.
- Joining guards to the bowl, zipping tears, filling slits afterwards: new broken spots.
- A new surface around the original with small even triangles, or a solid with 1 cm thickness: refused before building (too many triangles; no thickness).
- An 8-sided base shape moulded ring by ring like in Blender, tried on Spartiates Hoplitai (40 triangles) and Thraikioi Rhomphaiaphoroi (118): `references/todo/helmets_test_8_sides.html`. No cracks or layers and no skin through, but refused twice: fat and angular at the back (`references/todo/helmets_test_back.png`), curl and cheek pieces not like the original.

## Not tried
- Leave the original uncut and unmoulded: the mod's whole head, helmet and all, takes the place of his head on that soldier; the helmet part in the faction's colours, face, hair and neck in his body's cloth with his eyes. Nothing is cut or bent, so nothing can crack. It changes the head's shape under helmets: ask him first.
