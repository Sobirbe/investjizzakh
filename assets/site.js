(function(){
const root=document.documentElement,$=s=>document.querySelectorAll(s),data=document.getElementById('pts');
if(data&&window.L){
 const P=JSON.parse(data.textContent),c=getComputedStyle(root),el=document.getElementById('map');el.textContent='';
 const map=L.map(el,{scrollWheelZoom:false});
 L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png',{maxZoom:18,attribution:'© OpenStreetMap contributors'}).addTo(map);
 const marks=P.map(p=>L.circleMarker([p[0],p[1]],{radius:9,weight:2,fillOpacity:1,color:c.getPropertyValue('--ink').trim(),fillColor:c.getPropertyValue('--free').trim()}).bindPopup(p[2]).addTo(map));
 map.fitBounds(P.map(p=>[p[0],p[1]]),{padding:[40,40]});
 $('[data-p]').forEach(b=>b.addEventListener('click',()=>{const i=+b.dataset.p,p=P[i];map.setView([p[0],p[1]],11);
  const d=document.createElement('div');d.textContent=b.dataset.n+', '+p[2].split(':')[0]+' (approximate)';marks[i].setPopupContent(d).openPopup();el.scrollIntoView({block:'center'})}));
}else $('[data-p]').forEach(b=>b.hidden=true);
const f=document.getElementById('filters');
if(f){f.hidden=false;const items=[...$('.firms li')],count=document.getElementById('count');
 const run=()=>{let n=0;items.forEach(li=>{const ok=['country','sector','status'].every(k=>!f.elements[k].value||li.dataset[k]===f.elements[k].value);li.hidden=!ok;n+=ok});count.textContent=n+' of '+items.length+' shown'+(n?'':'. Change a filter to see more.')};
 f.addEventListener('change',run);f.addEventListener('submit',e=>e.preventDefault());run()}
const form=document.getElementById('enq');
if(form){form.hidden=false;const st=document.getElementById('status');
 const fields=[...form.querySelectorAll('input,select,textarea')];
 const label=x=>x.parentElement.firstChild.textContent.replace(' (required)','').trim();
 const text=()=>fields.map(x=>label(x)+': '+x.value.trim()).join('\n');
 const check=x=>{let m='';if(x.required&&!x.value.trim())m='Fill in this field.';else if(!x.validity.valid)m=x.type==='email'?'Enter an email such as name@company.com.':'Enter a number of 0 or more.';
  x.parentElement.querySelector('.err').textContent=m;x.setAttribute('aria-invalid',!!m);return !m};
 const valid=()=>{const bad=fields.filter(x=>!check(x));if(bad.length){bad[0].focus();st.textContent='Check the marked fields.'}return !bad.length};
 fields.forEach(x=>x.addEventListener('input',()=>{if(x.getAttribute('aria-invalid')==='true')check(x)}));
 form.addEventListener('submit',e=>{e.preventDefault();if(!valid())return;st.textContent='Opening your email app. Send the message from there.';
  location.href='mailto:'+form.dataset.to+'?subject='+encodeURIComponent('Investment enquiry: Jizzakh')+'&body='+encodeURIComponent(text())});
 document.getElementById('copy').addEventListener('click',()=>{if(!valid())return;const no=()=>st.textContent='Copy failed. Use Open in email.';
  navigator.clipboard?navigator.clipboard.writeText(text()).then(()=>st.textContent='Copied',no):no()})}
})();
