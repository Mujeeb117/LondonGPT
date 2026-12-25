from fastapi.testclient import TestClient
from app import app
from londongpt import engine,generative
import requests

client=TestClient(app)

def test_deep_forecast():
    r=client.post('/api/ask',json={'question':'Forecast PM2.5 using the deep learning neural network','category':'air'}).json()['results'][0]
    assert not r.get('error'),r
    assert len(r['rows'])==24 and all(x['PM2.5']>=0 for x in r['rows'])
    e=r['evaluation'];assert e['test_windows']>0 and e['holdout_24h_MAE']>=0
    assert e['training_end']<e['test_from'] and len(e['MAE_by_horizon'])==24

def test_genai_grounding(monkeypatch):
    monkeypatch.setattr(generative,'complete',lambda system,payload:{'categories':['housing','invalid']} if 'catalog' in payload else {'answer':'Synthetic property evidence is available.','citations':['housing']})
    r=engine.ask('Compare property prices in Greenwich and Newham',use_llm=True)
    assert r['ai_answer']['citations']==['housing'] and r['mode']=='demo'
    assert r['results'][0]['rows']

def test_genai_invalid_citations(monkeypatch):
    monkeypatch.setattr(generative,'complete',lambda *a,**k:{'answer':'Invalid','citations':['unknown']})
    r=engine.ask('Property prices in Camden',category='housing',use_llm=True)
    assert r['ai_answer'] is None and r['results'][0]['rows']

def test_genai_provider_failure(monkeypatch):
    def fail(*a,**k):raise requests.ConnectionError('offline')
    monkeypatch.setattr(generative,'complete',fail)
    r=engine.ask('Property prices Camden',use_llm=True)
    assert r['ai_answer'] is None and r['results'][0]['rows']

def test_status_and_favicon():
    assert client.get('/api/capabilities').json()['version']=='3.0.0'
    assert client.get('/favicon.ico').status_code==200

def test_future_prediction_and_multiple_boroughs():
    assert engine.ask('Predict property prices in 2090',category='housing')['results'][0]['error']
    assert engine.ask('Predict flat price in Camden and Greenwich',category='housing')['results'][0]['error']

def test_deterministic_insights():
    r=engine.ask('Compare median property prices in Camden and Newham',category='housing')['results'][0]
    assert len(r['insights'])==2
    assert all('£' in s for s in r['insights'])
    r=engine.ask('Will it rain in Camden tomorrow?',category='weather')['results'][0]
    assert any('rain probability' in s for s in r['insights'])
