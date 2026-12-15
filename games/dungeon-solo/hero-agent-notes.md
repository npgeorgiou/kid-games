# Hero ideas for dungeon-solo (agent run, 12 factions)

Words used. A "fight" is a step onto a monster. "Neighbours" are the up to four tiles next to the hero. "Non-monster tile" is a gold, healing or item tile. Library keyword meanings come from the `# term:` lines of `library/games/<game>.md`; where the file gives none, the meaning is marked "my knowledge, not checked in the library". Lift means how many times more often a concept's cards carry that keyword than the average card of that game.

One caution on the evidence: many keywords with a high lift are named for one game and the library file does not say what they do (for example Patience, Flanking, Curse, Deathless). I did not build on those. Each idea rests mainly on the faction's own signature from `kernel_factions.md`.

## Arcanists

- Signature: Spells that grow stronger, repeat, and hit many (Spell Power, Chain, Resonance "effects happen twice", Reprise).
- Passive: Chain. The fight right after the hero stepped onto a non-monster tile has +1 strength. It ends after that fight.
- Active: Echo. Tap the button. The next gold tile or healing tile you step onto pays or heals a second time. An item tile gives nothing extra.
- Help: Echo makes a gold or healing step bigger, and that same step switches Chain on for the next fight. Passive is about fights, active is about tiles.
- Evidence: Kernel "Repeat or double triggers" and the old-idea lines Chain ("a spell does more if your last action this round was a spell too") and Resonance ("effects happen twice"). Library: repeat_trigger has Landmark, lift 6.8, Runeterra (5 of 18 cards); the file gives no text for it, so I did not use it. Retain, lift 2.2 on spell_power, sts1: a card stays in hand instead of being discarded (sts1 term). Weak, not used.
- Doubts: Rule 8, the second pay is not an item. "A tile's effect happens twice" needs a rule.
- Second idea, active: Blast. Tap the button, then tap a neighbour. The next fight hits that tile and every tile in a straight line behind it, once each, with the hero's strength. Evidence: aoe_damage, Blast lift 13.8, Duelyst (5 of 81 cards): my knowledge, not checked in the library, hits every enemy in a line; Sweep lift 6.4, Monster Train: attacks all enemy units (library term). Needs a rule (hits on tiles that were not stepped on).

## Menders

- Signature: Units refuse to die, and healing and hitting go together (Lifebond, Last Stand, Mending triggers).
- Passive: Lifebond. When the hero kills a tile, it heals 1 health.
- Active: Last Stand. Tap the button. In the next fight the hero cannot fall below 1 health.
- Help: Last Stand lets the hero survive a risky fight, and the kill in that fight then heals through Lifebond.
- Evidence: Old-idea lines Lifebond ("damage my strike deals heals") and Last Stand ("the first time each round I would die, I survive"). cheat_death: Rebirth lift 74.5, Duelyst (8 of 15 cards): the minion leaves an egg when it dies and comes back (library line in duelyst.md). Deathless lift 108, Runeterra (3 of 23): the file gives no text. lifesteal concept (16 cards) has no keyword above the filter. Regeneration lift 103.5, Runeterra (16 of 24): my knowledge, not checked: a unit heals over time.
- Doubts: None for the rules. Last Stand does not take away a strike, it only keeps health at 1.

## Legion

- Signature: Many bodies strong together (Muster "+1 strength for each other ally", Deep Column, Rally).
- Passive: Muster. +1 defence for every 2 monsters among the neighbours, so 0, +1 or +2. It follows what the player sees.
- Active: Quick Strike. Tap the button. In the next fight the hero strikes first. If the tile dies, it never strikes back.
- Help: A crowd of monsters makes the passive strong. Quick Strike removes one monster of the crowd without a wound.
- Evidence: Kernel "Take less damage", "Temporary bonus". damage_reduction: Tough lift 28.6, Runeterra (30 of 87): takes 1 less damage (library term). fight_enemy: Fast lift 7.5, Runeterra (11 of 58): my knowledge, strikes quicker. Quick (Monster Train): attacks before enemy units in combat (library term); Blitz line Quick in the old idea.
- Doubts: "Strikes first" needs a rule, because the design says both strike at the same time. Rule 10 is fine, the active may take away a strike.

## Bastion

- Signature: You cannot break through it, and trying hurts (Unbroken, Brace, Palisades).
- Passive: Unbroken. +1 defence for every fight in a row in which the hero lost no health. The bonus drops to zero when health is lost.
- Active: Brace. Tap the button. In the next fight the hero strikes with its defence number instead of its strength number.
- Help: High defence keeps the streak alive. A high streak makes Brace a heavy hit.
- Evidence: Old-idea lines Unbroken ("took no damage this round, +1 defence") and Brace ("my strikes use my defence instead of my strength"). strikes_with_defence: Formidable lift 225.9, Runeterra (8 of 11 cards): the file gives no text; the concept name says it. defence_gain, Immobile lift 4.9, Runeterra, low.
- Doubts: Rule 3: the streak resets, and the player sees it as the hero's defence bar. It is capped at 10 with sizes set later.

## Ascendants

- Signature: Units grow while sheltered in the back, then step to the front. Far Reach: strike the enemy far away in a straight line.
- Passive: Nurture. +1 strength while the hero stands on an edge tile, +2 on a corner tile. In the middle, nothing.
- Active: Far Reach. Tap the button, then tap a monster in the hero's row or column that is not next to it. The hero strikes it from where it stands, with its strength. That monster does not strike back. This is the teleporting strike.
- Help: Corners and edges give the bonus and also give long straight lines for Far Reach. The bonus makes the shot hit hard.
- Evidence: Old-idea lines Nurture ("+1|+1 if I am not in your front row") and Far Reach. ranged: Ranged lift 33.8, Duelyst (29 of 33 cards): hits any tile on the board (duelyst.md); Ranged Attack lift 48.1, Faeria (8 of 10): hits the first enemy in a straight line at any distance (faeria.md). I used the Faeria meaning.
- Doubts: The position bonus is not growth; it depends on where the hero stands (rule 3 allows it). Needs a rule: a strike on a tile that was not stepped on, which does not strike back, and what refills the killed tile.

## Collision

- Signature: Shoves enemies into each other. Damage nearly always hits two tiles.
- Passive: Collision. When the hero hits a monster, the tile straight behind it takes the same hit as well. If nothing is behind it (the edge), a tile beside the fought tile takes the hit. Gold, healing and item tiles take nothing. The second hit does not strike back.
- Active: Bump. Tap the button, then tap two monster tiles that touch each other. Each takes one hit with the hero's strength.
- Help: The passive weakens a second tile, and Bump finishes weakened ones. Both are about two tiles at once.
- Evidence: Old-idea line Collision: "both take damage equal to the strength of the unit that pushed". Kernel "Hits my own side too", "Deal damage". Tiles never move, so a push cannot be used; I kept only the "two tiles take damage" half. Library: forced_movement, Dash lift 13.4, Faeria (27 of 36): a unit moves when summoned (faeria.md); damage, Impact lift 6.8, Runeterra: the file gives no text. Both only weakly fit the grid.
- Doubts: "Nearly always two" holds only when the second tile is a monster; with a gold tile behind, the hit is lost. A second hit that kills: does it pay gold? Needs a rule.

## Thieves

- Signature: Plays with the enemy's resources and slips into places (Theft, Infiltrate, Fence, Tribute).
- Passive: Fence. Every kill pays 1 more gold.
- Active: Slip. Tap the button, then tap any tile, even one that is not a neighbour. The hero steps onto it as a normal step. A fight then happens as usual.
- Help: Slip lets the hero reach a rich tile, and Fence makes the kill there pay more.
- Evidence: Old-idea lines Fence ("+1 carry-over when you play a stolen card"), Tribute ("+1 carry-over"), Infiltrate. placement_rules: Airdrop lift 101.5, Duelyst (10 of 11): my knowledge, not checked, a unit can be put anywhere; Disloyal lift 88.9, Gwent (16 of 16): the unit is played on the enemy's side (gwent term "Spying" line). Library keyword Backstab (Duelyst, flanking): a bonus from behind; not usable on a grid without a "behind".
- Doubts: Rule 5 is fine. Slip is a step to a non-neighbour: needs a rule. Rule 3: the gold bonus is a flat +1, not growth.
- Second idea, active: Pickpocket. Tap the button and pay 1 health, tap a neighbour monster: its gold is paid to you now and it pays nothing when killed later. Needs a rule (a robbed tile remembers).

## Rotborn

- Signature: Rot, Blight and deaths that feed on (Remains, Spreading, Destroy outright, Sacrifice).
- Passive: Rot. A monster that is already hurt (visible damage) strikes 1 weaker in a fight.
- Active: Deathtouch. Tap the button and pay 1 health. In the next fight any hit that wounds the tile kills it.
- Help: Rot weakens a half-dead monster; Deathtouch finishes a big one that two fights could not.
- Evidence: Old-idea lines Remains, Blight ("lowers the supply of the enemy's lane"). Kernel "Destroy outright", "Sacrifice my own units". destroy: Deathtouch lift 28.3, Faeria (5 of 17): any damage kills; Touch of Death lift 32.8, Inscryption (4 of 9): my knowledge, not checked, same idea. sacrifice: Eaten lift 12.8, Monster Train (7 of 24): a unit eaten by the front unit (library trigger). I could not use Remains and Spreading: no summons and no remains in the rules.
- Doubts: The design does not say a monster keeps damage between fights, so Rot needs the rule that monsters have visible health that stays. The boss must be excluded from Deathtouch; needs a rule.

## Reedstalkers

- Signature: Hunters who sweep a whole bank and weaken (Silent from Slay the Spire: draw, discard, make weaker, hit many).
- Passive: Hunter. +1 strength against a monster that has no other monster next to it.
- Active: Sweep. Tap the button. The hero hits every monster in its row, each once, with its strength, without stepping. They do not strike back.
- Help: Sweep thins out the row, and the lone survivors are easy prey for Hunter.
- Evidence: Kernel "Damage to many at once", "Make a unit weaker". aoe_damage: Sweep lift 6.4, Monster Train (5 of 48): attacks all enemy units (library term); Frenzy lift 13.8, Duelyst (21 of 81): my knowledge, hits all enemies next to the minion. The concept multi_attack (Scout lift 60.6, Double Attack, Celerity, Multistrike) is the faction's trait, but it breaks rule 8 (nothing strikes twice), so I did not use it. debuff: Curse lift 80.2, Runeterra: no text in the file, not used.
- Doubts: Sweep needs the same rule as Far Reach (hits tiles not stepped on). Hunter is not exactly the faction's signature; the best fit (multi-attack) is forbidden.

## Frostborn

- Signature: Freeze enemies so they deal no damage, heal in the cold, store up for the big march.
- Passive: Thaw. Stepping onto a gold tile also heals the hero 1 health.
- Active: Freeze. Tap the button, then tap a neighbour monster. In the fight with it, its strength is 0.
- Help: A frozen monster is a free fight, and gold tiles then restore the health that harder fights cost.
- Evidence: Kernel "Attack set to 0", "Heal every turn". Frostbite: sets an enemy unit's power to 0 for the round (Runeterra term). Dazed in Monster Train: can't attack. Regeneration lift 103.5, Runeterra (16 of 24): heals over time (my knowledge). attack_zero has no high lift keyword (Burst lift 3.1, Overwhelm 3.0, Runeterra), so those were not used.
- Doubts: Rule 10: active may remove a strike, fine. Rule 4: the gold tile and the heal are two events; I read the passive as one effect (heal).

## Devourers

- Signature: Sacrifices its own, multiplies the strength of the rest.
- Passive: Furnace. +1 strength for every 2 health the hero is missing, up to 10 in total.
- Active: Devour. Tap the button and pay 2 health. In the next fight the hero's strength is doubled, up to 10.
- Help: Paying health for Devour raises Furnace too, so the next fight is huge. A hurt hero is a strong hero.
- Evidence: Kernel "Double or multiply stats", "Sacrifice my own units". sacrifice: Summon Dervish lift 44.7, Duelyst (7 of 25), Eaten lift 12.8, Monster Train. stat_multiply: Immobile lift 63.4, Runeterra (10 of 28): the file gives no text. Berserk (Gwent): activates when power drops below a threshold (gwent.md): the reason for strength that rises with health missing.
- Doubts: Rule 9 allows a "health missing" bonus up to 10. Risk: the hero may die while paying health; sizes later.
- Second idea, active: Banish. Pay 2 health, tap a monster: it leaves the grid with no gold and the tile is refilled at once. Evidence: banish, Purge lift 30.8, Monster Train (10 of 10): removed for the rest of the run (library term). Needs a rule (a tile removed without a step).

## Growers

- Signature: Strengthens and toughens, roots the enemy in place (Monoliths, Foundations, Taunt, Immobile).
- Passive: Garden. +1 strength while at least 2 of the neighbours are not monsters.
- Active: Bloom. Tap the button. In the next fight, defence +2.
- Help: In a quiet corner the passive makes a good strike. Bloom makes the one needed hard fight safe.
- Evidence: Kernel "Defence gain" (49 of 100), "Attack gain" (42 of 100), "Taunt". Old-idea lines Foundations ("+1|+1 for each Immobile ally next to me"), Inscription ("if I am next to two allies"). taunt: Provoke lift 24.8, Duelyst (39 of 45): enemies nearby can only attack this unit; Taunt lift 16.0, Faeria (22 of 30). immobilize: Provoke lift 17.7. Every tile on the grid already sits still, so Lock and Immobile add nothing to a hero.
- Doubts: Taunt cannot be used: tiles do not choose targets.

## Ideas that need a new rule

1. A hit on a tile the hero did not step onto, which does not strike back (Collision passive and Bump, Ascendants Far Reach, Reedstalkers Sweep, Arcanists Blast). Also: does a kill by it pay gold, and is the killed tile refilled at once?
2. A step onto a tile that is not a neighbour (Thieves Slip).
3. A strike that lands first, with the tile's strike cancelled if it dies (Legion Quick Strike); the design says strikes are simultaneous.
4. A tile's effect that happens twice (Arcanists Echo).
5. Monsters that keep visible damage between fights (Rotborn Rot).
6. A boss that Deathtouch cannot kill (Rotborn).
7. A robbed tile that pays nothing later (Thieves Pickpocket), and a tile removed with no step (Devourers Banish).
