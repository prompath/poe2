---
name: poe2db-lookup
description: Use when you need exact Path of Exile 2 game data - a skill/support/spirit/lineage gem, unique item, base item, modifier tiers (ilvl, ranges, weights), keystone or notable passive, ascendancy node, currency/essence/rune, or patch history - by fetching poe2db.tw. Also use to verify numbers before quoting them in build advice.
---

# poe2db.tw lookup (PoE2)

> **Date-checked patch: 1.0.0c Hotfix 5 (2026-12-18), checked 2026-12-19.** poe2db.tw home showed "Version 1.0.0C", league **Conquerors of Wraeclast**; `Version_1.0.0D` / `Version_1.0.1` returned 404. Re-check the home page's top news entry before trusting this file; if newer, URL patterns likely still hold but re-test the script.

poe2db mirrors the current game files, so its values are current-patch by construction; the "Version history" block on each page tells you what changed and when.
poe2db is a datamine: it shows what the game files say, including unreleased/`[DNT]` entries. Treat `[DNT]`, `[DNT-UNUSED]` and items with no drop source as not obtainable.

## URL rules

- Base: `https://poe2db.tw/us/<Page_Name>` (other locales: `/tw/`, `/cn/`, `/kr/`, `/jp/`, `/de/` ...).
- Page name = in-game English name, spaces -> `_`, apostrophes dropped: `Seske's Spoon` -> `Seskes_Spoon`, `Giant's Blood` -> `Giants_Blood`, `Hexer's Robe` -> `Hexers_Robe`. Accents are kept URL-encoded: `Oisín's Oath` -> `Ois%C3%ADns_Oath`.
- Roman-numeral support tiers are part of the name: `Brutality_I`, `Armour_Demolisher_I`.
- Some names redirect (302): `Runes` -> `Rune`. WebFetch reports cross-host redirects only; same-host ones are followed.
- If a guessed name 404s, fetch the index page for that category (table below) and read the exact `href`.

## Verified page patterns (all fetched 2026-12-19)

| Data | Index page | Example detail page | What the detail page has |
|---|---|---|---|
| Skill gems | `/us/Skill_Gems` (~570, grouped by weapon: Occult, Bow, Dagger & Trap, Sword, Mace, Elemental, Spear, Crossbow, Quarterstaff, Primal) | `/us/Contagion` | Tags, tier, level/Int req, mana cost, cast time, base stats, quality effects, **Recommended Supports** (5 tiers), **Level Effect table (40 levels)**, version history, **Supported By** list |
| Support gems | `/us/Support_Gems` (~644, grouped by tier 1-5 and weapon) | `/us/Arcane_Surge`, `/us/Brutality_I` | Tags, tier, attribute req, exact effect text, category ("cannot socket two supports of the same Category in one skill"), version history, list of skills it can support |
| Spirit gems | `/us/Spirit_Gems` | `/us/Herald_of_Ice` | Same layout as skill gems plus `Reservation: 30 Spirit`; unique-gem variants appear as a second block on the same page |
| Lineage supports | `/us/Lineage_Supports` (~90-105) | `/us/Ataluis_Bloodletting` | Effect + **drop source** (Global / specific Anomaly or map boss). Only one copy of each lineage support can be socketed across all skills |
| Gem overview / gemcutting | `/us/Gem`, `/us/Uncut_Skill_Gem` | - | Gemcutting tier lists per weapon group |
| Uniques | `/us/Unique_item` (tabs: Weapon /120, Armour /201, Other /191, Cultivated /48) | `/us/Seskes_Spoon`, `/us/Headhunter`, `/us/Midnight_Braid` | Base type + base stats, requirements, implicit/explicit mods **with roll ranges**, possible Vaal corrupted enchants, release version, forge/"Legacy" recipes, trade links |
| Item classes / base items | `/us/Items` -> class pages like `/us/Body_Armours`, `/us/Helmets`, `/us/Bows`, `/us/Rings`, `/us/Jewels`, `/us/Charms`, `/us/Flasks` | `/us/Body_Armours_int` (60 bases), `/us/Vile_Robe` | Base list with level req + defence values; base page has drop level, req, implicit, sockets, Runeforged variant |
| Modifiers | `/us/Modifiers` (hub) | `/us/Rings#ModifiersCalc`, `/us/Wands`, `/us/Body_Armours_str_dex`, `/us/Helmets_int`, `/us/Ruby` (jewel) | **Tier table is JS-rendered - WebFetch cannot see it.** Use the script below. WebFetch only sees the Vaal corrupted-enchant list |
| Desecrated / special mods | `/us/Desecrated_Modifiers`, `/us/Corrupted`, `/us/Essence`, `/us/Liquid_Emotions` | - | Lists; per-class desecrated/essence tiers come from the script (`--group desecrated`, `essence`, `perfect_essence`, `socketable`) |
| Keystones | `/us/Keystone` (38 + 8 Timeless Jewel) | `/us/Pain_Attunement`, `/us/Chaos_Inoculation` | Exact text, version history (e.g. 1.0.0 rework), items that grant it |
| Notables | `/us/Notable` (1327 + 161 timeless; ~187k chars, needs `offset` paging) | `/us/Crystalline_Resistance` | Exact text; no tree position |
| Other passives | `/us/Passive_skill` | - | - |
| Passive tree | `/us/passive-skill-tree/` | - | **Interactive JS/canvas - WebFetch gets nothing useful.** Use `/us/Keystone`, `/us/Notable`, or the ascendancy pages instead |
| Ascendancies | `/us/Ascendancy_class` (all ~261 ascendancy nodes listed inline with class) | `/us/Master_at_Arms`, `/us/Infiltrator`, `/us/Acolyte_of_Chayula`; base classes `/us/Duelist` | Every node with effect text, choice nodes, branches, version history |
| Currency | `/us/Stackable_Currency` (tabs: Currency /164, Essence /95, Splinter, Oil, Catalyst) | `/us/Chaos_Orb`, `/us/Vaal_Orb` | Stack size, effect text, "Minimum Modifier Level" for Greater/Perfect orbs |
| Runes / soul cores / socketables | `/us/Rune` (Rune Item /64) | `/us/Desert_Rune`, `/us/Iron_Rune` | Effect per slot type (Martial Weapon / Wand-Staff / Armour) |
| Patch notes | `/us/Version_1.0.0`, `/us/Version_1.0.0B`, `/us/Version_1.0.0C` | - | Full notes incl. hotfixes; **no release date on the page** |
| Atlas | `/us/atlas-skill-tree/` (JS), `/us/Atlas_passive_skill` | - | - |

## How to fetch and parse

1. **Single gem / unique / keystone / node** - WebFetch the detail page with a narrow prompt, e.g.
   `WebFetch https://poe2db.tw/us/Contagion "Give tags, mana cost, cast time, base damage, and the Level Effect rows for levels 1, 20 and 21 exactly."`
   Ask for exact text; the summariser paraphrases otherwise.
2. **Large index pages** (Skill_Gems, Support_Gems, Unique_item, Notable, Modifiers, Stackable_Currency) are 100-250k chars. WebFetch reads the first 100k, then says "call again with offset: 100000". Page through, or better, go straight to the detail page.
3. **Modifier tiers / weights** - run the bundled script (needs no deps):
   ```
   python3 -I .claude/skills/poe2db-lookup/scripts/poe2db_mods.py Rings "maximum Life|Fire Resistance"
   python3 -I .claude/skills/poe2db-lookup/scripts/poe2db_mods.py Body_Armours_int "Energy Shield"
   python3 -I .claude/skills/poe2db-lookup/scripts/poe2db_mods.py Wands --group desecrated
   ```
   Output TSV: `Prefix/Suffix  ilvl  weight  tier-name  mod-family  text`. Tested output (Rings): life T-lowest `Hale +(10-19)` ilvl 1 ... `Virile +(120-139)` ilvl 54; fire res `of the Whelpling +(6-10)%` ilvl 1 ... `of Tzteosh +(41-45)%` ilvl 82. Highest ilvl row in a family = T1.
   - Armour pages are split by attribute: `<Class>_<str|dex|int|str_dex|str_int|dex_int|str_dex_int>` for Body_Armours, Helmets, Gloves, Boots. Shields: `Tower_Shields`, `Targes`, `Bucklers`, `Crest_Shields`; `Foci`, `Quivers`. Jewels: `Ruby`, `Emerald`, `Sapphire`, `Diamond`, `Time-Lost_*`.
   - **Weights:** `1` almost always means unknown (poe2db: "Modifier weight information cannot be obtained from game files"). Values like 1000/500/250/125 are real relative weights. Mark weights as unverified when quoting.
   - One family = one mod slot: two mods in the same `ModFamilyList` cannot both roll.
4. **Cross-check** anything build-critical against the version-history block on the same page: if the latest entry is newer than the guide you are comparing against, the guide is stale.

## Fails / limits (tested 2026-12-19)

| What | Result |
|---|---|
| `/us/passive-skill-tree/`, `/us/atlas-skill-tree/` | JS canvas, no node data via WebFetch |
| `#ModifiersCalc` tier tables | JS-rendered; use the script |
| Site search box | JS autocomplete; no fetchable search URL found - guess the page name or use an index page |
| `/us/Keystones`, `/us/Passive_Skills`, `/us/Soul_Cores`, `/us/Mods` | 404 (correct: `Keystone`, `Passive_skill`, `Rune`, `Modifiers`) |
| Release dates | Not on Version pages; get them from pathofexile.com forum / news |
| Trade prices, popularity | Not on poe2db; use poe.ninja (blocked to WebFetch with 403 as of 2026-12-19) or the trade site |

Related: `poe2-buildcraft` skill for using this data in build planning.
