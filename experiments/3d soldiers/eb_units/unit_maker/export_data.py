#!/usr/bin/env python3
"""Turns the user's Blender file into unit_data.json for the unit maker (and later the game).

Usage: export_data.py units.blend     (Python with bpy)

1. Bones: rest matrices; the base body with its bone weights.
2. Objects: every mesh attached to a bone, its points in the rest pose, so object = bone pose x inverse rest x points.
3. Clips: per track, every bone's turn and the pelvis' move, sampled 20 times a second (the clips' own rate),
   without the base pose that the mod's files have as first key.
4. Colours: one per triangle, from the file's own materials; Blender's standard light grey where there is none. A body material
   whose colour comes from a picture gives white, and the body carries that picture and its UVs (one pair per triangle corner).
5. Normals: Blender's own, for every triangle corner (shade smooth, for the body too).
6. Shield faces: where each corner of a shield's outer side lies on its face, as seen from the front while its soldier stands
   (0,0 = middle, up = +, in heights of the shield), so the page can paint any two colours and symbol on it.
"""
import base64, json, os, sys, zlib
import bpy
import cv2
import numpy as np
from mathutils import Matrix, Quaternion

HERE = os.path.dirname(os.path.abspath(__file__))
RATE = 20
# the user's own objects have no kind; his names say what they are
OWN_KIND = {"SWORD": "sword", "kopis": "curved sword", "axe": "axe", "club": "club", "falx": "curved sword", "CLUB": "two-hander",
            "JAVELIN": "javelin", "spear": "spear", "SARISSA": "pike", "bow": "bow", "composite bow": "bow", "Shield": "curved shield",
            "square bended shield": "curved shield", "small square shield.001": "flat shield", "hoplite shield": "round shield",
            "SMALL ELBOW SHIELD": "small shield", "shield with javelins": "shield with javelins", "ShoulderPads": "shoulder armour",
            "SMURF HELMET": "helmet"}
SLOT = {"scabbard": "scabbard", "quiver": "quiver", "shoulder armour": "shoulders", "helmet": "helmet", "torc": "neck", "chest piece": "chest",
        "pteryges": "pteryges", "belt strap": "belt", "standard": "shield"}
TYPE_COLLECTION = {"javelinsman": "javelinman"}

pack = lambda a, t: base64.b64encode(zlib.compress(np.asarray(a, t).tobytes(), 9)).decode()

bpy.ops.wm.open_mainfile(filepath=sys.argv[1], use_scripts=False)
sc, arm, body = bpy.context.scene, bpy.data.objects["Armature"], bpy.data.objects["BASE BODY.001"]
bones = [b for b in arm.data.bones]                                    # parents come before children
index = {b.name: i for i, b in enumerate(bones)}
types = [t.name for t in arm.animation_data.nla_tracks]


palette = []


def colour(ob, slot):
    """Number of the material's colour in the palette (as the screen shows it, 0-255)."""
    mats = ob.data.materials
    m = mats[slot] if slot < len(mats) else None
    rgb = [.8] * 3
    for n in (m.node_tree.nodes if m and m.node_tree else []):
        plug = next((i for i in n.inputs if i.name in ("Color", "Base Color")), None)
        if n.type.startswith("BSDF") and plug:
            rgb = [1, 1, 1] if plug.is_linked else list(plug.default_value)[:3]
            if n.type == "BSDF_PRINCIPLED" and n.inputs["Metallic"].default_value > .5:
                rgb = [c * .22 for c in rgb]                             # rough metal shows as grey, not as its white base colour
    c = [round(255 * (12.92 * x if x < .0031308 else 1.055 * x ** (1 / 2.4) - .055)) for x in rgb]
    if c not in palette:
        palette.append(c)
    return palette.index(c)


def triangles(ob, place):
    ob.data.calc_loop_triangles()
    t, turn = ob.data.loop_triangles, place.to_3x3().inverted().transposed()
    normals = [round(v * 127) for x in t for i in x.loops for v in (turn @ ob.data.corner_normals[i].vector).normalized()]
    return {"faces": [i for x in t for i in x.vertices], "colours": [colour(ob, x.material_index) for x in t],
            "normals": base64.b64encode(np.array(normals, np.int8).tobytes()).decode()}


body.data.polygons.foreach_set("use_smooth", [True] * len(body.data.polygons))


def picture(ob):
    """The picture and UVs of the object's material colour, as a JPEG data address and a list of UV pairs per triangle corner."""
    m = ob.data.materials[0] if ob.data.materials else None
    image = next((n for n in (m.node_tree.nodes if m and m.node_tree else []) if n.type == "TEX_IMAGE" and n.outputs["Color"].is_linked), None)
    if not image:
        return {}
    plug = image.inputs["Vector"].links[0].from_node if image.inputs["Vector"].is_linked else None
    uv = ob.data.uv_layers[plug.uv_map if plug and plug.type == "UVMAP" and plug.uv_map else ob.data.uv_layers.active.name].data
    pic = cv2.imread(bpy.path.abspath(image.image.filepath))
    return {"uv": [round(x, 4) for t in ob.data.loop_triangles for i in t.loops for x in uv[i].uv],
            "picture": "data:image/jpeg;base64," + base64.b64encode(cv2.imencode(".jpg", pic, [cv2.IMWRITE_JPEG_QUALITY, 90])[1]).decode()}


weights = []
for v in body.data.vertices:
    g = sorted(((q.weight, index[body.vertex_groups[q.group].name]) for q in v.groups if body.vertex_groups[q.group].name in index), reverse=True)[:2]
    total = sum(w for w, _ in g)
    g += [(0, 0)] * (2 - len(g))
    weights += [[g[0][1], g[1][1], round(g[0][0] / total, 4)]]
data = {"rate": RATE, "types": types,
        "bones": [{"name": b.name, "parent": index[b.parent.name] if b.parent else -1, "rest": [round(x, 6) for r in b.matrix_local for x in r]} for b in bones],
        "body": {"points": [round(x, 4) for v in body.data.vertices for x in body.matrix_world @ v.co], **triangles(body, body.matrix_world), **picture(body), "weights": weights},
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
    types_of = ob["types"].split(", ") if "types" in ob else []
    slot = SLOT.get(kind) or ("shield" if "shield" in kind else "weapon")
    home = ob.users_collection[0].name
    home = TYPE_COLLECTION.get(home, home)
    data["objects"].append({"name": ob.name, "kind": kind, "slot": slot, "bone": index[ob.parent_bone], "types": types_of or [home] * (home in types),
                            "own": "eb_models" not in ob, "cultures": ob["cultures"].split(", ") if "cultures" in ob else [], "units": ob.get("units", ""),
                            "points": [round(x, 4) for v in ob.data.vertices for x in rest @ v.co], **triangles(ob, rest)})

step = sc.render.fps / RATE
turns, moves = [], []
for track in arm.animation_data.nla_tracks:
    clips = data["clips"][track.name] = []
    for s in track.strips:
        # read the clip's own curves; a bone without a curve stays in its rest pose
        curves = {(c.data_path, c.array_index): c for layer in s.action.layers for strip in layer.strips for bag in strip.channelbags for c in bag.fcurves}
        keys = next(iter(curves.values())).keyframe_points
        first = max(s.action_frame_start, keys[1].co.x)
        n = int(round((s.action_frame_end - first) / step)) + 1
        clips.append({"name": s.name[len(track.name) + 5:], "start": len(moves), "frames": n})
        for k in range(n):
            f = min(first + k * step, s.action_frame_end)
            value = lambda bone, what, i, rest: curves[key].evaluate(f) if (key := (f'pose.bones["{bone}"].{what}', i)) in curves else rest
            for b in bones:
                w, x, y, z = (value(b.name, "rotation_quaternion", i, float(i == 0)) for i in range(4))
                turns.append([x, y, z, w])
            moves.append([value(bones[0].name, "location", i, 0.0) for i in range(3)])


def shield_face(o):
    """Adds o["face"] (two numbers per triangle corner, None off the face), o["wide"] (width : height), o["look"] and o["backed"]."""
    P, F = np.array(o["points"]).reshape(-1, 3), np.array(o["faces"]).reshape(-1, 3)
    root = {}                                                             # loose parts, joined where points share a place
    find = lambda k: k if root.setdefault(k, k) == k else find(root[k])
    for t in F:
        a, b, c = (find(tuple(P[i].round(3))) for i in t)
        root[b] = a
        root[find(c)] = find(a)
    part = [find(tuple(P[t[0]].round(3))) for t in F]
    wood = np.zeros(len(F), bool)
    for k in set(part):                                                   # everything but the spare javelins
        mine = np.array([p == k for p in part])
        q = P[np.unique(F[mine])]
        long = np.sort(np.ptp((q - q.mean(0)) @ np.linalg.svd(q - q.mean(0), full_matrices=False)[2].T, axis=0))[::-1]
        wood |= mine & ~(long[0] > .7 and long[1] < .13)
    N = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]])
    area = np.linalg.norm(N, axis=1) + 1e-12
    n = np.linalg.eigh((N[wood] / area[wood, None]).T @ N[wood])[1][:, 2]
    middle = (P[F[wood]].mean(1) * area[wood, None]).sum(0) / area[wood].sum()
    # how it hangs while the soldier stands: the first moment of his type's stand clip
    clip = next(c for c in data["clips"][o["types"][0]] if c["name"] == "stand")
    pose = {}
    for i, b in enumerate(bones):
        x, y, z, w = turns[clip["start"] * len(bones) + i]
        local = b.parent.matrix_local.inverted() @ b.matrix_local if b.parent else b.matrix_local
        pose[i] = (pose[index[b.parent.name]] if b.parent else Matrix()) @ local @ Quaternion((w, x, y, z)).normalized().to_matrix().to_4x4()
    turn = np.array((pose[o["bone"]] @ bones[o["bone"]].matrix_local.inverted()).to_3x3())
    out, chest = turn @ n, np.array(pose[index["bone_torso"]].translation)
    place = np.array(pose[o["bone"]] @ bones[o["bone"]].matrix_local.inverted())
    if out @ ((place[:3, :3] @ middle + place[:3, 3] - chest) * [1, 1, 0]) < 0:       # the outer side looks away from the body
        n = -n
    up = turn.T @ [0, 0, 1]
    up = up - n * (up @ n)
    face = wood & (N @ n > .25 * area)
    corners = P[F[face]].reshape(-1, 3)
    a = np.cross(up, n)
    a, up = a / np.linalg.norm(a), up / np.linalg.norm(up)
    flat = np.stack([corners @ a, corners @ up], 1)
    (_, _), (w, h), tilt = cv2.minAreaRect(flat.astype(np.float32))
    square = cv2.contourArea(cv2.convexHull(flat.astype(np.float32))) > .92 * w * h
    if square or max(w, h) > 1.15 * min(w, h):                            # a long or square shield: along its own side, whichever end is up
        t = np.radians(tilt)
        sides = [np.array([np.cos(t), np.sin(t)]), np.array([-np.sin(t), np.cos(t)])]
        long = sides[int(h > w)] if max(w, h) > 1.15 * min(w, h) else max(sides, key=lambda v: abs(v[1]))
        long = long * np.sign(long[1] or 1)
        a, up = long[1] * a - long[0] * up, long[0] * a + long[1] * up
        flat = np.stack([corners @ a, corners @ up], 1)
    lo, hi = flat.min(0), flat.max(0)
    flat = (flat - (lo + hi) / 2) / (hi[1] - lo[1])
    all_corners = [None] * (6 * len(F))
    for k, t in enumerate(np.nonzero(face)[0]):
        all_corners[6 * t:6 * t + 6] = flat[3 * k:3 * k + 3].round(3).ravel().tolist()
    o["face"], o["wide"] = all_corners, round(float((hi[0] - lo[0]) / (hi[1] - lo[1])), 3)
    o["look"] = [round(float(x), 4) for v in (a, up, n) for x in v]              # right, up and outward: how to see it face-on
    o["backed"] = bool(area[face].sum() < .7 * area.sum())                        # it has a back of its own


for o in data["objects"]:
    if "shield" in o["kind"]:
        shield_face(o)
data["palette"] = palette
data["symbols"] = json.load(open(os.path.join(HERE, "..", "source", "symbols", "symbols.json"), encoding="utf-8"))
data["motifs"] = json.load(open(os.path.join(HERE, "..", "source", "symbols", "motifs.json"), encoding="utf-8"))
data["factions"] = json.load(open(os.path.join(HERE, "unit_factions.json"), encoding="utf-8"))     # each unit's factions, from tools/accessories/units.py
data["renamed"] = json.load(open(os.path.join(HERE, "renamed.json"), encoding="utf-8"))      # names in units saved with an earlier file
data["turns"] = pack(np.round(np.clip(turns, -1, 1) * 32767), np.int16)
data["moves"] = pack(np.array(moves), np.float32)
json.dump(data, open(os.path.join(HERE, "unit_data.json"), "w"), ensure_ascii=False, separators=(",", ":"))
spread = np.ptp(np.array(turns).reshape(len(moves), -1), axis=0).max()
assert spread > .5, "the clips do not move the skeleton"
print("types", types, "objects", len(data["objects"]), "clips", sum(map(len, data["clips"].values())), "frames", len(moves),
      "MB", round(os.path.getsize(os.path.join(HERE, "unit_data.json")) / 1e6, 2))
