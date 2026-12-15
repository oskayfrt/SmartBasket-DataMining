from pathlib import Path
import json
from analyze import apriori
names = {"A":"Kahve","B":"Filtre","C":"Çay"}
rules = apriori([set("AB"),set("AB"),{"A"},{"C"}])
rows = [dict(code=x,product=names[x],suggestion=names[y],support=s,confidence=c,lift=l,count=k)
        for x in rules for y,s,c,l,k in rules[x]]
html = Path("template.html").read_text(encoding="utf8").replace("__RULES__",json.dumps(rows))
html = html.replace("UCI Online Retail · Apriori","Örnek · 4 yapay sepet").replace("Eğitim dönemi 1 Aralık 2010 – 30 Eylül 2011.","Sepetler AB, AB, A ve C. A kahve, B filtre, C çay.")
Path("Ornek.html").write_text(html,encoding="utf8")
