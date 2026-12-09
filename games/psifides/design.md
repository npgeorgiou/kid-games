# Psifides (Ψηφίδες): design doc

Status: draft

## Sources

Read (step 1): `docs/design-rules.md` (all); `docs/brief.txt` parts 1, 2, 3, 5, 7 (Psifides has no catalogue entry in part 4: it is an owner addition); `docs/proposals.md` "What Tower Builder taught"; `docs/sounds.md`; `tools/ui-design/README.md` (all); `games/el-greco/README.md` and `lib/layout.json` (pencil brush, outline pages); the owner's `paper_mosaics.zip` (a script that lays a photographed stained-glass texture, `overlay.png`, over each flat colour in Overlay mode to print A4 sheets); the owner's `Final_palette.csv` (82 colour families in 12 groups, up to 10 shades each) and `colorlisa_5color_catalog.csv` (132 artworks, 5 colours each; saved in `tools/palettes/`).

Researched (step 2):
- Glass is cut by scoring a line and then snapping it along the line: [Glass cutter, Wikipedia](https://en.wikipedia.org/wiki/Glass_cutter); [Bullseye Glass, Glass Cutting Basics](https://www.bullseyeglass.com/glass-cutting-basics/); [This Old House, how to cut glass](https://www.thisoldhouse.com/how-to/how-to-cut-glass).
- Glass hit at a point breaks with radial cracks running outward from the point, and concentric cracks in roughly circular straight segments that end in radial cracks: [NIST, ASTM C1256 glass fracture features](https://www.nist.gov/document/glassfracturespdf). The number of radial cracks depends on impact speed, plate thickness and material, and the cracks are spread fairly evenly around the point: [Phys. Rev. Lett. 110, 174302](https://link.aps.org/doi/10.1103/PhysRevLett.110.174302) and its open copy [HAL](https://hal.archives-ouvertes.fr/hal-00857239/file/window.pdf).
- Mosaic tesserae of glass (smalti) are shaped by hand with a hammer (martellina) and a hardy (tagliolo); Byzantine glass tesserae were set at different angles to catch and throw back light: [Ravenna Cittadelmosaico, the words of mosaic](https://www.ravennacittadelmosaico.it/en/story/the-words-of-mosaic/); [National Gallery of Art, Byzantine mosaic](https://nga.gov/features/byzantine/mosaic.html).
- Byzantine gold tesserae are two layers of glass with gold leaf between them: [Smarthistory, Byzantine art](https://pressbooks.pub/smarthistoryguidetobyzantineart/?p=237).
- Greece's great Middle Byzantine mosaics are at Hosios Loukas (Boeotia), Nea Moni (Chios) and Daphni (Attica), 11th century, on gold grounds (UNESCO World Heritage, 1990): [UNESCO 537](https://whc.unesco.org/en/list/537); [Britannica, Middle Byzantine mosaics](https://www.britannica.com/art/mosaic-art/Middle-Byzantine-mosaics).

## 1. Sheet

You are a mosaic maker in a Middle Byzantine workshop in Greece. You take a piece of coloured material from the colour shelf: either a big sheet of stained glass or a smalti (a small glass tile). You break it, by tapping it so it shatters the way real glass does, or by drawing a line to split it exactly where you want. You keep the pieces in drawers, one per colour, take them out again, magnify them, cut them further, throw some away, and turn and lay the others on a drawing, until the drawing is filled with colour; the drawing stays in view the whole time. Nothing is lost when you do it wrong: pieces can be moved again or put away. What gets in the way is only your own eye: the shards come out in shapes you did not plan, and you have to make them fit.

| Row | Content |
|---|---|
| Fantasy | A mosaic maker of the 11th century who turns coloured glass into a picture. (period: new) |
| Toy | Tapping glass and watching it shatter; drawing a line and seeing the sheet split along it; sliding and turning the shards on the table. |
| Seconds loop | Choose a colour, take the material, break it, drag a piece, turn it, drop it on the mosaic (or in a drawer or the bin). |
| Minutes loop | Choose a drawing (ready-made or drawn with the pencil), fill it with pieces, look at it finished. No failing: he stops when he is happy. Retry is undo or moving pieces. (new) |
| Days loop | Finished mosaics are kept and shown again. (no gallery: Claude's guess, owner asked for a guess; the mosaic stays on its drawing until he starts another) |
| Mechanics | See part 2, core mechanics. |
| Dynamics | Big shards cover fast but fit badly; small shards fit well but take many tries; a colour choice changes the whole picture; the glass swirl runs on from one shard to the next if he keeps neighbours together. |
| Kinds of fun | Aims at: sensation (breaking, light in the glass), expression (colour and arrangement), discovery (how glass breaks), fantasy (the mosaic maker). Not: challenge, narrative, fellowship. Pastime: yes. |
| Competence | A break starts exactly where he tapped or drew; a piece follows his finger and turns under it; the glass swirl runs through neighbouring pieces. |
| Autonomy | He chooses every colour, where to break, where each piece goes and how it turns; the drawing is his own or a ready-made one. |
| Relatedness | He shows the finished mosaic to someone. (new; nothing else planned) |
| Mastery | Optional: cover a drawing leaving only thin gaps between pieces; use shards cut from one sheet so the swirl continues. (new) |
| What would kill the fun | Pieces too small to grab; breaks that look random or all the same; rotation fighting the drag; a screen cluttered with palette and buttons; pieces piling up with no way to tidy them; lag with hundreds of pieces. |
| Prototype must answer | (1) Is the tap break fun, and are the shards big enough for his fingers? (2) Does he turn pieces with two fingers (touch) and the wheel (PC)? (3) Does he understand drawing a line to cut? (4) Does he fill a whole drawing, or stop early? (5) Is the Move button understood, or does he try to drag in Break mode? (6) Does he find the drawers and take pieces out again? (7) Is the dark work surface over the mosaic clear, or does he think the mosaic is gone? |

## 2. Full design

**Player role and fantasy.** The mosaic maker above. The appeal is the physical feel of glass and the picture growing under his hands.

**Core loop.** Pick a colour on the shelf, the material appears on the table, break it, take a piece, turn it, place it on the drawing, repeat; when he likes the picture he picks a new drawing.

**Core mechanics (every action and its result).**
1. *Colour shelf.* The 12 colour groups of the owner's palette; tapping a group shows its families and shades as swatches; tapping a swatch makes it the current colour. (Palette: owner's.)
2. *Material.* Two kinds, chosen by a button: **glass** and **smalti**. Taking one puts it on the work surface (mechanic 8): a big sheet of glass (about a third of the drawing's width; exact size set in the prototype), or one smalti at its usual shape (a small chunky irregular square). Material is unlimited. (unlimited: new)
3. *Look.* Glass is the flat colour with the owner's photographed glass texture blended over it in Overlay mode (as in the paper mosaics); a shard keeps the part of the texture it was cut from, so the swirl continues across neighbours. Smalti are solid colour with a lit edge and a small gleam. (smalti look: new)
4. *Break by tap.* A tap on glass or smalti is an impact at that point: radial cracks run from the tap to the edge, evenly spread with small random differences, and straight concentric crack segments join them at one or two distances from the tap; every closed area between cracks becomes its own piece. (sources: NIST; Phys. Rev. Lett. Counts and distances are set in the prototype: new. Glass and smalti break by the same model: owner said he breaks both; the real smalti is cut by hammer and hardy, so a straight cut is the line break below.)
5. *Break by line.* Dragging across a piece draws a score line; on release the line is extended to the edges of every piece it crosses and each splits in two along it. (source: scoring; extension: new)
6. *Move button.* Break mode: a tap breaks, a drag draws a line. Move mode: a drag moves a piece. One button switches; it shows the mode it is in. (owner)
7. *Drawers.* There is one drawer per colour, on the left edge. A piece is put away by dropping it on its colour's drawer (a piece dropped on a drawer of another colour goes back where it was). Tapping a drawer opens it: its pieces lie out on the work surface; tapping it again, or the drawer-closed picture, shuts it. Pieces are taken out by dragging them. Drawers keep their pieces from one session to the next. (kept: new)
8. *Work surface.* Whenever a drawer is open or a sheet or piece is loose, a slight dark overlay lies over the mosaic, so the mosaic stays visible underneath while he works on pieces: taking, breaking, magnifying, cutting, moving. Dropping a piece on the mosaic area places it in the mosaic; with no loose pieces and no drawer open the overlay goes away. (owner: for now; there is no other screen)
9. *Magnify.* Two fingers moving apart or together (touch) or the mouse wheel (PC) zoom the work surface in and out around the fingers or the cursor, so small pieces can be seen, cut and placed. Whether the wheel zooms or turns: open question 1.
10. *Turn.* A piece turns by two fingers twisting on it (touch); on PC see open question 1. No other way to turn. (owner: no one-finger handle; this goes against the rules "no multi-touch-only gestures" and "tap and drag only" in `docs/design-rules.md` and the UI README; the owner decided.)
11. *Throw away.* Dropping a piece on the bin puts it away for good: it dissolves into specks. The bin is a picture of a bin. Undo brings it back. (bin: new)
12. *Placing.* A piece lies where dropped, on top of those below; there is no snapping and no rejecting (owner). A placed piece can be picked up again. A lifted piece casts a bigger shadow, a placed one a small one.
13. *Drawing.* A ready-made outline drawing is faint guide lines under the pieces, as in El Greco's coloring pages; or he draws his own with the pencil: El Greco's "Pencil and charcoal" tool, 4th brush (`c)_Pencil-3_Large_4B`), copied alone into Psifides. (pencil copy: Claude's guess, owner asked for a guess; change if wrong)
14. *Undo.* One undo button steps back any action (a break, a move, a placement, a drawer drop, a throw, a pencil stroke).
15. *Clear.* A grown-up control, behind the grown-up gate. Not in his reach. (UI rules)

**Objective and success.** No required goal: free creation. Optional goal: cover the drawing. A picture is "finished" when he says so by tapping the done button, which shows the finished mosaic alone for a moment with a glimmer. (done: new)

**Level structure.** No levels in the first version. The "levels" are the drawings: ready-made ones in an order from easy to hard (few large areas, then many small ones), as El Greco orders them (`lib/page-order.txt`), plus his own pencil drawings. Starting state: empty table, the chosen drawing, glass chosen, a colour preselected. Ending: he taps done.

**Difficulty curve.** Introduced one rule at a time through the drawings: (1) first drawings only use whole sheets and smalti; (2) tap break; (3) line cut; (4) turning. Never forced; all tools are available from the start, and the ghost hand shows the next one. (cue plan: new)

**Game elements.** Glass sheets and shards; smalti; the work surface; the mosaic and its drawing; the colour shelf; the drawers; the bin; the tool buttons (Move, Pencil, Drawings, Undo, Done); the ghost hand; the finished-mosaic view.

**Player feedback.** The sheet drops in with a soft glass sound; tapping shows the cracks spreading outward quickly (about 0.3 s) before the shards separate; the cut line shows as a bright score line that opens; a lifted piece lifts with a shadow; a placed piece settles with a small clink; turning shows the piece turning under the fingers. Every sound starts with its picture.

**Failure, retry and recovery.** There is nothing to fail. A bad break: undo. A bad place: move again. A piece thrown by mistake: undo. Pieces too small to grab: magnify, or a touch within a finger's width takes the nearest piece. (nearest-piece: new)

**Session length and replayability.** A natural stop at "done". New drawings and new colour combinations make a new picture each time; his own pencil drawings make it endless.

**How quantities are shown.** No numbers: the amount of material is unlimited; how much of a drawing is covered is seen on the drawing itself.

**Screens and buttons.** One screen (wireframe in grey blocks): the mosaic with its drawing fills the middle; the colour shelf and the drawers sit on the left edge; the tool buttons (Move, Pencil, Drawings, Undo, Done) and the bin sit on the right edge, each at least 2 x 2 cm, nothing touchable at the bottom edge. The slight dark work surface covers the mosaic while pieces are out. The Drawings screen is a wall of pictures to tap. Icons come from `tools/icons/` packs; where none fits, the owner is asked. No text.

**Cues and voice lines.** Cues (in `cues.json`, written at build): colour chosen, sheet appears, break, line cut, piece lifted, piece placed, piece turned, drawing chosen, done. Voice lines: none are needed to understand the game. (new)

**Sounds.** Glass touch, glass break (crack, then shards clink), score line (a scratch), smalti tap, piece placed, done. The owner supplies and normalises them; code hooks only. (as `docs/sounds.md`)

**Period and place.** Middle Byzantine Greece, 11th century, with the mosaics of Hosios Loukas, Nea Moni of Chios and Daphni as the model; the drawings should come from that world (open question 4). The colours are the owner's palette; gold and silver glass shades fit the sources. No historical detail beyond the sources above.

## 3. Completeness check (brief part 7)

1. First minute: he picks a colour, puts down a sheet, taps it and sees it shatter, picks up a shard and places it on the drawing (Core loop; Core mechanics 2, 4, 6, 8).
2. Actions: pick colour and material, break by tap or line, move, turn, place, draw with the pencil, undo, choose a drawing, done (Core mechanics 1 to 10).
3. Rules per action: Core mechanics 1 to 11.
4. Objective: free creation; optional goal is to cover the drawing (Objective and success).
5. Interesting decisions: break big or small, where to cut so the swirl continues, what colour next to what (Sheet: Dynamics).
6. Going wrong and recovery: nothing fails; undo and move (Failure, retry and recovery).
7. Later changes: later drawings have more small areas; his own drawings (Level structure).
8. Communicating cause and effect: cracks start at the tap, shards come from the sheet, the piece follows the finger (Player feedback).
9. Another attempt: a new drawing or colours; the pencil (Session length and replayability).
10. To build: the table with glass breaking and piece handling, the colour shelf, the pencil, the drawings, the cues, the sounds and the icons (Core mechanics; Screens and buttons; Sounds).

## Owner answers so far (9 Dec)

1. Turning: two fingers on touch; no turn handle. 2. Pencil: copy the one brush (Claude's guess). 3. Smalti breaks too (owner: break glass and tesserae). 4. Ready-made drawings: traced from Byzantine pictures and cleaned up; a trace test is made (see Prototype results). 5. Period: 11th-century Byzantine. 6. No gallery (Claude's guess). 7. No snapping.

## Open questions (for the owner)

1. The mouse wheel is asked to turn and also to magnify. Proposal: the wheel magnifies, Shift + wheel turns the piece under the cursor; on touch, the same two fingers pinch to magnify and twist to turn. Yes?

## 4. Prototype results

Tracing test (9 Dec, before approval): a modern painted icon turned into a line drawing by grouping the picture into 9 colour regions and drawing their borders gives clean thin lines but wobbly regions and no face detail; simple flat pictures should trace better. Prototype questions: not yet answered; the prototype starts after approval.
