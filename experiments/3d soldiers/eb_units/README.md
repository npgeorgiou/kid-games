# EB units

Foot-soldier animations from Europa Barbarorum (Rome Total War mod) on one base mesh, for a war game. The game engine (a JS engine) is not chosen yet.

## Pipeline
1. `source/chosen_EB_animations.zip` holds the mod's animation `.cas` files; `source/descr_skeleton.txt` says which file each unit type plays for each action ("slot").
2. `tools/make_unit_packs.py` picks the clips per unit type and writes one IWTE task file per clip, plus the clip folders. The result is `output/units animations to import.zip`.
3. On the PC: unzip to the Desktop, then run `<unit>_list.txt` (or `all_units_list.txt`) as a task file in IWTE (IWTE can also start it with `IWTE.exe --st <path>`). Each clip becomes its own glb (mesh + skeleton + that one clip) in `to_extract/<unit>/`, named `<NNN>_<label>.glb`: the label is the skeleton slot (walk, attack_mid_centre_1) or a fixed death name (die_back_1), NNN is the label's place in one list shared by all units, so every unit lists its clips in the same order.
4. In Blender, `blender/import_animations.py` reads the glb files of one folder and lays them out as strips on one NLA track "All_Animations" of the armature.
5. Then: vary the mesh per unit type (weapons, shield, helmet as separate objects bone-parented to the skeleton), export for the game.

## Weapons and armour from the mod
`tools/accessories/` reads the 147 foot-unit models in `source/foot_unit_models.zip` directly (no IWTE, the mod's high-detail versions) and adds 391 accessories to the user's Blender file.
1. Needed: the EB Data folder on the user's PC (`C:\Rome - Total War\EB\Data`): the models, `models_unit/TEXTURES`, `descr_model_battle.txt`, `export_descr_unit.txt`. Set `ACC_MODELS` (a `models_unit` folder with the 147 models, the 17 generals in `SPARE` of `lib.py`, which only give helmets, and TEXTURES; nothing else), `ACC_BLEND` (his file, without the accessories), `ACC_WORK` (a scratch folder); run `1_measure`, `2_worn`, `2b_fit`, `2c_pteryges`, `2d_armour`, `3_held`, `4_helmets`, `5_build`, `6_finish` with Python + bpy, numpy, opencv, shapely, mapbox_earcut, scipy. The new file is `units.blend` in the scratch folder. The user wants the whole file, no script to run in Blender.
2. One model serves several units, and the paint decides what each shows: see-through paint hides a piece or shapes it. `paint.py` cuts every piece to its painted outline, names it after the units that really show it, and drops pieces no unit shows.
3. `shape.py` compares surfaces: near-equal pieces are one object with all their units. Every distinct shield shape is kept; of weapons only the most distinct per culture (`LIMIT` in `3_held.py`).
4. Weapons and shields are lined up one by one with his own object of the same kind. New weapons and helmets are 10% bigger.
5. Helmets are cut off the heads: `helmet_edges.py` holds each helmet's edge, traced on the unrolled head; hair, face and neck go. Each is then fitted around the user's head.
6. Pteryges and cuirasses are only painted in the mod. `2c_pteryges.py` turns the 12 painted designs into closed rings of strips; `2d_armour.py` models 10 chest armours on the base body after the paint.
7. `units.py` reads from the mod's files what each unit is: its cultures (its group in the unit list, corrected by the mod's descriptions in `OTHER`) and the soldier type of its first and second weapon (its animation set). A weapon goes to the type that swings it; a shield to every type of its units, `types` lists them, first the one whose collection holds it.
8. Every object except the bodies has no material (Blender's light grey); everything has shade smooth, no sharp edges. Each object is attached to one bone, named after its first four units, with all in `units` and its cultures in `cultures`. All are hidden except one torc, one pteryges and one cuirass.
- The user does not want: facial hair, belts, cloaks, greaves, skirts, cavalry, slingers.

## Symbols
`source/symbols/`: 380 one-colour symbols, drawn by hand after the mod's shields, banners, armour, body paint and field standards; one folder per faction and per culture (SVG), `symbols of the factions.png` and `symbols of the cultures.png` show them all, `symbols.json` is for the unit maker. A "whole" one covers a shield, a "sign" sits in its middle.
- `tools/symbols/drawings.py` holds the drawings, made with the shapes of `pen.py`; `creatures.py` holds the animals, birds and people, `figures.json` their bodies, which `trace_figures.py` makes from reference drawings of the real creatures and from pictures of real ancient art in `references/` (the script says where they come from and how to add one); `trace_photo.py` crops a finished vector or drawing found online (`references/sources/`) into such a picture, nothing drawn; `symbols.txt` says where each belongs and which EB units carry it; `draw_symbols.py <folder>` writes the files. To change or add one: edit the drawing and its line, run it, then export and build the unit maker.
- Style: a clean solid silhouette with a few thin incised lines (eye, shoulder, ribs, mane, feathers), in the manner of the culture's own art: black-figure for Hellenes, spirals for Celts and Steppe, and so on. Creatures have the build of the real animal, not that of the mod's picture; the Roman eagle stands to the front with its wings stretched up, as on Roman reliefs. An original that shows nothing clear is replaced by an attested image of the same people.
- Renaming a symbol: also add its old name to `unit_maker/renamed.json`.
- A symbol belongs to a faction if a unit of the faction's own culture carries it, otherwise to that unit's culture. Where the user has moved or deleted symbols, his saved `units.json` ("moved") says so: write it into `symbols.txt` when he sends it.
- `tools/symbols/motifs.py` holds the researched ones: for every faction and culture 5 main symbols, 5 borders (rings for the shield's edge) and 5 small decorations, each with where it is attested; `draw_symbols.py` writes them to `motifs.json`.
- `tools/eb_symbols.py` rips the mod's own pictures (the originals to draw after) into a scratch folder.

## Unit maker
`../unit_maker.html`: choose a type, a faction and the objects allowed in each slot; ten animated soldiers get them at random. Units are kept in the browser and saved to `units.json` with Save file.
- After a change in the Blender file: `unit_maker/export_data.py units.blend`, then `unit_maker/build.py`. Units refer to objects by name; `renamed.json` leads the names of earlier files to today's; objects that are gone are dropped.
- Slots: bows are weapons; Shield also holds the standards, last. Weapons and shields stand under the soldier type they are for, the unit's own type first.
- Shields are painted by the page: the outer side in the faction's first colour, the soldier's symbol in the second. With no symbol ticked, the soldiers carry all symbols of their faction. The two colours belong to the faction (chosen beside its name, saved with the units; at first those of its banner in the mod); Swap colours turns them round for one unit. `export_data.py` finds each shield's outer side and which way is up.
- Swordsmen, spearmen, axemen and javelinmen get both hands raised by 0.530 x body height - hip height (human hip height after Drillis and Contini, for the short legs) through two-bone IK; pikemen, two-handers and archers keep the mod's arms.
- The page shows the materials of the Blender file (the body's fabric picture too) and Blender's own normals; do not give objects other colours, except the shields' paint.
- The Symbols view shows the symbols per faction and culture, below three red-marked rows of the researched main symbols, borders and decorations (not draggable). The star on a tile marks the faction's own symbol, one per faction, saved with the units ("emblem").
- The Symbols view: drag one to another section or to the list on the left, × deletes it (it waits under Deleted), Undo takes the last step back. It is saved with the units.
- Mixed (the standard animation) plays all idles, taunts and celebrations, each soldier in his own order and pace, blended.
- `unit_maker/template.html` is the page, `unit_maker/unit_data.json` the bones, body, objects and clips (20 pictures a second).

## Game cultures
Hellenic, Celtic, Thracian (with the Illyrians), Eastern (with Anatolia), Germanic (with the Balts), Iberian, Carthaginian, Italic, Steppe, Arabian, African, Indian. The game starts in 272 BC. It has no slingers. Textures are our own, not the mod's.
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
- `source/symbols/`, `tools/eb_symbols.py`, `tools/symbols/` -- the symbols (`motifs.json`: the researched ones), the script that rips the mod's pictures and the one that draws them.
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
The unit maker works with the user's 19 attached objects and the 391 new ones, painted shields and 380 symbols; the creatures and dragons among them are redrawn after the real animals. Boars, lions, hounds, leopard, Herakles, winged god, two riders, stooping eagle, Arethusa and the Germanic beasts are redone; Persian-style animals have no shoulder and haunch marks. Every faction and culture has 15 researched symbols, borders and decorations in red rows of the Symbols view; the star marks the faction symbol. He is making units and sorting symbols.

## Open
- The researched symbols are half redone and `draw_symbols.py` stops until every faction and culture has 15 again (5 main, 5 borders, 5 decorations, in that order in `motifs.py` TABLE). Taken out so far: plough, wreath around the club, uraeus, scarab, ankh, lotus flower, winged sun, papyrus, lotus-and-bud and cobra friezes, lyre under the horse, Boeotian shield, caetra, ancile, Battersea shield, pelta, oval shield (now the Celtic triskelion), meander outside the Greeks (Pontos, Swêboz, Rome, germanic, italic). Missing now: Koinon Hellenon 1 main; Ptolemaioi 3 main (one the eagle of Zeus), 1 border, 3 decorations; Lusotannan, Rome, Pritanoi, thracian 1 main each; Pontos, Swêboz, Rome, germanic, italic 1 border each.
- Done with found vectors (`references/sources/`): owl of Athens on a Panathenaic amphora, Makedonia's prow, the Hellenic trireme; also the open line palmette and the AX monogram.
- His example pictures (Gaeroas shield, coins of Pyrrhos, Sikyon, the Achaean League, an elephant coin, the Celtic bronze boar, the Artaxiad eagle, the owl of Athens) are in `tools/symbols/references/photos/`.
- The mod's files the scripts need (`descr_model_battle.txt`, `export_descr_unit.txt`, models_unit with TEXTURES, loading_screen/symbols, banners, MODELS/TEXTURES) are packed on his Desktop as `claude temp/ebdata.tar.zst`; stage it and unpack with Python `zstandard`. His current Blender file is `Desktop/units.blend`. Both folders are reachable through the desktop app once he grants access.
- Which symbols stay with which faction: the user sorts them in the Symbols view; when he sends his `units.json`, write its "moved" list into `tools/symbols/symbols.txt`.
- The user's review of the helmets, chest armours, pteryges and shields.
- The user's review of the 480 researched symbols, borders and decorations.
- The user's review of the redone symbols (boars, lions, hounds, leopard, Herakles, winged god, two riders, stooping eagle, Arethusa, Germanic beasts).
- Check step and shuffle clips (slots `step_*`, `shuffle_*`); their use in the game is unknown.
- Draw-call merge, engine choice.
- The spearman's `stand_to_ready` and `ready_to_stand` clips run the wrong way round: swap their names?

## Task list
- Researched symbols: for every main symbol and decoration below, find a picture of the real ancient art (coins, bronzes, vases, reliefs; museum photos or good drawings) by image search in the browser, clean it to black on transparent into `tools/symbols/references/`, trace it with an `R:` line.
- Researched symbols, general rules:
  - Main symbol, small decoration and border are separate pieces that the game will combine on the fly into shield textures; never put one inside another (no lyre under the horse of the staters while the lyre is also its own symbol, no wheel under a horse, no stars around the Dioskouroi, no wreath around a club). Check every symbol for this.
  - No main symbol in two factions or cultures (the Getai and Swêboz wolf were the same drawing).
  - Style: as the people's own art. Greeks and Easterners as on coins: flat, profile, incised lines, like the owl of Athens picture in `tools/symbols/references/photos/` (never open-winged, never filled perspective). Celts, Germans, Getai, Thracians, Lusitanians, Steppe: abstract and crude, but full of their pattern, as the Celtic boar picture. Never stock silhouettes from the internet (the QGIS animals read as stock pictures: camel, wolf, eagles, raven, stag).
  - Decorations: not solid blobs (palmette, lotus, ivy leaf); no tiny details that vanish at decoration size; far fewer palmettes and rosettes, more native things.
  - Borders: meander only for Greeks; Arverni and Germanic borders from their own art; borders and decorations everywhere were done lazily: redo them with real research.
  - No shields as patterns on shields (Celtic oval shield, Battersea shield, caetra, Boeotian shield, ancile).
  - The Ptolemies were Greek: their symbol is the eagle of Zeus; no Egyptian things (uraeus, scarab, ankh, lotus flower, winged sun, papyrus umbel).
  - The two heads (laureate head of the Arverni, head with a torc of the Aedui) are of an African man: replace with Celtic heads.
- Researched symbols to redo, by section (photos of his examples are in `tools/symbols/references/photos/`):
  - Makedonia: remove the plough; prow better; larnax palmette not solid.
  - Epeiros: oak of Dodona replace; acorn better; dove like an ancient coin (Sikyon dove photo), not in perspective, not solid.
  - Koinon Hellenon: owl on an amphora in ancient style (owl of Athens photo); Achaean monogram is an X whose lower arms form an A (photo); replace the Corinthian helmet; palmette not solid; ivy leaf.
  - Arche Seleukeia: horned horse head: horn joined to the head, with grooves; elephant head needs tusks (elephant coin photo); humped bull hump is a half ball above the neck; laurel band becomes a band of elephants; palmette; the existing lion's head symbol is horrid; the existing winged god looks gothic, make it Greek.
  - Ptolemaioi: double cornucopia better; crown of Isis better; uraeus and scarab out; its four new decorations out (ankh, lotus flower, winged sun, papyrus umbel); its main symbols are bad.
  - Arverni: laureate head (African); carnyx disconnected and wrong; lyre both a main symbol and under the horse; comma leaf weird; patterns more native.
  - Pritanoi: horse of Uffington is a set of lines; boar done (traced Celtic boar; the bronze boar photo shows a real crest); Battersea shield replace; trumpet comma like comma leaf: replace.
  - Getai: eye helmet; trumpet scroll band; eagle with a fish, stag and wolf: abstract and crude Getic art.
  - Pontos: grazing stag deformed; bow case replace; aegis simpler; harpe completely wrong; ivy leaf and bunch of grapes.
  - Hayasdan: winged sun disc and sacred tree; Artaxiad eagle: copy his gold eagle picture (photo).
  - Swêboz: war canoe rowers in the wrong place; sun horse and wagon better after the real finds; wolf same as Getai; crude art; native patterns.
  - Lusotannan: falcata.
  - Carthage: head of Tanit: a pretty woman, slim neck (looked like a thyroid); caduceus better from references; lotus flower less solid.
  - Rome: she-wolf in Roman style, not a picture from the internet; fasces better; ancile replace.
  - Aedui: head with a torc (African); horse and wheel combines main and decoration; three-horned bull: horn place, more abstract; ram-headed serpent; stag of Cernunnos more abstract with bigger antlers; small torc.
  - Baktria: Zeus looks like a girl; elephant and humped bull as above; Bactrian camel is from the internet; lotus; Herakles' face (existing symbol).
  - Pahlava: seated archer; Parthian eagle not Parthian style; tiara replace; bow case replace.
  - Saba: owl of the Sabaean coins and bolt of Almaqah.
  - hellenic: kithara, trireme, caduceus of Hermes, Herakles knot, kantharos; owls as the owl of Athens.
  - celtic: raven, boar carnyx, stag; comma leaf, small torc; add a standalone triskelion; no shield.
  - thracian: rhomphaia, rhyton, Phrygian helmet.
  - eastern: winged disc, double-bull capital, fire altar, lion of Persepolis, ibex; twelve-petal rosette.
  - germanic: all five main symbols (sacred white horse, sacred oak, boar of the Aestii, wagon of Nerthus, northern wolf); no meander.
  - He stopped reviewing at the Germans: iberian, carthaginian, italic, steppe, arabian, african, indian, Saka Rauka and Sauromatae need the same rules applied.
- Draw the mod's shield designs that no symbol has yet (found by `tools/eb_symbols.py` and symbols.txt): half-and-half with curls (Gaeroas of the Aedui, Batacorii), curls on dark (Lugoae), rings and rosette (Hypaspistai of the Seleukids and Epeiros), two eye-shapes (Baktrioi Agema), wheel sign (Hoplitai Indohellenikoi), two horse heads (Lusitanian Carthaginian Officer), ring of dots and meander rim (Aichmetai Leukanoi), griffin on an oval (Iphikratous Hoplitai, Hoplitai Indohellenikoi), hero and sea monster (Thorakitai Hoplitai), sea serpent (Agema Hellenikon), rampant lion (Lohamim Azzilim), flying eagle (Samnitici Milites), moons and bolts (Parthohellenikoi Thureophoroi), hide pattern and toothed rim (Scythian Axemen), red frames on blue (Hastati Samnitici), spread eagle (Pedites Extraordinarii), Medusa (Triarii), whole bull (Kings Elites), elephant with riders (Agema Hellenikon of the Saka), ram head (Giusim Aravim), stripes (Kirslininkas); first check each against the existing symbols of its faction.
- Javelins: take the javelins out of the mod's javelinmen models as weapons of the javelinman type; split javelin and shield where one object holds both, the shield then usable by spearmen, axemen and swordsmen of its factions; deduplicate shields.
- Javelinmen carry three of their own javelin behind the shield, pointing up, spread as now, added by the unit maker, not in the Blender file.
- Use the symbols on banners: each banner carries the faction symbol he marks with the star; the mod's standards are metal, so a cloth banner needs his photo or size first.
