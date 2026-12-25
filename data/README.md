# Data setup
No actual transactions, personal addresses or live snapshots are bundled. Demo fixtures are generated in memory.

## Housing
Download at least two complete annual CSV files (e.g. 2024 and 2025) from https://www.gov.uk/government/statistical-data-sets/price-paid-data-yearly-file . Save in data/ and run from the project root:

```
python -m londongpt.cli ingest data/pp-2024.csv data/pp-2025.csv
python -m londongpt.cli train housing
```
Only district, sale price, date, property type, tenure and new-build flag are retained. Check borough coverage and date completeness. Contains HM Land Registry data © Crown copyright and database right; Open Government Licence v3.0. Check the provider terms before redistribution. Raw files are excluded by .gitignore.

## Population
Download official borough-level population totals from ONS population estimates or London Datastore. Convert to `data/population.csv` with columns `borough,year,population` (one row per borough-year, exact borough names from catalog.py, numeric totals). Do not mix projections with estimates or aggregate overlapping age groups. Record release and source in your own data manifest.

## Fire
Download London Fire Brigade mobilisation records from London Datastore. Convert to `data/fire.csv` with columns `borough,year,response_seconds` (one comparable mobilisation per row; numeric seconds). Define which response stage you include and handle missing records before import. The app reports median for selected years, not causal effects.

## Custom air-quality ML
Export a single London monitoring station's hourly PM2.5 observations (µg/m³), convert timestamps to UTC, and save as `data/air.csv` with `timestamp,value`. Requires >=35 days contiguous hours; avoid interpolating future information. Document station, units and data release. Run `python -m londongpt.cli train air`. Ask “Forecast PM2.5 using the custom model”. The imported station is the sole scope; not a citywide model. Restart server after retraining.

## Live sources
Transport, cycling, air, weather, crime, food/business, energy and jobs query providers at runtime; internet required. Adzuna credentials required for jobs. TfL optional API key. Open-Meteo free tier subject to non-commercial terms. Check each provider licence before production use.

## Deep neural forecasting
The same validated `air.csv` is used for the direct 24-hour neural network. Run `python -m londongpt.cli train deep`, restart the server, and ask “Forecast PM2.5 using the deep learning neural network”. Demo and real models are separate; importing observations does not convert the synthetic model to a real model. Keep a data manifest with station, dates, units, licence and source URL.
