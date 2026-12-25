# Warnings

- After changing `tools/fight.c` run `python3 tools/make_wasm.py`; the build refuses without it.
- Numbers live only in `tools/units.txt` (fights) and `src/rules.js` (beacons, coins, training); never write them anywhere else.
- The rules are in `design.md` part 2, "Core mechanics": read them before proposing anything.
- Heroes, enemies and items are designed by `unit-design.md`.
- `corpus/example-cards.md` shows cards that work together; its rows are not heroes or enemies.
- Three Bases' cards are written for hands, decks and boards: say each one in this game's words (`corpus/cards-in-our-words.md`) before judging it.
- Ask with `tools/ask.py`, as `corpus/asking.md` says, before proposing any ability, item, room or town idea: the rank games and the card library both. Never design from the notes or the head.
- Take only mechanics from Three Bases and other games, never names or wording.
- What another game has is not in this one unless `design.md` says so. The corpus tells what other games do.
- Do not suggest bosses, things left on the ground, showing what enemies will do, passives on characters, stress, energy, percent chances (except critical hits, which are luck), walking between rooms, or numerals for the life bar (damage, healing, states and prices are written as numbers), strength and loot.
- Do not soften the setting: how gruesome it may be is in `design.md`, "Setting".
- Options offered to the owner stay in every later table with their letters until he rejects them; never pick for him.
- The reason why a being fits a faction comes from its source only; never invent a person or a deed to make it fit.
- Match a being to the whole idea of a faction (who it is, how it wins), never to single words of its description.
- Never write design rules of your own into the docs: the owner's few rules are enough, the rest is judgement.
- A level is ten battles against one family; no doors, no dangers, no room with a rule of its own; in every battle somebody stands twice.
- An enemy steps only to reach a place from where he can do what he cannot do now; an effect without a use for him or a friend is left out.
