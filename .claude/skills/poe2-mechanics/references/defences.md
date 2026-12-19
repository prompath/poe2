# Defences (PoE2 1.0.0c)

Sources: [KW] https://poe2db.tw/us/Keywords · [MXDEF] Maxroll Defence Guide, updated 2026-12-11 for 1.0: https://maxroll.gg/poe2/getting-started/defence-guide · [PN] official 1.0.0 notes https://pathofexile2.com/community/post/683

## Order a hit goes through (player side)

```
Evasion roll (strikes/projectiles; entropy)  → evaded = no hit
Block roll (strikes/projectiles)             → blocked = no damage, still stun
Deflection roll                              → deflected = 40% less damage (hit + its damaging ailments)
Armour (physical only by default)            → DR = A / (A + 10·D), cap 90%
Resistances                                  → ele/chaos, cap 75% default (max 90%)
Other DR / "less damage taken"
Energy Shield absorbs → then Life  (MoM: mana before life)
```

Exact ordering of block vs evasion vs deflection is (unverified for 1.0.0c); deflection also applies to boss red-flash hits that evasion can't (https://conquestcapped.com/guides/path-of-exile-2/defences/ — source predates 1.0.0; verify).

## Armour

`DR = Armour / (Armour + 10 × Damage)`, hard cap 90%. **Sources conflict:** PoB 0.26.0 (2026-12-14, built for 1.0) uses 10; [MXDEF] says 12. The official notes show no change. This file uses 10 to match our calculator.

| Armour needed vs hit D | DR |
|---|---|
| 5·D | 33% |
| 10·D | 50% |
| 20·D | 67% |
| 30·D | 75% |
| 90·D | 90% |

Applies only to physical by default; strongest vs small hits [KW]. Iron Reflexes: converts all evasion to armour (https://poe2db.tw/us/Keystone).

## Evasion / Deflection

| Mechanic | Rule | Source |
|---|---|---|
| Evasion | avoid hit entirely; chance from your Evasion vs attacker Accuracy; strikes and projectiles (attacks & spells), not DoT | [KW][MXDEF] |
| Hit chance formula | monster hits you: `1 − 0.95·Eva / (Eva + 4·Acc)`; you hit monster: `1.25·Acc / (Acc + 0.3·Eva)`; both clamped to 5–100% | PoB 0.26.0 (2026-12-14, built for 1.0), CalcDefence.lua |
| Entropy | evasion is deterministic-ish: chance-to-hit accumulates; ≥100 → hit lands | (source predates 1.0.0; verify) https://sportskeeda.com/mmo/exile-2-poe2-defense-resistance-guide-energy-shield-armor-evasion |
| Deflection | separate roll; deflected hit takes 40% less damage | [KW] |
| Deflection chance formula | `150·(1 − Acc/(Acc + 0.12·Deflection))`, cap 95% | PoB 0.26.0 (2026-12-14, built for 1.0), CalcDefence.lua |
| Sources | e.g. "Deflection Rating equal to 8% of Evasion Rating" passives | https://poe2db.tw/us/Deflection |
| Glancing Blows | evade Unlucky, deflect Lucky | https://poe2db.tw/us/Keystone |

## Block / Parry

| Rule | Source |
|---|---|
| Block fully prevents the hit's damage; stun still applies; can't block while stunned/frozen; some boss skills unblockable | https://poe2db.tw/us/Block |
| Default max block 50% | [MXDEF] |
| Fortified: +50% max block, +50% block, ×2 stun threshold | [KW] |
| Shields in 1.0: Tower Shields, Crest Shields, Targes; Targes grant Parry instead of Raise Shield | [PN] |
| Parried target: 50% more attack damage taken, can't evade attacks, 2 s | [KW] |
| Companions: max res 75%, max block 50% (1.0 fix) | [PN] |

## Resistances

| Rule | Source |
|---|---|
| Default max 75% ele & chaos; max-res mods up to 90% | [KW][MXDEF] |
| Negative res increases damage taken | [MXDEF] |
| Campaign penalty: −10% per act; endgame total −60% ele | PoB 0.26.0 (2026-12-14, built for 1.0): Act 1 0%, Act 2 −10% … Act 6 −50%, endgame −60% |
| Chaos res has no campaign penalty | PoB 0.26.0 (2026-12-14, built for 1.0) |

## Energy Shield

| Rule | Source |
|---|---|
| Takes damage before Life | https://poe2db.tw/us/Energy_Shield |
| Recharge starts after **4 s** without losing ES, then **12.5% of max ES /s** | [KW] |
| Chaos damage removes **2×** ES | https://poe2db.tw/us/Energy_Shield |
| Bleed and Poison bypass ES | https://poe2db.tw/us/Energy_Shield |
| Keystones: Zealot's Oath (regen→ES, no recharge), Eldritch Battery (ES→mana), Eternal Youth (life recharges instead of ES), Scarred Faith (recoup to ES, no recharge, capped at Armour) | https://poe2db.tw/us/Keystone |

## Life / Mana / Recovery

| Rule | Source |
|---|---|
| Mana regen base 4% of max mana /s | [MXDEF] |
| Leech: % of damage over 1 s; hit capped at 40,000 for leech calc; monsters have leech resistance | [KW] |
| Recoup: % of damage taken recovered over 8 s | [KW] |
| Mind Over Matter: all damage taken from mana before life; 50% less mana recovery | https://poe2db.tw/us/Keystone |
| Vaal Pact: 50% more leeched, 67% slower, no other life recovery | https://poe2db.tw/us/Keystone |
| Chaos Inoculation: max Life 1, immune chaos damage & bleed | https://poe2db.tw/us/Keystone |
| Flasks: 1.0 buffed flask-recovery and charge-gen passives; Oasis keystone: no charms, 30% more flask recovery | [PN], https://poe2db.tw/us/Keystone |
| Charms: auto-used on a trigger (e.g. Ruby charm on fire hit); max charm slots 6 in 1.0 (was 3); belts grant 1–2 slots | https://poe2db.tw/us/Charms [PN] |
| Attributes: Str gives inherent Life (Giant's Blood halves it), Int → mana, Dex → accuracy (values unverified for 1.0.0c) | https://poe2db.tw/us/Keystone |

## Thresholds

| Threshold | Base | Source |
|---|---|---|
| Ailment Threshold | ½ max Life | [KW] |
| Stun Threshold | max Life | [KW] |
| Indomitable Will | "% of max ES to stun/ailment threshold" mods use mana instead | https://poe2db.tw/us/Keystone |
| Unwavering Stance | can't be light stunned; sprint hits 35% heavy-stun buildup; sprint bonus halved | https://poe2db.tw/us/Keystone |
| Dodge roll | avoids damage (Bulwark: can't avoid, 30% less hit damage while rolling) | https://poe2db.tw/us/Keystone |

## EHP (how to reason)

Effective HP vs a hit of type T ≈ `(Life + ES [+ Mana under MoM]) / ((1 − DR_armour or res) × (1 − other DR) × (1 − p_deflect·0.4))`, with avoidance (evade/block) as a separate probabilistic layer, not EHP. Armour DR depends on hit size, so compute it at the hit you care about (e.g. a 5k boss slam). Chaos vs ES counts double. This is a reasoning aid, not a game formula.
