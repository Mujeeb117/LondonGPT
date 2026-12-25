import argparse, json
import requests
import joblib
from .data import ingest_housing,load_table,DATA
from .ml import train_housing,train_air

def main():
 p=argparse.ArgumentParser();s=p.add_subparsers(dest='cmd',required=True);i=s.add_parser('ingest');i.add_argument('files',nargs='+');dl=s.add_parser('download-housing');dl.add_argument('years',nargs='+',type=int);dl.add_argument('--accept-terms',action='store_true');t=s.add_parser('train');t.add_argument('model',choices=['housing','air','deep']);a=p.parse_args()
 if a.cmd=='download-housing':
  if not a.accept_terms:p.error('Review Land Registry licence and download terms, then add --accept-terms')
  for year in a.years:
   if year<1995 or year>2026:p.error('Select years between 1995 and 2026')
   target=DATA/f'pp-{year}.csv';temp=target.with_suffix('.part');print('Downloading',year,flush=True)
   try:
    with requests.get(f'https://price-paid-data.publicdata.landregistry.gov.uk/pp-{year}.csv',stream=True,timeout=(10,90)) as r:
     r.raise_for_status()
     with temp.open('wb') as f:
      for chunk in r.iter_content(1024*1024):f.write(chunk)
    temp.replace(target)
   finally:
    if temp.exists():temp.unlink()
  return
 if a.cmd=='ingest':print('Rows imported:',len(ingest_housing(a.files)))
 else:
  if a.model=='deep':
   from .deep import train_deep
   m=train_deep(load_table('air',['timestamp','value']))
  elif a.model=='housing':m=train_housing(load_table('housing',['borough','property_type','tenure','new_build','date','price']))
  else:m=train_air(load_table('air',['timestamp','value']))
  joblib.dump(m,DATA/(a.model+'.joblib'));print(json.dumps(m['evaluation'],indent=2));(DATA/(a.model+'_metrics.json')).write_text(json.dumps(m['evaluation'],indent=2))
if __name__=='__main__':main()
