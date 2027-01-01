# EB units

**STOP: no work on the shields of the "Other factions" (Aedui, Baktria, Bosporos, Numidia). Never draw, redraw, fix, cut, research or add shields or symbols for them; skip them in every pass over "all shields".**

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
3. `shape.py` compares surfaces: near-equal pieces are one object with all their units. Every distinct shape is kept, weapons and shields (thresholds in `LIMIT` of `3_held.py`). Javelins are cut off the shields that held them. Every shield is then made anew as one whole board (`board.py`): the outline of its painted sheets, left and right alike, on the mod's surface, one and a half of the soldier's eyes less 1 cm thick (his numbers), its edge in the faction's second colour, the boss in the middle laid on it, the grip behind it; what lies beside it goes. Shields are one object only when they look the same face-on (95% of the outline, in size too), are as deep and both have a boss or neither.
4. Swords, axes, clubs and two-handers keep the mod's own grip: all of one kind get one turn (their average direction onto his object of that kind) and one size, around the hand. Long weapons, bows and shields are lined up one by one with his own object of the same kind. New weapons and helmets are 10% bigger.
5. The helmets now in the unit maker (not the new ones, see `docs/helmets-handover.md`) are cut off the heads: `helmet_edges.py` holds each helmet's edge, traced on the unrolled head; hair, face and neck go. Brims, cheek pieces and flaps are taken whole as the mod's painter laid them out, and the bowl is cut where they begin, so the pieces meet as in the mod. `4_helmets.py` moulds each from the mod's head to the user's: as wide, shorter and lower as his head is, then swelled only where a corner of his boxy head would show; long triangles are halved so the bowl can follow. All faces are wound outward for smooth shading; crests, plumes, feathers, horns and knobs are the pieces that reach above the cheek pieces and do not go round the head. Quivers lose the mod's arrows and get four flat strips that stand square to the rim of its mouth and open out a little, every one inside the cut across the case at the mouth and at its foot. A quiver at the hip hangs with its mouth at least 0.86 m and its bottom at least 0.28 m high; its bottom is closed. Every quiver is turned and slid until it touches him, his side or his back, with neither case nor arrows in him (`against` in `2b_fit.py`). The Draco Bearer's model gives nothing (`LEFT_OUT` in `paint.py`).
6. Pteryges and cuirasses are only painted in the mod. `2c_pteryges.py` turns the 12 painted designs into closed rings of strips; `2d_armour.py` models 10 chest armours on the base body after the paint.
7. `units.py` reads from the mod's files what each unit is: its cultures (its group in the unit list, corrected by the mod's descriptions in `OTHER`) and the soldier type of its first and second weapon (its animation set). A weapon goes to the type whose animations its units swing it with (its shape only names it). A shield is for every type; its collection is only where it stands in Blender.
8. Every object except the bodies has no material (Blender's light grey); everything has shade smooth (sharp only where faces turn opposite ways, never on helmets). Each object is attached to one bone, named after its first four units, with all in `units` and its cultures in `cultures`. All are hidden except one torc, one pteryges and one cuirass.
- The user does not want: facial hair, belts, cloaks, greaves, skirts, cavalry, slingers.

## Symbols
`source/symbols/`: 1414 one-colour symbols: 930 shields of Europa Barbarorum 2 (`tools/symbols/eb2_shields.json`, drawn over its 2048-pixel paint) and 484 of the first mod and the user: 370 drawn by hand after the mod's shields, banners, armour, body paint and field standards, and 114 finished drawings the user picked himself (`tools/symbols/picked/`, under the last heading of `symbols.txt`; never redraw or drop them by the rules below); one folder per faction and per culture (SVG), `symbols of the factions.png` and `symbols of the cultures.png` show them all, `symbols.json` is for the unit maker. A "whole" one covers a shield, a "sign" sits in its middle.
- `tools/symbols/drawings.py` holds the drawings, made with the shapes of `pen.py`; `creatures.py` holds the animals, birds and people, `figures.json` their bodies, which `trace_figures.py` makes from reference drawings of the real creatures and from pictures of real ancient art in `references/` (the script says where they come from and how to add one); `trace_photo.py` cuts a finished vector found online (`references/sources/`) into such a picture, nothing changed; `symbols.txt` says where each belongs and which EB units carry it; `draw_symbols.py <folder>` writes the files. To change or add one: edit the drawing and its line, run it, then export and build the unit maker.
- Style: a clean solid silhouette with a few thin incised lines (eye, shoulder, ribs, mane, feathers), in the manner of the culture's own art: black-figure for Hellenes, spirals for Celts and Steppe, and so on. Creatures have the build of the real animal, not that of the mod's picture; the Roman eagle stands to the front with its wings stretched up, as on Roman reliefs. An original that shows nothing clear is replaced by an attested image of the same people.
- Renaming a symbol: also add its old name to `unit_maker/renamed.json`.
- A symbol belongs to a faction if a unit of the faction's own culture carries it, otherwise to that unit's culture. Where the user has moved or deleted symbols, his saved `units.json` ("moved") says so: write it into `symbols.txt` when he sends it.
- `tools/symbols/motifs.py` holds the researched ones: for every faction and culture 5 main symbols, 5 borders (generated from their patterns) and 5 small decorations; Rome's oak band is a main symbol, each with where it is attested; `draw_symbols.py` writes them to `motifs.json`.
- `tools/symbols/shield_tags.txt` says how each symbol (full shields and signs; one without a line is one main symbol) and a few researched pieces are taken apart: main, secondary symbols, whole designs, field divisions, and the borders, bands and routes (cross arms, half circles) with the rows of their pattern. `shield_parts.py` cuts the figures from the symbol's own vectors: a main is one piece whatever it is made of ("main each" where a symbol holds several figures; there a figure under half the biggest one's height is a secondary symbol), a mirrored pair is one figure in two slots, copies round the middle all turn the same way to it. There are no centre pieces: a round piece in the middle is a main. The square boss covers of the mod are left out of the drawings (NO COVERS in `drawings.py`).
- Borders are never cut from a picture: `borders.py` generates each from its unit ("line 2 . 3 key 8" = a line 2 thick, a gap of 3, a key 8 high), the cut ones and the researched ones alike; lines belong to the pattern they stand by. A new pattern is a line in its `KINDS`.
- Each symbol's layout (slots and routes) is kept; `motifs.py` adds its pieces under its first home, and the unit maker keeps them wherever the symbol is. To change how a symbol is taken apart: edit its tag line, run `draw_symbols.py` (7 minutes), `unit_maker/add_shields.py` and `unit_maker/build.py`, and look at it with Taken apart in the Shields view.
- `tools/eb_symbols.py` rips the mod's own pictures (the originals to draw after) into a scratch folder; `tools/eb1_originals.py` ties a picture to its drawing.
- `tools/eb2_shields/` does the same for the shields of Europa Barbarorum 2 (about 1900 designs, one folder per faction, and per people for shields of many factions): scripts 1 to 4 in order, usage at the top of `1_draw_all.py`. 5 to 7 trace them in one colour (`paint_trace.py`), choose the best drawing of each and one of each design (`traces.json.xz`); `tags.py` and `8_review.py` (`review.txt`) make of the traces what written marks settle on (`traced.json`). `drawings.txt` is the one place that says how a shield is drawn and taken apart: `number marks | parts`; `9_draw.py` (its top explains a line) draws it: marks are in `marks.py`, figures are taken from the paint by their colours (`paint.py`), borders, wreaths, half circles, lines and bands are laid from the parts (`lay.py`), then `eb2_shields.json` is written; then `draw_symbols.py`, `add_shields.py`, `build.py`. Steppe, Arabian and Indian shields are left out, and so are plain, hide and embossed ones that give no clean drawing. The mod is on his PC in `Steam/steamapps/common/medieval ii total war/mods/ebii`; the scripts run there through the desktop app's shell, read-only.
- Rules for the researched symbols:
  - Only finished vector images found online, used as found; none found means another attested symbol is searched (see WARNINGS). Factions keep their own borders; each culture has borders drawn after real pattern images of its own art.
  - Main symbol, small decoration and border are separate pieces that the game will combine on the fly into shield textures; never put one inside another (no lyre under the horse of the staters while the lyre is also its own symbol, no wheel under a horse, no stars around the Dioskouroi, no wreath around a club).
  - No main symbol in two factions or cultures (the Getai and Swêboz wolf were the same drawing).
  - Style: as the people's own art. Greeks and Easterners as on coins: flat, profile, incised lines, like the owl of Athens picture in `tools/symbols/references/photos/` (never open-winged, never filled perspective). Celts, Germans, Getai, Thracians, Lusitanians, Steppe: abstract and crude, but full of their pattern, as the Celtic boar picture. Never stock silhouettes from the internet (the QGIS animals read as stock pictures: camel, wolf, eagles, raven, stag).
  - Decorations: not solid blobs (palmette, lotus, ivy leaf); no tiny details that vanish at decoration size; far fewer palmettes and rosettes, more native things.
  - Borders: meander only for Greeks.
  - No shields as patterns on shields (Celtic oval shield, Battersea shield, caetra, Boeotian shield, ancile).
  - The Ptolemies were Greek: their symbol is the eagle of Zeus; no Egyptian things (uraeus, scarab, ankh, lotus flower, papyrus umbel), except the winged sun of Egypt the user picked.

### Reading a shield (his rules, for every shield)
- A shield is a template of parts (main symbol, secondary symbols, borders, lines, half circles, fields), never one whole pattern, unless its lines are woven into each other.
- Every border is there, each with its own real pattern and place, inner ones too; nothing is replaced by a similar one. A wreath is a border of two branches from the foot up, open at the top. Light dots or waves on a dark band stay open in the band.
- Lines and half circles are pattern lines: straight and wavy lines beside the rib too.
- A symbol on a disc of another colour is one main symbol with its disc: the disc dark, the figure left open in it.
- A ring is never a main symbol: every closed line, ring of dots or lozenge frame round the middle is a border (`ring` in the tags).
- The reading says only what the template is made of: how many borders (a border of several lines is one border), bands, mains and secondaries, where they stand and how wide, and whether symbols swap colours with a divided field; never what is painted.
- Circles that reach the edge are bands of half circles; circles that stand free in a ring are secondary symbols, each with the star or dots in it one symbol.
- What lies in the hollow of a symbol (the dot in a half moon) and a bunch of dots are one symbol.
- What stands on both sides of a single main is secondary. Twins that differ a little are drawn the same.
- Every wreath and wave has the pattern of its own original (leaf shape, size, number of leaves: `borders.py`); the stems of a wreath's branches cross at its foot. Triangles point the way they do in the original.
- Parts that do not touch in the original do not touch in the drawing.
- Two colours side by side or in quarters are a divided field; the symbols of each part are symbols of their own, the same one twice is one symbol.
- The rib, the boss and its plates are never drawn (EB1: cut out by the list NO BOSSES in `drawings.py`); the design behind them is finished: rays, stems and wings go on and meet in the middle, a body is closed (`*a,b,hub` in `drawings.txt`, `fi` and `hu` in `marks.py`, meet, fill and tile in `drawings.py`).
- Figures stand upright: turn the whole shield when its picture lies on its side.
- An outer and an inner crescent are one symbol; two reversed twins are one symbol with a mirrored copy.
- Half circles belong to round shields only; their ends run on to the shield's edge, or right to its border when there is one.
- Borders, half circles and bands never touch each other or the main symbol: there is always room between them.
- A template gives only what it has: one with only borders makes shields with only borders.
- Nothing is hidden: both colours of a divided field show in every picture of it.
- No crumbs: wear of the paint is not drawing.

### Redesigning a whole shield
Every whole shield has these fields in `symbols.json` (and in the page's data): `set` = eb1, eb2 or user (his own picks, never redraw); `living` = an animal, a person or a face is on it (red tag on the page); `original` = the mod's own picture; `no` and `by` (home -> its units) for EB2. The page shows drawing and original side by side in the tooltip.

| | EB2 (purple edge, 930) | EB1 (yellow edge, 370) |
|---|---|---|
| Found by | the number behind its name on the page (`Agema Basilikon 1582` = 1582) | its name (small letters) |
| Original | `tools/symbols/originals/eb2/<number>.webp`; the mod's own mesh and texture file are named in `eb2_shields.json` | `tools/symbols/originals/eb1/<name>.webp`, listed in `tools/symbols/eb1_shields.json`; `what` says if it is a shield or a banner, armour or body paint; null = 6 without a picture (running hound, running wave band, crescent band, small hexafoil, crossed bones; the draco is a 3D model in the mod) |
| Drawing | its line in `tools/eb2_shields/drawings.txt`, before the bar (explained at the top of `9_draw.py`) | `tools/symbols/drawings.py`, creatures in `creatures.py` |
| Taken apart by | the same line, after the bar | `tools/symbols/shield_tags.txt` |
| Then run | in `tools/eb2_shields`: `tags.py` and `8_review.py` (1 minute, once per checkout), `9_draw.py <numbers of the changed shields>` (seconds; it leaves all others as they are) | nothing |

Then for both, from `tools`: `ACC_MODELS=<empty folder> python3 symbols/draw_symbols.py ../source/symbols` (7 minutes), then `unit_maker/add_shields.py` and `unit_maker/build.py`. Run the long ones in the background: one command may be cut off after 10 minutes. Never rename a symbol: his saved file finds it by name.

- Whose shield it is (EB2): `tools/eb2_shields/homes.py`, from the mod's unit lists (`mod_lists.json.xz`). A shield belongs to the people of the unit that carries it: a faction of that people that has the unit, else that people's culture; a faction that only hires the unit does not get it. Wrong home = change the unit's people in `native()`, run `homes.py` alone, then the steps for both.
- `twins_and_living.json`: `same` = numbers of the same painted design, checked by eye; `living` = those with an animal, a person or a face.
- The pictures in `originals/eb2` are 640 points wide where the mod's own paint is finer (275 shields), else 320; the mod's paint is about 520 points across a shield, not more.
- To tie an EB1 drawing to another original: `tools/eb_symbols.py`, then `tools/eb1_originals.py` (steps at its top). They need his folder `C:\Rome - Total War\EB\Data`; run the first on his PC in its shell (3 minutes; the scripts can be fetched there from GitHub).

## Unit maker
`../unit_maker.html`: choose a type, a faction and the objects allowed in each slot; ten animated soldiers get them at random. Units are kept in the browser and saved to `units.json` with Save file.
- After a change in the Blender file: `unit_maker/export_data.py units.blend`, then `unit_maker/add_shields.py` (the pieces, the full shields' layouts and the shields seen face-on), then `unit_maker/build.py`. After a change of the symbols: `draw_symbols.py source/symbols`, then `add_shields.py` and `build.py`. Only the mod's pieces go in, not his own. Units refer to objects by name; `renamed.json` leads the names of earlier files to today's; objects that are gone are dropped.
- Slots: bows are weapons; Shield also holds the standards, last. Weapons stand under the soldier type they are for, the unit's own type first; shields under Small, Medium and Big, for every type.
- Shields are painted by the page: the outer side in the faction's first colour, the soldier's symbol and the edge in the second, the inner side in the first. With no symbol ticked, the soldiers carry all symbols of their faction. The two colours belong to the faction (chosen beside its name, saved with the units; at first those of its banner in the mod); Swap colours turns them round for one unit. `5_build` marks each shield's outer and inner side and its frame (middle, right, up, out).
- How a shield is held (`holds` and `hang` in `export_data.py`): the soldier type decides, never the shield. Swordsmen, spearmen, axemen and javelinmen have it on the hand, pikemen, archers and two-handers on the forearm, as most of the mod's units of each type. In ready it stands upright and looks straight ahead; the other clips of the fight keep that turn on the arm. On the march it looks away from the chest, its bottom going back (22 degrees). It never moves along the arm. It is as near as can be: fist and body may be inside the board, never out of its outer side; a fist that holds the weapon (pikemen, archers, two-handers) stays behind its inner side. The axeman's left arm is turned at the shoulder in all of his fight (`draw_in`), so that in ready his hand is where the swordsman's is; the movements are the mod's.
- Swordsmen, spearmen, axemen and javelinmen carry their shields 0.530 x body height - hip height (25 cm) higher on the arm than the mod (human hip height after Drillis and Contini, for the short legs), but with the top at the neck at most when they stand, walk or are ready; the arms move as animated. Do not lower shields for the hit animations.
- The page shows the materials of the Blender file (the body's fabric picture, with its two eyes, too) and Blender's own normals; do not give objects other colours, except the faction's: shields painted, helmets and quivers in the first colour, their plumes, crests and arrows (the 'second' triangles) in the second.
- The Symbols view shows the symbols per faction and culture, below rows of pieces by role: borders (along the edge), bands (everything of that kind inside: half circles, lines, bands across), main symbols, secondary symbols, full patterns and field divisions, then the whole shields, each with how its template is read (`explain`, section READING) and a one-line comment; yellow edge = whole shield of EB1, purple = of EB2, green = cut from a shield of either mod, red = researched, none = his own picks; a red tag marks animals and persons. An EB2 shield is named after the home's own unit that carries it, with its number. The mouse over a whole shield or a piece shows the shield's drawing, the mod's original, the shield taken apart, how it is read, and what was cut from it. Export comments copies all his comments and saves `comments.txt`: what each is about (EB 2 number for its shields), his words, how it is read now; they are kept in the browser and in Save file too. A cut piece follows its shield when that is dragged to another home; when the shield is deleted there, the pieces stay. The star on a tile marks the faction's own symbol, one per faction, saved with the units ("emblem").
- The Shields view shows 24 example shields per faction and culture, in three rows of 8 for units of level 1, 2 and 3: its symbols (full shields and signs the Symbols view keeps under it) are taken in turn as templates, each on the next of its shield shapes, filled with the pieces kept there; the rules are at the top of its section in `template.html` (a border round the middle keeps the main inside it; a secondary symbol is never smaller than its finest line can be seen, `fine`; main subject first, alone in the middle and as big as the room lets it; secondary symbols never tiny and where the free room is, long plants bent along the edge; the boss on the round middle of a circular piece; a border as thick as its route in the template and only where its lines still show, a wreath as two branches; no circular piece on long shields; half circles only on round shields, secondary symbols inside them; a border template with nothing in it stays empty). Remake composes again; below, always open, each symbol taken apart, with its pieces in the colours of their roles, a red cross on each main, the second colour of a divided field and the lines its borders are laid on; tapping one makes Remake use only its layout. The mouse over a made shield shows its template and the pieces used; every shield has a comment line.
- The Cut view: per home the pieces, and the whole shields, that look almost the same side by side (`unit_maker/alike.py` finds the pairs, limits per row at its top; the same border in another width is no twin); a tick keeps one there, unticking takes it out of that home only.
- Pergamon, Boii, Belgai, Lugia, Arevaci, and of the other factions Bosporos and Numidia, come from the second mod; they have symbols but no weapons or shields of their own, so the Shields view gives them the shield shapes of their culture (Numidia those of Carthage, `KIN`). Their first colour is the mod's.
- The Symbols view: drag one to another section or to the list on the left (with the right mouse button: a copy), × deletes it (it waits under Deleted), Undo takes the last step back. It is saved with the units.
- Mixed (the standard animation) plays all idles, taunts and celebrations, each soldier in his own order and pace, blended.
- `unit_maker/template.html` is the page, `unit_maker/unit_data.json` the bones, body, objects and clips (20 pictures a second).

## Game cultures
Hellenic, Celtic, Thracian (with the Illyrians), Eastern (with Anatolia), Germanic (with the Balts), Iberian, Carthaginian, Italic. The user deleted the African, Illyrian, Anatolian, Caucasian and Galatian cultures: what was only theirs waits under Deleted in the Symbols view (the African units' things stay under All cultures). Steppe, Arabian and Indian, and the EB factions Saba, Saka Rauka and Sauromatae, are not in the game. The game starts in 272 BC. It has no slingers. Textures are our own, not the mod's.
Factions, by culture as in the dropdowns: Makedonia, Epeiros, Koinon Hellenon, Arche Seleukeia, Ptolemaioi, Pergamon; Arverni, Pritanoi, Boii, Belgai; Getai; Pontos, Hayasdan, Pahlava; Swêboz, Lugia; Lusotannan, Arevaci; Carthage; Rome. Other factions, no work on them: Aedui, Baktria, Bosporos, Numidia.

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
- `source/symbols/`, `tools/eb_symbols.py`, `tools/eb2_shields/`, `tools/symbols/` -- the symbols (`motifs.json`: the researched and cut pieces, `layouts.json`: the layouts of the full shields), the script that rips the mod's pictures and the one that draws them; `tools/symbols/originals/` -- the mods' own pictures of the shields; `tools/eb1_originals.py` -- ties the EB1 drawings to them.
- `output/units animations to import.zip` -- the finished packs (8 unit folders, 624 task files, 8 unit lists, `all_units_list.txt`, `_MODEL.cas`, `_SKELETON`), paths set for `c:/users/w34088/desktop/units animations to import`.
- `blender/unit_original.blend` -- the user's first rig and mesh. `blender/unit_nolift.blend` -- the same with leg weights fixed and the pelvis lift removed. `blender/units.blend` -- the user's file with his present body (narrower head, smaller nose); its weapons, shields and helmets are older than the unit maker's, so take only the body from it: `unit_maker/export_data.py blender/units.blend body`, then `unit_maker/build.py`. It holds BASE BODY.001 (342 triangles), one 16-bone Armature with an NLA track per unit type, weapons, shields and armour in one collection per unit type, each object parented to its bone, a second "base armature", and 3072 unused actions.
- `blender/reweight_legs.py` -- sets the leg weights of BASE BODY.001 from the knee and ankle pivots (blend only across each joint). `blender/remove_pelvis_lift.py` -- the pelvis fix as a script. `blender/import_animations.py` -- the NLA import script; set `ANIM_FOLDER` first.
- `unit_maker/unit_factions.json` -- the factions each unit belongs to (owners that share one of its cultures), written by `tools/accessories/units.py` run alone; tile names and tooltips show only the chosen faction's units (generals, missing from the mod's list, go by the object's culture).
- `blender/eyes.json` -- where his eyes are on the body: distance from the middle, height, radius. `blender/fabric_body.png` -- the body's picture with them painted on.
- `blender/make_tile.py` -- turns a fabric photo into a tileable image (`blender/fabric_tile.png`). `blender/bake_fabric.py` -- gives BASE BODY.001 a "Fabric" UV layer and material and bakes the tile onto it in 3D (3 m per tile, 2048 px), so UV seams do not show, on average 1.6 times as bright as the "skin" material; writes `fabric_body.png`, which must sit beside the blend. Run it after `reweight_legs.py`.
- `docs/animation-files.md` -- how the mod's files and `descr_skeleton.txt` work, prefix meanings, family overrides, how clips were chosen.
- `docs/helmets-handover.md` -- the new helmets: the copy process, the parts he wants changed, the checks.
- `tools/helmets/` -- the new helmets: the cut out of the originals (`cut.py`; scaling is still to be written) and the page he judges them on (`page.py`).
- `source/helmet_originals.zip` -- the 105 paints, the 17 generals' models and the two mod tables the helmets come from.
- `output/helmets_old_new.html` -- the page: original beside ours, as turnable models. It still shows the refused, bent helmets.
- `tools/accessories/look_helmets.py` -- pictures of every helmet beside the mod's painted head it comes from.
- `references/todo/` -- his pictures for open requests.
- `docs/iwte.md` -- IWTE facts and task-file format.
- `docs/rig-notes.md` -- the rig, the fixes, how to bone-parent a weapon.

## Rebuild or change the clips
1. Unzip `source/chosen_EB_animations.zip` into an empty folder.
2. `python3 tools/make_unit_packs.py <that folder> source/descr_skeleton.txt "<out>/units animations to import" "c:/users/w34088/desktop/units animations to import"`.
3. Zip the result into `output/`.
- A new unit type: add a line to `UNITS` (skeleton type, override folder, charging death file).
- Other clips (horse, elephant, siege, testudo, ladders, naval): remove the slot from `SKIPPED_SLOTS` or add a skeleton type; their files are in the zip, nothing was deleted.

## Now
All 930 EB2 shields are drawn and read as templates; his first comments are worked through for every shield like the ones he named. The unit maker explains every symbol's template, shows it taken apart, and takes a one-line comment on each symbol, piece and made shield. Saba, Saka Rauka, Sauromatae and the steppe, Arabian and Indian peoples are out of the game. His saved symbols file is written into `symbols.txt` and `motifs.py` (his deletions gone, his moves done, his order kept). Found vectors are traced from the picture enlarged before the cut, so their edges are smooth. Every symbol is taken apart by its tags (`shield_tags.txt`) into pieces by role, with borders generated from their patterns and laid along routes; the Carthaginian culture's symbols and pieces belong to Carthage; the Shields view composes example shields after the layouts of the symbols each home keeps. Weapons go by their units' animations, every distinct one is kept, swords, axes, clubs and two-handers keep the mod's grip with one turn and size per kind; his own pieces are out of the unit maker; shield insides take the field colour; swords, axes, clubs and two-handers are 1.4 times the mod's size; the Draco Bearer is out; helmet tiles fill their picture; edges where faces turn opposite ways stay sharp; quivers hold four flat arrows that open out; helmets and quivers take the faction's colours; the body has two white eyes under the brow line, beside the nose; tiles name all carriers when none is in the faction. Helmets keep the mod's shape on his head, whole and smooth; shields are whole thick boards that every type holds in its own way, fixed to the arm, listed by size; eyes are a third bigger; quiver arrows stay in the mouth. The unit maker was built from a units.blend rebuilt in the cloud by steps 1-6 from his Desktop `units.blend`, then `blender/bake_fabric.py`; his Desktop has no copy of it.

## Open
- The new helmets are to be plain copies of the originals; none is made yet, the 100 on the page are refused (`docs/helmets-handover.md`).
- The unit maker shows his new body, but its helmets are still those made for the first head.
- Do not raise the left fist alone to the middle of the shield: he refused it (one arm looks shorter).
- Put the rebuilt Blender file on his Desktop (needs write access), or rebuild it with steps 1-6 and the fabric bake as in Now.
- Rebuilding in the cloud: stage `Desktop/claude temp/ebdata.tar.zst` and `units.blend` from his PC (read-only Desktop grant), `pip install bpy shapely mapbox_earcut zstandard`; ACC_MODELS = the 147 models of `source/foot_unit_models.zip` plus the SPARE ones and a real TEXTURES copy; ACC_BLEND = his `units.blend`, ACC_PREV = the last rebuilt file, to keep the objects' names (his Desktop has none now: number names as in `unit_data.json`, and lead changed names in `unit_maker/renamed.json`); then steps 1-6, `blender/bake_fabric.py`, export_data, add_shields, build.
- His example pictures (Gaeroas shield, coins of Pyrrhos, Sikyon, the Achaean League, an elephant coin, the Celtic bronze boar, the Artaxiad eagle, the owl of Athens) are in `tools/symbols/references/photos/`.
- The mod's files the scripts need (`descr_model_battle.txt`, `export_descr_unit.txt`, models_unit with TEXTURES, loading_screen/symbols, banners, MODELS/TEXTURES) are packed on his Desktop as `claude temp/ebdata.tar.zst`; stage it and unpack with Python `zstandard`. His current Blender file is `Desktop/units.blend`. Both folders are reachable through the desktop app once he grants access.
- Which symbols stay with which faction: the user sorts them in the Symbols view; when he sends his `units.json`, write its "moved" list into `tools/symbols/symbols.txt`. A shield he deleted leaves its pieces behind: keep them when writing that file into the repo.
- The user's review of the whole shields and how each type holds them, chest armours and pteryges.
- His two linked photos of how Celts carry shields (BBC, Guardian) could not be opened from the cloud; the hold follows his words and the Caturiges shield.
- The user's pruning of the near twins in the Cut view, then his saved `units.json` ("moved", "cut") written into `symbols.txt`, `motifs.py` and `eb2_shields.json`.
- The user's review of the shields after his first comments: borders, readings, designs finished behind the boss, figures taken again from the finer paint. Weakest: the winged youth with the torch (1353), and those whose woven or cut-off paint is only cleaned (1525, 1530, 1534, 1553, 1565, 1720, 1029, 1030, 1040).
- About 480 painted EB2 shields that a faction's own units carry were never drawn (the tracing dropped shields whose pattern is faint on the board, and many are plain); only Hayasdan's were looked through and added.
- The EB1 shields have lost their bosses and ribs, but are otherwise not yet read by the same rules.
- His comments come as `comments.txt` (Export comments): each names a symbol, a piece or a made shield, with his words and how it is read now. Treat each as a rule for every shield like it, not only the one named.
- Shields that are only a field pattern (chequer, stripes: EB2 778, 952, 1059; EB1 leaf and waves) make one variation only.
- Cut pieces changed name or are gone since inner lines became bands and rings became borders: pieces he had deleted or moved may be back; when he sends his `units.json`, compare its "moved" with the pieces of today.
- A few templates are slow to make (EB2 742: 8 seconds for its 24 shields).
- The user's review of the reworked shield maker: every symbol taken apart (Taken apart, red cross = a main), the generated borders, and the shields composed from them.
- Check step and shuffle clips (slots `step_*`, `shuffle_*`); their use in the game is unknown.
- Draw-call merge, engine choice.
- The spearman's `stand_to_ready` and `ready_to_stand` clips run the wrong way round: swap their names?

## Task list
- Light and dark turned round for variety (leaves, triangles, waves light on a dark band; a main light on a dark disc or dark on a light one): only after his yes.
- Read the EB1 shields by the rules of Reading a shield, as was done for EB2.
- Redesign the whole shields he names, animals and persons first.
- Helmets: make all 100 as plain copies, change only the parts he ordered (`docs/helmets-handover.md`).
- Helmets, once he accepts them: into the unit maker with his new head.
- Dynamic shields in the game, made the way the unit maker's Shields view makes them.
- Use the symbols on banners: each banner carries the faction symbol he marks with the star; the mod's standards are metal, so a cloth banner needs his photo or size first.
