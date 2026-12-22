// Meal plans in numbers. node tools/meals_check.js [folder of the version before]
// 1) not vegan: with the same random numbers the plans are exactly the same as before · 2) vegans: 60 plans per case · 3) nothing left to eat = null
const fs=require('fs'),path=require('path');
const load=d=>{const window={};for(const f of['foods.js','planner.js'])new Function('window',fs.readFileSync(path.join(d,f),'utf8'))(window);window.IB_PLAN.F=Object.fromEntries(window.FOODS.map(f=>[f[0],f]));return window.IB_PLAN};
const seed=k=>{k=k*7919%2147483647||1;Math.random=()=>(k=(k*16807)%2147483647)/2147483647};
const N=load(path.join(__dirname,'..')),O=process.argv[2]&&load(process.argv[2]),out={same:0,diff:[],cases:[],errs:[]};
const T0=(w,goal,p)=>{const lose=goal==='lose',keep=goal==='keep',kcal=Math.max(1500,Math.round((10*w+6.25*175-145)*1.55/10)*10+(lose?-Math.round(w*4.4):keep?0:250)),f=Math.round(Math.max(.6*w,kcal*.25/9));return {kcal,p:Math.round(p),c:Math.max(0,Math.round((kcal-p*4-f*9)/4)),f}};
const MODE={lose:'cut',keep:'keep',gain:'bulk'};
const ONLY=process.env.ONLY||'same cases blocked',part=x=>ONLY.includes(x);
if(O&&part('same')){let s=1;for(const diet of['all','veg','pes','gf','df','lc','halal'])for(const meals of[1,2,3,4,5,6])for(const train of[true,false])for(const ttype of['gym','cardio'])for(const goal of['lose','keep','gain'])for(const x of[{},{powder:'no'},{avoid:['fish','nuts'],like:['Oats'],breakfast:['eggs'],fav:['plant','shake']}]){
  s++;if(s%5)continue;const T=T0(80,goal,144),o=()=>Object.assign({age:30,meals,diet:[diet],lc:diet==='lc',train,ttype,mode:MODE[goal],weight:80,tries:6},JSON.parse(JSON.stringify(x)));
  const run=P=>{seed(s);const g=P.generate(T,o());return JSON.stringify([g,...['Breakfast','Lunch','Snack','Pre-workout','Post-workout','Evening snack'].map(n=>P.swapMeal({kcal:500,p:35,c:55,f:15},n,o(),['Oats']))])};
  if(run(N)===run(O))out.same++;else out.diff.push([diet,meals,train,ttype,goal])}}
const ANIMAL=new Set(Object.keys(N.TAGS).filter(n=>['meat','fish','dairy','egg','honey'].some(t=>N.TAGS[n].has(t))));
function vegan(P,powder,w,goal,meals,train,cap){const pk=goal==='lose'?2.4:1.98;let T=T0(w,goal,pk*w);if(cap)T=T0(w,goal,Math.min(pk*w,T.kcal*.35/4));let p=0,k=0,f=0,hit=0,min=9,bad=0,once=0;
  for(let i=0;i<60;i++){seed(i+1+w*100+meals);const g=P.generate(T,{age:30,meals,diet:['vgn'],train,ttype:'gym',mode:MODE[goal],weight:w,powder});const it=g.meals.flatMap(m=>m.items);if(it.some(x=>ANIMAL.has(x.name)))bad++;if(powder==='no'&&it.some(x=>x.name==='Vegan protein powder'))bad++;if(it.filter(x=>x.name==='Vegan protein powder').length>1)once++;
    const t=it.reduce((a,x)=>{const F=P.F[x.name];a.k+=x.g*F[2]/100;a.p+=x.g*F[3]/100;a.f+=x.g*F[5]/100;return a},{k:0,p:0,f:0});p+=t.p;k+=t.k;f+=t.f;const r=t.p/T.p;min=Math.min(min,r);if(r>=.95)hit++}
  return {powder,w,goal,meals,train,T,p:Math.round(p/60/T.p*100),k:Math.round(k/60/T.kcal*100),f:Math.round(f/60/T.f*100),hit:Math.round(hit/.6),min:Math.round(min*100),bad,once}}
if(part('cases'))for(const powder of['yes','no'])for(const w of[60,80,100])for(const goal of['lose','keep','gain'])if(!process.env.CASE||process.env.CASE===powder+w+goal)for(const meals of[4,5])for(const train of[true,false]){const r=vegan(N,powder,w,goal,meals,train,process.env.CAP);if(O){const q=vegan(O,powder,w,goal,meals,train,process.env.CAP);r.was={p:q.p,hit:q.hit,k:q.k,f:q.f}}out.cases.push(r);if(!process.env.JSON)console.log(`powder ${r.powder} ${r.w}kg ${r.goal} ${r.meals} meals ${r.train?'train':'rest '} T ${r.T.kcal}/${r.T.p}/${r.T.f}: protein ${r.p}% (min ${r.min}%, >=95%: ${r.hit}%) kcal ${r.k}% fat ${r.f}%${r.bad||r.once?' BAD '+r.bad+'/'+r.once:''}${r.was?` | before: protein ${r.was.p}% hit ${r.was.hit}% fat ${r.was.f}%`:''}`)}
// blocked: no crash, null with the reason
const names=Object.keys(N.F),T={kcal:2200,p:150,c:250,f:65},base={age:30,meals:4,diet:['vgn'],weight:75};
const e=(n,c)=>{try{if(!c())out.errs.push(n)}catch(x){out.errs.push(n+': '+x.message)}};
if(part('blocked'))for(const diet of[['all'],['vgn'],['vgn','gf'],['vgn','lc'],['veg','df','gf']])for(const meals of[1,2,3,4,5,6]){const o=Object.assign({},base,{diet,meals,lc:diet.includes('lc')});
  e('all blocked '+diet+meals,()=>N.generate(T,Object.assign({dislike:names},o))===null&&N.why==='food'&&N.swapMeal(T,'Lunch',Object.assign({dislike:names},o))===null&&N.why==='food');
  e('works '+diet+meals,()=>{const g=N.generate(T,o);return g&&g.meals.length===meals&&N.why===''});
  e('age '+diet+meals,()=>N.generate(T,Object.assign({},o,{age:17}))===null&&N.why==='age'&&N.swapMeal(T,'Lunch',Object.assign({},o,{age:17}))===null&&N.why==='age');
  // random dislikes: a plan or null, never a crash, never a blocked food
  for(let i=0;i<20;i++){seed(i+99);const d=names.filter(()=>Math.random()<.35+.03*i);e('random '+diet+meals+'/'+i,()=>{const g=N.generate(T,Object.assign({dislike:d,tries:4},o));return g===null?N.why==='food':g&&g.meals.length>0&&g.meals.every(m=>m.items.length&&m.items.every(x=>x.g>0&&!d.includes(x.name)))})}}
e('no soy',()=>{const g=N.generate(T,Object.assign({dislike:names.filter(n=>/^(Soy|Tofu|Tempeh|Edamame)/.test(n))},base));return g&&g.meals.length===4});
module.exports=out;if(require.main===module){if(process.env.JSON)console.log(JSON.stringify(out));else{console.log('same',out.same,'different',out.diff.length,JSON.stringify(out.diff.slice(0,5)));console.log('errors',out.errs.length,out.errs.slice(0,8));}}
