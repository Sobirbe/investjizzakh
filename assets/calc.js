(function(){
'use strict';
const npv=(r,f)=>!(r>-1)?NaN:f.reduce((a,v,t)=>a+v/Math.pow(1+r,t),0);
function irr(f){const roots=[];let a=-0.99,fa=npv(a,f);
 for(let b=-0.98;b<=10.001;b+=0.01){const fb=npv(b,f);
  if(fa===0)roots.push(a);else if(fa*fb<0){let lo=a,hi=b,flo=fa;for(let i=0;i<60;i++){const m=(lo+hi)/2,fm=npv(m,f);if(flo*fm<=0)hi=m;else{lo=m;flo=fm}}roots.push((lo+hi)/2)}a=b;fa=fb}
 return roots}
function payback(f){let c=0,res=null;for(let t=0;t<f.length;t++){const p=c;c+=f[t];if(c<-1e-9)res=null;else if(res===null)res=t===0?0:t-1+(-p)/f[t]}return res}
function flows(p,dr,dc){const n=p.years,dep=(p.capex-p.res)/n,f=[-(p.capex+p.wc)];
 for(let t=1;t<=n;t++){const rev=p.rev*(1+dr)*Math.pow(1+p.gr,t-1),cost=p.cost*(1+dc)*Math.pow(1+p.gc,t-1),tax=t<=p.hol?0:Math.max(0,rev-cost-dep)*p.tax;
  f.push(rev-cost-tax+(t===n?p.wc+p.res:0))}return f}
function evaluate(p,dr,dc){const f=flows(p,dr,dc);return{f,npv:npv(p.disc,f),irr:irr(f),pb:payback(f),dpb:payback(f.map((v,t)=>v/Math.pow(1+p.disc,t)))}}
function breakeven(p){if(!(p.rev>0))return null;const at=m=>npv(p.disc,flows(p,m-1,0));let lo=0,hi=1;while(at(hi)<0&&hi<1e6)hi*=2;if(at(hi)<0||at(0)>0)return null;for(let i=0;i<80;i++){const m=(lo+hi)/2;if(at(m)<0)lo=m;else hi=m}return hi-1}
function opcost(v){const pay=[v.n1*v.w1,v.n2*v.w2,v.n3*v.w3],wages=pay[0]+pay[1]+pay[2],social=wages*v.soc/100,el=v.el*v.elp,gas=v.gas*v.gasp,wat=v.wat*v.watp,other=v.rent+v.log+v.mnt+v.oth;
 return{pay,social,labour:wages+social,el,gas,wat,util:el+gas+wat,other,total:wages+social+el+gas+wat+other}}
function relief(route,a){const band=(edges)=>{let y=0;for(const[min,years,strict]of edges)if(strict?a>min:a>=min)y=years;return y};
 if(route==='fdi')return{lp:band([[3e5,3],[3e6,5],[1e7,7,true]]),pt:0,edge:[3e5,3e6,1e7].includes(a)};
 return{lp:band([[3e5,3],[3e6,5],[5e6,7],[1e7,10,true]]),pt:band([[3e6,3],[5e6,5],[15e6,10]]),edge:[3e5,3e6,5e6,1e7,15e6].includes(a)}}
const api={npv,irr,payback,flows,evaluate,breakeven,opcost,relief};
if(typeof module!=='undefined'){module.exports=api;return}
const ck=document.getElementById('ck');if(!ck)return;
const T={};[...ck.children].forEach(li=>T[li.dataset.k]=li.textContent);
const lang=document.documentElement.lang,loc=lang.startsWith('zh')?'zh-CN':lang.startsWith('en')?'en-US':'ru-RU';
const fmt=(x,d=0)=>new Intl.NumberFormat(loc,{maximumFractionDigits:d,minimumFractionDigits:d}).format(x);
const form=i=>document.getElementById('f-'+i),out=i=>document.getElementById('o-'+i);
const read=f=>{const v={};[...f.elements].forEach(x=>{if(!x.name)return;v[x.name]=x.type==='number'?(Number.isFinite(x.valueAsNumber)?x.valueAsNumber:0):x.value});return v};
const el=(tag,text,cls)=>{const n=document.createElement(tag);if(text!==undefined)n.textContent=text;if(cls)n.className=cls;return n};
const table=(head,rows)=>{const t=el('table',undefined,'res'),h=el('tr');head.forEach(x=>h.appendChild(el(x?'th':'td',x)));t.appendChild(h);rows.forEach(r=>{const tr=el('tr',undefined,r.cls);r.c.forEach((x,i)=>tr.appendChild(el(i?'td':'th',x)));t.appendChild(tr)});return t};
const note=x=>el('p',x,'meta');
// Lists every visible number field outside its allowed range; true means no result may be shown.
function invalid(i,o){const bad=[...form(i).elements].filter(x=>{if(x.type!=='number')return false;const b=!x.parentElement.hidden&&!x.validity.valid;b?x.setAttribute('aria-invalid','true'):x.removeAttribute('aria-invalid');return b});
 if(!bad.length)return false;if(!o)return true;o.appendChild(el('p',T.bad,'warn'));const u=el('ul');
 bad.forEach(x=>{const k=x.validity.stepMismatch?'r_whole':x.max!==''?'r_range':'r_min';u.appendChild(el('li',T[k].replace('{f}',x.parentElement.firstChild.textContent).replace('{a}',fmt(+x.min)).replace('{b}',fmt(+x.max))))});o.appendChild(u);return true}
function runOp(){const v=read(form('opc')),c=opcost(v),o=out('opc');o.textContent='';if(invalid('opc',o)){runLoc();return}const usd=x=>v.fx>0?fmt(x/v.fx):'–';
 const row=(k,x,cls)=>({cls,c:[T[k],fmt(x),usd(x),usd(x*12)]});
 o.appendChild(table(['',T.soum+', '+T.month,T.usd+', '+T.month,T.usd+', '+T.year],[row('total',c.total,'sum'),row('labour',c.labour,'sum'),row('l1',c.pay[0]),row('l2',c.pay[1]),row('l3',c.pay[2]),row('social',c.social),row('util',c.util,'sum'),row('elec',c.el),row('gasx',c.gas),row('water',c.wat),row('other',c.other,'sum')]));
 o.appendChild(note(T.total+', '+T.year+': '+fmt(c.total*12)+' '+T.soum));
 if(v.units>0)o.appendChild(note(T.unit+': '+fmt(c.total/v.units)+' '+T.soum+(v.fx>0?' / $'+fmt(c.total/v.units/v.fx,2):'')));
 if(v.wat>0&&!(v.watp>0))o.appendChild(el('p',T.nowater,'warn'));runLoc()}
function runLoc(){const v=read(form('opc')),r=read(form('loc')),o=out('loc');o.textContent='';const own=invalid('loc',o);if(own)return;if(invalid('opc')){o.appendChild(el('p',T.bad,'warn'));return}
 const heads=v.n1+v.n2+v.n3,base=opcost(v);if(!(heads>0||base.util+base.other>0)||!(v.fx>0)){o.appendChild(note(T.needstaff));return}
 const cost=k=>(heads*r['r_'+k]*(1+v.soc/100)+base.util+base.other)/v.fx,j=cost('jizzakh');
 o.appendChild(table([T.region,T.cmp,T.diff],[...form('loc').elements].filter(x=>x.name.startsWith('r_')).map(x=>{const k=x.name.slice(2),c=cost(k),d=j?(c/j-1)*100:0;return{c:[x.parentElement.firstChild.textContent,fmt(c),(d>0?'+':'')+fmt(d,1)+'%']}})));if(Math.abs(base.total/v.fx-j)>j*.001)o.appendChild(note(T.mism))}
function runTax(){const v=read(form('tax')),o=out('tax');o.textContent='';
 form('tax').querySelectorAll('[name=share],[name=jsc],[name=guar],[name=sector],[name=cur],[name=reinv]').forEach(x=>x.parentElement.hidden=v.route!=='fdi');
 form('tax').elements.date.parentElement.hidden=v.route!=='zone';
 if(invalid('tax',o))return;
 if(!(v.amt>0)){o.appendChild(note(T.enter));return}
 const fails=[];if(v.route==='fdi'){if(v.share<(v.jsc==='yes'?15:33))fails.push(T.f_share);if(v.sector==='no')fails.push(T.f_sector);if(v.guar==='no')fails.push(T.f_guar);if(v.cur==='no')fails.push(T.f_cur);if(v.reinv==='no')fails.push(T.f_reinv)}
 if(fails.length){o.appendChild(el('p',T.fail,'warn'));const u=el('ul');fails.forEach(x=>u.appendChild(el('li',x)));o.appendChild(u);return}
 const r=relief(v.route,v.amt),years=n=>n?T.yrs.replace('{n}',n):T.none,rows=[{c:[T.lp,years(r.lp)]}];
 if(v.route==='zone')rows.push({c:[v.date==='old'?T.pt:T.ad,years(r.pt)]});
 o.appendChild(el('p',T.if,'warn'));o.appendChild(table(['',''],rows));if(r.edge)o.appendChild(el('p',T.edge,'warn'));
 if(v.route==='zone')o.appendChild(note(T.zone));else{if(v.guar==='unknown')o.appendChild(note(T.u_guar));if(v.sector==='unknown')o.appendChild(note(T.u_sector))}}
function runFin(){const v=read(form('fin')),o=out('fin');o.textContent='';if(invalid('fin',o))return;
 if(!(v.capex>0&&v.rev>0&&form('fin').elements.cost.value!=='')){o.appendChild(note(T.need));return}
 if(!(v.years>=1&&v.years<=40)){o.appendChild(el('p',T.yrlim,'warn'));return}
 if(v.res>v.capex){o.appendChild(el('p',T.reslim,'warn'));return}
 const p={capex:v.capex,wc:v.wc,rev:v.rev,cost:v.cost,res:v.res,years:Math.round(v.years),gr:v.gr/100,gc:v.gc/100,disc:v.disc/100,tax:v.tax/100,hol:v.hol};
 const s=[evaluate(p,v.c_rev/100,v.c_cost/100),evaluate(p,0,0),evaluate(p,v.o_rev/100,v.o_cost/100)];
 const irrs=x=>x.irr.length?x.irr.map(r=>fmt(r*100,1)+'%').join('; '):T.noirr,pb=x=>x===null?T.never:fmt(x,1),line=(k,f)=>({c:[T[k],...s.map(f)]});
 o.appendChild(table([T.measure,T.cons,T.base,T.opt],[line('npv',x=>(x.npv<0?'-$':'$')+fmt(Math.abs(x.npv))),line('irr',irrs),line('pb',x=>pb(x.pb)),line('dpb',x=>pb(x.dpb))]));
 if(s.some(x=>x.irr.length>1))o.appendChild(el('p',T.multi,'warn'));
 const be=breakeven(p);if(be!==null)o.appendChild(note(T.be+': '+(be>0?'+':'')+fmt(be*100,1)+'%'));
 let c=0;const d=el('details'),sm=el('summary',T.flows);d.appendChild(sm);d.appendChild(table([T.yr,T.cf,T.cum],s[1].f.map((x,t)=>{c+=x;return{c:[String(t),fmt(x),fmt(c)]}})));o.appendChild(d);o.appendChild(note(T.ind))}
form('loc').elements.period.addEventListener('change',e=>form('loc').querySelectorAll('[data-w26]').forEach(x=>x.value=x.dataset[e.target.value]));
const runs={opc:runOp,loc:runLoc,tax:runTax,fin:runFin};
Object.entries(runs).forEach(([i,f])=>{const x=form(i);x.addEventListener('input',f);x.addEventListener('change',f);x.addEventListener('submit',e=>e.preventDefault());x.addEventListener('reset',()=>setTimeout(f));f()});
addEventListener('beforeprint',()=>document.querySelectorAll('.calc details').forEach(d=>d.open=true));
})();
