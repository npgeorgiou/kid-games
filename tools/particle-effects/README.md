# Particle effects

Sprite sheets of effects (hits, bursts, sparkles, smoke, slashes), for any game.

| Where | What |
|---|---|
| `effects/<number>.png` | 432 effect sheets. Frames are 64 x 64, left to right in time; the 9 rows are the same effect in 9 colours: 0 orange, 1 pink, 2 cyan, 3 green, 4 tan, 5 white, 6 mauve, 7 red, 8 indigo |
| `catalog.png` | Every effect's middle frame with its number, to pick one |
| `bullets-24/part-<n><a-c>.png` | Bullet sheets, frames 24 x 24 |
| `fire-bullets-16/sheet-<nn>.png` | Fire bullet sheets, frames 16 x 16 |
| `strip.py` | Cuts one colour row of an effect into a strip: `python3 tools/particle-effects/strip.py 1227 7 out.png` |
| `fx.js` | Plays a strip once at a point of a page: `FX.play(parent, src, frames, x, y, size, ms)`; marks who acts and on what before an effect: `FX.mark([[element, class], ...])` returns the unmark function |

A one-file game embeds its strips as data URIs and inlines `fx.js`.
