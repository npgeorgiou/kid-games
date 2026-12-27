# EB units

Foot-soldier animations from Europa Barbarorum (Rome Total War mod) on one base mesh, for a war game. The game engine (a JS engine) is not chosen yet.

## Pipeline
1. `source/chosen_EB_animations.zip` holds the mod's animation `.cas` files; `source/descr_skeleton.txt` says which file each unit type plays for each action ("slot").
2. `tools/make_unit_packs.py` picks the clips per unit type and writes one IWTE task file per clip, plus the clip folders. The result is `output/units animations to import.zip`.
3. On the PC: unzip to the Desktop, then run `<unit>_list.txt` (or `all_units_list.txt`) as a task file in IWTE (IWTE can also start it with `IWTE.exe --st <path>`). Each clip becomes its own glb (mesh + skeleton + that one clip) in `to_extract/<unit>/`, named `<NNN>_<label>.glb`: the label is the skeleton slot (walk, attack_mid_centre_1) or a fixed death name (die_back_1), NNN is the label's place in one list shared by all units, so every unit lists its clips in the same order.
4. In Blender, `blender/import_animations.py` reads the glb files of one folder and lays them out as strips on one NLA track "All_Animations" of the armature.
5. Then: vary the mesh per unit type (weapons, shield, helmet as separate objects bone-parented to the skeleton), export for the game.

## Weapons and armour from the mod
`tools/accessories/` reads the 147 foot-unit models in `source/foot_unit_models.zip` directly (no IWTE, the mod's high-detail versions) and adds 370 accessories to the user's Blender file.
1. Needed: the EB Data folder on the user's PC (`C:\Rome - Total War\EB\Data`): the models, `models_unit/TEXTURES`, `descr_model_battle.txt`, `export_descr_unit.txt`. Set `ACC_MODELS` (a `models_unit` folder with the 147 models, the 17 generals in `SPARE` of `lib.py`, which only give helmets, and TEXTURES; nothing else), `ACC_BLEND` (his file, without the accessories), `ACC_WORK` (a scratch folder); run `1_measure`, `2_worn`, `2b_fit`, `2c_pteryges`, `2d_armour`, `3_held`, `4_helmets`, `5_build`, `6_finish` with Python + bpy, numpy, opencv, shapely, mapbox_earcut, scipy. The new file is `units.blend` in the scratch folder. The user wants the whole file, no script to run in Blender.
2. One model serves several units, and the paint decides what each shows: see-through paint hides a piece or shapes it. `paint.py` cuts every piece to its painted outline, names it after the units that really show it, and drops pieces no unit shows.
3. `shape.py` compares surfaces: near-equal pieces are one object with all their units. Every distinct shape is kept, weapons and shields (thresholds in `LIMIT` of `3_held.py`). Javelins are cut off the shields that held them; such a shield lists javelinman first, then spearman, axeman and swordsman.
4. Swords, axes, clubs and two-handers keep the mod's own grip: all of one kind get one turn (their average direction onto his object of that kind) and one size, around the hand. Long weapons, bows and shields are lined up one by one with his own object of the same kind. New weapons and helmets are 10% bigger.
5. Helmets are cut off the heads: `helmet_edges.py` holds each helmet's edge, traced on the unrolled head; hair, face and neck go. Each is then sized to stand off the user's head as much as his SMURF HELMET. Quivers lose the mod's arrows and get four flat strips. The Draco Bearer's model gives nothing (`LEFT_OUT` in `paint.py`).
6. Pteryges and cuirasses are only painted in the mod. `2c_pteryges.py` turns the 12 painted designs into closed rings of strips; `2d_armour.py` models 10 chest armours on the base body after the paint.
7. `units.py` reads from the mod's files what each unit is: its cultures (its group in the unit list, corrected by the mod's descriptions in `OTHER`) and the soldier type of its first and second weapon (its animation set). A weapon goes to the type whose animations its units swing it with (its shape only names it); a shield to every type of its units, `types` lists them, first the one whose collection holds it.
8. Every object except the bodies has no material (Blender's light grey); everything has shade smooth, no sharp edges. Each object is attached to one bone, named after its first four units, with all in `units` and its cultures in `cultures`. All are hidden except one torc, one pteryges and one cuirass.
- The user does not want: facial hair, belts, cloaks, greaves, skirts, cavalry, slingers.

## Symbols
`source/symbols/`: 389 one-colour symbols, drawn by hand after the mod's shields, banners, armour, body paint and field standards; one folder per faction and per culture (SVG), `symbols of the factions.png` and `symbols of the cultures.png` show them all, `symbols.json` is for the unit maker. A "whole" one covers a shield, a "sign" sits in its middle.
- `tools/symbols/drawings.py` holds the drawings, made with the shapes of `pen.py`; `creatures.py` holds the animals, birds and people, `figures.json` their bodies, which `trace_figures.py` makes from reference drawings of the real creatures and from pictures of real ancient art in `references/` (the script says where they come from and how to add one); `trace_photo.py` cuts a finished vector found online (`references/sources/`) into such a picture, nothing changed; `symbols.txt` says where each belongs and which EB units carry it; `draw_symbols.py <folder>` writes the files. To change or add one: edit the drawing and its line, run it, then export and build the unit maker.
- Style: a clean solid silhouette with a few thin incised lines (eye, shoulder, ribs, mane, feathers), in the manner of the culture's own art: black-figure for Hellenes, spirals for Celts and Steppe, and so on. Creatures have the build of the real animal, not that of the mod's picture; the Roman eagle stands to the front with its wings stretched up, as on Roman reliefs. An original that shows nothing clear is replaced by an attested image of the same people.
- Renaming a symbol: also add its old name to `unit_maker/renamed.json`.
- A symbol belongs to a faction if a unit of the faction's own culture carries it, otherwise to that unit's culture. Where the user has moved or deleted symbols, his saved `units.json` ("moved") says so: write it into `symbols.txt` when he sends it.
- `tools/symbols/motifs.py` holds the researched ones: for every faction and culture 5 main symbols, 5 borders (rings for the shield's edge) and 5 small decorations, each with where it is attested; `draw_symbols.py` writes them to `motifs.json`.
- `tools/symbols/shield_tags.txt` says how each full shield (and a few signs and researched pieces) is taken apart: its border, centre, main symbol, decorations, whole design (a design repeated mirrored or turned is never cut), bands and lines of the layout, each by its region, which borders are fixed to their own shape, and whether its figures are also main symbols; `shield_parts.py` cuts them by these tags from the shield's own vectors and keeps each full shield's layout (where each copy lies, turned or mirrored), and keeps every full shield also whole as a ready-made main symbol; `motifs.py` adds the pieces to the rows of the shield's home ("<shield>, main", "<shield>, whole" and so on). To change how a full shield is taken apart: edit its tag line, run `draw_symbols.py`, `unit_maker/add_shields.py` and `unit_maker/build.py`, and look at it with Taken apart in the Shields view.
- `tools/eb_symbols.py` rips the mod's own pictures (the originals to draw after) into a scratch folder.
- Rules for the researched symbols:
  - Only finished vector images found online, used as found; none found means another attested symbol is searched (see WARNINGS). Factions keep their own borders; each culture has borders drawn after real pattern images of its own art.
  - Main symbol, small decoration and border are separate pieces that the game will combine on the fly into shield textures; never put one inside another (no lyre under the horse of the staters while the lyre is also its own symbol, no wheel under a horse, no stars around the Dioskouroi, no wreath around a club).
  - No main symbol in two factions or cultures (the Getai and Swêboz wolf were the same drawing).
  - Style: as the people's own art. Greeks and Easterners as on coins: flat, profile, incised lines, like the owl of Athens picture in `tools/symbols/references/photos/` (never open-winged, never filled perspective). Celts, Germans, Getai, Thracians, Lusitanians, Steppe: abstract and crude, but full of their pattern, as the Celtic boar picture. Never stock silhouettes from the internet (the QGIS animals read as stock pictures: camel, wolf, eagles, raven, stag).
  - Decorations: not solid blobs (palmette, lotus, ivy leaf); no tiny details that vanish at decoration size; far fewer palmettes and rosettes, more native things.
  - Borders: meander only for Greeks.
  - No shields as patterns on shields (Celtic oval shield, Battersea shield, caetra, Boeotian shield, ancile).
  - The Ptolemies were Greek: their symbol is the eagle of Zeus; no Egyptian things (uraeus, scarab, ankh, lotus flower, winged sun, papyrus umbel).

## Unit maker
`../unit_maker.html`: choose a type, a faction and the objects allowed in each slot; ten animated soldiers get them at random. Units are kept in the browser and saved to `units.json` with Save file.
- After a change in the Blender file: `unit_maker/export_data.py units.blend`, then `unit_maker/add_shields.py` (the pieces, the full shields' layouts and the shields seen face-on), then `unit_maker/build.py`. After a change of the symbols: `draw_symbols.py source/symbols`, then `add_shields.py` and `build.py`. Only the mod's pieces go in, not his own. Units refer to objects by name; `renamed.json` leads the names of earlier files to today's; objects that are gone are dropped.
- Slots: bows are weapons; Shield also holds the standards, last. Weapons and shields stand under the soldier type they are for, the unit's own type first.
- Shields are painted by the page: the outer side in the faction's first colour, the soldier's symbol in the second, the inner side in the first. With no symbol ticked, the soldiers carry all symbols of their faction. The two colours belong to the faction (chosen beside its name, saved with the units; at first those of its banner in the mod); Swap colours turns them round for one unit. `export_data.py` finds each shield's outer side and which way is up.
- Swordsmen, spearmen, axemen and javelinmen get both hands raised by 0.530 x body height - hip height (human hip height after Drillis and Contini, for the short legs) through two-bone IK; pikemen, two-handers and archers keep the mod's arms.
- The page shows the materials of the Blender file (the body's fabric picture, with its two eyes, too) and Blender's own normals; do not give objects other colours, except the faction's: shields painted, helmets and quivers in the first colour, their plumes, crests and arrows (the 'second' triangles) in the second.
- The Symbols view shows the symbols per faction and culture, below red-marked rows of the researched and cut pieces by role: main symbols, centre pieces, borders, decorations, whole designs, bands (not draggable). The star on a tile marks the faction's own symbol, one per faction, saved with the units ("emblem").
- The Shields view shows example shields per faction and culture, three rows for units of level 1, 2 and 3: each follows the layout of one full shield of its home drawn for that shape (a home without full shields: one of its symbols alone) and is filled with the pieces the Symbols view keeps under the home, each row only shields of its level; the rules are at the top of its section in `template.html`. Remake composes a faction's shields again; Taken apart shows its full shields with each piece in the colour of its role.
- The Symbols view: drag one to another section or to the list on the left, × deletes it (it waits under Deleted), Undo takes the last step back. It is saved with the units.
- Mixed (the standard animation) plays all idles, taunts and celebrations, each soldier in his own order and pace, blended.
- `unit_maker/template.html` is the page, `unit_maker/unit_data.json` the bones, body, objects and clips (20 pictures a second).

## Game cultures
Hellenic, Celtic, Thracian (with the Illyrians), Eastern (with Anatolia), Germanic (with the Balts), Iberian, Carthaginian, Italic, African. Steppe, Arabian and Indian, and the EB factions Saba, Saka Rauka and Sauromatae, are not in the game. The game starts in 272 BC. It has no slingers. Textures are our own, not the mod's.
Factions: Makedonia, Epeiros, Koinon Hellenon, Arche Seleukeia, Ptolemaioi, Arverni, Pritanoi, Getai, Pontos, Hayasdan, Swêboz, Lusotannan, Carthage, Rome.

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
- `source/symbols/`, `tools/eb_symbols.py`, `tools/symbols/` -- the symbols (`motifs.json`: the researched and cut pieces, `layouts.json`: the layouts of the full shields), the script that rips the mod's pictures and the one that draws them.
- `output/units animations to import.zip` -- the finished packs (8 unit folders, 624 task files, 8 unit lists, `all_units_list.txt`, `_MODEL.cas`, `_SKELETON`), paths set for `c:/users/w34088/desktop/units animations to import`.
- `blender/unit_original.blend` -- the user's first rig and mesh. `blender/unit_nolift.blend` -- the same with leg weights fixed and the pelvis lift removed. `blender/units.blend` -- an older copy of the user's file, before the animations of all 8 types were added. The current one (97 MB) is on his PC; ask him to attach it. It holds BASE BODY.001 (298 triangles), one 16-bone Armature with an NLA track per unit type, weapons, shields and armour in one collection per unit type, each object parented to its bone, a second "base armature", and 3072 unused actions.
- `blender/reweight_legs.py` -- sets the leg weights of BASE BODY.001 from the knee and ankle pivots (blend only across each joint). `blender/remove_pelvis_lift.py` -- the pelvis fix as a script. `blender/import_animations.py` -- the NLA import script; set `ANIM_FOLDER` first.
- `unit_maker/unit_factions.json` -- the factions each unit belongs to (owners that share one of its cultures), written by `tools/accessories/units.py` run alone; tile names and tooltips show only the chosen faction's units (generals, missing from the mod's list, go by the object's culture).
- `blender/make_tile.py` -- turns a fabric photo into a tileable image (`blender/fabric_tile.png`). `blender/bake_fabric.py` -- gives BASE BODY.001 a "Fabric" UV layer and material and bakes the tile onto it in 3D (3 m per tile, 2048 px), so UV seams do not show, on average 1.6 times as bright as the "skin" material; writes `fabric_body.png`, which must sit beside the blend. Run it after `reweight_legs.py`.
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
Saba, Saka Rauka, Sauromatae and the steppe, Arabian and Indian peoples are out of the game. His saved symbols file is written into `symbols.txt` and `motifs.py` (his deletions gone, his moves done, his order kept). Found vectors are traced from the picture enlarged before the cut, so their edges are smooth. Every full shield is taken apart by its tags (`shield_tags.txt`) into pieces by role, added to its home's rows; the unit maker's Shields view composes example shields after the full shields' layouts. Weapons go by their units' animations, every distinct one is kept, swords, axes, clubs and two-handers keep the mod's grip with one turn and size per kind; his own pieces are out of the unit maker; shield insides take the field colour; shield bosses are moved to the middle of the board; swords, axes and clubs are 1.4 times the mod's size, two-handers 1.2; the Draco Bearer is out; helmets fit like his SMURF HELMET; quivers hold four flat arrows; helmets and quivers take the faction's colours; the body has two white eyes; tiles name all carriers when none is in the faction. The unit maker was built from a units.blend rebuilt here by steps 1-6 (ACC_BLEND his Desktop `units.blend`, ACC_PREV `units_new2.blend`); then the body fabric baked onto it with `blender/bake_fabric.py`; his Desktop has no copy of it.

## Open
- Put the rebuilt Blender file on his Desktop (needs write access), or rebuild it with steps 1-6 and the fabric bake as in Now.
- Thrakioi Peltastai's rhomphaia: the mod swings it one-handed, so it is a sword, sized like swords, bigger than the two-handers; his pick pending (one size for all hand weapons, or under Two-hander).
- His example pictures (Gaeroas shield, coins of Pyrrhos, Sikyon, the Achaean League, an elephant coin, the Celtic bronze boar, the Artaxiad eagle, the owl of Athens) are in `tools/symbols/references/photos/`.
- The mod's files the scripts need (`descr_model_battle.txt`, `export_descr_unit.txt`, models_unit with TEXTURES, loading_screen/symbols, banners, MODELS/TEXTURES) are packed on his Desktop as `claude temp/ebdata.tar.zst`; stage it and unpack with Python `zstandard`. His current Blender file is `Desktop/units_new2.blend`. Both folders are reachable through the desktop app once he grants access.
- Which symbols stay with which faction: the user sorts them in the Symbols view; when he sends his `units.json`, write its "moved" list into `tools/symbols/symbols.txt`.
- The user's review of the helmets, chest armours, pteryges and shields.
- The user's review of the researched symbols, borders and decorations, and of the pieces cut from the full shields (some cut pieces are scraps of patterns: delete them in the Symbols view), and of how each full shield is taken apart (Taken apart in the Shields view; a wrong one is a line in `shield_tags.txt`).
- Check step and shuffle clips (slots `step_*`, `shuffle_*`); their use in the game is unknown.
- Draw-call merge, engine choice.
- The spearman's `stand_to_ready` and `ready_to_stand` clips run the wrong way round: swap their names?

## Task list
Shield maker (Shields view, `shield_tags.txt`, `shield_parts.py`, the SHIELDS section of `unit_maker/template.html`); fix each one for every case, not only the named shield:
- The boss may hide only a round piece or the round middle of a piece; anything else stays clear of it.
- The Vergina star and every sun or star with a round middle: cut it together with its middle as one main.
- Nothing round (round borders, rings, round decorations, round designs) on long or straight-sided shields.
- Every figure in a full shield also becomes a main symbol by itself (the Epeiros crab, the two dogs; two lions, two sphinxes); a symmetrical pair of figures is also a layout (pair of mirrored symbols).
- Bands are borders: cut every band of a full shield (thick bands, key bands, Hayasdan bars...) as a border, carried on through the boss by following its design (no gaps), and lay bands with borders. A band shield has only bands and at most a plain line border. Taken apart shows each band's lines.
- Key bands and moons counts as an Epeiros full shield too.
- Every non-red symbol under a faction or culture is a full shield: all of them are taken apart into pieces and used as layouts, none skipped.
- Delete quarters with antlers.
- Recut: chain of rings (a chain of rings), two birds and a star and eagles and rosette (their half-cut stars become decorations), horses and bars (a cross of bands with two quarters of mirrored horses), two lions, two sphinxes.
- One colour per piece in Taken apart (no piece both blue and black).
- The bars layout: no side borders.
- Carthage half suns: its two solid lines and the dotted line become a new border; any border can be laid along the half-circle route; the half circles never touch the border.
- Rome: oak band and wreath are main symbols, not borders.
- Split fields across the whole shield are found as such (two triangles, diamonds, the hourglass shield).
- Chequer designs (chequer and wheels and the like) are quarters for long and square shields too; whole designs are fitted to the shield's own outline.
- Symbols by themselves on a plain shield too, for every faction and culture.
- Move all Carthaginian culture symbols to the faction Carthage.
- A symbol dragged into or out of a faction's non-red symbols in the Symbols view changes that faction's layouts and pieces at once.
- In the Symbols view, borders cut from the full shields get a green frame.
- Taken apart stays open until its button is pressed again; tapping one of its full shields makes Remake use only that shield's layout.
- Dynamic shields in the game, made the way the unit maker's Shields view makes them.
- Use the symbols on banners: each banner carries the faction symbol he marks with the star; the mod's standards are metal, so a cloth banner needs his photo or size first.
