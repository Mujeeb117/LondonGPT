from pathlib import Path
import pandas as pd
from .catalog import PLACES
ROOT=Path(__file__).resolve().parents[1]; DATA=ROOT/'data'
COLS='id price date postcode property_type new_build tenure paon saon street locality town district county category status'.split()

def ingest_housing(paths):
 frames=[]
 for p in paths:
  for d in pd.read_csv(p,header=None,names=COLS,chunksize=100000,dtype=str):
   b=d.district.str.upper().map({x.upper():x for x in PLACES})
   d=d.assign(borough=b);d=d[d.borough.notna() & d.category.eq('A') & d.property_type.isin(['F','T','S','D']) & d.tenure.isin(['F','L']) & d.new_build.isin(['Y','N'])]
   frames.append(d[['id','borough','property_type','tenure','new_build','date','price']])
 if not frames: raise ValueError('No files supplied')
 d=pd.concat(frames).drop_duplicates('id');d['date']=pd.to_datetime(d.date,errors='coerce');d['price']=pd.to_numeric(d.price,errors='coerce');d=d.dropna();d=d[d.price>0].drop(columns='id')
 if d.empty: raise ValueError('No valid London transactions')
 DATA.mkdir(exist_ok=True); d.to_csv(DATA/'housing.csv',index=False);return d

def load_table(name, required):
 p=DATA/f'{name}.csv'
 if not p.exists(): raise ValueError(f'Missing data/{name}.csv. See data/README.md for import instructions.')
 d=pd.read_csv(p)
 if not set(required)<=set(d.columns): raise ValueError(f'{name}.csv must contain: {", ".join(required)}')
 if d.empty: raise ValueError(f'{name}.csv is empty')
 return d
