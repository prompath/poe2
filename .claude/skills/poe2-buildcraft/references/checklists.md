# Scaling and defence checklists (date-checked patch: PoE2 1.0.0c Hotfix 5, checked 2026-12-19)

Practice-level checklists. Formulas (armour DR, evasion, ailment magnitude, stun buildup) belong to the `poe2-mechanics` skill. `[unverified]` = single non-authoritative source or could not be fetched.

## Damage scaling checklist

Tick each row; a build missing 2+ rows usually has a damage problem.

| # | Check | Attack | Spell | Minion | DoT / ailment |
|---|---|---|---|---|---|
| 1 | **Base damage source** is upgraded | Weapon phys/ele flat + attack speed (Maxroll: "Your Bow is everything") | Gem level: +levels on weapon/focus/amulet (poe2db Wands mod table, 1.0.0c) | +minion skill levels on sceptre/helm/amulet (Maxroll Minion Lich) | Gem level (spell DoT) or the hit that seeds the ailment (attack ailment) |
| 2 | **Increased** damage only from tags the skill actually has | attack/melee/projectile/element | spell/element | minion damage | DoT, ailment magnitude, element |
| 3 | At least one **"more" multiplier** from supports or ascendancy | e.g. ascendancy / support "more" | wand/staff prefixes now roll "% more Spell Damage" (poe2db Wands mod table) | support gems, ascendancy | support gems |
| 4 | **Extra damage / conversion** ("Gain % as extra X", added X) | runes, desecrated mods | runes ("Gain 14% as Extra Fire" on wand/staff Desert Rune, poe2db /us/Rune) | - | "damage as extra chaos" at endgame (Maxroll ED Lich, 0.5.5 - predates 1.0; verify) |
| 5 | **Speed** (attack/cast) without breaking mana | yes, re-check mana | yes, re-check mana | minion attack/cast speed | duration/stack count may matter more |
| 6 | **Crit** only if committed (1.0 removed most tree crit chance - arpgmeta) | weapon base crit + mods | crit spell mods | - | usually skip |
| 7 | **Enemy debuffs**: exposure (1.0: -30% default), armour break, curses, wither, marks | armour break for phys | exposure, curses | curses | wither, curse; ailment builds scale duration/magnitude |
| 8 | **Single target ≠ clear**: dedicated boss skill or ramp (Lightning Rod in Maxroll LA Deadeye, 2026-12-18; Chaos Bolt + Sigil of Power + Despair in ED Lich - predates 1.0; verify) | | | | |
| 9 | **Uptime**: charges, on-kill buffs, corpses, combo/glory, cooldowns hold during a boss | | | | |
| 10 | **Sustain**: mana on kill/leech/regen to run the rotation (Maxroll LA Deadeye needs a Mana-on-Kill sapphire) | | | | |

Exposure and 1.0 ailment changes (poison 4s base, ignite 5s, bleed 30% magnitude, impale 20-stack limit) per https://www.poe-vault.com/poe2/news/path-of-exile-2-1-0-patch-notes-the-biggest-changes.

## Defence checklist

| Layer | Practice target | Source |
|---|---|---|
| Elemental resists | **75%** fire/cold/lightning on the character sheet in maps; overcap to absorb curses/exposure | Maxroll defence guide (updated 2026-12-11) https://maxroll.gg/poe2/getting-started/defence-guide ; every Maxroll 1.0 build guide caps at 75% |
| Max resists | Hard cap 90% via max-res mods | Maxroll defence guide; https://www.poe2wiki.net/wiki/Maximum_Resistances |
| Campaign resists | Stay above ~30% while leveling; each act lowers resists, keep gearing up | Maxroll defence guide (updated 2026-12-11 but still says "Act 3 Cruel" - partly predates 1.0 campaign; verify) |
| Gear resist total needed | Endgame penalty is quoted as -60% (so ~135% gear+tree for 75%) by conquestcapped (date unknown; verify)/expcarry (0.5.5b, predates 1.0; verify); Maxroll quotes a lower campaign figure. Read the in-game sheet, not the math. Exact penalty -> `poe2-mechanics` | https://conquestcapped.com/guides/path-of-exile-2/resistances/ , expcarry |
| Chaos resist | Optional while leveling; **~60% to 75%** endgame (Maxroll: 75%; Minion Lich guide: ~60%+) | Maxroll defence guide; https://maxroll.gg/poe2/build-guides/minion-army-lich-build-guide |
| Life / ES pool | Rough mapping baseline **3,500+ life or 5,000+ ES**; pinnacle bosses **~6,000 life / 5,000+ ES** `[unverified: lootlore, date unknown]`. Tiered boss minimums 3k/4k/5k/6k life or 6k/8k/10k/12k ES `[unverified: switchbladegaming, site refused connection]`. Counter-view: fixed numbers mislead; judge with mitigation + recovery (expcarry, date unknown) | https://lootlore-d2ce2.web.app/en/path-of-exile-2/mechanics/defensive-layers-guide , https://www.switchbladegaming.com/path-of-exile-2/endgame-boss-guide/ , https://expcarry.com/poe-2-pinnacle-boss-difficulty-ranking |
| Primary mitigation | Pick one: armour (str), evasion (dex), ES (int), block, or hybrid matched to bases/ascendancy. Evasion builds add a hit-through layer (Wind Ward, Ghost Dance in LA Deadeye) | expcarry (predates 1.0); Maxroll LA Deadeye (2026-12-18) |
| Physical hits | Non-armour builds still want some phys mitigation (block, "less damage taken" nodes, e.g. Lich: Eternal Life + Soulless Form + Heavy Buffer = 15% less) | Maxroll Minion Lich |
| Recovery | Upgraded life/mana flasks + one of: regen, leech, recoup, life on hit/kill; ES builds: faster recharge start / rate. Check it works **while bossing**, not only on kills | Maxroll defence guide; expcarry |
| Flasks/charms | 1.0: charm slots 6 (was 3), flask recovery buffed | poe-vault 1.0 summary |
| Freeze | Thawing Charm, cold res, elemental ailment threshold | Maxroll defence guide |
| Shock / ignite | Light/fire res; ailment threshold; reduced ignite duration | Maxroll defence guide |
| Bleed | Staunching Charm; reduce the hit with armour/evasion | Maxroll defence guide |
| Poison | Chaos res or Antidote Charm | Maxroll defence guide |
| Stun | Increased stun threshold + flat stun threshold on gear (e.g. Legionstride); 1.0 keystones Unwavering Stance / Indomitable Will change stun rules | Maxroll defence guide; poe2db /us/Keystone |
| Movement | Boots 20-30%+ movement speed; dodge roll avoids strikes/projectiles (not AoE) in its first 80% | Maxroll ED Lich (predates 1.0; verify); Maxroll defence guide (2026-12-11) |
| Boss-specific | Recovery can be shut off (Arbiter of Ash Blackflame stops life/ES recovery) - pool matters there | https://conquestcapped.com/guides/path-of-exile-2/arbiter-of-ash/ (date unknown; verify) |

### Quick "am I ready for X" table `[unverified rule of thumb, synthesised]`

| Content | Minimum |
|---|---|
| Early maps | 75% ele res, ~3k life or ~5k ES, 25%+ MS boots, mana sustain solved |
| Juiced maps / mid bosses | + chaos res 40-60%, primary layer invested, ailment answers for freeze/bleed/poison |
| Pinnacle bosses | + chaos res ~75%, large pool, recovery that works without kills, single-target skill/rotation tested |
