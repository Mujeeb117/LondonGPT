import pytest
from fastapi.testclient import TestClient
from app import app
from londongpt.catalog import CATEGORIES
from londongpt import engine,ml,demo
client=TestClient(app)
@pytest.mark.parametrize('category',list(CATEGORIES))
def test_all_categories(category):
 r=client.post('/api/ask',json={'question':CATEGORIES[category][1],'category':category,'mode':'demo'});assert r.status_code==200;r=r.json()['results'][0];assert r['category']==category and r['mode']=='demo' and not r.get('error'),r;assert r['rows'] or r.get('prediction');assert r['source']['url']

def test_housing_prediction():
 r=engine.ask('Predict price of a flat in Stratford',category='housing')['results'][0];assert r['prediction']['estimate']>0;assert r['prediction']['lower']<=r['prediction']['estimate']<=r['prediction']['upper'];assert r['prediction']['evaluation']['model']['MAE']>0

def test_custom_air():
 r=engine.ask('Forecast PM2.5 using the custom model',category='air')['results'][0];assert len(r['rows'])==24;assert 'persistence_baseline' in r['evaluation']

def test_no_silent_live_fallback(monkeypatch):
 def fail(*args,**kw):raise ValueError('offline')
 monkeypatch.setattr(engine,'fetch',fail);r=engine.ask('tube disruption',mode='real',category='transport')['results'][0];assert r['error'] and r['mode']=='real' and not r['rows']

def test_api_validation():
 assert client.get('/health').json()['categories']==13;assert client.get('/').status_code==200;assert client.post('/api/ask',json={'question':'test','category':'xyz'}).status_code==400;assert client.post('/api/ask',json={'question':'x'}).status_code==422

def test_routing():
 for c in ['housing','transport','cycling','air','weather','crime','food','energy','jobs','population','fire','knowledge']:
  assert c in engine.route(CATEGORIES[c][1]),(c,engine.route(CATEGORIES[c][1]))

def test_rag():
 from londongpt.rag import search
 assert search('housing model validation')[0]['topic']=='Housing model and evaluation'

def test_live_transport_fixture(monkeypatch):
 monkeypatch.setattr(engine,'fetch',lambda *a,**k:[{'name':'Central','lineStatuses':[{'statusSeverityDescription':'Good Service'}]}]);r=engine.ask('Tube status','real','transport')['results'][0];assert r['rows'][0]['line']=='Central' and not r.get('error')

def test_fsa_filters_authority(monkeypatch):
 def fake(url,params=None,headers=None,**kw):
  if url.endswith('/Authorities'):return {'authorities':[{'Name':'Camden','LocalAuthorityId':42}]}
  assert params['localAuthorityId']==42
  return {'establishments':[{'RatingValue':'5'}],'meta':{'totalCount':1}}
 monkeypatch.setattr(engine,'fetch',fake);r=engine.ask('Food hygiene Camden','real','food')['results'][0];assert r['rows']==[{'category':'5','count':1}]

def test_multiple_topics():
 r=engine.ask('Compare housing prices in Camden and show weather in Camden');assert {'housing','weather'}<={x['category'] for x in r['results']}

def test_unsupported_claims():
 assert engine.ask('Forecast property prices 2028',category='housing')['results'][0]['error']
 assert engine.ask('Which borough is safest?',category='crime')['results'][0]['error']
