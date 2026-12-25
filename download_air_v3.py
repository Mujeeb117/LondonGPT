"""Import observed hourly PM2.5 from the UK-AIR openair AURN archive.
Run from LondonGPT project root after: python -m pip install pyreadr
"""
import argparse
import json
import tempfile
from pathlib import Path
from datetime import datetime, timezone

import numpy as np
import pandas as pd
import requests

BASE = 'https://uk-air.defra.gov.uk/openair/R_data/'
SITE = 'my1'


def prepare(raw):
    raw = raw.copy()
    raw.columns = [str(c).strip().lower() for c in raw.columns]
    if not {'date', 'pm2.5'}.issubset(raw.columns):
        raise ValueError(f'Expected date and PM2.5 columns; found {list(raw.columns)}')
    if 'code' in raw.columns:
        raw = raw[raw['code'].astype(str).str.lower().eq(SITE)]
    dates = raw['date']
    if pd.api.types.is_numeric_dtype(dates):
        dates = pd.to_datetime(dates, unit='s', utc=True, errors='coerce')
    else:
        dates = pd.to_datetime(dates, utc=True, errors='coerce')
    out = pd.DataFrame({'timestamp': dates, 'value': pd.to_numeric(raw['pm2.5'], errors='coerce')})
    out = out.dropna()
    out = out[np.isfinite(out.value) & out.value.ge(0)]
    out = out[out.timestamp.eq(out.timestamp.dt.floor('h'))]
    out = out.drop_duplicates()
    out = out[~out.timestamp.duplicated(keep=False)].sort_values('timestamp')
    if out.empty:
        raise ValueError('No valid observations')
    groups = out.timestamp.diff().ne(pd.Timedelta(hours=1)).cumsum()
    longest = groups.value_counts().idxmax()
    return out.loc[groups.eq(longest)].reset_index(drop=True), len(out)


def read_archive(year, local=None):
    import pyreadr
    key = f'{SITE}_{year}'
    url = BASE + key + '.RData'
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp) / (key + '.RData')
        if local is None:
            print(f'Downloading {url}', flush=True)
            with requests.get(url, timeout=(15, 120)) as response:
                response.raise_for_status()
                path.write_bytes(response.content)
        else:
            path = Path(local)
        objects = pyreadr.read_r(str(path))
        if key not in objects:
            raise ValueError(f'Hourly object {key} missing; archive objects: {list(objects)}')
        return objects[key], url


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--years', type=int, nargs='+', default=[2025, 2024, 2023, 2022])
    p.add_argument('--local', type=Path, help='Read a manually downloaded MY1 RData archive; supply its year using --years.')
    args = p.parse_args()
    if args.local and len(args.years) != 1:
        p.error('--local requires exactly one year via --years')
    if not Path('londongpt').is_dir():
        p.error('Run from your LondonGPT project root.')
    import pyreadr  # fail early if missing
    best = None
    for year in args.years:
        try:
            raw, url = read_archive(year, args.local)
            cleaned, valid = prepare(raw)
            print(f'{year}: {valid} valid unique readings, {len(cleaned)} consecutive hourly readings', flush=True)
            if best is None or len(cleaned) > len(best[0]):
                best = (cleaned, year, url, valid, len(raw))
            if len(cleaned) >= 24 * 180:
                break
        except Exception as exc:
            print(f'{year}: {type(exc).__name__}: {exc}', flush=True)
    if best is None or len(best[0]) < 840:
        raise SystemExit('No uninterrupted 35-day observed series found. Existing data/air.csv was not modified.')
    data, year, url, valid, raw_count = best
    directory = Path('data'); directory.mkdir(exist_ok=True)
    manifest = {'source': 'DEFRA UK-AIR / AURN openair archive', 'source_url': url,
                'station_code': 'MY1', 'station_name': 'London Marylebone Road',
                'year': year, 'pollutant': 'PM2.5', 'units': 'ug/m3',
                'retrieved_utc': datetime.now(timezone.utc).isoformat(),
                'raw_records': raw_count, 'valid_unique_hourly_records': valid,
                'retained_records': len(data), 'start_utc': data.timestamp.iloc[0].isoformat(),
                'end_utc': data.timestamp.iloc[-1].isoformat(),
                'method': 'Longest uninterrupted series of nonnegative measured hourly PM2.5; no interpolation. Archive timestamps are hour beginning in GMT. Ratification status not separately verified.'}
    data.to_csv(directory / 'air.csv.tmp', index=False)
    (directory / 'air.csv.tmp').replace(directory / 'air.csv')
    (directory / 'air.metadata.json').write_text(json.dumps(manifest, indent=2) + '\n')
    print(json.dumps(manifest, indent=2))
    print(f'Saved data/air.csv ({len(data)} rows).')

if __name__ == '__main__':
    main()
