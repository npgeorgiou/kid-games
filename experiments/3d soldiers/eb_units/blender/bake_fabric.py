"""Python + bpy: python bake_fabric.py -- units.blend fabric_tile.png  (writes fabric_body.png beside the blend, saves it)."""
# Seam-free fabric: the tileable fabric is projected in 3D on the body at rest (box projection), then baked into the body's own
# UV layout; every texel takes its colour from its 3D point, so both sides of each UV seam get the same colour.
import bpy, bmesh, sys
TILE_M = 0.50          # fabric tile size on the body, metres
RES = 2048
bpy.ops.wm.open_mainfile(filepath=sys.argv[sys.argv.index("--")+1])
o = bpy.data.objects['BASE BODY.001']; me = o.data
bm=bmesh.new(); bm.from_mesh(me); area=sum(f.calc_area() for f in bm.faces); bm.free()
print("area m2", round(area,3), "baked px/m", round(RES*0.75**0.5/area**0.5*1,0) if area else 0, "tile px/m", round(740/TILE_M))
for ob in bpy.context.view_layer.objects: ob.select_set(False)
o.hide_set(False); o.hide_viewport=False; o.select_set(True); bpy.context.view_layer.objects.active = o
uv = me.uv_layers.new(name="Fabric"); me.uv_layers.active = uv
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=0.02, area_weight=0.0, correct_aspect=True, scale_to_bounds=False)
bpy.ops.object.mode_set(mode='OBJECT')
tile = bpy.data.images.load(sys.argv[sys.argv.index("--")+2]); tile.name="fabric_tile"
baked = bpy.data.images.new("fabric_body", RES, RES, alpha=False)
mat = bpy.data.materials.new("fabric"); mat.use_nodes=True; nt=mat.node_tree; N=nt.nodes; L=nt.links
for n in list(N): N.remove(n)
out=N.new('ShaderNodeOutputMaterial'); out.location=(600,0)
# bake setup: object coords -> box-projected tile -> emission
tc=N.new('ShaderNodeTexCoord'); tc.location=(-800,300)
mp=N.new('ShaderNodeMapping'); mp.location=(-600,300); mp.inputs['Scale'].default_value=(1/TILE_M,)*3
tt=N.new('ShaderNodeTexImage'); tt.location=(-400,300); tt.image=tile; tt.projection='BOX'; tt.projection_blend=0.25
em=N.new('ShaderNodeEmission'); em.location=(0,300)
L.new(tc.outputs['Object'],mp.inputs['Vector']); L.new(mp.outputs['Vector'],tt.inputs['Vector']); L.new(tt.outputs['Color'],em.inputs['Color'])
L.new(em.outputs['Emission'],out.inputs['Surface'])
# target
uvn=N.new('ShaderNodeUVMap'); uvn.location=(-400,-200); uvn.uv_map="Fabric"
bt=N.new('ShaderNodeTexImage'); bt.location=(-200,-200); bt.image=baked
L.new(uvn.outputs['UV'],bt.inputs['Vector'])
N.active=bt
me.materials.clear(); me.materials.append(mat)
for p in me.polygons: p.material_index=0
arm=[m for m in o.modifiers if m.type=='ARMATURE']
for m in arm: m.show_render=False; m.show_viewport=False
sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=1
sc.render.bake.margin=16; sc.render.bake.margin_type='EXTEND'
bpy.ops.object.bake(type='EMIT')
for m in arm: m.show_render=True; m.show_viewport=True
baked.filepath_raw=bpy.path.abspath("//fabric_body.png"); baked.file_format='PNG'; baked.save()
# final material: baked image on the Fabric UVs
for n in (tc,mp,tt,em): N.remove(n)
bs=N.new('ShaderNodeBsdfPrincipled'); bs.location=(200,0); bs.inputs['Roughness'].default_value=0.9
L.new(bt.outputs['Color'],bs.inputs['Base Color']); L.new(bs.outputs['BSDF'],out.inputs['Surface'])
bpy.data.images.remove(tile)
baked.filepath="//fabric_body.png"
bpy.ops.wm.save_mainfile()
print("ok")
