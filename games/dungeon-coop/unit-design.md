# How heroes and enemies are made

Only by `python3 tools/design.py`. Nothing else can put a hero, an enemy or an ability into the game, and no step can be skipped, joined to another or done afterwards: the game does not build, the commit is refused and the push is refused. The rules are the owner's and stand in `design.md`. Items are made by hand in `tools/items.txt` and `items.md`.

One faction at a time, all of it together: the hero (3 abilities) and the family of 5 enemies (1 to 3 each).

| Step | What is done | What the tool refuses |
|---|---|---|
| 1 `look` | Asks both libraries every question for the faction, for a hero and for a family, and keeps the real answers. Read them. More questions: `look <Faction> <question>` | A question left out; an answer that the libraries do not give |
| 2 `cards`, `draft` | Choose real abilities of the rank games that make one hero and one family that works together. Write them down in our words and ranks, without names. The tool finds the cards of the Three Bases library that do the same and are played together | An effect that the real ability does not have; ranks it does not have; more than 1 thing left out, or one without a reason; an ability that no answer of step 1 showed; a set of abilities that players never put together in 3 real decks; two abilities that do the same, in the whole game; all abilities of one kind; one that does nothing by itself; a name |
| 3 `test` | Plays thousands of fights against the same fixed bench for every faction. Not good: change numbers or go back to 2 | An ability that does not matter (heroes win less than 4 in 100 more with it) or is hardly used; a family that is not stronger together (5 in 100); an enemy that adds nothing or weakens its family; numbers changed after the test; results that are not real |
| 4 `name` | Names from the theme, only now. The tool writes the sheet for the owner: each ability, its ranks, what it is made of, what was left out, what it is worth | Names before the tests |
| 5 `ok` | The owner reads the sheet and says yes, in his own words | A yes to a sheet that was not pushed before; a yes in the same push as the sheet; a yes to another sheet |

Then the faction is in the game. Until then the stand-ins of `tools/bench.txt` play for it.

What no tool can prove: that the words in `ok.txt` are the owner's. They are written only after he has said them in the chat, and he can read them there.

`python3 tools/design.py status` says where each faction stands. `python3 tools/test_design.py` tries every way around the process and must be refused each time; the push check runs it when the tool changes.

## Judgement, which the tool leaves to you

- What the abilities of one hero do for each other, and what makes this hero different from the others.
- What the family wants to do together, and how the heroes can break it.
- Whether it is fun. Only the owner with the child decides that.
