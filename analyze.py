"""Adım 2 — Apriori ile tekli ve ikili sık ürün kümelerini bul."""
from collections import Counter, defaultdict
from itertools import combinations
import pandas as pd


def apriori(baskets, min_support=0.005, min_confidence=0.3):
    n = len(baskets)
    counts = Counter(x for basket in baskets for x in basket)
    frequent = {x for x in counts if counts[x] >= n * min_support}
    pairs = Counter()
    for basket in baskets:
        pairs.update(combinations(sorted(basket & frequent), 2))
    rules = defaultdict(list)
    for (a, b), count in pairs.items():
        support = count / n
        if support < min_support:
            continue
        for x, y in [(a, b), (b, a)]:
            confidence = count / counts[x]
            lift = confidence / (counts[y] / n)
            if confidence >= min_confidence and lift > 1:
                rules[x].append((y, support, confidence, lift, count))
    return {x: sorted(options, key=lambda r: (-r[2], -r[3], r[0]))
            for x, options in rules.items()}


def evaluate(rules, test):
    total = covered = hits = 0
    for basket in test:
        for x in basket:
            total += 1
            if x in rules:
                covered += 1
                hits += int(any(r[0] in basket for r in rules[x][:3]))
    return total, covered, hits


if __name__ == "__main__":
    df = pd.read_csv("data/items.csv", dtype=str)
    train = df[df.InvoiceDate < "2011-10-01"]
    test = df[df.InvoiceDate >= "2011-10-01"]

    def baskets(frame):
        return frame.groupby("InvoiceNo").StockCode.agg(set).tolist()

    rules = apriori(baskets(train))
    names = train.drop_duplicates("StockCode", keep="last").set_index("StockCode").Description
    result = pd.DataFrame([(x, names[x], y, names[y], s, c, l, k)
                           for x in sorted(rules) for y, s, c, l, k in rules[x]],
                          columns=["code", "product", "target", "suggestion",
                                   "support", "confidence", "lift", "count"])
    result.to_csv("rules.csv", index=False)
    print("Eğitim ve test sepetleri:", train.InvoiceNo.nunique(), test.InvoiceNo.nunique())
    print("Kural:", len(result))
    print("Testte toplam, öneri verilen, isabet:", evaluate(rules, baskets(test)))
    print(result.nlargest(3, "count").to_string(index=False))
