# Mac quick start

This is a standalone release. Keep the old LondonGPT folder as a backup; extract this ZIP into a new folder. It contains no credentials, virtual environment, real datasets or pretrained binary models. Demo models train automatically on the first relevant request.

## Set up a clean virtual environment

From the extracted folder in Terminal or VS Code:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pip check
python -m pytest -q
python -m uvicorn app:app --reload
```

Open http://127.0.0.1:8000. Stop the old app first (Ctrl+C in its terminal). If port 8000 is occupied, use `python -m uvicorn app:app --reload --port 8001` and open http://127.0.0.1:8001. Use Python 3.11 or 3.12, preferably 3.12 on Apple Silicon. The Python environment is isolated in `.venv`.

Choose Demo data, click a starter question, then click Try deep learning. Use the sidebar to explore 13 topics. Switch to Real data only when you want to query the actual APIs or imported data. The status panel shows local dataset/model file presence, not API health or model validity.

See README.md for real data, optional OpenAI/Ollama and Docker. Never commit `.env`, downloaded datasets or model binaries. A local application working in demo mode is not equivalent to verified live-data accuracy.
