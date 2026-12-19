# Menders soup (step 2 of docs/design-rules.md)

Feeling: The Salt Sisters will not let their own fall: they heal each other, refuse to die the first time, and turn every healing into a cost for the hero, so the hero must find the healer who keeps the wall alive.

Drain: not assumed. The library gives lifesteal to the Menders (kernel concept `lifesteal`); one unit uses it because the cards below carry it.

Game terms: a step and a hit each count as time passing. Triggers used: neighbours, a heal, a death, a kill, the hero's hearts, a step. No summons, no marks, tiles never move.
Concepts: kernel: heal, lifesteal, cheat_death, ping, revive, regeneration; added: block_armor, level_up, resource_gain, discard, permanent_growth, return_on_leave, damage_over_time, stat_loss
Links: the 12 tightest links between these concepts (level, then games); texts as in concept_links.tsv
- ping + resource_gain (level 3, 7 games): type: lets you gain the second resource (Bones) / type: damages the enemy player
- cheat_death + permanent_growth (level 3, 5 games): waits: more health or protection: survives damage / type: puts your units into play
- cheat_death + revive (level 3, 5 games): type: dies, comes back and dies again: {B} brings them back / waits: brings your units back from the dead
- permanent_growth + ping (level 3, 5 games): waits: makes enemy units die / type: damages enemy units or players
- permanent_growth + resource_gain (level 3, 5 games): type: lets you gain the second resource (Bones) / waits: makes this happen: resource gained
- permanent_growth + stat_loss (level 3, 5 games): waits: changes units' stats (for the ability it gives) / waits: changes its stats for its effect
- damage_over_time + ping (level 3, 4 games): type: damages enemy units or players / waits: damages it for its effect
- heal + ping (level 3, 4 games): type: damages the enemy player / waits: more health or protection: survives damage
- permanent_growth + revive (level 3, 4 games): type: puts your units into play / waits: puts your units into play
- ping + revive (level 3, 4 games): type: makes your units die: {B} brings them back / type: makes enemy units die
- revive + stat_loss (level 3, 4 games): type: {A} puts your units there, and {B} acts on units in its lane / waits: puts your units into play
- discard + permanent_growth (level 3, 3 games): type: makes you discard cards / waits: makes you discard cards
Keywords: keyword_lift.py Menders, top 3 per concept: heal: Regeneration (runeterra x37), Gorge (monster_train x10), Challenger (runeterra x3); cheat_death: Rebirth (duelyst x74), Deathless (runeterra x108), Ongoing (marvel_snap x6); ping: Impact (runeterra x28), Sharp Quills (inscryption x37), Sentry (inscryption x37); revive: Deathless (runeterra x80), When Discarded (marvel_snap x18), Last Breath (runeterra x10); regeneration: Regeneration (runeterra x104), Bonded (gwent x9), Challenger (runeterra x5)

Cards read in full (library text), 9 games:

| Game | Card | Query | What it does | Gives | Fits |
|---|---|---|---|---|---|
| gwent | Haern Caduch | compare | Resilience. Deploy: Spawn and play a Bear Witcher. Order: Heal the adjacent units by 2. | heal of the units next to it | Sister: touching monsters heal |
| gwent | Frog | compare | Doomed. At the end of your turn, trigger Vitality for adjacent units. Order: Move self to the other row. | a heal over time for neighbours | healing that comes each turn |
| stormbound | Temple of Time | compare | At the end of your turn, remember the state of surrounding friendly units and structures. At the start of your turn, restore 1/2/2/3/3 of them to that state. | restore of the units around it | healing tied to the neighbours' earlier state |
| duelyst | Fountain of Youth | compare | Fully heal all friendly minions. | full heal | Midwife: a full heal at once |
| monster_train | Unleash the Wildwood | compare | Restore friendly units to full health. | full heal | full heal as a payoff |
| runeterra | Wish | compare | Fully heal damaged allies. | full heal for the wounded | the heal reaches only the wounded |
| duelyst | Suntide Maiden | compare | Zeal: At the end of your turn, fully heal this minion. | full heal of itself each turn | Tidewatcher: it heals fully when time passes |
| duelyst | Moebius | compare | At the start of your turn, fully heal this minion and switch its Attack and Health. | full heal of itself each turn | the same, with a stat change |
| monster_train | Restore | compare | Restore 2 health. Apply Regen 1. | heal and regeneration | regeneration stacks on a heal |
| runeterra | Convincing Clash | compare | Keywords: Skill, Focus. An ally and an enemy Strike each other. They can't drop below 1 Health from this Strike. | survives a deadly strike at 1 | Unyielding: leaves 1 health |
| runeterra | Legion of the Severed | compare | Play: Grant Deathless to an ally in hand. | Deathless given to another | survival that can be given |
| runeterra | Amalgamation Of Vile Rites | compare | Keywords: Last Breath, Deathless. To play me, kill an ally. Last Breath: Heal your Nexus 2. | Deathless with a heal when it dies | survival tied to a heal |
| faeria | Divine Guardian | compare | Divine. When you would take lethal damage, prevent it and destroy this instead. | takes the deadly blow for another | Warder: it dies in place of a neighbour |
| duelyst | Sand Burrower | compare | When this minion survives damage, it returns to your action bar. | survives, then leaves | what happens after surviving |
| monster_train | Immortal Trade | compare | Apply Lifesteal 3 and Emberdrain 2 to a friendly unit. | lifesteal | Drinker: damage it deals heals it |
| monster_train | Morsel Excavator | compare | Eaten: Eater gains +3 Attack and Lifesteal 1. | lifesteal on a unit | lifesteal as a stat of the unit |
| stormbound | Hairy Chestnuts | compare | After surviving damage, drain up to 1/1/2/2/2 of the damage received from the enemy base | drain after surviving | drain only from damage dealt or received |
| gwent | Regis: Higher Vampire | compare | Order (Melee): Drain an enemy unit by the amount of boost it has. | drain | drain taken from a count |
| duelyst | Lightchaser | compare | Whenever anything is healed, this minion gains +1/+1. | growth from every heal | Brightheart: a heal makes it stronger |
| runeterra | Stargazer | compare | When you heal a damaged ally, give it Elusive this round. | a reward for healing | a trigger on a heal |
| runeterra | Take Heart | compare | Grant a damaged ally +3/+3. | a boost for the wounded | the wounded are made stronger |
| sts1 | Bloody Idol | compare | Whenever you gain Gold, heal 5 HP. | heal when gold is gained | Pilgrim: the hero's gold heals the monsters |
| duelyst | Shadow Sister Kelaino | compare | Whenever an enemy takes damage, restore 1 Health to your General. | heals from the foe's damage | a heal fed by the foe's damage (Drinker takes it from its own hit) |
| duelyst | Lucent Beam | compare | Deal 2 damage to an enemy. If anything was healed this turn, deal 4 damage instead. | damage grows if a heal happened | Salt: a heal turns into damage |
| runeterra | Broadbacked Protector | compare | Round Start: Heal your Nexus 3. Deal damage to me equal to the amount healed. | heal paid for in its own health | a heal that costs the healer |
| gwent | Bear Witcher Adept | compare | Deploy: Damage self by 4. At the end of your turn, Heal self by 1. While not damaged, gain 1 Armor instead. | self-heal each turn | healing as a rule of the unit |
| runeterra | Scarmaiden Reaver | keyword_lift | Keywords: Overwhelm, Regeneration. | regeneration | top keyword of the heal concept |
| runeterra | She Who Wanders | keyword_lift | Keywords: Regeneration. Play: Obliterate ALL units with 4 or less Power in play and in hands. | regeneration | regeneration on a strong unit |
| marvel_snap | Vibranium | compare | Ongoing: Can't be destroyed. | cannot be destroyed | the limit of cheating death |

Ten units (kept apart; the owner picks 3). Each says the link or card it comes from.
- Sister: touching monsters heal 1 each time time passes. Heal: Haern Caduch, Frog, Temple of Time.
- Unyielding: survives its first deadly hit with 1 heart. Cheat death: Convincing Clash, Legion of the Severed.
- Drinker: the damage it deals heals it by the same amount. Lifesteal (kernel concept of the Menders): Immortal Trade, Morsel Excavator, Hairy Chestnuts.
- Brightheart: +1 strength each time any monster is healed. Lightchaser, Stargazer.
- Salt: while it stands, each time a monster is healed the hero takes 1 damage. Link heal + ping; Lucent Beam.
- Tidewatcher: heals fully when the hero steps onto a tile that is not a monster. Suntide Maiden, Moebius.
- Warder: when a touching monster would take a deadly hit, the hit is cancelled and this monster dies instead. Divine Guardian.
- Pilgrim: each time the hero gains gold, each wounded monster heals 1. Bloody Idol; links ping + resource_gain and permanent_growth + resource_gain.
- Midwife: when it dies, each touching monster is healed to full. Fountain of Youth, Wish.
- Anchorite: takes 1 less damage while the hero has fewer hearts than it. Link cheat_death + permanent_growth (survives damage), Amalgamation Of Vile Rites.
