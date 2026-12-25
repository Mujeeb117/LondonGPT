"""Entirely synthetic, reproducible fixtures. Not actual London statistics."""
import numpy as np
import pandas as pd
from .catalog import PLACES

def housing(n=9000):
 r=np.random.default_rng(42); borough=r.choice(list(PLACES),n); typ=r.choice(['F','T','S','D'],n,p=[.55,.25,.15,.05]); date=pd.Timestamp('2021-01-01')+pd.to_timedelta(r.integers(0,1825,n),unit='D'); base={b:330000+((i*7919)%300000) for i,b in enumerate(PLACES)}
 price=np.maximum(65000,np.array([base[x] for x in borough])+np.array([{'F':0,'T':125000,'S':200000,'D':400000}[x] for x in typ])+(date.year-2021)*12500+r.normal(0,65000,n)).round().astype(int)
 return pd.DataFrame(dict(borough=borough,property_type=typ,tenure=r.choice(['F','L'],n),new_build=r.choice(['Y','N'],n),date=date,price=price))

def series():
 r=np.random.default_rng(9); t=pd.date_range('2024-01-01',periods=24*180,freq='h'); y=15+4*np.sin(np.arange(len(t))*2*np.pi/24)+2*np.sin(np.arange(len(t))*2*np.pi/168)+r.normal(0,1.5,len(t));return pd.DataFrame({'timestamp':t,'value':y.round(3)})
