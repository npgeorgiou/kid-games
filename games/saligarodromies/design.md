Status: approved

# Σαλιγκαροδρομίες (Saligarodromies)

## Read
- `docs/design-rules.md` (all); `docs/brief.txt` parts 1, 2, 3, 5, 7 and entry 35 Match-3 (closest catalogue entry; this game is new, from the owner); `docs/proposals.md` "What Tower Builder taught" and 35 Match-3; `docs/sounds.md`; `tools/ui-design/README.md`.
- Owner's reference picture: a "Snail Sprint" screen (two snails on a lane track above two 6x6 boards, 4 colours x 4 shapes, "drag through touching tiles sharing a COLOR or SYMBOL").

## Researched
- Garden snails are active after rain, on cloudy days and at night, and hide on sunny days; they leave a slime trail; they like lettuce, basil, strawberries, daffodils. Source: UC Marin Master Gardeners, "Brown garden snail".
- In dry weather a snail seals its shell and stays still. Source: Canadian Food Inspection Agency, *Cornu aspersum* fact sheet.

## 1. Sheet

You are a snail racer in a garden. Your snail races another snail along a garden path. Your hand draws lines on your own board of tiles: you drag through touching tiles that share a colour or a picture, and when you let go those tiles pop away and your snail slides forward, farther for a longer line. A picture line also collects that picture (leaf, worm, strawberry, stick), which you give to what blocks the path: a stream, a bird, a gap, a frog. New tiles fall in from the top. What gets in the way: those obstacles, the gardener's hoe, and the other player (your parent or the computer) racing their snail at the same time.

| Row | Content |
|---|---|
| Fantasy | You make your snail win the race by finding long lines fast. |
| Toy | Free board: draw lines, watch tiles pop and new ones fall, no race. |
| Seconds loop | Look at the board, find a run of touching same-colour or same-picture tiles, drag through it, let go, watch tiles pop and the snail slide. |
| Minutes loop | One race of about a minute: start signal, both draw lines, first snail over the finish line wins, finish moment, replay button. Losing a race costs nothing; the next race starts at once. |
| Days loop | One garden for now; races won are kept on the computer and shown as small snails in each player's colour between the boards (new). |
| Mechanics | See part 2, core mechanics. |
| Dynamics | Long lines take longer to find; a line filling a whole row or column leaves gems that join any line; a short quick line vs searching for a long one. |
| Kinds of fun | Aims at: challenge, sensation (popping, falling, sliding), fellowship (two players, one screen). Not: narrative, expression. |
| Competence | The snail slides farther the longer the line. |
| Autonomy | Which line, how long, which picture to collect for the next obstacle. |
| Relatedness | Racing a parent side by side. |
| Mastery | Beat the faster computer snail; win a race with one very long line (new). |
| What would kill the fun | Boards where the winner is luck; the computer always winning or always losing; swiping short 2-tile lines with no thought; two hands bumping in the middle of the screen; lines lost because the finger slipped diagonally. |
| Prototype must answer | 1. Does he draw edge-only lines without frustration? 2. Does he hunt for longer lines or only swipe 2-tile ones? 3. Is a track of 22 tiles the right length? 4. Does he collect the picture the next obstacle wants? 5. Which computer speed gives close races? |

## 2. Full design

**Player role and fantasy.** A child racing his snail in a garden.

**Core loop.** Watch the start → find a line → drag → let go → tiles pop and fizz away, the snail slides, tiles fall and refill → find the next line → first snail to the finish wins.

**Core mechanics.**
- Each player has their own 5x5 board (owner). Every tile has one of 4 colours and one of 4 pictures; as many pictures as colours (owner). Pictures are the resources: leaf, worm, strawberry, stick (owner).
- Touch a tile to start a line. Dragging into a tile that shares an edge (not a corner) with the last tile adds it, if it shares the line's colour or picture (owner).
- A line is all one colour or all one picture; it can't switch half-way (owner).
- Dragging back onto the previous tile removes the last tile (new, standard in line-drawing games such as Two Dots). A tile cannot be used twice in one line.
- Let go with 2 or more tiles: the first 3 tiles move the snail 1 step each and every tile from the 4th on 2 steps: 2:2, 3:3, 4:5, 5:7, 6:9, 7:11 and so on; twice that when the tiles share both colour and picture (owner). Matched tiles pop and fizz away (owner: glimmering particles, fizzy and funny, not annoying): the standard match-3 "juice" of Candy Crush and Bejeweled, where cleared pieces animate and burst into particles. Made with GSAP (the tile squashes a little, stretches a little and shrinks away with a spin and a white flash) and canvas-confetti (a few small glimmering stars in its colour and white; a few small bubbles float up) (owner picked both). All of it stays within about a tile (owner: much smaller). The snail moves at once; nothing flies to it (owner). Let go with 1 tile: nothing happens.
- Tiles above fall into the holes; new tiles fall in from the top to fill the board (owner).
- If a board has no line of 2, it shuffles itself (new).
- Tiles of a whole row or column in the line dissolve like any tile and leave a gem in each place; a gem joins any line (owner). A gem used in a line dissolves like a tile (new: otherwise a row of gems would make gems again forever).
- Boards are drawn smaller than the space allows (owner). The game goes full screen on the first touch (owner; browsers need a touch for it).
- Levels 6, 7 and 8, the chase (owner): still a race between the two players (co-op dropped, owner); every colour and picture on the boards; a chicken (the owner's low poly chicken, walking; white with red comb, yellow beak and legs: colours new, the model has none) follows the track from one tile before the start, setting off 5 s after go at 1.5 spots a second on every level (owner; about a third of the fast computer's snails are caught on levels 6 to 8). If it reaches the snail farther back, that player loses and the other wins; otherwise the first home wins. Level 6 has two obstacles, levels 7 and 8 three each.
- Lines can be drawn while tiles fall (owner): falling tiles can't be touched until they land.
- The computer's finger is a pointing hand on its board (owner).
- How the computer picks a line (owner): it uses gems at once, makes whole rows and columns when its longest line allows, a third of the time looks one step ahead (a line's own value plus part of the best line left after it), and when its snail is stopped at an obstacle draws only lines that collect what that obstacle wants. The weights are placeholders in the code (BOT).
- Nitro (owner): beside each board, on the inner side, a column of 5 places. Every line drops a tile in at the top of what it shared: a full colour tile (colour), a picture alone (picture), both, or a gem for a line of gems (new: gems join any line). When the column is full the bottom tile leaves and the rest fall down one (first in, first out). Five that share a colour or a picture (gems join any) turn its border golden; a tap on it spends the column and the snail dashes 36 spots (6 track tiles) at once, with a flame behind it like a race car's nitro. Left unused, the next lines can break it. Obstacles and the hoe stop a nitro like any steps. The computer spends its nitro as soon as it is golden (new).
- The track is 22 tiles of 6 spots (owner).
- First snail whose head crosses the finish line wins.

**Objective and success.** Get your snail over the finish line first.

**Level structure.** One garden for now (owner). Eight levels; a race starts at level 1, and at its end the player replays the level or goes to the next one (owner). Level 1 has colours only. Level 2 has two bird obstacles. Levels 3, 4 and 5 have one bird obstacle and add, one per level and always last on the path: water (leaves), gap (sticks), frog (worms). Birds take strawberries. An obstacle is on both lanes, the same distance from the start and side by side (owner). The track is 22 tiles with 6 spots a tile, across the screen. Obstacles by level (owner; tile from the start, tickets wanted): L2 bird 8 (3), bird 13 (4); L3 bird 3 (3), stream 8 (4); L4 gap 8 (3), bird 14 (3), stream 20 (3); L5 bird 8 (3), frog 13 (4), stream 20 (4); L6 gap 8 (3), stream 13 (4); L7 frog 8 (3), stream 14 (3), bird 20 (4); L8 bird 8 (4), gap 13 (4), frog 20 (4). They were set so that the fast computer waits about 6 s a race at obstacles; none stands on tiles 5, 6, 10, 11, 15 or 16, where the two lanes meet at a turn and their stacks would cover each other (owner). What an obstacle wants is marked on each player's own lane: its tickets (3, 4 or 5) as a vertical stack of grey spots standing on the ground in front of it, the first on the floor where it stands and the rest above it, each turning to its colour as one he collected lands on it; the marks leave with the obstacle (owner). Each stack is centred on its own tile, every ticket mark in every level has the same size, 0.30 of a tile (the obstacles stand where the tallest stack fits under the top of the screen), and the stacks lie over the animals (owner). Water and the gap are one patch across both lanes; in the gap the ground is missing and a lower level shows. A level draws only the pictures its obstacles want; levels 6 to 8 (the chase) draw them all.

**Counts.** An obstacle's places (3, 4 or 5, its own count) are a vertical line of spots made of the resource itself (owner); the missing places are grey.

**Difficulty curve.** Computer opponent has three speeds (owner): slow = a line every 6 s, middle = every 4.5 s, fast = every 3 s; all of them play the same way and draw lines of up to 6 tiles. Gardens do not change the computer's speed; the player picks the opponent snail.

**Game elements.** Two snails (one per player colour), the stone path with a finish line, two boards, tiles, gems, the pause button, the exit button.

**Player feedback.** The line glows and each added tile pops up with a rising tick; tiles that could continue the line glow faintly (new); on release tiles pop and fizz away and the snail slides with ease-in/ease-out, leaving a shiny slime trail (research).

**Failure, retry, recovery.** Losing shows both snails at the finish; a big replay button. Nothing is lost.

**Session length and replayability.** One race about a minute; random boards each race; faster computer.

**Quantities.** No numbers: distance on the path; what an obstacle wants as a vertical line of grey spots in the middle of its tile, coloured in as they arrive.

**Screens and buttons.**
- Start: two big choices, "two players" (two hands) and "against the computer" (snail with a gear icon, from `tools/icons/`), then the computer's speed as three snails of growing size.
- Race: the garden path across the top 40% of the screen (big snails and obstacles). Each player's board sits at his own edge of the screen, his nitro column just inside it (owner: two people on one touch screen, each on his own side); the middle stays clear but for the races won. Each board in its player's colour tint. Pause in the top centre (design rule: real-time games offer pause). Exit with validation. Nothing touchable at the bottom edge.
- Finish: a short finish moment at the line, then the replay button.

**Cues and voice lines.** No ghost hand (owner). Voice lines: start ("Έτοιμοι... φύγατε!"), win, lose; owner records.

**Sounds.** Soft sounds made by `tools/make-sounds.py` (owner: pleasant): a marimba tick per tile rising up a pentatonic scale, a run of bells for a whole row, a crystal ting as gems appear, a whoosh and chime for a nitro, start lights (empty, a dot fills each second, the three green dots stay a second with a bell, then the race) and go, win and lose tunes; the button click at the shared level. No sound for tiles breaking and none for the snail moving (owner). A soft chime when an obstacle is given what it wants; a soft knock when the hoe drops.

**Place.** One garden (owner): grass over the whole screen, two plain lanes, the owner's plants and small animals along the top; no sky, nothing between the boards.

**Two players on one screen.** Each player touches only their own board; touches on the other board are ignored. Needs the touchscreen's multi-touch; on the PC with a mouse it is played against the computer.

## 3. Completeness check
1. First minute: he draws lines and his snail slides (core mechanics).
2. Actions: start, extend, back up, release a line; pause; exit (core mechanics, screens).
3. Rules: core mechanics.
4. Objective: first over the finish line.
5. Interesting decisions: long vs quick lines, colour vs picture (dynamics).
6. What goes wrong: losing a race; replay at once.
7. Later levels: level structure, one garden.
8. Communication: tiles popping and fizzing, the snail sliding, slime trail, finish moment.
9. Another attempt: random boards, new gardens, faster computer.
10. To build: boards, line drawing, falling and refilling, track and snails, computer player, screens, cues; art for 4 pictures x 4 colours, two snails, garden background.

## Resources, obstacles and gardens
- The tile pictures are resources: leaf, worm (an earthworm curled one and a half times, with rings and a band), strawberry, stick (owner). A line sharing a picture moves the snail like any line and also collects that resource, one per tile (owner); each flies from its tile on an arc to the marks of the next obstacle on the track, if it wants that resource; anything else is lost (owner). Each resource is a disc in its own colour (leaf green, worm pink, strawberry red, stick brown) with its white picture.
- Obstacles on each lane, each paid with its own resource (owner): a stream crossed on a leaf raft (leaves), a bird that eats strawberries and flies off, a gap bridged with sticks, a frog that eats worms and hops off. What an obstacle wants is drawn above it.
- The snail stops at an obstacle until its marks are full; if they are full when it arrives it passes at once (owner). Steps past an obstacle that stops the snail are lost (new).
- When it has all it wants: paying only lets the snail pass, it never carries it (owner): at a stream or a gap the snail walks across with its own lines, a green leaf appearing under it while it is on the water and staying there after; the bird flies away and the frog hops away, then the snail goes on (owner). Every animal looks straight along the isometric grid (owner): the bird and the frog face the coming snail along the track (down-left where it climbs, up-left where it comes down); the bird flies off up-left and the frog leaps off the path at a right angle to it (up-left where it climbs, up-right where it comes down), each looking where it goes; the chicken faces where it walks, turning with the track.
- The gardener's hoe (owner: one thing that periodically falls and lifts): one blade on each lane, rising and dropping together; while down the snail stops in front of it, so the player times the line for when it is up. It shakes just before it drops (new).
- Placeholders, owner to set: each obstacle wants 5; along the 120-step path: stream 16, bird 46, hoe 64, gap 74, frog 102; hoe up 2.6 s, down 1.8 s.
- Chase gardens (owner kept all): a thrush hops behind both snails, reach the hole in the wall; a chicken pecks along the row, reach the olive tree's shade; a hedgehog comes out at dusk, reach home first.

## Board size
5x5 (owner), drawn at 90% of the space it could fill.

## Picture effect ideas the owner liked (not in the rules)
1. Lettuce: double steps.
2. Wind: each tile pushes the other snail back 1 step.
3. Strawberry: each tile leaves a strawberry in its place that joins any line.

- Ground (owner): the track is dirt tiles turned at random; an outer turn of the track (never the start or the finish) is a dirt tile with its grass in the outer corner; the owner's bend picture (grass top) lies on every bend of the track and his extra tile on every meadow tile that sits in a notch of the track, its dirt side to the track; the meadow is one grass tile 3 or more tiles from the track and a mix of grass tiles nearer; all flat.
