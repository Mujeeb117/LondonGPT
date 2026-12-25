import os,re, time, threading, json, calendar
from datetime import datetime,timezone,timedelta
from zoneinfo import ZoneInfo
from collections import Counter
from functools import lru_cache
import pandas as pd
import requests
from dotenv import load_dotenv
from .catalog import CATEGORIES,PLACES,AREAS,SOURCES
from .data import load_table
from . import demo,ml
load_dotenv()
CACHE={}; LOCK=threading.Lock()
def fetch(url,params=None,headers=None,ttl=300):
 key=(url,json.dumps(params or {},sort_keys=True),json.dumps(headers or {},sort_keys=True));now=time.monotonic()
 with LOCK:
  if key in CACHE and now-CACHE[key][0]<ttl:return CACHE[key][1]
 try:
  r=requests.get(url,params=params,headers=headers,timeout=(5,18));r.raise_for_status(); data=r.json()
 except (requests.RequestException,ValueError) as e:raise ValueError('Provider unavailable or rejected request; no live result returned.') from e
 with LOCK:
  if len(CACHE)>256:CACHE.clear()
  CACHE[key]=(now,data)
 return data

def locate(q):
 s=q.casefold();found=[]
 for name,(borough,lat,lon) in AREAS.items():
  if re.search(r'\b'+re.escape(name.casefold())+r'\b',s):found.append((name,borough,lat,lon))
 for name,(lat,lon) in PLACES.items():
  if re.search(r'\b'+re.escape(name.casefold())+r'\b',s) and not any(x[1]==name for x in found):found.append((name,name,lat,lon))
 return found

def route(q):
 s=q.casefold();scores={k:sum(bool(re.search(r'(?<!\w)'+re.escape(word)+r'(?!\w)',s)) for word in v[2].split()) for k,v in CATEGORIES.items()};
 if scores['air']:scores['weather']=max(0,scores['weather']-int('forecast' in s))
 if 'food business' in s or 'coffee shop' in s:scores['business']+=3
 if 'fire' in s:scores['fire']+=2
 if 'carbon intensity' in s:scores['energy']+=2
 if 'property' in s and 'price' in s:scores['housing']+=2
 if 'limitations' in s or 'methodology' in s:scores['knowledge']+=3
 top=max(scores.values());return [k for k,v in sorted(scores.items(),key=lambda x:-x[1]) if v>0 and v>=max(1,top-1)][:3] if top else []

def ai_route(q):
 from .generative import route_with_llm
 return route_with_llm(q)

def result(k,mode,summary,rows=None,chart=None,notes=None,**extra):
 src,url=SOURCES[k];return dict(category=k,title=CATEGORIES[k][0],mode=mode,summary=summary,rows=rows or [],chart=chart,notes=notes or [],source={'name':('Synthetic fixture — '+src if mode=='demo' else src),'url':url},retrieved_at=datetime.now(timezone.utc).isoformat(),**extra)

def bar(x,y):return {'type':'bar','x':x,'y':y}
def line(x,y):return {'type':'line','x':x,'y':y}
def counts(rows):return [{'category':k,'count':v} for k,v in Counter(rows).most_common(15)]
def records(d):return json.loads(d.to_json(orient='records',date_format='iso'))
def tfl(path):return fetch('https://api.tfl.gov.uk/'+path,{'app_key':os.getenv('TFL_APP_KEY')} if os.getenv('TFL_APP_KEY') else {})
def fsa(borough):
 headers={'x-api-version':'2','Accept':'application/json'}; authorities=fetch('https://api.ratings.food.gov.uk/Authorities',headers=headers,ttl=86400)['authorities'];norm=lambda x: re.sub(r'[^a-z0-9]','',x.casefold().replace('&','and')); matches=[x for x in authorities if norm(x['Name'])==norm(borough)];
 if not matches:raise ValueError('No exact food authority match; cannot safely query this borough.')
 p=fetch('https://api.ratings.food.gov.uk/Establishments',{'localAuthorityId':matches[0]['LocalAuthorityId'],'pageSize':100,'pageNumber':1},headers);return p.get('establishments',[]),p.get('meta',{}).get('totalCount')

def answer(k,q,mode):
 s=q.casefold();locs=locate(q);name,b,lat,lon=(locs or [('Central London','Westminster',51.5074,-.1278)])[0];ls=list(dict.fromkeys(x[1] for x in locs)); demo_mode=mode=='demo'
 if k=='housing':
  if re.search(r'\brents?\b|\brental',s):raise ValueError('This module covers registered sale prices, not rental prices.')
  if ('forecast' in s or 'future' in s or any(int(y)>datetime.now().year for y in re.findall(r'\b20\d{2}\b',s))):raise ValueError('Future house-price forecasting is not supported; ask for historical trends or a historical valuation estimate.')
  if re.search(r'\b(predict|estimate|valuation|worth)\b',s):
   if len(ls)!=1:raise ValueError('Specify exactly one London borough or supported area for an estimate.')
   typ='D' if 'detached' in s and 'semi' not in s else 'S' if 'semi' in s else 'T' if 'terrace' in s else 'F';tenure='F' if 'freehold' in s else 'L';new='Y' if 'new build' in s else 'N';p=ml.predict_housing(mode,b,typ,tenure,new);return result(k,mode,f"Historical model estimate for {b}: £{p['estimate']:,} (empirical 90% calibration interval £{p['lower']:,}–£{p['upper']:,}).",notes=[f"Inputs: type {typ}, tenure {tenure}, new build {new}; model date {p['as_of']}. Defaults: flat, leasehold, existing build.",'Not a current valuation; floor area and bedrooms unavailable. Interval may not generalise to future data.']+p.get('explanation',{}).get('notes',[]),rows=p.get('explanation',{}).get('rows',[]),prediction=p)
  if 'forecast' in s:raise ValueError('Future house-price forecasting is not supported; ask for historical trends or a historical valuation estimate.')
  d=demo.housing() if demo_mode else load_table('housing',['borough','date','price','property_type','tenure']);d.date=pd.to_datetime(d.date);d=d[d.price>0]
  if ls:d=d[d.borough.isin(ls)]
  years=re.findall(r'\b20\d{2}\b',s)
  if years:d=d[d.date.dt.year.between(int(min(years)),int(max(years)))]
  if 'flat' in s:d=d[d.property_type=='F']
  elif 'semi-detached' in s or 'semi detached' in s:d=d[d.property_type=='S']
  elif 'detached' in s:d=d[d.property_type=='D']
  elif 'terrace' in s:d=d[d.property_type=='T']
  if 'freehold' in s:d=d[d.tenure=='F']
  if 'leasehold' in s:d=d[d.tenure=='L']
  if d.empty:raise ValueError('No transactions match these filters.')
  if any(x in s for x in ['trend','over time','changed','growth','historical']):
   d=d.assign(period=d.date.dt.to_period('Y').astype(str));g=d.groupby('period').price.agg(median='median',transactions='size').reset_index();return result(k,mode,f'Annual median sale prices from {len(d):,} matching transactions.',records(g),line('period','median'),['Unadjusted transaction medians; composition changes affect trends.'])
  g=d.groupby('borough').price.agg(median='median',transactions='size').reset_index().sort_values('median',ascending='highest' not in s and 'expensive' not in s);return result(k,mode,f'Median registered sale prices across {len(g)} boroughs, {len(d):,} transactions ({d.date.min().date()} to {d.date.max().date()}).',records(g),bar('borough','median'),['Standard sales only; not asking prices or individual valuations.'])
 if k=='transport':
  if any(x in s for x in ['busiest','predict','forecast','historical','journey time','most delays','last year']):raise ValueError('Transport module supports live service status only, not delay history, journey planning or passenger forecasts.')
  a=[{'name':'Central','lineStatuses':[{'statusSeverityDescription':'Minor Delays'}]},{'name':'Jubilee','lineStatuses':[{'statusSeverityDescription':'Good Service'}]},{'name':'Victoria','lineStatuses':[{'statusSeverityDescription':'Good Service'}]}] if demo_mode else tfl('Line/Mode/tube,dlr,elizabeth-line/Status');rows=[{'line':x['name'],'status':'; '.join(y['statusSeverityDescription'] for y in x.get('lineStatuses',[]))} for x in a];return result(k,mode,f'Current service status feed for {len(rows)} lines.',rows,notes=['Not a prediction or historical delay frequency analysis.'])
 if k=='cycling':
  if 'predict' in s or 'forecast' in s:raise ValueError('Bike demand forecasts are not implemented; ask about dock availability.')
  a=[{'commonName':f'{name} demo dock {i}','lat':lat+i*.001,'lon':lon,'additionalProperties':[{'key':'NbBikes','value':str(i*3)},{'key':'NbEmptyDocks','value':str(15-i)}]} for i in range(1,5)] if demo_mode else tfl('BikePoint');rows=[]
  for x in a:
   p={y['key']:y['value'] for y in x.get('additionalProperties',[])};dist=((x['lat']-lat)**2+((x['lon']-lon)*.62)**2)**.5*111
   if dist<=2:rows.append({'dock':x['commonName'],'bikes':int(p['NbBikes']) if p.get('NbBikes','').isdigit() else None,'empty_docks':int(p['NbEmptyDocks']) if p.get('NbEmptyDocks','').isdigit() else None,'distance_km':round(dist,2)})
  rows=sorted(rows,key=lambda x:x['distance_km'])[:15];return result(k,mode,f'{len(rows)} nearby docks within approximately 2 km of {name}.',rows,bar('dock','bikes'),['Representative location, not GPS; availability may change.'])
 if k in ('air','weather'):
  if k=='air' and any(x in s for x in ['pm10','nitrogen dioxide','no2']):raise ValueError('The current air module returns PM2.5 only.')
  if len(locs)>1:raise ValueError('Ask for one location at a time for forecasts.')
  if k=='air' and any(x in s for x in ('deep learning','neural network','deep model','mlp')):
   from .deep import forecast_deep
   rows,e=forecast_deep(mode);out=result(k,mode,'Deep neural network: direct 24-hour PM2.5 forecast after the last series observation.',rows,line('time','PM2.5'),['Three hidden layers; chronological, non-overlapping 24-hour evaluation windows. Not a live forecast; model covers only its training series.'],evaluation=e);out['source']={'name':'Synthetic hourly fixture' if demo_mode else 'User-imported hourly observations (data/air.csv)','url':'/docs/methodology'};return out
  if k=='air' and ('custom model' in s or 'trained model' in s or 'my model' in s):
   rows,e=ml.forecast_air(mode);out=result(k,mode,'Custom 24-hour recursive PM2.5 forecast after the last training observation.',rows,line('time','PM2.5'),['One-step holdout metrics do not validate 24-hour recursive accuracy. Real model covers the imported series only.'],evaluation=e);out['source']={'name':'Synthetic hourly fixture' if demo_mode else 'User-imported station observations (data/air.csv)','url':'/docs/methodology'};return out
  if any(x in s for x in ['historical','last year','last five','trend']):raise ValueError('This connector supports forecast data, not historical trend questions.')
  var='pm2_5' if k=='air' else 'temperature_2m';label='PM2.5 µg/m³' if k=='air' else 'Temperature °C';vars=var if k=='air' else var+',precipitation_probability';url='https://air-quality-api.open-meteo.com/v1/air-quality' if k=='air' else 'https://api.open-meteo.com/v1/forecast';now=datetime.now(ZoneInfo('Europe/London'));times=[(now+timedelta(hours=i)).strftime('%Y-%m-%dT%H:00') for i in range(72)]
  h={'time':times,var:[round(12+i%9*.8,1) for i in range(72)],'precipitation_probability':[i%7*10 for i in range(72)]} if demo_mode else fetch(url,{'latitude':lat,'longitude':lon,'hourly':vars,'forecast_days':3,'timezone':'Europe/London'})['hourly'];target=(datetime.now(ZoneInfo('Europe/London')).date()+timedelta(days=1 if 'tomorrow' in s else 0)).isoformat();rows=[{'time':t,label:h[var][i],**({'Rain probability %':h['precipitation_probability'][i]} if k=='weather' else {})} for i,t in enumerate(h['time']) if t.startswith(target)];return result(k,mode,f'{"Modelled PM2.5" if k=="air" else "Weather"} forecast for {name}, {target}.',rows,line('time',label),['Provider forecast, not an observed measurement; location is approximate.'])
 if k=='crime':
  if any(x in s for x in ['forecast','predict','safest','lowest','highest','crime rate','compare','trend']):raise ValueError('This tool returns reported incident categories around one representative point for one month; it cannot rank safety, compare borough rates or predict crime.')
  month=re.search(r'\b20\d\d-(?:0[1-9]|1[0-2])\b',s);date=month.group() if month else ('2025-01' if demo_mode else fetch('https://data.police.uk/api/crime-last-updated',ttl=3600)['date'][:7]);a=[{'category':x} for x in ['theft','anti-social-behaviour','burglary'] for _ in range({'theft':12,'anti-social-behaviour':7,'burglary':3}[x])] if demo_mode else fetch('https://data.police.uk/api/crimes-street/all-crime',{'lat':lat,'lng':lon,'date':date});rows=counts(x['category'] for x in a);return result(k,mode,f'{len(a)} recorded incidents returned near {name} in {date}.',rows,bar('category','count'),['Approximate one-mile radius, anonymised locations, not borough totals or safety scores. No crime forecasting.'])
 if k in ('food','business'):
  if not ls:raise ValueError('Specify a London borough for food business or hygiene data.')
  if len(ls)>1:raise ValueError('This module analyses one borough per query.')
  a=[{'RatingValue':str(i%6),'BusinessType':['Restaurant/Cafe/Canteen','Retailers - other','Takeaway/sandwich shop'][i%3]} for i in range(100)] if demo_mode else None
  if demo_mode:total=100
  else:a,total=fsa(b)
  field='RatingValue' if k=='food' else 'BusinessType';rows=counts(str(x.get(field,'Unknown')) for x in a);return result(k,mode,f'Distribution for {len(a)} establishments returned in {b} (provider total: {total if total is not None else "unknown"}).',rows,bar('category','count'),['First API page only; not a representative sample or complete business census.'])
 if k=='energy':
  p={'data':[{'from':'2025-01-01T12:00Z','to':'2025-01-01T12:30Z','regions':[{'regionid':13,'shortname':'London','intensity':{'forecast':125,'index':'moderate'},'generationmix':[{'fuel':'wind','perc':40},{'fuel':'gas','perc':35},{'fuel':'nuclear','perc':25}]}]}]} if demo_mode else fetch('https://api.carbonintensity.org.uk/regional');d=p['data'][0];r=next((x for x in d['regions'] if x['shortname'].lower()=='london'),None)
  if r is None:raise ValueError('London region not in provider response.')
  return result(k,mode,f"London regional carbon intensity forecast: {r['intensity']['forecast']} gCO₂/kWh ({r['intensity']['index']}); {d['from']} to {d['to']}.",r['generationmix'],bar('fuel','perc'),['Grid generation mix estimate, not household consumption.'])
 if k=='jobs':
  if any(x in s for x in ['average salary','most in demand','skill demand','trend','highest paying']):raise ValueError('Job module searches advertisements; market-wide skill or salary analytics are not implemented.')
  term=re.sub(r'\b(find|show|search|jobs?|in|london|for|please|what|are|the)\b',' ',s);term=' '.join(term.split())[:100] or 'data analyst'
  if demo_mode:a=[{'title':f'Demo {term.title()} {i}','company':{'display_name':'Synthetic Employer'},'salary_min':35000+i*1000,'salary_max':45000+i*1000} for i in range(1,6)];total=len(a)
  else:
   if not os.getenv('ADZUNA_APP_ID') or not os.getenv('ADZUNA_APP_KEY'):raise ValueError('Real job search needs ADZUNA_APP_ID and ADZUNA_APP_KEY in .env.')
   d=fetch('https://api.adzuna.com/v1/api/jobs/gb/search/1',{'app_id':os.environ['ADZUNA_APP_ID'],'app_key':os.environ['ADZUNA_APP_KEY'],'results_per_page':20,'where':'London','what':term});a=d['results'];total=d['count']
  rows=[{'title':x['title'],'company':x.get('company',{}).get('display_name'),'salary_min':x.get('salary_min'),'salary_max':x.get('salary_max'),'salary_predicted':x.get('salary_is_predicted'),'url':x.get('redirect_url')} for x in a];return result(k,mode,f'{total} provider matches for {term}; showing {len(rows)} listings.',rows,notes=['Search snapshot, not labour-market census or skill demand estimate. Salary may be provider-estimated.'])
 if k in ('population','fire'):
  cols=['borough','year','population'] if k=='population' else ['borough','year','response_seconds'];metric=cols[-1];d=pd.DataFrame([{'borough':x,'year':y,metric:(180000+i*4000+(y-2021)*1000 if k=='population' else 240+i*4+(y-2021)*2)} for i,x in enumerate(PLACES) for y in range(2021,2025)]) if demo_mode else load_table(k,cols);d[metric]=pd.to_numeric(d[metric],errors='coerce');d.year=pd.to_numeric(d.year,errors='coerce');d=d.dropna(subset=[metric,'year']);d=d[d[metric]>0];years=re.findall(r'\b20\d{2}\b',s);d=d[d.year.between(int(min(years)),int(max(years)))] if years else d[d.year==d.year.max()];d=d[d.borough.isin(ls)] if ls else d
  if d.empty:raise ValueError('No imported rows match.')
  g=d.groupby(['borough','year'])[metric].agg('sum' if k=='population' else 'median').reset_index();return result(k,mode,f'{"Population estimates" if k=="population" else "Historical median response seconds"} for {len(g)} borough-year records.',records(g),bar('borough',metric),['User-imported data in real mode; confirm year, source and coverage. Fire figures are research only, not emergency advice.'])
 if k=='knowledge':
  from .rag import search_with_method
  hits,method=search_with_method(q);return result(k,mode,f'Relevant methodology passages retrieved from the bundled documentation using {method}.',[{'topic':x['topic'],'passage':x['text'],'score':x['score']} for x in hits],notes=[f'{method} retrieval, not open-web search. Similarity scores are not confidence probabilities.'],citations=hits,retrieval_method=method)
 raise ValueError('Unsupported category')

def ask(question,mode='demo',category=None,previous=None,use_llm=False):
 if question.strip().casefold().startswith('research report:'):
  from .agent import run
  return run(question.strip(),mode,use_llm)
 q=question.strip();selected=[category] if category else [];router='selected category' if selected else 'local intent router';
 if not selected and use_llm:selected,router=ai_route(q)
 if not selected:selected=route(q)
 if not category and re.search(r'\b(and|also|as well as)\b',q.casefold()):
  combined=[]
  for part in re.split(r'\b(?:and|also|as well as)\b',q.casefold()):
   combined.extend(route(part))
  selected=list(dict.fromkeys(selected+combined))[:3]
 if not selected and previous in CATEGORIES:selected=[previous];router='previous category'
 if not selected:return {'question':q,'mode':mode,'router':router,'results':[],'message':'Choose a category or ask about one of the supported London datasets.'}
 out=[]
 for k in selected:
  try:out.append(answer(k,q,mode))
  except (ValueError,KeyError,TypeError,IndexError,StopIteration,OverflowError) as e:out.append(result(k,mode,str(e) if isinstance(e,ValueError) else 'Provider schema changed or data was incomplete.',notes=['No result fabricated.'],error=True))
 from .insights import insights
 for r in out:r['insights']=insights(r)
 response={'question':q,'mode':mode,'router':router,'results':out,'message':'Synthetic demonstration only.' if mode=='demo' else 'Results reflect provider or local imported data; check source and scope.'}
 if use_llm:
  from .generative import synthesize
  response['ai_answer'],response['ai_status']=synthesize(q,out,mode)
 return response
