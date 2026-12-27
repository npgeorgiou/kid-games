"""Python + bpy: python bake_fabric.py -- units.blend fabric_tile.png  (writes fabric_body.png beside the blend, saves it).
Seam-free fabric by texture baking:
1. BASE BODY.001 gets a "Fabric" UV layer (smart projection), kept when it is already there.
2. The tileable fabric is projected in 3D on the body at rest (box projection) and baked into those UVs, so both sides of every
   UV seam take the colour of the same 3D point; its brightness is scaled so its average is LIGHTER times the "skin" material's colour.
3. Two white dots are painted on it as eyes: each where the face is hit straight from the front at EYES (texture lookup by the hit triangle's corners).
The body's material "fabric" shows the baked picture."""
import sys, bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
TILE_M = 3.00          # fabric tile size on the body, metres (threads about 6 px wide in the unit maker)
LIGHTER = 1.6          # average brightness against the "skin" material
RES = 2048
EYES, EYE_R = [(-.075, 1.635), (.075, 1.635)], .013     # eye centres (sideways, height) and radius on the body at rest, metres: under the brow line (the face's cross edge at 1.663, where the nose starts), either side of the nose
args = sys.argv[sys.argv.index("--") + 1:]
bpy.ops.wm.open_mainfile(filepath=args[0])
sc = bpy.context.scene; engine = sc.render.engine
o = bpy.data.objects['BASE BODY.001']; me = o.data
for ob in bpy.context.view_layer.objects: ob.select_set(False)
o.hide_set(False); o.hide_viewport = False; o.select_set(True); bpy.context.view_layer.objects.active = o
if "Fabric" not in me.uv_layers:
    me.uv_layers.active = me.uv_layers.new(name="Fabric")
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=0.02, area_weight=0.0, correct_aspect=True, scale_to_bounds=False)
    bpy.ops.object.mode_set(mode='OBJECT')
for old in (bpy.data.materials.get("fabric"), bpy.data.images.get("fabric_body")):
    if old: (bpy.data.materials if isinstance(old, bpy.types.Material) else bpy.data.images).remove(old)
tile = bpy.data.images.load(args[1])
px = np.empty(len(tile.pixels), np.float32); tile.pixels.foreach_get(px)          # linear values
skin = next(n for n in bpy.data.materials["skin"].node_tree.nodes if n.type.startswith("BSDF")).inputs[0].default_value
strength = float(LIGHTER * np.mean(skin[:3]) / px.reshape(-1, 4)[:, :3].mean())
baked = bpy.data.images.new("fabric_body", RES, RES, alpha=False)
mat = bpy.data.materials.new("fabric"); N, L = mat.node_tree.nodes, mat.node_tree.links
for n in list(N): N.remove(n)
out = N.new('ShaderNodeOutputMaterial'); out.location = (600, 0)
tc = N.new('ShaderNodeTexCoord'); tc.location = (-800, 300)
mp = N.new('ShaderNodeMapping'); mp.location = (-600, 300); mp.inputs['Scale'].default_value = (1 / TILE_M,) * 3
tt = N.new('ShaderNodeTexImage'); tt.location = (-400, 300); tt.image = tile; tt.projection = 'BOX'; tt.projection_blend = 0.25
em = N.new('ShaderNodeEmission'); em.location = (0, 300); em.inputs['Strength'].default_value = strength
L.new(tc.outputs['Object'], mp.inputs['Vector']); L.new(mp.outputs['Vector'], tt.inputs['Vector']); L.new(tt.outputs['Color'], em.inputs['Color'])
L.new(em.outputs['Emission'], out.inputs['Surface'])
uvn = N.new('ShaderNodeUVMap'); uvn.location = (-400, -200); uvn.uv_map = "Fabric"
bt = N.new('ShaderNodeTexImage'); bt.location = (-200, -200); bt.image = baked
L.new(uvn.outputs['UV'], bt.inputs['Vector']); N.active = bt
me.materials.clear(); me.materials.append(mat)
arm = [m for m in o.modifiers if m.type == 'ARMATURE']
for m in arm: m.show_render = m.show_viewport = False
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 1
sc.render.bake.margin = 16; sc.render.bake.margin_type = 'EXTEND'
bpy.ops.object.bake(type='EMIT')
for m in arm: m.show_render = m.show_viewport = True
sc.render.engine = engine
me.calc_loop_triangles(); uvl = me.uv_layers["Fabric"].data; V = [v.co for v in me.vertices]
tree = BVHTree.FromPolygons(V, [t.vertices for t in me.loop_triangles]); img = np.empty(RES * RES * 4, np.float32); baked.pixels.foreach_get(img); img = img.reshape(RES, RES, 4)
for x, z in EYES:
    at, _, k, _ = tree.ray_cast(Vector((x, 1., z)), Vector((0, -1., 0)))
    t = me.loop_triangles[k]; P = np.array([V[v] for v in t.vertices]); U = np.array([uvl[l].uv for l in t.loops]) * RES
    w = np.linalg.lstsq(np.vstack([P.T, np.ones(3)]), np.append(np.array(at), 1), rcond=None)[0]; c = w @ U
    r = EYE_R * np.sqrt(abs(np.linalg.det(np.array([U[1] - U[0], U[2] - U[0]]))) / np.linalg.norm(np.cross(P[1] - P[0], P[2] - P[0])))     # metres to pixels there
    yy, xx = np.mgrid[:RES, :RES]; img[(xx + .5 - c[0]) ** 2 + (yy + .5 - c[1]) ** 2 <= r * r] = 1
baked.pixels.foreach_set(img.ravel())
baked.filepath_raw = bpy.path.abspath("//fabric_body.png"); baked.file_format = 'PNG'; baked.save(); baked.filepath = "//fabric_body.png"
for n in (tc, mp, tt, em): N.remove(n)
bs = N.new('ShaderNodeBsdfPrincipled'); bs.location = (200, 0); bs.inputs['Roughness'].default_value = 0.9
L.new(bt.outputs['Color'], bs.inputs['Base Color']); L.new(bs.outputs['BSDF'], out.inputs['Surface'])
bpy.data.images.remove(tile)
bpy.ops.wm.save_mainfile()
