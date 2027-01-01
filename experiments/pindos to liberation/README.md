# From Pindus to Liberation (Από την Πίνδο στην Απελευθέρωση)

A two-player card game set in Greece, 1940-1944, against the computer or two people on one screen. An experiment: no approved design doc yet, and not in the library. Our own game with its own rules, name and art; the games below are references for what makes them work, never to be copied.

## How to play

- Two Greek groups compete. The first to carry out three of the five missions wins. There are no points.
- Five kinds of card: fighters, supplies, explosives, information, stealth. Each mission needs two kinds: Pindus (fighters, supplies), Crete (fighters, information), the flag on the Acropolis (information, stealth), Gorgopotamos (supplies, explosives), Keratsini power station (stealth, explosives). All five are visible from the start.
- On a turn: turn over a card and put it on one of three piles (three cards at most each), or take a whole pile and sit out the round.
- When one player has taken a pile, the other may turn over one last card, then must take a pile. The leftover pile is thrown away.
- A group holds three kinds at most. If a fourth arrives, its player throws away one whole kind.
- After two rounds comes the mission: whoever has more cards of its two kinds carries it out and discards those cards; the other keeps theirs. Tie: whoever has fewer missions, then whoever took a pile first in the last round.

## Files

- `pindos-test.html`: the playable file, written by `build.py` from `src/core.js` (rules and computer player) and `src/page.html` (screen). Never edit it by hand.
- `tools/balance.js`: test games between ways of playing (`node tools/balance.js`; optional pile sizes and number of last cards, such as `"[1,2,3]" 1`).
- `tools/play_through.py`: plays four whole games through the screen and reports page errors.

## Now

A first playable test. The owner has not yet said whether he likes playing it.

Measured with equal computer players: about three games in four reach the fifth mission; whoever carries out Pindus wins about two times in three; the computer player beats random play about 80% of the time. With unlimited cards after the rival has taken a pile, whoever waited won almost always, so the limit of one last card stays.

## What the owner wants

- For himself, not for a small child.
- Something like 7 Wonders Architects that is not a rip-off. What he likes there: easy turns, always getting something, the race, the surprise, the different wonders. He did not pick watching the building grow.
- World War II in Greece, from Pindus to the Resistance.
- The pile choice, and the idea that only a few kinds are good for you.
- No dice. Winning must not depend on points, or on points under another name.
- Not too simple, not too dependent on luck.
- Explain a game as a whole: who you are, what is on the table, what you do on a turn, an example, how it ends and who wins. Plain words, never a list of mechanics.
- He rejected: a themeless race of turning tiles over on a grid, a treasury-building race at Delphi, and a fixed shopping list of crates to blow up a bridge.

## Reference games

- **7 Wonders Architects**: one card a turn from one of three decks, and a five-part wonder that goes up by itself when the set is ready (same or different materials). Cards can also go to science bonuses, war with neighbours or plain points; each wonder has its own power. Finishing a wonder ends the game, points decide. Lesson: several worthwhile things to collect, and almost no useless card. Rules: https://lib.sze.hu/images/Tarsasjatekok/90-7-wonders-architects-rulebook.pdf
- **Coloretto**: add a card to a row or take a row. Three colours count for you, all others against you, and bigger sets are worth much more. Lesson: the same row is good for one player and bad for the other, and each player chooses his own goal while playing. Rules: https://www.spellenlab.be/media/files/35b6c517786baafc6d55dff959e1216418d15ce2.pdf
- **Zooloretto**: the same choice with trucks, and a zoo where an enclosure takes one kind of animal. What does not fit costs points; coins repair mistakes. With two players the trucks hold 1, 2 and 3 tiles and the leftover truck is emptied. Lesson: space gives the reason why a load suits one player only. Rules: https://m.desktopgames.com.ua/games/353/zooloretto_rules_en.pdf
- **Space Base** (rejected: dice): ships on twelve numbers pay out on your rolls, or on the other player's. Lesson: getting something on the other player's turn. Rules: https://www.alderac.com/wp-content/uploads/2023/04/2023-04-21-spacebase-rulebook-optimized.pdf
- **Quacks & Co.: Quedlinburg Dash** (rejected: for children): a race by pulling food from a bag that you improve on the way. Lesson: a race with a surprise every turn. Only reviews were read: https://boardgamegeek.com/boardgame/354886/quacks-and-co-quedlinburg-dash

## Open

1. Ask the owner whether he ever stopped to think about taking a pile or waiting. If not, the main idea fails: change it before adding anything.
2. The player who starts wins about 68% between equal computer players. Find a rule that brings it near 50%, measured with `tools/balance.js`.
3. Missions can be won with very few cards, even 1 against 0. Make them feel bigger.
4. The groups are all alike, and he likes different wonders: groups with their own ability are not designed yet.
5. The two kinds each mission needs are Claude's choice; the missions themselves are real events, but their details still need sources.
6. If he approves the game: write its design doc by `docs/design-rules.md` and move it to `games/`.
