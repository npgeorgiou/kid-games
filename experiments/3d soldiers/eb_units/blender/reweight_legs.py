"""Python + bpy: python reweight_legs.py -- units.blend   (rewrites the leg weights of BASE BODY.001 and saves the file).
Standard joint blending (linear blend skinning): a point follows the bone of its own leg part and blends only across a joint.
1. Pivots: the heads of each leg's thigh, lower leg and foot bones, read from the armature.
2. Leg points (weighted to leg bones only): lower leg against thigh by a smoothstep over the knee pivot; foot against lower leg
   by a smoothstep from the ankle pivot up to one blend width above it (the foot bone turns about its head at the sole).
3. Points that also carry hip or belly weights keep their weights."""
import sys, bpy
path = sys.argv[sys.argv.index("--") + 1]
HALF = 0.04                                                    # half the height of a joint's blend, metres


def smoothstep(z, centre):
    t = max(0.0, min(1.0, (centre + HALF - z) / (2 * HALF)))
    return t * t * (3 - 2 * t)


bpy.ops.wm.open_mainfile(filepath=path)
o = bpy.data.objects["BASE BODY.001"]; me = o.data; arm = o.modifiers["Armature"].object
to_body = o.matrix_world.inverted() @ arm.matrix_world
groups = {g.name: g for g in o.vertex_groups}
for side in "RL":
    thigh, lower, foot = f"bone_{side}Thigh", f"bone_{side}lowerleg", f"bone_{side}foot"
    knee = (to_body @ arm.data.bones[lower].head_local).z
    ankle = (to_body @ arm.data.bones[foot].head_local).z
    leg = {groups[n].index for n in (thigh, lower, foot)}
    for v in me.vertices:
        own = [g.group for g in v.groups if g.weight > 0]
        if not own or not set(own) <= leg:
            continue
        k, a = smoothstep(v.co.z, knee), smoothstep(v.co.z, ankle + HALF)
        for n in (thigh, lower, foot):
            groups[n].remove([v.index])
        for n, w in ((thigh, 1 - k), (lower, k * (1 - a)), (foot, k * a)):
            if w > 1e-4:
                groups[n].add([v.index], w, "REPLACE")
bpy.ops.wm.save_mainfile()
