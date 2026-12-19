import json
import re
import tempfile
import unittest
from pathlib import Path

from poe2 import clear, cli, pob, trade

BUILD = Path(__file__).parent / "fixtures/jonathan.txt"
PROFILE = dict(map_tier=1, clear_weight=0.7, max_ehp_loss=0.05, packs_per_map=10, travel_metres=370,
               pack_size=8, pack_radius=3.0, rares_per_map=0, base_speed=3.7, magic_life=2, rare_life=8, boss_life=10)
LIFE = [100] * 100


def stats(**changes):
    return dict(CombinedDPS=200, Speed=2, EffectiveMovementSpeedMod=1, TotalEHP=1000) | changes


class Pob(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        xml = pob.decode(BUILD.read_text())
        cls.saved = dict(re.findall(r'<PlayerStat stat="(\w+)" value="([^"]+)"', xml)
                         or [(s, v) for v, s in re.findall(r'<PlayerStat value="([^"]+)" stat="(\w+)"', xml)])
        boots = re.search(r'<Item id="1">(.*?)<ModRange', xml, re.S)[1].strip()
        faster = boots.replace("20% increased Movement", "35% increased Movement")
        cls.data = pob.run(BUILD, slot="Boots", items=[boots, faster, "Rarity: RARE\nX\nNo Such Base"])

    def test_matches_stats_saved_in_build(self):
        checked = 0
        for name, value in self.saved.items():
            ours = self.data["stats"].get(name)
            if isinstance(ours, (int, float)) and not isinstance(ours, bool):
                self.assertAlmostEqual(ours, float(value), delta=max(0.001, abs(float(value)) * 0.001), msg=name)
                checked += 1
        self.assertGreater(checked, 100)

    def test_swaps(self):
        same, faster, bad = self.data["results"]
        self.assertEqual(same["stats"], self.data["before"])
        self.assertGreater(faster["stats"]["EffectiveMovementSpeedMod"], self.data["before"]["EffectiveMovementSpeedMod"])
        self.assertIn("base type", bad["error"])

    def test_rejects_junk(self):
        for junk in ("hello", "", "eNrtabc"):
            with self.assertRaises(pob.PobError):
                pob.decode(junk)


class Clear(unittest.TestCase):
    def test_single_target_one_shot(self):
        # 100 damage per use one-shots 100 life: 8 monsters, 2 uses/s = 4s a pack; 370m at 3.7m/s = 100s; boss 10 uses = 5s
        result = clear.estimate(stats(), LIFE, PROFILE)
        self.assertAlmostEqual(result["pack_seconds"], 4)
        self.assertAlmostEqual(result["boss_seconds"], 5)
        self.assertAlmostEqual(result["map_seconds"], 145)
        self.assertAlmostEqual(result["one_shot"]["normal"], 1)

    def test_not_one_shot_takes_longer_and_overkill_does_not_help(self):
        pack = lambda **s: clear.estimate(stats(**s), LIFE, PROFILE)["pack_seconds"]
        self.assertAlmostEqual(pack(CombinedDPS=100), 8)
        self.assertAlmostEqual(pack(CombinedDPS=2000), 4)

    def test_area_covering_pack_hits_everything(self):
        self.assertAlmostEqual(clear.targets_per_use(stats(AreaOfEffectRadiusMetres=3), 8, 3), 8)

    def test_fork_is_three_impacts(self):
        # 8 * (1 - (7/8)^3)
        self.assertAlmostEqual(clear.targets_per_use(stats(ForkCountMax=1), 8, 3), 2.640625)

    def test_no_damage_is_an_error(self):
        with self.assertRaises(ValueError):
            clear.estimate(stats(CombinedDPS=0), LIFE, PROFILE)

    def test_ehp_floor(self):
        base, weak = (clear.estimate(stats(TotalEHP=e), LIFE, PROFILE) for e in (1000, 900))
        self.assertTrue(clear.compare(base, weak, PROFILE)["too_fragile"])
        self.assertFalse(clear.compare(base, base, PROFILE)["too_fragile"])

    def test_fit_recovers_scales(self):
        runs = [(p, t, 5, 2 * p + 0.5 * t + 5) for p, t in ((10, 100), (100, 10), (50, 50))]
        packs, travel = clear.fit(runs)
        self.assertAlmostEqual(packs, 2, delta=0.1)
        self.assertAlmostEqual(travel, 0.5, delta=0.1)

    def test_fit_with_identical_runs_still_predicts_them(self):
        packs, travel = clear.fit([(40, 200, 10, 370)] * 5)
        self.assertAlmostEqual(packs * 40 + travel * 200 + 10, 370, delta=10)


class Limiter(unittest.TestCase):
    OK = {"X-Rate-Limit-Rules": "Ip", "X-Rate-Limit-Ip": "3:10:60", "X-Rate-Limit-Ip-State": "1:10:0"}

    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)
        self.now, self.slept = 1000.0, []

    def limiter(self):
        def sleep(s):
            self.slept.append(s)
            self.now += s
        return trade.RateLimiter(Path(self.dir.name, "r.json"), lambda: self.now, sleep)

    def test_waits_before_limit_even_across_commands(self):
        for used in (1, 2, 3):
            self.limiter().request("search", lambda: (200, self.OK | {"X-Rate-Limit-Ip-State": f"{min(used, 2)}:10:0"}, "{}"))
        self.assertEqual(self.slept, [11])  # 3 allowed, 1 kept spare, so the third waits out the window

    def test_counts_hits_from_elsewhere(self):
        self.limiter().request("search", lambda: (200, self.OK | {"X-Rate-Limit-Ip-State": "3:10:0"}, "{}"))
        self.limiter().request("search", lambda: (200, self.OK, "{}"))
        self.assertEqual(self.slept, [11])

    def test_429_stops_and_blocks_next_call(self):
        sent = []
        with self.assertRaises(trade.TradeError):
            self.limiter().request("search", lambda: (429, {"Retry-After": "300"}, ""))
        with self.assertRaisesRegex(trade.TradeError, "300s"):
            self.limiter().request("search", lambda: sent.append(1))
        self.assertEqual(sent, [])


class Price(unittest.TestCase):
    ITEM = """Item Class: Boots
Rarity: Rare
Chimeric Hoof
Lizardscale Boots
--------
Evasion Rating: 206
--------
Item Level: 53
--------
+18% to Cold Resistance (rune)
--------
20% increased Movement Speed
+60 to maximum Mana
Made up mod 5"""

    def test_item_to_filters(self):
        entry = lambda id, text: {"id": id, "text": text, "type": "explicit"}
        index = trade.stat_index([{"entries": [entry("explicit.ms", "#% increased [MoveSpeed|Movement Speed]"),
                                               entry("explicit.mana", "+# to maximum Mana")]}])
        item = trade.parse_item(self.ITEM)
        self.assertEqual((item["name"], item["base"], item["class"]), ("Chimeric Hoof", "Lizardscale Boots", "Boots"))
        filters, unmatched = trade.stat_filters(item, index)
        self.assertEqual(filters, [{"id": "explicit.ms", "value": {"min": 18.0}}, {"id": "explicit.mana", "value": {"min": 54.0}}])
        self.assertEqual(unmatched, ["Made up mod 5"])


class Ranking(unittest.TestCase):
    def test_wanted_mods_need_half_of_best_roll(self):
        data = {"query": {"stats": [{"filters": [{"id": i} for i in ("a", "implicit", *"bcdefghijk")]}]},
                "bestRolls": {i: 30 for i in "abcdefghijk"}}
        mods = cli.wanted_mods(data)
        self.assertEqual(mods[0], {"id": "a", "value": {"min": 15.0}})
        self.assertEqual([m["id"] for m in mods], list("abcdefgh"))

    def test_fragile_unwearable_and_broken_items_sink(self):
        rows = [{"error": "x"}, {"score_pct": 9, "notes": "costs too much EHP"}, {"score_pct": 8, "notes": "needs 90 Str, you have 59"},
                {"score_pct": 1, "notes": ""}, {"score_pct": 2, "notes": ""}]
        order = sorted(rows, key=lambda r: cli.rank_key(r, "score_pct"))
        self.assertEqual([r.get("score_pct") for r in order], [2, 1, 9, 8, None])


if __name__ == "__main__":
    unittest.main()
