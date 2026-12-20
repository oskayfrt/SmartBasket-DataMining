import json
import unittest
from pathlib import Path
import numpy as np
from models import build, predict, sample


class ModelTests(unittest.TestCase):
    def test_three_classes(self):
        x = np.repeat(np.arange(3), 40).reshape(-1, 1)
        for name in ("ID3", "C4.5", "Twoing", "Gini"):
            tree = build(x, x[:, 0], name)
            self.assertEqual([predict(tree, [n]) for n in range(3)], [0, 1, 2])

    def test_target_separation(self):
        s = np.array([[1, 3, 10, n] for n in (7, 8, 12, 13)])
        x, y, _ = sample(s, 3)
        self.assertEqual(y.tolist(), [0, 1, 1, 2])
        self.assertTrue((x == x[0]).all())

    def test_published_predictions(self):
        data = json.loads(Path("models.json").read_text(encoding="utf8"))
        y = np.array(data["truth"])
        self.assertEqual(len(data["scores"]), 7)
        for result in data["scores"].values():
            self.assertAlmostEqual(np.mean(y == result["pred"]), result["acc"])
            self.assertEqual(np.sum(result["matrix"]), len(y))
        for result in data["groups"].values():
            self.assertEqual(len(result["labels"]), len(y))
            self.assertEqual(len(set(result["labels"])), 4)
