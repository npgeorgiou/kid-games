# How an ability is made from the Three Bases library

Never from an idea in the head, never from a faction's description. Always from real cards that players put together.

Proven = the library has a line from card A to card B (A does what B needs) and players keep both in the same real decks more often than chance. The library has 3,029 real decks and 375,932 lines.

| Step | Question | Command (`python3 tools/library.py ...`) | You get |
|---|---|---|---|
| 1 | What do I want it to do? | `proven` | The words to ask with |
| 2 | Which groups of three do it? | `threes <concept or faction> ...` | Three real cards in a chain, played together: one character's 3 abilities |
| 3 | No good three? Which pairs? | `pairs <concept> <concept>` | Set-up and pay-off, with the reason |
| 4 | What goes with this card? | `around "<card>"` | What it sets off and what sets it off: the missing third ability, or the other hero |
| 5 | Which ideas hold in many games? | `ideas [word]` | Reasons two cards work together, most games first |
| 6 | How do games do this one thing? | `cards <concept> [concept]` | Every card that does it, also from games with few decks: use it for pushing, pulling, front and back |

Plain words work: push, pull, stun, poison, guard, grow, again, ground. The tool fetches the library by itself and answers in about a second. The questions live in the library itself (`library/cards_db/ask.py`), so chats of Three Bases have the same ones.

## When

| Moment | Ask |
|---|---|
| Before proposing any hero, enemy, item or boss | `threes`, then `pairs` |
| An ability is missing or weak | `around` the card of the ability beside it |
| The owner names an idea ("something that spreads") | `ideas` and `cards` with that word, before answering |
| He rejects one | Ask again from the cards that stay; never patch from the head |
| Two heroes or a group of enemies are put together | `around` the first one's cards: does a card of the other show up? |
| Something tested is boring or too strong | `pairs` for what works against it |

An ability is shown to the owner only with its cards beside it. One without cards is said to be mine.

## By hand

7. Say each card in this game's words (`three-bases.md`, section 1). If a card loses its point, drop the group, not the point.
8. Give ranks: the set-up works from where the hero is safe, the pay-off from where it is not, so the group makes him move. If a card pushes, pulls or swaps, that is the move.
9. Take one ability away: do the other two lose something? If not, it is not a group.
10. Two heroes: hero A's set-up must be readable by hero B's pay-off. Look with `around` on A's first card.
11. Enemies the same way, but the group is three enemies, one card each.

A group keeps its evidence in the design doc: the cards, the game, how many decks. Ranks and numbers are ours and get tested.

What it cannot tell: whether it is fun here, and how strong it should be. Into the Breach, Monster Train and Inscryption have under 50 decks each, so their pushes and front/back units show up less than they deserve; read those games' cards directly for moving.
