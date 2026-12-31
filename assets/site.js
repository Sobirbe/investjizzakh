(function(){
const root=document.documentElement, $=s=>document.querySelectorAll(s);
function pal(p){root.dataset.palette=p;$('[data-pal]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.pal===p));paint()}
let marks=[],map;
function paint(){const c=getComputedStyle(root);marks.forEach(m=>m.setStyle({color:c.getPropertyValue('--ink').trim(),fillColor:c.getPropertyValue('--free').trim()}))}
const P=JSON.parse(document.getElementById('pts').textContent);
if(window.L){const el=document.getElementById('map');el.textContent='';
 map=L.map(el,{scrollWheelZoom:false});
 L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png',{maxZoom:18,attribution:'© OpenStreetMap contributors'}).addTo(map);
 marks=P.map(p=>L.circleMarker([p[0],p[1]],{radius:9,weight:2,fillOpacity:1}).bindPopup(p[2]).addTo(map));
 map.fitBounds(P.map(p=>[p[0],p[1]]),{padding:[40,40]});}
$('[data-p]').forEach(b=>b.addEventListener('click',()=>{if(!map)return;const i=+b.dataset.p,p=P[i];map.setView([p[0],p[1]],11);
 const d=document.createElement('div');d.textContent=b.dataset.n+', '+p[2].split(':')[0]+' (approximate)';marks[i].setPopupContent(d).openPopup();
 document.getElementById('map').scrollIntoView({block:'center'})}));
$('[data-pal]').forEach(b=>b.addEventListener('click',()=>pal(b.dataset.pal)));
pal(new URLSearchParams(location.search).get('p')==='b'?'b':'a');
document.getElementById('copy').addEventListener('click',()=>{const s=document.getElementById('status'),t=JSON.parse(document.getElementById('tpl').textContent);
 const no=()=>s.textContent='Copy failed. Use the email template.';
 navigator.clipboard?navigator.clipboard.writeText(t).then(()=>s.textContent='Copied',no):no()});
})();
