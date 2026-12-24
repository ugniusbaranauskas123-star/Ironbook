// Checks the joining rules in sync.js: node tools/sync_test.js
global.window={};require('../sync.js');const X=window.SYNC,c=x=>JSON.parse(JSON.stringify(x));let ok=0,bad=0;const T=(n,v,i)=>{v?ok++:(bad++,console.log('FAIL',n,i||''))};
const S0={v:3,name:'A',onb:true,program:'ul',profile:{age:25,weight:80,pk:null},steps:{'2026-12-10':5000},targets:{train:{kcal:2700},rest:{kcal:2400}},templates:[{id:'t1',name:'U'}],sessions:[{id:'s1',date:'2026-12-10',name:'U',ex:[]},{id:'s2',date:'2026-12-12',name:'L',ex:[]}],active:null,open:[],weights:[{date:'2026-12-10',kg:80}],custom:[],plans:[{id:'p1',name:'P'}],log:{'2026-12-10':{items:[{food:'a',g:100,meal:'L'}],type:null}}};
const B=X.base(S0);let L,R,m;
const shuffle=o=>Array.isArray(o)?o.map(shuffle):o&&typeof o==='object'?Object.fromEntries(Object.entries(o).reverse().map(([k,v])=>[k,shuffle(v)])):o;
m=X.merge(c(S0),shuffle(c(S0)),B);T('same, keys in another order',m.same&&!m.changed&&!m.conf);
L=c(S0);R=c(S0);L.sessions.push({id:'s3',date:'2026-12-14',ex:[]});R.sessions.push({id:'s4',date:'2026-12-13',ex:[]});L.weights.push({date:'2026-12-14',kg:79});R.weights.push({date:'2026-12-13',kg:81});m=X.merge(L,R,B);T('both added',m.S.sessions.map(s=>s.id).join()==='s1,s2,s4,s3'&&m.S.weights.map(w=>w.kg).join()==='80,81,79'&&!m.conf&&!m.same&&m.changed);
L=c(S0);R=c(S0);L.sessions.shift();R.plans=[];m=X.merge(L,R,B);T('deleted on each side',m.S.sessions.length===1&&!m.S.plans.length&&!m.conf);
L=c(S0);R=c(S0);L.sessions.shift();R.sessions[0].notes='x';m=X.merge(L,R,B);T('deleted here, changed there: stays',m.S.sessions.length===2&&m.S.sessions[0].notes==='x');
L=c(S0);R=c(S0);L.sessions[0].notes='phone';R.sessions[0].notes='server';m=X.merge(L,R,B,false,1);T('both changed: phone used, other kept',m.S.sessions[0].notes==='phone'&&m.S.conf.length===1&&m.S.conf[0].v.notes==='server'&&m.S.sessions.length===2);
const m2=X.merge(c(m.S),R,B,false,2);T('   joined twice (interrupted): nothing doubled',m2.S.conf.length===1&&m2.S.sessions.length===2);
L=c(S0);R=c(S0);L.log['2026-12-10'].items.push({food:'b',g:50,meal:'L'});R.log['2026-12-10'].items.push({food:'c',g:60,meal:'D'});m=X.merge(L,R,B);T('food of one day from both',m.S.log['2026-12-10'].items.map(i=>i.food).join()==='a,b,c'&&!m.conf);L=c(S0);R=c(S0);L.log['2026-12-10'].items[0].g=150;R.log['2026-12-10'].items.push({food:'c',g:60,meal:'D'});m=X.merge(L,R,B);T('amount corrected here, food added there',m.S.log['2026-12-10'].items.map(i=>i.food+i.g).join()==='a150,c60'&&!m.conf);L=c(S0);R=c(S0);L.log['2026-12-10'].items[0].g=150;R.log['2026-12-10'].items[0].g=200;m=X.merge(L,R,B);T('same amount corrected on both: both stay and the person is told',m.S.log['2026-12-10'].items.length===2&&m.S.conf.length===1&&m.S.conf[0].both);L=c(S0);R=c(S0);L.log['2026-12-10'].items.push({food:'a',g:100,meal:'L'});R.log['2026-12-10'].items=[];m=X.merge(L,R,B);T('one more here, all removed there',m.S.log['2026-12-10'].items.length===1);
L=c(S0);R=c(S0);L.log['2026-12-10'].items.push({food:'a',g:100,meal:'L'});m=X.merge(L,R,B);T('same food twice on purpose stays twice',m.S.log['2026-12-10'].items.length===2&&!m.conf);
L=c(S0);R=c(S0);L.profile.age=26;R.profile.pk=2;R.targets.train.kcal=2800;m=X.merge(L,R,B);T('settings one by one',m.S.profile.age===26&&m.S.profile.pk===2&&m.S.targets.train.kcal===2800&&!m.conf);
L=c(S0);R=c(S0);L.profile.weight=79;L.weights.push({date:'2026-12-14',kg:79});R.profile.weight=82;R.weights.push({date:'2026-12-15',kg:82});m=X.merge(L,R,B);T('weight in profile = latest',m.S.profile.weight===82&&!m.conf);
// v90: replaced meal plans = one value; the answer about them never asks
L=c(S0);R=c(S0);L.planBak=[{i:0,p:{id:'p1'}}];L.profile.mp={k:[],off:['p1']};R.profile.mp={k:[1],off:[]};m=X.merge(L,R,B);T('replaced plans kept, answer joined quietly',m.S.planBak.length===1&&m.S.profile.mp.off[0]==='p1'&&!m.conf);
const BP=X.base(L);R=c(L);R.planBak=null;m=X.merge(c(L),R,BP);T('brought back elsewhere: gone here',!m.S.planBak&&!m.conf);
// workouts in progress
const A={id:'w1',date:'2026-12-16',t0:5,ex:[{name:'B',sets:[{w:'60',r:'8',done:true}]}]};
let Z=c(S0);Z.active=c(A);let BZ=X.base(Z);
L=c(Z);R=c(Z);R.active=null;R.sessions.push({id:'w1',date:'2026-12-16',ex:A.ex});m=X.merge(L,R,BZ);T('finished elsewhere, untouched here',!m.S.active&&m.S.sessions.filter(s=>s.id==='w1').length===1&&!m.conf);
L.active.ex[0].sets.push({w:'60',r:'7',done:true});m=X.merge(L,R,BZ);T('finished elsewhere, continued here: stays open, other kept',m.S.active&&m.S.active.ex[0].sets.length===2&&!m.S.sessions.some(s=>s.id==='w1')&&m.S.conf.length===1);
L=c(Z);L.open=[{...L.active,past:true}];L.active=null;m=X.merge(L,R,BZ);T('parked here, finished elsewhere',!m.S.open.length&&m.S.sessions.some(s=>s.id==='w1')&&!m.conf,JSON.stringify(m.S.conf));
L=c(S0);R=c(S0);L.active=c(A);R.active={...c(A),id:'w2'};m=X.merge(L,R,B);T('two different workouts open',m.S.active.id==='w1'&&m.S.open.length===1&&m.S.open[0].id==='w2');
// without a base
L=c(S0);R=c(S0);L.sessions[0].notes='new';R.sessions.push({id:'s9',date:'2026-12-15',ex:[]});m=X.merge(L,R,null,false);T('first time, phone newer',m.S.sessions[0].notes==='new'&&m.S.sessions.length===3&&!m.conf);m=X.merge(L,R,null,true);T('first time, server newer: other kept',!m.S.sessions[0].notes&&m.S.conf.length===1);
// random: two devices, many rounds, always the same result on both and nothing lost
let seed=3;const rnd=n=>{seed=seed*16807%2147483647;return seed%n};
for(let q=0;q<400;q++){let srv=c(S0),P=[0,1].map(()=>({s:c(S0),b:X.base(S0)})),made=new Set(),del=new Set();
  for(let r=0;r<25;r++){const d=P[rnd(2)],k=rnd(6),id='n'+q+'_'+r;
    if(k<2){d.s.sessions.push({id,date:'2026-12-'+(10+rnd(9)),ex:[rnd(99)]});made.add(id)}else if(k===2&&d.s.sessions.length>2){const i=rnd(d.s.sessions.length);del.add(d.s.sessions[i].id);d.s.sessions.splice(i,1)}else if(k===3)(d.s.log['2026-12-1'+rnd(3)]=d.s.log['2026-12-1'+rnd(1)]||{items:[]}).items=((d.s.log['2026-12-10']||{}).items||[]).concat({food:id,g:1});else if(k===4)d.s.profile.age=rnd(90);
    if(rnd(3)===0){const y=P[rnd(2)],g=X.merge(y.s,srv,y.b,false,r);y.s=c(g.S);srv=c(g.S);y.b=X.base(srv)}}
  for(const y of[P[0],P[1],P[0]]){const g=X.merge(y.s,srv,y.b,false,99);y.s=c(g.S);srv=c(g.S);y.b=X.base(srv)}
  const e=JSON.stringify(X.base(P[0].s))&&X.canon(X.base(P[0].s))===X.canon(X.base(P[1].s));const ids=P[0].s.sessions.map(s=>s.id);
  if(!e||new Set(ids).size!==ids.length||[...made].some(i=>!del.has(i)&&!ids.includes(i))){T('random round '+q,false);break}ok++}
/* a goal chosen differently on two phones: the newer one, whole, whoever comes online last */
{const G0=c(S0);Object.assign(G0.profile,{goals:['lose'],goal:-300,rate:.5});G0.targets={train:{kcal:2000},rest:{kcal:1900}};const B0=X.base(G0),mk=(g,r,kt,kr,at)=>{const s=c(G0);Object.assign(s.profile,{goals:[g],rate:r,goalAt:at});s.targets={train:{kcal:kt},rest:{kcal:kr}};return s},v=m=>[m.S.profile.goals[0],m.S.profile.rate,m.S.targets.train.kcal,m.S.targets.rest.kcal,(m.S.conf||[]).length].join();
  const old1=mk('lose',.25,2100,2000,'2026-12-24T10:00:00.000Z'),new1=mk('keep',null,2400,2300,'2026-12-24T11:00:00.000Z');
  for(const [n,l,r] of [['the older phone joins last',old1,new1],['the newer phone joins last',new1,old1]])for(const b of [B0,null])T('two goals: '+n+(b?'':', never joined before'),v(X.merge(l,r,b,false,99))==='keep,,2400,2300,0');
  /* chosen on one phone only: that choice, the other phone's records stay */
  const w=c(G0);w.weights=(w.weights||[]).concat({date:'2026-12-24',kg:70});const m=X.merge(w,new1,B0,false,99);T('goal on one phone, a weigh-in on the other',v(m)==='keep,,2400,2300,0'&&m.S.weights.some(x=>x.kg===70));
  /* typed by hand on the phone whose goal lost: kept to choose */
  {const h=mk('keep',null,2222,2222,'2026-12-24T10:00:00.000Z');h.profile.tgh=1;for(const [l,r] of [[h,new1],[new1,h]]){const z=X.merge(l,r,B0,false,99);T('typed targets are kept to choose',z.S.targets.train.kcal===2400&&z.S.conf.some(x=>x.k==='targets:train.kcal'&&x.v===2222),z.S.conf)}}
  /* stop and delete here, a newer goal there */
  {const d=mk('lose',.25,0,0,'2026-12-24T10:00:00.000Z');d.profile.hcon={v:1,at:'2026-12-24T12:00:00.000Z',on:false,d:1};for(const [l,r] of [[d,new1],[new1,d]]){const z=X.merge(l,r,B0,false,99);T('deleted body data: no calculated targets come back',z.S.targets.train.kcal===0&&z.S.targets.rest.kcal===0&&!z.S.conf.length)}
   /* typed 2222 + deleted on one phone (either one), a newer goal on the other, both orders */
   for(const del of[0,1])for(const ord of[0,1]){const a=mk('keep',null,2222,2222,'2026-12-24T10:00:00.000Z');a.profile.tgh=1;const n=mk('build',.2,2700,2600,'2026-12-24T11:00:00.000Z');Object.assign((del?n:a).profile,{hcon:d.profile.hcon});if(del)n.targets={train:{kcal:0},rest:{kcal:0}};
     const z=ord?X.merge(a,n,B0,false,99):X.merge(n,a,B0,false,99);T('typed targets, deleted data, newer goal '+del+ord,z.S.profile.goals[0]==='build'&&z.S.targets.train.kcal===2222&&z.S.targets.rest.kcal===2222&&z.S.profile.tgh===1&&!z.S.conf.length,z.S)}
   const h=c(new1);h.profile.tgh=1;T('… typed ones stay',X.merge(d,h,B0,false,99).S.targets.train.kcal===2400)}
  /* the other phone has a version that does not write the time: nothing is lost, the person is asked */
  const o=mk('build',.2,2700,2600);delete o.profile.goalAt;const q=X.merge(new1,o,B0,false,99);T('an old version: the other goal is kept to choose',(q.S.conf||[]).some(x=>x.k==='profile:goals'));}
const big=c(S0);for(let i=0;i<800;i++)big.sessions.push({id:'b'+i,date:'2026-01-01',name:'U',ex:Array.from({length:7},()=>({name:'Bench press',unit:'kg',target:'4 × 6-8',sets:[1,2,3,4].map(()=>({w:'60',r:'8',done:true}))}))});let t=performance.now();const bb=X.base(big);const t1=performance.now()-t;t=performance.now();X.merge(big,c(big),bb);console.log('passed',ok,'failed',bad,'| 800 workouts: fingerprints',Math.round(t1),'ms, join',Math.round(performance.now()-t),'ms, base',Math.round(JSON.stringify(bb).length/1024),'KB');
