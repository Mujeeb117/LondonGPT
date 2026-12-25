
from pathlib import Path
import pandas as pd

source = Path("raw_data/population_original.xlsx")

# Read historical population estimates
df = pd.read_excel(
    source,
    sheet_name="MYE4",
    header=7,
    engine="openpyxl"
)

df.columns = df.columns.astype(str).str.strip()

# Official London local authority codes
london_codes = {
    f"E090000{i:02d}"
    for i in range(1, 34)
}

df["Code"] = df["Code"].astype(str).str.strip()

london = df[df["Code"].isin(london_codes)].copy()

if london["Code"].nunique() != 33:
    raise ValueError("Expected 33 London areas.")

# Historical population columns
years = [f"Mid-{year}" for year in range(2011, 2026)]

missing = set(years) - set(london.columns)

if missing:
    raise ValueError(f"Missing columns: {missing}")

# Convert wide Excel table into long CSV format
population = london.melt(
    id_vars=["Name"],
    value_vars=years,
    var_name="year",
    value_name="population"
)

population = population.rename(
    columns={"Name": "borough"}
)

population["borough"] = (
    population["borough"]
    .astype(str)
    .str.strip()
    .str.title()
)

population["year"] = (
    population["year"]
    .str.extract(r"(\d{4})")[0]
    .astype(int)
)

population["population"] = pd.to_numeric(
    population["population"],
    errors="coerce"
)

if population["population"].isna().any():
    raise ValueError("Missing population values.")

population["population"] = (
    population["population"].astype(int)
)

population = population.sort_values(
    ["borough", "year"]
)

if population.duplicated(["borough", "year"]).any():
    raise ValueError("Duplicate borough-year records.")

assert len(population) == 495
assert (population["population"] > 0).all()

Path("data").mkdir(exist_ok=True)

population.to_csv(
    "data/population.csv",
    index=False
)

print("SUCCESS: data/population.csv created")
print("Total records:", len(population))
print("London areas:", population["borough"].nunique())
print("Years:", population["year"].min(),
      "-", population["year"].max())

print("\nLatest population estimates:")
print(
    population[population["year"] == 2025]
    .sort_values("population", ascending=False)
    .to_string(index=False)
)
