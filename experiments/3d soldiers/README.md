# 3d soldiers

Experiment: one animated Greek phalanx soldier (19 bones, 496 triangles, 15 clips) and tests with 500 of them.

## Files
- `phalanx_all.glb` -- the soldier with 15 looping clips, all played in place.
- `rootmotion.json` -- forward travel per clip, used to move soldiers by the same distance the feet cover.
- `phalanx_viewer.html` -- one soldier, a button per clip, a Demo button.
- `charge_test_500.html` -- 500 soldiers, 8 ranks deep: stand, charge, stop.
- `phalanx_formation_test.html` -- 500 soldiers with spacing and rank sliders; click the ground to send the army there.
- `body_lab.html` -- one smooth continuous soldier body (no clothes or shoes in the mesh) on the old 19-bone skeleton with new proportions (big head, wide torso, short legs); all 15 clips are rescaled to fit; colour pickers, toon shading with ink outline, camera presets, glb download. Needs `rootmotion.json` travel scaled by 0.56 (new hip height / old).
- `build/` -- `embed.py` fills `body_lab_template.html` into `body_lab.html`; `merge.py` joins the 15 single-clip glb files; `*_template.html` are the pages before the model and texture are embedded; `texture.png` is the skin.
- `reference/` -- 3 reduced style images for the target look: chunky flat-shaded characters, big simple shapes, dark outlines (1), soft pastel battle scene with tiny faceless soldiers (2), shield wall with round shields (3).

## Now
Measured only in software rendering: 3000 draw calls for 500 soldiers (6 parts each).

## Open
- Judge `body_lab.html` proportions against `reference/`; no texture coordinates yet; about 20k triangles, too many for 500 soldiers.
- Merge the 6 parts of a soldier into one to cut draw calls.
- Check real fps for 500 soldiers on the touchscreen PC.
