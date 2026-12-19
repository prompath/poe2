# Damage (PoE2 1.0.0c)

Sources (abbrev used below):
- [KW] in-game keyword glossary via poe2db: https://poe2db.tw/us/Keywords
- [MXD] Maxroll Damage Scaling, updated 2026-12-11 for 1.0: https://maxroll.gg/poe2/getting-started/damage-scaling
- [PN] official 1.0.0 notes: https://pathofexile2.com/community/post/683 (summary: https://www.poe-vault.com/poe2/news/path-of-exile-2-1-0-patch-notes-the-biggest-changes)

## Hit damage pipeline

```
1. Base:     attack = weapon base (+ local flat) × skill "attack damage" %;  spell = skill gem base by level
2. Added:    + flat "Adds X to Y" (global; attack-only mods don't touch spells)            [MXD]
             spells/skills scale added damage by "effectiveness of added damage"           (unverified for 1.0.0c)
3. Convert:  conversion moves damage between types; mods apply to FINAL type only          [KW][MXD]
4. Gain:     "Gain X% of Damage as Extra <T>" = % of base, added before multipliers,
             additive with other Gain, scales only with mods to <T>                         [KW][MXD]
5. Scale:    × (1 + Σ increased − Σ reduced) × Π(1 + more_i) × Π(1 − less_i)              [MXD]
6. Crit:     on crit × (1 + CDB);  default CDB = +100% (2× damage)                          [KW]
7. Enemy:    × (1 − (res − pen))  for ele/chaos;  physical vs enemy Armour                 [MXD]
             × (1 + Σ increased damage taken)  (shock, intimidate… are additive together)  [MXD]
```

Exact ordering of conversion vs. gain within step 3–4 is (unverified for 1.0.0c). Rule that matters for build math: every scaling mod is checked against the damage's final type(s); converted/gained damage does not keep the original type's mods [KW].

- Damage over time **cannot** be converted and **cannot** benefit from Gain [KW].
- Any damage that isn't damage over time is Hit damage [KW].
- Two-handed martial weapons ≈ 1.3× one-handed damage in 1.0 (was 1.4×) [PN].
- Dual-wield attacks that hit with both weapons use the average attack speed of both [PN].

## Increased vs more

| Type | Stacking | Example |
|---|---|---|
| increased / reduced | additive in one pool | 20% + 20% inc = ×1.40 |
| more / less | multiplicative each | 20% more × 20% more = ×1.44 |

Source: [MXD]. Marginal value of another "increased" falls as the pool grows; "more" multipliers (support gems, ascendancy, keystones) are the big levers.

## Critical hits

| Item | Rule | Source |
|---|---|---|
| Base crit chance (attacks) | weapon's local crit chance | [MXD] |
| Base crit chance (spells) | per-skill gem value (e.g. Spark 9%) | [MXD] |
| Effective chance | base × (1 + Σ increased crit chance); cap 100% (PoB 0.26.0 (2026-12-14, built for 1.0)) | [MXD] |
| "+X% to Critical Hit Chance" | adds to base (e.g. Critical Weakness: +1% to *Total* crit per stack, max 10, 8 s in 1.0) | [PN] |
| Crit Damage Bonus | default +100%; "+X% to CDB" adds; "increased CDB" multiplies the bonus | [KW][MXD] |
| Lucky crit | rolled twice, better result kept | [KW] |

1.0 changes: almost all increased crit chance **removed from the passive tree**; replaced with conditional crit damage/CDB; crit chance mods now roll on gloves, CDB no longer on gloves; crit no longer rolls on jewels; martial weapon crit suffix is now *local increased* (T1 57–66%) [PN]. Fixed a bug where CDB scaled "unscalable" damage [PN].

Crits do **not** automatically apply elemental ailments (unlike PoE1) — ailment chance is threshold-based, see ailments.md (https://mobalytics.gg/poe-2/builds/tri-ailment-blood-mage — source predates 1.0.0; verify).

## Speed

- Attack speed → attack rate; cast speed → spell rate; "skill speed" affects both [MXD].
- 1.0: skills that used "Total Attack Time" now use "Added Attack Time" and benefit fully from attack speed; some skills got a minimum attack time; mace skill attack-speed penalties replaced by Added Attack Time [PN].
- Attacks need accuracy to hit; spells ignore accuracy; attack hit chance falls with distance [MXD].
- Resolute Technique: accuracy doubled, never crit (keystone) — https://poe2db.tw/us/Keystone

## Enemy mitigation

| Layer | Rule | Source |
|---|---|---|
| Resistances | Fire/Cold/Lightning/Chaos; reduce damage of that type | [MXD] |
| Penetration | lowers resistance for your hit only, floor 0% by default (Leopold's Applause → −50%) | [KW][MXD] |
| Penetration vs ailments | does **not** affect ailment damage | [KW] |
| Exposure | −30% total elemental res, 4 s default; does not stack; scaled by "Exposure effect"; higher-rarity enemies less affected | [KW][MXD] |
| Elemental Weakness (curse) | −30% ele res, 20 s | [KW] |
| Despair (curse) | −30% chaos res | [KW] |
| Armour (enemy) | reduces your physical hits; can't go below 0 except with Warbringer's Imploding Impacts | [MXD] |
| Armour Break | lowers target armour; players break 3× armour vs Normal, 2× vs Magic monsters | [KW] |
| Fully Broken Armour | target takes 25% increased physical damage (1.0, was 20%); duration 15 s | [PN] |
| Sundered Armour | additional 25% increased physical damage taken | [KW] |
| Shock | +20% increased damage taken | [KW] |
| Intimidate | +10% increased damage taken, enemy deals 10% reduced damage | [KW] |
| Withered | 5% increased **damage over time** taken per stack, max 10 (1.0) | [KW][PN] |
| Vulnerability (curse) | removes 191 Armour if not otherwise specified | [KW] |
| Parried | target takes 50% more Attack damage, can't evade attacks, 2 s | [KW] |

Bosses/rares have higher armour and resistances [MXD].

## Resources that multiply damage

| Mechanic | Rule | Source |
|---|---|---|
| Rage | 1% more attack damage per Rage; 30 max; lose 1 per 0.2 s | [KW] |
| Charges | 3 types (Endurance/Frenzy/Power), default max 3 each; passive-tree max-charge sources mostly removed in 1.0 | [KW][PN] |
| Combo | gained on Strike; all lost after 6 s without gain | [KW] |
| Archon buffs | 10 s, 20 s recovery; e.g. Ice Archon 25% more cold spell damage | [KW] |
| Infusions | 20 s or until consumed; up to 3 each | [KW] |
| Impale | stores 30% of pre-mitigation phys hit; max 20 per target (1.0, was 60) | [KW][PN] |
| Glory | skills lose 2/s if none gained for 15 s; banners cost 100 Glory in 1.0 | [KW][PN] |
