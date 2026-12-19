# PoE2 assistant: design

Date: 2026-12-19. Game version at design time: PoE2 1.0.0c (Conquerors of Wraeclast).

## Goal

A repo that Claude Code uses to help play Path of Exile 2:
1. Calculate damage and defence for a build with headless Path of Building (PoE2).
2. Search the trade site: price checks, and upgrade hunting ranked by build impact.
3. Browse and compare poe.ninja builds.
4. Estimate map-clear speed and boss time-to-kill, so upgrades balance both.

Interface: Python CLI (`poe2`) plus Claude Code skills. No MCP server.

## Layout

```
.claude/skills/
  poe2-mechanics/     done: formulas, ailments, defences, gems, ascendancies
  poe2-buildcraft/    done: build process, checklists, gearing, meta snapshot
  poe2db-lookup/      done: poe2db.tw URL patterns + mod-tier script
  poe2-pob/           how to load, calc and swap with the CLI
  poe2-trade/         price check + upgrade workflow, query writing
  poe2-ninja-builds/  Claude in Chrome workflow for poe.ninja
poe2/                 Python package, `poe2` entry point
  pob.py  trade.py  clear.py  cli.py
vendor/PathOfBuilding-PoE2/   git submodule, pinned to a release tag
builds/               saved PoB codes (one .txt per build)
profiles/default.toml clear-model profile
runs.csv              logged real map runs for calibration
CLAUDE.md             points to skills, names the current character
```

## Components

### pob.py: headless Path of Building
- Runs `luajit` on a small Lua driver that loads `vendor/PathOfBuilding-PoE2/src/HeadlessWrapper.lua`, imports a PoB code or XML, and prints selected `build.calcsTab.mainOutput` fields as JSON.
- Functions: `calc(build) -> dict`, `swap(build, slot, item_text) -> {before, after, delta}`.
- Output fields: hit damage, total/full DPS, crit, AoE radius, projectile/chain/fork/pierce counts, attack/cast speed, movement speed, life, ES, mana, resistances, armour, evasion, block, EHP / max-hit numbers.
- Exact field names are taken from the PoB source during implementation.
- Uncertain formulas in `poe2-mechanics` (armour constant, evasion, deflection, resist penalty, poison stacks) are checked against PoB's `CalcDefence.lua` / `CalcOffence.lua`, and the skill is corrected.
- Pinned to v0.26.0. PoE2 releases are the `v0.x` tags; `v1.4` and `v2.x` are PoE1 leftovers.
- The apt LuaJIT cannot parse PoB's code, so `setup.sh` builds the commit PoB's Dockerfile pins. Python goes in the project `.venv`.

### trade.py: trade API
Reference: `docs/research/apis.md` (endpoints, query shape and rate limits, checked against live requests and Exiled-Exchange-2 source).
- Base `https://www.pathofexile.com/api/trade2`.
  - `POST /search/poe2/{league}`, then `GET /fetch/{≤10 ids}?query={id}`.
  - `POST /exchange/poe2/{league}` for bulk currency.
  - `/data/stats` for building the stat-id lookup.
- No login. A descriptive User-Agent that contains no personal email.
- Rate limiter:
  - Parse `X-Rate-Limit-Ip` / `X-Rate-Limit-Ip-State` on every response and sleep before a call would exceed any window.
  - On a 429, wait for `Retry-After` and abort the current search.
  - Fetch at most N results per search (default 20).
- Disk cache with a 10-minute TTL for search and fetch responses.
- Cheap first-pass prices from poe.ninja economy endpoints, which are public.
- Searches without a login reject weighted groups and large queries. `upgrades` takes the mods PoB values most and asks for at least N of them, loosening N until enough items qualify.
- Mod text → stat id: build the table from `/data/stats` by replacing numbers with `#`, as Exiled-Exchange-2 does.

### clear.py: clear and boss model (formula-based)
- **Inputs:** PoB JSON plus `profiles/default.toml`. The profile holds map tier, monster life by rarity (from PoB data), pack size and radius, distance between packs, packs per map, rares per map, reference boss life, the clear weight `w`, and a minimum EHP.
- **Expected targets per cast:**
  - AoE covers `min(1, (r_aoe / r_pack)²) × N`.
  - Projectiles, pierce, fork and chain add expected extra hits, capped by remaining pack members.
- **One-shot margin** per rarity = hit damage on target ÷ monster life.
- **Time per pack:**
  - If every rarity is one-shot: casts needed to cover the pack ÷ cast rate.
  - Otherwise: pack life ÷ (DPS × expected targets).
- **Map time** = packs × time per pack + travel distance ÷ movement speed.
- **Boss time to kill** = boss life ÷ single-target DPS.
- **Score** = `w·clear_norm + (1−w)·boss_norm`. Builds or items below the minimum EHP are flagged, not ranked.
- Presence, auras and ascendancy effects are approximated as radius or uptime inputs. Fork and chain use expected values, not geometry.

### Calibration
- `poe2 calibrate --map-time 3:40 --tier 15 --notes ...` appends to `runs.csv`, together with the build snapshot's PoB output.
- `poe2 calibrate --fit` adjusts pack density and travel distance in the profile by least squares, to fit predicted against actual map time.
- About five runs to start.

### CLI
- `poe2 calc <build>`
- `poe2 swap <build> --slot S --item <text|file>`
- `poe2 price <item text>`
- `poe2 save <name>`: store the PoB code on the clipboard, after checking it.
- `poe2 upgrades <build> --slot S [--query q.json] [--budget 5div] [--limit 20]`: search, fetch, swap each result, score with clear.py, and print a table of Δ map time, Δ boss time to kill, Δ EHP, price and gain per divine.
- `poe2 calibrate ...`
- `poe2 doctor`: checks the PoB submodule tag, the current league from `/data/leagues`, and the patch tags in the skills.

All commands print JSON by default; `--table` prints a human-readable table.

### poe.ninja
- poe.ninja's builds, profile and PoB routes are internal and Cloudflare-protected, so there's no CLI scraping.
- The `poe2-ninja-builds` skill drives Claude in Chrome on demand: open `poe.ninja/poe2/builds` with filters, read the meta table, open characters, and copy the PoB export.
- Copying: click the clipboard icon next to "Import code for Path of Building" (not the one next to the account name), read it with `wl-paste`, and save only if it decodes as a PoB code. Repeat per character to collect several builds.
- Chrome must run with `--ozone-platform=x11`. Under native Wayland the page reports a successful copy, but simulated clicks never reach the system clipboard. The flag is ignored if Chrome is already running.
- PoB codes are saved under `builds/` and compared via `poe2 calc` and `clear.py`.
- Browsing stays at the scale of a person using the site, with no crawling.
- Fallback: the user pastes PoB codes.

## Error handling
- Rate limits are handled as described in the trade.py section.
- A PoB failure on one item marks that item "unscorable" and the run continues.
- A PoB failure on the base build is a hard error with the Lua stderr.
- Network errors: one retry, then report.

## Testing
- Fixture: the user's build (JonathanDrakeShadow PoB code) in `tests/fixtures/`.
  - Snapshot test for `calc`.
  - A swap test with a known item.
- `clear.py`: hand-computed cases (one-shot pack, a pack that is not one-shot, fork/chain arithmetic, the EHP floor).
- Rate limiter: fake headers → expected sleeps. A 429 path test.
- No live network calls in tests.

## Out of scope (for now)
- MCP server.
- 2D Monte Carlo pack simulation (only if the formula model's estimates disagree with real runs).
- GGG OAuth character sync.
- Automatic buying or whispering.
- Crafting simulation.

## Open items for implementation
- Check `poe2-mechanics` against the official patch notes through Chrome; the research agent could not load that page.
