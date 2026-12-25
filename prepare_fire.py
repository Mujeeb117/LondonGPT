
from pathlib import Path
import pandas as pd

source = Path("raw_data/fire_original.csv")

df = pd.read_csv(
    source,
    encoding="utf-8-sig",
    low_memory=False,
    usecols=[
        "BoroughName",
        "CalYear",
        "AttendanceTimeSeconds"
    ]
)

print("Original records:", len(df))

df = df.rename(columns={
    "BoroughName": "borough",
    "CalYear": "year",
    "AttendanceTimeSeconds": "response_seconds"
})

df["borough"] = (
    df["borough"]
    .astype("string")
    .str.strip()
    .str.title()
)

df["year"] = pd.to_numeric(
    df["year"], errors="coerce"
)

df["response_seconds"] = pd.to_numeric(
    df["response_seconds"], errors="coerce"
)

df = df.dropna()

df = df[
    (df["response_seconds"] > 0)
    & (df["borough"] != "")
].copy()

df["year"] = df["year"].astype(int)
df["response_seconds"] = df["response_seconds"].astype(int)

if df.empty:
    raise ValueError("No valid fire records found.")

Path("data").mkdir(exist_ok=True)

df.to_csv("data/fire.csv", index=False)

print("Cleaned records:", len(df))
print("Boroughs:", df["borough"].nunique())
print(df.head())
print("\nSUCCESS: data/fire.csv created")
