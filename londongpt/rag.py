from functools import lru_cache
from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
@lru_cache(maxsize=1)
def index():
 p=Path(__file__).resolve().parents[1]/'docs'/'methodology.md';chunks=[]
 for block in p.read_text().split('\n## ')[1:]:
  title,_,body=block.partition('\n');chunks.append((title,body.strip()))
 v=TfidfVectorizer(ngram_range=(1,2),stop_words='english');mat=v.fit_transform([a+' '+b for a,b in chunks]);return chunks,v,mat

def search(q):
 chunks,v,m=index();scores=cosine_similarity(v.transform([q]),m)[0];return [{'topic':chunks[i][0],'text':chunks[i][1],'score':round(float(scores[i]),3),'source':'/docs/methodology'} for i in scores.argsort()[::-1][:3] if scores[i]>0]
