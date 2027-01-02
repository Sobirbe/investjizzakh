(function(){
const T=JSON.parse(document.getElementById('i18n').textContent);
let map=null,marks=[];
const root=document.documentElement,$=s=>document.querySelectorAll(s),data=document.getElementById('pts');
if(data&&window.L&&document.getElementById('map')){
 const P=JSON.parse(data.textContent),c=getComputedStyle(root),el=document.getElementById('map');el.textContent='';
 map=L.map(el,{scrollWheelZoom:false});
 L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png',{maxZoom:18,attribution:'© OpenStreetMap contributors'}).addTo(map);
 marks=P.map(p=>L.circleMarker([p[0],p[1]],{radius:9,weight:2,fillOpacity:1,color:c.getPropertyValue('--ink').trim(),fillColor:c.getPropertyValue('--free').trim()}).bindPopup(p[2]).addTo(map));
 map.fitBounds(P.map(p=>[p[0],p[1]]),{padding:[40,40]});
 $('[data-p]').forEach(b=>b.addEventListener('click',()=>{const i=+b.dataset.p,p=P[i];map.setView([p[0],p[1]],11);
  const d=document.createElement('div');d.textContent=b.dataset.n+', '+p[2].split(':')[0]+T.approx;marks[i].setPopupContent(d).openPopup();el.scrollIntoView({block:'center'})}));
}else $('[data-p]').forEach(b=>b.hidden=true);
const btn=document.querySelector('.menubtn'),hd=document.querySelector('header'),dd=[...$('nav details')];
btn.hidden=false;hd.classList.add('js');
const shut=keep=>dd.forEach(d=>{if(d!==keep)d.open=false});
btn.addEventListener('click',()=>btn.setAttribute('aria-expanded',hd.classList.toggle('open')));
dd.forEach(d=>d.addEventListener('toggle',()=>{if(d.open)shut(d)}));
document.addEventListener('click',e=>{if(!e.target.closest('nav details'))shut();if(e.target.closest('nav a')){shut();hd.classList.remove('open');btn.setAttribute('aria-expanded','false')}});
document.addEventListener('keydown',e=>{if(e.key!=='Escape')return;const d=dd.find(x=>x.open);if(d){shut();d.querySelector('summary').focus()}else if(hd.classList.contains('open')){hd.classList.remove('open');btn.setAttribute('aria-expanded','false');btn.focus()}});
$('.printbtn').forEach(b=>{b.hidden=false;b.addEventListener('click',()=>print())});
const f=document.getElementById('filters'),body=document.querySelector('.opps tbody');
if(f&&body){f.hidden=false;const all=[...body.rows],count=document.getElementById('count');
 const run=()=>{const v=k=>f.elements[k]?.value||'',q=v('q').trim().toLowerCase(),key=v('sort');let n=0;
  const order=key?[...all].sort((a,b)=>b.dataset[key]-a.dataset[key]):all;
  order.forEach(r=>{const ok=['sector','district','size','class'].every(k=>!v(k)||r.dataset[k]===v(k))&&(!q||r.textContent.toLowerCase().includes(q));r.hidden=!ok;n+=ok;body.appendChild(r)});
  count.textContent=T.count.replace('{n}',n).replace('{t}',all.length)+(n?'':T.none)};
 f.addEventListener('input',run);f.addEventListener('reset',()=>setTimeout(run));f.addEventListener('submit',e=>e.preventDefault());run()}
else if(f){f.hidden=false;const items=[...$('.firms li')],count=document.getElementById('count');
 const rows=[...$('.coords li')].map(li=>({li,i:+li.dataset.i,span:li.firstElementChild,full:li.firstElementChild.textContent}));
 const sync=shown=>rows.forEach(r=>{const names=shown.filter(x=>x.dataset.point===String(r.i)).map(x=>x.dataset.short),all=items.filter(x=>x.dataset.point===String(r.i)).length;
  r.li.hidden=!names.length;const sep=r.full.includes('：')?'：':': ',text=names.length===all?r.full:r.full.split(sep)[0]+sep+names.join(', ');r.span.textContent=text;
  if(!map)return;if(names.length){marks[r.i].setPopupContent(text).addTo(map)}else marks[r.i].remove()});
 const run=()=>{let n=0;items.forEach(li=>{const ok=['country','sector','status'].every(k=>!f.elements[k].value||(k==='country'?li.dataset.country.split('|').includes(f.elements[k].value):li.dataset[k]===f.elements[k].value));li.hidden=!ok;n+=ok});sync(items.filter(li=>!li.hidden));count.textContent=T.count.replace('{n}',n).replace('{t}',items.length)+(n?'':T.none)};
 f.addEventListener('change',run);f.addEventListener('submit',e=>e.preventDefault());run()}
const form=document.getElementById('enq');
if(form){form.hidden=false;const st=document.getElementById('status');
 const fields=[...form.querySelectorAll('input,select,textarea')];
 const label=x=>x.parentElement.firstChild.textContent.replace(T.req,'').trim();
 const text=()=>fields.map(x=>label(x)+': '+(x.name==='project'?(x.value&&x.selectedOptions[0].text):x.value.trim())).join('\n');
 const proj=form.elements.project,want=new URLSearchParams(location.search).get('project');
 if([...proj.options].some(o=>o.value===want))proj.value=want;
 const check=x=>{let m='';if(x.required&&!x.value.trim())m=T.fill;else if(!x.validity.valid)m=x.type==='email'?T.email:T.num;
  x.parentElement.querySelector('.err').textContent=m;x.setAttribute('aria-invalid',!!m);return !m};
 const valid=()=>{const bad=fields.filter(x=>!check(x));if(bad.length){bad[0].focus();st.textContent=T.check}return !bad.length};
 fields.forEach(x=>x.addEventListener('input',()=>{if(x.getAttribute('aria-invalid')==='true')check(x)}));
 form.addEventListener('submit',e=>{e.preventDefault();if(!valid())return;st.textContent=T.opening;
  location.href='mailto:'+form.dataset.to+'?subject='+encodeURIComponent(T.subject+(proj.value?', '+proj.value:''))+'&body='+encodeURIComponent(text())});
 document.getElementById('copy').addEventListener('click',()=>{if(!valid())return;const no=()=>st.textContent=T.copyfail;
  navigator.clipboard?navigator.clipboard.writeText(text()).then(()=>st.textContent=T.copied,no):no()})}
})();
(function(){
const $=(s,r=document)=>[...r.querySelectorAll(s)],lang=document.documentElement.lang,ui=$('#ui li').map(x=>x.textContent);
const [hide,sortBy,original,details,availBtn,totalBtn,totalTitle,tapHint]=ui,comma=lang==='ru'||lang==='uz';
const el=(tag,cls,text)=>{const n=document.createElement(tag);if(cls)n.className=cls;if(text!=null)n.textContent=text;return n};
const num=t=>{t=t.replace(/[≈$%+\s]/g,'');t=comma?t.replace(',','.'):t.replace(/,/g,'');return /^-?\d/.test(t)?parseFloat(t):NaN};
const sb=document.querySelector('.srcbtn');
if(sb&&!document.body.classList.contains('keepsrc')&&document.querySelector('main a.src')){const show=sb.textContent;
 // hide the brackets, commas and stray full stops left around a hidden source link
 const wrap=(node,from,to)=>{const r=document.createRange();r.setStart(node,from);r.setEnd(node,to);r.surroundContents(el('span','x'))};
 $('main a.src').forEach(a=>{const p=a.previousSibling,n=a.nextSibling;
  if(n&&n.nodeType===3&&/^[)）]/.test(n.data)&&p&&p.nodeType===3){const m=p.data.match(/\s*[(（]$/);
   if(m){wrap(n,0,1);wrap(p,m.index,p.data.length)}else{const c=p.data.match(/[,，、]\s*$/);if(c)wrap(p,c.index,p.data.length)}}
  else if(n&&n.nodeType===3&&/^[.。]/.test(n.data)){let q=a.previousSibling;while(q&&(q.nodeType===3?!q.data.trim():q.matches('a.src')))q=q.previousSibling;if(!q)wrap(n,0,1)}});
 const set=on=>{document.body.classList.toggle('hidesrc',!on);sb.textContent=on?hide:show;sb.setAttribute('aria-pressed',on)};set(false);sb.hidden=false;sb.addEventListener('click',()=>set(document.body.classList.contains('hidesrc')))}
$('main table').forEach(t=>{const body=t.tBodies[0],head=t.tHead&&t.tHead.rows[0];if(!head||!body)return;const rows=[...body.rows];
 if(rows.length>=4&&!t.dataset.plot?.startsWith('rows')){
  const ths=[...head.cells],names=ths.map(h=>h.textContent);let sel;
  const sort=(i,dir)=>{const val=r=>r.cells[i].textContent.trim(),order=i<0?rows:[...rows].sort((a,b)=>{const x=num(val(a)),y=num(val(b));
     if(isNaN(x)&&isNaN(y))return dir*val(a).localeCompare(val(b),lang);if(isNaN(x))return 1;if(isNaN(y))return -1;return dir*(x-y)});
   order.forEach(r=>body.appendChild(r));ths.forEach((h,k)=>h.setAttribute('aria-sort',k===i?(dir>0?'ascending':'descending'):'none'))};
  ths.forEach((h,i)=>{if(h.classList.contains('s'))return;const b=el('button','sortbtn',names[i]);b.type='button';h.textContent='';h.appendChild(b);
   b.addEventListener('click',()=>sort(i,h.getAttribute('aria-sort')==='ascending'?-1:1))});
  if(t.classList.contains('data')&&!t.classList.contains('opps')){const lab=el('label','sortsel',sortBy+' ');sel=el('select');sel.add(new Option(original,'-1'));
   names.forEach((n,i)=>{if(!ths[i].classList.contains('s')){sel.add(new Option(n+' ↑',i+':1'));sel.add(new Option(n+' ↓',i+':-1'))}});
   sel.addEventListener('change',()=>{const [i,d]=sel.value.split(':');sort(+i,+d||1)});lab.appendChild(sel);t.before(lab)}}
 const mode=t.dataset.plot;if(!mode)return;
 const cells=[...head.cells].map(h=>h.textContent),label=r=>r.cells[0].textContent;
 const series=mode==='cols'?cells.slice(1).map((n,i)=>({name:n,pts:()=>rows.map(r=>[label(r),r.cells[i+1].textContent])}))
  :rows.map(r=>({name:label(r),pts:()=>cells.slice(1).map((n,i)=>[n,r.cells[i+1].textContent])}));
 const box=el('div','plot'),tabs=el('div','tabs'),bars=el('ul','bars');box.append(tabs,bars);
 const draw=k=>{[...tabs.children].forEach((b,i)=>b.setAttribute('aria-pressed',i===k));const pts=series[k].pts(),max=Math.max(...pts.map(p=>num(p[1])||0));bars.textContent='';
  pts.forEach((p,i)=>{const li=el('li',mode==='rows'&&i===0?'me':''),track=el('span','track'),fill=el('i');fill.style.width=(max?Math.max(0,num(p[1])||0)/max*100:0)+'%';track.appendChild(fill);
   li.append(el('span','',p[0]),track,el('b','',p[1]));bars.appendChild(li)})};
 series.forEach((x,i)=>{const b=el('button','',x.name);b.type='button';b.addEventListener('click',()=>draw(i));tabs.appendChild(b)});
 const charts=mode==='cols'&&document.querySelector('.charts');if(charts){charts.textContent='';charts.className='';charts.appendChild(box)}else t.before(box);draw(0)});
$('svg.choro').forEach(svg=>{const marks=$('a[data-z]',svg),title=svg.previousElementSibling,free=title.textContent;
 const panel=el('div','zinfo');panel.setAttribute('role','status');panel.textContent=tapHint;
 const switcher=el('div','tabs');[[availBtn,'free'],[totalBtn,'total']].forEach(([name,key],i)=>{const b=el('button','',name);b.type='button';b.setAttribute('aria-pressed',!i);
  b.addEventListener('click',()=>{[...switcher.children].forEach(x=>x.setAttribute('aria-pressed',x===b));title.textContent=i?totalTitle:free;
   marks.forEach(a=>{const v=+a.dataset[key];a.setAttribute('class',v>=600?'d3':v>=200?'d2':'d1');const n=v.toFixed(1);svg.querySelector('text.big[data-z="'+a.dataset.z+'"]').textContent=comma?n.replace('.',','):n})});switcher.appendChild(b)});
 title.after(switcher);svg.after(panel);
 const row=z=>document.getElementById('zone-'+z);
 const pick=a=>{marks.forEach(m=>{m.classList.toggle('sel',m===a);row(m.dataset.z)?.classList.toggle('sel',m===a)});
  const link=el('a','',details);link.href=a.getAttribute('href');panel.textContent='';panel.append(el('p','',a.getAttribute('aria-label')),link)};
 marks.forEach(a=>{a.addEventListener('click',e=>{e.preventDefault();pick(a)});a.addEventListener('mouseenter',()=>pick(a));a.addEventListener('focus',()=>pick(a));
  row(a.dataset.z)?.addEventListener('mouseenter',()=>pick(a));row(a.dataset.z)?.addEventListener('click',()=>pick(a))})});
})();
