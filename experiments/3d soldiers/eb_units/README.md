# EB units

Foot-soldier animations from Europa Barbarorum (Rome Total War mod) on one base mesh, for a war game. The game engine (a JS engine) is not chosen yet.

## Pipeline
1. `source/chosen_EB_animations.zip` holds the mod's animation `.cas` files; `source/descr_skeleton.txt` says which file each unit type plays for each action ("slot").
2. `tools/make_unit_packs.py` picks the clips per unit type and writes one IWTE task file per clip, plus the clip folders. The result is `output/units animations to import.zip`.
3. On the PC: unzip to the Desktop, then run `<unit>_list.txt` (or `all_units_list.txt`) as a task file in IWTE (IWTE can also start it with `IWTE.exe --st <path>`). Each clip becomes its own glb (mesh + skeleton + that one clip) in `to_extract/<unit>/`, named `<NNN>_<label>.glb`: the label is the skeleton slot (walk, attack_mid_centre_1) or a fixed death name (die_back_1), NNN is the label's place in one list shared by all units, so every unit lists its clips in the same order.
4. In Blender, `blender/import_animations.py` reads the glb files of one folder and lays them out as strips on one NLA track "All_Animations" of the armature.
5. Then: vary the mesh per unit type (weapons, shield, helmet as separate objects bone-parented to the skeleton), export for the game.

## Weapons and armour from the mod
`tools/accessories/` reads the 147 foot-unit models in `source/foot_unit_models.zip` directly (no IWTE, the mod's high-detail versions) and adds 346 accessories to the user's Blender file.
1. Needed: the EB Data folder on the user's PC (`C:\Rome - Total War\EB\Data`): the models, `models_unit/TEXTURES`, `descr_model_battle.txt`, `export_descr_unit.txt`. Set `ACC_MODELS` (a `models_unit` folder with exactly the 147 models and TEXTURES), `ACC_BLEND` (his file, without the accessories), `ACC_WORK` (a scratch folder); run `1_measure`, `2_worn`, `2b_fit`, `2c_pteryges`, `2d_armour`, `3_held`, `4_helmets`, `5_build`, `6_finish` with Python + bpy, numpy, opencv, shapely, mapbox_earcut, scipy. The new file is `units.blend` in the scratch folder. The user wants the whole file, no script to run in Blender.
2. One model serves several units, and the paint decides what each shows: see-through paint hides a piece or shapes it. `paint.py` cuts every piece to its painted outline, names it after the units that really show it, and drops pieces no unit shows.
3. `shape.py` compares surfaces: near-equal pieces are one object with all their units. Every distinct shield shape is kept; of weapons only the most distinct per culture (`LIMIT` in `3_held.py`).
4. Weapons and shields are lined up one by one with his own object of the same kind. New weapons and helmets are 10% bigger.
5. Helmets are cut off the heads: `helmet_edges.py` holds each helmet's edge, traced on the unrolled head; hair, face and neck go. Each is then fitted around the user's head.
6. Pteryges and cuirasses are only painted in the mod. `2c_pteryges.py` turns the 12 painted designs into closed rings of strips; `2d_armour.py` models 10 chest armours on the base body after the paint.
7. Every object except the bodies has no material (Blender's light grey); everything has shade smooth, no sharp edges. Each object is attached to one bone, named after its first four units, with all in `units` and its cultures in `cultures`. All are hidden except one torc, one pteryges and one cuirass.
- The user does not want: facial hair, belts, cloaks, greaves, skirts, cavalry, slingers.

## Symbols
`source/symbols/`: every symbol of the mod as its own picture, one folder per faction (21 with the factionless), plus units many factions can hire, armour and body paint, field standards, and signs nobody uses; `symbols 1-3.jpg` show them all. Kept for our own textures. Made by `tools/eb_symbols.py` from the EB Data folder.

## Unit maker
`../unit_maker.html`: choose a type, a faction and the objects allowed in each slot; ten animated soldiers get them at random. Units are kept in the browser and saved to `units.json` with Save file.
- After a change in the Blender file: `unit_maker/export_data.py units.blend`, then `unit_maker/build.py`. Units refer to objects by name; `renamed.json` leads the names of earlier files to today's; objects that are gone are dropped.
- Slots: bows are weapons; Shield also holds the standards, last.
- The page shows the materials of the Blender file and Blender's own normals; do not give objects other colours.
- Mixed (the standard animation) plays all idles, taunts and celebrations, each soldier in his own order and pace, blended.
- `unit_maker/template.html` is the page, `unit_maker/unit_data.json` the bones, body, objects and clips (20 pictures a second).

## Game cultures
Hellenic, Celtic, Thracian, Eastern, Germanic, Iberian, Carthaginian, Italic. The game starts in 272 BC. It has no slingers. Textures are our own, not the mod's.
Factions: Makedonia, Epeiros, Koinon Hellenon, Arche Seleukeia, Ptolemaioi, Arverni, Pritanoi, Getai, Pontos, Hayasdan, Sweboz, Lusotannan, Carthage, Rome.

## Unit types
| Unit | Skeleton type | Override folder |
|---|---|---|
| spearman | fs_spearman | fs_o_f_spearman |
| pikeman | fs_spearman | fs_thp_f_spearman |
| swordsman | fs_swordsman | fs_gladius |
| axeman | fs_swordsman | fs_1h_axeman |
| two_hander | fs_2handed | fs_2h_swordsman |
| javelinman | fs_javelinman | fs_pilum |
| archer | fs_archer | fs_foot_archer |
| slinger | fs_slinger | none |

Triarii (`fs_triari`, a spearman variant) and the standard bearer (`fs_f_bearer`) are not built.

## Clips per unit
- Idles: the unit's own (spearman, pikeman, javelinman 6; slinger 4; archer 9; swordsman, axeman, two_hander 10).
- Deaths: 10 for every unit (six normal, unit's charging death, falling start, falling end, trampled roll).
- Taunts: the unit's own (1 to 3), except the swordsman plays the axeman's three and the spearman plays the javelinman's `taunt_2`. Celebrate: one base file for every unit.
- Everything else the skeleton lists, except testudo, climb, crew, hide, druid chant and general signal slots: 45 to 62 clips. The spearman skips `attack_mid_high_2` and `react_feint_low` because their rotations equal `attack_mid_centre_1` and `react_feint_high`. The pikeman skips `attack_miss_ready`, `attack_miss_hold` and `attack_miss_release` (user's choice).
- Totals: spearman 76, pikeman 74, swordsman 86, axeman 86, two_hander 83, javelinman 80, archer 68, slinger 71.
- Clip name to original mod file, per unit: `slots.txt` inside each unit folder of the output.

## Files
- `source/` -- the uploaded originals: `chosen_EB_animations.zip`, `descr_skeleton.txt`, `_MODEL.cas` (the human mesh taken from a pikeman), `_SKELETON` (its skeleton), two IWTE task files that IWTE wrote for one clip (`iwte_cas_to_extract_task_example.txt`, `iwte_extract_to_cas_task_example.txt`).
- `tools/make_unit_packs.py` -- builds the packs; usage in its header.
- `tools/accessories/` -- cuts the weapons and armour out of the mod's models into the Blender file; `cas.py` reads a model, `comp.py` splits it into loose parts, `lib.py` lists the held things.
- `source/foot_unit_models.zip` -- the mod's 147 foot-unit models.
- `source/symbols/`, `tools/eb_symbols.py` -- the symbols and the script that collects them.
- `output/units animations to import.zip` -- the finished packs (8 unit folders, 624 task files, 8 unit lists, `all_units_list.txt`, `_MODEL.cas`, `_SKELETON`), paths set for `c:/users/w34088/desktop/units animations to import`.
- `blender/unit_original.blend` -- the user's first rig and mesh. `blender/unit_nolift.blend` -- the same with leg weights fixed and the pelvis lift removed. `blender/units.blend` -- an older copy of the user's file, before the animations of all 8 types were added. The current one (97 MB) is on his PC; ask him to attach it. It holds BASE BODY.001 (298 triangles), one 16-bone Armature with an NLA track per unit type, weapons, shields and armour in one collection per unit type, each object parented to its bone, a second "base armature", and 3072 unused actions.
- `blender/reweight_legs.py`, `blender/remove_pelvis_lift.py` -- the two fixes as scripts. `blender/import_animations.py` -- the NLA import script; set `ANIM_FOLDER` first.
- `docs/animation-files.md` -- how the mod's files and `descr_skeleton.txt` work, prefix meanings, family overrides, how clips were chosen.
- `docs/iwte.md` -- IWTE facts and task-file format.
- `docs/rig-notes.md` -- the rig, the fixes, how to bone-parent a weapon.

## Rebuild or change the clips
1. Unzip `source/chosen_EB_animations.zip` into an empty folder.
2. `python3 tools/make_unit_packs.py <that folder> source/descr_skeleton.txt "<out>/units animations to import" "c:/users/w34088/desktop/units animations to import"`.
3. Zip the result into `output/`.
- A new unit type: add a line to `UNITS` (skeleton type, override folder, charging death file).
- Other clips (horse, elephant, siege, testudo, ladders, naval): remove the slot from `SKIPPED_SLOTS` or add a skeleton type; their files are in the zip, nothing was deleted.

## Now
The unit maker works with the user's 19 attached objects and the 346 new ones. He is making units.

## Open
- The user's review of the helmets, chest armours, pteryges and shields.
- Check step and shuffle clips (slots `step_*`, `shuffle_*`); their use in the game is unknown.
- Draw-call merge, engine choice.
- The spearman's `stand_to_ready` and `ready_to_stand` clips run the wrong way round: swap their names?

## Task list
- Use the symbols on shields and banners.
- Own textures per faction, with faction colours and transparent edges for the flat shields, axe heads and feathers.
