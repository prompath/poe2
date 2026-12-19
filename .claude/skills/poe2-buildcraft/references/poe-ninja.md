# Reading and comparing a poe.ninja build (checked 2026-12-19, PoE2 1.0.0c Hotfix 5)

**Access:** poe.ninja returns HTTP 403 to WebFetch (tested 2026-12-19 on `/poe2/builds`, `/poe2/builds/conquerorsofwraeclast`, `/builds/faq`, `/posts/*`). Ask the user to paste the character URL contents, a PoB code, or a screenshot; or use secondary sites quoting it. Field descriptions below are from poe.ninja's launch post (via search summary) plus general poe.ninja/PoB conventions `[partly unverified for PoE2 field names]`.

## URL patterns

| Page | URL |
|---|---|
| League builds overview | `https://poe.ninja/poe2/builds/conquerorsofwraeclast` (HC: `...hc`, SSF: `...ssf`, HC SSF: `...hcssf`) |
| Filter by ascendancy | `?class=Master+at+Arms` |
| Filter by ascendancy + skill | `?class=Master+at+Arms&skills=Eviscerate` |
| Character | linked from the table; has a "Path of Building" button to open/import |

Sources: search-indexed poe.ninja URLs (2026-12-19), https://poe.ninja/posts/launching-builds

## Overview page: what to look at

| Panel | Use |
|---|---|
| Class/ascendancy share | Popularity, not power. Small share + high level/DPS = hidden strong build |
| Skills / supports usage | Which supports most players at that skill run; outliers worth questioning |
| Keystones / passives heatmap | Common tree destinations for a filtered skill (mein-mmo on the PoE2 tool) |
| Items / uniques usage | Build-enabling uniques; filtering by an item can also exclude it |
| Columns button | Adds sortable/filterable columns such as DPS, EHP, life, ES (launch post) |

## Character fields that matter, and how to compare

| Field | What it means | Compare how |
|---|---|---|
| Level | Proxy for progress/safety | Compare like with like (±3 levels) |
| DPS | PoB-calculated for the main skill config | Treat as relative; it misses uptime, boss behaviour, conditional buffs. Check what skill it picked (poe.ninja FAQ notes the API sometimes swaps weapon sets, so a char can appear under the wrong skill) |
| EHP | PoB "effective health pool" simulation | Can overstate evasion builds (avoidance inflates it); prefer max-hit-per-type if PoB shows it |
| Life / ES / mana | Raw pools | Matches your archetype? ES builds 5k+, life builds 3.5k+ (see checklists.md) |
| Resists | Fire/cold/light/chaos totals after penalty | Any below 75% ele = fix first |
| Skills + support links | Exact gem setup | Diff your supports against top 10; check gem levels/quality |
| Gear + key uniques | Which slots carry the build | Find the 1-2 items most share -> likely build-defining |
| Passive tree / keystones / jewels | Tree shape | Note keystones and ascendancy order |
| Spirit usage | Heralds/auras/minions reserved | Find what fills spirit |

## Comparison workflow

1. Filter to same ascendancy + main skill + league mode (SC/HC/SSF).
2. Sort by level (or EHP for HC). Open 5-10 characters.
3. Tabulate: DPS, EHP, life/ES, resists, chaos res, key uniques, supports, keystones.
4. Diff the user's character against the median, not the top 1 (top characters often run mirror-tier gear).
5. Turn every gap into an action, cheapest first: tree/supports (free-ish) > rares (cheap) > key uniques > min-max.
6. Import the best match into PoB PoE2 to test single swaps.

Sources: https://poe.ninja/posts/launching-builds and https://poe.ninja/builds/faq (both 403; content from search summaries); https://mein-mmo.de/en/new-tool-for-path-of-exile-2-reveals-the-tricks-of-the-best-players,1228917 (Dec 2024, predates 1.0; verify); EHP caveat from r/pathofexile thread (PoE1, 2024; verify).
