# How heroes and enemies are made

Only by `python3 tools/design.py`. Nothing else can put a hero, an enemy or an ability into the game, and no step can be skipped, joined to another or done afterwards: the game does not build, the commit is refused and the push is refused. The rules are the owner's and stand in `design.md`. Items are made by hand in `tools/items.txt` and `items.md`.

One faction at a time, all of it together: the hero (3 abilities), the family of 5 enemies (2 or 3 each) and the groups they fight in.

## What every unit keeps

Learnt from all eight rank games (`corpus/games/`), counted and read. The tool checks each line that a tool can check; a draft that breaks one is refused.

**One enemy**
1. It has one job (guard, marker, shooter, puller, eater, helper), and all its abilities serve that job. Never "one ability for the front, one for the back".
2. It has 2 or 3 abilities. Plain hits are normal; they are the measure for the rest.
3. From every place it can do something useful. A weak hit from the wrong place that brings it one step home is the usual way.
4. It never moves itself to a place where it can do nothing. A step is part of its next move.

**One ability**
5. It says whom or what it serves (`for:`): a teammate, or another ability of its own.
6. Several effects are fine when they are one single move, as "steps in, pushes, stuns"; from three effects on the draft says which move (`as one:`). Several rewards at once are not a move. 4 effects at most.
7. Every extra is paid for. `python3 tools/prices.py` shows how much damage a hit keeps in the real games beside each extra; the tool allows no more. Losing life or strength, or working from one place only, buys 2 damage back.

**One hero**
8. One of his abilities prepares another: it causes what the other feeds on, makes the next hit stronger, or brings him where the other works.

**One family**
9. It shares a state (bleeding, held, marked, weakened, slowed ...): at least 2 enemies cause it, at least 2 feed on it, 3 different ones in all. Nobody feeds on what nobody causes. (Black Reliquary)
10. It uses at least 2 of these ideas. Each family is distinct (owner): no two live on the same state with the same ideas:
   - spend: some build a state up, one spends all of it in one hit. (Legend of Keepers)
   - warning: a blow that can be seen coming, so the heroes can react. (Iratus)
   - stance: whoever moves or hits is punished. (Iratus)
   - pin: one holds a hero, another hits the held one harder. (Warsaw)
   - order: one makes a friend's next hit reach everyone or hit harder. (Darkest Dungeon 2)
11. The heroes can break the plan: write down how when the sheet goes to the owner.

**The groups**
12. At least 4, chosen by hand, front first. Three of four have the same enemy twice or more (131 of 157 real ones do). In each, somebody feeds on what another causes, and everyone can act where he stands. No enemy is in all of them.

The families approved before these rules play on until a new one is approved in their place (`tools/old.txt`).

## The steps

| Step | What is done | What the tool refuses |
|---|---|---|
| 1 `look` | Asks both libraries every question for the faction, for a hero and for a family, and keeps the real answers. Read them. More questions: `look <Faction> <question>` | A question left out; an answer that the libraries do not give |
| 2 `cards`, `draft` | Choose real abilities of the rank games that make one hero and one family that works together. Write them down in our words and ranks, without names. The tool finds the cards of the Three Bases library that do the same and are played together | An effect that the real ability does not have; ranks it does not have; more than 1 thing left out, or one without a reason; an ability that no answer of step 1 showed; a set of abilities that players never put together in 3 real decks; two abilities that do the same, in the whole game; all abilities of one kind; one that does nothing by itself; a name; anything that breaks "What every unit keeps" |
| 3 `test` | Plays thousands of fights against the same fixed bench for every faction. Not good: change numbers or go back to 2 | An ability that does not matter (heroes win less than 4 in 100 more with it) or is hardly used; a family that is not stronger together (5 in 100); an enemy that adds nothing or weakens its family; a group that is hopeless or no danger; numbers changed after the test; results that are not real |
| 4 `name` | Names from the theme, only now. The tool writes the sheet for the owner: each ability, its ranks, what it is made of, what was left out, what it is worth | Names before the tests |
| 5 `ok` | The owner reads the sheet and says yes, in his own words; for the 12 families he said it once for all of them | A yes to a sheet that was not pushed before; a yes in the same push as the sheet; a yes to another sheet |

Then the faction is in the game. Until then the family approved before plays (`tools/old.txt`).

What no tool can prove: that the words in `ok.txt` are the owner's. They are written only after he has said them in the chat, and he can read them there.

`python3 tools/design.py status` says where each faction stands. `python3 tools/test_design.py` tries every way around the process and must be refused each time; the push check runs it when the tool changes.

## Judgement, which the tool leaves to you

- Whether a `for:` and an `as one:` are true, not only written.
- What makes this hero different from the others.
- What the family wants to do together, and how the heroes can break it.
- Whether it is fun. Only the owner with the child decides that.
