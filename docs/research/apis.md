# PoE2 trade and poe.ninja APIs: research notes

Written 2026-12-19, for a planned Python CLI that (a) price-checks items on the PoE2 trade site and (b) pulls and compares builds and characters from poe.ninja.

Legend:
- **[LIVE]** means a request was sent on 2026-12-19 and the result was checked.
- **[CODE]** means it was read from source code and not tested live.
- **[DOCS]** means it comes from poe.ninja's own API page (`/docs/api`). That page sits behind a Cloudflare challenge today, so it was read from the Wayback snapshot of 2026-07-13.

Current league (both sites, [LIVE]): `Conquerors of Wraeclast` (poe.ninja slug `conquerorsofwraeclast`, snapshot name `conquerors-of-wraeclast`).

Source studied: Kvan7/Exiled-Exchange-2 (EE2) at commit `a025aebe` (2026-12-17). Paths below are relative to the repo root.

---

## Part A: official trade API (www.pathofexile.com, `trade2`)

### A1. Base URL and endpoints

PoE2 uses the `trade2` namespace on the PoE1 host. The base is `https://www.pathofexile.com/api/trade2`. Localised hosts (`ru.`, `jp.`, `de.`, `pathofexile.tw` and others) are chosen by `poeWebApi()` in `renderer/src/web/Config.ts:91-117`. The static data is always loaded from `www.` so that it stays in English (`renderer/src/web/background/TradeData.ts:53-54`, `:103-104`).

| Purpose | Method and path | EE2 source | Status |
|---|---|---|---|
| Leagues | `GET /api/trade2/data/leagues` | `background/Leagues.ts:52-54` | [LIVE] 200. Returns `{result:[{id,realm:"poe2",text}]}` |
| Stats (mod text to stat id) | `GET /api/trade2/data/stats` | `background/TradeData.ts:52-58` | [LIVE] 200, about 980 KB |
| Items (bases and uniques) | `GET /api/trade2/data/items` | `background/TradeData.ts:102-108` | [LIVE] 200, about 207 KB |
| Static (currency ids for bulk) | `GET /api/trade2/data/static` | not used by EE2 | [LIVE] 200 |
| Filter definitions | `GET /api/trade2/data/filters` | not used by EE2 | [LIVE] 200 |
| Search | `POST /api/trade2/search/{league}` | `trade/pathofexile-trade.ts:1295-1337` | [LIVE] 200 |
| Fetch listings | `GET /api/trade2/fetch/{id1,...,id10}?query={searchId}` | `trade/pathofexile-trade.ts:1339-1372` | [LIVE] 200 |
| Bulk exchange | `POST /api/trade2/exchange/{league}` | `trade/pathofexile-bulk.ts:67-106` | [LIVE] 200 |
| Browser link | `https://www.pathofexile.com/trade2/search/poe2/{league}/{searchId}` or `...?q={json}` | `trade/TradeListing.vue:201-202`, `CheckedItem.vue:358` | [CODE] |

All file paths in that table are under `renderer/src/web/`.

Notes:
- **[LIVE]** Both `/api/trade2/search/{league}` (EE2's form) and `/api/trade2/search/poe2/{league}` (the website's form) work and return the same search id.
- **[LIVE]** The league must be URL-encoded (`Conquerors%20of%20Wraeclast`).
- **[LIVE]** The `stats` groups are `pseudo` (36), `explicit` (3765), `implicit`, `fractured`, `crafted`, `enchant`, `rune`, `desecrated`, `sanctum` and `skill`. Each entry looks like `{id:"explicit.stat_4080418644", text:"+# to Strength", type:"explicit"}`. Some entries also have an `option` list.
- **[LIVE]** The `items` categories are `accessory`, `armour`, `currency`, `flask`, `gem`, `jewel`, `map`, `weapon`, `sanctum` and `wombgift`. Entries look like `{type}` for bases or `{name,type,text,flags:{unique:true}}` for uniques.
- **[LIVE]** The `static` groups are `Currency`, `Fragments`, `Runes`, `Essences`, `UncutGems` and others. Each entry is `{id:"exalted", text:"Exalted Orb", image}`. Use these ids in the `have` and `want` fields of a bulk exchange.
- **[LIVE]** If `type` is not a valid base name, the search returns 400 with `{"error":{"code":2,"message":"Unknown item base type"}}`. Errors always come back as `{error:{code,message}}` (`trade/common.ts:17-24`).

### A2. Search query JSON

The shape is taken from `TradeRequest` in `trade/pathofexile-trade.ts:286-385` and built by `createTradeRequest` in the same file at `:576` and following.

```json
{
  "query": {
    "status": { "option": "online" },
    "name": "Temporalis",
    "type": "Silk Robe",
    "stats": [
      { "type": "and", "filters": [
        { "id": "pseudo.pseudo_total_life", "value": { "min": 50 } },
        { "id": "explicit.stat_4080418644", "value": { "min": 25, "max": 35 }, "disabled": false }
      ]},
      { "type": "count", "value": { "min": 2 }, "filters": [ ... ] },
      { "type": "not", "filters": [ ... ] }
    ],
    "filters": {
      "type_filters":      { "filters": { "category": { "option": "armour.chest" },
                                          "rarity": { "option": "nonunique" },
                                          "ilvl": { "min": 75 }, "quality": { "min": 20 } } },
      "equipment_filters": { "filters": { "es": {"min": 0}, "ar": {}, "ev": {}, "dps": {}, "pdps": {}, "edps": {},
                                          "aps": {}, "crit": {}, "block": {}, "spirit": {}, "rune_sockets": {} } },
      "req_filters":       { "filters": { "lvl": { "max": 80 }, "str": {}, "dex": {}, "int": {} } },
      "misc_filters":      { "filters": { "corrupted": { "option": "false" }, "identified": {"option":"true"},
                                          "gem_level": {}, "gem_sockets": {}, "mirrored": {}, "sanctified": {},
                                          "fractured_item": {}, "area_level": {} } },
      "map_filters":       { "filters": { "map_tier": { "min": 15 } } },
      "trade_filters":     { "filters": { "price": { "option": "divine" }, "collapse": { "option": "true" },
                                          "indexed": { "option": "1day" } } }
    }
  },
  "sort": { "price": "asc" }
}
```

- `status.option` is one of `online`, `available`, `securable` or `any` (`:288`). EE2 defaults to `securable` (`filters/create-item-filters.ts:51`). In PoE2, `securable` means instant buyout through the async merchant. To see only players who are online, use `online`.
- `name` and `type` can be a plain string, or `{discriminator, option}` for items whose names clash (`nameToQuery`, `:1514`).
- The category ids (`armour.chest`, `accessory.ring`, `weapon.bow` and so on) are listed in `CATEGORY_TO_TRADE_ID` (`:39`).
- Stat groups can have type `and`, `if`, `count` (with an outer `value.min`) or `not`. EE2 always creates group 0 as `and` (`:593`). It adds a `not` group for negated filters (`:1219-1229`) and a `count` group when a stat maps to several trade ids (`:1253-1262`).
- A stat with options adds `|option` to the id, for example `explicit.stat_X|3` (`tradeIdToQuery`, `:1468-1505`).
- The full filter list, with all option values, is in `GET /api/trade2/data/filters` ([LIVE]). The groups are `status_filters`, `type_filters`, `equipment_filters`, `req_filters`, `map_filters`, `misc_filters` and `trade_filters`.

**Search response** ([LIVE]): `{"id":"<searchId>","complexity":9,"result":["<listingId>", ...],"total":2731}`. The `result` list holds at most 100 ids, ordered by the requested sort.

### A3. Fetching results in batches of 10

- **[CODE]** `useTradeApi` (`trade/trade-api.ts:51-129`) first fetches `result[0:10]` and `result[10:20]` in parallel. After that it fetches 10 at a time while fewer than 7 distinct sellers have been grouped, stopping at `API_FETCH_LIMIT = 100` (`:13-15`). Each call is `GET /api/trade2/fetch/{ten comma-separated ids}?query={searchId}`. Ten ids is the server's maximum per call.
- **[LIVE]** The fetch response is `{result:[{id, listing:{method, indexed, stash, price:{type:"~b/o"|"~price", amount, currency}, account:{name, online, lastCharacterName, realm}, whisper, fee?}, item:{name, typeLine, baseType, rarity, ilvl, properties, requirements, implicitMods, explicitMods, extended, ...}}]}`. Entries can be `null` for listings that have gone; EE2 drops these (`:1362`).
- **[LIVE]** In PoE2, `explicitMods` items are now objects, not plain strings: `{"description":"+29 to [Strength|Strength]","domain":"explicit","hash":"stat.explicit.stat_4080418644","mods":[{"name":"of the Leviathan","tier":"S2","level":66,"magnitudes":[{"min":"28","max":"30"}]}]}`. The `[Tag|Text]` markup has to be removed before display. The `hash` is the trade stat id, which is useful for matching.
- **[CODE]** The currency ids that come back include `exalted`, `divine`, `chaos`, `alch`, `greater-chaos-orb` and others. EE2 shortens the "greater" and "perfect" ids (`CONVERT_CURRENCY`, `:114-125`) and converts prices to a common currency with poe.ninja rates.
- **[CODE]** EE2 caches search and fetch responses for 300 s, keyed by a hash of the request body (`trade/Cache.ts:4,30-32`).

### A4. Headers and authentication

- **[LIVE]** No authentication is needed. Leagues, data, search, fetch and exchange all returned 200 with no cookie and only a custom User-Agent (`poe2-cli-research/0.1 (contact: jeera)`).
- **[CODE]** EE2 sends requests through its Electron main process (`main/src/proxy.ts:23-77`). It removes `sec-*`, `host`, `origin` and `content-length` headers, sets `user-agent` to Electron's `app.userAgentFallback` (a browser-like UA, `:51`), and uses session cookies (`useSessionCookies: true`, `:53`). EE2 never sets `POESESSID`. Its only cookie handling strips the `Partitioned` attribute from Cloudflare cookies (`:78-91`). Search requests send `Accept: application/json` and `Content-Type: application/json` (`pathofexile-trade.ts:1311-1316`).
- **[DOCS: GGG developer guidelines, not re-checked]** GGG asks third-party tools to send a descriptive UA of the form `OAuth {clientId}/{version} (contact: {email})`. Without OAuth, use something like `poe2-cli/0.1 (contact: you@example.com)`. GGG may block generic library UAs such as `python-requests`.
- **[INFERRED]** A `POESESSID` cookie is optional. It only matters for account-scoped limits and features of a logged-in user, which a price checker does not need. Never ask users for it.

### A5. Rate limits

Headers seen live ([LIVE]):

| Policy | `X-Rate-Limit-Ip` (hits:period s:penalty s) |
|---|---|
| `trade-search-request-limit` | `5:10:60,15:60:300,30:300:1800,600:21600:3600` |
| `trade-fetch-request-limit` | `12:4:10,16:12:300,50:300:300,1000:21600:1800` |
| `trade-exchange-request-limit` | `5:15:60,10:90:300,30:300:1800` |

Each response also includes `X-Rate-Limit-Policy`, `X-Rate-Limit-Rules: Ip` and `X-Rate-Limit-Ip-State` (current hits:period:active-penalty-seconds), for example `2:10:0,2:60:0,...`. The leagues and data endpoints are served from the Cloudflare cache (`cf-cache-status: HIT`) and carry no rate-limit headers.

How EE2 uses these headers ([CODE]):
- It starts with a conservative client-side limiter of 1 request per 5 s for each of SEARCH, EXCHANGE and FETCH (`trade/common.ts:51-57`).
- After each response, `adjustRateLimits` (`trade/common.ts:59-148`) reads `x-rate-limit-rules`. For each rule it parses `x-rate-limit-{rule}` and `x-rate-limit-{rule}-state`, creates a sliding-window `RateLimiter(max, window + apiLatencySeconds)` for each server window, removes limiters the server no longer reports, and adds hits to match the server's state.
- `RateLimiter.waitMulti` (`trade/RateLimiter.ts:43-66`) waits until every limiter has capacity. `preventQueueCreation` (`trade/common.ts:150-172`) fails fast with "Retry after N seconds" when the estimated wait is 1.5 s or more.
- A search counts against both the search and fetch budgets (`pathofexile-trade.ts:1302-1305`).
- **[INFERRED]** On HTTP 429 the server sends `Retry-After`. If the third field of the state is above 0, the IP is in a penalty for that many seconds. The CLI should stop until then rather than retry.

Practical budget for a CLI: about 5 searches per 10 s and 30 per 5 min, and fetches of 10 listings at up to 12 per 4 s. The 6-hour windows (600 searches, 1000 fetches) mean a batch price checker has to cache results.

### A6. Mapping mod text to trade stat ids

- **[CODE]** EE2 does not match the item text against `/data/stats` at runtime. It ships its own index, `renderer/public/data/{lang}/stats.ndjson` (about 1 MB for English), which its Python `dataParser/` builds from game data plus the trade API (`dataParser/src/providers/trade_api.py`, `constants/urls.py`). Each line looks like this:
  `{"ref":"# Charm Slot","better":1,"matchers":[{"string":"# Charm Slots"},{"string":"# Charm Slot","value":1}],"trade":{"ids":{"explicit":["explicit.stat_554899692"],"fractured":[...],"rune":[...]}},"id":"num_charm_slots"}`
- **[CODE]** Lookup works like this (`renderer/src/assets/data/index.ts:225-300`). Each mod line has its numbers replaced with `#`. The result is hashed with fnv1a-32 and looked up in `stats-matcher.index.bin`, which gives a byte offset into the ndjson. The match is then confirmed against `matchers[].string`. The modifier type (explicit, implicit, rune, fractured, desecrated and so on) selects which `trade.ids[type]` to use.
- **Approach for a Python CLI:** download `/api/trade2/data/stats` once and cache it locally. Build `{text_with_#: {type: [ids]}}`, as `TradeData.ts:66-88` does. Normalise each item line by removing `[A|B]` markup to `B` and replacing numbers with `#`, then look it up. Alternatively, vendor EE2's `stats.ndjson`, which also handles cases such as "reduced"/"increased" inversion (`roll.tradeInvert`, `getMinMax` at `pathofexile-trade.ts:1456-1466`).
- **Pseudo stats** ([CODE]): `filters/pseudo/index.ts` defines `PSEUDO_RULES`, for example `RESISTANCES_INFO` at `:12-56`, which says "+#% to all Elemental Resistances" adds to fire, cold and lightning. `filterPseudo` (`:363-410`) adds up the contributing explicit, implicit and rune stats, applies multipliers, and creates a `pseudo.pseudo_total_*` filter (disabled by default). Live pseudo ids include `pseudo.pseudo_total_life`, `pseudo.pseudo_total_fire_resistance`, `pseudo.pseudo_total_elemental_resistance`, `pseudo.pseudo_number_of_empty_affix_mods` and others ([LIVE], from the `pseudo` group in `/data/stats`).
- **Value ranges** ([CODE]): `filters/util.ts:25-35` (`percentRoll`) sets min to `floor(value - |value|*p%)` and max to `ceil(value + |value|*p%)`, where `p = searchStatRange`, which defaults to 10 (`PriceCheckWindow.vue:197`). Normal-rarity items use 100. By default EE2 sends only `min` for "better is higher" stats. Values with abs < 10 keep 1–2 decimals (`decimalPlaces`, `util.ts:1-9`).

### A7. Bulk / currency exchange

- **[CODE]** `trade/pathofexile-bulk.ts:17-27` builds this body: `{"engine":"new","query":{"status":{"option":"online"},"have":["exalted"],"want":["divine"],"minimum":N},"sort":{"have":"asc"}}`. EE2 uses it for stackable items that have a `tradeTag` (`trade/common.ts:26-45`).
- **[LIVE]** The response includes the listing data inline, so no fetch call is needed: `{id, complexity, total, result:{<id>:{id, listing:{indexed, account, offers:[{exchange:{currency,amount}, item:{currency,amount,stock}}]}}}}`. For example, 1 divine was listed for 259–260 exalted.
- **[LIVE]** The exchange endpoint has its own, stricter rate limit (see A5).

### A8. Example requests (all [LIVE])

```bash
UA='poe2-cli/0.1 (contact: you@example.com)'
B=https://www.pathofexile.com/api/trade2
L='Conquerors%20of%20Wraeclast'

curl -s -A "$UA" $B/data/leagues
curl -s -A "$UA" $B/data/stats   > stats.json
curl -s -A "$UA" $B/data/static  > static.json

# search: rare Gold Ring with >=50 total life, online sellers, cheapest first
curl -s -D - -A "$UA" -H 'Content-Type: application/json' -X POST "$B/search/poe2/$L" -d '{
 "query":{"status":{"option":"online"},"type":"Gold Ring",
  "stats":[{"type":"and","filters":[{"id":"pseudo.pseudo_total_life","value":{"min":50}}]}],
  "filters":{"type_filters":{"filters":{"rarity":{"option":"nonunique"}}}}},
 "sort":{"price":"asc"}}'
# -> {"id":"<QID>","result":[...up to 100 ids...],"total":2731}

curl -s -A "$UA" "$B/fetch/<id1>,<id2>,...,<id10>?query=<QID>"

# bulk: sellers giving divine for exalted
curl -s -A "$UA" -H 'Content-Type: application/json' -X POST "$B/exchange/poe2/$L" \
 -d '{"engine":"new","query":{"status":{"option":"online"},"have":["exalted"],"want":["divine"]},"sort":{"have":"asc"}}'
```

---

## Part B: poe.ninja (PoE2)

### B0. Usage policy (read this first)

poe.ninja's API page (`https://poe.ninja/docs/api`, [DOCS]) says:

> The economy overview endpoints … are the supported public surface. … The builds / profiles API, and every other non-economy endpoint (character, Path of Building, authentication), are internal. They are undocumented, unsupported, and not available for third-party use … Clients that misbehave against these endpoints, or make excessive use of the economy endpoints, will be blocked.

The page also asks clients to send a descriptive User-Agent with a contact, respect the ETag and cache headers (about a 5-minute cache), not poll faster than every few minutes (PoE2 data refreshes roughly hourly), and proxy or cache requests instead of fanning out from many machines.

**Consequence for the CLI design:** the economy endpoints (B3) are allowed. Builds and characters (B1, B2) are not allowed for third-party use. Pages such as `/poe2/builds` and `/docs/*` show a Cloudflare managed challenge to scripted clients today ([LIVE] HTTP 403 with `cf-mitigated: challenge`), and the builds search lives under `/api/protected/`, which is also behind the challenge. The pob-redux maintainers rejected a PR that worked around this (pobredux/pob-redux#91). **I did not try to get past Cloudflare or call `/api/protected/`.** The supported way to get someone's build is for the user to click "Copy PoB code" or "Open in Path of Building" on poe.ninja and paste the code into the CLI.

### B1. Builds overview

| Endpoint | Status | Notes |
|---|---|---|
| `GET /poe2/api/data/index-state` | [LIVE] 200 JSON | `{economyLeagues, oldEconomyLeagues, buildLeagues, oldBuildLeagues}`, each `{name, url, displayName, hardcore, indexed, isPrivate}` |
| `GET /poe2/api/data/build-index-state` | [LIVE] 200 JSON | `{leagueBuilds:[{leagueName, leagueUrl, total, hardcore, frozen, statistics:[{class, percentage, trend}]}]}` gives the top-10 ascendancy shares per league (124,012 characters in Conquerors SC) |
| `GET /poe2/api/data/snapshot-versions?league=conquerorsofwraeclast` | [LIVE] 200 JSON | `[{url, name, timeMachineLabels:["hour-3",…,"week-1"], version:"47c2…", snapshotName:"conquerors-of-wraeclast", overviewType:0, passiveTree:"PassiveTree-1.0"}]`. Returns `[]` without `league` |
| Builds search (class, skill, item and keystone filters) | **not callable** | Internal, under `/api/protected/…`, Cloudflare-gated. **[CODE]** lifan-builds/poe2brain (`src/poe2brain/ninja/protobuf.py:217-235`) documents the response as **protobuf** `NinjaSearchResult`: `1=total`, `2=dimensions {id, dictionary_id, counts}`, `6=dictionary refs {id, hash}`, `12=columns {id:"name"/"account"/"class"/"level"/"dps"/"ehp"…, int_values, string_values, double_values, …}`. Strings are stored as indexes into "NDIC v2" binary dictionaries from `GET /api/lookup/poe2/builds/dictionary/{hash}`. The website's filter URLs look like `/poe2/builds/{leagueUrl}?class=Titan&skills=Ice%20Shot` |

The three `data/*` endpoints are metadata. They are probably internal under the policy above, but they are cheap and are used by poe2brain. Treat them as best-effort.

### B2. A single character

- Example: `https://poe.ninja/poe2/profile/prompath-9485/conquerorsofwraeclast/character/JonathanDrakeShadow` is a **profile** page (`/profile/{account}/{league}/character/{name}`). Profile pages can be private and need the poe.ninja login. Ladder pages use `/poe2/builds/{leagueUrl}/character/{account}/{name}?timemachine=day-1`.
- **[CODE, poe2brain `ninja/fetchers.py:43-49, 1021-1065`]** PoB export for a ladder character: `GET https://poe.ninja/poe2/pob/raw/overview/code?overview={snapshotName}&type=exp&account={account}&name={character}[&timemachine=day-1]` returns the raw PoB2 code as text. Shared PoB pastes are at `GET /poe2/pob/raw/{pasteId}`.
- **[LIVE]** Three account spellings (`prompath-9485`, `prompath#9485`, `Prompath#9485`) and two overview slugs (`conquerors-of-wraeclast`, `conquerorsofwraeclast`), six requests in total, all returned **HTTP 404** (`application/problem+json`). This is expected: the character is on a profile page, not on the public ladder snapshot. poe2brain shows the same message for this case ("Personal poe.ninja /poe2/profile/ pages may require your signed-in browser…"). I stopped probing after that because of the policy in B0.
- **Does poe.ninja give a PoB code?** Yes, on the character page in the browser ("Import code for Path of Building"), and through the internal `pob/raw` route above for ladder characters. That route is not for third-party use.
- **No character data was retrieved, so there is no `character.json` and no build summary.** To compare this character, open the page while logged in, copy the PoB code, and paste it into the CLI.
- An allowed alternative for the user's own characters is GGG's official OAuth API (`account:characters` scope). It needs an approved client registration. [INFERRED, not checked]

### B3. Economy and price endpoints (public and supported)

| Endpoint | Status |
|---|---|
| `GET /poe2/api/economy/leagues` | [LIVE] 200. `[{id:"Conquerors of Wraeclast", name}, …]`. The first entry is the current challenge league |
| `GET /poe2/api/economy/exchange/current/overview?league={id}&type={type}` | [LIVE] 200 for `type=Currency` |
| `GET /poe2/api/economy/stash/current/item/overview?league={id}&type={type}` | [LIVE] 200 for `type=UniqueArmours` (433 lines) |

- Exchange `type` values [DOCS]: `Currency, Fragments, Abyss, UncutGems, LineageSupportGems, Essences, SoulCores, Idols, Runes, Ritual, Expedition, Delirium, Breach, Verisium`.
- Stash item `type` values [DOCS]: `UniqueWeapons, UniqueArmours, UniqueAccessories, UniqueFlasks, UniqueCharms, UniqueJewels, UniqueSanctumRelics, UniqueTablets, PrecursorTablets`.
- Exchange response [LIVE]: `{core:{primary:"divine", secondary:"chaos", rates:{exalted:274.0, chaos:19.74}, items:[...]}, lines:[{id:"exalted", primaryValue:0.003649, volumePrimaryValue, maxVolumeCurrency, maxVolumeRate, sparkline:{totalChange,data}}], items:[{id, name, image, category, detailsId}]}`. **All values are in divine** (1 div = 274 ex = 19.7 chaos on 2026-12-19).
- Item response [LIVE]: `{core:{…}, lines:[{id, itemId, detailsId, name, baseType, category, levelRequired, primaryValue (in divine), listingCount, corrupted, icon, explicitModifiers:[{text, optional, statIds}], …}]}`.
- Caching [LIVE]: `cache-control: public, max-age=600, stale-while-revalidate=300, stale-if-error=86400` and a weak `etag`. Send `If-None-Match`.
- The legacy PoE1-style routes (`/api/data/itemoverview`, `/api/data/currencyoverview`, `/poe2/api/economy/currencyexchange/overview`) are documented by community repos such as Davenads/poeninjaAPI-2025 but are not on the current API page. Use the routes above.
- EE2 itself does not call poe.ninja directly for prices. It reads a mirrored file from `api.exiledexchange2.dev/proxy/{league}/overviewData.json` (`renderer/src/web/background/Prices.ts:199-200`), which is the "proxy through your own backend" pattern poe.ninja asks for.

```bash
UA='poe2-cli/0.1 (contact: you@example.com)'
curl -s -A "$UA" https://poe.ninja/poe2/api/economy/leagues
curl -s -A "$UA" 'https://poe.ninja/poe2/api/economy/exchange/current/overview?league=Conquerors%20of%20Wraeclast&type=Currency'
curl -s -A "$UA" 'https://poe.ninja/poe2/api/economy/stash/current/item/overview?league=Conquerors%20of%20Wraeclast&type=UniqueArmours'
curl -s -A "$UA" 'https://poe.ninja/poe2/api/data/snapshot-versions?league=conquerorsofwraeclast'
```

---

## Design takeaways

1. **Trade:** no login is needed. Send a descriptive UA. Parse `X-Rate-Limit-*` on every response and wait before calling again (see EE2's `adjustRateLimits`). Cache `/data/*` for a day and search results for about 5 minutes. Fetch listings in batches of 10.
2. **Mod text to stat id:** build the matcher from `/api/trade2/data/stats` (replace numbers with `#`, strip `[A|B]` markup), or vendor EE2's `stats.ndjson`.
3. **Quick price reference:** poe.ninja economy endpoints, in divine, cached for 10 minutes with ETag.
4. **Builds and characters:** take PoB codes pasted by the user (and pobb.in links) as input, and decode them locally. PoB codes are base64url-encoded zlib-compressed XML. Do not scrape poe.ninja's builds or profile API: it is explicitly off-limits and Cloudflare-gated.

Sources: github.com/Kvan7/Exiled-Exchange-2, github.com/lifan-builds/poe2brain, github.com/pobredux/pob-redux/pull/91, github.com/Davenads/poeninjaAPI-2025, web.archive.org snapshot of poe.ninja/docs/api (2026-07-13).
