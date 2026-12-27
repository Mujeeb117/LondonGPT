const $=id=>document.getElementById(id);let catalog=[],previous=null,previousQuestion=null,busy=false;const E=(tag,text,cls)=>{const n=document.createElement(tag);if(text!==undefined)n.textContent=text;if(cls)n.className=cls;return n};const num=x=>typeof x==='number'?x.toLocaleString('en-GB',{maximumFractionDigits:2}):x==null?'—':String(x);function link(label,url){const a=E('a',label);try{const u=new URL(url,location.origin);if(['http:','https:'].includes(u.protocol)){a.href=u.href;a.target='_blank';a.rel='noopener noreferrer'}}catch{}return a}
const icons={housing:'⌂',transport:'⇄',cycling:'◉',air:'≋',weather:'☀',crime:'◇',food:'✓',business:'▤',energy:'ϟ',jobs:'▣',population:'♙',fire:'♨',knowledge:'ⓘ'};
function icon(id){const n=E('span',icons[id]||'•','topic-icon');n.setAttribute('aria-hidden','true');return n}
function sidebar(open){$('sidebar').classList.toggle('open',open);$('scrim').hidden=!open;$('menu').setAttribute('aria-expanded',String(open))}
function choose(id){$('category').value=id;$('header-topic').textContent=catalog.find(x=>x.id===id)?.name||'Ask about London';document.querySelectorAll('#categories button').forEach(b=>{const a=b.dataset.topic===id;b.classList.toggle('active',a);b.setAttribute('aria-pressed',String(a))})}
function preset(c,submit=false){if(busy)return;choose(c.id);$('question').value=c.example;sidebar(false);$('question').focus();if(submit)$('composer').requestSubmit()}
async function init(){try{const r=await fetch('/api/categories');if(!r.ok)throw Error();catalog=await r.json();$('count').textContent=catalog.length;catalog.forEach(c=>{const b=E('button');b.dataset.topic=c.id;b.setAttribute('aria-pressed','false');b.append(icon(c.id),E('span',c.name));b.onclick=()=>preset(c);$('categories').append(b);const o=E('option',c.name);o.value=c.id;$('category').append(o)});for(const id of ['housing','transport','air','jobs']){const c=catalog.find(x=>x.id===id);if(!c)continue;const b=E('button'),copy=E('span');copy.append(E('strong',c.name),E('span',c.example,'example-text'));b.append(icon(c.id),copy,E('span','↗','arrow'));b.onclick=()=>preset(c,true);$('examples').append(b)}}catch{$('status').textContent='Topics unavailable';$('examples').append(E('p','Could not load topics. Refresh to try again.','error-text'))}}
function chart(rows,spec,category){
 const valid=rows.filter(r=>r[spec.y]!=null&&Number.isFinite(Number(r[spec.y])));
 if(spec.type==='bar'&&valid.length&&valid.every(r=>Number(r[spec.y])>=0)){
  const chart=E('div',undefined,'chart category-chart');
  const shown=valid.slice(0,15), max=Math.max(1,...shown.map(r=>Number(r[spec.y])));
  const money=category==='housing'&&['median','mean','price'].includes(spec.y);
  chart.setAttribute('role','group'); chart.setAttribute('aria-label',spec.y+' by '+spec.x);
  chart.append(E('strong',money?'Registered sale price (£)':spec.y.replaceAll('_',' '),'chart-heading'));
  shown.forEach(r=>{
   const row=E('div',undefined,'bar-row'), label=E('div',num(r[spec.x]),'bar-name');
   const track=E('div',undefined,'bar-track'), fill=E('div',undefined,'bar-fill');
   fill.style.width=(Number(r[spec.y])/max*100)+'%'; track.append(fill);track.setAttribute('aria-hidden','true');
   const value=E('span',(money?'£':'')+num(r[spec.y]),'bar-value');row.append(label,track,value);chart.append(row);
  });
  if(valid.length>shown.length)chart.append(E('small','Showing '+shown.length+' of '+valid.length+' chart rows. Full data below.'));
  return chart;
 }
 return svgChart(rows,spec,category);
}
function svgChart(rows,spec,category){const price=category==='housing'&&['median','mean','price'].includes(spec.y);const display=v=>price?'£'+num(Math.round(v)):num(v);const axisTitle=price?(spec.y==='median'?'Median sale price (£)':'Sale price (£)'):spec.y.replaceAll('_',' ');const valid=rows.filter(r=>r[spec.y]!=null&&Number.isFinite(Number(r[spec.y]))).slice(0,spec.type==='line'?72:15);if(!valid.length)return E('div');const svg=document.createElementNS('http://www.w3.org/2000/svg','svg');svg.setAttribute('viewBox','0 0 700 240');svg.setAttribute('class','chart');svg.setAttribute('role','img');svg.setAttribute('aria-label',spec.y+' by '+spec.x);function s(tag,attrs,t){const n=document.createElementNS(svg.namespaceURI,tag);Object.entries(attrs).forEach(([k,v])=>n.setAttribute(k,v));if(t!==undefined)n.textContent=t;svg.append(n);return n}const max=Math.max(1,...valid.map(r=>Number(r[spec.y]))),min=Math.min(0,...valid.map(r=>Number(r[spec.y])));const range=max-min||1;const x=i=>66+(i+.5)*610/valid.length,y=v=>196-(v-min)/range*170;for(let i=0;i<=4;i++){let v=min+range*i/4;s('line',{x1:64,x2:680,y1:y(v),y2:y(v),stroke:'#dde7df'});s('text',{x:58,y:y(v)+4,fill:'#52655a','font-size':10,'text-anchor':'end'},display(v))}if(spec.type==='line'){s('polyline',{points:valid.map((r,i)=>x(i)+','+y(Number(r[spec.y]))).join(' '),fill:'none',stroke:'#39896b','stroke-width':2.5});}else valid.forEach((r,i)=>{let w=Math.min(42,610/valid.length*.64),v=Number(r[spec.y]);let a=s('rect',{x:x(i)-w/2,y:Math.min(y(v),y(0)),width:w,height:Math.max(1,Math.abs(y(v)-y(0))),fill:'#39896b',rx:3});const t=document.createElementNS(svg.namespaceURI,'title');t.textContent=r[spec.x]+': '+display(v);a.append(t);if(valid.length<=5&&v>=0)s('text',{x:x(i),y:Math.max(24,y(v)-6),fill:'#355548','font-size':11,'font-weight':600,'text-anchor':'middle'},display(v))});valid.forEach((r,i)=>{if(i%Math.ceil(valid.length/6)===0)s('text',{x:x(i),y:213,fill:'#52655a','font-size':10,'text-anchor':'middle'},/^\d{4}-\d{2}-\d{2}T/.test(String(r[spec.x]))?String(r[spec.x]).slice(11,16):String(r[spec.x]).slice(0,15))});s('text',{x:66,y:13,fill:'#355548','font-size':11},axisTitle);return svg}
function table(rows){const wrap=E('div',undefined,'table'),t=E('table'),head=E('thead'),tr=E('tr'),cols=[...new Set(rows.flatMap(Object.keys))];cols.forEach(k=>{const th=E('th',({salary_min:'Salary min (£)',salary_max:'Salary max (£)',salary_predicted:'Salary source'})[k]||k.replaceAll('_',' '));th.scope='col';tr.append(th)});head.append(tr);t.append(head);const body=E('tbody');rows.forEach(row=>{const tr=E('tr');cols.forEach(k=>{const td=E('td');if(k==='url'&&row[k])td.append(link('Open listing ↗',row[k]));else if(k==='salary_predicted')td.textContent=[1,'1',true].includes(row[k])?'Provider estimate':[0,'0',false].includes(row[k])?'Not flagged as estimated':'Unknown';else if(['salary_min','salary_max'].includes(k)&&row[k]!=null)td.textContent='£'+num(row[k]);else td.textContent=num(row[k]);tr.append(td)});body.append(tr)});t.append(body);wrap.append(t);return wrap}
function download(data){const blob=new Blob([JSON.stringify(data,null,2)],{type:'application/json'}),url=URL.createObjectURL(blob),a=E('a');a.href=url;a.download='londongpt-result.json';a.click();setTimeout(()=>URL.revokeObjectURL(url),500)}function disclosure(label,content){const d=E('details');d.append(E('summary',label),content);return d}
function render(r){const box=E('article',undefined,'result');box.append(E('span',r.error?'Data unavailable':r.mode==='demo'?'Demo · fictional data':'Real source','tag '+(r.error?'error':r.mode==='real'?'real':'')),E('h2',r.title),E('p',r.summary));if(r.insights?.length){const list=E('ul',undefined,'insights');r.insights.forEach(t=>list.append(E('li',t)));box.append(list)}if(r.prediction){const m=E('div',undefined,'metric');[['Estimated price','£'+num(r.prediction.estimate)],['Estimated range','£'+num(r.prediction.lower)+' – £'+num(r.prediction.upper)],['Average model error','£'+num(r.prediction.evaluation?.model?.MAE)]].forEach(([a,b])=>{const d=E('div');d.append(E('small',a),E('strong',b));m.append(d)});box.append(m)}const rows=r.rows||[];if(r.chart&&rows.length)box.append(chart(rows,r.chart,r.category));if(rows.length)box.append(r.chart?disclosure('View data table ('+rows.length+' rows)',table(rows)):table(rows));if(r.evaluation||r.prediction?.evaluation){const ev=r.evaluation||r.prediction.evaluation;const detail=E('div');const scores=E('div',undefined,'metric');const candidates=ev.model?[['Model MAE',ev.model.MAE],['Baseline MAE',ev.median_baseline?.MAE],['R²',ev.model.R2]]:ev.one_step_model?[['One-step MAE',ev.one_step_model.MAE],['Persistence MAE',ev.persistence_baseline?.MAE]]:[['24-hour MAE',ev.holdout_24h_MAE],['Baseline MAE',ev.seasonal_naive_MAE],['Test windows',ev.test_windows]];candidates.forEach(([a,b])=>{if(b==null)return;const d=E('div');d.append(E('small',a),E('strong',num(b)));scores.append(d)});detail.append(scores,disclosure('Full evaluation details',E('pre',JSON.stringify(ev,null,2))));box.append(disclosure('Model performance & evaluation',detail))};if(r.notes?.length){const ul=E('ul',undefined,'notes');r.notes.forEach(n=>ul.append(E('li',n)));const limits=disclosure('Important limitations',ul);limits.open=true;box.append(limits)}const src=E('div',undefined,'source');src.append(document.createTextNode('Source: '),link(r.source.name,r.source.url),E('div','Retrieved (UTC): '+r.retrieved_at));box.append(src);const actions=E('div',undefined,'actions'),b=E('button','Download result');b.onclick=()=>download(r);actions.append(b);box.append(actions);return box}
$('composer').onsubmit=async e=>{e.preventDefault();if(busy)return;const q=$('question').value.trim();if(q.length<2){$('status').textContent='Enter a question';return}busy=true;$('send').disabled=true;$('new').disabled=true;$('mode').disabled=true;$('status').textContent='Analysing…';$('welcome').hidden=true;const turn=E('div',undefined,'turn'),reply=E('div',undefined,'response'),label=E('div',undefined,'assistant-label'),load=E('div','Looking up the data','loading');label.append(E('span','L','logo'),E('span','LondonGPT'));reply.append(label,load);turn.append(E('div',q,'user'),reply);$('chat').append(turn);$('question').value='';turn.scrollIntoView({block:'start'});try{const r=await fetch('/api/ask',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({question:q,mode:$('mode').value,category:$('category').value||null,previous,previous_question:previousQuestion,use_llm:$('llm').checked})});if(!r.ok)throw Error();const data=await r.json();load.remove();if(data.interpreted_question)reply.append(E('p','Interpreted question: '+data.interpreted_question,'reply-note'));if(!data.results.length){reply.append(E('div',data.message,'empty-answer'))}else{if(data.ai_answer){const ai=E('article',undefined,'ai-summary');ai.append(E('span','✳ AI explanation · '+data.ai_answer.provider,'ai-label'),E('p',data.ai_answer.text),E('small','Based on '+data.ai_answer.citations.map(id=>catalog.find(c=>c.id===id)?.name||id).join(', ')+'. Verify against the evidence below. '+(data.mode==='demo'?'Fictional demo data.':'')));reply.append(ai)}else if(data.ai_status){reply.append(E('p',data.ai_status,'reply-note'))}data.results.forEach(x=>reply.append(render(x)));const successful=data.results.filter(x=>!x.error);previous=successful.length===1?successful[0].category:null;previousQuestion=successful.length?data.context_question||q:null;reply.append(E('small',data.message,'reply-note'))}choose('')}catch{load.remove();reply.append(E('p','Could not complete this request. Check your server or internet connection and try again.','error-text'));$('question').value=q}finally{busy=false;$('send').disabled=false;$('new').disabled=false;$('mode').disabled=false;$('status').textContent='Ready';turn.scrollIntoView({behavior:'smooth',block:'start'})}};
$('new').onclick=()=>{if(busy)return;document.querySelectorAll('.turn').forEach(x=>x.remove());$('welcome').hidden=false;previous=null;previousQuestion=null;choose('');$('question').value='';$('status').textContent='Ready';sidebar(false);$('chat').scrollTop=0;$('question').focus()};
$('mode').onchange=()=>{const real=$('mode').value==='real';$('notice').classList.toggle('live',real);$('notice-text').textContent=real?'Real data mode. Some topics require imported datasets or API credentials.':'Demo data is fictional. Switch to Real data for live or imported sources.';previous=null;previousQuestion=null};
$('category').onchange=()=>choose($('category').value);$('menu').onclick=()=>sidebar(!$('sidebar').classList.contains('open'));$('scrim').onclick=()=>sidebar(false);$('browse').onclick=()=>{if(matchMedia('(max-width:800px)').matches)sidebar(true);else{$('categories').querySelector('button')?.focus();$('categories').querySelector('button')?.scrollIntoView({block:'nearest'})}};document.addEventListener('keydown',e=>{if(e.key==='Escape')sidebar(false)});$('question').onkeydown=e=>{if(e.key==='Enter'&&!e.shiftKey&&!e.isComposing){e.preventDefault();$('composer').requestSubmit()}};
$('deep-example').onclick=()=>{if(busy)return;choose('air');$('question').value='Forecast PM2.5 using the deep learning neural network';$('composer').requestSubmit()};
$('data-status').onclick=async()=>{sidebar(false);const panel=$('capabilities');panel.replaceChildren(E('p','Checking local files…'));$('status-dialog').showModal();try{const r=await fetch('/api/capabilities');if(!r.ok)throw Error();const c=await r.json();panel.replaceChildren();for(const [title,values] of [['Imported data',c.datasets],['Trained real models',c.models]]){panel.append(E('h3',title));Object.entries(values).forEach(([key,ok])=>{const row=E('div',undefined,'cap-row');row.append(E('span',key),E('strong',ok?'Available':'Not installed',ok?'cap-ok':'cap-missing'));panel.append(row)})}panel.append(E('p','Generative AI: '+(c.provider||'Not configured')))}catch{panel.replaceChildren(E('p','Status unavailable. Try again.'))}};
$('close-status').onclick=()=>$('status-dialog').close();
init();

// LondonGPT Workspace 4 — presentation-only controls.
(() => {
  const search = document.getElementById('topic-search');
  const nav = document.getElementById('categories');
  const empty = document.getElementById('topic-empty');
  const quick = document.getElementById('ai-quick');
  const llm = document.getElementById('llm');
  const settings = document.querySelector('.settings');
  function filterTopics() {
    const term = search.value.trim().toLocaleLowerCase();
    const buttons = [...nav.querySelectorAll('button')];
    let count = 0;
    for (const button of buttons) {
      const match = button.textContent.toLocaleLowerCase().includes(term);
      button.hidden = !match;
      if (match) count++;
    }
    empty.hidden = !term || count > 0 || !buttons.length;
  }
  search.addEventListener('input', filterTopics);
  new MutationObserver(filterTopics).observe(nav, {childList:true});
  document.getElementById('new').addEventListener('click', () => {search.value=''; filterTopics();});
  document.getElementById('browse').addEventListener('click', () => {search.value=''; filterTopics(); search.focus();});
  function syncAI() {
    quick.setAttribute('aria-pressed', String(llm.checked));
    quick.textContent = llm.checked ? '✳ AI on' : '✳ AI off';
    quick.title = llm.checked ? 'Disable AI explanations' : 'Enable AI explanations';
  }
  quick.addEventListener('click', () => {
    if (!llm.checked) {
      settings.open = true;
      llm.focus();
      return; // enable via the setting beside its privacy notice
    }
    llm.checked = false;
    llm.dispatchEvent(new Event('change', {bubbles:true}));
  });
  llm.addEventListener('change', syncAI);
  syncAI();
  document.addEventListener('click', event => {
    if (settings.open && !settings.contains(event.target) && !quick.contains(event.target)) settings.open=false;
  });
  document.addEventListener('keydown', event => {
    if(event.key === 'Escape' && settings.open){settings.open=false;settings.querySelector('summary').focus();}
  });
})();
