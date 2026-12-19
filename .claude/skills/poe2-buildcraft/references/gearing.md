# Gearing priorities (PoE2 1.0.0c Hotfix 5, checked 2026-12-19)

Tags: `(predates 1.0; verify)` = source written for 0.x. `[unverified]` = single weak source. Look up exact mod tiers with the `poe2db-lookup` script (`poe2db_mods.py <Class> "<regex>"`).

## Universal rules

| Rule | Source |
|---|---|
| Every slot gets a job (weapon = base output, body = primary defence, jewellery = missing stats, boots = movement) | expcarry (predates 1.0; verify) https://expcarry.com/path-of-exile-2-create-your-own-build-guide |
| Check the base before the mods: weapon/armour base, item level, open affixes. Don't spend currency rescuing a weak base | expcarry (predates 1.0; verify) |
| Default to rares; a unique must enable a mechanic worth the slot | expcarry (predates 1.0; verify) |
| Keep a "works now" list and a "target" list per slot | expcarry (predates 1.0; verify) |
| After each swap re-check resists, attributes, spirit, weapon requirements | expcarry; Maxroll defence guide |
| Movement speed boots: 20-30% in campaign, as high as possible endgame | Maxroll ED Lich (predates 1.0; verify); Maxroll Minion Lich (1.0, 2026-12-18) |
| Item rarity on gear: ~100% early mapping, 150% later (community breakpoints, may be inaccurate) | Maxroll ED Lich (predates 1.0; verify) |
| 1.0: Divine Orb updates many reworked uniques to new values - re-roll old uniques before judging them | poe-vault 1.0 summary https://www.poe-vault.com/poe2/news/path-of-exile-2-1-0-patch-notes-the-biggest-changes |

## Per archetype

| Slot | Attack (bow/melee) | Spell | Minion | DoT / ailment |
|---|---|---|---|---|
| Weapon | **Upgrade first.** Flat phys/ele, % phys, attack speed, +projectile/melee levels, extra arrows (bows); socket rune (Storm Rune for LA) | +all spell / +element spell levels (wand/staff prefix up to +3 all, +4 element at ilvl 75 per poe2db Wands), "% more Spell Damage" prefix, cast speed | Sceptre/talisman with +minion levels; Rattling Sceptre gives free Skeletal Warriors | +levels of the DoT skill element; DoT/ailment magnitude; for attack ailments the weapon hit still matters |
| Off-hand | Quiver (bow); shield for block (melee) | Focus: +levels, ES | Shield (Prism Guardian for spirit) | Focus/shield |
| Helmet | Life/ES, resists; Subterfuge Mask/hybrid for LA Deadeye | ES, resists, +levels (amulet/helm) | +minion levels, ES | ES/life, resists |
| Body | Primary defence base (evasion/armour/hybrid) | ES base | ES base (Sacramental/Vile Robe), Spirit if available | Primary defence base |
| Gloves | Flat damage, attack speed (rares early, uniques like Hand of Wisdom and Action later) | ES, resists | ES | ES/life |
| Boots | Movement speed + resists + life/ES | same | same | same |
| Amulet | +projectile/melee levels, spirit, attributes | +spell levels, spirit | +minion levels, spirit | +levels, spirit |
| Rings/belt | Resists, attributes, life, flat attack damage | Resists, attributes, mana | Resists, minion mods | Resists, chaos res |
| Jewels | Damage + life/ES; quiver-effect emeralds; mana-on-kill sapphire | % ES, mana on kill | Minion damage | Ailment/DoT mods |

Sources: Maxroll LA Deadeye (1.0, 2026-12-18) https://maxroll.gg/poe2/build-guides/lightning-arrow-deadeye ; Maxroll Minion Army Lich (1.0, 2026-12-18) https://maxroll.gg/poe2/build-guides/minion-army-lich-build-guide ; Maxroll ED Lich (0.5.5, predates 1.0; verify) https://maxroll.gg/poe2/build-guides/essence-drain-lich-build-guide ; caster stat order (+spell levels > spell dmg > element dmg > cast speed > life/res/ES) `[unverified; predates 1.0; verify]` from search summary of nexttier.pro (0.5) https://nexttier.pro/guide/poe2-league-start-gearing-guide . Wand-mod tiers verified on poe2db 2026-12-19.

## Spirit

Spirit gates heralds, persistent buffs and permanent minions. Sources: body armour / amulet Spirit mods, uniques (Bones of Ullr, corrupted Prism Guardian +60), Weapon Mastery: Consideration (10% inc Spirit, Master at Arms). Plan the full spirit budget before buying gear. Shroud, Herald of Ice and Herald of Ash were the most-used spirit skills at 1.0 launch (ninthskygames, 2026-12-12, pre-1.0.0c; Shroud kill behaviour changed in hotfixes and 1.0.0c).

## Budget tiers (Maxroll convention)

| Tier | Typical content |
|---|---|
| Early / league start | Rares with life + resists + base damage, lesser runes, twink uniques for leveling, campaign drops + gambling vendor |
| Mid | Build-defining cheap uniques, good rare weapon, ES/evasion/armour bases at ilvl 65+ |
| Late | +levels / high-tier rares, key uniques (e.g. Pale Sovereign's Demand, Prism Guardian) |
| Min-max / aspirational / "mirror-tier" | Headhunter, Mageblood, corrupted/legacy uniques, 4-mod jewels, mirrored rares. Only after the build is complete |

## How players use trade

| Practice | Source |
|---|---|
| Shift-click (Ctrl-click on item in-game -> trade) / poe.ninja "trade search" pre-fills a search from an existing item to find upgrades of the same shape | poe.ninja character trade search post https://poe.ninja/posts/poe2-character-trade-search (403 to WebFetch; from search summary) |
| **Weighted sum** filter for "any combination of resists totaling N" (weight each res mod 1, set minimum) | r/PathOfExile2 trading guide, Jan 2025 (predates 1.0; verify) https://redlib.hackliberty.org/r/PathOfExile2/comments/1htdij3/full_new_player_trading_guide_for_all_resistances |
| **Pseudo** stats (total life, total ele res) catch items explicit searches miss and save filter slots | mobalytics price-check guide https://mobalytics.gg/poe-2/guides/poe2-price-check (date unknown; verify) |
| Buy-vs-craft: compare crafting cost with buying finished; crafting rescues nothing on a bad base | expcarry (predates 1.0; verify) |
| SSF: no trade; plan uniques as optional, rely on crafting (1.0 Conquerors treasury reforging material fractures mods) | poe-vault 1.0 summary |

Tooling: Path of Building PoE2 (https://github.com/PathOfBuildingCommunity/PathOfBuilding-PoE2) imports characters; poe.ninja character pages have a PoB button. Check PoB's tree version matches 1.0 before trusting its numbers.
