"""LondonGPT: download observed PM2.5 from Defra UK-AIR (MY1), no imputation."""
import argparse
import csv
import io
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
import requests

BASE = 'https://uk-air.defra.gov.uk/datastore/data_files/site_data/'


def parse_archive(text):
    lines = text.lstrip('\ufeff').splitlines()
    header = None
    for i, line in enumerate(lines[:40]):
        cols = next(csv.reader([line]))
        names = [c.strip().lower() for c in cols]
        if 'date' in names and 'time' in names:
            header = i
            break
    if header is None:
        raise ValueError('Could not locate Date and time columns in UK-AIR CSV.')
    df = pd.read_csv(io.StringIO('\n'.join(lines[header:])), dtype=str)
    df.columns = [c.strip() for c in df.columns]
    lookup = {c.lower(): c for c in df.columns}
    def normalize(c):
        return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', c)).lower().strip()
    candidates = [c for c in df.columns if re.match(r'^pm\s*2[.\u00b7]?5\b', normalize(c)) and not any(x in normalize(c) for x in ('non-volatile','volatile','status','unit','daily','24 hour'))]
    if len(candidates) != 1:
        raise ValueError(f'Expected one total hourly PM2.5 column; found {candidates}. Headers: {list(df.columns)}')
    dates = df[lookup['date']].str.strip()
    # ISO dates and UK dates are parsed separately, avoiding ambiguous day/month ordering.
    iso = dates.str.match(r'^\d{4}[-/]', na=False)
    day = pd.Series(pd.NaT, index=df.index, dtype='datetime64[ns, UTC]')
    day.loc[iso] = pd.to_datetime(dates[iso], utc=True, errors='coerce', yearfirst=True)
    day.loc[~iso] = pd.to_datetime(dates[~iso], utc=True, errors='coerce', dayfirst=True)
    hours = pd.to_numeric(df[lookup['time']].str.strip().str.extract(r'^(\d{1,2}):00(?::00)?$')[0], errors='coerce')
    # AURN uses GMT end-of-hour labels 01:00..24:00; convert to start of hour.
    hours = hours.where(hours.between(1, 24))
    timestamp = day + pd.to_timedelta(hours.fillna(0)-1, unit='h')
    timestamp = timestamp.where(hours.notna())
    return pd.DataFrame({'timestamp': timestamp, 'value': pd.to_numeric(df[candidates[0]], errors='coerce')}), candidates[0]


def prepare(df):
    d = df.dropna().copy()
    d = d[np.isfinite(d.value) & (d.value >= 0)]
    d = d[d.timestamp.dt.floor('h').eq(d.timestamp)]
    d = d.drop_duplicates().loc[lambda x: ~x.timestamp.duplicated(keep=False)].sort_values('timestamp').reset_index(drop=True)
    if d.empty:
        raise ValueError('No valid nonnegative hourly PM2.5 readings.')
    groups = d.timestamp.diff().ne(pd.Timedelta(hours=1)).cumsum()
    lengths = groups.value_counts()
    longest = d.loc[groups.eq(lengths.idxmax())].copy()
    if len(longest) < 840:
        raise ValueError(f'Longest uninterrupted sequence: {len(longest)} hours; need at least 840.')
    return longest, len(d)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--site', default='MY1', choices=['MY1'])
    parser.add_argument('--years', nargs='+', type=int, default=[2025, 2024, 2023, 2022])
    parser.add_argument('--csv', type=Path, help='Optional locally downloaded MY1 UK-AIR archive CSV')
    parser.add_argument('--output', type=Path, default=Path('data/air.csv'))
    args = parser.parse_args()
    options = [(None, args.csv)] if args.csv else [(y, None) for y in args.years]
    failures = []
    for year, local in options:
        url = f'{BASE}{args.site}_{year}.csv' if year is not None else 'https://uk-air.defra.gov.uk/data/flat_files?site_id=MY1'
        try:
            print(f'Reading {local or url}', flush=True)
            if local:
                text = local.read_text(encoding='utf-8-sig', errors='replace')
            else:
                response = requests.get(url, timeout=(15, 90))
                response.raise_for_status()
                text = response.content.decode('utf-8-sig', errors='replace')
            raw, col = parse_archive(text)
            data, valid = prepare(raw)
        except (OSError, ValueError, requests.RequestException) as exc:
            failures.append(str(exc))
            print(f'Skipped: {exc}', file=sys.stderr, flush=True)
            continue
        path = args.output
        path.parent.mkdir(parents=True, exist_ok=True)
        manifest = {'source':'Defra UK-AIR / Automatic Urban and Rural Network', 'source_url':url, 'local_input':str(local) if local else None, 'station_code':args.site, 'station_name':'London Marylebone Road', 'pollutant':'PM2.5', 'units':'ug/m3', 'source_column':col, 'retrieved_utc':datetime.now(timezone.utc).isoformat(), 'raw_rows':len(raw), 'valid_unique_hourly_records':valid, 'retained_records':len(data), 'start_utc':data.timestamp.iloc[0].isoformat(), 'end_utc':data.timestamp.iloc[-1].isoformat(), 'method':'GMT end-of-hour labels converted to start-of-hour UTC; invalid, missing, negative and conflicting duplicate observations excluded; longest continuous observed series retained; no imputation.'}
        data.to_csv(path, index=False)
        path.with_suffix('.metadata.json').write_text(json.dumps(manifest, indent=2)+'\n')
        print(json.dumps(manifest, indent=2))
        print(f'Saved {path} ({len(data)} hourly observations).')
        return 0
    print('No usable continuous dataset found. Existing output, if any, was not modified.', file=sys.stderr)
    return 1


if __name__ == '__main__':
    sys.exit(main())
