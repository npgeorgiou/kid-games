# Warnings (traps found in this game, as instructions)
- Catalog surface rectangles and pivots are in Unity axes: a catalog (x, z) is glTF (x, -z). Never use a catalog rect without that flip.
- Never commit the pack's models, icons or palettes as separate files (licence): they live only inside `domatiakia.html`; `build.py` keeps them from the last build.
- Models are parsed on first use (`loadModel`); anything that needs `it.obj` must wait for `makeObj`, or the item is not drawn yet.
- Headless test browsers need `--use-gl=angle --use-angle=swiftshader --enable-unsafe-swiftshader` for WebGL (in `tools/flows.py`).
- Vertex colours (AO, pattern slice, pattern strength) are stored linear in the pack's glTF; Godot turns them to sRGB on import and the pack's shader reads those. Always read them through sRGB, never raw.
