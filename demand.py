"""Time-ordered product-demand experiments. Each origin sees completed months only."""
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, f1_score
from sklearn.preprocessing import StandardScaler
from xgboost import XGBClassifier


def direction(ratio):
    return np.where(ratio < .8, 0, np.where(ratio > 1.2, 2, 1))


def growth(vol):
    # Require two consecutive moves before extrapolating the compound monthly trend.
    a, b, c = vol[-3:]
    return float(np.clip(np.sqrt(c/a), .7, 1.35)) if (b-a)*(c-b) > 0 else 1.


def features(history, recent, active, prices):
    volume = history.sum(axis=0)
    a, b, c = history[:, -3:].T
    mask = c >= 10
    share = history / volume
    previous = share[:, -3:-1].mean(axis=1)
    current = share[:, -1]
    ratio = (previous + 1/volume[-1]) / (current + 1/volume[-1])
    raw = np.column_stack([a, b, c, c-b, b-a, c/(b+1), (a+b+c)/3])
    base = np.column_stack([
        c, ratio, share[:, -2]/(current+1e-9), share[:, -3]/(current+1e-9),
        np.mean(history > 0, axis=1), np.max(share, axis=1)/(current+1e-9),
        recent, recent/np.maximum(c, 1), active, active/np.maximum(c, 1), prices
    ])
    return raw[mask], base[mask], mask, growth(volume)


def make_data(df, table):
    s = table.to_numpy()
    dates = pd.to_datetime(df.InvoiceDate)
    tmp = df.assign(recent=(dates.dt.days_in_month - dates.dt.day < 10).astype(int),
                    day=dates.dt.day, price=df.UnitPrice.astype(float))
    monthly = tmp.groupby(["StockCode", "month"]).agg(
        recent=("recent", "sum"), active=("day", "nunique"), price=("price", "median"))
    data = {}
    for i in range(3, 12):
        last = monthly.xs(table.columns[i-1], level=1).reindex(table.index).fillna(0)
        raw, base, mask, factor = features(s[:, :i], *last.to_numpy().T)
        ratio = s[mask, i] / s[mask, i-1]
        # Realized volume is used only to form past training targets.
        data[i] = (raw, base, factor, ratio, s[:, i].sum()/s[:, i-1].sum())
    return data


def classifiers(original):
    return {
        "Random Forest": RandomForestClassifier(
            n_estimators=160, min_samples_leaf=6 if original else 35,
            max_features="sqrt" if original else .75, random_state=42, n_jobs=3),
        "XGBoost": XGBClassifier(n_estimators=90 if original else 100,
                                 max_depth=4 if original else 3, learning_rate=.06,
                                 random_state=42, n_jobs=2)
    }


def scenario(x, factor):
    return np.column_stack([x, np.full(len(x), factor), x[:, 1]*factor, x[:, 7]*factor])


def experiment(data, end):
    train = [data[i] for i in range(3, end)]
    raw, base, factor, _, _ = data[end]
    x = np.vstack([row[0] for row in train])
    y = direction(np.concatenate([row[3] for row in train]))
    scale = StandardScaler().fit(x)
    old = {name: clf.fit(scale.transform(x), y).predict(scale.transform(raw))
           for name, clf in classifiers(True).items()}
    # Train on counterfactual store volumes, keeping each product's observed share.
    samples, targets = [], []
    for _, inputs, _, ratios, realized in train:
        for multiplier in [.7, .85, 1., 1.15, 1.3, 1.35]:
            samples.append(scenario(inputs, multiplier))
            targets.append(direction(ratios / realized * multiplier))
    new = {}
    for name, clf in classifiers(False).items():
        clf.fit(np.vstack(samples), np.concatenate(targets))
        new[name] = clf.predict(scenario(base, factor))
    return old, new


def evaluate_period(data, end):
    old, new = experiment(data, end)
    truth = direction(data[end][3])
    result = {"growth": data[end][2], "size": len(truth)}
    for name in new:
        result[name] = {}
        for version, values in [("old", old[name]), ("new", new[name])]:
            result[name][version] = [float(accuracy_score(truth, values)),
                                     float(f1_score(truth, values, average="macro", labels=[0,1,2], zero_division=0))]
    return result, {name: y.tolist() for name, y in new.items()}

