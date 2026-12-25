"""Exact additive path decomposition for the existing housing random forest.
Not SHAP, a causal model, or a property valuation.
"""
import numpy as np


def explain(bundle, frame, feature_names):
    pipeline = bundle['model']
    prep, forest = pipeline.steps[0][1], pipeline.steps[-1][1]
    if not hasattr(forest, 'estimators_'):
        raise ValueError('Expected a fitted random forest')
    transformed = np.asarray(prep.transform(frame), dtype=np.float32)
    if transformed.shape[0] != 1 or not np.isfinite(transformed).all():
        raise ValueError('Expected one finite prediction row')
    names = prep.get_feature_names_out()
    groups = []
    for name in names:
        raw = name.split('__', 1)[-1]
        matches = [f for f in feature_names if raw == f or raw.startswith(f + '_')]
        if len(matches) != 1:
            raise ValueError('Unexpected transformed feature name')
        groups.append(matches[0])
    if len(groups) != transformed.shape[1]:
        raise ValueError('Unexpected feature count')
    totals = {f: 0.0 for f in feature_names}
    roots = []
    leaves = []
    for estimator in forest.estimators_:
        tree = estimator.tree_
        values = tree.value[:, 0, 0]
        node = 0
        roots.append(float(values[0]))
        # sklearn evaluates tree splits on float32 input.
        while tree.children_left[node] != tree.children_right[node]:
            j = int(tree.feature[node])
            child = int(tree.children_left[node] if transformed[0, j] <= tree.threshold[node]
                        else tree.children_right[node])
            totals[groups[j]] += float(values[child] - values[node])
            node = child
        leaves.append(float(values[node]))
    n = len(roots)
    base = float(np.mean(roots))
    predicted = float(pipeline.predict(frame)[0])
    totals = {f: v/n for f, v in totals.items()}
    if not np.isclose(base + sum(totals.values()), predicted, rtol=1e-9, atol=1e-5):
        raise ValueError('Explanation failed reconciliation')
    importance = bundle['evaluation'].get('feature_importance', {})
    rows = [{'feature': f, 'local contribution (£)': round(v, 2),
             'global permutation importance (MAE £)': importance.get(f)}
            for f,v in sorted(totals.items(), key=lambda x: -abs(x[1]))]
    return {'method': 'Random forest path decomposition', 'baseline': round(base, 2),
            'prediction': round(predicted, 2), 'rows': rows,
            'notes': [f'Model explanation: average tree-root prediction £{base:,.2f}; signed local contributions sum to the estimate before rounding.',
                      'Local path contributions describe this model prediction, not causal effects or SHAP values; correlated inputs and split order affect attribution.',
                      'Global permutation importance is the increase in held-out MAE after shuffling a feature; it is not an individual price contribution. Negative values are possible.',
                      'Rounded displayed contributions may differ slightly from the rounded estimate. Model error and omitted features still apply.']}
