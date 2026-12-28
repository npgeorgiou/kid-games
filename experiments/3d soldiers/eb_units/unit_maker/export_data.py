#!/usr/bin/env python3
"""Turns the user's Blender file into unit_data.json for the unit maker (and later the game).

Usage: export_data.py units.blend     (Python with bpy)

1. Bones: rest matrices; the base body with its bone weights.
2. Objects: every mesh from the mod (tools/accessories) attached to a bone, its points in the rest pose; the user's own pieces stay in the file only, so object = bone pose x inverse rest x points.
3. Clips: per track, every bone's turn and the pelvis' move, sampled 20 times a second (the clips' own rate),
   without the base pose that the mod's files have as first key.
4. Colours: one per triangle, from the file's own materials; Blender's standard light grey where there is none. A body material
   whose colour comes from a picture gives white, and the body carries that picture and its UVs (one pair per triangle corner).
   Pieces with a "second" face attribute (helmets, quivers) list the triangles that take the faction's second colour.
5. Normals: Blender's own, for every triangle corner (shade smooth, for the body too).
6. Shields: each in a place of its own, upright and seen from outside, with its outer side (where each corner lies on it: 0,0 = middle, up = +, in heights of the shield,
   so the page can paint any two colours and symbol on it) and its inner side; and how each type holds one in each of its clips (holds).
7. Javelins: the middle of the length and the way the head points.
"""
import base64, json, os, sys, zlib
import bpy
import cv2
import numpy as np
from scipy.interpolate import LinearNDInterpolator
from mathutils import Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools", "accessories"))
from shape import tip
RATE = 20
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
    out = {"faces": [i for x in t for i in x.vertices], "colours": [colour(ob, x.material_index) for x in t],
           "normals": base64.b64encode(np.array(normals, np.int8).tobytes()).decode()}
    if "second" in ob.data.attributes:                                            # painted in the faction's colours: these triangles in the second
        a = ob.data.attributes["second"].data; out["second"] = [k for k, x in enumerate(t) if a[x.polygon_index].value]
    return out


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
    if ob.type != "MESH" or ob.parent is not arm or ob.parent_type != "BONE" or "eb_models" not in ob:
        continue
    b = arm.data.bones[ob.parent_bone]
    rest = b.matrix_local @ Matrix.Translation((0, b.length, 0)) @ ob.matrix_parent_inverse @ ob.matrix_basis
    kind = ob["kind"]
    types_of = ob["types"].split(", ") if "types" in ob else []
    slot = SLOT.get(kind) or ("shield" if "shield" in kind else "weapon")
    home = ob.users_collection[0].name
    home = TYPE_COLLECTION.get(home, home)
    data["objects"].append({"name": ob.name, "kind": kind, "slot": slot, "bone": index[ob.parent_bone], "types": types_of or [home] * (home in types),
                            "cultures": ob["cultures"].split(", ") if "cultures" in ob else [], "units": ob.get("units", ""),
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


def shield(o, ob):
    """The shield in a place of its own (x right, y up, z out, the origin in the middle of its inner side), since every type holds it its own way (holds):
    adds o["face"] (two numbers per triangle corner, None off the outer side and its boss), o["inner"] (the triangles of the inner side), o["wide"] (width : height), o["high"] (m),
    o["look"], o["back"], o["backed"] and o["strap"] (on the forearm, or gripped in the hand)."""
    middle, *axes = np.array(ob["frame"]).reshape(4, 3)
    M = np.array(axes)
    P = (np.array(o["points"]).reshape(-1, 3) - middle) @ M.T
    N = np.frombuffer(base64.b64decode(o["normals"]), np.int8).reshape(-1, 3) @ M.T
    side = np.array([ob.data.attributes["side"].data[t.polygon_index].value for t in ob.data.loop_triangles])
    F = np.array(o["faces"]).reshape(-1, 3)
    # a domed board bends back towards the arm: it moves out until the fist, which holds it below its middle, is behind it too
    inner = P[np.unique(F[side == -1])]
    low = LinearNDInterpolator(inner[:, :2], inner[:, 2])([[x, -min(GRIP, .4 * np.ptp(inner[:, 1]))] for x in (-.08, 0, .08)])
    deep = max(0., -float(np.nanmin(low)))
    P[:, 2] += deep
    edge = P[np.unique(F[abs(side) == 1])]
    lo, hi = edge.min(0), edge.max(0)
    flat = (P[F][:, :, :2] - (lo + hi)[:2] / 2) / (hi - lo)[1]
    o["points"], o["normals"] = P.round(4).ravel().tolist(), base64.b64encode(np.clip(N.round(), -127, 127).astype(np.int8).tobytes()).decode()
    o["face"] = [x for t, s in zip(flat.round(3).tolist(), side) for q in t for x in (q if s > 0 else (None, None))]
    o["inner"], o["wide"], o["high"] = np.nonzero(side == -1)[0].tolist(), round(float((hi - lo)[0] / (hi - lo)[1]), 3), round(float((hi - lo)[1]), 3)
    o["look"], o["back"], o["backed"], o["strap"] = [1, 0, 0, 0, 1, 0, 0, 0, 1], [0, 0, round(deep, 4), 0, 1, 0], True, "arm" if o["kind"] in ("round shield", "small shield") else "hand"


LEAN = np.tan(np.radians(22))     # how far a shield at the soldier's side leans, its bottom back (his Caturiges shield while walking: 19 degrees; the photo of the marching Celts)
FIST = .13                        # from the middle of the hand to the shield's inner side (m): half his fist and a little
GRIP = .32                        # how far below the shield's middle the fist can be (m): the lift of the shields and the length of the fist
STRAPPED = ("pikeman", "two_hander", "archer")     # their left hand holds the weapon: every shield is on the forearm


def holds():
    """How each type holds a shield in each of its clips, on the hand and on the forearm: a turn (x y z w) and a place fixed to that bone, and the room above it.
    1. The shield looks away from the chest, level: from the chest to the hand (or the middle of the forearm).
    2. Its long axis is upright; the more it hangs at the side, the more its bottom goes back (LEAN): bottom back on the march, bottom down in front of the enemy.
    3. That is its mean over the clip (orthogonal Procrustes fit); within the clip it moves with the arm. Room: from its middle up to the neck, at the lowest quarter of the clip (when hit, the lowest tenth)."""
    n = len(bones)
    T, V = np.array(turns).reshape(-1, n, 4), np.array(moves)
    rest = np.array([b.matrix_local for b in bones])
    inv = np.linalg.inv(rest)
    out = {}
    def world(first, frames):
        x, y, z, w = np.moveaxis(T[first:first + frames] / np.linalg.norm(T[first:first + frames], axis=2, keepdims=True), 2, 0)
        L = np.zeros((frames, n, 4, 4))
        L[..., :3, :3] = np.moveaxis(np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                                               [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]), (0, 1), (2, 3))
        L[..., 3, 3] = 1
        L[:, 0, :3, 3] = V[first:first + frames]
        P = np.zeros_like(L)
        for i, b in enumerate(bones):
            P[:, i] = (P[:, index[b.parent.name]] @ inv[index[b.parent.name]] if b.parent else np.eye(4)) @ rest[i] @ L[:, i]
        return P
    elbow, hand = index["bone_Lelbow"], index["bone_Lhand"]
    for t in types:
        out[t] = {}
        for c in data["clips"][t]:
            P = world(c["start"], c["frames"])
            chest, neck = P[:, index["bone_torso"], :3, 3], P[:, index["bone_head"], 2, 3]
            h = out[t][c["name"]] = {}
            for strap, bone, at in (("hand", hand, rest[hand][:3, 3]), ("arm", elbow, (rest[elbow] + rest[hand])[:3, 3] / 2)):
                S = P[:, bone] @ inv[bone]                                            # what the bone does to a point given in the rest pose
                place = S[:, :3, :3] @ at + S[:, :3, 3]
                z = ((place - chest) * [1, 1, 0]).mean(0)
                z /= np.linalg.norm(z)
                y = np.array([0, 0, 1]) + LEAN * (np.array([0, 1, 0]) - z * z[1])
                y /= np.linalg.norm(y)
                u, _, v = np.linalg.svd(np.einsum("fji,jk->ik", S[:, :3, :3], np.stack([np.cross(y, z), y, z], 1)))
                H = u @ np.diag([1, 1, np.linalg.det(u @ v)]) @ v
                p = at + H[:, 2] * (max(0, H[:, 2] @ (rest[hand][:3, 3] - at)) + FIST)     # the fist stays behind the board, on the forearm too
                q = Matrix(H.tolist()).to_quaternion()
                room = float(np.percentile(neck - (S[:, :3, :3] @ p + S[:, :3, 3])[:, 2], 10 if c["name"].startswith(("react", "knockback")) else 25))
                h[strap] = [round(float(x), 4) for x in (q.x, q.y, q.z, q.w, *p, room)]
        for name in out[t]:
            if name.startswith("die"):
                out[t][name] = out[t]["ready"]                                        # who falls keeps the hold he fought with
    return out


def shaft(o):
    """Adds o["shaft"]: the middle of a javelin's length and the way its head points."""
    P = np.array(o["points"]).reshape(-1, 3)
    a = np.linalg.svd(P - P.mean(0), full_matrices=False)[2][0]
    a = a * tip(P, a)
    t = (P - P.mean(0)) @ a
    o["shaft"] = [round(float(x), 4) for x in (*(P.mean(0) + a * (t.max() + t.min()) / 2), *a)]


for o in data["objects"]:
    if "frame" in bpy.data.objects[o["name"]]:
        o["types"] = types                                                            # every type can carry every shield
        shield(o, bpy.data.objects[o["name"]])
    if o["kind"] == "javelin":
        shaft(o)
data["holds"], data["strapped"] = holds(), STRAPPED
data["palette"] = palette
data["symbols"] = json.load(open(os.path.join(HERE, "..", "source", "symbols", "symbols.json"), encoding="utf-8"))
data["factions"] = json.load(open(os.path.join(HERE, "unit_factions.json"), encoding="utf-8"))     # each unit's factions, from tools/accessories/units.py
data["renamed"] = json.load(open(os.path.join(HERE, "renamed.json"), encoding="utf-8"))      # names in units saved with an earlier file
data["turns"] = pack(np.round(np.clip(turns, -1, 1) * 32767), np.int16)
data["moves"] = pack(np.array(moves), np.float32)
json.dump(data, open(os.path.join(HERE, "unit_data.json"), "w"), ensure_ascii=False, separators=(",", ":"))
spread = np.ptp(np.array(turns).reshape(len(moves), -1), axis=0).max()
assert spread > .5, "the clips do not move the skeleton"
print("types", types, "objects", len(data["objects"]), "clips", sum(map(len, data["clips"].values())), "frames", len(moves),
      "MB", round(os.path.getsize(os.path.join(HERE, "unit_data.json")) / 1e6, 2))
