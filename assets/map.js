(function(){
const f=document.getElementById('mapf'),el=document.getElementById('imap');
if(!f||!window.L)return;
const geo=JSON.parse(document.getElementById('geo').textContent),items=[...document.querySelectorAll('.mlist li')],count=document.getElementById('mapn');
const css=getComputedStyle(document.documentElement),col=n=>css.getPropertyValue(n).trim(),names={};
[...f.elements.district.options].forEach(o=>names[o.value]=o.text);
const T=JSON.parse(document.getElementById('i18n').textContent);
f.hidden=false;el.textContent='';
const map=L.map(el,{scrollWheelZoom:false});
L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png',{maxZoom:18,attribution:'© OpenStreetMap contributors'}).addTo(map);
const shapes={},centre={};
const cards={};document.querySelectorAll('#dcards li').forEach(li=>cards[li.dataset.k]=li);
const panel=document.getElementById('dcard'),legend=document.getElementById('mlegend'),hint=panel.innerHTML,lang=document.documentElement.lang;
const fmt=v=>v.toLocaleString(lang==='ru'?'ru':lang==='uz'?'de':'en',{maximumFractionDigits:0});
const value=(k,m)=>{const v=cards[k]?.dataset[m];return v===undefined||v===''?null:+v};
let breaks=[];const shade=[.14,.34,.56,.8],bin=v=>breaks.filter(b=>v>b).length;
const style=k=>{const on=f.elements.district.value===k,m=f.elements.metric.value,v=m?value(k,m):null;
 return{color:on?col('--ink'):col('--ink'),weight:on?4:1,dashArray:m&&v===null?'4 4':null,fillColor:col('--accent'),fillOpacity:m?(v===null?0:shade[bin(v)]):on?.18:.04}};
const label=k=>{const m=f.elements.metric.value,v=m?value(k,m):null;return (names[k]||'')+(v===null?'':': '+fmt(v))};
function paint(){const m=f.elements.metric.value;legend.textContent='';legend.hidden=!m;breaks=[];
 if(m){const all=Object.keys(cards).map(k=>value(k,m)).filter(v=>v!==null).sort((a,b)=>a-b),n=all.length;
  breaks=[...new Set([1,2,3].map(i=>all[Math.max(0,Math.round(n*i/4)-1)]))].filter(b=>b<all[n-1]);
  const edges=[all[0],...breaks,all[n-1]];
  for(let i=0;i<=breaks.length;i++){const lo=i?all.find(v=>v>edges[i]):edges[0],hi=edges[i+1],li=document.createElement('li'),key=document.createElement('span');key.className='key';key.style.background=col('--accent');key.style.opacity=shade[i];li.append(key,' '+(lo===hi?fmt(lo):fmt(lo)+'–'+fmt(hi)));legend.appendChild(li)}}
 Object.entries(shapes).forEach(([k,l])=>{l.setStyle(style(k));l.setTooltipContent(label(k))})}
function card(k){panel.textContent='';if(!cards[k]){panel.innerHTML=hint;return}[...cards[k].children].forEach(c=>panel.appendChild(c.cloneNode(true)))}
const bounds=L.geoJSON(geo,{style:x=>style(x.properties.k),onEachFeature:(x,l)=>{const k=x.properties.k;shapes[k]=l;centre[k]=l.getBounds().getCenter();
 l.bindTooltip(names[k]||'',{sticky:true});l.on('mouseover',()=>{l.setStyle({weight:3});l.bringToFront()});l.on('mouseout',()=>l.setStyle(style(k)));l.on('click',()=>{f.elements.district.value=f.elements.district.value===k?'':k;run(true)})}}).addTo(map);
map.fitBounds(bounds.getBounds(),{padding:[10,10]});
const tags=L.layerGroup(Object.entries(centre).filter(([k])=>k!=='1708401').map(([k,p])=>L.marker(p,{interactive:false,keyboard:false,icon:L.divIcon({className:'dname',html:'<span></span>',iconSize:[110,16],iconAnchor:[55,-12]})}).on('add',e=>e.target.getElement().firstChild.textContent=names[k])));
const showTags=()=>f.elements.bounds.checked&&(map.getZoom()>=9||el.offsetWidth>=600)?tags.addTo(map):tags.remove();
map.on('zoomend resize',showTags);
const marks=L.layerGroup().addTo(map),offset={zone:[-14,0],inv:[0,-14],opp:[14,6]};
const at=li=>li.dataset.at?L.latLng(...li.dataset.at.split(',').map(Number)):centre[li.dataset.district];
const show=(list,latlng)=>{const box=document.createElement('div');box.className='pop';list.slice(0,8).forEach(li=>{const d=document.createElement('div');d.innerHTML=li.innerHTML;box.appendChild(d)});
 if(list.length>8){const d=document.createElement('p');d.textContent='+'+(list.length-8);box.appendChild(d)}
 L.popup({maxWidth:260,maxHeight:260}).setLatLng(latlng).setContent(box).openOn(map)};
function run(zoom){
 const v=n=>f.elements[n].value,q=v('q').trim().toLowerCase(),d=v('district');let n=0;const groups={};
 items.forEach(li=>{const ds=li.dataset,ok=f.elements[ds.layer].checked&&(!d||ds.district===d)&&(!v('sector')||ds.sector===v('sector'))&&(!v('status')||ds.status===v('status'))&&(!q||li.textContent.toLowerCase().includes(q));
  li.hidden=!ok;n+=ok;if(ok&&at(li)){const key=ds.layer+'|'+(ds.at||ds.district);(groups[key]=groups[key]||[]).push(li)}});
 count.textContent=T.count.replace('{n}',n).replace('{t}',items.length)+(n?'':T.none);
 marks.clearLayers();map.closePopup();
 Object.entries(groups).forEach(([key,list])=>{const layer=key.split('|')[0],p=at(list[0]);
  const m=L.marker(p,{icon:L.divIcon({className:'',html:'<span class="mk '+layer+'">'+(list.length>1?list.length:'')+'</span>',iconSize:[24,24],iconAnchor:[12-offset[layer][0],12-offset[layer][1]]}),keyboard:true,title:list.map(li=>li.querySelector('.t').textContent).slice(0,3).join(', ')});
  m.on('click',()=>show(list,p));marks.addLayer(m)});
 paint();card(d);showTags();
 f.elements.bounds.checked?bounds.addTo(map):bounds.remove();
 if(zoom)map.fitBounds((d&&shapes[d]?shapes[d]:bounds).getBounds(),{padding:[10,10]})}
items.forEach(li=>{if(!at(li))return;const b=document.createElement('button');b.type='button';b.className='locate';b.textContent=document.getElementById('showon').textContent;
 b.addEventListener('click',()=>{const p=at(li);map.setView(p,10);show([li],p);el.scrollIntoView({block:'center'})});li.appendChild(b)});
f.addEventListener('input',e=>run(e.target.name==='district'));
const big=document.getElementById('mbig'),bigText=big.textContent,smallText=document.getElementById('msmall').textContent;
big.addEventListener('click',()=>{const on=el.classList.toggle('big');big.textContent=on?smallText:bigText;big.setAttribute('aria-pressed',on);map.invalidateSize();run(true)});
document.getElementById('mreset').addEventListener('click',()=>{f.elements.district.value='';run(true)});
const want=new URLSearchParams(location.search).get('district');if(want&&shapes[want])f.elements.district.value=want;f.addEventListener('submit',e=>e.preventDefault());run(!!f.elements.district.value)})();
