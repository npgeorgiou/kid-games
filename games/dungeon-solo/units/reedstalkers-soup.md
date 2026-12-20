# Reedstalkers soup (step 2 of docs/design-rules.md)

Feeling: Marsh stalkers that never win a fair fight and do not try to. They make the hero weaker and sicker: smaller fists, thinner armor, poison that keeps working after the hit, a clock that runs. They are fragile and cheap, and they punish the hero for being slow.

Game terms: a step and a hit each count as time passing. Triggers used: a hit, time passing, a step, a death, the hero's fists, armor and tools. Hero stats go 0 to 10. No summons, no marks.
Concepts: kernel: draw, discard, damage_over_time, debuff, multi_attack, aoe_damage; added: damage, board_clog, hand_disruption, in_hand_buff, spell_power
Links: the 12 tightest links between these concepts (level, then games); texts as in concept_links.tsv
- aoe_damage + damage (level 3, 8 games): type: damages enemy units or players / waits: kills it for its death effect
- aoe_damage + draw (level 3, 6 games): waits: makes enemy units die / waits: kills it for its death effect
- damage + draw (level 3, 6 games): type: damages the enemy player / type: damages enemy units or players
- damage + damage_over_time (level 3, 5 games): type: damages enemy units or players / waits: makes enemy units die
- aoe_damage + in_hand_buff (level 3, 4 games): waits: damages enemy units or players / waits: kills it for its death effect
- damage + debuff (level 3, 4 games): stronger: removes their Block: its damage gets through / waits: makes enemy units get a keyword or status
- damage + in_hand_buff (level 3, 4 games): type: damages the enemy player / waits: damages the enemy player
- damage + spell_power (level 3, 4 games): waits: damages enemy units or players / waits: makes enemy units die
- draw + in_hand_buff (level 3, 4 games): waits: makes you draw cards / waits: fills your hand
- damage + multi_attack (level 3, 3 games): type: damages the enemy player / waits: makes your units die
- board_clog + damage (level 3, 2 games): type: damages enemy units or players / waits: kills it for its death effect
- damage + discard (level 3, 2 games): type: damages enemy units or players / waits: makes you discard cards
Keywords: keyword_lift.py Reedstalkers, top 3 per concept: draw: Enlightened (runeterra x5), Brash (runeterra x4), Burst (runeterra x2); discard: Fleeting (runeterra x17), Focus (runeterra x5), Burst (runeterra x3); damage_over_time: Bonded (gwent x5); debuff: Curse (runeterra x80), Focus (runeterra x5), Slow (runeterra x2); multi_attack: Scout (runeterra x61), Celerity (duelyst x47), Double Attack (runeterra x61); aoe_damage: Frenzy (duelyst x14), Blast (duelyst x14), Skill (runeterra x5)

Cards read in full (library text), 9 games:

| Game | Card | Query | What it does | Gives | Fits |
|---|---|---|---|---|---|
| runeterra | Desert Duel | compare | Give an enemy -2\|-0 this round. An ally and that enemy strike each other. | the enemy's Power is cut | Stinger: the hero's fists are cut |
| monster_train | Forced Contamination | compare | Extract 3. Apply Melee Weakness 3. | melee gets weaker | Stinger |
| runeterra | Erastin, the Disgraced | compare | Keywords: Fearsome. When I'm summoned, grant me Deathless. Attack: Give enemies -1\|-0 this round. | its attack cuts the enemy's Power | Stinger |
| inscryption | Pelt Lice | compare | Sigils: Double Strike. Traits: Lice. | strikes twice | Twin |
| gwent | Kikimore Worker | compare | Whenever you play an Insectoid, gain 1 Armor. Exposed: Destroy self. | armor lost has a cost | Rust: armor as the thing to take |
| gwent | Fangs of the Empire | compare | Deploy: Poison an enemy unit. | poison | Poisoner |
| gwent | Cockatrice | compare | Deploy: Boost self by 2 for each adjacent Beast. Predator: Also Poison an enemy unit. | poison on top of a body | Poisoner |
| gwent | Hammond | compare | Deploy: Move an enemy unit to the other row and give it Bleeding (2). Increase the Bleeding duration by 1 for each adjacent Pirate. | a bleed that lasts a set number of turns | Poisoner: a set length |
| faeria | Crystal Flower | compare | Gift - Swallow a creature. At the end of your turns, deal 1 damage to this. | a body that wastes each turn | Wasting |
| faeria | Dancing Blade | compare | Flying, Jump At the end of your turn, deal 3 damage to all adjacent enemies. | end-of-turn damage | the end-of-turn clock |
| runeterra | The List | compare | Grant an enemy Vulnerable. If it's already Vulnerable, the strongest ally starts a free attack Challenging it. | marks a unit as vulnerable | Spore |
| runeterra | Golden Narwhal | compare | Keywords: Elusive, Vulnerable. | a body that is Vulnerable | Brittle: it takes more damage |
| runeterra | Minotaur Reckoner | compare | Round Start: Stun the weakest enemy. | stun | Stunner |
| marvel_snap | Jotunheim | compare | End of Turn: Cards here lose 1 Power. | power lost each turn | Wasting |
| sts1 | Blind+ | compare | Apply 2 Weak to ALL enemies. | weak on everyone | the debuff idea |
| sts1 | Flex Potion | compare | Gain 5 Strength. At the end of your turn, lose Strength. | strength that runs out | Wasting |
| stormbound | Fluffy Badboxers | compare | After attacking, confuse all weaker enemy units | a debuff after attacking | Stunner |
| monster_train | Energy Siphon | compare | Apply Spell Weakness 1 to an enemy unit. | spells weaker | Wilt |
| monster_train | Urchin Spines | compare | Consume. Apply Spell Weakness 2 to enemy units. | spells weaker | Wilt |
| into_the_breach | Alpha Spiderling | compare | Health 1, move 3. Weapons/skills: Tiny Mandibles: Weak 2 damage attack against a single adjacent target. | a weak body with a small attack | Brittle: small and fragile |

Ten units (each one ability; all different in essence):
- Stinger: the hero's fists are 1 less while it is alive. Desert Duel, Erastin, Forced Contamination.
- Rust: the hero's armor is 1 less while it is alive. Kikimore Worker (armor is a thing others lose).
- Poisoner: when it hits the hero, he takes 1 each time passes for the next 3 times. Fangs of the Empire, Cockatrice, Hammond (a bleed with a set length).
- Spore: when it dies, the hero takes 1 more damage from every monster hit until the level ends. The List (Vulnerable). A kill that has a price.
- Wilt: fireballs and knives deal 1 less damage while it is alive. Energy Siphon, Urchin Spines (Spell Weakness).
- Envy: its strength is 1 for each item the hero owns, at most 5. Wharf Rat (grows with what the enemy has done).
- Frail: armor tiles give the hero 1 less armor while it is alive. Turnip (names Frail), Blind+ (weak on everyone).
- Tangle: a step onto a tile touching it counts as two times passing. Dancing Blade (end-of-turn damage) and Jotunheim (end-of-turn effects) as the clock source.
- Twin: when it hits the hero, it hits twice (each counts, so armor stops both). Pelt Lice (Double Strike).
- Burr: each time the hero steps onto a tile touching it, his armor is 1 less. Kikimore Worker (armor is a thing others lose).
