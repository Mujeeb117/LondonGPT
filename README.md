# LondonGPT 4.0

**An AI-powered urban intelligence and data science workspace for London.**

[![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)](https://www.python.org/) [![FastAPI](https://img.shields.io/badge/FastAPI-Backend-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/) [![scikit-learn](https://img.shields.io/badge/scikit--learn-ML-F7931E?logo=scikitlearn&logoColor=white)](https://scikit-learn.org/) [![Docker](https://img.shields.io/badge/Docker-Deployment-2496ED?logo=docker&logoColor=white)](https://www.docker.com/)

[**Live application**](https://londongpt.onrender.com/) · [**API documentation**](https://londongpt.onrender.com/docs) · [**GitHub repository**](https://github.com/Mujeeb117/LondonGPT)

LondonGPT brings together public-sector datasets, live data services, predictive models and evidence-grounded generative AI in a single conversational interface. It is an end-to-end portfolio project demonstrating data engineering, data science, machine learning, deep learning, NLP and cloud application development.

![LondonGPT Tower Bridge workspace](docs/screenshots/v4-home.png)

*Interface preview from a development test build. The Tower Bridge artwork is AI-generated. The live deployment may differ.*

## Project highlights

| Capability | Scope |
|---|---|
| Urban intelligence | 13 categories spanning housing, transport, environment, employment and more |
| Property modelling | 167,118 historical registered sales |
| Air-quality modelling | 1,606 consecutive hourly PM2.5 measurements |
| Predictive pipelines | Random Forest, Gradient Boosting and a multi-output neural network |
| Generative AI | Groq-hosted LLM, optional OpenAI and local Ollama |
| Retrieval | TF-IDF in the lightweight cloud configuration; optional MiniLM semantic retrieval locally |
| Evaluation | Chronological holdouts, statistical baselines, exploratory model benchmarks and 47 passing local automated tests (latest reported run) |

## What you can ask

| Topic | Example question | Data source |
|---|---|---|
| Housing & property | Compare median property prices in Greenwich and Newham. | HM Land Registry |
| Public transport | Which Tube lines have disruptions? | TfL Unified API |
| Cycling & mobility | Where are bikes available near Westminster? | TfL BikePoint |
| Air quality | Forecast PM2.5 in Westminster tomorrow. | Open-Meteo / CAMS; separate historical ML models |
| Weather & climate | Will it rain in Camden tomorrow? | Open-Meteo |
| Reported crime | Show reported crime categories near Stratford. | Police.uk |
| Food hygiene | Show food hygiene ratings in Camden. | Food Standards Agency |
| Food business | What types of food businesses operate in Westminster? | Food Standards Agency |
| Energy & carbon | What is London's electricity carbon intensity? | NESO Carbon Intensity API |
| Jobs & skills | Find data scientist jobs in London. | Adzuna |
| Population & demographics | Compare population in Camden and Newham. | ONS mid-year estimates, 2011–2025 |
| Fire & emergency research | Compare historical fire response times in London. | London Fire Brigade mobilisation records |
| Research & methodology | What are the limitations of LondonGPT's prediction models? | Bundled methodology documentation |

Data availability depends on provider access, configured credentials, imported datasets and the deployed revision. Demo mode uses explicitly labelled synthetic fixtures; it does not silently replace failed real-data requests.

## AI and application engineering

- **Generative AI:** OpenAI-compatible Groq integration for optional structured intent routing and explanations grounded in retrieved evidence. Original data results remain visible when the LLM is unavailable.
- **Conversation context:** lightweight session-based follow-up resolution for relevant topics and locations. It is not persistent long-term memory.
- **Semantic retrieval:** optional `all-MiniLM-L6-v2` embeddings (384 dimensions), cosine similarity and NumPy vector search. TF-IDF remains available as the lower-memory retrieval backend on Render.
- **Research agent:** bounded, read-only multi-source workflow. An explicit report request can cover up to three supported topics, two named boroughs and six tool executions. Planning is deterministic, with optional LLM synthesis rather than unrestricted autonomous execution.
- **Explainable AI:** housing predictions use Random Forest path decomposition and permutation importance for model interpretation, not causal effects or SHAP values.
- **Reliable data access:** bounded FSA pagination, duplicate handling, partial-coverage reporting and provider-failure handling.
- **Frontend:** responsive chat workspace, topic navigation, charts, tables, downloadable results and source links.

### Architecture

```mermaid
flowchart TD
    UI[Responsive web workspace] --> API[FastAPI API]
    API --> CTX[Conversation context]
    CTX --> ROUTE[Intent routing / bounded research planner]
    ROUTE --> LIVE[Live API connectors]
    ROUTE --> DATA[Normalised London datasets]
    ROUTE --> ML[ML and DL inference]
    ROUTE --> RAG[Document retrieval]
    RAG --> TF[TF-IDF: cloud default]
    RAG --> EMB[MiniLM: optional local embeddings]
    LIVE --> E[Structured evidence and limitations]
    DATA --> E
    ML --> E
    TF --> E
    EMB --> E
    E --> GEN[Optional LLM synthesis and citation checks]
    E --> OUT[Source-linked results and charts]
    GEN --> OUT
    OUT --> UI
```

### Example research workflow

```text
Research report: housing, population, crime in Camden and Newham
```

The planner dispatches housing and population comparisons and separate crime queries for each location. The synthesis preserves different source periods and geographical scopes. Point-based crime counts are not borough-wide crime rates or safety rankings.

## Model evaluation

All results below are from local historical-data experiments, not claims of future accuracy. MAE and RMSE measure error; lower is better. R² is not a percentage accuracy score.

### Housing — Random Forest regression

Training data: 167,118 transactions from 2024–2025. Chronological split: 116,761 training, 25,008 validation and 25,349 test transactions.

| Metric | Random Forest | Training-median baseline |
|---|---:|---:|
| MAE | £236,149.65 | £295,598.68 |
| RMSE | £494,489.98 | £662,858.22 |
| R² | 0.4151 | -0.0511 |

The model reduced MAE by **20.1%** relative to the median baseline. The nominal 90% empirical prediction interval covered 90.9% of holdout observations. Absolute errors remain large; features do not include bedrooms, floor area or granular property attributes. This is a research estimate, not a professional valuation.

### Air quality — historical forecasting

The dataset contains 1,606 contiguous hourly PM2.5 readings from Waterloo Place (CE2), Westminster, 26 October to 31 December 2025. This is a single-station winter sample, not a representative sample of all London.

| Original trained pipeline | Holdout MAE (µg/m³) | Baseline MAE (µg/m³) |
|---|---:|---:|
| Histogram Gradient Boosting, one-hour forecast | 1.980 | 1.220 (persistence) |
| Direct 24-hour MLP forecast | 5.235 | 5.094 (previous day) |

The MLP architecture is `168 → 96 → 48 → 24 → 24`, using dense ReLU layers and Adam. Both original models underperformed their respective baselines. Historical model forecasts begin after the last imported observation; the separate live air-quality provider supplies current forecast dates.

### Exploratory model-selection benchmark

Additional chronological 60/20/20 experiments compare persistence, previous-day forecasts, Ridge residual regression, MLP residual models and Gradient Boosting where applicable. Candidate selection uses validation MAE.

| Horizon | Validation-selected method | Test MAE | Persistence test MAE |
|---|---|---:|---:|
| 1 hour | Persistence | 1.1904 | 1.1904 |
| 24 hours | Ridge residual | 3.8021 | 3.7946 |

The 24-hour Ridge model improved on the previous-day baseline (5.0942) but not persistence. The MLP optimiser reported a convergence warning. The benchmark uses previously studied historical observations, with 13 non-overlapping 24-hour test windows; independent future-period validation is still needed. One-hour test boundaries differ from the original experiment. Production model artifacts were not replaced by the benchmark.

Run `python benchmark_air_models.py` with the prepared hourly data to reproduce the exploratory evaluation. See `docs/air_model_benchmark.json` and the methodology for details.

## Run locally

Python 3.12 recommended. Clone the repository and start with Demo data; Real data requires appropriate files and credentials.

```bash
git clone https://github.com/Mujeeb117/LondonGPT.git
cd LondonGPT
python -m venv .venv
source .venv/bin/activate  # Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
cp .env.example .env
python -m uvicorn app:app --reload --env-file .env
```

Open `http://127.0.0.1:8000/`. On Windows, create `.env` from `.env.example` with your editor or PowerShell's `Copy-Item` instead of `cp` if needed.

### Optional configuration

Set the required variables in your local `.env` or Render's Environment settings. Never commit actual API keys.

```dotenv
LLM_PROVIDER=groq
GROQ_API_KEY=
GROQ_MODEL=openai/gpt-oss-20b
LLM_REQUESTS_PER_MINUTE=6
LLM_REQUESTS_PER_DAY=100
RAG_BACKEND=tfidf
ADZUNA_APP_ID=
ADZUNA_APP_KEY=
```

Enable the AI setting in the interface when the provider is configured. For optional local semantic retrieval, install `sentence-transformers`, set `RAG_BACKEND=semantic`, and allow the pretrained MiniLM model to download. Keep the lightweight `tfidf` configuration on memory-constrained Render instances. OpenAI and Ollama can be selected through `LLM_PROVIDER` with their corresponding model and connection settings.

### Data preparation and training

See [data import instructions](data/README.md) and [methodology](docs/methodology.md). Source downloads and derived dataset redistribution must comply with the relevant licences and terms.

```bash
python -m londongpt.cli download-housing 2024 2025 --accept-terms
python -m londongpt.cli ingest data/pp-2024.csv data/pp-2025.csv
python -m londongpt.cli train housing
# After preparing the real hourly PM2.5 dataset:
python -m londongpt.cli train air
python -m londongpt.cli train deep
```

Population and fire data preparation scripts normalise the original ONS workbook and LFB mobilisation CSV into application-ready tables. Retain only permitted processed data and trusted model artifacts in deployment. Never load untrusted joblib files.

## API and testing

| Endpoint | Purpose |
|---|---|
| `GET /health` | Service health |
| `GET /api/categories` | Supported topics and sources |
| `GET /api/capabilities` | Configured provider and data/model availability |
| `POST /api/ask` | Structured question and result interface |
| `GET /docs` | Interactive OpenAPI documentation |
| `GET /docs/methodology` | Research methodology |

```bash
RAG_BACKEND=tfidf python -m pytest -q
```

Latest reported local regression run: **47 passed, 50 warnings**. The run used TF-IDF; it does not establish semantic retrieval quality, provider uptime or security. NumPy timedelta deprecation warnings remain to be addressed. File availability flags do not prove successful model inference.

## Deployment, responsible AI and limitations

The application is containerised with Docker and hosted on Render. A previous release is publicly deployed; verify the latest v4 revision and every enabled feature before announcing release completion.

- AI-enabled questions and selected evidence may be sent to the configured LLM provider. Do not enter personal or confidential information. Valid citation identifiers do not guarantee a factually correct explanation.
- Cloud LLM limits are process-local and shared across users. They reset on restart and are not durable per-user quotas or comprehensive abuse prevention.
- Food API results can be incomplete due to pagination limits or provider failures. Job advertisements and predicted salaries are not a complete labour-market census or verified employer compensation.
- Population figures are historical mid-year estimates. Fire data represents appliance attendance times, not necessarily first-vehicle response times. Police data uses anonymised representative-point searches, not borough safety rankings.
- Historical model outputs are experimental and should not be used for property transactions, medical decisions, operational dispatch or emergency planning.
- Confirm public API usage permissions, attribution, dataset redistribution rights, and security protections before broader distribution. The project is a research prototype, not a production-certified service.

## Data sources

[HM Land Registry](https://www.gov.uk/government/statistical-data-sets/price-paid-data-yearly-file) · [TfL](https://api.tfl.gov.uk/) · [Open-Meteo](https://open-meteo.com/) · [Police.uk](https://data.police.uk/) · [Food Standards Agency](https://ratings.food.gov.uk/) · [Carbon Intensity](https://carbonintensity.org.uk/) · [Adzuna](https://developer.adzuna.com/) · [ONS](https://www.ons.gov.uk/) · [London Datastore](https://data.london.gov.uk/) · [Westminster City Council](https://www.westminster.gov.uk/)

## Author

**Mujeeb** · [GitHub @Mujeeb117](https://github.com/Mujeeb117)

Built as an applied AI, data science and machine learning engineering portfolio project, with an emphasis on reproducible evaluation, transparent evidence and practical deployment.
