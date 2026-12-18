import json
from pathlib import Path
import random
import sys
import unittest
from itertools import combinations, product

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.config import DEFAULT_OUTPUT
from src.worldgen.geometry import overlaps
from src.worldgen.layout import layout
from src.worldgen.sampler import sample
from src.worldgen.spec import DISTRICT_LAYOUTS, TOPOLOGIES, WorldSpec


@unittest.skipUnless((DEFAULT_OUTPUT / "worldgen_templates.json").exists(), "requires a template index")
class LayoutTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.records = json.loads((DEFAULT_OUTPUT / "worldgen_templates.json").read_text(encoding="utf-8"))

    def draw(self, **opts):
        spec = WorldSpec(output_dir="unused", **opts)
        rng = random.Random(spec.seed)
        topology, _, picks = sample(spec, self.records, rng)
        return layout(spec, topology, picks, rng)

    def test_quota(self):
        quota = {"house": 5, "library": 1, "smith": 1, "watchtower": 1, "windmill": 1}
        buildings, _, _ = self.draw(seed=12, building_count=1, quota=quota, theme="single_style")
        for key, count in quota.items():
            matched = [b for b in buildings if key in b["keywords"]]
            self.assertEqual(len(matched), count)
            if key == "house":
                self.assertTrue(all(b["subcategory"] == "house" for b in matched))
        buildings, _, _ = self.draw(seed=34, building_count=3, quota={"igloo": 3}, topology="crossroads")
        self.assertEqual(len({b["rotation"] for b in buildings if "igloo" in b["keywords"]}), 3)
        with self.assertRaisesRegex(ValueError, "missing-keyword"):
            self.draw(seed=1, quota={"missing-keyword": 1})

    def test_seeded_district_layout(self):
        modes = {WorldSpec(output_dir="unused", seed=i).district_layout for i in range(100)}
        self.assertEqual(modes, set(DISTRICT_LAYOUTS))
        self.assertEqual(modes, {"rural_west", "rural_east", "rural_north", "rural_south",
                                 "rural_center", "urban_center"})
        with self.assertRaisesRegex(ValueError, "district_layout"):
            WorldSpec(output_dir="unused", district_layout="diagonal")
        opts = dict(seed=42, building_count=6, quota={"house": 2, "windmill": 2})
        chosen = WorldSpec(output_dir="unused", **opts).district_layout
        self.assertEqual(self.draw(**opts), self.draw(**opts, district_layout=chosen))

    def assert_district_clearance(self, buildings, mode):
        regions = {"rural": [], "urban": []}
        for b in buildings:
            expected = "urban" if b["template_id"].startswith("mcvln:") else "rural"
            self.assertEqual(b["district"], expected)
            regions[expected].append(b["footprint_xz"])
        rural, urban = regions["rural"], regions["urban"]
        if mode.endswith("_center"):
            inner, outer = (rural, urban) if mode == "rural_center" else (urban, rural)

            # A box can straddle either axis, so its nearest point need not be a corner.
            def nearest_radius(box):
                xmin, zmin = box["min"]
                xmax, zmax = box["max"]
                return max(0, xmin, zmin, -xmax, -zmax)

            farthest = max(abs(v) for box in inner for v in box["min"] + box["max"])
            nearest = min(map(nearest_radius, outer))
            self.assertGreaterEqual(nearest - farthest, 8)
        else:
            axis = 0 if mode in ("rural_west", "rural_east") else 1
            low, high = (rural, urban) if mode in ("rural_west", "rural_north") else (urban, rural)
            self.assertGreaterEqual(min(b["min"][axis] for b in high) - max(b["max"][axis] for b in low), 8)

    def test_separate_districts(self):
        # Include explicit props, the village center and an urban landmark.
        quota = {"town_center": 1, "house": 2, "clock_tower": 1, "windmill": 2,
                 "decoration": 1, "park_bench": 1}
        for topology, mode in product((*TOPOLOGIES, "auto"), DISTRICT_LAYOUTS):
            with self.subTest(topology=topology, district_layout=mode):
                buildings, roads, spawn = self.draw(seed=42, topology=topology, building_count=24,
                                                    style="plains", theme="mixed_style", quota=quota,
                                                    district_layout=mode)
                self.assert_district_clearance(buildings, mode)
                graph = {tuple(n["world_pos"]): set() for n in roads["nodes"]}
                for segment in roads["segments"]:
                    a, b = map(tuple, segment["centerline"])
                    graph[a].add(b)
                    graph[b].add(a)
                todo, reached = [tuple(spawn)], set()
                while todo:
                    point = todo.pop()
                    if point not in reached:
                        reached.add(point)
                        todo.extend(graph[point] - reached)
                self.assertEqual(reached, set(graph))

    def test_single_district_props(self):
        for key, zone in (("house", "rural"), ("windmill", "urban")):
            with self.subTest(key=key):
                buildings, _, _ = self.draw(seed=42, building_count=3, topology="plaza_grid",
                                            style="plains", theme="single_style", quota={key: 3})
                self.assertEqual({b["district"] for b in buildings}, {zone})
                self.assertTrue(any(b["worldgen_tier"] == "prop" for b in buildings))

    def test_topologies(self):
        for seed in (17, 20261210):
            for topology in TOPOLOGIES:
                for count in (1, 8, 20, 35):
                    with self.subTest(seed=seed, topology=topology, count=count):
                        buildings, roads, _ = self.draw(seed=seed, topology=topology, building_count=count)
                        segments = {s["segment_id"]: s for s in roads["segments"]}
                        for a, b in combinations(buildings, 2):
                            gap = 2 if "prop" in (a["worldgen_tier"], b["worldgen_tier"]) else 4
                            self.assertFalse(overlaps(a["footprint_xz"], b["footprint_xz"], gap))
                        for b in buildings:
                            self.assertFalse(any(overlaps(b["footprint_xz"], s["bbox_xz"]) for s in segments.values()))
                            e = next(e for e in b["entrances"] if e["is_primary"])
                            junction, end = segments[e["connected_road_segment_id"]]["centerline"]
                            self.assertEqual(e["approach_world_pos"], end)
                            dx, dz = junction[0]-end[0], junction[2]-end[2]
                            facing = "east" if dx > 0 else "west" if dx < 0 else "south" if dz > 0 else "north"
                            self.assertEqual(facing, e["outdoor_facing"])
