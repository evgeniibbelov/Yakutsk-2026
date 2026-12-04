global.window={};require("/Users/mac/Claude Vibe Coding/Yakutia 2026/site/data/data.js");const T=window.TRIP;
const slides=[["cover"],["intro"]];
T.days.forEach(d=>{
 if(!d.skipCollage)slides.push(["collage "+d.label,d.collage]);
 const groups=d.groups||[],grouped=new Set(groups.flatMap(g=>g.ids)),done=new Set(),cs=new Set(d.collage||[]);
 d.photos.forEach(p=>{ if(cs.has(p.id))return;
  groups.filter(g=>!done.has(g)&&(g.anchor??g.ids[0])===p.id).forEach(g=>{done.add(g);slides.push([d.label,g.cls||g.layout,g.ids,g.anchor,g.after])});
  if(grouped.has(p.id))return; slides.push([d.label,"photo",p.id,p.ar]);});
});
const out=slides.slice();
for(const s of slides){ if(s[4]!==undefined){const i=out.indexOf(s);out.splice(i,1);const j=out.findIndex(t=>t!==s&&Array.isArray(t[2])&&t[2].includes(s[4]));out.splice(j+1,0,s)} }
const [a,b]=process.argv.slice(2).map(Number);
out.slice(a-1,b).forEach((s,i)=>console.log(i+a,JSON.stringify(s)));
