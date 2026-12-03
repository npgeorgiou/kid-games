#!/usr/bin/env python3
"""Reads the Cozy Interiors + Builder pack (its two itch.io zips) and prints the game's data as JSON.
Usage: python3 tools/pack_data.py <cozy-interiors-models.zip> <cozy-interiors-godot-demo.zip> > data.json
Everything the game knows about the pack comes from here, read from the pack's own files:
  ci_catalog.json            items: placement, footprint, height, surfaces (tops and shelves)
  GLB/<Room>/*.glb           models (the closest level of detail)
  icons/<Room>/*.png         shelf pictures
  Palettes/*.png             the 4 colour themes
  Patterns/*.png, periods    pattern slices and their tile sizes (packed 4 x 4 into one picture)
  ci_defaults.gd             wall finish rows
  ci_builder_settings.gd     grid, snapping, wall heights, undo depth, ghost colours
  lighting/ci_light_*.tres   Day, Evening and Night
  ci_lighting_controller.gd  shadow lamps per room, point light dimming
  scenes/**/*.tscn           the lights of every lamp
The models may not be given away on their own (pack licence), so this data is kept only inside the built game."""
import base64, io, json, re, sys, zipfile
from PIL import Image

models_zip, godot_zip = zipfile.ZipFile(sys.argv[1]), zipfile.ZipFile(sys.argv[2])
def find(z, end): return next(n for n in z.namelist() if n.endswith(end))
def text(z, end): return z.read(find(z, end)).decode("utf-8")
def b64(z, name): return base64.b64encode(z.read(name)).decode()
glb = {n.split("/")[-1][:-4]: n for n in models_zip.namelist() if n.endswith(".glb") and "/GLB/" in n}
def model(id): return b64(models_zip, glb.get(id + "_LOD0") or glb[id])
def nums(s): return [float(x) for x in re.findall(r"-?\d+(?:\.\d+)?(?:e-?\d+)?", s)]
def arith(s):  # a Godot constant like "120 / 255.0": numbers and / only
    a, *rest = [float(x) for x in s.split("/")]
    for b in rest: a /= b
    return a
def color_const(s): return [arith(x) for x in s[s.index("(") + 1:s.rindex(")")].split(",")]

# items: everything but the room pieces and the ceiling items (the room has no ceiling, owner 3 Dec)
catalog = json.loads(text(godot_zip, "catalog/ci_catalog.json"))["entries"]
items = [{k: e[k] for k in ("id", "name", "room", "placement", "wall_backed", "footprint", "height", "surfaces")}
         for e in catalog if e["room"] != "Shell" and e["placement"] != "Ceiling"]

# lamps: the point light that fills the room and the spot light that casts the shadow, from each lamp's scene (Godot axes = glTF axes)
def node(scene, name):
    m = re.search(r'\[node name="%s"[^\]]*\]\n(.*?)(?=\n\[|\Z)' % name, scene, re.S)   # the node's own lines, up to the next [section]
    return dict(re.findall(r"^(\w+) = (.*)$", m.group(1), re.M)) if m else None
lamps = {}
for n in godot_zip.namelist():
    if not n.endswith(".tscn"): continue
    s = godot_zip.read(n).decode("utf-8")
    if "ci_lamp_light.gd" not in s: continue
    id = n.split("/")[-1][:-5]
    point, spot = node(s, "Light"), node(s, "Spot")
    def light(d, kind):
        t = nums(d["transform"].split("(", 1)[1]); out = {"p": t[9:12], "color": nums(d["light_color"])[:3], "energy": float(d.get("light_energy", 1)),
                                       "range": float(d.get(kind + "_range", 5)), "attenuation": float(d.get(kind + "_attenuation", 1))}   # Godot defaults
        # Godot writes a Transform3D's basis by rows, so the light's z axis is the third column; a spot shines along its -z
        if kind == "spot": out.update({"dir": [-t[2], -t[5], -t[8]], "angle": float(d.get("spot_angle", 45))})
        return out
    lamps[id] = {"point": light(point, "omni") if point else None, "spot": light(spot, "spot") if spot else None}
for e in items:
    if e["id"] in lamps: e["lamp"] = lamps[e["id"]]

# room pieces: walls, window, door, end caps, and the 2 m floor of every floor finish
settings = text(godot_zip, "ci_builder_settings.gd")
def const(name): return re.search(r"const %s\b[^=\n]*=\s*(.+)" % name, settings).group(1)
floor_finishes = re.findall(r'"(\w+)"', const("FLOOR_FINISHES"))
wall_finishes = re.findall(r'"(\w+)"', const("WALL_FINISHES"))
shell = ["Wall_1m", "Wall_2m", "Wall_Window_2m", "Wall_Door_1m", "Window_Casement", "Door_Panel", "Wall_EndCap", "Trim_Dado_2m", "Trim_Dado_1m"] + ["Floor_%s_2m" % f for f in floor_finishes]

defaults = text(godot_zip, "themes/ci_defaults.gd")
finish_rows = [nums(v) for v in re.findall(r"Vector4\(([^)]*)\)", defaults.split("const FINISHES")[1].split("= [")[1].split("]")[0])]
def color(c): r, g, b = [round(x * 255) for x in c[:3]]; return [r, g, b]  # sRGB 0..255

presets = {}
for name in ("day", "evening", "night"):
    t = dict(re.findall(r"^(\w+) = (.*)$", text(godot_zip, "lighting/ci_light_%s.tres" % name), re.M))
    presets[name.capitalize()] = {k: (color(nums(v)) if v.startswith("Color") else float(v)) for k, v in t.items()
                                  if k.startswith(("sun_", "ambient_", "sky_", "lamp_level"))}
controller = text(godot_zip, "lighting/ci_lighting_controller.gd")

# pattern slices packed 4 x 4, slice i at column i % 4, row i // 4 from the top
atlas = Image.new("L", (2048, 2048))
for i in range(16):
    atlas.paste(Image.open(io.BytesIO(models_zip.read(find(models_zip, "Patterns/CI_Pattern_%02d.png" % i)))).convert("L"), ((i % 4) * 512, (i // 4) * 512))
buf = io.BytesIO(); atlas.save(buf, "PNG", optimize=True)
periods = [float(l.split()[1]) for l in text(models_zip, "Patterns/periods.txt").splitlines() if l[:2].isdigit()]

json.dump({
    "items": items,
    "models": {**{e["id"]: model(e["id"]) for e in items}, **{"CI_Shell_" + s: model("CI_Shell_" + s) for s in shell}},
    "icons": {e["id"]: b64(godot_zip, find(godot_zip, "icons/%s/%s.png" % (e["room"], e["id"]))) for e in items},
    "themes": {n: b64(models_zip, find(models_zip, "Palettes/CI_Theme_%s.png" % n)) for n in ("Honey", "Sage", "Walnut", "Linen")},
    "patterns": base64.b64encode(buf.getvalue()).decode(), "periods": periods,
    "wallFinishes": wall_finishes, "floorFinishes": floor_finishes, "finishRows": finish_rows,
    "dadoFinishes": re.findall(r'"(\w+)"', const("DADO_FINISHES")),
    "builder": {k: float(nums(const(k))[0]) for k in ("GRID", "WALL_STEP", "FLUSH_DISTANCE", "EDGE_SNAP", "SURFACE_STEP", "SURFACE_TURN", "TURN",
                                                    "WALL_MIN", "WALL_MAX", "OPENING_MARGIN", "UNDO_STEPS")}
               | {"GHOST_VALID": color_const(const("GHOST_VALID")), "GHOST_BLOCKED": color_const(const("GHOST_BLOCKED"))},
    "presets": presets,
    "shadowLamps": int(nums(re.search(r"const MAX_SHADOW_LAMPS\b[^=\n]*=\s*(.+)", controller).group(1))[0]),
    "pointDim": nums(re.search(r"const POINT_DIM\b[^=\n]*=\s*(.+)", controller).group(1))[0],
}, sys.stdout, separators=(",", ":"))
