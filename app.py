from pathlib import Path
from typing import Literal
from fastapi import FastAPI,HTTPException
from fastapi.responses import FileResponse,PlainTextResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel,Field
from londongpt.catalog import CATEGORIES,SOURCES
from londongpt.engine import ask
ROOT=Path(__file__).resolve().parent
app=FastAPI(title='LondonGPT',version='3.0.0',description='London open-data research and ML workbench')
app.mount('/static',StaticFiles(directory=ROOT/'static'),name='static')
class Query(BaseModel):
 question:str=Field(min_length=2,max_length=600)
 mode:Literal['demo','real']='demo'
 category:str|None=None
 previous:str|None=None
 use_llm:bool=False
@app.get('/')
def home():return FileResponse(ROOT/'static'/'index.html')
@app.get('/api/categories')
def categories():return [{'id':k,'name':v[0],'example':v[1],'source':SOURCES[k][0],'url':SOURCES[k][1]} for k,v in CATEGORIES.items()]
@app.post('/api/ask')
def query(q:Query):
 if q.category and q.category not in CATEGORIES:raise HTTPException(400,'Unknown category')
 return ask(**q.model_dump())
@app.get('/health')
def health():return {'status':'ok','categories':len(CATEGORIES)}
@app.get('/docs/methodology',response_class=PlainTextResponse)
def methodology():return (ROOT/'docs'/'methodology.md').read_text()

@app.get('/favicon.ico',include_in_schema=False)
def favicon():return FileResponse(ROOT/'static'/'favicon.svg',media_type='image/svg+xml')
@app.get('/api/capabilities')
def capabilities():
 from londongpt.generative import provider
 from londongpt.data import DATA
 return {'version':'3.0.0','provider':provider(),'models':{name:(DATA/(name+'.joblib')).exists() for name in ['housing','air','deep']},'datasets':{name:(DATA/(name+'.csv')).exists() for name in ['housing','air','population','fire']}}
