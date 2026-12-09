(function(){
const T=window.TRIP, stage=document.getElementById('stage');
const V='?v='+(T.v||0);
const P=id=>'photos/'+String(id).padStart(3,'0')+'.webp'+V;
const esc=s=>String(s).replace(/[&<>]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;'}[c]));
const slides=[]; // {html, cls, bg}
slides.push({cls:'cover',bg:P(T.cover),html:`<div class="center"><h1>${esc(T.title)}</h1><div class="sub">${esc(T.subtitle)}</div></div>`});
const box=(t,ph)=>`<aside class="infobox${t?'':' empty'}">${t?t.split(/\n/).map(l=>l.trim()?`<p>${esc(l).replace(/^([^.]{3,45}\(\d{4}\)\.)/,'<b>$1</b>').replace(/\*\*(.+?)\*\*/g,'<b>$1</b>')}</p>`:'<hr>').join(''):`<p>${ph}</p>`}</aside>`;
if(T.intro){const I=T.intro;slides.push({cls:'day group fit intro ibgrow',ids:[],html:`<header class="dayhead"><span class="label">${esc(I.label||'')}</span></header>
  <div class="daybody"><div class="collage n1 fit"><div class="cell" data-ar="${I.ar||1.5}"><img src="${I.photo}${V}" alt=""></div></div>
  <div class="textcol">${box(I.text,'')}</div></div>`});}
T.days.forEach(d=>{
  const col=d.collage||d.photos.slice(0,3).map(p=>p.id), n=d.collage?col.length:0;
  if(!d.skipCollage)slides.push({cls:'day'+(d.cls?' '+d.cls:''),ids:d.collage||[],
    html:`<header class="dayhead"><span class="label">${esc(d.label)}</span><h2>${esc(d.title)}</h2></header>
    <div class="daybody"><div class="collage n${col.length+(d.cextra||[]).length}">${col.map(id=>`<div class="cell"><img src="${P(id)}" alt=""></div>`).join('')}${(d.cextra||[]).map(x=>`<div class="cell"><img src="${x}${V}" alt=""></div>`).join('')}</div>
    <div class="textcol">${d.box?box(d.text,''):`<div class="daytext${d.text?'':' empty'}">${d.text?d.text.split(/\n+/).map(t=>`<p>${esc(t)}</p>`).join(''):'<p>Здесь будет текст</p>'}</div>`}</div></div>`});
  const groups=d.groups||[], grouped=new Set(groups.flatMap(g=>g.ids)), done=new Set();
  const collageSet=new Set(d.collage||[]);
  d.photos.forEach(p=>{
    if(collageSet.has(p.id))return;
    const emit=g=>{
      if(g.mosaic){slides.push({after:g.after,cls:'mosaic'+(g.mtext!==undefined?' mt':''),ids:g.ids,html:`<div class="mdate">${g.nolabel?'':esc(g.label||d.label)}</div><div class="mgrid"${g.rows?` data-rows="${g.rows.join(',')}"`:''}>${g.ids.map(id=>`<img data-ar="${(d.photos.find(p=>p.id===id)||{}).ar||1.333}" src="${P(id)}" alt="">`).join('')}${(g.extra||[]).map(x=>`<img data-ar="${x.ar}" src="${x.src}${V}" alt="">`).join('')}</div>${g.mtext!==undefined?`<div class="mtext">${box(g.mtext,'')}</div>`:''}`});return;}
      slides.push({front:g.front,after:g.after,cls:'day group '+(g.layout||'')+(g.cls?' '+g.cls:''),ids:g.ids,html:`<header class="dayhead"><span class="label">${esc(g.label||d.label)}</span>${(g.title||(g.ids.includes(d.startId)?d.title:''))?`<h2>${esc(g.title||d.title)}</h2>`:''}</header>
      <div class="daybody"><div class="collage n${g.ids.length+(g.extra||[]).length} ${g.layout||''}">${g.ids.map(id=>`<div class="cell${(g.contain||[]).includes(id)?' contain':''}"${g.layout==='fit'?` data-ar="${(d.photos.find(p=>p.id===id)||{}).ar||1.333}"`:''}><img src="${P(id)}" alt=""></div>`).join('')}${(g.extra||[]).map(x=>`<div class="cell" data-ar="${x.ar}"><img src="${x.src}${V}" alt=""></div>`).join('')}</div>
      <div class="textcol">
      ${(g.text||g.text2===undefined)?`<div class="daytext${g.text?'':' empty'}">${g.text?g.text.split(/\n+/).map(t=>`<p>${esc(t)}</p>`).join(''):'<p>Здесь будет текст</p>'}</div>`:''}
      ${g.text2!==undefined?box(g.text2,g.ph||'Здесь будет текст про музей'):''}
      ${g.text3!==undefined?box(g.text3,'Здесь будет текст'):''}
      ${g.text4!==undefined?box(g.text4,'Здесь будет текст'):''}
      ${g.text5!==undefined?box(g.text5,'Здесь будет текст'):''}
      </div>${g.belowRow?`<div class="belowrow">${g.belowRow.map(t=>box(t,'')).join('')}</div>`:''}${g.below!==undefined?box(g.below,'Здесь будет текст').replace('class="infobox','class="infobox below'):''}</div>`});
    };
    groups.filter(g=>!done.has(g)&&(g.anchor??g.ids[0])===p.id).forEach(g=>{done.add(g);emit(g)});
    if(grouped.has(p.id))return;
    slides.push({after:(d.moves||{})[p.id],cls:'photo'+(p.caption?' has-cap':'')+((d.full||[]).includes(p.id)?' full':'')+((d.fullfit||[]).includes(p.id)?' fullfit':''),bg:P(p.id),id:p.id,day:d.label,
    html:`<img class="main" src="${P(p.id)}" loading="lazy" alt="">${p.caption?`<div class="caption">${esc(p.caption)}</div>`:''}<header class="dayhead"><span class="label">${esc(d.label)}</span>${p.id===d.startId?`<h2>${esc(d.title)}</h2>`:''}</header>`});
  });
});
slides.filter(s=>s.front).forEach(s=>{slides.splice(slides.indexOf(s),1);slides.splice(1,0,s)});
slides.filter(s=>s.after!==undefined).forEach(s=>{const i=slides.indexOf(s);slides.splice(i,1);
  const j=slides.findIndex(t=>t!==s&&(t.ids&&t.ids.includes(s.after))||t.id===s.after);slides.splice(j<0?i:j+1,0,s)});
slides.forEach((s,i)=>{
  const el=document.createElement('section');el.className='slide '+s.cls;
  el.innerHTML=(s.bg?`<div class="bg" style="background-image:url('${s.bg}')"></div>`:'')+s.html;
  stage.appendChild(el);s.el=el;
});
function fit(){document.querySelectorAll('.textcol,.belowrow,.mtext').forEach(tc=>{
  if(tc.closest('.split18'))return;
  if(tc.closest('.mixbt2')){const ib=[...tc.querySelectorAll('.infobox')];ib.forEach((b,i)=>b.style.flex=(i?'9':'11')+' 1 0');
    let lo=8,hi=34;for(let i=0;i<10;i++){const m=(lo+hi)/2;ib.forEach(b=>b.style.setProperty('--f',m+'px'));ib.every(b=>b.scrollHeight<=b.clientHeight+1&&b.scrollWidth<=b.clientWidth+1)?lo=m:hi=m}
    ib.forEach(b=>b.style.setProperty('--f',(lo-.2)+'px'));return}
  if(tc.closest('.row4,.top20,.fit2,.pp2,.pp3,.big2,.horse4,.grid22,.duobox,.big3b,.pbox2,.duo43,.pbox3,.pp2v,.pp5,.row3,.solo43,.p4box,.p3x,.lsl3t,.solobt,.mixbt,.pt2,.pp2f,.pt3m,.pp3r,.p4q,.r4m,.l2b,.m1,.g4b,.g5f,.g5i,.g4e,.g4h,.g3c,.p3u,.solor,.pt4,.dx,.sfx')){const _ib=[...tc.querySelectorAll('.infobox')];
    const fitOne=ib=>{let lo=8,hi=34;for(let i=0;i<10;i++){const m=(lo+hi)/2;ib.style.setProperty('--f',m+'px');(ib.scrollHeight<=ib.clientHeight+1&&ib.scrollWidth<=ib.clientWidth+1)?lo=m:hi=m}ib.style.setProperty('--f',(lo-.2)+'px');return lo};
    if(tc.closest('.sfx')){_ib[0].style.flex='40 1 0';if(_ib[1])_ib[1].style.flex='60 1 0';_ib.forEach(fitOne);return}
    if(tc.closest('.top20,.fit2,.pp2,.row4,.horse4,.grid22,.pbox2,.duo43,.pbox3,.pp2v,.pp5,.row3,.solo43,.p4box,.p3x,.lsl3t,.solobt,.mixbt,.pt2,.pp2f,.pt3m,.pp3r,.p4q,.r4m,.l2b,.m1,.g4b,.g5f,.g5i,.g4e,.g4h,.g3c,.p3u,.solor,.pt4,.dx,.sfx')){
      const em=_ib.map(ib=>ib.classList.contains('empty')),nE=em.filter(Boolean).length,mixed=nE>0&&nE<_ib.length-0&&_ib.length-nE>=2;
      const w=_ib.map((ib,i)=>em[i]?(mixed?380:1000):Math.max(200,ib.textContent.length));
      for(let k=0;k<((nE>0&&!mixed)?0:8);k++){_ib.forEach((ib,i)=>ib.style.flex=w[i]+' 1 0');const idx=_ib.map((_,i)=>i).filter(i=>!em[i]),f=idx.map(i=>fitOne(_ib[i])),mean=f.reduce((a,b)=>a+b)/f.length;idx.forEach((i,j)=>w[i]*=Math.pow(mean/f[j],1.2))}
      _ib.forEach((ib,i)=>ib.style.flex=w[i]+' 1 0');_ib.forEach((ib,i)=>{if(!em[i])fitOne(ib)});
      if(tc.closest('.lsl3t')&&_ib.length===2){const [a,b]=_ib;a.style.flex='0 0 auto';a.style.height='auto';const h=a.offsetHeight;a.style.height='';a.style.flex='0 0 '+(h+6)+'px';b.style.flex='1 1 0';fitOne(b)}}
    if(tc.closest('.p4box')){const m=Math.min(..._ib.map(fitOne));_ib.forEach(ib=>ib.style.setProperty('--f',(m-.2)+'px'));return}
    _ib.forEach(fitOne);if(tc.closest('.l2b:not(.s152)'))_ib.forEach(ib=>{const f=parseFloat(ib.style.getPropertyValue('--f'));if(f)ib.style.setProperty('--f',(f*.9)+'px')});return}
  if(matchMedia('(max-aspect-ratio:1/1)').matches){tc.style.removeProperty('--f');return}
  const ibs=[...tc.querySelectorAll('.infobox')];
  const ok=f=>{tc.style.setProperty('--f',f+'px');const dt=tc.querySelector('.daytext');
    return ibs.every(ib=>ib.scrollHeight<=ib.clientHeight+1&&ib.scrollWidth<=ib.clientWidth+1)&&(!dt||dt.scrollHeight<=dt.clientHeight+1)&&tc.scrollHeight<=tc.clientHeight+1};
  let lo=8,hi=tc.closest(".textonly")?30:(ibs.length?17:20);for(let i=0;i<9;i++){const m=(lo+hi)/2;ok(m)?lo=m:hi=m}
  tc.style.setProperty('--f',(lo-.4)+'px');
  if(tc.closest('.ibgrow')){const fits=()=>ibs.every(ib=>ib.scrollHeight<=ib.clientHeight+1&&ib.scrollWidth<=ib.clientWidth+1);let k=1;tc.style.setProperty('--ib',1);
    while(k<1.4){tc.style.setProperty('--ib',k+.02);if(!fits())break;k+=.02}tc.style.setProperty('--ib',k)}});}
function fit18(){document.querySelectorAll('.split18 .daybody').forEach(db=>{
  const ibs=[...db.querySelectorAll('.infobox')],bl=db.querySelector('.infobox.below');
  if(matchMedia('(max-aspect-ratio:1/1)').matches||!bl){ibs.forEach(i=>i.style.removeProperty('--f'));return}
  const set=f=>ibs.forEach(i=>i.style.setProperty('--f',(i===bl?f*1.0:f*1.2)+'px'));
  const ok=f=>{set(f);return bl.scrollHeight<=bl.clientHeight+1&&db.scrollHeight<=db.clientHeight+1};
  let lo=8,hi=17;for(let i=0;i<9;i++){const m=(lo+hi)/2;ok(m)?lo=m:hi=m}
  set(lo-.2);});}
addEventListener('resize',fit18);fit18();addEventListener('load',fit18);if(document.fonts&&document.fonts.ready)document.fonts.ready.then(fit18);
addEventListener('resize',fit);fit();addEventListener('load',fit);if(document.fonts&&document.fonts.ready)document.fonts.ready.then(fit);
function boxes(ars,W,H,g,force){
  const n=ars.length;let best=null;
  const comps=[];if(force)comps.push(force);else(function rec(i,cur){if(i===n){comps.push(cur);return}for(let k=1;k<=n-i;k++)rec(i+k,cur.concat([k]))})(0,[]);
  [false,true].forEach(tr=>{
    const A=tr?ars.map(a=>1/a):ars, w=tr?H:W, h=tr?W:H;
    comps.forEach(rows=>{let i=0,sumH=0;const R=rows.map(k=>{const idx=[...Array(k).keys()].map(j=>i+j);i+=k;
      const sa=idx.reduce((t,j)=>t+A[j],0), rh=(w-g*(k-1))/sa;sumH+=rh;return {idx,rh,k}});
      const sc=Math.min(1,(h-g*(rows.length-1))/sumH);
      let y=(h-(sumH*sc+g*(rows.length-1)))/2, area=0;const out=[];
      R.forEach(r=>{const rhs=r.rh*sc;let rw=0;r.idx.forEach(j=>rw+=A[j]*rhs);rw+=g*(r.k-1);
        let x=(w-rw)/2;r.idx.forEach(j=>{const bw=A[j]*rhs;out[j]=tr?{x:y,y:x,w:rhs,h:bw}:{x,y,w:bw,h:rhs};area+=bw*rhs;x+=bw+g});y+=rhs+g});
      if(!best||area>best.area)best={area,out}});});
  return best.out;}
function layoutMosaics(){document.querySelectorAll('.mgrid').forEach(el=>{
  const W=el.clientWidth,H=el.clientHeight,im=[...el.children],g=Math.max(6,W*.006);
  const bx=boxes(im.map(i=>+i.dataset.ar),W,H,g,el.dataset.rows?el.dataset.rows.split(',').map(Number):null);
  im.forEach((i,k)=>Object.assign(i.style,{left:bx[k].x+'px',top:bx[k].y+'px',width:bx[k].w+'px',height:bx[k].h+'px'}));});}
function layoutFit(){document.querySelectorAll('.collage.fit').forEach(el=>{
  const W=el.clientWidth,H=el.clientHeight,im=[...el.children],g=10;
  if(!W||!H)return;const bx=boxes(im.map(i=>+i.dataset.ar),W,H,g);
  im.forEach((i,k)=>Object.assign(i.style,{left:bx[k].x+'px',top:bx[k].y+'px',width:bx[k].w+'px',height:bx[k].h+'px'}));});}
addEventListener('resize',layoutFit);layoutFit();addEventListener('load',layoutFit);
addEventListener('resize',layoutMosaics);layoutMosaics();
let cur=-1;
function go(n){
  n=Math.max(0,Math.min(slides.length-1,n));if(n===cur)return;
  if(cur>=0)slides[cur].el.classList.remove('on');
  slides[n].el.classList.add('on');cur=n;
  [n+1,n+2].forEach(k=>{const s=slides[k];if(s&&s.id){new Image().src=P(s.id)}});
  document.querySelector('#progress i').style.width=(n/(slides.length-1)*100)+'%';
  document.getElementById('counter').textContent=(n+1)+' / '+slides.length;
  try{history.replaceState(null,'','#'+(n+1))}catch(e){}
}
const ov=document.getElementById('overview');
function buildOverview(){
  ov.innerHTML=T.days.map(d=>`<h3>${esc(d.label)} — ${esc(d.title)}</h3><div class="g">`+
    d.photos.map(p=>`<img loading="lazy" data-id="${p.id}" src="photos/t${String(p.id).padStart(3,'0')}.webp">`).join('')+'</div>').join('');
}
ov.addEventListener('click',e=>{const id=e.target.dataset&&e.target.dataset.id;if(!id)return;
  go(slides.findIndex(s=>s.id==id||(s.ids&&s.ids.includes(+id))));ov.hidden=true;});
function toggle(){if(!ov.innerHTML)buildOverview();ov.hidden=!ov.hidden}
document.getElementById('prev').onclick=()=>go(cur-1);
document.getElementById('next').onclick=()=>go(cur+1);
document.getElementById('grid').onclick=toggle;
addEventListener('keydown',e=>{
  if(e.key==='ArrowRight'||e.key===' '||e.key==='PageDown')go(cur+1);
  else if(e.key==='ArrowLeft'||e.key==='PageUp')go(cur-1);
  else if(e.key==='Home')go(0);else if(e.key==='End')go(slides.length-1);
  else if(e.key==='g'||e.key==='G')toggle();
  else if(e.key==='Escape')ov.hidden=true;
  else if(e.key==='f'||e.key==='F'){const d=document,r=d.documentElement;(d.fullscreenElement||d.webkitFullscreenElement)?(d.exitFullscreen||d.webkitExitFullscreen).call(d):(r.requestFullscreen||r.webkitRequestFullscreen).call(r);}
});
let x0=null;addEventListener('touchstart',e=>x0=e.touches[0].clientX);
addEventListener('touchend',e=>{if(x0===null)return;const dx=e.changedTouches[0].clientX-x0;if(Math.abs(dx)>50)go(cur+(dx<0?1:-1));x0=null});
go((parseInt(location.hash.slice(1))||1)-1);
})();
