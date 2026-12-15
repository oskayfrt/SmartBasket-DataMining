"""Adım 3 — Kural tablosundan çevrimdışı çalışan bir demo üret."""

from pathlib import Path
import pandas as pd

rules = pd.read_csv("rules.csv", dtype={"code": str, "target": str})
data = rules.to_json(orient="records", force_ascii=False).replace("<", r"\u003c")
template = Path("template.html").read_text(encoding="utf-8")
Path("SmartBasket.html").write_text(template.replace("__STATS__", Path("metrics.json").read_text()).replace("__RULES__", data), encoding="utf-8")

