---
name: poe2-pob
description: Use when you need real numbers for a Path of Exile 2 build - DPS, EHP, resistances, max hit, map-clear and boss time - or want to test what equipping an item changes, compare saved builds, or calibrate the clear model with timed maps. Runs Path of Building headless.
---

# Path of Building from the command line

Run from the repo root. Output is JSON; add `--table` for something readable. A build is a name in `builds/` or a file path.

| Want | Command |
|---|---|
| Stats and clear estimate | `.venv/bin/poe2 calc jonathan` |
| Compare builds side by side | `.venv/bin/poe2 calc jonathan leon_la --table` |
| Test an item | `.venv/bin/poe2 swap jonathan --slot Boots --item - <<'EOF'` then the item text |
| Log a timed map | `.venv/bin/poe2 calibrate jonathan --map-time 3:40 --tier 15 --notes "..."` |
| Fit the model to logged maps | `.venv/bin/poe2 calibrate --fit` |
| Check versions | `.venv/bin/poe2 doctor --table` |

If it says PoB is not set up, run `./setup.sh`. An unknown slot name prints the valid ones.

## Reading the results

- `CombinedDPS` is single target, for the skill selected as main in PoB. Other skills are not added.
- poe.ninja builds often come with helpful conditions ticked (enemy chilled, ignited, exposed...), so DPS is a best case. Compare builds with each other rather than trusting one number.
- `clear.one_shot` of 1 or more means one use kills that monster type. Past that, more damage does not speed up packs; movement speed does.
- `score_pct` mixes map and boss speed using `clear_weight` in `profiles/default.toml`. Positive is better.
- `map_seconds` ranks options. It is not a real prediction until `calibrate --fit` has used at least 5 real maps. Say so when quoting it.
- In `swap`, the new item gets the old item's runes where it can, so the comparison is fair.
- `notes` lists attribute requirements you would no longer meet and mods PoB ignores. Always pass these on.

## Limits

- Minion builds have no clear estimate yet.
- Pack size, pack count and monster life by rarity are assumptions, marked in the profile.
- Fork, chain and area use averages, not real monster positions.

## After a game patch

1. `poe2 doctor`. PoE2 releases of PoB are the `v0.x` tags; `v1.4` and `v2.x` are PoE1 leftovers.
2. `cd vendor/PathOfBuilding-PoE2 && git fetch --depth 1 origin tag v0.X.Y && git checkout v0.X.Y`, then `./setup.sh` from the root.
3. `.venv/bin/python -m unittest discover -s tests`. If saved stats no longer match, tell the user which changed. Do not just update the fixture.
