# Asking the card library

The "Cards" part of `../unit-design.md`: from real cards that players put together, never from an idea in the head or a faction's description.

Proven = the library has a line from card A to card B (A does what B needs) and players keep both in the same real decks more often than chance. The library has 3,029 real decks and 375,932 lines.

| Step | Question | Command (`python3 tools/library.py ...`) | You get |
|---|---|---|---|
| 1 | What do I want it to do? | `proven` | The words to ask with |
| 2 | Which groups of three do it? | `threes <concept or faction> ...` | Three real cards in a chain, played together: a hero's 3 abilities, or an enemy's when it has 3 |
| 3 | No good three? Which pairs? | `pairs <concept> <concept>` | Set-up and pay-off, with the reason |
| 4 | What goes with this card? | `around "<card>"` | What it sets off and what sets it off: the missing third ability, or the other hero |
| 5 | Which ideas hold in many games? | `ideas [word]` | Reasons two cards work together, most games first |
| 6 | Are my three cards really played together? | `same_decks "<card>" "<card>" "<card>"` | In how many decks, and what ties each two. Good: all together in at least 3 decks, and each tied to at least one of the others; two of the three may have "no proven line". `threes` finds only chains (1 sets off 2, 2 sets off 3); a group where one card sets off both others is checked here |
| 7 | How do games do this one thing? | `cards <concept> [concept]` | The cards that do it, also from games with few decks: use it for pushing, front and back |

Plain words work in `pairs`, `threes` and `cards`; the end of the `proven` answer lists them all. Some are wide: `push`, `pull` and `shove` find every card that puts someone in another place, `front`, `back` and `rank` every card that cares about its place; the text says which. `weaken` finds taking strength away, not making the next hit weaker. `threes <faction>` gives nearly the same groups for several factions: ask by the plain words of what it does instead. `hurt` means being hurt; hurting someone is `damage`. `ideas` looks for the word in the reasons themselves (moves, grows, dies). Answers show the best ones and say how many there are; `--all` shows every one, `--game gwent` asks one game. The tool fetches the library by itself and answers in about a second. The questions live in the library itself (`library/cards_db/ask.py`), so chats of Three Bases have the same ones.

## When

| Moment | Ask |
|---|---|
| Before proposing any hero, enemy or item | `threes`, then `pairs` |
| An ability is missing or weak | `around` the card of the ability beside it |
| The owner names an idea ("he gets stronger when he is hurt") | `pairs hurt grow` and `cards hurt grow`, before answering |
| He rejects one | Ask again from the cards that stay; never patch from the head |
| Two heroes or a group of enemies are put together | `around` the first one's cards: does a card of the other show up? |
| Something tested is boring or too strong | `pairs` for what works against it |

Before giving up on a group:

- Say each card in this game's words (`cards-in-our-words.md`, section 1). If a card loses its point, drop the group, not the point.
- A second hero, or the enemies beside this one: `around` the first one's cards. The library links only cards of one game: a pair from two games is a guess, and said to be one.
- An item: `cards` for the thing it should do, or `around` a card of the hero who will carry it. Cards that work by themselves are items first.
- Keep the evidence: the cards, the game, how many decks. Ranks and numbers are ours and get tested.

What it cannot tell: whether it is fun here, and how strong it should be. Into the Breach, Monster Train and Inscryption have under 50 decks each, so their pushes and front/back units show up less than they deserve; read those games' cards directly for moving: `cards push --game into_the_breach --all` (also `monster_train`, `inscryption`).
