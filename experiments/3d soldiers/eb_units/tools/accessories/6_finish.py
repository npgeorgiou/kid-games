"""Step 6: finishes 5_build's file; running it twice changes nothing.

1. Every new object is named after the first four EB units that show it, numbered where names meet; one that is also in the file he has (ACC_PREV,
   if set: same kind, the nearest of them) and still shows the same units keeps its number from there, so his saved units still find it. New weapons become 10% bigger.
2. Every object except the bodies loses its materials, so Blender shows it in its standard light grey; everything gets shade smooth, sharp only
   where two faces turn their fronts opposite ways (helmets, whose faces 4_helmets.py winds alike, have no sharp edge at all). The mod's meshes are torn along their texture seams, so their points are joined first.
3. Every clip starts at its second key: the first one in the mod's files is the skeleton's base pose, not movement.
4. All objects are hidden, except one of each new kind on the body.
"""
import bpy, bmesh, os, re
from mathutils import Matrix, Vector

SIZE = 1.1
BODIES = ("BASE BODY.001", "NEW BODY.001")
HAND = {"bone_Rhand": Vector((.9718, -.0113, 1.1773)), "bone_Lhand": Vector((-.9635, -.0113, 1.1806))}   # the grip stays in the hand
WEAPONS = ("sword", "curved sword", "axe", "club", "two-hander", "javelin", "spear", "pike", "bow")
ON_SHOW = ("torc", "pteryges", "chest piece")


def wound_against(e, f, g):
    """Both faces run along the edge the same way: their fronts are on opposite sides."""
    run = lambda f: (lambda vs: vs[(vs.index(e.verts[0]) + 1) % len(vs)] == e.verts[1])(list(f.verts))
    return run(f) == run(g)


def shade_smooth(mesh, everywhere=False):
    bm = bmesh.new()
    bm.from_mesh(mesh)
    side = bm.faces.layers.int.get("side")                                              # a shield's edge meets its two sides sharply
    # points in the same place become one, except where that would make two faces lie on the same points (cards seen from both sides)
    place = {}
    for v in bm.verts:
        place.setdefault(tuple(round(x, 4) for x in v.co), []).append(v)
    first = {v: vs[0] for vs in place.values() for v in vs}
    seen, apart = {}, set()
    for f in bm.faces:
        key = frozenset(first[v] for v in f.verts)
        if len(key) < len(f.verts) or key in seen:
            apart.update(f.verts)
            apart.update(seen[key].verts if key in seen else ())
        seen.setdefault(key, f)
    bmesh.ops.weld_verts(bm, targetmap={v: t for v, t in first.items() if v is not t and v not in apart and t not in apart})
    # an edge where the two faces turn their fronts opposite ways (wound against each other, or folded back more than a right angle) stays sharp:
    # averaging there gives corner normals that face away from their triangle, and the piece shows dark patches
    for e in bm.edges:
        f = e.link_faces
        e.smooth = everywhere or not (side and len({f[side] for f in e.link_faces}) > 1) and not (len(f) == 2 and (f[0].normal.dot(f[1].normal) < 0 or wound_against(e, *f)))
    bm.to_mesh(mesh)
    bm.free()
    mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons))
    if "sharp_face" in mesh.attributes:
        mesh.attributes.remove(mesh.attributes["sharp_face"])


def piece(ob):
    """Where the middle of a finished piece is: tells pieces of the same units apart from build to build."""
    v = ob.data.vertices
    return Vector([sum(p.co[k] for p in v) / max(len(v), 1) for k in range(3)])


work, earlier = os.environ["ACC_WORK"], []
if os.environ.get("ACC_PREV"):
    bpy.ops.wm.open_mainfile(filepath=os.environ["ACC_PREV"], use_scripts=False)
    earlier = [(ob.name, piece(ob)) for ob in bpy.data.objects if ob.get("eb_models")]
bpy.ops.wm.open_mainfile(filepath=work + "/units.blend", use_scripts=False)
new = [ob for ob in bpy.data.objects if ob.get("eb_models")]
for ob in new:
    kind = ob["kind"]
    centre = HAND[ob.parent_bone] if kind in WEAPONS else None
    if centre and not ob.get("size"):
        c = ob.matrix_basis.inverted() @ centre
        ob.data.transform(Matrix.Translation(c) @ Matrix.Scale(SIZE, 4) @ Matrix.Translation(-c))
        ob["size"] = SIZE
for ob in bpy.data.objects:
    if ob.type != "MESH":
        continue
    if ob.name not in BODIES:
        ob.data.materials.clear()
    if ob.parent_type == "BONE" or ob.name in BODIES:
        shade_smooth(ob.data, ob.get("kind") == "helmet")
def plain(ob):
    units = ob["units"].split(", ")
    return " + ".join(units[:4]) + (f" + {len(units) - 4} more" if len(units) > 4 else "") + f" - {ob['what']}"


unnamed = [ob for ob in new if not ob.get("named")]
for ob in unnamed:                                                                  # first the names he already has
    middle, own = piece(ob), re.compile(re.escape(plain(ob)) + r"( \d+)?")
    name = min((((middle - m).length, n) for n, m in earlier if own.fullmatch(n) and n not in bpy.data.objects), default=(0, None))[1]
    if name:
        ob.name = ob.data.name = name
        ob["named"] = True
for ob in unnamed:
    if not ob.get("named"):
        name, n = plain(ob), 1
        while name in bpy.data.objects or any(name == n for n, _ in earlier):
            n += 1
            name = f"{plain(ob)} {n}"
        ob.name = ob.data.name = name
        ob["named"] = True
clips = 0
for track in bpy.data.objects["Armature"].animation_data.nla_tracks:
    for strip in track.strips:
        keys = next(c for layer in strip.action.layers for s in layer.strips for bag in s.channelbags for c in bag.fcurves).keyframe_points
        first, second = keys[0].co.x, keys[1].co.x
        if strip.action_frame_start < second - .01:
            start = strip.frame_start
            strip.action_frame_start = second
            strip.frame_end = start + (strip.action_frame_end - second) * strip.scale
            clips += 1
for kind in ON_SHOW:
    max((ob for ob in new if ob["kind"] == kind), key=lambda ob: ("muscle" in ob["what"], len(ob["units"]))).hide_set(False)
print("new objects", len(new), "clips without base pose", clips, "named", len({ob.name for ob in new}))
bpy.ops.wm.save_as_mainfile(filepath=work + "/units.blend", compress=True)
