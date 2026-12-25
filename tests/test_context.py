from fastapi.testclient import TestClient
from app import app
from londongpt.context import resolve

client = TestClient(app)

def test_followups():
    q='Compare population in Camden and Newham.'
    p=resolve('What about property prices there?',q,'population')
    assert p == ('property prices in Camden and Newham','housing',None)
    cheap=resolve('Which one is cheaper?',p[0],'housing')
    assert cheap==p
    w=resolve('What about Westminster?',cheap[0],'housing')
    assert w==('property prices in Westminster','housing',None)
    assert resolve('Show me the crime statistics there.',w[0],'housing')==('Show me the crime statistics in Westminster','crime',None)

def test_no_stale_context():
    assert resolve('Find data scientist jobs in London','Population Camden','population')==('Find data scientist jobs in London',None,None)
    assert resolve('Crime statistics there','Population Camden and Newham','population')[2]
    assert resolve('Crime statistics there')[2]
    assert resolve('What about Westminster?','Forecast PM2.5 using the custom model in Camden','air')[2]

def test_api_followup():
    first=client.post('/api/ask',json={'question':'Compare population in Camden and Newham','mode':'demo'}).json()
    assert not first['results'][0].get('error')
    second=client.post('/api/ask',json={'question':'What about property prices there?','previous':'population','previous_question':first['context_question'],'mode':'demo'}).json()
    assert second['results'][0]['category']=='housing'
    assert {r['borough'] for r in second['results'][0]['rows']}=={'Camden','Newham'}
    third=client.post('/api/ask',json={'question':'Show crime there','previous':'housing','previous_question':second['context_question'],'mode':'demo'}).json()
    assert not third['results'] and 'Which location' in third['message']
