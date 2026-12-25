from londongpt import engine, agent, generative
from fastapi.testclient import TestClient
from app import app


def test_report_plans_separate_scopes():
    tasks = agent.plan('Research report: housing, population, crime in Camden and Newham')
    assert [t['category'] for t in tasks] == ['housing','population','crime','crime']
    assert tasks[2]['locations']==['Camden'] and tasks[3]['locations']==['Newham']
    assert len(agent.plan('Research report: weather, air, cycling in Camden and Newham')) == 6
    assert agent.plan('Research report: housing in Hammersmith and Fulham')[0]['locations']==['Hammersmith and Fulham']


def test_report_demo_api():
    r = TestClient(app).post('/api/ask',json={'question':'Research report: housing, population, crime in Camden and Newham','mode':'demo'})
    assert r.status_code==200
    data=r.json(); assert len(data['results'])==4
    assert all(not x.get('error') and x['mode']=='demo' for x in data['results'])
    assert {row['borough'] for row in data['results'][0]['rows']}=={'Camden','Newham'}
    assert all('not comparable' in ' '.join(x['notes']) for x in data['results'][2:])


def test_invalid_report_does_not_run_tools(monkeypatch):
    def fail(*a,**k):raise AssertionError('Unexpected tool call')
    monkeypatch.setattr(engine,'answer',fail)
    for q in ['Research report: housing in Paris','Research report: crime in Camden tomorrow',
              'Research report: housing, crime, air, weather in Camden']:
        assert not engine.ask(q)['results']


def test_partial_failure_and_one_synthesis(monkeypatch):
    calls=[]
    def fake_answer(k,q,mode):
        assert mode=='real'
        if k=='crime':raise ValueError('Offline')
        return engine.result(k,mode,'Available',[],notes=[])
    def fake_synthesis(q,results,mode):
        calls.append(results)
        return None,'Test'
    monkeypatch.setattr(engine,'answer',fake_answer)
    monkeypatch.setattr(generative,'synthesize',fake_synthesis)
    r=engine.ask('Research report: housing, crime in Camden and Newham',mode='real',use_llm=True)
    assert len(calls)==1 and len(r['results'])==3
    assert [x['status'] for x in r['research_plan']]==['returned','unavailable','unavailable']
    assert all(x['mode']=='real' for x in r['results'])
