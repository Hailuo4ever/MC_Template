"""Contracts for the distributed Java 1.16.5 structure collection."""

import json
from pathlib import Path
import random
import sys
import unittest
from collections import Counter, defaultdict

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.classifier import is_retained_vanilla
from src.config import DEFAULT_CUSTOM_STRUCTURES, DEFAULT_OUTPUT
from src.worldgen.block_registry import blocks_motion
from src.worldgen.canvas import build_canvas
from src.worldgen.layout import layout
from src.worldgen.rotator import parse_block_state, read_template
from src.worldgen.sampler import sample
from src.worldgen.spec import WorldSpec
from tools.structure_forge.catalog import models
from tools.structure_forge.normalize_nbt import normalize
from tools.structure_forge.primitives import Canvas, Model, state
from tools.structure_forge.priority import models as priority_models


FLOWERS_AND_GRASS = {
    "dandelion", "poppy", "blue_orchid", "allium", "azure_bluet", "red_tulip",
    "orange_tulip", "white_tulip", "pink_tulip", "oxeye_daisy", "cornflower",
    "lily_of_the_valley", "wither_rose", "sunflower", "lilac", "peony", "rose_bush",
    "grass", "tall_grass", "fern", "large_fern",
}
DIRT = {"dirt", "coarse_dirt", "grass_block", "podzol"}
PLANT_SUPPORT = DIRT | {"farmland"}
# The other substrates are listed in the 1.16.5 bamboo_plantable_on block tag.
BAMBOO_SUPPORT = DIRT | {"sand", "red_sand", "gravel", "mycelium", "bamboo", "bamboo_sapling"}
BLOCK_ENTITIES = {
    "bell", "barrel", "furnace", "blast_furnace", "smoker", "campfire", "brewing_stand",
    "daylight_detector", "soul_campfire", "lectern", "chest", "trapped_chest", "hopper",
    "dispenser", "dropper",
}


def connection_group(name):
    if name.endswith("_fence"):
        return "nether" if name == "nether_brick_fence" else "wood"
    if (name in {"iron_bars", "glass_pane"} or name.endswith("_stained_glass_pane")
            or name.endswith("_wall")):
        return "pane_or_wall"
    return None


def index(filename):
    return {r["template_id"]: r for r in json.loads((DEFAULT_OUTPUT / filename).read_bytes())}


class CustomTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.full = index("templates.json")
        cls.candidates = index("worldgen_templates.json")

    def test_consistent_record_keys(self):
        self.assertEqual(len({frozenset(r) for r in self.full.values()}), 1)
        self.assertEqual(len({frozenset(r) for r in self.candidates.values()}), 1)
        self.assertTrue({"name_en", "building_ref", "min_surface_y"}.isdisjoint(next(iter(self.full.values()))))
        self.assertTrue({"name_en", "building_ref"} <= next(iter(self.candidates.values())).keys())
        for row in self.full.values():
            if row["subcategory"] == "inline_underpass":
                self.assertIn("requires_surface_y_ge_10", row["selection_reasons"])

    def test_connection_rules(self):
        # Exercise gate axes and material combinations absent from the current pack.
        def center(block, north="air", east="air", south="air", west="air", above="air"):
            c = Canvas(Model("prop", "test", "plains", "sample", (3, 3, 3), 0, None, prop=True))
            c.set(1, 1, 1, block)
            c.set(1, 1, 0, north)
            c.set(2, 1, 1, east)
            c.set(1, 1, 2, south)
            c.set(0, 1, 1, west)
            c.set(1, 2, 1, above)
            normalize(c)
            return parse_block_state(state(c.blocks[1, 1, 1]))[1]

        gate = "spruce_fence_gate[facing=north]"
        self.assertEqual(center("oak_fence", gate, gate, "birch_fence", "nether_brick_fence"),
                         dict(north="false", east="true", south="true", west="false"))
        self.assertEqual(center("nether_brick_fence", "nether_brick_fence", "oak_fence",
                                "oak_fence_gate[facing=east]", "stone"),
                         dict(north="true", east="false", south="true", west="true"))
        self.assertEqual(center("iron_bars[west=true]", "white_stained_glass_pane", "glass", gate),
                         dict(north="true", east="true", south="false", west="true"))
        self.assertEqual(center("glass_pane", "red_stained_glass", "iron_bars", "stone_brick_wall", "rail"),
                         dict(north="true", east="true", south="true", west="false"))
        wall = "stone_brick_wall[north=tall]"
        straight = center(wall, south="iron_bars")
        self.assertEqual(straight, dict(north="tall", east="none", south="low", west="none", up="false"))
        self.assertEqual(center(wall, south="iron_bars", above="lantern")["up"], "true")
        self.assertEqual(center(wall, east=gate)["up"], "true")
        for partial in ("oak_stairs", "stone_slab", "oak_trapdoor", "oak_door", "water",
                        "lantern", "rail", "bamboo", "glass_pane", "iron_bars", "stone_brick_wall"):
            self.assertEqual(center("oak_fence", north=partial)["north"], "false", partial)

    def test_pack(self):
        vanilla = [r for key, r in self.full.items() if key.startswith("minecraft:")]
        self.assertEqual(len(vanilla), 184)
        self.assertTrue(all(map(is_retained_vanilla, vanilla)))
        root = DEFAULT_OUTPUT / "structures/minecraft"
        self.assertEqual(len(list(root.rglob("*.nbt"))), 184)
        self.assertFalse(any(not any(d.iterdir()) for d in root.rglob("*") if d.is_dir()))
        families = Counter(m.subcategory for m in priority_models())
        self.assertEqual(len(families), 20)
        self.assertEqual(set(families.values()), {3})
        self.assertGreaterEqual(sum(r["worldgen_tier"] == "prop" for r in self.candidates.values()), 60)
        custom = {tid for tid in self.full if tid.startswith("mcvln:")}
        self.assertEqual(len(custom), 258)
        self.assertEqual(custom, {"mcvln:" + m.path[:-4] for m in models()})

    def _assert_block_rules(self, root):
        # Check the placed state, including a support or connection hidden by a bottom jigsaw.
        palette = [(str(tag["Name"]), tag.get("Properties", {})) for tag in root["palette"]]
        cells = {}
        for row in root["blocks"]:
            name, props = palette[row["state"]]
            if name == "minecraft:air":
                continue
            pos = tuple(map(int, row["pos"]))
            tag = row.get("nbt", {})
            if name == "minecraft:jigsaw":
                name, props = parse_block_state(str(tag["final_state"]))
            elif name.removeprefix("minecraft:") in BLOCK_ENTITIES:
                self.assertEqual(tag, {"id": name}, f"{pos}: block entity for {name}")
            short = name.removeprefix("minecraft:")
            cells[pos] = short, props

        for (x, y, z), (name, props) in cells.items():
            if (name in FLOWERS_AND_GRASS or name == "bamboo") and props.get("half") != "upper":
                below = cells.get((x, y-1, z), ("air", {}))[0]
                allowed = BAMBOO_SUPPORT if name == "bamboo" else PLANT_SUPPORT
                self.assertIn(below, allowed, f"{name} at {(x, y, z)} above {below}")
            group = connection_group(name)
            if group is None:
                continue
            # Each horizontal edge needs checking once, in both directions.
            for other, forward, reverse in (((x+1, y, z), "east", "west"),
                                            ((x, y, z+1), "south", "north")):
                neighbor, adjacent = cells.get(other, ("air", {}))
                if connection_group(neighbor) == group:
                    for kind, pos, state, direction in ((name, (x, y, z), props, forward),
                                                        (neighbor, other, adjacent, reverse)):
                        allowed = {"low", "tall"} if kind.endswith("_wall") else {"true"}
                        self.assertIn(state.get(direction), allowed, f"{kind} at {pos}: {direction}")

    def test_source_geometry_and_placement(self):
        # Compare occupied coordinates, never material names or palette numbers.
        shapes = defaultdict(set)
        for model in models():
            tid = "mcvln:" + model.path[:-4]
            with self.subTest(tid=tid):
                r = self.full[tid]
                src = DEFAULT_CUSTOM_STRUCTURES / "data/mcvln/structures" / model.path
                self.assertEqual(src.read_bytes(), (DEFAULT_OUTPUT / r["structure_path"]).read_bytes())
                root = read_template(src)
                self.assertEqual(root["DataVersion"], 2586)
                self.assertNotIn("BuilderMCP", root)
                self.assertFalse(root["entities"])
                self.assertEqual(list(model.size), r["size"])
                sx, sy, sz = r["size"]
                self.assertLessEqual(max(sx, sz), 32)
                self.assertLessEqual(sy, 40)
                if model.prop:
                    self.assertLessEqual(max(sx, sz), 11 if model.subcategory == "vehicle" else 9)
                    self.assertLessEqual(sy, 12)
                if model.category == "nature":
                    self.assertTrue(11 <= min(sx, sz) <= max(sx, sz) <= 24)
                names = []
                for tag in root["palette"]:
                    blocks_motion(str(tag["Name"]), tag.get("Properties", {}))
                    names.append(str(tag["Name"]))
                for j in r["jigsaws"]:
                    blocks_motion(*parse_block_state(j["final_state"]))
                self._assert_block_rules(root)
                occupied = frozenset(tuple(map(int, b["pos"])) for b in root["blocks"]
                                     if names[b["state"]] not in {"minecraft:air", "minecraft:jigsaw"})
                family = model.category, model.subcategory
                self.assertFalse(occupied in shapes[family], f"material-only variant: {tid}")
                shapes[family].add(occupied)
                if model.inline:
                    self.assertNotIn(tid, self.candidates)
                    self.assertFalse(r["standalone_candidate"])
                    self.assertTrue({"north_up", "south_up"} <= {j["orientation"] for j in r["jigsaws"]})
                    continue
                row = self.candidates[tid]
                self.assertEqual(row["placement_ground_y"], model.ground)
                self.assertIn(model.ground, range(4))
                self.assertNotIn("igloo", row["keywords"])
                self.assertNotIn("house", row["keywords"])
                self.assertTrue(row["building_ref"].startswith("the "))
                anchor, = r["jigsaws"]
                if model.prop:
                    self.assertEqual(anchor["name"], "minecraft:bottom")
                    self.assertEqual(row["worldgen_tier"], "prop")
                else:
                    self.assertEqual(anchor["name"], "minecraft:building_entrance")
                    self.assertEqual(anchor["orientation"], "south_up")
                    self.assertEqual(anchor["pos"][1:], [model.ground, sz-1])
                    self.assertEqual(anchor["final_state"], "minecraft:air")
                    self.assertTrue(any(e["role"] in ("street_connection", "street_entrance")
                                        and e["outdoor_facing"] == "south" for e in r["entrances"]))

    def test_dense_plaza_approaches(self):
        spec = WorldSpec(output_dir="unused", seed=42, building_count=60, topology="plaza_grid",
                         theme="single_style", style="plains",
                         quota=dict(windmill=2, hospital=1, school=1, fire_station=1,
                                    supermarket=1, gas_station=1, pavilion=2, clock_tower=1))
        rng = random.Random(spec.seed)
        records = list(self.candidates.values())
        topology, _, picks = sample(spec, records, rng)
        buildings, roads, _ = layout(spec, topology, picks, rng)
        self.assertEqual(sum(b["worldgen_tier"] != "prop" for b in buildings), 60)
        canvas = build_canvas(spec, buildings, roads, records)
        for b in buildings:
            row = self.candidates[b["template_id"]]
            self.assertEqual(b["building_ref"], row["building_ref"])
            self.assertEqual(b["name_en"], row["name_en"])
            entry = next(e for e in b["entrances"] if e["is_primary"])
            x, y, z = (v-o for v, o in zip(entry["approach_world_pos"], canvas.origin))
            self.assertEqual([canvas.palette[i] for i in canvas.grid[x, y-1:y+2, z]],
                             [spec.road_block, "minecraft:air", "minecraft:air"], b["template_id"])

    def test_pruned_themes(self):
        for theme in ("frontier_abandoned", "landmark_expedition"):
            spec = WorldSpec(output_dir="unused", theme=theme, quota={"watchtower": 1})
            _, _, picks = sample(spec, self.candidates.values(), random.Random(42))
            self.assertEqual(sum(not p.prop for p in picks), spec.building_count)
