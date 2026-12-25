# LondonGPT methodology

## Data provenance and limitations
Demo mode uses invented reproducible fixtures and never represents real London statistics. Real mode queries configured public providers or reads explicitly imported datasets. Retrieval time is not observation time. No data is silently substituted when a provider fails. API responses are cached for five minutes by default.

## Housing model and evaluation
Housing analysis uses standard registered property sales and filters the London local authority district names. Sale prices are not rental prices. Random forest uses borough, property type, tenure, new-build status and transaction year/month. The chronological train/validation/test split prevents random temporal mixing. The validation residual interval targets 90% coverage under exchangeability; actual holdout coverage is reported. Permutation importance is global, not causal. Estimates use the last date in the training dataset, not present-day valuation. Floor area and number of bedrooms are unavailable.

## Air quality and weather
Open-Meteo/CAMS provides modelled air quality forecasts, not station observations. The custom PM2.5 model uses a continuous hourly imported series, lagged readings and cyclical time position. Gradient boosting is compared with persistence on a chronological one-step holdout. The 24-hour recursive prediction is experimental and not validated at that horizon. It is not health advice.

## Transport and cycling
TfL service status and bike docking feeds are snapshots. Bike distances use a local planar approximation to a representative point, not an exact address. The service does not predict delays or availability. Check TfL before travel.

## Crime and emergency research
Police street-level reports cover an approximate one-mile radius and anonymised locations. Counts are not population-normalised rates or a safety score. Fire response data is historical and imported by the operator; median times are for research and not for operational dispatch or emergency decisions.

## Food business and job market
The food connector retrieves sequential pages of up to 200 establishments, bounded by a configurable page limit and a soft retrieval time budget. Duplicate identifiers are removed. Partial or unverified coverage is not a representative sample of an entire borough. Food businesses are not all businesses. Adzuna returns a page of listings; salary may be estimated, and job counts are not a complete measure of labour demand.

## Population and energy
Population estimates must be imported with one total per borough/year from a documented official source. Regional carbon intensity is a forecast for grid electricity, not household emissions or consumption.

## AI and privacy
Local keyword routing and deterministic analytics run without a paid API. Optional LLM routing and explanation use Groq, OpenAI or local Ollama. The question, category names, and a bounded selection of retrieved result rows or documentation passages are sent to the selected provider when enabled. Tool IDs and citation IDs are allowlisted. The LLM cannot execute arbitrary SQL or code. Numeric tool results are computed independently, but generated explanations can still make errors; validate against the displayed evidence. Documentation search defaults to TF-IDF cosine similarity. Optional local MiniLM semantic embeddings use cosine similarity with TF-IDF fallback when the embedding model is unavailable. Optional generation is grounded in retrieved passages, not unrestricted web RAG. The app does not persist chat history. Do not submit private data. Deployment requires operator authentication and rate limiting if exposed publicly.

## Deep neural network forecasting
The direct multi-output network consumes 168 preceding hourly PM2.5 values, uses three dense ReLU hidden layers (96, 48, 24) and predicts the next 24 hours jointly. Input and output scaling are fitted on the training windows only. Forecast target windows do not cross the chronological test boundary. Held-out evaluation uses disjoint 24-hour target windows, reports MAE and RMSE by full horizon plus per-hour MAE, and compares against repeating the previous day's readings. The current implementation uses scikit-learn's MLPRegressor and Adam, not an LSTM or a transformer. Forecasts are anchored to the imported station's last observation, not today's date. Observed real-data performance must be established separately.
