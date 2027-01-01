# From Pindus to Liberation (Από την Πίνδο στην Απελευθέρωση)

An experiment: for now an exact copy of Coloretto (Michael Schacht, 2003) with its two-player rules, plain coloured cards, against the computer or two people on one screen. The owner copies a reference game first and changes it later; every game is standalone, the same rules every time.

## How to play

- You collect coloured cards. At the end, three colours of your choice score plus and every other colour scores minus: 1, 3, 6, 10, 15, 21 points for 1 to 6 or more cards of a colour (the points table is on the right).
- Five of the seven colours are in play, nine cards each, with ten +2 cards and three jokers. Each player starts with two cards of different colours (all four different: our reading of the two-player rule).
- Three rows hold one, two and three cards. On a turn: draw a card and put it in a row with room, or take a row with at least one card and sit out the round. When both have taken a row the third row is thrown away, and whoever took last starts the next round.
- The "last round" card lies fifteen cards from the bottom; when it comes up, the round is finished and the game ends. Jokers become the colours that score most, each +2 is worth 2, most points wins, and a tie stays a tie.
- Sources: the rulebook (https://www.spellenlab.be/media/files/35b6c517786baafc6d55dff959e1216418d15ce2.pdf), rulespal.com/coloretto/rulebook, the condensed rules at edp.org/Games/Coloretto.pdf (row cards 1, 2, 3; leftover row removed), spotlightongames.com/rules/coloretto.html.

## Files

- `coloretto.html`: the playable file, written by `build.py` from `src/core.js` (rules and computer player) and `src/page.html` (screen). Never edit it by hand.
- `tools/rules_test.js`: the rules on the engine alone (`node tools/rules_test.js`).
- `tools/play_through.py`: plays a game against the computer and a two-player game through the screen with taps only and reports page errors (`python3 tools/play_through.py` after `python3 build.py`).

## Now

Coloretto copied as is, with plain coloured cards. Each player's area shows the live score: stacks ordered plus colours first, each stack's points under it (minus in red), the jokers in their own stack with the points they add, and the total by the name. The computer player is greedy: it takes a row worth 4 points to it, or 2 when the rival could gain 4; it beats random play about 19 games in 20.

## What the owner wants

- For himself, not for a small child. Standalone games with the same rules every time, no progression.
- Strategic, not thin or easy, not too dependent on luck. No dice.
- First an exact copy of a reference game, then changes; the Greek 1940-1944 theme comes later.

## Reference games

- **7 Wonders Architects**: one card a turn from one of three decks, and a five-part wonder that goes up by itself when the set is ready (same or different materials). Cards can also go to science bonuses, war with neighbours or plain points; each wonder has its own power. Finishing a wonder ends the game, points decide. Lesson: several worthwhile things to collect, and almost no useless card. Rules: https://lib.sze.hu/images/Tarsasjatekok/90-7-wonders-architects-rulebook.pdf
- **Coloretto**: add a card to a row or take a row. Three colours count for you, all others against you, and bigger sets are worth much more. Lesson: the same row is good for one player and bad for the other, and each player chooses his own goal while playing. Rules: https://www.spellenlab.be/media/files/35b6c517786baafc6d55dff959e1216418d15ce2.pdf
- **Zooloretto**: the same choice with trucks, and a zoo where an enclosure takes one kind of animal. What does not fit costs points; coins repair mistakes. With two players the trucks hold 1, 2 and 3 tiles and the leftover truck is emptied. Lesson: space gives the reason why a load suits one player only. Rules: https://m.desktopgames.com.ua/games/353/zooloretto_rules_en.pdf
- **Space Base** (rejected: dice): ships on twelve numbers pay out on your rolls, or on the other player's. Lesson: getting something on the other player's turn. Rules: https://www.alderac.com/wp-content/uploads/2023/04/2023-04-21-spacebase-rulebook-optimized.pdf
- **Quacks & Co.: Quedlinburg Dash** (rejected: for children): a race by pulling food from a bag that you improve on the way. Lesson: a race with a surprise every turn. Only reviews were read: https://boardgamegeek.com/boardgame/354886/quacks-and-co-quedlinburg-dash

## Open

1. The owner plays the copy and says what to change next (theme, scoring, rules).
2. The earlier design (five missions, cards of five kinds, no points) is in git history if he wants parts of it back.

## Task list

- Nothing open.
