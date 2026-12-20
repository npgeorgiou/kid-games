#!/usr/bin/env python3
"""Build the per-unit IWTE task files and clip folders from the Europa Barbarorum animation files.

Usage: make_unit_packs.py ANIM_ZIP_DIR DESCR_SKELETON OUT_DIR WIN_BASE

ANIM_ZIP_DIR  folder holding data/animations (unzipped source/chosen_EB_animations.zip)
DESCR_SKELETON  source/descr_skeleton.txt
OUT_DIR       folder to create (named "units animations to import")
WIN_BASE      where OUT_DIR sits on the user's PC, forward slashes, e.g.
              c:/users/w34088/desktop/units animations to import

Clip names: every clip is named "<NNN>_<label>.glb". The label is the skeleton slot (walk, attack_mid_centre_1, taunt_1 ...)
or, for the shared deaths, a fixed name (die_back_1 ...). NNN is the label's place in one list shared by all units, so
every unit lists its clips in the same order and the same label has the same number in every unit.

Model: 1. each unit type has a skeleton type (descr_skeleton) and an override folder (family).
       2. A clip is the family's file of that name if it has one, else the base file.
       3. Clips with identical content in one unit are kept once.
"""
import collections, hashlib, os, re, shutil, sys

ANIM_ROOT, DESCR, OUT, WIN_BASE = sys.argv[1:5]
Z = os.path.join(ANIM_ROOT, "data", "animations")

# unit -> (skeleton type, family override folder or None, charging death file)
UNITS = {
    "spearman":          ("fs_spearman",    "fs_o_f_spearman",   "SPM charging Death fbx.cas"),
    "pikeman":           ("fs_spearman",    "fs_thp_f_spearman", "SPM charging Death fbx.cas"),
    "swordsman":         ("fs_swordsman",   "fs_gladius",        "LIS Charging death.cas"),
    "axeman":            ("fs_swordsman",    "fs_1h_axeman",     "LIS Charging death.cas"),
    "two_hander":        ("fs_2handed",     "fs_2h_swordsman",   "2HS_05 Charging Death.cas"),
    "javelinman":        ("fs_javelinman",  "fs_pilum",          "LIJ 02 charge death.cas"),
    "archer":            ("fs_archer",      "fs_foot_archer",    "LID_Charge Death.cas"),
    "slinger":           ("fs_slinger",     None,                "LIS Charging death.cas"),
}
# Same files for every unit: the six normal deaths, then falling and trampled.
COMMON_DEATHS = [("DIE 01 dying Backwards2.cas", "die_back_1"), ("DIE 02_01 dying backwards.cas", "die_back_2"),
                 ("DIE Back right.cas", "die_back_right"), ("DIE 01 dying to his right.cas", "die_right"),
                 ("DIE Forwards.cas", "die_fwd_1"), ("DIE 02_03 stabbed dying forwards.cas", "die_fwd_2"),
                 ("Flailing Cycle.cas", "die_fall"), ("Flailing Cycle to land.cas", "die_fall_land"),
                 ("man_trampled_down_roll_from_front.CAS", "die_trampled")]
CELEBRATE = "LIS 74_06 celeb2.cas"   # base file for every unit
SKIPPED_SLOTS = ("testudo", "climb", "crew", "hide", "druid", "general_signal")
# clips removed because another clip of the same unit has the same rotations
UNIT_DROP = {"spearman": ("attack_mid_high_2", "react_feint_low"),
             "pikeman": ("attack_miss_ready", "attack_miss_hold", "attack_miss_release")}
# unit -> (unit whose taunts it plays, taunt labels or None for all)
TAUNTS_FROM = {"swordsman": ("axeman", None), "spearman": ("javelinman", ("taunt_2",))}


def parse_skeletons(path):
    types, cur = collections.OrderedDict(), None
    for line in open(path, encoding="latin-1"):
        code = line.split(";")[0].strip()
        if not code:
            continue
        word = code.split(None, 2)[0]
        if word == "type":
            cur = code.split()[1]; types[cur] = []
        elif word == "anim" and cur:
            m = re.match(r"(\S+)\s+(.+?\.cas)", code.split(None, 1)[1], re.I)
            if m:
                types[cur].append((m.group(1), os.path.basename(m.group(2).strip().replace("\\", "/"))))
    return types


by_name = collections.defaultdict(list)
for root, _, files in os.walk(Z):
    for f in files:
        by_name[f.lower()].append(os.path.join(root, f))


def rel(p):
    return os.path.relpath(p, Z).replace("\\", "/")


def find(name, family):
    """Family file, else the lis/ folder (idles 07-09), else the base file."""
    paths = by_name.get(name.lower(), [])
    for prefix in ((family + "/") if family else None, "lis/"):
        for p in paths:
            if prefix and rel(p).startswith(prefix):
                return p
    return next((p for p in paths if "/" not in rel(p)), paths[0] if paths else None)


def md5(p):
    return hashlib.md5(open(p, "rb").read()).hexdigest()


skeletons = parse_skeletons(DESCR)
shutil.rmtree(OUT, ignore_errors=True)
SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "source")


def numkey(label):
    return [int(t) if t.isdigit() else t for t in re.split(r"(\d+)", label)]


def plan(unit):
    """Ordered (label, file name) pairs of one unit, before removing copies."""
    skel, family, charge_death = UNITS[unit]
    kept = [(s, f) for s, f in skeletons[skel] if not any(w in s for w in SKIPPED_SLOTS) and s not in UNIT_DROP.get(unit, ())]
    idle = [(s, f) for s, f in kept if s == "stand" or s.startswith("idle")]
    rest = [(s, f) for s, f in kept if not s.startswith(("idle", "die_", "taunt", "celebrate")) and s != "stand"]
    deaths = [(l, f) for f, l in COMMON_DEATHS] + [("die_charging", charge_death)]
    taunts = [(s, f, family) for s, f in kept if s.startswith("taunt")]
    if unit in TAUNTS_FROM:
        donor, only = TAUNTS_FROM[unit]
        dskel, dfamily, _ = UNITS[donor]
        taunts = [(s, f, dfamily) for s, f in skeletons[dskel] if s.startswith("taunt") and (only is None or s in only)]
    groups = [idle, rest, deaths]
    groups = [[(s, f, family) for s, f in g] for g in groups]
    return groups + [taunts, [("celebrate", CELEBRATE, family)]]


# One list of labels for all units: idles, other slots in the order the skeleton file lists them, deaths, taunts, celebrate.
labels = [[] for _ in range(5)]
for unit in UNITS:
    for gi, group in enumerate(plan(unit)):
        for label, _, _ in group:
            if label not in labels[gi]:
                labels[gi].append(label)
labels[0].sort(key=lambda l: (l != "stand", numkey(l)))
labels[3].sort(key=numkey)
NUMBER = {l: i for i, l in enumerate(l for g in labels for l in g)}

alltasks = []
for unit, (skel, family, charge_death) in UNITS.items():
    os.makedirs(os.path.join(OUT, unit))
    seen_hash, seen_name, picked, notes = set(), set(), [], []
    for gi, group in enumerate(plan(unit)):
        for label, name, fam in group:
            p = find(name, fam) if gi != 4 else next(x for x in by_name[name.lower()] if "/" not in rel(x))
            if not p:
                notes.append("MISSING " + name); continue
            low = os.path.basename(p).lower()
            if md5(p) in seen_hash or low in seen_name:
                continue
            seen_hash.add(md5(p)); seen_name.add(low)
            shutil.copy(p, os.path.join(OUT, unit, low))
            picked.append((NUMBER[label], label, low))
            notes.append("%03d_%s <- %s (%s)" % (NUMBER[label], label, os.path.basename(p), rel(p).split("/")[0] if "/" in rel(p) else "base"))
    picked.sort()
    open(os.path.join(OUT, unit, "slots.txt"), "w").write("\n".join(sorted(notes)) + "\n")
    tasks = []
    os.makedirs(os.path.join(OUT, "tasks", unit))
    for number, label, low in picked:
        stem = "%03d_%s" % (number, label)
        open(os.path.join(OUT, "tasks", unit, stem + "_task.txt"), "w").write(f'''<task_id> cas_to_extract
<cas_mesh_file_full_path_in> "{WIN_BASE}/_MODEL.cas"
<directory_out> "/to_extract/{unit}"
<extract_file_name_out> "{stem}.glb"
<cas_animation_file_format> rr
<extract_file_type> glb
<create_text_file> no
<create_task_file_from_input> no
<cas_file_types_in_list> body
<cas_file_full_path_in_default_list> "{WIN_BASE}/_SKELETON"
<cas_file_full_path_in_action_list>
"{WIN_BASE}/{unit}/{low}"
''')
        tasks.append(f'"{WIN_BASE}/tasks/{unit}/{stem}_task.txt"')
    open(os.path.join(OUT, unit + "_list.txt"), "w").write("<task_id> multi_list\n<task_list>\n" + "\n".join(tasks) + "\n")
    alltasks += tasks
    print(unit, len(picked), [n for n in notes if n.startswith("MISSING")])
for f in ("_MODEL.cas", "_SKELETON"):
    shutil.copy(os.path.join(SRC, f), OUT)
open(os.path.join(OUT, "all_units_list.txt"), "w").write("<task_id> multi_list\n<task_list>\n" + "\n".join(alltasks) + "\n")
