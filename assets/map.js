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
const style=k=>{const on=f.elements.district.value===k;return{color:on?col('--accent'):col('--ink'),weight:on?3:1,fillColor:col('--accent'),fillOpacity:on?.18:.04}};
const bounds=L.geoJSON(geo,{style:x=>style(x.properties.k),onEachFeature:(x,l)=>{const k=x.properties.k;shapes[k]=l;centre[k]=l.getBounds().getCenter();
 l.bindTooltip(names[k]||'',{sticky:true});l.on('click',()=>{f.elements.district.value=f.elements.district.value===k?'':k;run(true)})}}).addTo(map);
map.fitBounds(bounds.getBounds(),{padding:[10,10]});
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
 Object.entries(shapes).forEach(([k,l])=>l.setStyle(style(k)));
 f.elements.bounds.checked?bounds.addTo(map):bounds.remove();
 if(zoom)map.fitBounds((d&&shapes[d]?shapes[d]:bounds).getBounds(),{padding:[10,10]})}
items.forEach(li=>{if(!at(li))return;const b=document.createElement('button');b.type='button';b.className='locate';b.textContent=document.getElementById('showon').textContent;
 b.addEventListener('click',()=>{const p=at(li);map.setView(p,10);show([li],p);el.scrollIntoView({block:'center'})});li.appendChild(b)});
f.addEventListener('input',e=>run(e.target.name==='district'));f.addEventListener('submit',e=>e.preventDefault());run()})();
