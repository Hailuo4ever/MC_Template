import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.config import DEFAULT_OUTPUT, PROJECT_ROOT
from src.worldgen import WorldSpec, generate_world, verify_generated_map
from src.worldgen.anvil_exporter import pack_values, unpack_values


class PackingTests(unittest.TestCase):
    def test_non_spanning_layout(self):
        for bits in range(4, 10):
            count = 256 if bits == 9 else 4096
            values = (np.arange(count) * 13 + 7) % (1 << bits)
            words = pack_values(values, bits)
            stride = 64 // bits
            expected = [sum(int(v) << (j * bits) for j, v in enumerate(values[i:i+stride]))
                        for i in range(0, count, stride)]
            self.assertEqual(np.array(words, dtype=np.int64).view(np.uint64).tolist(), expected)
            np.testing.assert_array_equal(unpack_values(words, count, bits), values)


@unittest.skipUnless((DEFAULT_OUTPUT / "worldgen_templates.json").exists(), "requires the template library")
class PipelineTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def cli(self, *args, ok=True):
        proc = subprocess.run([sys.executable, "main.py", *map(str, args)], cwd=PROJECT_ROOT,
                              capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0 if ok else 1, proc.stderr)
        if ok:
            return json.loads(proc.stdout)
        self.assertEqual(proc.stdout, "")
        return proc.stderr

    def test_cli_replay_and_verify(self):
        spec = self.root / "request.json"
        first, second = self.root / "one", self.root / "two"
        spec.write_text(json.dumps(dict(seed=90, output_dir=str(first), topology="plaza_hub",
                                        building_count=3, quota={"house": 1, "windmill": 1})), encoding="utf-8")
        args = ["generate", "--spec", spec, "--json-stdout", "--seed", "42"]
        receipt = self.cli(*args)
        self.assertEqual(receipt["seed"], 42)
        self.assertEqual(Path(receipt["output_dir"]), first)
        manifest = json.loads((first / "manifest.json").read_bytes())
        self.assertEqual(manifest["world"]["district_layout"], WorldSpec(first, seed=42).district_layout)
        self.assertEqual(self.cli("verify-map", "--map-dir", first, "--json-stdout")["status"], "ok")
        self.cli(*args, "--output-dir", second)
        self.assertEqual((first / "manifest.json").read_bytes(), (second / "manifest.json").read_bytes())
        with np.load(first / "voxels.npz") as a, np.load(second / "voxels.npz") as b:
            for key in a.files:
                np.testing.assert_array_equal(a[key], b[key])
            changed = dict(a)
        for region in (first / "world" / "region").glob("*.mca"):
            self.assertEqual(region.read_bytes(), (second / region.relative_to(first)).read_bytes())
        changed["grid"][0, 0, 0] = 0
        np.savez_compressed(second / "voxels.npz", **changed)
        with self.assertRaisesRegex(ValueError, "voxel mismatch"):
            verify_generated_map(second)

    def test_center_and_single_district_manifests(self):
        for name, quota in (("mixed", {"house": 1, "windmill": 1}), ("single", {"house": 2})):
            with self.subTest(name=name):
                folder = self.root / name
                self.cli("generate", "--output-dir", folder, "--seed", "42", "--topology", "plaza_grid",
                         "--building-count", "2", "--quota", json.dumps(quota),
                         "--district-layout", "urban_center", "--json-stdout")
                world = json.loads((folder / "manifest.json").read_bytes())["world"]
                if name == "mixed":
                    self.assertEqual(world["district_layout"], "urban_center")
                else:
                    self.assertNotIn("district_layout", world)
                self.assertEqual(verify_generated_map(folder)["status"], "ok")

    def test_district_verification_and_legacy_maps(self):
        folder = self.root / "districts"
        self.cli("generate", "--output-dir", folder, "--seed", "42", "--topology", "plaza_grid",
                 "--building-count", "5", "--quota", '{"house":1,"hospital":1}',
                 "--district-layout", "rural_west", "--json-stdout")
        path = folder / "manifest.json"
        manifest = json.loads(path.read_bytes())
        self.assertEqual(manifest["world"]["district_layout"], "rural_west")
        manifest["world"]["district_layout"] = "rural_east"
        path.write_text(json.dumps(manifest), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "district"):
            verify_generated_map(folder)
        del manifest["world"]["district_layout"]
        path.write_text(json.dumps(manifest), encoding="utf-8")
        self.assertEqual(verify_generated_map(folder)["status"], "ok")
        village = next(b for b in manifest["buildings"] if b["district"] == "rural")
        village["district"] = "urban"
        path.write_text(json.dumps(manifest), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "incorrect district"):
            verify_generated_map(folder)
        for b in manifest["buildings"]:
            del b["district"]
        path.write_text(json.dumps(manifest), encoding="utf-8")
        self.assertEqual(verify_generated_map(folder)["status"], "ok")

    def test_atomic_rollback(self):
        target = self.root / "map"
        target.mkdir()
        marker = target / "keep"
        marker.write_bytes(b"original")
        args = ["generate", "--output-dir", target, "--json-stdout"]
        self.cli(*args, ok=False)
        self.cli(*args, "--quota", '{"unknown": 1}', "--overwrite", ok=False)
        rename = os.replace

        def fail_publish(source, dest):
            if Path(source).name == "map" and dest == target:
                raise OSError("simulated publication failure")
            return rename(source, dest)

        with patch("src.worldgen.os.replace", side_effect=fail_publish):
            with self.assertRaisesRegex(OSError, "publication failure"):
                generate_world(WorldSpec(target, seed=12, building_count=1, overwrite=True))
        self.assertEqual(marker.read_bytes(), b"original")
        self.assertEqual(list(self.root.iterdir()), [target])
