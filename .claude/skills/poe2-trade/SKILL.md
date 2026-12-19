---
name: poe2-trade
description: Use when the user wants a Path of Exile 2 price check, asks what an item is worth, or wants to find, search for or buy gear - "find me better boots", "upgrade my ring for 5 div", "more EHP". Searches the official trade site within its rate limits and ranks items by what they do for the build.
---

# Trade: prices and upgrades

| Want | Command |
|---|---|
| Currency or unique price | `.venv/bin/poe2 price "Headhunter"` (poe.ninja, costs no trade requests) |
| Price of a rare | `.venv/bin/poe2 price - <<'EOF'` then the text copied in game with Ctrl+C |
| Find upgrades | `.venv/bin/poe2 upgrades jonathan --slot Boots --budget 2div --table` |
| Defence first | add `--sort ehp` |
| Best value | add `--sort value` |

Budgets look like `5div`, `80ex` or `40chaos`. With `--table` the item text is left out; use JSON when you need it.

## Upgrade workflow

1. Make sure the saved build is current. If the user changed gear, refresh it with `poe2-ninja-builds`.
2. Run `poe2 calc` and look for the weak spot: resistances under 75%, chaos resistance, EHP, movement speed, damage. Pick the slot from that.
3. Run `upgrades`. PoB picks the mods that matter, the search asks for as many as it can, and each listing is tested in the build.
4. Show the top 3 to 5: name, price, map time, boss time, EHP, DPS, every note, and the search link.
5. Never contact a seller or buy. The user does that.

## Writing your own search

Use `--query` when PoB's choice is wrong, for example when the user must replace lost resistance. Pass trade query JSON; `docs/research/apis.md` has the format. Use an `and` or `count` group. Weighted groups, and big queries, are refused without a login. Never ask for the user's login cookie.

## Rate limits

The tool counts requests across all commands, waits up to 60 s by itself, and stops if the wait is longer. If it stops, tell the user how long. Never delete `.cache/ratelimit.json` or retry in a loop. Results are cached for 10 minutes. One `upgrades` run uses up to 6 searches and 2 fetches, so do one slot at a time.

## Caveats to pass on

- Only instant-buyout listings are searched.
- Listings are the cheapest that meet the filters, not every item on the market.
- `cheapest_divine` shows asking prices for similar items. Very low ones can be bait or old, so quote the middle of the range.
- Losing an item's mods can break resistances or attributes elsewhere. Check `notes` and the resistances in `swap` before recommending.
