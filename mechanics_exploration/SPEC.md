# Chain game — content format v2

## Goal
Players connect entities into chains. Each modifier entity applies an operation to what reaches it and passes the result on. Players discover combinations; the designers do not list recipes. No theme yet. Must stay understandable for children.

## Fixed decisions
- Everything is an entity (no materials category, no nodes collection).
- Operations are generic and reusable; no per-entity recipes.
- Compatibility comes from properties, never from lists of allowed pairs.
- Multi-input operations are supported.
- JSON + JSON Schema 2020-12, plus a semantic validator.
- The 18 modifiers stay: magnifying glass, reducing lens, adder, subtractor, multiplier, divider, furnace, freezer, water, drying rack, grinder, paintbrush, bleach, mold, glue, knife, press, sieve.

## Files
- `game-schema.json` — structure.
- `game.json` — example content; all 18 modifiers, 10 example chains.
- `validate_game.py GAME.json [-v]` — structural + semantic + chain checks. `-v` prints what each chain step produced.
- `tests/run_tests.py` — builds `tests/cases/*.json` and checks each is accepted or rejected (15 cases).

## Format
Top level: `format_version` (2), `properties`, `entities`, `operations`, optional `chains`.

**properties** — `id: {type, description, choices?, min?, max?, default?}`. Types: number, integer, boolean, text, choice. Numbers are kept inside min/max after every change.

**entities** — `id: {name, properties: {prop: value}, parts?: [entity ids], operation?: op id, settings?: {...}}`.
- `parts` = what the thing is made of (a mixture, a glued object).
- `settings` = the modifier's own numbers for its operation (magnifying glass factor 2, reducing lens factor 0.5). This is how one operation serves several modifiers.

**operations** — `id: {name, inputs, settings?, requires, effects, partial_effects?, output}`.
- `inputs`: `{name, from}`; `from` is `chain` (what arrives along the chain, exactly one), `slot` (an extra entity plugged in at the side, e.g. paint for the paintbrush), or `self` (the modifier itself).
- `settings`: declares which settings the modifier entity must give (`number`, `integer`, `text`, or `property` = the name of a property).
- `requires`: checks `{input, property, is, value?, else}`. `is`: present, absent, equal, not_equal, above, at_least, below, at_most. `else`: `incompatible` or `partial`. `parts` can be checked with present/absent.
- `effects`: a list of building blocks run in order:
  - `add`, `subtract`, `multiply`, `divide`, `set`, `unset` — change one property.
  - `split` — into N pieces; listed properties are shared out (size 6 → 3 + 3).
  - `combine` — several inputs into one new thing; listed properties are summed, equal ones kept, different ones dropped; the inputs become its parts.
  - `create` — a new thing (juice), copying some properties.
  - `separate` — split a thing's parts by a property limit (sieve).
- Values are a literal, `{"setting": x}`, or `{"input": x, "property": p}`.
- Names (`{target} piece`) can use input or result names.
- `output`: which names pass on along the chain. Several outputs = several things travel on.

**Compatibility** (replaces the old free-text `compatibility_rules`):
1. Any failed check with `else: incompatible` → incompatible, nothing happens.
2. Else any failed check with `else: partial` → partial, `partial_effects` run instead.
3. Else → works, `effects` run.
4. Missing value or divide by zero during effects → incompatible.

**chains** (examples/tests only) — `{name, start, steps: [{entity, slots?, expect?}]}`. A step that turns out incompatible without `expect: incompatible` is reported as an error.

## Reference behaviour (in the validator, not final engine rules)
- When several things travel along the chain, the next modifier acts on each one separately.
- An incompatible thing passes on unchanged.
- A step's result is works (all worked), incompatible (none did), or partial (mixed or partial).

## Open questions (need a decision)
1. What do the maths modifiers act on? The example uses a placeholder property `number`. Its meaning is undecided.
2. Incompatible connection: the thing passes on unchanged (current), or the chain refuses the connection?
3. When an apple is cut, every property except size is copied to both pieces (including `number` and `juicy`). Is that right, or should some properties be shared out or dropped?
4. No partial example exists among the 18 in `game.json`; the format supports it (see `tests/`). Which modifiers should have partial results?
5. Example values (sizes, +50 furnace, ±20 wetness, hole size 3) are placeholders.
6. Branching and joining chains: slots cover side inputs; full branching is not designed yet.

## Next phase
Phase 4: the real engine. `Runner` in `validate_game.py` is a minimal working reference to start from.
