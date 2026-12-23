/* Ironbook: planned and eaten meals. Data only, no screens; the same file runs in the browser and in node.
   template (S.plans, never changed here) -> meals of one date (S.eat) -> eaten food (S.log[date].items, as always).
   Only what is in S.log is eaten, so older versions count the same. S.eat remembers what was planned and which marking made an entry.

   S.eat[id], id = account|date|slot|occurrence:
     v schema · r revision (grows with every change) · g generation (grows after undo, removal, restore) · d date · sl slot · o occurrence · tz time zone it was made in
     n name · pid plan · tv version of the template · pg generation of the day's plan · f foods [id,name,grams,kcal,p,c,f] (values per 100 g, null = the food does not exist)
     ed changed for this day only · sk skipped · del not in the plan any more
     s markings [{q,a,by,at}]: q = generation.number, a = grams of each food, by = who marked (one random key per tap; the same meal marked twice joins them with +)
     u keys of undone markings · x removed single entries {"q~i":grams} · alt the other version(s) when two phones disagree: shown, never counted
   Entry in S.log: {food,g,meal,x:id~q~i,o:grams when marked}. g differs from o = the person corrected it. Entries without x are manual for ever. */
(function(){const W=typeof window!=='undefined'?window:globalThis,hash=v=>W.SYNC.hash(v),canon=v=>W.SYNC.canon(v),cp=v=>v===undefined?v:JSON.parse(JSON.stringify(v));
const VER=1,KEEP=14,SL={Breakfast:'b',Lunch:'l',Snack:'s',Dinner:'d'},NOACC=()=>hash('').slice(0,6),acc=S=>S.cloud?hash(S.cloud).slice(0,6):NOACC();
const newKey=()=>Math.random().toString(36).slice(2,9),shift=(d,n)=>new Date(Date.parse(d+'T12:00:00Z')+n*864e5).toISOString().slice(0,10);
const cut=x=>{const m=/^(.+\|.+\|.+\|\d+)~([\d.]+)~(\d+)$/.exec(x||'');return m&&{id:m[1],q:m[2],i:+m[3]}};
const items=(S,d)=>((S.log||{})[d]||{}).items||[],mine=(S,R)=>items(S,R.r.d).filter(it=>{const c=cut(it.x);return c&&c.id===R.id});
const recs=(S,d)=>{const t=acc(S)+'|';return Object.keys(S.eat||{}).filter(k=>k.startsWith(t)&&(!d||S.eat[k].d===d)).map(id=>({id,r:S.eat[id]}))};
const get=(S,id)=>{const r=(S.eat||{})[id];return r&&id.startsWith(acc(S)+'|')?{id,r}:null};
/* grams of every food that are not eaten yet: always from the entries that really are in the log */
const left=(S,R)=>{const L=mine(S,R);return R.r.f.map((f,i)=>Math.max(0,f[2]-L.reduce((a,it)=>{const c=cut(it.x);return a+(c.i===i&&it.food===f[0]?it.o:0)},0)))};
const free=(S,R)=>!(R.r.s||[]).length&&!mine(S,R).length;
const upd=r=>{r.r++;return r};

/* ---------- joining two copies of one meal (sync.js); the order of a and b does not matter ---------- */
const keys=s=>s.by.split('+'),same=(p,q)=>keys(p).some(k=>keys(q).includes(k)),within=(A,B)=>A.every(p=>B.some(q=>same(p,q)));
const all=v=>v.s.length===1&&v.f.every((f,i)=>v.s[0].a[i]===f[2]);
const mix=(A,B)=>A.map(p=>{const q=B.find(z=>same(p,z));return q?{...p,by:[...new Set(keys(p).concat(keys(q)))].sort().join('+')}:p});
const num=q=>q.split('.').reduce((a,n)=>a*1e4+ +n,0),cmp=(a,b)=>a<b?-1:a>b?1:0,by1=(a,b)=>{const c=cp(a),e=cp(b);delete c.r;delete e.r;return cmp(canon(c),canon(e))};
const newer=(a,b)=>b.pg-a.pg||cmp(b.pid,a.pid)||b.r-a.r||by1(a,b);
function join(a,b,both){const U=[...new Set((a.u||[]).concat(b.u||[]))].sort(),live=s=>(s||[]).filter(p=>!keys(p).some(k=>U.includes(k))),V=[],
    L=[a,b].flatMap(r=>[{f:r.f,s:r.s,r}].concat((r.alt||[]).map(v=>({f:v.f||r.f,s:v.s||[],r})))).map(v=>({...v,s:live(v.s)})).filter(v=>v.s.length)
      .sort((p,q)=>q.s.length-p.s.length||num(q.s[q.s.length-1].q)-num(p.s[p.s.length-1].q)||cmp(canon([p.f,p.s]),canon([q.f,q.s]))||newer(p.r,q.r));
  for(const v of L){const w=V.find(w=>within(v.s,w.s)||all(v)&&all(w)&&canon(v.f)===canon(w.f));
    if(!w)V.push(v);else if(within(v.s,w.s))w.s=mix(w.s,v.s);else w.s=[{...w.s[0],by:[...new Set(keys(w.s[0]).concat(keys(v.s[0])))].sort().join('+')}]}
  const top=[a,b].sort(newer),m=V[0],o={...(m?m.r:top[0])};delete o.alt;delete o.s;delete o.u;delete o.x;
  if(m){o.f=m.f;o.s=m.s;delete o.del;const E=[a,b].filter(r=>within(m.s,r.s||[])).sort(newer);if(E.length===2){if(E[0].sk)o.sk=1;else delete o.sk}
    if(V.length>1)o.alt=V.slice(1).map(v=>canon(v.f)===canon(m.f)?{s:v.s}:{f:v.f,s:v.s})}
  else if(both&&a.ed&&b.ed&&a.pg===b.pg&&canon(a.f)!==canon(b.f))o.alt=[{f:top[1].f}];
  else if(top[0].alt&&top[0].alt.some(v=>!v.s))o.alt=top[0].alt.filter(v=>!v.s);
  const x={...(a.x||{}),...(b.x||{})},Q=new Set(V.flatMap(v=>v.s.map(p=>p.q))),X=Object.keys(x).filter(k=>Q.has(k.split('~')[0])).sort();
  if(X.length)o.x=Object.fromEntries(X.map(k=>[k,Math.max((a.x||{})[k]||0,(b.x||{})[k]||0)]));
  if(U.length)o.u=U;o.g=Math.max(a.g,b.g);o.r=Math.max(a.r,b.r);return o}
/* a = this phone, b = server, h = fingerprints {a,b,o: when both were the same}. A meal is never deleted, so a missing one was only lost by an older version */
function pick(a,b,h){if(!a||!b)return a||b;if(h.a===h.b)return a;if(h.o!==undefined){if(h.a===h.o&&b.r>=a.r)return b;if(h.b===h.o&&a.r>=b.r)return a}
  return join(a,b,h.o!==undefined&&h.a!==h.o&&h.b!==h.o)}

/* ---------- the log and the meals agree again: after joining, and after anything that changed S.log directly ----------
   one entry per marking · undone ones do not come back · a missing entry was removed by the person · a corrected entry stays.
   Returns the days where a corrected entry had to give way (sync.js then keeps that version for the person) */
function fix(S,now){const lost=new Set(),me=acc(S),no=NOACC();if(!S.eat)S.eat={};
  /* made before the first sign-in: belongs to this account now */
  if(me!==no){for(const id of Object.keys(S.eat))if(id.startsWith(no+'|')){const t=me+id.slice(no.length);S.eat[t]=S.eat[t]?join(S.eat[t],S.eat[id]):S.eat[id];delete S.eat[id]}
    for(const d in S.log||{})if(items(S,d).some(it=>it.x&&it.x.startsWith(no+'|')))S.log[d]={...S.log[d],items:items(S,d).map(it=>it.x&&it.x.startsWith(no+'|')?{...it,x:me+it.x.slice(no.length)}:it)}}
  /* an entry that is no meal has its key once on all days: moved on one phone, eaten or moved elsewhere on the other. Eaten counts first, then the corrected one, then the later day */
  const once={};for(const d of Object.keys(S.log||{}).sort())for(const it of items(S,d))if(it.x&&!cut(it.x)&&(!once[it.x]||once[it.x].d!==d)){const p=once[it.x],w=z=>(z.pl?0:2)+(z.g!==z.o?1:0);
    if(!p){once[it.x]={d,it};continue}const out=w(it)>=w(p.it)?p.d:d;S.log[out]={...S.log[out],items:items(S,out).filter(z=>z.x!==it.x)};if(out===p.d)once[it.x]={d,it}}
  const seen=new Set(),ed=it=>it.g!==it.o,c1=(p,q)=>cmp(canon(p),canon(q));
  for(const d in S.log||{}){const L=items(S,d);if(!L.some(it=>it.x))continue;const G=new Map(),keep=new Set(),orph=[],sum={};L.forEach(it=>{if(it.x)G.set(it.x,(G.get(it.x)||[]).concat(it))});
    for(const [x,g] of G){const c=cut(x),R=c&&get(S,c.id);if(!R){keep.add(g.sort((p,q)=>(p.pl?1:0)-(q.pl?1:0)||(c?ed(q)-ed(p):0)||c1(p,q))[0]);continue}
      const r=R.r,p=(r.s||[]).find(z=>z.q===c.q),tomb=(r.x||{})[c.q+'~'+c.i];
      if(p&&p.a[c.i]>0&&tomb===undefined){const M=g.filter(it=>it.o===p.a[c.i]).sort((y,z)=>ed(z)-ed(y)||c1(y,z));if(M[0]){keep.add(M[0]);seen.add(x);sum[c.id+'~'+c.i]=(sum[c.id+'~'+c.i]||0)+M[0].o}g.forEach(it=>{if(!M.includes(it)&&ed(it))lost.add(d)})}
      else{const E=g.filter(it=>ed(it)&&tomb!==it.g).sort(c1)[0];if(!E)continue;if((r.alt||[]).some(v=>(v.s||[]).some(z=>z.q===c.q)))lost.add(d);else orph.push([c,E,r])}}
    /* corrected entries of an undone marking stay, but never on top of the same food marked again */
    orph.sort((p,q)=>cmp(p[1].x,q[1].x)).forEach(([c,it,r])=>{const k=c.id+'~'+c.i,f=r.f[c.i];if(f&&f[0]===it.food){if((sum[k]||0)+it.o>f[2]){lost.add(d);return}sum[k]=(sum[k]||0)+it.o}keep.add(it)});
    if(keep.size!==L.filter(it=>it.x).length){const done=new Set();S.log[d]={...S.log[d],items:L.filter(it=>!it.x||keep.has(it)&&!done.has(it)&&done.add(it))}}}
  for(const {id,r} of recs(S)){let hit=false;for(const p of r.s||[])p.a.forEach((a,i)=>{const k=p.q+'~'+i;if(a>0&&!seen.has(id+'~'+k)&&(r.x||{})[k]===undefined){hit=true;r.x={...(r.x||{}),[k]:a}}});
    if(hit){const gone=r.s.filter(p=>p.a.every((a,i)=>!(a>0)||(r.x||{})[p.q+'~'+i]!==undefined));drop(r,gone);r.g++;upd(r)}}
  /* two phones laid out different plans: the newer layout counts, what was eaten stays. Old days nobody touched are not kept */
  const top={},old=now?shift(new Date(now).toISOString().slice(0,10),-KEEP):'',lay=r=>r.o===0;for(const {r} of recs(S))if(lay(r)&&!r.del&&(!top[r.d]||newer(r,top[r.d])<0))top[r.d]=r;
  for(const R of recs(S)){const r=R.r,t=top[r.d];
    if(!free(S,R)){if(lay(r)&&t&&(r.pg!==t.pg||r.pid!==t.pid)){r.pg=t.pg;r.pid=t.pid;upd(r)}continue}if(lay(r)&&t&&!r.del&&(r.pg<t.pg||r.pg===t.pg&&r.pid!==t.pid)){r.del=1;upd(r)}
    if(r.d<old&&!r.ed&&!r.sk&&!r.u&&!r.alt)delete S.eat[R.id]}
  return [...lost]}
/* markings p are undone: remembered for ever, so no phone and no backup brings them back */
function drop(r,P){if(!P.length)return;r.u=[...new Set((r.u||[]).concat(P.flatMap(keys)))].sort();r.s=r.s.filter(p=>!P.includes(p));
  if(r.x){for(const k of Object.keys(r.x))if(P.some(p=>p.q===k.split('~')[0]))delete r.x[k];if(!Object.keys(r.x).length)delete r.x}if(!r.s.length){delete r.s;noAlt(r)}}
/* nothing is counted any more: the version of the other phone is undone with it */
function noAlt(r){if(!r.alt)return;const K=r.alt.flatMap(v=>(v.s||[]).flatMap(keys));if(K.length)r.u=[...new Set((r.u||[]).concat(K))].sort();delete r.alt}

/* ---------- meals of one date ---------- */
function want(plan,food){const n={};return (plan.meals||[]).filter(m=>(m.items||[]).length).map(m=>{const b=SL[m.name]||'x'+hash(m.name).slice(0,5),k=n[b]=(n[b]||0)+1;return {sl:b+(k>1?k:''),n:m.name,f:m.items.map(x=>row(x.food,x.g,food))}})}
const row=(id,g,food)=>{const f=food(id);return f?[id,f.name,+g||0,+f.kcal||0,+f.p||0,+f.c||0,+f.f||0]:[id,'',+g||0,null,null,null,null]};
/* lay out a plan on a date. The day already has meals: nothing happens, unless o.again (regenerate, other type of day), which only touches meals that were not eaten.
   o: {food, today, tz, again, look}; look = only say what would change */
function lay(S,d,plan,o){if(d<shift(o.today,-KEEP))return {ok:0,why:'old'};fix(S);const D=recs(S,d).filter(R=>R.r.o===0);if(D.length&&!o.again)return {ok:0,why:'exists'};
  const w=want(plan,o.food),pg=D.reduce((a,R)=>Math.max(a,R.r.pg),0)+1,tv=hash([plan.type,plan.meals]).slice(0,6),out={ok:1,changed:[],kept:[],added:[]},busy=new Set(D.filter(R=>!free(S,R)).map(R=>R.r.sl));if(!w.length)return {ok:0,why:'empty'};
  for(const R of D){if(!free(S,R)){out.kept.push(R.id);continue}const i=w.findIndex(z=>z.sl===R.r.sl);if(!R.r.del)out.changed.push(R.id);if(i<0&&!o.look){R.r.del=1;R.r.pg=pg;R.r.pid=plan.id;upd(R.r)}}
  if(o.look){out.added=w.filter(z=>!busy.has(z.sl)).map(z=>({name:z.n,f:z.f}));return out}
  for(const z of w){const id=[acc(S),d,z.sl,0].join('|'),p=S.eat[id];if(p&&!free(S,{id,r:p}))continue;if(!p||p.del)out.added.push(id);
    const r={v:VER,r:(p?p.r:0)+1,g:p?p.g:0,d,sl:z.sl,o:0,tz:o.tz||'',n:z.n,pid:plan.id,tv,pg,f:z.f};if(p&&p.u)r.u=p.u;S.eat[id]=r}
  return out}

/* the day is emptied: meals that were not eaten go too (snap/back brings them back) */
function clear(S,d){fix(S);for(const R of recs(S,d))if(free(S,R)&&!R.r.del&&R.r.o===0){R.r.del=1;upd(R.r)}}

/* ---------- marking ---------- */
/* o: {today, by, at}: by = key of this tap, so the same tap sent twice is one marking */
function take(S,id,amt,o){fix(S);const R=get(S,id);if(!R||R.r.del)return {ok:0,why:'none'};const r=R.r;if(r.d>o.today)return {ok:0,why:'future'};
  if(o.by&&(r.s||[]).some(p=>keys(p).includes(o.by)))return {ok:0,why:'done'};if(r.alt)return {ok:0,why:'conflict'};
  const l=left(S,R);if(!l.some(g=>g>0))return {ok:0,why:'done'};const a=l.map((g,i)=>Math.min(g,Math.max(0,Math.round((+amt(g,i)||0)*10)/10)));if(!a.some(g=>g>0))return {ok:0,why:'empty'};
  const bad=r.f.filter((f,i)=>a[i]>0&&f[3]===null).map(f=>f[0]);if(bad.length)return {ok:0,why:'nofood',foods:bad};
  const q=put(S,R,a,o);upd(r);delete r.sk;return {ok:1,id,q,x:a.map((g,i)=>g>0?id+'~'+q+'~'+i:null).filter(Boolean)}}
function put(S,R,a,o){const r=R.r,q=r.g+'.'+(r.s||[]).length,D=(S.log=S.log||{})[r.d]||(S.log[r.d]={type:null,items:[]});r.s=(r.s||[]).concat({q,a,by:o.by||newKey(),at:o.at||Date.now()});
  a.forEach((g,i)=>{if(g>0)D.items.push({food:r.f[i][0],g,meal:r.n,x:R.id+'~'+q+'~'+i,o:g})});return q}
/* everything, or what is left of it */
const eat=(S,id,o)=>take(S,id,g=>g,o);
/* p = share of what is left (0.5, 0.75) or {number of the food: grams} */
const part=(S,id,p,o)=>take(S,id,typeof p==='number'?g=>p>=1?g:Math.round(g*p):(g,i)=>p[i],o);
/* whole day or several: only what was not eaten. Each meal answers for itself */
const many=(S,ids,o)=>[...new Set(ids)].map(id=>({id,...eat(S,id,{...o,by:undefined})}));
/* the only way to a second portion */
function more(S,id,o){fix(S);const R=get(S,id);if(!R||R.r.del)return {ok:0,why:'none'};if(R.r.d>o.today)return {ok:0,why:'future'};if(free(S,R))return {ok:0,why:'first'};
  const all=recs(S,R.r.d).filter(z=>z.r.sl===R.r.sl);if(o.by&&all.some(z=>(z.r.s||[]).some(p=>keys(p).includes(o.by))))return {ok:0,why:'done'};
  let n=1;for(;;n++){const z=all.find(z=>z.r.o===n);if(!z||free(S,z))break}
  const {d,sl,tz,n:name,pid,tv,pg,f}=R.r,k=[acc(S),d,sl,n].join('|'),p=S.eat[k],r={v:VER,r:p?p.r+1:1,g:p?p.g:0,d,sl,o:n,tz,n:name,pid,tv,pg,f:cp(f)};if(p&&p.u)r.u=p.u;
  const bad=f.filter(x=>x[3]===null).map(x=>x[0]);if(bad.length)return {ok:0,why:'nofood',foods:bad};S.eat[k]=r;return eat(S,k,o)}
function skip(S,id,on){fix(S);const R=get(S,id);if(!R||R.r.del)return {ok:0,why:'none'};if(!left(S,R).some(g=>g>0))return {ok:0,why:'done'};if(on===false)delete R.r.sk;else R.r.sk=1;upd(R.r);return {ok:1}}
/* other foods for this day only; the template stays */
function change(S,id,foods,food){fix(S);const R=get(S,id);if(!R||R.r.del)return {ok:0,why:'none'};if(!free(S,R))return {ok:0,why:'eaten'};if(!foods.length)return {ok:0,why:'empty'};
  const f=foods.map(x=>row(x.food,x.g,food)),bad=f.filter(x=>x[3]===null).map(x=>x[0]);if(bad.length)return {ok:0,why:'nofood',foods:bad};R.r.f=f;R.r.ed=1;delete R.r.alt;delete R.r.sk;upd(R.r);return {ok:1}}
/* takes back one marking (q) or all of the meal. Corrected entries stay: kept says how many. Doing it twice changes nothing */
function undo(S,id,q){fix(S);const R=get(S,id);if(!R)return {ok:0,why:'none'};const r=R.r,P=(r.s||[]).filter(p=>!q||p.q===q);if(!P.length)return {ok:0,why:'done',kept:mine(S,R).length};
  const D=S.log[r.d],hit=it=>{const c=cut(it.x);return c&&c.id===id&&P.some(p=>p.q===c.q)},n=D.items.length;D.items=D.items.filter(it=>!hit(it)||it.g!==it.o);
  noAlt(r);drop(r,P);r.g++;upd(r);return {ok:1,removed:n-D.items.length,kept:D.items.filter(hit).length}}
/* one entry of the log is removed by hand */
function remove(S,d,i){const it=items(S,d)[i],c=it&&cut(it.x),R=c&&get(S,c.id);if(!it)return;S.log[d].items.splice(i,1);if(R&&(R.r.s||[]).some(p=>p.q===c.q)){R.r.x={...(R.r.x||{}),[c.q+'~'+c.i]:it.g};
    const gone=R.r.s.filter(p=>p.a.every((a,j)=>!(a>0)||R.r.x[p.q+'~'+j]!==undefined));drop(R.r,gone);R.r.g++;upd(R.r)}}
/* two phones disagree: w = 0 the counted version is right, 1.. = the other one (alt[w-1]), 'both' = both parts were eaten (never more than the meal) */
function solve(S,id,w,o){fix(S);const R=get(S,id);if(!R||!R.r.alt)return {ok:0,why:'none'};const r=R.r,A=r.alt,v=w==='both'?A[0]:w?A[w-1]:null;o=o||{};if(w&&!v)return {ok:0,why:'none'};
  if(A.every(z=>!z.s)){if(v)r.f=v.f;delete r.alt;upd(r);return {ok:1}}
  if(w==='both'&&v.f)return {ok:0,why:'other'};
  const has=(L,p)=>(L||[]).some(z=>same(p,z)),other=A.flatMap(z=>z.s||[]).filter(p=>!has(r.s,p)),add=v?(v.s||[]).filter(p=>!has(r.s,p)):[],out=w&&w!=='both'?r.s.filter(p=>!has(v.s,p)):[];delete r.alt;
  if(out.length){S.log[r.d].items=items(S,r.d).filter(it=>{const c=cut(it.x);return !(c&&c.id===id&&out.some(p=>p.q===c.q))});drop(r,out)}
  r.u=[...new Set((r.u||[]).concat(other.flatMap(keys)))].sort();r.g++;if(w!=='both'&&v&&v.f)r.f=v.f;
  for(const p of add){const l=left(S,R),a=p.a.map((g,i)=>Math.min(g,l[i]));if(a.some(g=>g>0))put(S,R,a,{at:p.at,by:o.by})}upd(r);return {ok:1}}

/* ---------- undo of a bigger change (plan laid out again, day cleared), restore of a backup ---------- */
const snap=(S,d)=>cp({d,eat:Object.fromEntries(recs(S,d).map(R=>[R.id,R.r])),items:items(S,d)});
/* the day as it was in snap(). Undone markings never live again under the old key, so they come back as new ones */
function back(S,z){const d=z.d,ids=[...new Set([...recs(S,d).map(R=>R.id),...Object.keys(z.eat)])],lk=r=>r&&canon([r.pg,r.pid,r.del]),laid=ids.some(id=>id.endsWith('|0')&&lk((S.eat||{})[id])!==lk(z.eat[id])),pg=recs(S,d).reduce((a,R)=>Math.max(a,R.r.pg),0)+1,D=(S.log=S.log||{})[d]||(S.log[d]={type:null,items:[]});D.items=cp(z.items);S.eat=S.eat||{};
  for(const id of ids){const c=S.eat[id],p=z.eat[id];if(p&&c&&!laid&&canon(c)===canon(p))continue;if(!p){if(!(c.s||[]).length){c.del=1;c.pg=pg;upd(c)}continue}
    const r=S.eat[id]={...cp(p),r:Math.max(c?c.r:0,p.r)+1,g:Math.max(c?c.g:0,p.g)+1},U=[...new Set(((c||{}).u||[]).concat(p.u||[]))].sort(),R={id,r};if(U.length)r.u=U;
    const dead=(r.s||[]).filter(s=>keys(s).some(k=>U.includes(k)));if(!dead.length)continue;const T=dead.map(s=>[s,s.a.map((a,i)=>{const it=D.items.find(y=>y.x===id+'~'+s.q+'~'+i);return it?{...it}:null})]);
    drop(r,dead);for(const [s,L] of T)if(L.some(Boolean)){const q=r.g+'.'+(r.s||[]).length;r.s=(r.s||[]).concat({q,a:L.map(it=>it?it.o:0),by:newKey(),at:s.at});L.forEach((it,i)=>{if(it)D.items.find(y=>y.x===it.x).x=id+'~'+q+'~'+i})}}
  if(laid)for(const id in z.eat){const r=S.eat[id];if(!r.s&&r.o===0)r.pg=pg}
  fix(S)}
/* a backup (next) replaces the data (cur): what was undone or removed since stays removed, markings made since are gone with the rest */
function restore(cur,next){const C=cur.eat||{},N=next.eat=next.eat||{};
  for(const id of new Set([...Object.keys(C),...Object.keys(N)])){const c=C[id],n=N[id];if(!c)continue;const U=[...new Set((c.u||[]).concat((n||{}).u||[]))].sort();
    if(n&&canon(c)===canon(n))continue;if(!n&&!c.s&&!c.u&&!c.alt){N[id]=cp(c);continue}
    const r=N[id]={...cp(n||c),r:Math.max(c.r,n?n.r:0)+1,g:Math.max(c.g,n?n.g:0)+1},s=((n||{}).s||[]).filter(p=>!keys(p).some(k=>U.includes(k)));delete r.alt;delete r.s;delete r.x;if(s.length)r.s=s;if(U.length)r.u=U;
    const x={...((n||{}).x||{}),...(c.x||{})};for(const k of Object.keys(x))if(!s.some(p=>p.q===k.split('~')[0]))delete x[k];if(Object.keys(x).length)r.x=x}
  for(const d in next.log||{})next.log[d].items=items(next,d).filter(it=>{const c=cut(it.x),r=c&&N[c.id];return !r||(r.s||[]).some(p=>p.q===c.q)&&(r.x||{})[c.q+'~'+c.i]===undefined||!C[c.id]});fix(next);return next}
/* Undo of that restore: cur = after the restore, before = the data as it was */
function unrestore(cur,before){const C=cur.eat||{},B=before.eat=before.eat||{};for(const id in C){const c=C[id],b=B[id];if(b&&canon(b)===canon(c))continue;B[id]={...cp(b||c),r:Math.max(c.r,b?b.r:0)+1,g:Math.max(c.g,b?b.g:0)};if(!b){const r=B[id];delete r.s;delete r.x;delete r.alt;if(r.o===0)r.del=1}}return before}

/* ---------- reading ---------- */
const sums=()=>({kcal:0,p:0,c:0,f:0}),plus=(t,g,k,p,c,f)=>{t.kcal+=k*g/100;t.p+=p*g/100;t.c+=c*g/100;t.f+=f*g/100};
/* values per 100 g of a log entry: as they were when it was marked; null = the food does not exist (say so, never 0 kcal) */
function per(S,it,food){const c=cut(it.x),r=c&&(S.eat||{})[c.id],f=r&&r.f[c.i];if(f&&f[0]===it.food&&f[3]!==null)return {name:f[1],kcal:f[3],p:f[4],c:f[5],f:f[6]};return food(it.food)||null}
const eaten=(S,d)=>items(S,d).filter(it=>!it.pl);
/* the meals of a date for the screen. status: planned, eaten, partly, skipped */
function list(S,d){const N=Object.keys(SL);return recs(S,d).filter(R=>!R.r.del&&!(R.r.o>0&&free(S,R))).map(R=>{const r=R.r,l=left(S,R),any=mine(S,R).length>0,more=l.some(g=>g>0),t=sums(),bad=[];
    r.f.forEach((f,i)=>{if(l[i]>0)f[3]===null?bad.push(f[0]):plus(t,l[i],f[3],f[4],f[5],f[6])});
    return {id:R.id,name:r.n,slot:r.sl,occ:r.o,plan:r.pid,edited:!!r.ed,status:!any?r.sk?'skipped':'planned':more?'partly':'eaten',rest:any&&more&&!r.sk,skippedRest:any&&more&&!!r.sk,foods:r.f.map((f,i)=>({food:f[0],name:f[1],g:f[2],k:f[3],left:l[i],bad:f[3]===null})),left:t,bad,
      claim:R.id+'~'+r.g+'.'+(r.s||[]).length,marks:(r.s||[]).map(p=>({q:p.q,at:p.at})),conflict:r.alt?r.alt.map(v=>({f:v.f||r.f,a:(v.s||[]).reduce((a,p)=>p.a.map((g,i)=>g+(a[i]||0)),[]),plan:!v.s})):null}})
    .sort((a,b)=>rank(a)-rank(b)||cmp(a.slot,b.slot)||a.occ-b.occ);
  function rank(m){const p=(S.plans||[]).find(p=>p.id===m.plan),i=p?p.meals.findIndex(x=>x.name===m.name):-1,j=N.indexOf(m.name);return i>=0?i:j>=0?j:9}}
/* eaten / still planned / together. o.sum=false (under 18): no projection. bad = foods without values, not counted */
function totals(S,d,food,o){const e=sums(),p=sums(),bad=[];items(S,d).forEach(it=>{const f=per(S,it,food);if(!f){bad.push(it.food);return}plus(it.pl?p:e,+it.g||0,f.kcal,f.p,f.c,f.f)});
  const L=list(S,d);L.forEach(m=>{if(m.status==='planned'||m.rest){for(const k in p)p[k]+=m.left[k];bad.push(...m.bad)}});
  return {eaten:e,planned:p,sum:o&&o.sum===false?null:{kcal:e.kcal+p.kcal,p:e.p+p.p,c:e.c+p.c,f:e.f+p.f},bad:[...new Set(bad)],conflict:L.some(m=>m.conflict)}}
const M={VER,pick,join,fix,lay,clear,has:(S,d)=>recs(S,d).length>0,eat,part,many,more,skip,change,undo,remove,solve,snap,back,restore,unrestore,per,eaten,list,totals};
W.MEALS=M;if(typeof module!=='undefined'&&module.exports)module.exports=M})();
