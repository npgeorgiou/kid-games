# How an ability is made from the Three Bases library

This is this game's way of making heroes, enemies and items. The soup, the family rules and the lab in `docs/design-rules.md`, "Units, heroes and items", belong to dungeon-solo and do not bind this game (owner). From that section keep step 1: one sentence of what the hero or enemy should feel like, approved by the owner, before anything is made.

Never from an idea in the head, never from a faction's description. Always from real cards that players put together.

Proven = the library has a line from card A to card B (A does what B needs) and players keep both in the same real decks more often than chance. The library has 3,029 real decks and 375,932 lines.

| Step | Question | Command (`python3 tools/library.py ...`) | You get |
|---|---|---|---|
| 1 | What do I want it to do? | `proven` | The words to ask with |
| 2 | Which groups of three do it? | `threes <concept or faction> ...` | Three real cards in a chain, played together: one character's 3 abilities |
| 3 | No good three? Which pairs? | `pairs <concept> <concept>` | Set-up and pay-off, with the reason |
| 4 | What goes with this card? | `around "<card>"` | What it sets off and what sets it off: the missing third ability, or the other hero |
| 5 | Which ideas hold in many games? | `ideas [word]` | Reasons two cards work together, most games first |
| 6 | Are my three cards really played together? | `same_decks "<card>" "<card>" "<card>"` | In how many decks, and what ties each two. `threes` finds only chains (1 sets off 2, 2 sets off 3); a group where one card sets off both others is checked here |
| 7 | How do games do this one thing? | `cards <concept> [concept]` | The cards that do it, also from games with few decks: use it for pushing, front and back |

Plain words work in `pairs`, `threes` and `cards`; the end of the `proven` answer lists them all. Some are wide: `push`, `pull` and `shove` find every card that puts someone in another place, `front`, `back` and `rank` every card that cares about its place; the text says which. `ideas` looks for the word in the reasons themselves (moves, grows, dies). Answers show the best ones and say how many there are; `--all` shows every one, `--game gwent` asks one game. The tool fetches the library by itself and answers in about a second. The questions live in the library itself (`library/cards_db/ask.py`), so chats of Three Bases have the same ones.

## When

| Moment | Ask |
|---|---|
| Before proposing any hero, enemy, item or boss | `threes`, then `pairs` |
| An ability is missing or weak | `around` the card of the ability beside it |
| The owner names an idea ("he gets stronger when he is hurt") | `pairs hurt grow` and `cards hurt grow`, before answering |
| He rejects one | Ask again from the cards that stay; never patch from the head |
| Two heroes or a group of enemies are put together | `around` the first one's cards: does a card of the other show up? |
| Something tested is boring or too strong | `pairs` for what works against it |

An ability is shown to the owner only with its cards beside it. One without cards is said to be mine.

## By hand

8. Say each card in this game's words (`cards-in-our-words.md`, section 1). If a card loses its point, drop the group, not the point. Note which abilities are used and which work by themselves (`design.md`, open question 6).
9. Give ranks: the set-up works from where the hero is safe, the pay-off from where it is not, so the group makes him move. If a card pushes, pulls or swaps, that is the move.
10. Take one ability away: do the other two lose something? If not, it is not a group.
11. Two heroes: hero A's set-up must be readable by hero B's pay-off. Look with `around` on A's first card. The library links only cards of one game: a pair of heroes from two games is a guess, and said to be one.
12. Enemies: the group is three enemies, one card each, and that card is each one's first ability. The second is a card proven with the first (`around` it). The third is what it does from the wrong rank: a weak hit that steps toward its home rank (`enemies.md`, section 1). Worked example: `recipes.md`, group D.
13. A boss: one rule about ranks (`enemies.md`, section 4), then three abilities that serve it, asked for like any others. An item: one card, by `cards` or `around` a card of the hero who will carry it.
14. Faction: name the one whose parts (`cards-in-our-words.md`, section 5) hold at least two of the three abilities; the rest is said to be from outside it.
15. Check the three rules of `design.md`, "Heroes and enemies", one by one. A group whose abilities all do the same kind of thing (all hurt, all heal) is changed: keep two, ask `around` for the third.

A group keeps its evidence in the design doc: the cards, the game, how many decks. Ranks and numbers are ours and get tested.

What it cannot tell: whether it is fun here, and how strong it should be. Into the Breach, Monster Train and Inscryption have under 50 decks each, so their pushes and front/back units show up less than they deserve; read those games' cards directly for moving: `cards push --game into_the_breach --all` (also `monster_train`, `inscryption`).
