#!/usr/bin/env python3
"""Turns the user's Blender file into unit_data.json for the unit maker (and later the game).

Usage: export_data.py units.blend [body]     (Python with bpy)     body: only the base body is taken from the file, the rest of unit_data.json stays

1. Bones: rest matrices; the base body with its bone weights.
2. Objects: every mesh from the mod (tools/accessories) attached to a bone, its points in the rest pose; the user's own pieces stay in the file only, so object = bone pose x inverse rest x points.
3. Clips: per track, every bone's turn and the pelvis' move, sampled 20 times a second (the clips' own rate),
   without the base pose that the mod's files have as first key.
4. Colours: one per triangle, from the file's own materials; Blender's standard light grey where there is none. A body material
   whose colour comes from a picture gives white, and the body carries that picture and its UVs (one pair per triangle corner).
   Pieces with a "second" face attribute (helmets, quivers) list the triangles that take the faction's second colour.
5. Normals: Blender's own, for every triangle corner (shade smooth, for the body too).
6. Shields: each in a place of its own, upright and seen from outside, with its outer side (where each corner lies on it: 0,0 = middle, up = +, in heights of the shield,
   so the page can paint any two colours and symbol on it) and its inner side; and how each type holds one on the march and in the fight (holds).
7. Javelins: the middle of the length and the way the head points.
"""
import base64, json, os, re, sys, zlib
import bpy
import cv2
import numpy as np
from scipy.interpolate import LinearNDInterpolator
from mathutils import Matrix, Quaternion, Vector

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
if sys.argv[2:] == ["body"]:
    now = json.load(open(os.path.join(HERE, "unit_data.json"), encoding="utf-8"))
    assert now["bones"] == data["bones"], "this file's skeleton is another one"
    json.dump({**now, "body": data["body"]}, open(os.path.join(HERE, "unit_data.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    sys.exit()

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


FIGHTS, MARCHES = re.compile(r"(ready|attack|charge|react|knock|step|shuffle|advance|retreat|die)"), re.compile(r"(stand|idle|walk|run)(?!.*(ready|attack|charge))")


def world(first, frames):
    """Where every bone is in these moments (moments x bones x 4 x 4)."""
    n, rest = len(bones), np.array([b.matrix_local for b in bones])
    inv = np.linalg.inv(rest)
    T, V = np.array(turns[first * n:(first + frames) * n]).reshape(-1, n, 4), np.array(moves[first:first + frames])
    x, y, z, w = np.moveaxis(T / np.linalg.norm(T, axis=2, keepdims=True), 2, 0)
    L = np.zeros((frames, n, 4, 4))
    L[..., :3, :3] = np.moveaxis(np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                                           [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]), (0, 1), (2, 3))
    L[..., 3, 3] = 1
    L[:, 0, :3, 3] = V
    P = np.zeros_like(L)
    for i, b in enumerate(bones):
        P[:, i] = (P[:, index[b.parent.name]] @ inv[index[b.parent.name]] if b.parent else np.eye(4)) @ rest[i] @ L[:, i]
    return P


def draw_in(kind, like):
    """The left arm of one type held as near to the body as another's, for types that stand alike but for that arm (the axeman's hand is 21 cm further out than the swordsman's).
    1. The turn at the shoulder that brings the hand, in ready, to where the other type has his; the arm keeps its length.
    2. The same turn in every moment of the fight, so every movement stays as it was; none on the march.
    3. In a clip that leads from the one to the other (stand_to_ready) it comes or goes evenly."""
    ready = lambda t: next(c for c in data["clips"][t] if c["name"] == "ready")
    A, B = (world(ready(t)["start"], ready(t)["frames"]).mean(0) for t in (kind, like))
    shoulder, hand, chest = index["bone_Lupperarm"], index["bone_Lhand"], bones[index["bone_Lupperarm"]].parent
    at = lambda M, i: Vector(M[i][:3, 3])
    body = index[chest.name]
    turn = (at(A, hand) - at(A, shoulder)).rotation_difference(at(A, body) + at(B, hand) - at(B, body) - at(A, shoulder))
    trunk = Matrix(A[body][:3, :3].tolist()).to_quaternion()
    joint = (chest.matrix_local.inverted() @ bones[shoulder].matrix_local).to_quaternion()
    turn = joint.inverted() @ trunk.inverted() @ turn @ trunk @ joint                  # seen from the shoulder's own rest place
    fights = lambda name: float(bool(FIGHTS.match(name)) or not MARCHES.match(name) and "attack" in name)
    for c in data["clips"][kind]:
        ends = c["name"].split("_to_") if "_to_" in c["name"] else [c["name"]] * 2
        for k in range(c["frames"]):
            share = np.interp(k, (0, max(c["frames"] - 1, 1)), [fights(e) for e in ends])
            i = (c["start"] + k) * len(bones) + shoulder
            x, y, z, w = turns[i]
            q = Quaternion().slerp(turn, share) @ Quaternion((w, x, y, z))
            if k and np.dot((q.x, q.y, q.z, q.w), turns[i - len(bones)]) < 0:
                q.negate()
            turns[i] = [q.x, q.y, q.z, q.w]


draw_in("axeman", "swordsman")


def shield(o, ob):
    """The shield in a place of its own (x right, y up, z out, the origin in the middle of its inner side), since every type holds it its own way (holds):
    adds o["face"] (two numbers per triangle corner, None off the outer side and its boss), o["inner"] and o["edge"] (the triangles of the inner side and of the edge), o["wide"] (width : height), o["high"] (m),
    o["look"], o["back"] and o["backed"]."""
    middle, *axes = np.array(ob["frame"]).reshape(4, 3)
    M = np.array(axes)
    P = (np.array(o["points"]).reshape(-1, 3) - middle) @ M.T
    N = np.frombuffer(base64.b64decode(o["normals"]), np.int8).reshape(-1, 3) @ M.T
    side = np.array([ob.data.attributes["side"].data[t.polygon_index].value for t in ob.data.loop_triangles])
    F = np.array(o["faces"]).reshape(-1, 3)
    edge = P[np.unique(F[abs(side) == 1])]
    lo, hi = edge.min(0), edge.max(0)
    flat = (P[F][:, :, :2] - (lo + hi)[:2] / 2) / (hi - lo)[1]
    o["points"], o["normals"] = P.round(4).ravel().tolist(), base64.b64encode(np.clip(N.round(), -127, 127).astype(np.int8).tobytes()).decode()
    o["face"] = [x for t, s in zip(flat.round(3).tolist(), side) for q in t for x in (q if s in (1, 2) else (None, None))]
    o["inner"], o["edge"], o["wide"], o["high"] = np.nonzero(side == -1)[0].tolist(), np.nonzero(side == 3)[0].tolist(), round(float((hi - lo)[0] / (hi - lo)[1]), 3), round(float((hi - lo)[1]), 3)
    o["look"], o["back"], o["backed"] = [1, 0, 0, 0, 1, 0, 0, 0, 1], [0, 0, 0, 0, 1, 0], True


LEAN = np.tan(np.radians(22))     # how far a shield at the soldier's side leans, its bottom back (his Caturiges shield while walking: 19 degrees; the photo of the marching Celts)
LIFTED = ("swordsman", "spearman", "axeman", "javelinman")
LIFT = .53 * max(data["body"]["points"][2::3]) - bones[1].matrix_local[2][3]
GROUND, CLOSE = .1, .008          # a shield's lower end above the ground; the fist's skin behind its outer side (m)
# The bone that carries whatever shield the type is given: the one that most of the mod's units of that type have theirs on (hand : forearm, by first weapon):
# javelinman 129 : 5, spearman 29 : 20, swordsman 10 : 5, axeman 16 : 6 (first and second weapon), pikeman 0 : 13, archer 1 : 3, two_hander 0 : 2
FOREARM = ("pikeman", "two_hander", "archer")


def holds():
    """How each type holds a shield, whichever it is, on the march and in the fight (stance: which of the two a clip is): its bone (the hand, or the forearm: then at its middle),
    a turn (x y z w) and a place fixed to that bone, the same in every clip of the stance, so the shield moves with the arm and never along it.
    1. The fight: when he waits in ready, the shield stands upright and looks straight ahead. Every other clip of the fight keeps that turn on the arm.
    2. The march: it looks away from the chest, level, its long axis upright; the more it hangs at the side, the more its bottom goes back (LEAN).
    3. The turn is the one that comes nearest to that over the clips it is made for: ready, or all of the march, stand, walk and run 30 times (orthogonal Procrustes fit).
    Room and low: how much there is from its middle up to the neck where he stands, walks or is ready (the least of them), and how high its middle is where the arm hangs
    lowest. fists: where the fist's skin is, seen from the shield's middle, in the clips he fights and marches with; bodies: the same for his whole body, in ready, stand, walk and run."""
    rest = np.array([b.matrix_local for b in bones])
    inv = np.linalg.inv(rest)
    out = {}
    box = np.array(data["body"]["points"]).reshape(-1, 3)[[i for i, w in enumerate(weights) if w[0] == index["bone_Lhand"] and w[2] > .5]]
    skin = np.concatenate([box, (box[:, None] + box[None]).reshape(-1, 3) / 2])       # the fist's corners, and points on its faces between them
    body, first, share = np.array(data["body"]["points"]).reshape(-1, 3), np.array([[w[0] for w in weights], [w[1] for w in weights]]), np.array([w[2] for w in weights])[:, None]
    elbow, hand = index["bone_Lelbow"], index["bone_Lhand"]
    for t in types:
        seen = {c["name"]: world(c["start"], c["frames"]) for c in data["clips"][t]}
        stance = {name: "fight" if FIGHTS.match(name) else "march" if MARCHES.match(name) else None for name in seen}
        bone, at = (elbow, (rest[elbow] + rest[hand])[:3, 3] / 2) if t in FOREARM else (hand, rest[hand][:3, 3])
        fits, places = {}, {}
        for name, P in seen.items():
            S = P[:, bone] @ inv[bone]                                                # what the bone does to a point given in the rest pose
            places[name] = S[:, :3, :3] @ at + S[:, :3, 3]
            y, z = np.array([0, 0, 1]), np.array([0, 1, 0])
            if stance[name] != "fight":
                z = ((places[name] - P[:, index["bone_torso"], :3, 3]) * [1, 1, 0]).mean(0)
                z /= np.linalg.norm(z)
                y = y + LEAN * (np.array([0, 1, 0]) - z * z[1])
                y /= np.linalg.norm(y)
            fits[name] = np.einsum("fji,jk->ik", S[:, :3, :3], np.stack([np.cross(y, z), y, z], 1)) / len(S)
        hold = {}
        for way, fit in (("march", sum(fits[n] * (30 if n in ("stand", "walk", "run") else 1) for n in seen if stance[n] == "march")), ("fight", fits["ready"])):
            u, _, v = np.linalg.svd(fit)
            hold[way] = u @ np.diag([1, 1, np.linalg.det(u @ v)]) @ v
        for name in seen:                                                             # taunts and cheers: the hold that suits them better
            stance[name] = stance[name] or max(hold, key=lambda way: np.sum(hold[way] * fits[name]))
        steady = ("stand", "walk", "ready")
        out[t] = {"bone": bone, "stance": stance,
                  "room": round(float(min((seen[n][:, index["bone_head"], 2, 3] - places[n][:, 2]).mean() for n in steady)), 3),
                  "low": round(float(min(places[n][:, 2].mean() for n in steady)), 3)}
        for way, H in hold.items():
            q = Matrix(H.tolist()).to_quaternion()
            out[t][way] = [round(float(x), 4) for x in (q.x, q.y, q.z, q.w, *at)]
            P = np.concatenate([seen[n][::5] for n in seen if stance[n] == way and re.match("stand$|walk$|run$|ready$|charge$|attack", n)])
            M = np.linalg.inv(P[:, bone] @ inv[bone]) @ (P[:, hand] @ inv[hand])       # the hand as the shield's bone sees it
            fists[t, way] = ((np.einsum("fij,vj->fvi", M[:, :3, :3], skin) + M[:, None, :3, 3]) - at) @ H
            P = np.concatenate([seen[n][::5] for n in (("ready",) if way == "fight" else ("stand", "walk", "run")) if n in seen])
            M = np.linalg.inv(P[:, bone] @ inv[bone])[:, None] @ (P @ inv)            # the whole body, where he waits or marches
            part = lambda k: np.einsum("fvij,vj->fvi", M[:, first[k]][..., :3, :3], body) + M[:, first[k]][..., :3, 3]
            bodies[t, way] = (part(0) * share + part(1) * (1 - share) - at) @ H
    return out


def hang(o):
    """Adds o["hang"]: per type, how high the shield sits on the arm and, on the march and in the fight, how far out from it its inner side is.
    1. Lift: the soldier types that fight with a shield carry it that much higher than the mod does (this body's legs are short: 0.530 x body height, where a human's hips are
       (Drillis and Contini), less its own hips), at most with its top at the neck, at least GROUND above the ground.
    2. Out: as near as can be: the fist may be inside the board, but its skin stays just behind the outer side at every moment, and so does the rest of him.
       A fist that holds the weapon (FOREARM) is free of the board: it stays behind the inner side."""
    P, F = np.array(o["points"]).reshape(-1, 3), np.array(o["faces"]).reshape(-1, 3)
    outer = P[np.unique(F[[k for k in range(len(F)) if o["face"][6 * k] is not None]])]
    inner = P[np.unique(F[o["inner"]])]
    surface, inside, half = LinearNDInterpolator(outer[:, :2], outer[:, 2]), LinearNDInterpolator(inner[:, :2], inner[:, 2]), o["high"] / 2
    o["hang"] = {}
    for t in types:
        h = data["holds"][t]
        lift = max(half + GROUND - h["low"], min(LIFT if t in LIFTED else 0, h["room"] - half))
        out = []
        for way in ("march", "fight"):
            over = [X[:, :, 2] - side(X[:, :, 0], X[:, :, 1] - lift) for X, side in ((fists[t, way], inside if t in FOREARM else surface), (bodies[t, way], surface))]     # how far the skin would stand out of that side
            over = np.concatenate([np.where(np.isnan(x), -1, x).max(1) for x in over])
            out.append(max(-float(outer[:, 2].max()), float(over.max()) + CLOSE))   # never past the arm itself
        o["hang"][t] = [round(x, 3) for x in (lift, *out)]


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
fists, bodies = {}, {}                                                                         # (type, stance): the fist's skin in the shield's directions, moment by moment
data["holds"] = holds()
for o in data["objects"]:
    if "high" in o:
        hang(o)
data["raise"] = {t: round(LIFT, 3) if t in LIFTED else 0 for t in types}                # the standards are carried higher too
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
