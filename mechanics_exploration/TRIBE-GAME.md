# Tribe game — decisions so far (2 Dec)

## Decided by the owner
- A tribe survives the seasons; one turn = one season; at turn start the kid arranges, at turn end all chains run.
- Several chains per turn. A year has four seasons, one run each; the year ends after the fourth. Results of a run can feed later runs or make new pieces.
- Results are kept in a store; the store can grow through something the players do.
- Steps are the 18 modifier pieces; all stay, including the lenses and the four number pieces.
- Pieces come from: a starting set, year-end gains, chain results, finds on the land.
- Chains start on the land. Small chains at first; limits on steps per chain and on pieces owned.
- Inspired by Path of Exile gems: a thing keeps what it is; pieces change its amounts (how many, how big, how hot…), so no new pictures are needed per result.
- Each piece does one simple thing; no trade-offs or costs.
- Dangers do not go through chains. A danger is both a requirement and a thing on the map. No attacks or violence (for kids).
- Year end adds pieces and dangers.
- The game ends after a set number of years; then the tribe has survived.
- Size is a number (1, 2, 3… 10); pieces stack (two magnifying glasses = four times as big).
- Choices carry over to the next year (replaces designed seasons with replay).
- People man the pieces: every piece on the map needs one person standing on it.
- Map of hexes; chains are roads from the land to the camp, one piece per hex; dangers walk in on their own roads; roads can cross and a piece on a shared hex changes both.
- Hunger counts how much food arrives (total size), not how many pieces.
- Piece colours: red = start pieces (the first piece of a chain), blue = changes countable properties, green = changes physical properties.
- Words: gears = the pieces placed on the map; gems = what fills a person's sockets.
- Each person has three sockets: one red, one green, one blue. People gain gems to fill them. A gem in a socket lets that person work gears of that colour. Everyone has all three sockets from the start; gems come from year missions and from growing up.
- People are the reason (needs and missions belong to persons), the skills (sockets decide what they can work) and the growth.
- Clay is available all year.
- Each land place gives one resource. Wood can be gathered all year.
- A chain starts with its red gear; removing the red gear removes its chain.
- The magnifying glass makes a thing bigger (its size number), not more things. Needs are numbers (e.g. people need 4 food).
- Each season, chains and gears that do nothing are shown grey; every need of the season is shown.
- First year mission: the pregnant woman needs warmth, comfort, and the scary wolf taken away.
- Look (3 Dec): the hex terrain tiles (forest, desert, mountain, tundra), recoloured into four seasons: `tiles/<season>/<terrain>/`, made by `tiles/make_seasons.py` from `tiles/source/` (which also makes a plain grass tile, `forest_21_plain`); summer and spring grass green, checked by `tiles/test_seasons.py`.
- Food is shared; if it is short, one person picked at random is sick the next season: their pieces stay on the map but do not work (3 Dec). Pieces always stay on the map.
- Winter warmth is one shared fire at the camp: the whole tribe is warm or cold together (3 Dec); cold has the same consequence as hunger (stand-in, not confirmed).
- Stand-in content must make real-world sense; when nothing sensible exists, ask the owner instead of inventing.

## Proposed, not decided
- 2 Dec, see chat: dangers as blocking things on the map (hungry wolf, snowdrift, flood) met by a road ending at them, growing if unmet; seasonal things and needs; pots grow the store. Year missions from persons (pregnant woman, hut, first pot, befriend the wolf, feast, painted pot).
- Open choice: knife, glue, sieve: blue or green.
- Assumed (owner did not answer): the wolf is driven away by burning wood (fire scares wolves); no meat, no fighting.
- Prototype 2 (stand-in content, first mission: hot meal for the pregnant woman): `mechanics_exploration/tribe-prototype.html`.

## Open
- How many years the game lasts.
- The list of things on the land and the list of dangers per season.
- What each piece does exactly (one line each).
- Starting pieces and step limit.

## Next
- Prototype 4 (`tribe-prototype.html`, checks `tests/prototype_test.py`, `tiles/test_seasons.py`): open points: whether a basket on its place should be draggable (chains are drawn from it now); what the 14 undecided pieces do (chain spec in `game.json`, or the owner says).
