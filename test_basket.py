import unittest
from analyze import apriori, evaluate


class BasketTests(unittest.TestCase):
    def test_metrics(self):
        baskets = [set("AB"), set("AB"), {"A"}, {"C"}]
        rules = apriori(baskets)
        self.assertEqual(rules["A"][0], ("B", .5, 2/3, 4/3, 2))
        self.assertEqual(rules["B"][0][2], 1)
        self.assertEqual(evaluate(rules, baskets), (6, 5, 4))
        self.assertFalse(apriori(baskets, min_support=.6))

    def test_clean(self):
        import pandas as pd
        from prepare import clean
        df = pd.DataFrame(dict(InvoiceNo=["1","1","C2","3","4","5"],
                               StockCode=["12345"]*5+["POST"],
                               Description=["A"]*6, InvoiceDate=["2011-01-01"]*6,
                               UnitPrice=[1,2,1,0,2,1], Quantity=[1,2,1,1,-1,1]))
        self.assertEqual(clean(df).InvoiceNo.tolist(), ["1"])
