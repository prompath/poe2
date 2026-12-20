"""The poe2 command."""
import argparse
import csv
import datetime
import json
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from . import clear, pob, trade

RUNS = pob.ROOT / "runs.csv"
SUMMARY = ["CombinedDPS", "Speed", "CritChance", "TotalEHP", "Life", "EnergyShield", "Mana", "Spirit", "Armour", "Evasion",
           "FireResist", "ColdResist", "LightningResist", "ChaosResist", "PhysicalMaximumHitTaken",
           "LightningMaximumHitTaken", "ChaosMaximumHitTaken", "EffectiveMovementSpeedMod"]
ATTRIBUTES = ("Str", "Dex", "Int")


def build_path(name: str) -> Path:
    for path in (Path(name), pob.ROOT / "builds" / f"{name}.txt"):
        if path.is_file():
            return path
    raise pob.PobError(f"no build '{name}' (looked for that file and builds/{name}.txt)")


def arg_text(value: str) -> str:
    """Literal text, a file path, or - for stdin."""
    if value == "-":
        return sys.stdin.read()
    if "\n" not in value and len(value) < 1024 and Path(value).is_file():
        return Path(value).read_text()
    return value


def rounded(value):
    if isinstance(value, float):
        return round(value, 3)
    if isinstance(value, dict):
        return {k: rounded(v) for k, v in value.items()}
    if isinstance(value, list):
        return [rounded(v) for v in value]
    return value


def show(data, table: bool):
    data = rounded(data)
    if not table:
        print(json.dumps(data, indent=1, ensure_ascii=False))
        return
    rows = data.get("items") if isinstance(data, dict) else data
    if not rows:
        rows = [{"": k, "value": v} for k, v in data.items()]
    columns = list(dict.fromkeys(k for row in rows for k in row))
    cells = [columns] + [["" if row.get(c) is None else str(row[c]) for c in columns] for row in rows]
    widths = [max(len(r[i]) for r in cells) for i in range(len(columns))]
    for row in cells:
        print("  ".join(c.ljust(w) for c, w in zip(row, widths)).rstrip())


def describe(data: dict, profile: dict) -> dict:
    stats = data["stats"]
    result = {k: data.get(k) for k in ("className", "ascendancy", "level", "skill")}
    result |= {k: stats.get(k) for k in SUMMARY}
    try:
        result["clear"] = clear.estimate(stats, data["monsterLife"], profile)
    except ValueError as e:
        result["clear"] = str(e)
    return result


def judge(result: dict, data: dict, profile: dict) -> dict:
    """One PoB swap result -> what changes for the player."""
    if "error" in result:
        return {"error": result["error"].split(": ", 1)[-1]}
    before, after = data["before"], result["stats"]
    row = clear.compare(clear.estimate(before, data["monsterLife"], profile),
                        clear.estimate(after, data["monsterLife"], profile), profile)
    notes = ["costs too much EHP"] if row.pop("too_fragile") else []
    notes += [f"needs {after['Req' + a]:.0f} {a}, you have {after[a]:.0f}" for a in ATTRIBUTES
              if (after.get("Req" + a) or 0) > (after.get(a) or 0)]
    notes += [f"PoB ignores: {line}" for line in result.get("unread") or []]
    row["dps_pct"] = 100 * (after["CombinedDPS"] / before["CombinedDPS"] - 1)
    return {"name": result["name"], **row, "notes": "; ".join(notes)}


def cmd_calc(args, profile):
    with ThreadPoolExecutor(4) as pool:
        loaded = pool.map(lambda b: pob.run(build_path(b)), args.builds)
        rows = {Path(b).stem: describe(data, profile) for b, data in zip(args.builds, loaded)}
    if args.table and len(rows) > 1:
        keys = ["ascendancy", "level", "skill", *SUMMARY]
        table = [{"": k, **{name: row[k] for name, row in rows.items()}} for k in keys]
        for key in ("map_seconds", "boss_seconds"):
            table.append({"": key, **{n: r["clear"][key] if isinstance(r["clear"], dict) else None for n, r in rows.items()}})
        return table
    return rows if len(rows) > 1 else next(iter(rows.values()))


def cmd_swap(args, profile):
    data = pob.run(build_path(args.build), slot=args.slot, items=[arg_text(args.item)])
    result = data["results"][0]
    row = {"replaces": data["slots"].get(args.slot), **judge(result, data, profile)}
    if "stats" in result:
        row["changes"] = {k: [data["before"].get(k), result["stats"].get(k)] for k in SUMMARY
                          if data["before"].get(k) != result["stats"].get(k)}
    return row


def cmd_price(args, _):
    return trade.price_check(arg_text(args.item), args.league or trade.current_league())


def parse_budget(text: str) -> tuple[float, str]:
    match = re.fullmatch(r"(\d+(?:\.\d+)?)\s*(div|divine|ex|exalted|chaos)", text.strip().lower())
    if not match:
        raise argparse.ArgumentTypeError("use a budget like 5div, 80ex or 40chaos")
    return float(match[1]), {"div": "divine", "ex": "exalted"}.get(match[2], match[2])


def rank_key(row: dict, sort: str):
    if "error" in row:
        return (2, 0)
    blocked = bool(re.search("costs too much EHP|needs ", row["notes"])) if sort == "score_pct" else "needs " in row["notes"]
    return (1 if blocked else 0, -(row.get(sort) if row.get(sort) is not None else -1e9))


def wanted_mods(data: dict) -> list[dict]:
    """PoB's most valuable mods for this slot, each asking for at least a decent roll."""
    filters = []
    for f in data["query"]["stats"][0]["filters"]:
        best = data["bestRolls"].get(f["id"]) or 0
        if best > 0:
            filters.append({"id": f["id"], "value": {"min": round(best * 0.5, 1)}})
    # The site rejects bigger queries, and PoB's own weighted ones, unless you are logged in
    return filters[:8]


def find_items(args, profile, build, league) -> dict:
    def send(query):
        if args.budget:
            amount, currency = args.budget
            rates = trade.currency_rates(league)
            # With no currency named, the site compares every listing by its exalted value
            query.setdefault("filters", {}).setdefault("trade_filters", {}).setdefault("filters", {})["price"] = {
                "max": round(amount * rates[currency] / rates["exalted"], 1)}
        return trade.search(league, query, {"price": "asc"})

    if args.query:
        query = json.loads(arg_text(args.query))
        return send(query.get("query", query))
    weights = [{"stat": "FullDPS", "weightMult": 1.0}, {"stat": "TotalEHP", "weightMult": 2.0 if args.sort == "ehp" else 0.5},
               {"stat": "EffectiveMovementSpeedMod", "weightMult": profile["clear_weight"]}]
    data = pob.run(build, slot=args.slot, weights=weights)
    if data.get("queryError"):
        raise pob.PobError(data["queryError"])
    filters = wanted_mods(data)
    if not filters:
        raise pob.PobError(f"PoB found no mods worth searching for in {args.slot}")
    # Strictest first: the fewer items qualify, the better they are
    for need in range(min(6, len(filters)), 0, -1):
        query = data["query"] | {"stats": [{"type": "count", "value": {"min": need}, "filters": filters}]}
        found = send(query)
        if len(found["result"]) >= args.limit:
            break
    return found


def cmd_upgrades(args, profile):
    build, league = build_path(args.build), args.league or trade.current_league()
    found = find_items(args, profile, build, league)
    listings = trade.fetch(found, args.limit)
    if not listings:
        return {"link": trade.link(league, found), "total": found.get("total"), "items": []}

    rates = trade.currency_rates(league)
    data = pob.run(build, slot=args.slot, listings=[json.dumps({"result": listings})])
    prices = {e["id"]: e["listing"]["price"] for e in listings}
    sort = {"score": "score_pct", "ehp": "ehp_pct", "value": "score_per_divine"}[args.sort]
    rows = []
    for result in data["results"]:
        price = prices[result["id"]]
        divine = trade.in_divine(price, rates)
        row = judge(result, data, profile)
        row["price"] = f"{price['amount']:g} {price['currency']}"
        if "error" not in row and divine:
            row["score_per_divine"] = row["score_pct"] / divine
            row["ehp_per_divine"] = row["ehp_pct"] / divine
        if not args.table:
            row["text"] = result.get("text")
        rows.append(row)
    rows.sort(key=lambda row: rank_key(row, sort))
    return {"replaces": data["slots"].get(args.slot), "link": trade.link(league, found),
            "total": found.get("total"), "items": rows}


def parse_time(text: str) -> float:
    match = re.fullmatch(r"(\d+):([0-5]\d)", text)
    if not match or not (seconds := int(match[1]) * 60 + int(match[2])):
        raise argparse.ArgumentTypeError("use minutes:seconds, like 3:40")
    return seconds


def cmd_calibrate(args, profile):
    if args.fit:
        if not RUNS.exists():
            raise ValueError("no runs logged yet")
        with open(RUNS, newline="") as f:
            rows = list(csv.DictReader(f))
        runs = []
        for row in rows:
            stats = {k: float(row[k] or 0) for k in clear.USED_STATS}
            parts = clear.estimate(stats, [float(row["monster_life"])] * 100, profile | {"map_tier": int(row["tier"])})["parts"]
            runs.append((parts["packs"], parts["travel"], parts["fixed"], float(row["seconds"])))
        scales = clear.fit(runs)
        text = clear.PROFILE.read_text()
        for key, scale in zip(("packs_per_map", "travel_metres"), scales):
            text = re.sub(rf"(?m)^{key} = \S+( +# assumed)?", f"{key} = {profile[key] * scale:.1f}", text)
        clear.PROFILE.write_text(text)
        errors = [(p * scales[0] + t * scales[1] + f) / real - 1 for p, t, f, real in runs]
        return {"runs": len(runs), "packs_per_map": profile["packs_per_map"] * scales[0],
                "travel_metres": profile["travel_metres"] * scales[1],
                "error_pct_per_run": [round(100 * e, 1) for e in errors],
                "note": "fewer than 5 runs: treat this as rough" if len(runs) < 5 else ""}
    if not (args.build and args.map_time and args.tier):
        raise ValueError("log a run with: poe2 calibrate BUILD --map-time 3:40 --tier 15, or use --fit")
    data = pob.run(build_path(args.build))
    row = {"date": datetime.date.today().isoformat(), "build": Path(args.build).stem, "tier": args.tier,
           "seconds": args.map_time, "notes": args.notes,
           "monster_life": data["monsterLife"][min(64 + args.tier, 100) - 1],
           **{k: data["stats"].get(k) for k in clear.USED_STATS}}
    new = not RUNS.exists()
    with open(RUNS, "a", newline="") as f:
        writer = csv.DictWriter(f, row)
        if new:
            writer.writeheader()
        writer.writerow(row)
    predicted = clear.estimate(data["stats"], data["monsterLife"], profile | {"map_tier": args.tier})["map_seconds"]
    return {"logged": args.map_time, "predicted": predicted}


def cmd_save(args, _profile):
    """Store the PoB code on the clipboard. Never prints what the clipboard held."""
    clip = subprocess.run(["wl-paste", "-n"], capture_output=True, timeout=10).stdout.decode(errors="replace")
    xml = pob.decode(clip)
    path = pob.ROOT / "builds" / f"{args.name}.txt"
    others = [p.stem for p in path.parent.glob("*.txt") if p != path and p.read_text().strip() == clip.strip()]
    if others:
        raise ValueError(f"the clipboard still holds the same build as '{others[0]}': copy again")
    path.parent.mkdir(exist_ok=True)
    path.write_text(clip.strip() + "\n")
    tag = re.search(r"<Build [^>]*>", xml)[0]
    return {"saved": str(path.relative_to(pob.ROOT)),
            **{k: re.search(rf'{k}="([^"]*)"', tag)[1] for k in ("className", "ascendClassName", "level")}}


def build_name(text: str) -> str:
    if not re.fullmatch(r"[\w-]{1,60}", text):
        raise argparse.ArgumentTypeError("use letters, digits, - and _ only")
    return text


def cmd_doctor(_args, _profile):
    def git(*a):
        if not (pob.POB / ".git").exists():
            return ""  # git would fall back to this repo
        return subprocess.run(["git", "-C", str(pob.POB), *a], capture_output=True, text=True, timeout=30).stdout

    # v1.4 and v2 tags are leftovers from the PoE1 repo
    tags = re.findall(r"refs/tags/(v0\.\d+\.\d+)$", git("ls-remote", "--tags", "--refs", "origin"), re.M)
    newest = max(tags, key=lambda t: [int(n) for n in t[1:].split(".")], default="unknown (offline?)")
    report = {"luajit": "ok" if pob.LUAJIT.exists() else "missing: run ./setup.sh",
              "pob": git("describe", "--tags", "--always").strip() or "missing: run ./setup.sh", "newest_pob": newest}
    try:
        report["league"] = trade.current_league()
    except trade.TradeError as e:
        report["league"] = str(e)
    for skill in sorted((pob.ROOT / ".claude/skills").glob("*/SKILL.md")):
        match = re.search(r"Date-checked patch: ([^*\n]+)", skill.read_text())
        if match:
            report[f"skill {skill.parent.name}"] = match[1].strip()
    return report


def main():
    shared = argparse.ArgumentParser(add_help=False)
    shared.add_argument("--table", action="store_true", help="readable table instead of JSON")
    parser = argparse.ArgumentParser(prog="poe2", description="Path of Exile 2 build helper")
    commands = parser.add_subparsers(required=True)

    def command(name, func, text):
        p = commands.add_parser(name, help=text, parents=[shared])
        p.set_defaults(func=func)
        return p

    p = command("calc", cmd_calc, "stats and clear estimate for one or more builds")
    p.add_argument("builds", nargs="+", help="file, or a name in builds/")
    p = command("swap", cmd_swap, "what changes if you equip an item")
    p.add_argument("build")
    p.add_argument("--slot", required=True)
    p.add_argument("--item", required=True, help="item text, a file, or - for stdin")
    p = command("price", cmd_price, "price check an item")
    p.add_argument("item", help="item text, a file, - for stdin, or a currency/unique name")
    p.add_argument("--league")
    p = command("upgrades", cmd_upgrades, "search trade and rank items by what they do for the build")
    p.add_argument("build")
    p.add_argument("--slot", required=True)
    p.add_argument("--budget", type=parse_budget, help="like 5div or 80ex")
    p.add_argument("--limit", type=int, default=20, choices=range(1, 101), metavar="1-100")
    p.add_argument("--query", help="trade query JSON; PoB writes one if omitted")
    p.add_argument("--sort", choices=["score", "ehp", "value"], default="score")
    p.add_argument("--league")
    p = command("calibrate", cmd_calibrate, "log a timed map, or fit the clear model to your runs")
    p.add_argument("build", nargs="?")
    p.add_argument("--map-time", type=parse_time)
    p.add_argument("--tier", type=int, choices=range(1, 17), metavar="1-16")
    p.add_argument("--notes", default="")
    p.add_argument("--fit", action="store_true")
    p = command("save", cmd_save, "save the PoB code on the clipboard to builds/NAME.txt")
    p.add_argument("name", type=build_name)
    command("doctor", cmd_doctor, "check versions")

    args = parser.parse_args()
    try:
        show(args.func(args, clear.load_profile()), args.table)
    except (pob.PobError, trade.TradeError, ValueError) as e:
        sys.exit(f"error: {e}")
