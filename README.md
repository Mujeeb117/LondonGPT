# LondonGPT | AI-powered urban intelligence

**Ask London. Understand London. Predict London.**

![Python](https://img.shields.io/badge/Python-3.11%20%7C%203.12-3776AB?logo=python&logoColor=white) ![FastAPI](https://img.shields.io/badge/FastAPI-REST%20API-009688?logo=fastapi&logoColor=white) ![scikit-learn](https://img.shields.io/badge/scikit--learn-ML%20%26%20DL-F7931E?logo=scikitlearn&logoColor=white) ![Docker](https://img.shields.io/badge/Docker-container%20ready-2496ED?logo=docker&logoColor=white)

A local-first AI and data science portfolio project that combines London's open datasets, live API connectors, predictive modelling and optional generative AI in one conversational interface. Designed to make urban data accessible while preserving evidence, provenance and model limitations.

**Author:** [Mujeeb](https://github.com/Mujeeb117) · **Status:** locally running research prototype · **Public deployment:** not yet verified

![LondonGPT home interface](docs/screenshots/home.png)

## At a glance

| 13 | 167,118 | 1,606 | 3 |
| :---: | :---: | :---: | :---: |
| Intelligence categories | Real property transactions | Hourly PM2.5 observations | Trained prediction pipelines |

- **Generative AI:** optional OpenAI or Ollama question routing and evidence-based explanations.
- **Machine learning:** Random Forest property estimation and histogram gradient boosting for pollution prediction.
- **Deep learning:** a three-hidden-layer, direct multi-output neural network for 24-hour pollution forecasting.
- **NLP and retrieval:** TF-IDF document search, cosine similarity and source-linked context; not embedding-based semantic RAG.
- **Data engineering and science:** historical data ingestion, live API connectors, temporal validation, baselines and explainability.
- **Application engineering:** FastAPI, responsive HTML/CSS/JavaScript, automated tests, Docker and GitHub Actions configuration.

> Demo data are explicitly synthetic. Real mode requires the appropriate live source, local dataset or credentials. Selected live connectors have been exercised locally, and all three models have been trained on imported real data. Full live integration, public deployment and security hardening remain to be validated.

## Real-world model evaluation

The following results are from local training runs on imported London data, not the bundled synthetic benchmark. MAE and RMSE are errors (lower is better); R² measures performance relative to the test-set mean and is not a percentage accuracy score.

### Housing — Random Forest regression

**167,118 transactions** from the 2024 and 2025 HM Land Registry annual files. Chronological split: 116,761 training, 25,008 validation, 25,349 test records; test period starts 12 September 2025.

| Metric | Random Forest | Training-median baseline |
| --- | ---: | ---: |
| MAE (£) | 236,149.65 | 295,598.68 |
| RMSE (£) | 494,489.98 | 662,858.22 |
| R² | 0.4151 | -0.0511 |

**20.1% lower MAE** and **25.4% lower RMSE** relative to the median baseline. The nominal 90% residual interval achieved 90.9% empirical holdout coverage; this is not a guarantee for future transactions or individual subgroups. Absolute errors remain substantial, and the model lacks floor area, bedrooms and granular location attributes. It is not a professional property valuation service.

### Air quality — Gradient Boosting (one-hour holdout)

| Metric | Histogram Gradient Boosting | Persistence baseline |
| --- | ---: | ---: |
| MAE (µg/m³) | 1.98 | 1.22 |
| RMSE (µg/m³) | 2.78 | 1.67 |
| R² | 0.7252 | 0.9003 |

288 one-step holdout observations. The model underperformed the previous-observation baseline. Its recursive 24-hour inference requires separate multi-step evaluation; the one-step scores do not establish 24-hour accuracy.

### Air quality — Deep neural network (direct 24-hour holdout)

| Metric | ReLU MLP | Previous-day baseline |
| --- | ---: | ---: |
| 24-hour MAE (µg/m³) | 5.235 | 5.094 |
| 24-hour RMSE (µg/m³) | 6.475 | Not recorded |

Architecture: `168 → 96 → 48 → 24 → 24`. 365 strided training windows and 13 non-overlapping test windows. Test period starts 18 December 2025 at 14:00 UTC. The neural network's MAE was approximately 2.8% higher than the seasonal-naive baseline; error increased from 3.056 µg/m³ at hour 1 to 7.420 µg/m³ at hour 24. Non-overlapping windows are not necessarily statistically independent.

Both pollution models use the same 1,606 contiguous hourly PM2.5 readings from **Waterloo Place (CE2), Westminster**, 26 October 2025 02:00 UTC to 31 December 2025 23:00 UTC. No missing values were interpolated. Source: [Westminster City Council reference monitoring station data](https://www.westminster.gov.uk/about-council/data/air-quality-data/air-quality-data-download/reference-monitoring-station-air-quality-data), London Air Quality Network. This is a single-station winter sample, not representative of the entire city or year. Custom forecasts start after the final imported observation, not today's date. The live provider forecast is a separate tool.

**Research conclusion:** retain simple baselines as reference models. More observations, weather covariates and rolling-origin evaluation are higher priorities than increasing model complexity. For the housing model, add richer property attributes and compare against stronger location-conditioned baselines.

Evaluation artifacts (copy the local JSON outputs to these paths before publishing): [housing](docs/real-model-results/housing_metrics.json) · [air](docs/real-model-results/air_metrics.json) · [deep learning](docs/real-model-results/deep_metrics.json). See [synthetic benchmarks](docs/demo-benchmarks.json) for the separate demo evaluation.

## Quick start (Windows, macOS, Linux)

Use Python 3.11 or 3.12. From the extracted `LondonGPT-Final` directory:

```sh
python -m venv .venv
```

Windows PowerShell: `.venv\Scripts\Activate.ps1` (or use `.venv\Scripts\python.exe` directly if activation is blocked). macOS/Linux: `source .venv/bin/activate`.

```sh
python -m pip install -r requirements.txt
python -m uvicorn app:app --host 127.0.0.1 --port 8000
```

Open **http://127.0.0.1:8000**. Use **Demo data** first, then select **Real data**. Each sidebar item provides a sample query. Swagger API docs: http://127.0.0.1:8000/docs.

## Interface preview

![Housing result — demo mode](docs/screenshots/housing.png)

![Deep learning forecast — demo mode](docs/screenshots/deep-learning.png)

The screenshots show the bundled demonstration interface, not the real-data evaluation results above.

## Supported question categories

| Category | Try this | Real data path |
|---|---|---|
| Housing | Compare median property prices in Greenwich and Newham | Land Registry annual CSV import |
| Housing prediction | Predict the price of a leasehold flat in Stratford | Trained local model |
| Transport | Which Tube lines have disruptions? | TfL status API |
| Cycling | Where are bikes available near Westminster? | TfL BikePoint API |
| Air quality | Forecast PM2.5 in Westminster tomorrow | Open-Meteo/CAMS |
| Air quality (deep learning) | Forecast PM2.5 using the deep learning neural network | Trained local neural model |
| Weather | Will it rain in Camden tomorrow? | Open-Meteo |
| Crime | Show reported crime categories near Stratford in 2025-01 | Police.uk |
| Food hygiene | Show food hygiene ratings in Camden | FSA |
| Food business | What types of food businesses operate in Westminster? | FSA |
| Energy | What is London’s electricity carbon intensity? | NESO |
| Jobs | Find data scientist jobs in London | Adzuna (credentials) |
| Population | Compare population in Camden and Newham | Normalised ONS CSV import |
| Fire response | Compare historical fire response times in London | Normalised LFB CSV import |
| Research | What are the limitations of LondonGPT data? | Local documentation retrieval |

Housing and housing prediction share one category. The local router is intentionally bounded: use explicit category selection when needed. Multi-topic queries can dispatch up to three tools. This is not unrestricted general-purpose London Q&A; a category can provide only the analytics implemented for it. English examples are tested.

## Real data and model training

Read [data/README.md](data/README.md) and the [methodology](docs/methodology.md). Review the Land Registry [download conditions](https://www.gov.uk/government/statistical-data-sets/price-paid-data-yearly-file), then optionally download the 2024/2025 files (several hundred MB combined; file sizes may change):

```sh
python -m londongpt.cli download-housing 2024 2025 --accept-terms
python -m londongpt.cli ingest data/pp-2024.csv data/pp-2025.csv
python -m londongpt.cli train housing
```

If downloading fails, use the official manual downloads and rerun ingestion. Real mode reads `data/housing.csv` and `data/housing.joblib`. Restart the server after training. The app reports test metrics and the empirical calibration interval. Train the gradient-boosting and deep neural models with `python -m londongpt.cli train air` and `python -m londongpt.cli train deep` after importing an hourly series. Do not load untrusted joblib files.

## Optional AI and job-search credentials

Copy `.env.example` to `.env`. Set `OPENAI_API_KEY` and a supported `OPENAI_MODEL` for optional LLM routing and evidence-grounded explanations. Enable **Settings → Enable generative AI** in the UI. The question, retrieved document passages and selected result rows may be sent to the configured provider. The LLM cannot execute arbitrary code; its text is labelled and the original deterministic results remain visible. Citation IDs are validated, but the generated text is not guaranteed factually correct. The default local router runs offline. For real jobs, set `ADZUNA_APP_ID` and `ADZUNA_APP_KEY` from https://developer.adzuna.com/. Set `TFL_APP_KEY` if needed. Never commit `.env`.

For local inference, install [Ollama](https://ollama.com/), run `ollama pull llama3.2:3b`, start Ollama, set `LLM_PROVIDER=ollama` and `OLLAMA_MODEL=llama3.2:3b` in `.env`, then restart the app. No per-request cloud API fee; the model must fit your machine. Docker-to-host Ollama requires separate network configuration.

## Architecture

```mermaid
flowchart TD
 U[Responsive chat UI] --> A[FastAPI /api/ask]
 A --> R[Local intent router / optional LLM]
 R --> T[Allowlisted domain tools]
 T --> P[Live API connectors + TTL cache]
 T --> D[Local CSV analytics]
 T --> M[ML prediction pipelines]
 T --> K[TF-IDF document retrieval]
 P --> E[Structured evidence and provenance]
 D --> E
 M --> E
 K --> E
 E --> G[Optional LLM explanation with validated source IDs]
 E --> V[Tables, SVG charts, model diagnostics, JSON export]
 G --> V
```

## ML and evaluation

- Housing: one-hot categorical preprocessing, random forest regression, temporal 70/15/15 splits, median baseline, MAE/RMSE/R², holdout permutation feature importance and a validation-calibrated residual interval. The model is an historical research estimate, not a current valuation. No floor area or bedrooms.
- Air: histogram gradient boosting using 1h/24h/168h lag features, chronological test split, persistence baseline and 24-step recursive inference. One-step holdout metrics are not a measure of multi-step forecast accuracy.
- Deep learning: direct multi-output MLP (168-hour input; three ReLU hidden layers; 24 hourly predictions), standardized features and targets, Adam optimizer, chronological split and non-overlapping holdout forecast windows. Evaluated on full 24-hour MAE/RMSE and previous-day baseline. No GPU required.
- RAG: TF-IDF retrieval over bundled methodology with optional evidence-grounded generative explanation. Not open-web search or semantic vector embedding retrieval.
- Deterministic key insights work without an LLM. Optional LLM routes intent and explains selected evidence, preserving tables and sources.
- The UI marks every answer as synthetic or real, shows the source, retrieval time, limitations and exportable JSON. It does not claim that retrieval time is data freshness.

## Reproducible data-science notebook

For exploratory analysis and independently reproducible evaluation, install the optional notebook dependencies with `python -m pip install -r requirements-notebooks.txt` and run `jupyter lab`. Open `notebooks/01_data_science_lab.ipynb`. The notebook defaults to synthetic data and supports documented real imports. See `docs/demo-benchmarks.json` for the synthetic benchmark obtained during this build.

## Tests and deployment

```sh
python -m pytest -q
```

For an optional browser smoke test, install `playwright`, then `python -m playwright install chromium` and run `PYTHONPATH=. python scripts/browser_smoke.py` from the project root (macOS/Linux). It uses an isolated browser page connected to the FastAPI test client and writes screenshots; set `CHROMIUM_PATH` to use a system browser.

The GitHub Actions workflow runs tests on pushes and pull requests. Tests cover every demo category, routing, prediction intervals, forecasting, failure handling and selected provider-shaped fixtures. JavaScript syntax can be checked with `node --check static/app.js` if Node is installed.

```sh
docker build -t londongpt .
docker run --rm -p 127.0.0.1:8000:8000 --env-file .env -v "$PWD/data:/app/data" londongpt
```

Docker requires a `.env` file (copy `.env.example` first). On Windows, use an absolute path for the volume if needed. Docker excludes imported CSV/model artifacts from the image and mounts them separately. Local demo mode needs no external API calls after installing dependencies. Public deployments require authentication, request limits, provider terms review, monitoring and abuse protection. Docker and CI configuration are included but not executed in this build environment. See `docs/test-results.txt` for the precise verification scope.

## Repository layout

```
londongpt/       domain catalog, data pipelines, ML, connectors, routing, retrieval, CLI
static/          responsive web application (HTML, CSS, JS)
data/            data import instructions; local files generated by operator
docs/            methodology and portfolio notes
tests/           automated tests
.github/         CI workflow
app.py          FastAPI application
Dockerfile       container configuration
```

## Known limitations and roadmap

| Limitation | Next improvement |
| --- | --- |
| Food hygiene and business tools currently analyse a limited first page of returned establishments | Paginate, report coverage and avoid treating a convenience sample as borough-wide results |
| Local retrieval covers bundled methodology; LLM explanations may still contain mistakes | Add evaluated semantic retrieval over licensed official reports and stronger grounding checks |
| Housing model has limited property features | Join compatible property attributes; validate temporal and borough-specific errors |
| Pollution sample is short and the two learned models underperform naive baselines | Add longer station histories, weather features and rolling-origin backtests |
| Some real categories require credentials or manual imports | Add reproducible ingestion, monitoring and clear missing-data states |
| Public deployment not yet validated | Provision licensed data/model storage, remote LLM access, authentication, rate limits, secrets management and monitoring |

## Data attribution

Contains HM Land Registry data © Crown copyright and database right 2021. This data is licensed under the Open Government Licence v3.0 (applies when importing that data). Other providers: [TfL](https://api.tfl.gov.uk/), [Open-Meteo and CAMS](https://open-meteo.com/en/docs/air-quality-api), [Police.uk](https://data.police.uk/docs/), [FSA](https://ratings.food.gov.uk/), [NESO](https://carbonintensity.org.uk/), [Adzuna](https://developer.adzuna.com/), [ONS](https://www.ons.gov.uk/), [London Datastore](https://data.london.gov.uk/). Observe each provider's terms. The source package does not redistribute external raw datasets or credentials. Review the current provider terms before publishing derived statistics, model artifacts or a public service.
