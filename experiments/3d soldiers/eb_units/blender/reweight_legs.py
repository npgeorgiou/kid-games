"""Blender (run with: blender -b unit_original.blend -P reweight_legs.py -- out.blend).
Adds three edge loops per leg and replaces the leg weights with smooth hip/knee/ankle blends.
Pivots (bone heads): hip z=-0.22, knee -0.66, ankle -0.90."""
import sys, bpy, bmesh
out = sys.argv[sys.argv.index("--") + 1]
HIP, KNEE, ANK = -0.22, -0.66, -0.90


def smoothstep(z, centre, half):
    t = max(0.0, min(1.0, (centre + half - z) / (2 * half)))
    return t * t * (3 - 2 * t)


for name in ["Body_400", "NEW BODY.003"]:
    o = bpy.data.objects[name]; me = o.data
    assert not me.shape_keys, name
    bm = bmesh.new(); bm.from_mesh(me)
    for zc in (-0.60, -0.72, -0.84):
        geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
        bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, zc), plane_no=(0, 0, 1), dist=1e-5)
    bm.to_mesh(me); bm.free(); me.update()
    groups = {g.name: g for g in o.vertex_groups}
    for v in me.vertices:
        if v.co.z >= HIP:
            continue
        for g in list(v.groups):
            o.vertex_groups[g.group].remove([v.index])
        side = "R" if v.co.x >= 0 else "L"
        sh, sk, sa = smoothstep(v.co.z, HIP, 0.06), smoothstep(v.co.z, KNEE, 0.10), smoothstep(v.co.z, ANK, 0.06)
        weights = {f"bone_{side}Thigh": sh * (1 - sk), f"bone_{side}lowerleg": sk * (1 - sa),
                   f"bone_{side}foot": sk * sa, "bone_pelvis": 1 - sh}
        for bone, w in weights.items():
            if w > 1e-4:
                groups[bone].add([v.index], w, "REPLACE")
bpy.ops.wm.save_as_mainfile(filepath=out)
