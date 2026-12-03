# Warnings (traps found in this game, as instructions)
- Catalog surface rectangles and pivots are in Unity axes: a catalog (x, z) is glTF (x, -z). Never use a catalog rect without that flip.
- Never commit the pack's models, icons or palettes as separate files (licence): they live only inside `domatiakia.html`; `build.py` keeps them from the last build.
- Models are parsed on first use (`loadModel`); anything that needs `it.obj` must wait for `makeObj`, or the item is not drawn yet.
- Headless test browsers need `--use-gl=angle --use-angle=swiftshader --enable-unsafe-swiftshader` for WebGL (in `tools/flows.py`).
- Vertex colours (AO, pattern slice, pattern strength) are stored linear in the pack's glTF; Godot turns them to sRGB on import and the pack's shader reads those. Always read them through sRGB, never raw.
- Only items in `placed` are ever drawn (`makeObj` checks it): never create a model for a held item before it is in the room, or a drag that ends without placing leaves an item drawn that Clear and drags cannot reach.
- A Godot .tscn writes a Transform3D's basis by rows: a node's z axis is (t[2], t[5], t[8]), never t[6:9]; and a node's lines end at the next [section], blank lines included.
- A ShaderPass copies its uniforms and drops render-target textures (they become null): set such a texture on the pass's own uniforms after making it.
