"""Direct 24-hour deep neural forecasting, with chronological holdout windows."""
from functools import lru_cache
import numpy as np
import pandas as pd
from sklearn.neural_network import MLPRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.compose import TransformedTargetRegressor
from sklearn.metrics import mean_absolute_error
from threadpoolctl import threadpool_limits
import joblib
from .data import DATA
from . import demo

HORIZON = 24
LOOKBACK = 168

def train_deep(frame):
    d = frame.copy()
    d['timestamp'] = pd.to_datetime(d.timestamp, utc=True, errors='coerce')
    d['value'] = pd.to_numeric(d.value, errors='coerce')
    d = d.sort_values('timestamp')
    if len(d)<24*35 or d.timestamp.isna().any() or not np.isfinite(d.value).all() or (d.value<0).any() or not d.timestamp.diff().dropna().eq(pd.Timedelta(hours=1)).all():
        raise ValueError('Need >=35 days of continuous nonnegative hourly PM2.5 observations.')
    y=d.value.to_numpy(dtype=float)
    cut=int(len(y)*.8)
    # Strided training windows; targets end strictly before the test boundary.
    train=np.arange(LOOKBACK,cut-HORIZON+1,3)
    test=np.arange(cut,len(y)-HORIZON+1,HORIZON)
    def inputs(indices): return np.stack([y[i-LOOKBACK:i] for i in indices])
    def targets(indices): return np.stack([y[i:i+HORIZON] for i in indices])
    x,z=inputs(train),targets(train)
    net=TransformedTargetRegressor(regressor=make_pipeline(StandardScaler(),MLPRegressor(hidden_layer_sizes=(96,48,24),activation='relu',solver='adam',alpha=.01,max_iter=100,random_state=42,learning_rate_init=.002,tol=.001,n_iter_no_change=12)),transformer=StandardScaler())
    with threadpool_limits(limits=1):
        net.fit(x,z)
        p=np.maximum(0,net.predict(inputs(test)))
    actual=targets(test); baseline=inputs(test)[:,-24:]
    error=np.abs(actual-p)
    return {'model':net,'history':y[-LOOKBACK:].tolist(),'last':d.timestamp.iloc[-1].isoformat(),'evaluation':{'architecture':'168 → 96 → 48 → 24 → 24 (ReLU MLP)','holdout_24h_MAE':round(float(error.mean()),3),'holdout_24h_RMSE':round(float(np.sqrt(((actual-p)**2).mean())),3),'seasonal_naive_MAE':round(float(mean_absolute_error(actual,baseline)),3),'MAE_by_horizon':[round(float(v),3) for v in error.mean(axis=0)],'test_windows':len(test),'train_windows':len(train),'test_from':d.timestamp.iloc[cut].isoformat(),'training_end':d.timestamp.iloc[cut-1].isoformat()}}

@lru_cache(maxsize=2)
def deep_model(mode):
    if mode=='demo': return train_deep(demo.series())
    p=DATA/'deep.joblib'
    if not p.exists(): raise ValueError('Train the deep model on imported hourly PM2.5: python -m londongpt.cli train deep')
    return joblib.load(p)

def forecast_deep(mode):
    m=deep_model(mode)
    with threadpool_limits(limits=1):
        pred=np.maximum(0,m['model'].predict(np.array([m['history']]))[0])
    rows=[{'time':(pd.Timestamp(m['last'])+pd.Timedelta(hours=i+1)).isoformat(),'PM2.5':round(float(v),2)} for i,v in enumerate(pred)]
    return rows,m['evaluation']
