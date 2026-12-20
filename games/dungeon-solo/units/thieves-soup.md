# Thieves soup (step 2 of docs/design-rules.md)

Feeling: Pickpockets and swindlers. They take what the hero has: his passive, his gold, his coins at the gate, his fists as their own strength. They make no big hits; they make the hero poorer and plainer.

Game terms: a step and a hit each count as time passing. Triggers used: a hit, a step, a kill, a death, the hero's active, the hero's gold. Tiles never move except that two may swap. No summons, no marks.
Concepts: kernel: steal, information, copy, placement_rules, board_clog, junk_cards; added: summon, free_play, banish, bounce_enemy, debuff, rule_change, selection, tutor, destroy, merge_attach, self_destruct, strikes_with_defence
Links: the 12 tightest links between these concepts (level, then games); texts as in concept_links.tsv
- destroy + summon (level 3, 8 games): waits: kills it for its death effect / waits: makes units die
- self_destruct + summon (level 3, 6 games): waits: puts your units into play / waits: dies by its own effect
- banish + summon (level 3, 4 games): type: puts units into play / waits: puts your units into play
- copy + destroy (level 3, 4 games): waits: kills it for its death effect / type: makes your units die: {B} copys them
- copy + summon (level 3, 4 games): waits: puts it into play: its summon effect goes off / waits: puts your units into play
- free_play + summon (level 3, 4 games): waits: plays it: its effect goes off / waits: is played
- copy + free_play (level 3, 3 games): waits: plays it: its effect goes off / waits: is played
- copy + self_destruct (level 3, 3 games): type: dies by its own effect: {B} copys them / waits: puts it into play: its summon effect goes off
- destroy + free_play (level 3, 3 games): waits: plays it: its effect goes off / waits: is played
- free_play + junk_cards (level 3, 3 games): waits: plays it: its effect goes off / waits: is played
- free_play + self_destruct (level 3, 3 games): waits: is played / waits: plays it: its effect goes off
- banish + free_play (level 3, 2 games): waits: plays it: its effect goes off / puts: puts it into play from the deck
Keywords: keyword_lift.py Thieves, top 3 per concept: steal: Devotion (gwent x11), Zeal (gwent x4), Order (gwent x2); information: Resilience (gwent x5); copy: Counter (gwent x8), Countdown (runeterra x5), Landmark (runeterra x3); placement_rules: Disloyal (gwent x89), Airdrop (duelyst x102), Forcefield (duelyst x18); board_clog: Zeal (gwent x3); junk_cards: Quick Attack (runeterra x4), Burst (runeterra x3)

Cards read in full (library text), 9 games:

| Game | Card | Query | What it does | Gives | Fits |
|---|---|---|---|---|---|
| gwent | Vigo's Muzzle | compare | Lock an enemy unit with 6 or less power and Seize it. | locks a unit and takes it | silencing the hero's passive |
| gwent | Master of Puppets | compare | Order: Seize a bronze enemy unit, then move self to the opposite row. Cooldown: 2 | takes control, then moves | taking what is the other side's |
| gwent | Mage Torturer | compare | Veil. Assimilate. Deploy: Give an enemy unit Spying. | marks an enemy so it is watched | information about the hero |
| duelyst | Dominate Will | compare | Take control of an enemy minion nearby your General. | control of a nearby enemy | taking something that is near it |
| duelyst | Scroll Bandit | compare | Backstab: (1). Whenever this backstabs, steal a spell from your opponent's deck. | bonus damage and a steal on the first strike | Sneak: first-hit bonus |
| duelyst | Archon Spellbinder | compare | Your opponent's non-Bloodbound spells cost 1 more to cast. | the other side's actions cost 1 more | Customs and Tollkeeper: a price |
| duelyst | Sand Trap | compare | Choose an enemy minion. It can no longer move. | a unit pinned in place | not used here (belongs to Growers) |
| faeria | Magda's Rose | compare | Gain control of an enemy creature. | control of an enemy | taking what is the hero's |
| faeria | Shozen, the Sky Eater | compare | Flying, Charge 3 The first time Shozen would kill a creature in combat, instead swallow and gain control of it. | takes the kill for itself | not used here (belongs to Devourers) |
| runeterra | Pilfered Goods | compare | Keywords: Plunder. Nab 1. Plunder: Nab 1 more. | takes from the other side, more when plundering | Cutpurse: a hit takes gold |
| runeterra | Loaded Dice | compare | Next round, when you damage the enemy Nexus, Nab 1. | takes something when it damages | Cutpurse: tied to a hit |
| runeterra | Hush | compare | Silence a unit this round. | silences a unit | Pickpocket: silence |
| marvel_snap | Rocket and Groot | compare | Moveable once. After your opponent plays a card here, steal 1 Power from it. | steals a number from what the other side played | Mimic: takes the hero's number |
| marvel_snap | Oscorp Tower | compare | After turn 3, all cards here switch sides. | sides switch | the idea of taking sides |
| marvel_snap | Isle of Silence | compare | Ongoing effects are disabled here. | passive effects off | Pickpocket: the hero's passive off |
| marvel_snap | Iron Lad | compare | On Reveal: Copy the text of your deck's top card. | copies a text | Mimic: copies |
| stormbound | Stoic Protectors | compare | Before moving, disable the ability of 1/2/2/3/4 surrounding enemy unit/units/units/units/units | disables abilities around it | Pickpocket |
| stormbound | Curse of Strings | compare | Convert a target enemy unit with 7/9/11/14/17 or less strength to fight for you | converts a unit by strength limit | Hoarder: a limit decides |

Ten units (each one ability; all different in essence; the passive and gold ones touch different things):
- Pickpocket: the hero's passive does nothing while it is alive. Isle of Silence, Hush, Stoic Protectors.
- Mimic: its strength equals the hero's fists while it is alive. Rocket and Groot (steal Power), Iron Lad (copy).
- Tollkeeper: the hero pays 1 gold to step onto a tile touching it, and cannot if he has none. Archon Spellbinder (costs 1 more).
- Sneak: its first hit each level deals 2 more. Scroll Bandit (Backstab).
- Impostor: its strength is the hero's hearts, at least 1. Iron Lad, Mage Torturer.
- Loaded dice: its hit goes through armor while the hero has more armor than hearts. Loaded Dice, Curse of Strings.
- Bandit: each time it hits the hero, his fists are 1 less for the rest of the level, up to 2. Rocket and Groot, Pilfered Goods.
- Informant: each time the hero steps onto a tile touching it, it gains 1 strength, up to 3. Mage Torturer, Scroll Bandit.
- Shoplifter: when the hero steps onto a tile touching it, his fists are 1 less until time has passed twice. Rocket and Groot, Scroll Bandit.
