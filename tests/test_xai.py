from londongpt import ml, engine


def test_local_explanation_reconciles():
    p = ml.predict_housing('demo', 'Camden')
    x = p['explanation']
    assert x['method'] == 'Random forest path decomposition'
    assert {r['feature'] for r in x['rows']} == set(ml.FEATURES)
    assert abs(x['baseline'] + sum(r['local contribution (£)'] for r in x['rows']) - x['prediction']) < 0.05
    assert abs(x['prediction'] - p['estimate']) <= 0.51
    assert all(r['global permutation importance (MAE £)'] == p['evaluation']['feature_importance'][r['feature']] for r in x['rows'])


def test_explanation_visible_in_result():
    r = engine.ask('Predict price of a flat in Camden', category='housing', mode='demo')['results'][0]
    assert not r.get('error')
    assert len(r['rows']) == 6
    assert any('not causal' in n for n in r['notes'])


def test_explanation_failure_preserves_prediction(monkeypatch):
    from londongpt import xai
    def fail(*args):
        raise ValueError('test')
    monkeypatch.setattr(xai, 'explain', fail)
    p = ml.predict_housing('demo', 'Camden')
    assert p['estimate'] > 0
    assert not p['explanation']['rows']
