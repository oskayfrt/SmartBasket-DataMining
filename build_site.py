"""Build a portable dashboard from the recorded model outputs."""
import csv
import json
from pathlib import Path

with open("rules.csv", encoding="utf8") as source:
    rules = list(csv.DictReader(source))
for rule in rules:
    for key in ["confidence", "support", "lift"]:
        rule[key] = float(rule[key])
data = {name: json.loads(Path(name + ".json").read_text(encoding="utf8"))
        for name in ["metrics", "models"]}
data["rules"] = rules
payload = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", r"\u003c")
page = Path("dashboard.html").read_text(encoding="utf8").replace("__DATA__", payload)
Path("index.html").write_text(page, encoding="utf8")
Path("SmartBasket.html").write_text(page, encoding="utf8")
