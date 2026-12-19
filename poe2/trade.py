"""Official trade API and poe.ninja prices, with a shared rate limiter and disk cache."""
import fcntl
import hashlib
import json
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from urllib.parse import quote, urlencode

API = "https://www.pathofexile.com/api/trade2"
NINJA = "https://poe.ninja/poe2/api/economy"
CACHE = Path(__file__).resolve().parent.parent / ".cache"
USER_AGENT = "poe2-cli/0.1 (personal build helper)"
MAX_WAIT = 60

# Limits seen on 2026-12-19; replaced by whatever the server sends. [hits, period, penalty]
DEFAULT_LIMITS = {
    "search": [[5, 10, 60], [15, 60, 300], [30, 300, 1800], [600, 21600, 3600]],
    "fetch": [[12, 4, 10], [16, 12, 300], [50, 300, 300], [1000, 21600, 1800]],
}


class TradeError(Exception):
    pass


class RateLimiter:
    """Keeps every command on this machine under the server's limits."""

    def __init__(self, path: Path, clock=time.time, sleep=time.sleep):
        self.path, self.clock, self.sleep = path, clock, sleep

    def _state(self) -> dict:
        try:
            return json.loads(self.path.read_text())
        except (FileNotFoundError, ValueError):
            return {}

    def wait_time(self, policy: dict) -> float:
        now = self.clock()
        wait = policy["blocked_until"] - now
        for hits, period, _ in policy["limits"]:
            allowed = max(1, hits - 1)  # one spare for a browser tab using the same IP
            recent = sorted(t for t in policy["hits"] if t > now - period - 1)
            if len(recent) >= allowed:
                wait = max(wait, recent[-allowed] + period + 1 - now)
        return max(0.0, wait)

    def request(self, kind: str, send):
        """send() -> (status, headers, body). Holds a lock so parallel commands take turns."""
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.path.with_suffix(".lock"), "w") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            state = self._state()
            policy = state.setdefault(kind, {"limits": DEFAULT_LIMITS[kind], "hits": [], "blocked_until": 0})
            wait = self.wait_time(policy)
            if wait > MAX_WAIT:
                raise TradeError(f"trade {kind} limit reached, try again in {wait:.0f}s")
            if wait:
                print(f"waiting {wait:.0f}s for the trade {kind} limit", file=sys.stderr)
                self.sleep(wait)
            policy["hits"].append(self.clock())
            self._save(state)  # before sending, so a crash still counts the hit
            status, headers, body = send()
            self._learn(policy, status, {k.lower(): v for k, v in headers.items()})
            self._save(state)
        if status == 429:
            raise TradeError(f"rate limited by the trade site, try again in "
                             f"{max(0, policy['blocked_until'] - self.clock()):.0f}s")
        return status, body

    def _learn(self, policy: dict, status: int, headers: dict):
        now = self.clock()

        def parse(text):
            return [[int(n) for n in part.split(":")] for part in text.split(",")]

        limits, states = [], []
        for rule in filter(None, headers.get("x-rate-limit-rules", "").lower().split(",")):
            name = f"x-rate-limit-{rule.strip()}"
            if name in headers and name + "-state" in headers:
                limits += parse(headers[name])
                states += parse(headers[name + "-state"])
        if limits:
            policy["limits"] = limits
        for used, period, penalty in states:
            known = sum(t > now - period for t in policy["hits"])
            policy["hits"] += [now] * max(0, used - known)  # hits made outside this tool
            if penalty:
                policy["blocked_until"] = max(policy["blocked_until"], now + penalty)
        if status == 429:
            policy["blocked_until"] = max(policy["blocked_until"], now + int(headers.get("retry-after") or 60))
        longest = max(period for _, period, _ in policy["limits"])
        policy["hits"] = [t for t in policy["hits"] if t > now - longest - 1]

    def _save(self, state: dict):
        tmp = self.path.with_suffix(".tmp")
        tmp.write_text(json.dumps(state))
        tmp.replace(self.path)


LIMITER = RateLimiter(CACHE / "ratelimit.json")


def _send(url: str, body: bytes | None):
    headers = {"User-Agent": USER_AGENT, "Accept": "application/json"}
    if body:
        headers["Content-Type"] = "application/json"
    try:
        with urllib.request.urlopen(urllib.request.Request(url, body, headers), timeout=30) as r:
            return r.status, dict(r.headers), r.read().decode()
    except urllib.error.HTTPError as e:
        return e.code, dict(e.headers), e.read().decode(errors="replace")


def call(url: str, payload=None, kind: str | None = None, ttl: int = 600):
    """GET or POST JSON. Cached; rate limited when kind is set."""
    body = json.dumps(payload, sort_keys=True).encode() if payload is not None else None
    cached = CACHE / "http" / (hashlib.sha256(url.encode() + b"\n" + (body or b"")).hexdigest() + ".json")
    if cached.exists() and time.time() - cached.stat().st_mtime < ttl:
        return json.loads(cached.read_text())
    for attempt in (1, 2):
        try:
            if kind:
                status, text = LIMITER.request(kind, lambda: _send(url, body))
            else:
                status, _, text = _send(url, body)
            break
        except OSError as e:
            if attempt == 2:
                raise TradeError(f"network error: {e}") from e
    try:
        data = json.loads(text)
    except ValueError:
        data = {}
    if status != 200 or not data:
        message = data.get("error", {}).get("message") if isinstance(data, dict) else None
        raise TradeError(f"HTTP {status} from {url.split('?')[0]}: {message or 'unexpected reply'}")
    cached.parent.mkdir(parents=True, exist_ok=True)
    cached.write_text(text)
    return data


def current_league() -> str:
    return call(f"{API}/data/leagues", ttl=86400)["result"][0]["id"]


def search(league: str, query: dict, sort: dict) -> dict:
    return call(f"{API}/search/poe2/{quote(league)}", {"query": query, "sort": sort}, kind="search")


def fetch(found: dict, limit: int) -> list[dict]:
    ids, listings = found["result"][:limit], []
    for i in range(0, len(ids), 10):
        page = call(f"{API}/fetch/{','.join(ids[i:i + 10])}?query={found['id']}", kind="fetch")
        # Sold listings come back as null; unpriced ones can't be ranked
        listings += [e for e in page["result"] if e and e["listing"].get("price")]
    return listings


def link(league: str, found: dict) -> str:
    return f"https://www.pathofexile.com/trade2/search/poe2/{quote(league)}/{found['id']}"


def ninja(league: str, path: str, kind: str) -> dict:
    return call(f"{NINJA}/{path}?{urlencode({'league': league, 'type': kind})}")


def currency_rates(league: str) -> dict[str, float]:
    """Currency id -> value in divine orbs."""
    data = ninja(league, "exchange/current/overview", "Currency")
    rates = {line["id"]: line["primaryValue"] for line in data["lines"] if line.get("primaryValue")}
    rates["divine"] = 1.0
    return rates


def in_divine(price: dict, rates: dict) -> float | None:
    rate = rates.get(price["currency"])
    return price["amount"] * rate if rate else None


# --- price checks ---------------------------------------------------------

NUMBER = re.compile(r"[+-]?\d+(?:\.\d+)?")


def template(text: str) -> str:
    text = re.sub(r"\[(?:[^\]|]*\|)?([^\]]*)\]", r"\1", text)
    return re.sub(r"\+?#", "#", NUMBER.sub("#", text)).replace(" (Local)", "").strip().lower()


def stat_index(groups: list) -> dict[tuple[str, str], list[str]]:
    index: dict = {}
    for group in groups:
        for entry in group["entries"]:
            index.setdefault((entry["type"], template(entry["text"])), []).append(entry["id"])
    return index


def parse_item(text: str) -> dict:
    """Item text copied in game with Ctrl+C."""
    lines = [line.strip() for line in text.strip().splitlines()]
    fields = dict(line.split(": ", 1) for line in lines if ": " in line)
    if "Rarity" not in fields:
        raise TradeError("no 'Rarity:' line: copy the item in game with Ctrl+C")
    start = next(i for i, line in enumerate(lines) if line.startswith("Rarity:"))
    names = []
    for line in lines[start + 1:]:
        if line.startswith("---"):
            break
        names.append(line)
    mods = []
    for line in lines[start + 1 + len(names):]:
        if line.startswith(("---", "{")) or ": " in line or not NUMBER.search(line):
            continue
        tag = re.search(r" \((implicit|rune|enchant|fractured|crafted|desecrated)\)$", line)
        line = re.sub(r"\([\d.]+-[\d.]+\)", "", re.sub(r" \([a-z]+\)$", "", line))
        mods.append({"kind": tag[1] if tag else "explicit", "text": line,
                     "values": [abs(float(n)) for n in NUMBER.findall(line)]})
    return {"class": fields.get("Item Class"), "rarity": fields["Rarity"].lower(),
            "name": names[0] if names else "", "base": names[-1] if names else "", "mods": mods}


def stat_filters(item: dict, index: dict) -> tuple[list, list[str]]:
    """Trade filters for an item's mods, plus the mods that could not be matched."""
    filters, unmatched = [], []
    for mod in item["mods"]:
        if mod["kind"] in ("rune", "enchant"):
            continue  # the buyer can change these
        ids = index.get((mod["kind"], template(mod["text"]))) or index.get(("explicit", template(mod["text"])))
        if not ids:
            unmatched.append(mod["text"])
            continue
        average = sum(mod["values"]) / len(mod["values"])
        filters.append({"id": ids[0], "value": {"min": round(average * 0.9, 1)}})
    return filters, unmatched


def category_id(item_class: str | None) -> str | None:
    if not item_class:
        return None
    wanted = item_class.lower().rstrip("s")
    for group in call(f"{API}/data/filters", ttl=86400)["result"]:
        for f in group.get("filters", []):
            if f["id"] == "category":
                for option in f["option"]["options"]:
                    if option["text"].lower().rstrip("s") == wanted:
                        return option["id"]
    return None


NINJA_UNIQUES = ["UniqueWeapons", "UniqueArmours", "UniqueAccessories", "UniqueFlasks", "UniqueCharms", "UniqueJewels"]
NINJA_STACKS = ["Currency", "Fragments", "Runes", "Essences", "SoulCores", "UncutGems", "LineageSupportGems",
                "Idols", "Abyss", "Ritual", "Expedition", "Delirium", "Breach", "Verisium"]


def ninja_price(league: str, name: str, unique: bool) -> list[dict]:
    """Prices without touching the trade API."""
    for kind in NINJA_UNIQUES if unique else NINJA_STACKS:
        data = ninja(league, "stash/current/item/overview" if unique else "exchange/current/overview", kind)
        names = {i["id"]: i["name"] for i in data.get("items", [])}
        hits = [{"name": name, "base": line.get("baseType"), "divine": line["primaryValue"],
                 "listings": line.get("listingCount")}
                for line in data["lines"]
                if (line.get("name") or names.get(line["id"], "")).lower() == name.lower() and line.get("primaryValue")]
        if hits:
            return hits
    return []


def price_check(text: str, league: str) -> dict:
    if "\n" not in text.strip() and "Rarity:" not in text:
        name = text.strip()
        hits = ninja_price(league, name, False) or ninja_price(league, name, True)
        if not hits:
            raise TradeError(f"poe.ninja has no price for '{name}'; for a rare item, paste its full text")
        return {"source": "poe.ninja", "prices": hits}

    item = parse_item(text)
    if item["rarity"] in ("currency", "gem"):
        return {"source": "poe.ninja", "prices": ninja_price(league, item["name"], False)}
    result: dict = {"source": "trade", "item": item["name"], "base": item["base"]}
    if item["rarity"] == "unique":
        result["poe_ninja"] = ninja_price(league, item["name"], True)
        query = {"status": {"option": "securable"}, "name": item["name"], "type": item["base"], "stats": []}
        found = search(league, query, {"price": "asc"})
    else:
        index = stat_index(call(f"{API}/data/stats", ttl=86400)["result"])
        filters, result["unmatched_mods"] = stat_filters(item, index)
        if not filters:
            raise TradeError("none of this item's mods could be matched to trade filters")
        category = category_id(item["class"])
        type_filters = {"rarity": {"option": "nonunique"}}
        if category:
            type_filters["category"] = {"option": category}
        # Ask for close matches first, then loosen once
        for need in dict.fromkeys([max(1, len(filters) - 1), max(1, -(-len(filters) // 2))]):
            query = {"status": {"option": "securable"},
                     "stats": [{"type": "count", "value": {"min": need}, "filters": filters}],
                     "filters": {"type_filters": {"filters": type_filters}}}
            if not category:
                query["type"] = item["base"]
            found = search(league, query, {"price": "asc"})
            result["mods_matched"] = f"at least {need} of {len(filters)}"
            if len(found["result"]) >= 5:
                break
    rates = currency_rates(league)
    prices = sorted(p for e in fetch(found, 10) if (p := in_divine(e["listing"]["price"], rates)) is not None)
    result |= {"total_listings": found.get("total"), "link": link(league, found), "exalted_per_divine":
               round(1 / rates["exalted"], 1) if rates.get("exalted") else None,
               "cheapest_divine": [round(p, 4) for p in prices]}
    return result
