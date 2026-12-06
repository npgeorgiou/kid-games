# Testing and debugging

Read before writing or changing a test, or fixing a bug. The commit check (`.githooks/commit-msg`) and the push check (`.githooks/pre-push`) enforce what a machine can check; he reviews every change to either.

## What is checked where

- **Commit check** (quick, no test runs): a strict game's (`.githooks/strict-games.txt`) code change must come with a test change, and no test may make back-door moves.
- **Push check**: before every push, every check (`tools/checks.txt`, else `flows`) of each changed game must pass, and no test may make back-door moves; a strict game's whole flow set must also pass within its time limit (`tools/time-limit.txt`, else 20 s). Text files (`.md`, `.txt`) and `.githooks/`, `.github/` run no game; any other change in `games/<game>/` runs that game; anywhere else, every game. Never skip it.

## The one rule: logic in the game run, looks in short tests

- **The whole-game run** (`games/<game>/tools/flows.py`, `tools/harness.py flows`) checks game logic only: who may pick or place what, what a move earns, prizes, turns, rounds, the end and the winner, undo. It starts fresh and plays the game in its own order to the end; each of his rules is a step at its place, named in his words. No step is checked twice.
- **Short tests** check looks (colours, sizes, layout, motion, sound order, pixels), only where he asked for that look, and logic needing a precise start, many timings or many repeats. One set scene, a second or less each, run in parallel.
- In doubt whether a check is a rule or a look: it is a look.
- Every game also has a seeded random-play test checking, after every move, the rules the player can see.
- Parts the change is about are played fully by hand; parts only on the way may use the game's own shortcuts.

## How tests play

- Only what the player does: taps, drags, multi-finger touches, keys on what is drawn. Never a call or write into the game's state, never a line cut off from inside (`tools/backdoors.txt` lists the forbidden patterns). The page is only read.
- Check what he sees and hears; if he reports a gap, delay or order, the step measures it.
- Act like a person: wait for the result before the next action, aim with a little room, retry an action that did not take, follow moving things. Use his real input: many close, slightly shaky touch moves, long and fast strokes.
- Read the game's own numbers from the game, never a copy typed into the test. Each test says where its expected result comes from (his rule, a measurement).

## Fast by design

- The harness injects a game speed above 1 and a short silent sound for every sound and voice line; everything is measured in game time, pauses wait for something shown.
- Time every step; make the slowest faster, never shorter or skipped. One browser, one page per run. A game's whole set should run in under 60 s.
- A slow test is a problem to fix, never a reason to run fewer tests.

## Debugging

1. Read the code before writing a test: follow his action through the input handler, events and engine; list every place that can change the state involved (usually where something is removed or skipped).
2. Name the broken invariant and fix every path that breaks it; prefer one owner of the state over guarding each path.
3. Repeat his action exactly, then vary its timing (before, during, after the moment he names).
4. Anything odd in a test is a bug until the code proves otherwise.
5. Look, don't guess: if reading doesn't show the cause, log events once, read, remove the logging. Run tests to confirm a fix, never to search.
6. Test the invariant with seeded random orders and timings.
7. Say "fixed" only when a step repeating his exact steps passes; if what he did is unknown, say so.
8. Not found in 15 minutes of reading: tell him in one line what is known and what is being checked.
