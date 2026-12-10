// Выгружает порядок слайдов презентации (картинки на слайде) в JSON: node scripts/video_slides.js out.json
const fs=require("fs"),path=require("path");
const root=path.join(__dirname,"..","site")+"/";
global.window={};eval(fs.readFileSync(root+"data/data.js","utf8"));
const els=[];
global.document={getElementById:()=>({appendChild:e=>els.push(e)}),createElement:()=>({set innerHTML(v){this._h=v},get innerHTML(){return this._h}}),querySelectorAll:()=>[]};
global.addEventListener=()=>{};
let src=fs.readFileSync(root+"js/app.js","utf8");
src=src.slice(0,src.indexOf("function fit()"))+"\n})();";
eval(src);
const out=els.map((e,i)=>{
  const h=e.innerHTML||"";
  const imgs=[...h.matchAll(/<img[^>]*src="([^"?]+)/g)].map(m=>m[1]);
  const bg=(h.match(/background-image:url\('([^'?]+)/)||[])[1];
  return {i:i+1,cls:e.className,imgs:[...new Set(imgs)],bg};
});
fs.writeFileSync(process.argv[2]||"video_slides.json",JSON.stringify(out));
console.log("slides",out.length);
