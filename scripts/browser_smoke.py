from fastapi.testclient import TestClient
from app import app
from playwright.sync_api import sync_playwright
from pathlib import Path
import json, os
client=TestClient(app)
root=Path('docs/screenshots')
root.mkdir(parents=True,exist_ok=True)
with sync_playwright() as p:
 browser=p.chromium.launch(executable_path=os.getenv('CHROMIUM_PATH'),headless=True,args=['--no-sandbox','--disable-dev-shm-usage'])
 page=browser.new_page(viewport={'width':1440,'height':960},device_scale_factor=1)
 errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 def serve(path,method,body):
  r=client.request(method,path,content=body,headers={'content-type':'application/json'} if method=='POST' else {})
  return {'status':r.status_code,'data':r.json()}
 page.expose_function('localApi',serve)
 page.evaluate("""() => {window.fetch=async(path,opt={})=>{const r=await window.localApi(path,opt.method||'GET',opt.body||null);return {ok:r.status>=200&&r.status<300,status:r.status,json:async()=>r.data}}}""")
 html=Path('static/index.html').read_text().replace('<link rel="stylesheet" href="/static/style.css">','<style>'+Path('static/style.css').read_text()+'</style>').replace('<script src="/static/app.js" defer></script>','')
 page.set_content(html);page.add_script_tag(content=Path('static/app.js').read_text());page.wait_for_selector('#categories button:nth-child(13)');page.screenshot(path=str(root/'home.png'))
 page.locator('#examples button').first.click();page.wait_for_selector('.result');assert page.locator('.result .chart').count()==1;page.screenshot(path=str(root/'housing.png'))
 page.get_by_text('View data table',exact=False).click();assert page.locator('.table').is_visible();page.locator('#new').click();page.locator('#deep-example').click();page.wait_for_selector('.result');assert 'Deep neural network' in page.locator('.result').inner_text();page.get_by_text('Model performance & evaluation',exact=True).click();page.screenshot(path=str(root/'deep-learning.png'))
 page.locator('#data-status').click();page.wait_for_selector('.cap-row');assert page.locator('.cap-row').count()==7;page.locator('#close-status').click();page.locator('#new').click()
 page.set_viewport_size({'width':390,'height':844});page.screenshot(path=str(root/'mobile.png'));page.locator('#menu').click();assert page.locator('#sidebar').evaluate('(e)=>e.classList.contains("open")');page.locator('#categories button').first.click();assert page.locator('#question').input_value();assert not page.locator('#sidebar').evaluate('(e)=>e.classList.contains("open")');assert not errors,errors
 print('PASS: desktop and mobile rendering, all 13 categories, housing chart and table, deep prediction and evaluation, data status dialog, new chat, sidebar, no JS page errors.')
 browser.close()
