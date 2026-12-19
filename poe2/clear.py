"""Estimate map-clear and boss-kill time from PoB numbers."""
import tomllib
from pathlib import Path

PROFILE = Path(__file__).resolve().parent.parent / "profiles/default.toml"
USED_STATS = ["CombinedDPS", "Speed", "ProjectileCount", "PierceCount", "ForkCountMax", "ChainMax",
              "AreaOfEffectRadiusMetres", "EffectiveMovementSpeedMod", "TotalEHP"]


def load_profile(path=PROFILE) -> dict:
    return tomllib.loads(Path(path).read_text())


def targets_per_use(stats: dict, size: float, radius: float) -> float:
    """Expected different monsters hit by one use of the skill on a full pack."""
    def count(key):
        return float(stats.get(key) or 0)

    fork = count("ForkCountMax")
    # A fork makes two projectiles, and each of them can then chain
    impacts = max(1.0, count("ProjectileCount")) * (
        1 + count("PierceCount") + 2 * fork + count("ChainMax") * (2 if fork else 1))
    area = min(1.0, (count("AreaOfEffectRadiusMetres") / radius) ** 2)
    share = (1 + (size - 1) * area) / size
    # shortcut: impacts land independently, simulate positions if estimates miss real runs
    return size * (1 - (1 - share) ** impacts)


def estimate(stats: dict, monster_life: list, profile: dict) -> dict:
    p = profile
    dps = float(stats.get("CombinedDPS") or 0)
    if dps <= 0:
        raise ValueError("PoB shows no damage for this build's main skill (minion builds are not supported yet)")
    rate = float(stats.get("Speed") or 0) or 1.0
    per_use = dps / rate
    life = monster_life[min(64 + p["map_tier"], len(monster_life)) - 1]
    targets = targets_per_use(stats, p["pack_size"], p["pack_radius"])

    def seconds(life_mult, reach=1.0):
        # Damage beyond one-shot saves no time, so never less than one use
        return max(1.0, life * life_mult / per_use) / reach / rate

    pack = seconds(1, targets / p["pack_size"])
    boss = seconds(p["boss_life"])
    packs_time = p["packs_per_map"] * pack
    travel_time = p["travel_metres"] / (p["base_speed"] * float(stats.get("EffectiveMovementSpeedMod") or 1))
    fixed_time = p["rares_per_map"] * seconds(p["rare_life"]) + boss
    return {
        "map_seconds": packs_time + travel_time + fixed_time,
        "boss_seconds": boss,
        "pack_seconds": pack,
        "targets_per_use": targets,
        # 1.0 or more means one use kills it
        "one_shot": {"normal": per_use / life, "magic": per_use / (life * p["magic_life"]),
                     "rare": per_use / (life * p["rare_life"])},
        "ehp": float(stats.get("TotalEHP") or 0),
        "parts": {"packs": packs_time, "travel": travel_time, "fixed": fixed_time},
    }


def compare(before: dict, after: dict, profile: dict) -> dict:
    """Changes from before to after; positive score is better."""
    w = profile["clear_weight"]
    score = (w * (before["map_seconds"] / after["map_seconds"] - 1)
             + (1 - w) * (before["boss_seconds"] / after["boss_seconds"] - 1))
    ehp = after["ehp"] / before["ehp"] - 1 if before["ehp"] else 0.0
    return {
        "score_pct": 100 * score,
        "map_seconds": after["map_seconds"] - before["map_seconds"],
        "boss_seconds": after["boss_seconds"] - before["boss_seconds"],
        "ehp_pct": 100 * ehp,
        "too_fragile": ehp < -profile["max_ehp_loss"],
    }


def fit(runs: list[tuple[float, float, float, float]]) -> tuple[float, float]:
    """Scale factors for (packs, travel) from runs of (packs, travel, fixed, real) seconds.

    Runs on one build can't separate the two, so both are pulled gently towards 1.
    """
    pull = 0.01 * sum(p * p + t * t for p, t, _, _ in runs)
    a = sum(p * p for p, *_ in runs) + pull
    d = sum(t * t for _, t, *_ in runs) + pull
    b = sum(p * t for p, t, *_ in runs)
    x = sum(p * (real - f) for p, _, f, real in runs) + pull
    y = sum(t * (real - f) for _, t, f, real in runs) + pull
    det = a * d - b * b
    return max(0.1, (x * d - b * y) / det), max(0.1, (a * y - b * x) / det)
