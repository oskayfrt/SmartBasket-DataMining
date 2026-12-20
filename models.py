"""Monthly demand classification and product segmentation."""
import json
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.cluster.hierarchy import linkage, cut_tree
from sklearn.cluster import KMeans
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score, silhouette_score
from sklearn.neighbors import KNeighborsClassifier
from sklearn.preprocessing import StandardScaler
from xgboost import XGBClassifier


def impurity(p, kind):
    if kind == "Gini":
        return 1 - p @ p
    p = p[p > 0]
    return -p @ np.log2(p)


def build(x, y, kind, depth=0):
    freq = np.bincount(y, minlength=3)
    vote = int(freq.argmax())
    if depth >= 6 or len(y) < 40 or freq.max() == len(y):
        return vote
    candidates = []
    for j, col in enumerate(x.T):
        values = np.unique(col)
        if len(values) < 2:
            continue
        thresholds = [None] if kind in ("ID3", "C4.5") else values[:-1]
        for t in thresholds:
            keys = col if t is None else col > t
            parts = {v: keys == v for v in np.unique(keys)}
            counts = np.array([np.bincount(y[m], minlength=3) for m in parts.values()])
            sizes = counts.sum(axis=1)
            if sizes.min() < 5:
                continue
            w = sizes / len(y)
            probs = counts / sizes[:, None]
            gain = impurity(freq/len(y), kind) - w @ [impurity(p, kind) for p in probs]
            score = gain
            if kind == "C4.5":
                score /= impurity(w, kind)
            elif kind == "Twoing":
                score = w.prod() * np.abs(probs[0]-probs[1]).sum()**2 / 4
            candidates.append((score, gain, j, t, parts))
    if not candidates:
        return vote
    if kind == "C4.5":
        mean = np.mean([c[1] for c in candidates])
        candidates = [c for c in candidates if c[1] >= mean]
    score, _, j, t, parts = max(candidates, key=lambda c: c[0])
    if score <= 1e-10:
        return vote
    return j, t, vote, {k: build(x[m], y[m], kind, depth+1) for k, m in parts.items()}


def predict(node, row):
    while isinstance(node, tuple):
        j, t, fallback, children = node
        key = row[j] if t is None else row[j] > t
        node = children.get(key, fallback)
    return node


def sample(s, i):
    a, b, c = s[:, i-3:i].T
    mask = c >= 10
    x = np.column_stack([a, b, c, c-b, b-a, c/(b+1), (a+b+c)/3])
    ratio = s[:, i] / np.maximum(1, c)
    return x[mask], np.where(ratio < .8, 0, np.where(ratio > 1.2, 2, 1))[mask], mask


def run():
    df = pd.read_csv("data/items.csv", dtype=str)
    df["month"] = df.InvoiceDate.str[:7]
    table = pd.crosstab(df.StockCode, df.month).loc[:, :"2011-11"]
    s = table.to_numpy()
    train = [sample(s, i) for i in range(3, 11)]
    x = np.vstack([t[0] for t in train])
    y = np.concatenate([t[1] for t in train])
    test, truth, mask = sample(s, 11)
    edges = [np.unique(np.quantile(c, [.2, .4, .6, .8])) for c in x.T]

    def encode(rows):
        return np.column_stack([np.searchsorted(e, c) for e, c in zip(edges, rows.T)])

    predictions = {}
    for name in ["ID3", "C4.5", "Twoing", "Gini"]:
        tree = build(encode(x), y, name)
        predictions[name] = [predict(tree, row) for row in encode(test)]
    scale = StandardScaler().fit(x)
    models = {"KNN": KNeighborsClassifier(21),
              "Random Forest": RandomForestClassifier(n_estimators=160, min_samples_leaf=6, random_state=42),
              "XGBoost": XGBClassifier(n_estimators=90, max_depth=4, learning_rate=.06,
                                        random_state=42, n_jobs=2)}
    for name, model in models.items():
        predictions[name] = model.fit(scale.transform(x), y).predict(scale.transform(test)).tolist()
    scores = {}
    for name, pred in predictions.items():
        scores[name] = dict(acc=accuracy_score(truth, pred), f1=f1_score(truth, pred, average="macro"),
                            matrix=confusion_matrix(truth, pred).tolist(), pred=pred)
    z = StandardScaler().fit_transform(np.log1p(s[mask, :11]))
    groups = {}
    for name, labels in [("K-Means", KMeans(4, n_init=20, random_state=42).fit_predict(z)),
                         ("Single Linkage", cut_tree(linkage(z, method="single"), n_clusters=4).ravel())]:
        groups[name] = dict(labels=labels.tolist(), silhouette=silhouette_score(z, labels))
    names = df[df.month < "2011-11"].drop_duplicates("StockCode", keep="last").set_index("StockCode").Description
    products = [[code, names[code], row.tolist()] for code, row in zip(table.index[mask], s[mask])]
    result = dict(products=products, scores=scores, groups=groups, truth=truth.tolist(),
                  months=list(table.columns), train=len(y), majority=int(np.bincount(y).argmax()))
    Path("models.json").write_text(json.dumps(result, ensure_ascii=False), encoding="utf8")
    print(len(y), len(test), np.bincount(truth), result["majority"])
    for k, v in scores.items():
        print(k, round(v["acc"], 4), round(v["f1"], 4))
    for k, v in groups.items():
        print(k, np.bincount(v["labels"]), v["silhouette"])


if __name__ == "__main__":
    run()
