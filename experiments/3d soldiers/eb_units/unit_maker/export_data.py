#!/usr/bin/env python3
"""Turns the user's Blender file into unit_data.json for the unit maker (and later the game).

Usage: export_data.py units.blend     (Python with bpy)

1. Bones: rest matrices; the base body with its bone weights.
2. Objects: every mesh attached to a bone, its points in the rest pose, so object = bone pose x inverse rest x points.
3. Clips: per track, every bone's turn and the pelvis' move, sampled 20 times a second (the clips' own rate).
"""
import base64, json, os, struct, sys, zlib
import bpy
import numpy as np
from mathutils import Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
RATE = 20
# the user's own objects have no kind; his names say what they are
OWN_KIND = {"SWORD": "sword", "kopis": "curved sword", "axe": "axe", "club": "club", "falx": "curved sword", "CLUB": "two-hander",
            "JAVELIN": "javelin", "spear": "spear", "SARISSA": "pike", "bow": "bow", "composite bow": "bow", "Shield": "curved shield",
            "square bended shield": "curved shield", "small square shield.001": "flat shield", "hoplite shield": "round shield",
            "SMALL ELBOW SHIELD": "small shield", "shield with javelins": "shield with javelins", "ShoulderPads": "shoulder armour",
            "SMURF HELMET": "helmet"}
SLOT = {"scabbard": "scabbard", "quiver": "quiver", "shoulder armour": "shoulders", "helmet": "helmet"}
TYPE_COLLECTION = {"javelinsman": "javelinman"}

pack = lambda a, t: base64.b64encode(zlib.compress(np.asarray(a, t).tobytes(), 9)).decode()

bpy.ops.wm.open_mainfile(filepath=sys.argv[1], use_scripts=False)
sc, arm, body = bpy.context.scene, bpy.data.objects["Armature"], bpy.data.objects["BASE BODY.001"]
bones = [b for b in arm.data.bones]                                    # parents come before children
index = {b.name: i for i, b in enumerate(bones)}
types = [t.name for t in arm.animation_data.nla_tracks]


def triangles(ob):
    ob.data.calc_loop_triangles()
    return [i for t in ob.data.loop_triangles for i in t.vertices]


weights = []
for v in body.data.vertices:
    g = sorted(((q.weight, index[body.vertex_groups[q.group].name]) for q in v.groups if body.vertex_groups[q.group].name in index), reverse=True)[:2]
    total = sum(w for w, _ in g)
    g += [(0, 0)] * (2 - len(g))
    weights += [[g[0][1], g[1][1], round(g[0][0] / total, 4)]]
data = {"rate": RATE, "types": types,
        "bones": [{"name": b.name, "parent": index[b.parent.name] if b.parent else -1, "rest": [round(x, 6) for r in b.matrix_local for x in r]} for b in bones],
        "body": {"points": [round(x, 4) for v in body.data.vertices for x in body.matrix_world @ v.co], "faces": triangles(body), "weights": weights},
        "objects": [], "clips": {}}

for ob in bpy.data.objects:
    if ob.type != "MESH" or ob.parent is not arm or ob.parent_type != "BONE":
        continue
    b = arm.data.bones[ob.parent_bone]
    rest = b.matrix_local @ Matrix.Translation((0, b.length, 0)) @ ob.matrix_parent_inverse @ ob.matrix_basis
    kind = ob.get("kind") or OWN_KIND.get(ob.name)
    if not kind:
        print("skipped, unknown kind:", ob.name)
        continue
    slot = SLOT.get(kind) or ("weapon" if ob.parent_bone == "bone_Rhand" else "left hand")
    home = ob.users_collection[0].name
    home = TYPE_COLLECTION.get(home, home)
    data["objects"].append({"name": ob.name, "kind": kind, "slot": slot, "bone": index[ob.parent_bone], "type": home if home in types else None,
                            "own": "eb_models" not in ob, "cultures": ob["cultures"].split(", ") if "cultures" in ob else [], "units": ob.get("units", ""),
                            "points": [round(x, 4) for v in ob.data.vertices for x in rest @ v.co], "faces": triangles(ob)})

step = sc.render.fps / RATE
turns, moves = [], []
for track in arm.animation_data.nla_tracks:
    clips = data["clips"][track.name] = []
    for s in track.strips:
        # read the clip's own curves; a bone without a curve stays in its rest pose
        curves = {(c.data_path, c.array_index): c for layer in s.action.layers for strip in layer.strips for bag in strip.channelbags for c in bag.fcurves}
        n = int(round((s.frame_end - s.frame_start) / step)) + 1
        clips.append({"name": s.name[len(track.name) + 5:], "start": len(moves), "frames": n})
        for k in range(n):
            f = min(s.action_frame_start + k * step / s.scale, s.action_frame_end)
            value = lambda bone, what, i, rest: curves[key].evaluate(f) if (key := (f'pose.bones["{bone}"].{what}', i)) in curves else rest
            for b in bones:
                w, x, y, z = (value(b.name, "rotation_quaternion", i, float(i == 0)) for i in range(4))
                turns.append([x, y, z, w])
            moves.append([value(bones[0].name, "location", i, 0.0) for i in range(3)])
data["turns"] = pack(np.round(np.clip(turns, -1, 1) * 32767), np.int16)
data["moves"] = pack(np.array(moves), np.float32)
json.dump(data, open(os.path.join(HERE, "unit_data.json"), "w"), ensure_ascii=False, separators=(",", ":"))
spread = np.ptp(np.array(turns).reshape(len(moves), -1), axis=0).max()
assert spread > .5, "the clips do not move the skeleton"
print("types", types, "objects", len(data["objects"]), "clips", sum(map(len, data["clips"].values())), "frames", len(moves),
      "MB", round(os.path.getsize(os.path.join(HERE, "unit_data.json")) / 1e6, 2))
