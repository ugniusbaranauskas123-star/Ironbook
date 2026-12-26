/* Ironbook: joining the data of this phone with the data on the server.
   Every record (a workout, a meal plan, a day of food, a weight, one setting) is compared on its own with a "base":
   short fingerprints of what both sides had the last time they were the same. So it is known WHO changed a record, not only that it differs.
   Changed on one side -> that side. Changed on both -> this phone's version is used and the other one is kept in S.conf, never dropped. */
window.SYNC=(()=>{
const LISTS={sessions:'id',templates:'id',plans:'id',custom:'id',open:'id',conf:'id',weights:'date'},MAPS=['log','steps','eat','shop'],OBJ=['profile'],SKIP=new Set(['_t','cloud','last','v','sy']);
/* the server returns object keys in another order, so fingerprints use sorted keys */
function canon(v){if(v===undefined||v===null)return 'null';if(Array.isArray(v))return '['+v.map(canon).join(',')+']';if(typeof v==='object')return '{'+Object.keys(v).filter(k=>v[k]!==undefined&&v[k]!==null).sort().map(k=>JSON.stringify(k)+':'+canon(v[k])).join(',')+'}';return JSON.stringify(v)}
function hash(v){const s=canon(v);let a=0xdeadbeef,b=0x41c6ce57;for(let i=0;i<s.length;i++){const c=s.charCodeAt(i);a=Math.imul(a^c,2654435761);b=Math.imul(b^c,1597334677)}
  a=Math.imul(a^a>>>16,2246822507)^Math.imul(b^b>>>13,3266489909);b=Math.imul(b^b>>>16,2246822507)^Math.imul(a^a>>>13,3266489909);return (4294967296*(2097151&b)+(a>>>0)).toString(36)}
const nil=v=>v===undefined||v===null;
function parts(S){const M=new Map(),put=(k,v)=>{if(!nil(v))M.set(k,v)};
  for(const k in S){const v=S[k];if(SKIP.has(k)||nil(v))continue;
    if(LISTS[k]&&Array.isArray(v))v.forEach((x,i)=>put(k+':'+(nil(x&&x[LISTS[k]])?'#'+i:x[LISTS[k]]),x));
    else if(k==='log')for(const d in v){const x=v[d];if(x&&((x.items||[]).length||x.type))put('log:'+d,x)}
    else if((k==='steps'||k==='eat'||k==='shop')&&typeof v==='object')for(const d in v)put(k+':'+d,v[d]);
    else if(OBJ.includes(k))for(const q in v)put(k+':'+q,v[q]);
    else if(k==='targets')for(const t in v)for(const q in v[t]||{})put('targets:'+t+'.'+q,v[t][q]);
    else put('top:'+k,v)}
  return M}
const cut=k=>{const i=k.indexOf(':');return [k.slice(0,i),k.slice(i+1)]};
/* write one record into S; undefined removes it */
function set(S,key,v){const [t,id]=cut(key);
  if(LISTS[t]){const f=LISTS[t],L=S[t]=S[t]||[],i=L.findIndex(x=>String(x[f])===id);if(v===undefined){if(i>=0)L.splice(i,1)}else if(i>=0)L[i]=v;else L.push(v);if(t==='sessions'||t==='weights')byDate(L)}
  else if(MAPS.includes(t)){S[t]=S[t]||{};if(v===undefined)delete S[t][id];else S[t][id]=v}
  else if(t==='profile'){S.profile=S.profile||{};S.profile[id]=v===undefined?null:v}
  else if(t==='targets'){const [a,b]=id.split('.');((S.targets=S.targets||{})[a]=S.targets[a]||{})[b]=v===undefined?0:v}
  else S[id]=v===undefined?null:v}
const byDate=L=>{const I=new Map(L.map((x,i)=>[x,i]));L.sort((a,b)=>String(a.date).localeCompare(String(b.date))||I.get(a)-I.get(b))};
/* a day of food also keeps a fingerprint of every item, so one corrected item is not mistaken for a second one */
const add=(B,k,v)=>{B[k]=hash(v);if(k.startsWith('log:'))B['#'+k]=(v.items||[]).map(hash).join(' ')};
const base=S=>{const B={};for(const [k,v] of parts(S))add(B,k,v);return B};
/* the same in small steps, so the screen never waits */
async function baseSlow(S){const B={};let t=performance.now();for(const [k,v] of parts(S)){add(B,k,v);if(performance.now()-t>6){await new Promise(r=>setTimeout(r));t=performance.now()}}return B}
/* both sides changed the same day of food: what each side added is added, what either removed is removed.
   both = the same item was changed on both sides and the person should look: 1 = both versions of it are there, 2 = it has a key, so one version is counted */
function foods(a,b,old){const ha=(a||[]).map(hash),hb=(b||[]).map(hash),X=new Set(),auto=new Set(); /* an entry with a key (x) is there once or not at all (meals.js); auto = as it was added, not corrected by hand */
  [[a,ha],[b,hb]].forEach(([L,H])=>(L||[]).forEach((i,j)=>{if(i&&i.x){X.add(H[j]);if(i.g===i.o)auto.add(H[j])}}));const n=L=>{const M=new Map();L.forEach(h=>M.set(h,X.has(h)?1:(M.get(h)||0)+1));return M},A=n(ha),C=n(hb),O=old===undefined?null:n(old.split(' ').filter(Boolean)),D=new Map(),left=new Map(),out=[];let gone=false,na=false,nb=false,loose=false;
  /* the same planned item without a key (v95) was marked as eaten on both sides: that is one item, not two */
  if(O)(a||[]).forEach((x,i)=>{const h=ha[i],o=O.get(h)||0;if(x.pl||x.x||!C.has(h)||D.has(h))return;const p=hash({...x,pl:1}),d=Math.min(A.get(h)-o,C.get(h)-o,(O.get(p)||0)-Math.max(A.get(p)||0,C.get(p)||0));if(d>0){D.set(h,d);D.set(p,-d)}});
  for(const h of new Set([...A.keys(),...C.keys(),...(O?O.keys():[])])){const d=D.get(h)||0,q=Math.max(0,d),x=(A.get(h)||0)-q,y=(C.get(h)||0)-q,o=(O?O.get(h)||0:0)+Math.min(0,d);left.set(h,X.has(h)&&x&&y?1:O?Math.max(0,x+y-o)+q:Math.max(x,y));if(O){if(x<o&&y<o)gone=true;if(x>o&&!auto.has(h)){na=true;if(!X.has(h))loose=true}if(y>o&&!auto.has(h)){nb=true;if(!X.has(h))loose=true}}}
  const take=(L,H)=>L.forEach((x,i)=>{if(left.get(H[i])>0){left.set(H[i],left.get(H[i])-1);out.push(x)}});take(a||[],ha);take(b||[],hb);return {items:out,both:gone&&na&&nb?loose?1:2:0}}
/* two versions of one food on the shopping list ({g,d,e,at}) or of the list itself ("@": {c,at,days,tr}, c = when the marks were cleared: the later one) */
function shopJoin(k,a,b){if(!a||!b)return a||b;const x=(+a.at||0)-(+b.at||0),v=x>0||!x&&canon(a)>canon(b)?a:b;return k==='shop:@'?{...v,c:Math.max(+a.c||0,+b.c||0)}:v}
/* L = this phone, R = server, B = base or null (never joined before), rNew = without a base: is the server's copy newer.
   old = the server's copy was written by an app version that overwrites everything: a record missing there is not a deletion.
   Returns the joined data plus: same = equal to the server, changed = this phone's data changed */
function merge(L,R,B,rNew,now,old){const l=parts(L),r=parts(R),out=new Map(),conf=[],H=(M,k)=>M.has(k)?hash(M.get(k)):undefined,
  lost=(k,v,both)=>{const c={id:hash([k,v]),k,v,at:now||0};if(both)c.both=both;if(!conf.some(x=>x.id===c.id))conf.push(c)},late=[],E=window.MEALS,rst=(L.rst||0)-(R.rst||0);
  /* a goal chosen on both phones: the newer choice counts, whole (goal, speed and targets together), without a question */
  const GOAL=k=>k.startsWith('targets:')||['profile:goals','profile:goal','profile:rate','profile:tgh','profile:goalAt'].includes(k),
    ga=l.get('profile:goalAt'),gb=r.get('profile:goalAt'),gn=ga&&gb&&ga!==gb&&(!B||H(l,'profile:goalAt')!==B['profile:goalAt']&&H(r,'profile:goalAt')!==B['profile:goalAt'])?(ga>gb?1:-1):0;
  for(const k of new Set([...l.keys(),...r.keys()])){let a=l.get(k),b=r.get(k),v;const ha=H(l,k),hb=H(r,k);
    /* a day of food with everything removed is an empty day, not a missing one */
    if(B&&!old&&k.startsWith('log:')&&ha!==B[k]&&hb!==B[k]&&B['#'+k]!==undefined){a=a||{items:[],type:null};b=b||{items:[],type:null}}
    if(ha===hb)v=a;
    /* targets typed by hand on the other phone are not dropped silently: they can be taken back */
    else if(gn&&GOAL(k)){v=gn>0?a:b;const x=gn>0?b:a;if(k.startsWith('targets:')&&!nil(x)&&(gn>0?r:l).get('profile:tgh')&&(!B||(gn>0?hb:ha)!==B[k]))lost(k,x)}
    /* planned meals: meals.js joins them. One that is missing was lost by an older version, except after a reset of the profile on that side */
    else if(E&&k.startsWith('eat:')){const was=B&&(B[k]||B['top:eat']);v=!a&&was&&rst>0&&(!B[k]||hb===B[k])||!b&&was&&rst<0&&(!B[k]||ha===B[k])?undefined:E.pick(a,b,{a:ha,b:hb,o:B?B[k]:undefined})}
    /* shopping list: every food on its own, the newest tap counts, never a question. A missing one was only not known there (taking a tick off writes g:0), except after a reset */
    else if(k.startsWith('shop:')){const was=B&&(B[k]||B['top:shop']);v=!a&&was&&rst>0&&(!B[k]||hb===B[k])||!b&&was&&rst<0&&(!B[k]||ha===B[k])?undefined:shopJoin(k,a,b)}
    /* the under-18 mark: a missing one was only lost by an older version (whoever may take it off writes 0), and the limits win over a question */
    else if(k==='profile:u18'&&(a||b)&&(nil(a)||nil(b)||ha!==(B&&B[k])&&hb!==(B&&B[k])))v=a||b;
    else if(old&&b===undefined)v=a;
    else if(B&&ha===B[k])v=b;
    else if(B&&hb===B[k])v=a;
    else if(a===undefined)v=b;else if(b===undefined)v=a; /* deleted here, changed there (or the other way): the changed one stays */
    else if(k.startsWith('log:')){const f=foods(a.items,b.items,B?B['#'+k]:undefined);v={...b,...a,type:a.type==null?b.type:a.type,items:f.items};if(f.both)lost(k,b,f.both)}
    else if(k==='profile:weight'){v=a;late.push(k)}
    else if(k==='top:onb')v=a||b;
    /* answers to the later questions are joined; the newest age date and the first setup date count: nothing to choose */
    else if(k==='profile:later'&&a&&b){v={...b};for(const q in a)if(!v[q]||String(a[q].d)>=String(v[q].d))v[q]=a[q]}
    /* consent for body and health data: the newest decision counts, never a question */
    else if(k==='profile:hcon'&&a&&b)v=String(a.at)>=String(b.at)?a:b;
    /* the bars and plates somebody has: the newest answer, never a question */
    else if(k==='profile:gear'&&a&&b)v=String(a.at)>=String(b.at)?a:b;
    /* weekly rhythm (rhythm.js): the same week's number or the same pause changed on both: the later choice counts, a number taken from the plan is the earliest; never a question */
    else if((k.startsWith('profile:rhn:')||k.startsWith('profile:rhp:'))&&a&&b){const x=String(a.at||''),y=String(b.at||'');v=x>y||x===y&&canon(a)>canon(b)?a:b}
    /* which version of a coach's plan was taken over (coach.js): the later one */
    else if(k.startsWith('profile:co:')&&a&&b)v=String(a)>String(b)?a:b;
    else if(k==='profile:ageAt'&&a&&b)v=a>b?a:b;else if(k==='profile:setAt'&&a&&b)v=a<b?a:b;
    else if(k==='profile:mp'||k==='profile:bgKey')v=a; /* only remembers an answer about meal plans: nothing to choose */
    else if(k==='top:active'&&a.id!==b.id){v=a;late.push(['open',b])}
    else if(B){v=a;lost(k,b)}
    else if(rNew){v=b;lost(k,a)}else v=a; /* no base and this phone is newer: the server only has an older copy */
    if(v!==undefined)out.set(k,v)}
  /* "stop and delete" on one phone, a goal on the other: calculated targets do not come back; typed ones stay, also those of the phone whose goal lost */
  if(gn){const h=out.get('profile:hcon');if(h&&!h.on&&h.d&&!out.get('profile:tgh')){const o=gn>0?r:l,h1=o.get('profile:tgh');for(const k of new Set([...out.keys(),...(h1?o.keys():[])]))if(k.startsWith('targets:'))out.set(k,h1?o.get(k)||0:0);if(h1)out.set('profile:tgh',h1);for(let i=conf.length;i--;)if(conf[i].k.startsWith('targets:'))conf.splice(i,1)}}
  const S={};for(const k in L)if(SKIP.has(k))S[k]=L[k];for(const k of Object.keys(LISTS))S[k]=[];S.log={};S.steps={};S.profile={};S.targets={};
  for(const k in L.profile||{})S.profile[k]=null;for(const k in R.profile||{})S.profile[k]=null;
  for(const X of [L,R])for(const k in X)if(!SKIP.has(k)&&!(k in S))S[k]=null;
  /* this phone's order first, then what is new from the server */
  for(const [k,v] of out){const [t]=cut(k);if(LISTS[t])S[t].push(v);else set(S,k,v)}
  late.forEach(x=>{if(Array.isArray(x)){if(!S.open.some(o=>o.id===x[1].id))S.open.push(x[1])}});
  byDate(S.sessions);byDate(S.weights);if(late.includes('profile:weight')&&S.weights.length)S.profile.weight=S.weights[S.weights.length-1].kg;
  /* the log and the planned meals agree again; a version kept aside by an older app goes into the meals */
  if(E){S.eat=JSON.parse(JSON.stringify(S.eat||{}));S.conf=S.conf.filter(c=>{if(c.k!=='top:eat')return true;for(const i in c.v||{})S.eat[i]=S.eat[i]?E.pick(S.eat[i],c.v[i],{}):c.v[i];return false});
    E.fix(S,now).forEach(d=>{const x=r.get('log:'+d);if(x&&!conf.some(c=>c.k==='log:'+d))lost('log:'+d,x,2)})}
  /* one workout must not be both finished and unfinished */
  const fin=new Map(S.sessions.map(s=>[s.id,s])),plain=x=>{const y={...x};delete y.past;return y};
  const twice=(x,k)=>{const f=x&&fin.get(x.id);if(!f)return false;const mine=(L.active&&L.active.id===x.id)||(L.open||[]).some(o=>o.id===x.id),hx=hash(plain(x)),old=B&&[B['top:active'],B['open:'+x.id]].includes(hx);
    if(mine&&!old){S.sessions=S.sessions.filter(s=>s!==f);lost('sessions:'+f.id,f);return false}if(!old)lost('open:'+x.id,x);return true};
  if(twice(S.active))S.active=null;S.open=S.open.filter(x=>!twice(x)&&!(S.active&&S.active.id===x.id));
  conf.forEach(c=>{if(!S.conf.some(x=>x.id===c.id))S.conf.push(c)});S.conf=S.conf.slice(-30);
  const eq=(A,C)=>{const a=base(A),c=base(C),K=Object.keys(a);return K.length===Object.keys(c).length&&K.every(k=>a[k]===c[k])};
  return {S,same:eq(S,R),changed:!eq(S,L),conf:conf.length}}
/* a small store for bigger copies (the coach's clients); localStorage is too small for them */
const db=()=>new Promise((ok,no)=>{const q=indexedDB.open('ironbook',1);q.onupgradeneeded=()=>q.result.createObjectStore('kv');q.onsuccess=()=>ok(q.result);q.onerror=()=>no(q.error)});
const tx=async(m,f)=>{try{const d=await db();return await new Promise((ok,no)=>{const t=d.transaction('kv',m),q=f(t.objectStore('kv'));t.oncomplete=()=>{d.close();ok(q.result)};t.onerror=t.onabort=()=>{d.close();no(t.error)}})}catch(e){return undefined}};
return {canon,hash,parts,base,baseSlow,merge,set,kv:{get:k=>tx('readonly',s=>s.get(k)),set:(k,v)=>tx('readwrite',s=>s.put(v,k)),del:k=>tx('readwrite',s=>s.delete(k))}}})();
