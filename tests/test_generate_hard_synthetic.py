import hashlib, json, random, sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import generate_hard_synthetic as g

class TestGenerator(unittest.TestCase):
    def test_font_fallback_never_crashes(self):
        font = g._font(24, random.Random(1), font_paths=["/nonexistent/font.ttf"])
        self.assertIsNotNone(font)

    def test_splits_are_deterministic_and_complete(self):
        names = [f"plate_{i:06d}" for i in range(100)]
        a, b = g.make_splits(names, seed=7), g.make_splits(names, seed=7)
        self.assertEqual(a, b)
        self.assertEqual({k: len(v) for k, v in a.items()},
                         {"train": 80, "val": 10, "test": 10})
        self.assertEqual(sorted(a["train"] + a["val"] + a["test"]), names)

    def test_generate_dataset_manifest_and_checksums(self):
        with tempfile.TemporaryDirectory() as tmp:
            m = g.generate_dataset(10, tmp, seed=123)
            self.assertEqual(m["seed"], 123)
            self.assertEqual(m["count"], 10)
            self.assertEqual(sum(m["split_counts"].values()), 10)
            on_disk = json.loads((Path(tmp) / "manifest.json").read_text())
            self.assertEqual(on_disk["version"], g.DATASET_VERSION)
            for entry in m["files"]:
                data = (Path(tmp) / entry["image"]).read_bytes()
                self.assertEqual(hashlib.sha256(data).hexdigest(),
                                 entry["image_sha256"])
                for line in (Path(tmp) / entry["label"]).read_text().splitlines():
                    cls, cx, cy, w, h = line.split()
                    self.assertIn(int(cls), range(37))
                    for v in (cx, cy, w, h):
                        self.assertTrue(0.0 <= float(v) <= 1.0)
            for split in ("train", "val", "test"):
                self.assertTrue((Path(tmp) / f"{split}.txt").exists())

    def test_same_seed_reproduces_labels(self):
        with tempfile.TemporaryDirectory() as a, tempfile.TemporaryDirectory() as b:
            ma = g.generate_dataset(5, a, seed=99)
            mb = g.generate_dataset(5, b, seed=99)
            self.assertEqual([f["label_sha256"] for f in ma["files"]],
                             [f["label_sha256"] for f in mb["files"]])

if __name__ == "__main__":
    unittest.main()
