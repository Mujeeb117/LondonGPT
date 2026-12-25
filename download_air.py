"""Import real hourly London Air Quality Network PM2.5 data into LondonGPT."""
import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
import requests


def prepare(records):
    df = pd.DataFrame(records).rename(columns={"@MeasurementDateGMT": "timestamp", "@Value": "value"})
    if not {"timestamp", "value"}.issubset(df.columns):
        raise ValueError("No usable observations in the API response.")
    df = df[["timestamp", "value"]].copy()
    df["timestamp"] = pd.to_datetime(df["timestamp"], utc=True, errors="coerce")
    df["value"] = pd.to_numeric(df["value"], errors="coerce")
    df = df.dropna().loc[lambda x: np.isfinite(x.value) & (x.value >= 0)]
    df = df.loc[df.timestamp.dt.floor("h").eq(df.timestamp)]
    # Discard conflicting duplicate readings instead of silently selecting one.
    df = df.drop_duplicates().loc[lambda x: ~x.timestamp.duplicated(keep=False)]
    df = df.sort_values("timestamp").reset_index(drop=True)
    if df.empty:
        raise ValueError("No valid hourly readings found.")
    groups = df.timestamp.diff().ne(pd.Timedelta(hours=1)).cumsum()
    longest = groups.value_counts().idxmax()
    out = df.loc[groups.eq(longest)].copy()
    if len(out) < 35 * 24:
        raise ValueError(f"Longest uninterrupted series has only {len(out)} hours; need 840. Try another date range or station.")
    return out, len(df)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--site", default="MY1")
    parser.add_argument("--start", default="2025-01-01")
    parser.add_argument("--end", default="2026-01-01")
    parser.add_argument("--output", default="data/air.csv")
    args = parser.parse_args()
    url = ("https://api.erg.ic.ac.uk/AirQuality/Data/SiteSpecies/"
           f"SiteCode={args.site}/SpeciesCode=PM25/StartDate={args.start}/EndDate={args.end}/Json")
    print(f"Downloading {args.site} PM2.5 observations...")
    r = requests.get(url, timeout=(15, 180))
    r.raise_for_status()
    records = r.json().get("RawAQData", {}).get("Data", [])
    if isinstance(records, dict):
        records = [records]
    out, valid = prepare(records)
    path = Path(args.output)
    path.parent.mkdir(parents=True, exist_ok=True)
    out.to_csv(path, index=False)
    manifest = {"source": "Environmental Research Group, Imperial College London / London Air Quality Network", "source_url": url, "station_code": args.site, "pollutant": "PM2.5", "units": "ug/m3", "retrieved_utc": datetime.now(timezone.utc).isoformat(), "raw_records": len(records), "valid_unique_hourly_records": valid, "retained_records": len(out), "start_utc": out.timestamp.iloc[0].isoformat(), "end_utc": out.timestamp.iloc[-1].isoformat(), "method": "Longest uninterrupted sequence of valid nonnegative observed hourly readings; no imputation."}
    path.with_suffix('.metadata.json').write_text(json.dumps(manifest, indent=2) + '\n')
    print(json.dumps(manifest, indent=2))
    print(f"Saved {path} ({len(out)} hourly rows).")


if __name__ == "__main__":
    main()
