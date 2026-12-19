---
name: poe2-mechanics
description: Path of Exile 2 game-mechanics reference (patch 1.0.0c, Conquerors of Wraeclast). Use for any question about how PoE2 damage, crit, conversion, ailments (ignite/bleed/poison/shock/chill/freeze/electrocute/stun), defences (armour, evasion, deflection, block, ES, resistances), gems/supports/spirit, weapon sets, classes/ascendancies, keystones, items or crafting work, or when reasoning about or evaluating a PoE2 build. Not for PoE1.
---

# PoE2 Mechanics

**Date-checked patch: 1.0.0c (Hotfix 5), checked 2026-12-19.**
- 1.0.0 "Full Release" + league **Conquerors of Wraeclast**: notes posted 2026-12-07/08, launch 2026-12-11. Official notes: https://pathofexile2.com/community/post/683 (forum pointer, newest-first list: https://www.pathofexile.com/forum/view-forum/2212)
- 1.0.0b (~2026-12-15) and 1.0.0c (2026-12-17) + hotfixes: bug fixes and item/skill tweaks only, no core-formula changes found. https://patchbot.io/games/path-of-exile-2/articles/2746-100c-patch-notes
- PoE2 changes fast. If today is well past 2026-12, re-check the patch first.

**Rules for using this skill**
- For numbers on a real build, run `poe2 calc` (see `poe2-pob`) instead of working formulas by hand.
- Official 1.0.0 notes were keyword-searched through Chrome on 2026-12-19 for the topics below, not read in full. They confirm poison 4 s, bleed 8 s on monsters, and broken/sundered armour at 25% each, and show no change to the armour formula.
- Assume nothing carries over from PoE1. Many PoE1 rules don't apply: crits don't auto-apply ailments, ES recharge differs, there are no links (supports go into skill-gem sockets), and Spirit replaces mana reservation.
- Facts tagged *(unverified for 1.0.0c)* or *(source predates 1.0.0; verify)* are best-effort. Say so when they matter to the answer.
- poe2db pages are undated datamined game text. Where they conflict with the 1.0.0 notes, the notes win. Example: the poe2db Charms page still says 3 slots, but 1.0 has 6.

## Damage: core formulas → `references/damage.md`

```
Hit = (Base + Added×eff) → convert / gain-as-extra (final type decides which mods apply)
      × (1 + Σinc) × Π(1 + more) × [crit: (1 + CDB), default CDB +100%]
      × (1 − (res − pen)) [pen floors res at 0%] × (1 + Σ damage-taken inc) ; phys vs enemy armour
```
- Increased mods add together and more mods multiply. 20%+20% inc = ×1.40. 20%×20% more = ×1.44.
- Gain-as-extra: a % of base damage, added before multipliers. It scales only with mods for the new type.
- Damage over time can't be converted and doesn't benefit from Gain.
- Crit: attacks use the weapon's local crit, spells use the gem's base. 1.0 removed almost all crit chance from the tree.
- Penetration has a floor of 0% and doesn't affect ailments. Exposure is −30% for 4 s, doesn't stack, and rarer enemies are less affected.
- Shock is +20% damage taken, Intimidate +10%. Damage-taken increases are additive with each other.
- Fully Broken Armour is +25% phys taken for 15 s, Sundered adds another +25%. Players break 3× armour on Normal monsters and 2× on Magic.
- 2H martial weapons do ≈1.3× the damage of 1H. Dual-wield uses the average attack speed of both weapons.

## Ailments → `references/ailments.md`

Ailment Threshold for players is ½ Life. Chance and buildup come from hit damage ÷ the target's threshold. Damaging-ailment magnitude is a % of the pre-mitigation hit and ignores "damage dealt" mods. Scale it with magnitude, bigger hits, faster ticking, or duration.

| Ailment | Core numbers |
|---|---|
| Ignite | 20% of fire hit/s, 5 s. Flammability gives 1% chance per 5% of threshold and stacks to 100% |
| Bleed | 30% of phys hit/s. Lasts 8 s on monsters, 5 s on players. Doubled while the target moves or when Aggravated. Needs a bleed-chance source |
| Poison | 20% of phys+chaos hit/s, 4 s. Has a stack limit. Necrotic Poison is outside that limit |
| Shock | +20% damage taken. Lasts 8 s on monsters, 4 s on players |
| Chill | Slow from 30% to 50% by default. Below 30% it is ignored |
| Freeze | Builds from cold (and chaos since 1.0) damage. Can be consumed 1×/1×/2×/3× on Normal/Magic/Rare/Unique |
| Electrocute | Off by default; you need a source. Target can't act. 5 s |
| Stun | Light-stun chance = hit ÷ max Life. The heavy-stun bar fills from buildup. Phys and melee each give 50% more buildup. Primed at 40/50/60/70% buildup |

1.0 removed Bleed, Poison, Armour Break, Blind, Daze and Impale sources from the passive tree. Use skills, supports, gear or ascendancy instead.

## Defences → `references/defences.md`

| Layer | Formula / rule |
|---|---|
| Armour | `DR = A/(A + 10·Hit)` in PoB 0.26.0 (2026-12-14, built for 1.0); Maxroll's 1.0 guide says 12. Cap 90%, physical only by default |
| Evasion | Prevents the hit entirely. Uses entropy. Monsters hit you: `1 − 0.95·Eva/(Eva + 4·Acc)`. You hit monsters: `1.25·Acc/(Acc + 0.3·Eva)`. Both floor at 5% (PoB 0.26.0 (2026-12-14, built for 1.0)) |
| Deflection | On a deflect, the hit and its ailments deal 40% less damage. Chance = `150·(1 − Acc/(Acc + 0.12·Deflection))`, cap 95% (PoB 0.26.0 (2026-12-14, built for 1.0)) |
| Block | Negates hit damage but you still take the stun. Default max 50% |
| Resists | Max 75% (90% hard cap). Elemental penalty: 0% in Act 1, then −10% per act, −60% in endgame. None for chaos (PoB 0.26.0 (2026-12-14, built for 1.0)) |
| Energy Shield | Recharge starts after 4 s without losing ES, then 12.5%/s. Chaos damage removes 2× ES. Bleed and poison bypass ES |
| Thresholds | Ailment = ½ Life. Stun = max Life |
| Mana | Regen 4%/s base. Leech works over 1 s and is capped at 40k damage per hit |

To estimate EHP, put the pool (Life+ES, plus Mana under MoM) over the mitigation multipliers at a realistic hit size. Treat evade and block as probability layers on top of that.

## Gems, Spirit, weapon sets → `references/gems-and-spirit.md`

- Uncut gems drop; you engrave them into any skill. Skill gems go to level 20, support gems have tiers 1–5.
- Lineage supports drop in the endgame and can't be cut from uncut gems.
- Each skill starts with **2 support sockets**. Jeweller's Orbs raise that to **5**.
- How many supports of each colour you can use is capped by Str/Dex/Int.
- You get 9 skill/spirit slots. Weapon-granted skills don't count.
- **Spirit** is reserved by persistent skills: auras, heralds, minions, companions, invocations. Supports on those skills raise the reservation.
- Spirit comes from quest rewards, sceptres, and some armour/jewellery.
- **Meta gems** (Cast on X, Invocations) build Energy and trigger the skills socketed in them.
- **Weapon sets**: 2 sets (Master at Arms gets 3). 24 weapon-set passive points are allocated per set, and each set can have its own Spirit.
- Reshape: The Hooded One or Doryani turns a gem back into an uncut gem for gold.

## Classes → `references/classes-ascendancies.md`

There are 10 classes. Duelist and Shadow are new in 1.0; Marauder and Templar are not released. 26 ascendancies plus Abyssal Lich:

- Warrior: Warbringer, Titan, Smith of Kitava
- Huntress: Amazon, Ritualist, Spirit Walker
- Ranger: Deadeye, Pathfinder
- Sorceress: Stormweaver, Chronomancer, Disciple of Varashta
- Witch: Infernalist, Blood Mage, Lich (Abyssal Lich variant)
- Mercenary: Witchhunter, Gemling Legionnaire, Tactician
- Monk: Invoker, Acolyte of Chayula, Martial Artist
- Druid: Oracle, Shaman
- Duelist: Master at Arms, Knight
- Shadow: Assassin, Infiltrator

The reference file has a one-line identity for each and all 38 keystones. The keystones that most often decide a build: CI, MoM, Eldritch Battery, Zealot's Oath, Blood Magic, Resolute Technique, Avatar of Fire, Iron Reflexes, Glancing Blows, Vaal Pact, Pain Attunement, Giant's Blood, Crimson Assault, Blackflame Covenant, Trusted Kinship, Embrace the Night.

## Items → `references/items.md`

- Magic items have 1 prefix + 1 suffix. Rares have 3 + 3.
- Item level gates mod tiers. Implicits are always present.
- A rare can carry 1 crafted mod and 1 Desecrated mod. Quality caps at 50% (new in 1.0).
- Currency: Transmute, Aug, Regal, Exalt, Chaos, Annul, Essence, Omens, Vaal, Fracture.
- Runes and other augments go into item sockets, and their effect depends on the item class.
- Charm slots go up to 6. Uniques enable builds.

## Reference files
- `references/damage.md`: damage pipeline, crit, speed, enemy mitigation, damage resources
- `references/ailments.md`: every ailment, stun, and debuff with numbers
- `references/defences.md`: hit order, armour table, evasion/deflection, block, resists, ES, recovery, EHP
- `references/gems-and-spirit.md`: skill/support/lineage gems, sockets, Spirit, meta gems, weapon sets
- `references/classes-ascendancies.md`: classes, ascendancy identities, passive tree, keystones
- `references/items.md`: rarities, mods, currency, socketables, charms/flasks

Core sources:
- Official 1.0.0 notes: https://pathofexile2.com/community/post/683. This page is JS-rendered; https://www.poe-vault.com/poe2/news/path-of-exile-2-1-0-patch-notes-the-biggest-changes is a readable summary.
- In-game glossary: https://poe2db.tw/us/Keywords
- Maxroll 1.0 guides (updated 2026-12-11 to 12-17): https://maxroll.gg/poe2/getting-started/damage-scaling, https://maxroll.gg/poe2/getting-started/defence-guide, https://maxroll.gg/poe2/resources/skills-in-path-of-exile-2
