import json
import unittest
from pathlib import Path
import numpy as np
from demand import growth, direction, features, scenario


class DemandTests(unittest.TestCase):
    def test_trend(self):
        self.assertEqual(growth([10, 20, 15]), 1)
        self.assertEqual(growth([10, 20, 30]), 1.35)
        self.assertAlmostEqual(growth([100, 110, 121]), 1.1)
        self.assertEqual(direction(np.array([.79, .8, 1.2, 1.21])).tolist(), [0, 1, 1, 2])

    def test_feature_cutoff(self):
        sales = np.array([[12, 15, 18, 20], [7, 9, 10, 0], [10, 15, 9, 7]])
        def inputs():
            a = np.ones(3)
            _, x, mask, factor = features(sales[:, :3], a, a, a)
            self.assertEqual(mask.tolist(), [True, True, False])
            return scenario(x, factor)
        before = inputs()
        sales[:, 3] = 10000
        np.testing.assert_equal(before, inputs())

    def test_published_comparison(self):
        db = json.loads(Path("models.json").read_text(encoding="utf8"))
        self.assertEqual(len(db["history"]), 5)
        for model in ["XGBoost", "Random Forest"]:
            score = db["scores"][model]
            row = db["history"]["2011-11"]
            self.assertEqual(row["size"], 1486)
            self.assertEqual(row[model]["new"], [score["acc"], score["f1"]])
            self.assertEqual(np.sum(score["matrix"], axis=1).tolist(), [175, 383, 928])
