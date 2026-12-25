# How heroes and enemies are made

Only by `python3 tools/design.py`. Nothing else can put a hero, an enemy or an ability into the game, and no step can be skipped, joined to another or done afterwards: the game does not build, the commit is refused and the push is refused. The rules are the owner's and stand in `design.md`. Items are made by hand in `tools/items.txt` and `items.md`.

One faction at a time, all of it together: the hero (3 abilities), the family of 5 enemies (2 or 3 each) and the groups they fight in.

## The rules

Think first, choose effects last. No program picks abilities. Every mechanic is one that the real games have (`corpus/games/`); the plan is ours. Whole monsters are not copied.

**A family: one trap with five parts**
1. One feeling, in one sentence: what is it like to meet them? Everything below serves it.
2. One plan: two or three steps that end in one big blow, seen coming a turn before.
3. Each monster does one job in that plan. Without him the plan is clearly weaker, or he is out.
4. Everyone has a place where he is strong, and is weak elsewhere, so that moving him is always an answer.
5. Every step of the plan can be broken, each in its own way: kill, stun, move him, or change your own places.
6. Each line-up asks another question; the same enemy stands twice or more in each. Easy ones come in the first battles of a level, the whole trap in the last.
7. No two families ask the player the same question. Marks belong to one family at most.

**A monster**
8. First write who he is, what he wants, where he wants to stand and how he is beaten. His 2 or 3 abilities come only from that.
9. He steps only to a place where he can do what he cannot do now.
10. Every effect proves itself: taken away alone (a step, a burn, a push), the fights change, or it goes.
11. The answer written in 8 works: heroes who play it win clearly more than heroes who ignore it.

**A hero**
12. One clear way to fight, and three abilities that need each other. Rules 8 to 11 hold for him too.

**Prices**
13. Every extra is paid for. `python3 tools/prices.py` shows how much damage a hit keeps in the real games beside each extra. Losing life or strength, or working from one place only, buys 2 damage back.

**An example: Lamia's brood.** Feeling: something in the dark wants to eat one of you. Plan: drag the weak hero to the front, stop him leaving, then Lamia swallows him.

| Monster | Job | Place | How he is beaten |
|---|---|---|---|
| Lamia | opens her mouth one turn, then swallows whoever stands in front | front | the strong hero in front, a stun, a push back |
| Akko | drags the back hero to the front with her sack | second or third | kill her first, or drag her to the front, where she only scratches |
| Mormo | screams: a hero cannot change place | back | reach her, or change places before the scream |
| Empousa | leaps from the back at the hero in front, so that he is weak when Lamia bites; lands in front, where she only kicks until she jumps back | back, then front | hit her while she is in front |
| Gello | heals from the back; dragged forward she cannot, scratches and slips back | back | drag her forward |

Line-ups: first 3 Empousas and Gello (can you reach the healer?); then Lamia, 2 Akkos and Gello (can you keep the right hero in front?); last Lamia, Akko and 2 Mormos (which part do you break first?).

**The tool does not know these rules yet.** `tools/design.py` still asks for the older ones, which these replace: no two abilities alike in the whole game, a state shared by every family, 2 of 5 ideas, each ability taken from one real ability with nothing added. It has to be changed before the next family is made: count how often the plan happens, take away each monster and each effect in turn, play with and without the answer. The present families were made by the older rules and play until new ones replace them.

## The steps

| Step | What is done | What the tool refuses |
|---|---|---|
| 1 `look` | Asks both libraries every question for the faction, for a hero and for a family, and keeps the real answers. Read them. More questions: `look <Faction> <question>` | A question left out; an answer that the libraries do not give |
| 2 `cards`, `draft` | Choose real abilities of the rank games that make one hero and one family that works together. Write them down in our words and ranks, without names. The tool finds the cards of the Three Bases library that do the same and are played together | An effect that the real ability does not have; ranks it does not have; more than 1 thing left out, or one without a reason; an ability that no answer of step 1 showed; a set of abilities that players never put together in 3 real decks; two abilities that do the same, in the whole game; all abilities of one kind; one that does nothing by itself; a name; anything that breaks the older rules |
| 3 `test` | Plays thousands of fights against the same fixed bench for every faction. Not good: change numbers or go back to 2 | An ability that does not matter (heroes win less than 4 in 100 more with it) or is hardly used; a family that is not stronger together (5 in 100); an enemy that adds nothing or weakens its family; a group that is hopeless or no danger; numbers changed after the test; results that are not real |
| 4 `name` | Names from the theme, only now. The tool writes the sheet for the owner: each ability, its ranks, what it is made of, what was left out, what it is worth | Names before the tests |
| 5 `ok` | The owner reads the sheet and says yes, in his own words; for the 12 families he said it once for all of them | A yes to a sheet that was not pushed before; a yes in the same push as the sheet; a yes to another sheet |

Then the faction is in the game. Until then the family approved before plays (`tools/old.txt`).

What no tool can prove: that the words in `ok.txt` are the owner's. They are written only after he has said them in the chat, and he can read them there.

`python3 tools/design.py status` says where each faction stands. `python3 tools/test_design.py` tries every way around the process and must be refused each time; the push check runs it when the tool changes.

## Judgement, which the tool leaves to you

- Whether the reasons are true, not only written.
- Whether the feeling of the family is there.
- What makes this hero different from the others.
- What the family wants to do together, and how the heroes can break it.
- Whether it is fun. Only the owner with the child decides that.
