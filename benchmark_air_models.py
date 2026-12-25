"""Exploratory PM2.5 benchmark; never overwrites production models.
Run from the project root: python benchmark_air_models.py
"""
import argparse
import json
from pathlib import Path
import warnings
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.linear_model import Ridge
from sklearn.neural_network import MLPRegressor
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.exceptions import ConvergenceWarning
from threadpoolctl import threadpool_limits


def features(y, dates, i):
    history = y[:i]
    t = dates.iloc[i]
    h = 2 * np.pi * t.hour / 24
    day = 2 * np.pi * t.dayofweek / 7
    return [history[-k] for k in (1, 2, 3, 6, 12, 24, 48, 168)] + [
        v for k in (3, 6, 12, 24, 72, 168)
        for v in (history[-k:].mean(), history[-k:].std())
    ] + [np.sin(h), np.cos(h), np.sin(day), np.cos(day)]


def scores(y, p):
    e = np.asarray(y) - np.asarray(p)
    return {'MAE': round(float(np.abs(e).mean()), 4),
            'RMSE': round(float(np.sqrt(np.square(e).mean())), 4)}


def benchmark(y, dates, horizon):
    n = len(y)
    a, b = int(n * .6), int(n * .8)
    train = np.arange(168, a - horizon + 1, 1 if horizon == 1 else 3)
    val = np.arange(a, b - horizon + 1, horizon)
    test = np.arange(b, n - horizon + 1, horizon)
    refit = np.arange(168, b - horizon + 1, 1 if horizon == 1 else 3)
    if min(len(train), len(val), len(test)) < 5:
        raise ValueError('Insufficient complete windows in a chronological split.')

    def arrays(indices):
        x = np.array([features(y, dates, i) for i in indices])
        z = np.stack([y[i:i+horizon] for i in indices])
        p = np.repeat(y[indices-1, None], horizon, axis=1)
        s = np.stack([y[i-24:i-24+horizon] for i in indices])
        # Persistence and daily seasonal forecasts are known at the origin.
        return x, z, p, s

    xt, yt, pt, st = arrays(train)
    xv, yv, pv, sv = arrays(val)
    xe, ye, pe, se = arrays(test)
    xr, yr, pr, sr = arrays(refit)
    factories = {
        'ridge_residual': lambda: make_pipeline(StandardScaler(), Ridge(alpha=20)),
        'mlp_residual': lambda: make_pipeline(StandardScaler(), MLPRegressor(
            hidden_layer_sizes=(32, 16), alpha=1.0, max_iter=250,
            random_state=42, learning_rate_init=.002)),
    }
    if horizon == 1:
        factories['gradient_boosting_residual'] = lambda: HistGradientBoostingRegressor(
            max_iter=80, max_leaf_nodes=15, min_samples_leaf=25,
            l2_regularization=1.0, random_state=42)

    def fit_predict(factory, x, actual, base, xx, bb):
        model = factory()
        residual = actual - base
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter('always', ConvergenceWarning)
            model.fit(x, residual.ravel() if horizon == 1 else residual)
            pred = model.predict(xx).reshape(-1, horizon)
        notes = [str(w.message) for w in caught if issubclass(w.category, ConvergenceWarning)]
        return np.maximum(0, bb + pred), notes

    valid = {'persistence': scores(yv, pv), 'previous_day': scores(yv, sv),
             'naive_blend': scores(yv, (pv+sv)/2)}
    notes = []
    for name, factory in factories.items():
        pred, warn = fit_predict(factory, xt, yt, pt, xv, pv)
        valid[name] = scores(yv, pred)
        notes += [f'Validation {name}: {w}' for w in warn]
    # Select solely on validation, before inspecting the test scores.
    selected = min(valid, key=lambda key: valid[key]['MAE'])
    baseline_preds = {'persistence': pe, 'previous_day': se, 'naive_blend': (pe+se)/2}
    if selected in factories:
        pred, warn = fit_predict(factories[selected], xr, yr, pr, xe, pe)
        notes += [f'Refit {selected}: {w}' for w in warn]
    else:
        pred = baseline_preds[selected]
    return {'horizon_hours': horizon, 'train_windows': len(train),
            'validation_windows': len(val), 'test_windows': len(test),
            'validation_from': dates.iloc[a].isoformat(),
            'test_from': dates.iloc[b].isoformat(),
            'validation_metrics': valid, 'selected_on_validation': selected,
            'selected_test_metrics': scores(ye, pred),
            'test_baselines': {k: scores(ye, p) for k,p in baseline_preds.items()},
            'warnings': notes}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', default='data/air.csv')
    parser.add_argument('--output', default='docs/air_model_benchmark.json')
    args = parser.parse_args()
    frame = pd.read_csv(args.input, usecols=['timestamp', 'value'])
    frame['timestamp'] = pd.to_datetime(frame.timestamp, utc=True, errors='raise')
    frame['value'] = pd.to_numeric(frame.value, errors='raise')
    frame = frame.sort_values('timestamp').reset_index(drop=True)
    y = frame.value.to_numpy(dtype=float)
    if (len(y) < 24*35 or not np.isfinite(y).all() or (y < 0).any()
        or frame.timestamp.isna().any() or not frame.timestamp.diff().dropna().eq(pd.Timedelta(hours=1)).all()):
        raise ValueError('Expected >=35 days of consecutive, valid, nonnegative hourly observations.')
    report = {'observations': len(y), 'from': frame.timestamp.iloc[0].isoformat(),
              'to': frame.timestamp.iloc[-1].isoformat(), 'units': 'µg/m³',
              'method': 'Chronological 60/20/20; select on validation; refit selected model on first 80%; observed history at each forecast origin.',
              'limitations': 'Historical exploratory benchmark. The original series has already been used for evaluation; a fresh future period is needed for independent confirmation. One-hour test boundary differs from v3. No production artifacts changed.'}
    with threadpool_limits(limits=1):
        for horizon in (1, 24):
            result = benchmark(y, frame.timestamp, horizon)
            report[f'{horizon}h'] = result
            print(f'\n{horizon}-hour forecast:')
            for name, score in result['validation_metrics'].items():
                print(f'  Validation {name:28s} MAE {score["MAE"]:.4f}')
            print('Selected:', result['selected_on_validation'])
            print('Test:', result['selected_test_metrics'])
            print('Test baselines:', result['test_baselines'])
            print('Test windows:', result['test_windows'])
            for warning in result['warnings']:
                print('Warning:', warning)
    path = Path(args.output)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(report, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    print('\nSaved:', path)
    print('No production models changed.')


if __name__ == '__main__':
    main()
