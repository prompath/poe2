# Ailments & status (PoE2 1.0.0c)

Sources: [KW] https://poe2db.tw/us/Keywords · [PN] official 1.0.0 notes https://pathofexile2.com/community/post/683 (summary https://www.poe-vault.com/poe2/news/path-of-exile-2-1-0-patch-notes-the-biggest-changes) · per-ailment poe2db pages linked inline.

## Core model

- **Ailment Threshold**: player default = ½ maximum Life [KW]. Monsters: roughly their life, adjusted for rarity/bosses (https://poe2db.tw/us/Ailment — undated page, self-marked unverified; verify).
- Application chance / buildup scales with **hit damage ÷ target's Ailment Threshold**. Bigger hits → more likely. Crits do not auto-apply ailments.
- **Damaging ailment magnitude = % of the pre-mitigation hit damage**; "modifiers to the damage you deal" do **not** change the magnitude (poe2db Ignite/Bleed/Poison). Scale with: ailment-magnitude mods, bigger hits, "damaging ailments deal damage X% faster", duration (https://poe2db.tw/us/Ailment).
- Penetration does not affect ailment damage [KW]. Damage over time can't be converted or Gained [KW].
- Elemental Ailments = Ignite, Chill, Freeze, Shock, Electrocute [KW].
- 1.0: Bleeding, Poison, Armour Break, Blind, Daze, Impale, Incision sources **removed from the passive tree** ("harder to inflict but stronger"); Bleed I–IV, Poison I–III supports no longer obtainable [PN].

## Damaging ailments

| Ailment | Magnitude (DPS) | Duration | Chance | Stacking | Source |
|---|---|---|---|---|---|
| Ignite (fire) | 20% of the inflicting hit's fire damage /s | 5 s | Flammability: 1% per 5% of Ailment Threshold dealt as fire; Flammability stacks (each instance 8 s) up to 100% | only highest active (unverified for 1.0.0c) | https://poe2db.tw/us/Ignite |
| Bleeding (phys) | 30% of pre-mitigation phys hit /s (1.0, was 15%) | 5 s players / 8 s non-players | needs explicit bleed chance; phys doesn't bleed inherently | each instance aggravated independently; only highest active (unverified) | https://poe2db.tw/us/Bleeding [PN] |
| — moving / Aggravated | +100% extra damage (aggravated = always counts as moving) | | | | https://poe2db.tw/us/Bleeding |
| Poison (chaos) | 20% of pre-mitigation phys + chaos hit /s | 4 s (1.0, was 2) | needs explicit chance | default limit of active poisons per target; "+1 of your Poisons at the same time" mods raise it (base limit 1, PoB 0.26.0) | https://poe2db.tw/us/Poison |
| Necrotic Poison | — | — | gas clouds | doesn't count toward poison limit; can't spread | https://poe2db.tw/us/Poison [PN] |

Bleed and Poison bypass Energy Shield (hit Life directly) — https://poe2db.tw/us/Energy_Shield. Chaos Inoculation grants immunity to Bleeding — https://poe2db.tw/us/Keystone. Crimson Assault keystone: bleeds aggravated, base duration 1 s, 50% more magnitude.

Related: Festering Wounds: poison 2% more effect per wound, up to 20, 8 s (8 s since 1.0.0b) [KW]; Ruptured Bleeding deals the bleed over 0.1 s [KW]; Corrupted Blood (1.0 rework) = debuff adding life loss when you take damage, capped at ½ max Life, removed by excess life recovery [PN].

## Non-damaging elemental ailments

| Ailment | Effect | Duration | How applied | Source |
|---|---|---|---|---|
| Shock | target takes 20% increased damage | 4 s players / 8 s non-players (since 0.3.0) | chance 1% per 4% of Ailment Threshold dealt as lightning (PoB 0.26.0 uses the same 25%; ignite uses 1 per 5) | [KW], https://poe2db.tw/us/Shock |
| Chill | Slow; magnitude from chilling damage vs Elemental Ailment Threshold; min 30% (smaller ignored), default max 50% | 2 s players / 8 s non-players | any cold hit, no chance roll | https://poe2db.tw/us/Chill |
| Freeze | cannot move or act | 4 s non-players / 2 s players | cold hits build Freeze buildup until full | [KW] |
| Electrocute | interrupts, prevents all actions | 5 s default (duration unverified vs players) | lightning **cannot** build it by default; needs a skill/support/rune (e.g. Electrocute support, "Lightning Damage Electrocutes") | [KW], https://poe2db.tw/us/Electrocute |

- 1.0: **Freeze and Pin can be Consumed multiple times**: Normal/Magic 1×, Rare 2×, Unique 3× before removal [PN].
- 1.0: Chaos damage now contributes to Freeze buildup [PN].
- Cold hits apply Chill and build Freeze but cannot build Heavy Stun (https://poe2db.tw/us/Chill).
- Drenched: 50% more Shock chance, 25% more Freeze buildup [KW].
- Archon buffs: Lightning Archon 100% more shock chance; Ice Archon 100% more freeze buildup [KW].

## Stun family

| State | Rule | Source |
|---|---|---|
| Light Stun | chance from hit damage; 100% base chance at a hit equal to 100% of target max Life | https://poe2db.tw/us/Stun |
| Heavy Stun | stun bar fills from buildup; target can't act for multiple seconds | [KW] |
| Stun Threshold | player base = maximum Life | [KW] |
| Multipliers | player phys and melee damage each 50% more light-stun chance & heavy-stun buildup; monster phys 100% more, melee 33% more | https://poe2db.tw/us/Stun |
| Primed for Stun | at ≥40% (Normal) / 50% (Magic) / 60% (Rare) / 70% (Unique) heavy-stun buildup | [KW] |
| Daze | 8 s; 50% more stun buildup taken | [KW] |
| Pinned | 3 s default, 2 s on players | [KW] |
| Sprint | hit while sprinting → Heavy Stunned | [KW] |
| Opening Blows (1.0) | hits vs enemies above 65% (Normal) / 80% (Magic) / 90% (Rare) / 95% (Unique) life | [PN] |
| Block | blocked hits still deal stun; can't block while stunned/frozen | https://poe2db.tw/us/Block |

## Other debuffs

| Debuff | Effect | Source |
|---|---|---|
| Blind | 20% less Accuracy and Evasion, 4 s | [KW] |
| Maim | 30% slower movement, 15% reduced evasion | [KW] |
| Hinder | 30% movement slow, 4 s | [KW] |
| Intimidate | 10% increased damage taken, 10% reduced damage dealt | [KW] |
| Withered | 5% increased DoT taken per stack, max 10 | [KW] |
| Exposure | −30% ele res, 4 s | [KW] |
| Incision | 10% chance to be bled per stack, max 10 | [KW] |
| Temporal Chains | 26% slow (if unspecified) | [KW] |
