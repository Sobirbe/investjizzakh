(function(){
const T=JSON.parse(document.getElementById('i18n').textContent);
let map=null,marks=[];
const root=document.documentElement,$=s=>document.querySelectorAll(s),data=document.getElementById('pts');
if(data&&window.L){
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
 const run=()=>{const v=k=>f.elements[k].value,q=v('q').trim().toLowerCase(),key=v('sort');let n=0;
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
 const text=()=>fields.map(x=>label(x)+': '+x.value.trim()).join('\n');
 const check=x=>{let m='';if(x.required&&!x.value.trim())m=T.fill;else if(!x.validity.valid)m=x.type==='email'?T.email:T.num;
  x.parentElement.querySelector('.err').textContent=m;x.setAttribute('aria-invalid',!!m);return !m};
 const valid=()=>{const bad=fields.filter(x=>!check(x));if(bad.length){bad[0].focus();st.textContent=T.check}return !bad.length};
 fields.forEach(x=>x.addEventListener('input',()=>{if(x.getAttribute('aria-invalid')==='true')check(x)}));
 form.addEventListener('submit',e=>{e.preventDefault();if(!valid())return;st.textContent=T.opening;
  location.href='mailto:'+form.dataset.to+'?subject='+encodeURIComponent(T.subject)+'&body='+encodeURIComponent(text())});
 document.getElementById('copy').addEventListener('click',()=>{if(!valid())return;const no=()=>st.textContent=T.copyfail;
  navigator.clipboard?navigator.clipboard.writeText(text()).then(()=>st.textContent=T.copied,no):no()})}
})();
