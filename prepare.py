"""Adım 1 — UCI verisini indir, temizle ve faturaları sepetlere dönüştür."""
from pathlib import Path
from urllib.request import urlretrieve
from zipfile import ZipFile, is_zipfile
import pandas as pd

URL = "https://archive.ics.uci.edu/static/public/352/online+retail.zip"


def clean(df):
    valid = (~df.InvoiceNo.str.upper().str.startswith("C", na=False)
             & (df.Quantity > 0) & (df.UnitPrice > 0)
             & df.StockCode.str.fullmatch(r"[0-9]{5}[a-zA-Z]*", na=False))
    return (df.loc[valid].dropna(subset=["InvoiceNo", "Description", "InvoiceDate"])
            .sort_values("InvoiceDate", kind="stable")
            .drop_duplicates(["InvoiceNo", "StockCode"]))


if __name__ == "__main__":
    path = Path("data/retail.zip")
    path.parent.mkdir(exist_ok=True)
    if is_zipfile("data/uci.zip"):
        path = Path("data/uci.zip")
    if not is_zipfile(path):
        urlretrieve(URL, "data/download.part")
        Path("data/download.part").replace(path)
    with ZipFile(path) as archive:
        with archive.open("Online Retail.xlsx") as excel:
            df = pd.read_excel(excel, dtype={"InvoiceNo": str, "StockCode": str},
                               usecols=["InvoiceNo", "StockCode", "Description",
                                        "Quantity", "UnitPrice", "InvoiceDate"])
    rows = clean(df)
    rows.to_csv("data/items.csv", index=False)
    first = rows.InvoiceNo.iloc[0]
    print("Ham satır:", len(df), "Sepet:", rows.InvoiceNo.nunique())
    print("İlk fatura:", first)
    print(rows.loc[rows.InvoiceNo == first, ["StockCode", "Description"]].to_string(index=False))

