#!/usr/bin/env python3
"""Build the IWTE batch that turns Europa Barbarorum foot-unit models into glb files, to take weapons and armour from.

Usage: make_model_packs.py EB_DATA_DIR OUT_DIR WIN_BASE

EB_DATA_DIR  the mod's Data folder (export_descr_unit.txt, descr_model_battle.txt, models_unit/)
OUT_DIR      folder to create (named "unit models to import")
WIN_BASE     where OUT_DIR sits on the user's PC, forward slashes, e.g.
             c:/users/w34088/desktop/unit models to import

Model: 1. A model is taken if a foot unit of one of FACTIONS uses it and it is not a slinger's.
       2. Its culture is the first word of its type name, or its texture folder where FOLDER_CULTURE says so.
          Models of cultures the game does not have are left out.
       3. The most detailed version (first model_flexi line) is taken once, with one IWTE task per model.
"""
import collections, os, re, shutil, sys

DATA, OUT, WIN_BASE = sys.argv[1:4]

# faction name inside the mod's files -> faction it is in Europa Barbarorum
FACTIONS = {"romans_julii": "Arche Seleukeia", "romans_brutii": "Baktria", "romans_scipii": "Hayasdan",
            "macedon": "Makedonia", "egypt": "Qarthadast", "carthage": "Pontos", "parthia": "Pahlava",
            "gauls": "Aedui", "scythia": "Arverni", "britons": "Casse", "germans": "Sweboz", "dacia": "Getai",
            "greek_cities": "Koinon Hellenon", "numidia": "Ptolemaioi", "spain": "Lusotana", "thrace": "Epeiros"}
NAME_CULTURE = {"hellenistic": "Hellenic", "celtic": "Celtic", "belgae": "Celtic", "dacian": "Thracian",
                "eastern": "Eastern", "germanic": "Germanic", "iberian": "Iberian", "carthaginian": "Carthaginian"}
# texture folders that decide before the type name; None = a culture the game does not have
FOLDER_CULTURE = {"goidilic": "Celtic", "arabian": None, "italic": None, "roman": None, "steppe": None}
# North African models the Carthaginian culture takes; the other african_* ones are Ethiopian and Sabaean
CARTHAGINIAN_AFRICANS = ("garamantines", "maures", "numidian")


def blocks(name):
    text = open(os.path.join(DATA, name), encoding="latin-1").read()
    text = "\n".join(line.split(";")[0].rstrip() for line in text.splitlines())
    return re.split(r"(?m)^type\s+", text)[1:]


def field(block, key):
    m = re.search(r"(?m)^%s\s+(.*)" % key, block)
    return m.group(1).strip() if m else ""


def culture(model, block):
    folders = collections.Counter(f.lower() for f in re.findall(r"textures/([a-z]+)/", block, re.I))
    folder = folders.most_common(1)[0][0] if folders else None
    if folder in FOLDER_CULTURE:
        return FOLDER_CULTURE[folder]
    if model.startswith("african") and any(w in model for w in CARTHAGINIAN_AFRICANS):
        return "Carthaginian"
    return NAME_CULTURE.get(model.split("_")[0])


models = {b.split("\n")[0].strip().lower(): b for b in blocks("descr_model_battle.txt")}
on_disk = {f.lower(): os.path.join(DATA, "models_unit", f) for f in os.listdir(os.path.join(DATA, "models_unit"))}
users = collections.defaultdict(list)   # model -> [(unit, factions)]
for b in blocks("export_descr_unit.txt"):
    owners = [FACTIONS[o.strip()] for o in field(b, "ownership").split(",") if o.strip() in FACTIONS]
    if field(b, "category") == "infantry" and owners:
        users[field(b, "soldier").split(",")[0].strip().lower()].append((b.split("\n")[0].strip(), owners))

packs = collections.defaultdict(dict)   # culture -> cas file -> units
for model, units in users.items():
    block = models[model]
    cult = culture(model, block)
    if cult and "slinger" not in field(block, "skeleton"):
        cas = re.search(r"(?m)^model_flexi\w*\s+(\S.*?\.cas)", block, re.I).group(1).split("/")[-1].lower()
        packs[cult].setdefault(cas, []).extend(units)

shutil.rmtree(OUT, ignore_errors=True)
all_tasks = []


def write_list(name, tasks):
    with open(os.path.join(OUT, name), "w") as f:
        f.write("<task_id> multi_list\n<task_list>\n" + "\n".join(tasks) + "\n")


for cult in sorted(packs):
    os.makedirs(os.path.join(OUT, cult))
    os.makedirs(os.path.join(OUT, "tasks", cult))
    tasks, notes = [], []
    for cas, units in sorted(packs[cult].items()):
        stem = cas[:-4]
        shutil.copyfile(on_disk[cas], os.path.join(OUT, cult, cas))
        with open(os.path.join(OUT, "tasks", cult, stem + "_task.txt"), "w") as f:
            f.write(f'''<task_id> cas_to_extract
<cas_mesh_file_full_path_in> "{WIN_BASE}/{cult}/{cas}"
<directory_out> "/to_extract/{cult}"
<extract_file_name_out> "{stem}.glb"
<create_text_file> no
<create_task_file_from_input> no
''')
        tasks.append(f'"{WIN_BASE}/tasks/{cult}/{stem}_task.txt"')
        notes.append(stem)
        for unit, owners in units:
            who = "all" if len(owners) == len(FACTIONS) else ", ".join(owners)
            notes.append(f"    {unit}: {who}")
    with open(os.path.join(OUT, cult, "units.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(notes) + "\n")
    write_list(cult + "_list.txt", tasks)
    all_tasks += tasks
    print(cult, len(tasks))
write_list("all_models_list.txt", all_tasks)
print("total", len(all_tasks))
