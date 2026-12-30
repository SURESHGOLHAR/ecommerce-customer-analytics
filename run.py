"""Rebuild the demonstration from deterministic synthetic records."""
from pathlib import Path
import sqlite3
import json
import numpy as np
import pandas as pd

root = Path(__file__).resolve().parent
rng = np.random.default_rng(2027)
n = 5000
pick = lambda values: rng.choice(values, n)
dates = pd.Timestamp("2025-01-01") + pd.to_timedelta(rng.integers(365, size=n), unit="D")
df = pd.DataFrame({"id": np.arange(1, n+1), "month": dates.strftime("%Y-%m"),
                   "event_date": dates.strftime("%Y-%m-%d")})

df["area"] = pick(["Mumbai","Pune","Nagpur","Nashik"])
df["customer"] = rng.integers(1, 2001, n)
df["category"] = pick(["Home","Electronics","Clothing","Books"])
df["amount"] = rng.integers(200, 9000, n)
df["status"] = rng.choice(["Delivered","Cancelled","Returned"], n, p=[.86,.08,.06])
ok = df.status == "Delivered"
df["days"] = np.where(ok, rng.integers(1,9,n), np.nan)
df["delivery"] = np.where(ok, np.where(df.days > 5,"Late","On time"),"Unfulfilled")
df["rating"] = np.where(ok, np.clip(np.rint(rng.normal(4.4, .8,n) - (df.days>5)*1.1),1,5),np.nan)

# Inject repeat exports and inconsistent whitespace to exercise cleaning.
raw = pd.concat([df, df.iloc[:25]], ignore_index=True)
raw.loc[:99, "area"] = " " + raw.loc[:99, "area"] + " "
raw.to_csv(root / "raw.csv", index=False)
clean = pd.read_csv(root / "raw.csv").drop_duplicates()
clean["area"] = clean.area.str.strip()
clean = clean.drop_duplicates("id")
assert len(clean) == n and clean.id.is_unique and clean.area.str.len().min() > 0
assert pd.to_datetime(clean.event_date).dt.strftime("%Y-%m").equals(clean.month)
assert clean.rating.notna().equals(clean.status.eq("Delivered"))
clean.to_csv(root / "facts.csv", index=False)
with sqlite3.connect(":memory:") as db:
    clean.to_sql("facts", db, index=False)
    for i, query in enumerate((root / "analysis.sql").read_text().strip().rstrip(";").split(";"), 1):
        result = pd.read_sql_query(query, db)
        assert not result.empty
        result.to_csv(root / f"summary_{i}.csv", index=False)
        print(result.head().to_string(index=False))
page = (root / "template.html").read_text(encoding="utf8")
(root / "dashboard.html").write_text(page.replace("/*DATA*/[]", clean.to_json(orient="records")), encoding="utf8")
