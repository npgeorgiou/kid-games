# Tech

Rules for game code. How to design a game is in `docs/design-rules.md`.

- HTML, CSS, JavaScript. Canvas for game scenes, physics, animation; DOM for menus and UI.
- LocalStorage or IndexedDB for progress and settings; Web Audio API; fullscreen support.
- No backend. Runs locally on the PC.
- Each game independently playable and testable, launched from one library page.
- Landscape screens of any size: layouts scale, nothing assumes a fixed resolution.
- Art is replaceable: every visible thing is drawn through a named skin entry with a simple code-drawn default. Gameplay shapes and sizes do not depend on the art.
- Light on the graphics card: cap the frame rate (30 a second when nothing is held or flying, the screen's own rate only while something is dragged or flies); draw what does not change into cached layer canvases, remade only when what they show changes; size every scratch canvas to what it holds, never a whole-screen canvas cleared and composited each frame for a few small things (that alone was over half the frame's cost); no blur filters, shadows or full-screen gradients per frame: bake them into cached pictures. Measure before guessing: time `render()` and wrap its drawing functions to find the costliest.
- File layout: one self-contained HTML file per game (opens by double-click) plus a library page. Shared code lives once in the repo; a build script copies it into each game file. Test saved progress on the target PC early.
- Shared code: `tools/physics/` (steady clock, the hand, contacts and weight, what rests on what, breaking; `tools/physics/README.md`) and `tools/cues/` are included in each game's script by its build (`// @include ../../../tools/...` lines in `src/index.html`). A game never copies them; changes go into the shared file and every game using it is checked.
- Physics: Planck.js 1.4.2 (MIT) embedded in the game file; Matter.js only if stacking proves unstable in play.
