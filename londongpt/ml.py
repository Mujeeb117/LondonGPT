from pathlib import Path
from functools import lru_cache
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder
from sklearn.pipeline import make_pipeline
from sklearn.ensemble import RandomForestRegressor, HistGradientBoostingRegressor
from sklearn.metrics import mean_absolute_error,mean_squared_error,r2_score
from sklearn.inspection import permutation_importance
import joblib
from .data import DATA,load_table
from . import demo
FEATURES=['borough','property_type','tenure','new_build','year','month']
def features(d):
 d=d.copy();dt=pd.to_datetime(d.date);d['year']=dt.dt.year;d['month']=dt.dt.month;return d[FEATURES]
def metrics(y,p):
 return {'MAE':round(float(mean_absolute_error(y,p)),2),'RMSE':round(float(mean_squared_error(y,p)**.5),2),'R2':round(float(r2_score(y,p)),4)}
def train_housing(d):
 d=d.copy();d['date']=pd.to_datetime(d.date);d=d.sort_values('date'); split=d.date.iloc[int(len(d)*.7)];val=d.date.iloc[int(len(d)*.85)];a=d[d.date<split];b=d[(d.date>=split)&(d.date<val)];c=d[d.date>=val]
 if min(len(a),len(b),len(c))<20: raise ValueError('Need enough distinct dates and at least 20 records per split')
 prep=ColumnTransformer([('cat',OneHotEncoder(handle_unknown='ignore',sparse_output=False),FEATURES[:4])],remainder='passthrough')
 model=make_pipeline(prep,RandomForestRegressor(n_estimators=60,min_samples_leaf=8,max_depth=15,random_state=42,n_jobs=2));model.fit(features(a),a.price)
 residual=np.abs(b.price-model.predict(features(b)));q=float(np.quantile(residual,min(1,np.ceil((len(b)+1)*.9)/len(b)),method='higher'));p=model.predict(features(c)); imp=permutation_importance(model,features(c).iloc[:2000],c.price.iloc[:2000],n_repeats=2,random_state=42,scoring='neg_mean_absolute_error')
 return {'model':model,'interval':q,'evaluation':{'model':metrics(c.price,p),'median_baseline':metrics(c.price,np.repeat(a.price.median(),len(c))),'test_coverage':round(float(np.mean(np.abs(c.price-p)<=q)),3),'train_rows':len(a),'validation_rows':len(b),'test_rows':len(c),'test_from':str(val.date()),'feature_importance':dict(zip(FEATURES,[round(float(v),2) for v in imp.importances_mean]))},'last_date':str(d.date.max().date()),'boroughs':sorted(a.borough.unique().tolist())}
@lru_cache(maxsize=2)
def housing_model(mode):
 if mode=='demo':return train_housing(demo.housing())
 p=DATA/'housing.joblib'
 if not p.exists():raise ValueError('Train the real model: python -m londongpt.cli train housing')
 return joblib.load(p) # local trusted artifact only

def predict_housing(mode,borough,typ='F',tenure='L',new_build='N'):
 m=housing_model(mode)
 if borough not in m['boroughs']:raise ValueError('Borough was not represented in model training')
 d=pd.DataFrame([dict(borough=borough,property_type=typ,tenure=tenure,new_build=new_build,date=m['last_date'])]); p=float(m['model'].predict(features(d))[0]);q=m['interval'];prediction = {'estimate':round(p),'lower':round(max(0,p-q)),'upper':round(p+q),'as_of':m['last_date'],'evaluation':m['evaluation']}
 try:
  from .xai import explain
  prediction['explanation'] = explain(m, features(d), FEATURES)
 except Exception:
  prediction['explanation'] = {'rows': [], 'notes': ['Model explanation unavailable; original estimate retained.']}
 return prediction

def train_air(d):
 d=d.copy();d.timestamp=pd.to_datetime(d.timestamp,utc=True);d=d.sort_values('timestamp');d.value=pd.to_numeric(d.value,errors='coerce')
 if d.timestamp.duplicated().any() or not d.timestamp.diff().dropna().eq(pd.Timedelta(hours=1)).all() or d.value.isna().any() or len(d)<24*35:raise ValueError('Air data must be a continuous hourly series of >=35 days, no missing values or duplicates')
 y=d.value.to_numpy();idx=np.arange(24*7,len(y)); x=np.array([[y[i-1],y[i-24],y[i-168],i%24,(i//24)%7] for i in idx]);z=y[idx];cut=int(len(z)*.8);model=HistGradientBoostingRegressor(max_iter=80,random_state=42).fit(x[:cut],z[:cut]);p=model.predict(x[cut:]);
 return {'model':model,'history':y[-168:].tolist(),'n':len(y),'last':str(d.timestamp.iloc[-1]),'evaluation':{'one_step_model':metrics(z[cut:],p),'persistence_baseline':metrics(z[cut:],x[cut:,0]),'test_rows':len(p)}}
@lru_cache(maxsize=2)
def air_model(mode):
 if mode=='demo':return train_air(demo.series())
 p=DATA/'air.joblib'
 if not p.exists():raise ValueError('Import hourly air data then run python -m londongpt.cli train air')
 return joblib.load(p)
def forecast_air(mode):
 m=air_model(mode);y=list(m['history']); rows=[]
 for h in range(24):
  i=m['n']+h;v=max(0,float(m['model'].predict([[y[-1],y[-24],y[-168],i%24,(i//24)%7]])[0]));y.append(v);rows.append({'time':str(pd.Timestamp(m['last'])+pd.Timedelta(hours=h+1)),'PM2.5':round(v,2)})
 return rows,m['evaluation']
