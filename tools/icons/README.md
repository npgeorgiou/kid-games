# Icon libraries

Standard icons for buttons in every game. First choice: `at-icons/` (owner 3 Dec: the Game Icon Pack's icons look odd). Use these before drawing an icon by hand (owner 3 Dec 2026). A game is one offline file, so copy the SVG of the icon it uses into the game, with a comment naming its file here.

- `game-icon-pack/` (Game Icon Pack v1.4, SVG): 815 icons in 12 groups (`1-game` ... `12-misc`; `8-ui` has save, undo/redo as `rotate-left` / `rotate-right`, settings, grid; `9-media` has folder, image, camera). `no-padding/` and `padding/` hold the same icons with and without a margin. Single colour (`currentColor`): set the colour with CSS `color`.
- `at-icons/` (AT Icons v1.6.0, a Godot add-on, MIT, `addons/at-icons/LICENSE.txt`): 705 icons, the same set in six colours (`animation`, `control`, `mesh`, `node`, `node2d`, `node3d`); `@icons picker.html` shows them all in a browser.
- `kenney-game-icons/` (Kenney Game Icons, `license.txt`): 105 game interface icons as PNG in black and white, 1x and 2x (`PNG/Black|White/1x|2x`), sprite sheets and vectors.

Pick a familiar, standard icon (a floppy disk for save, a folder for load, round arrows for undo and redo) and check it against the picture rules in `tools/ui-design/README.md`, section 7.
