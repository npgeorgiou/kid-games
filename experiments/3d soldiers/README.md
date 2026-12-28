# 3d soldiers

Experiment: one animated Greek phalanx soldier (19 bones, 496 triangles, 15 clips) and tests with 500 of them.

Separate work in `eb_units/`: foot-soldier animations from Europa Barbarorum on one base mesh for a war game; it has its own `README.md` and does not use the files below.

## Files
- `phalanx_all.glb` -- the soldier with 15 looping clips, all played in place.
- `rootmotion.json` -- forward travel per clip, used to move soldiers by the same distance the feet cover.
- `phalanx_viewer.html` -- one soldier, a button per clip, a Demo button.
- `charge_test_500.html` -- 500 soldiers, 8 ranks deep: stand, charge, stop.
- `phalanx_formation_test.html` -- 500 soldiers with spacing and rank sliders; click the ground to send the army there.
- `body_lab.html` -- one smooth continuous soldier body (no clothes or shoes in the mesh) on the old 19-bone skeleton with new proportions (big head, wide torso, short legs); all 15 clips are rescaled to fit; colour pickers, toon shading with ink outline, camera presets, glb download. Needs `rootmotion.json` travel scaled by 0.56 (new hip height / old).
- `soldier_base.html` -- the body of the Bad North soldier (one smooth shape with round head, no helmet, weapons or clothes), feet on the ground, 3.28 high; shown at 1920 (original), 1000, 500 and 300 triangles, smooth by default, flat facets and triangle edges on request, camera presets. The body is posed (one arm stub out to the side) and has no real arms or hands.
- `soldier_base_500.glb`, `soldier_base_300.glb`, `soldier_base_250.glb`, `soldier_base_200.glb` -- that body at 500, 300, 250 and 200 triangles, no skeleton yet.
- `unit_maker.html` -- the page where the user puts units together, sorts the symbols (Symbols) and sees example shields per faction and culture (Shields), built from `eb_units/unit_maker/`.
- `soldier_rig.html` -- the Bad North body above (unchanged) skinned to the 19-bone skeleton, with the old shield, spear and sword and all 15 clips; animation list, auto cycle, camera presets, outline and shading sliders, colour pickers, glb download. Its legs are short stubs and its arms short and uneven, so leg and arm movement barely shows.
- `build/` -- `body_source.glb` is the body cut out of the Bad North scene; `make_base.py` stands it on the ground and decimates it to /tmp; `make_base_viewer.py` turns them into `soldier_base.html` and the glb; `make_rig.py` fills `soldier_rig_template.html` into `soldier_rig.html` (body from `body_source.glb`, joints set in the template); `embed.py` fills `body_lab_template.html` into `body_lab.html`; `merge.py` joins the 15 single-clip glb files; `*_template.html` are the pages before the model and texture are embedded; `texture.png` is the skin.
- `book_symbols/` -- about 6000 drawings cut from old archaeology books, sorted by culture and type, to be turned into shield SVGs; it has its own `README.md` and `list.csv`.
- `reference/` -- 3 reduced style images for the target look: chunky flat-shaded characters, big simple shapes, dark outlines (1), soft pastel battle scene with tiny faceless soldiers (2), shield wall with round shields (3).

## Now
`soldier_rig.html` renders the 15 clips on the Bad North body; checked in front, side and 3/4 views.

## Open
- Check `soldier_rig.html` shield and spear placement and the stub arms and legs against the clips.
- Judge `body_lab.html` proportions against `reference/`; no texture coordinates yet; about 20k triangles, too many for 500 soldiers.
- Merge the 6 parts of a soldier into one to cut draw calls.
- Check real fps for 500 soldiers on the touchscreen PC.
