// The questions of the setup, every branch. node tools/flow_test.js
const fs=require('fs'),path=require('path'),window={};for(const f of['foods.js','planner.js','flow.js'])new Function('window',fs.readFileSync(path.join(__dirname,'..',f),'utf8'))(window);
const F=window.IB_FLOW;let n=0,bad=0;const T=(name,got,want=true)=>{n++;if(JSON.stringify(got)!==JSON.stringify(want)){bad++;console.log('NO  '+name+'\n    got  '+JSON.stringify(got)+'\n    want '+JSON.stringify(want))}};
const NO={h0:'n',h1:'n',h2:'n',h3:'n'},FOOD=['sex','height','weight','move','sport','diet','meals','avoid'];
/* answers a person could give on each screen */
const A={age:{age:'30'},rate:{rate:.25},hc:NO,days:{bgd:3},min:{bgm:'30'},place:{bge:'gym'},focus:{focus:'str'},prog:{prog:'ul'},cardio:{cardio:['Running']},pain:{painOk:1},sex:{sex:'f'},height:{height:'165,5'},weight:{weight:'60.5'},move:{act:1.38},sport:{nosp:'y'},diet:{diet:['all']},meals:{meals:4},avoid:{avoid:['fish']},want:{want:'all'},goal:{goal:'lose',gt:1},train:{train:['gym']},lvl:{lvl:'new'}};
function walk(over={},x={},O={}){let id=F.path(O,x)[0],seen=[];for(let i=0;i<40&&id!=='sum';i++){seen.push(id);T('stays without an answer: '+id,F.ok(id,O,x)||F.next(id,O,x)===id);Object.assign(O,JSON.parse(JSON.stringify(over[id]||A[id])));const to=F.next(id,O,x);if(to===id){seen.push('STOP');break}T('Back returns to '+id,F.back(to,O,x)===id);id=to}return {seen,O}}
const S=(name,over,x,want)=>{const r=walk(over,x);T(name,r.seen,want);return r.O};
/* 1. the branches */
const all=S('all, new, gym',{},{},['age','want','goal','rate','train','lvl','hc','days','min','place','pain',...FOOD]);T('… beginner plan and targets',F.result(all,{}),{limits:false,plan:'beginner',targets:true,gaps:[]});
S('all, new, gym + cardio, 4 days: what matters more',{train:{train:['gym','cardio']},days:{bgd:4}},{},['age','want','goal','rate','train','cardio','lvl','hc','days','min','place','focus','pain',...FOOD]);
S('… building muscle: not asked',{goal:{goal:'build',gt:1},train:{train:['gym','cardio']},days:{bgd:4}},{},['age','want','goal','rate','train','cardio','lvl','hc','days','min','place','pain',...FOOD]);
S('keep: no speed',{goal:{goal:'keep',gt:1}},{},['age','want','goal','train','lvl','hc','days','min','place','pain',...FOOD]);
let O=S('all, trains already',{lvl:{lvl:'exp'}},{},['age','want','goal','rate','train','lvl','prog',...FOOD]);T('… ready-made program',F.result(O,{}).plan,'program');
O=S('training only',{want:{want:'train'}},{},['age','want','train','lvl','hc','days','min','place','pain']);T('… no targets, nothing "missing"',[F.result(O,{}).targets,F.result(O,{}).gaps],[false,[]]);
S('training only, cardio',{want:{want:'train'},train:{train:['cardio']}},{},['age','want','train','cardio','lvl','hc','days','min']);
O=S('food only',{want:{want:'food'}},{},['age','want','goal','rate',...FOOD]);T('… no training plan',F.result(O,{}),{limits:false,plan:'',targets:true,gaps:[]});
O=S('log only',{want:{want:'log'}},{},['age','want','train']);T('… nothing is made',F.result(O,{}),{limits:false,plan:'',targets:false,gaps:[]});
O=S('health check refused',{hc:{hno:1}},{},['age','want','goal','rate','train','lvl','hc',...FOOD]);T('… no plan, targets stay',F.result(O,{}),{limits:false,plan:'',targets:true,gaps:[]});
O=S('a yes without a doctor',{hc:{...NO,h1:'y'}},{},['age','want','goal','rate','train','lvl','hc',...FOOD]);T('… no plan',F.result(O,{}).plan,'');
O=S('a yes and a doctor said yes',{hc:{...NO,h1:'y',hok:'y'}},{},all&&['age','want','goal','rate','train','lvl','hc','days','min','place','pain',...FOOD]);T('… plan',F.result(O,{}).plan,'beginner');
S('health check done earlier',{},{hc:true},['age','want','goal','rate','train','lvl','days','min','place','pain',...FOOD]);
S('long break = beginner branch',{lvl:{lvl:'back'}},{},['age','want','goal','rate','train','lvl','hc','days','min','place','pain',...FOOD]);
/* 2. age */
for(const a of['15','0','','300','abc','1'])S('age "'+a+'" stops',{age:{age:a}},{},['age','STOP']);
for(const a of['16','17']){O=S('age '+a,{age:{age:a},train:{train:['gym','cardio']}},{},['age','train','cardio']);T('… nothing is made',F.result(O,{}),{limits:true,plan:'',targets:false,gaps:[]})}
for(const a of['18','100'])S('age '+a,{age:{age:a},want:{want:'log'}},{},['age','want','train']);
T('age known from sign-up',F.path({age:'30'},{held:true}),['want']);T('… a bad one is asked again',F.path({age:'15'},{held:true}),['age']);
/* 3. 18 after having been under 18 here */
const UP={edit:true,up:true,own:true},G={age:18};T('18: first what the person wants',F.open({...G},UP),'want');T('18: health questions even if a result is saved',F.open({...G,want:'food'},{...UP,hc:true}),'hc');
T('18: refused = limits stay',F.result({...G,want:'all',train:['gym'],lvl:'new',hno:1,...{sex:'f',height:165,weight:60,act:1.38}},UP),{limits:true,plan:'',targets:false,gaps:[]});
T('18: log only = limits stay',F.result({...G,want:'log',train:['gym']},UP).limits);
T('18: own days are kept, no plan questions',F.path({...G,...NO,want:'all',goal:'keep',train:['gym'],lvl:'new'},UP),['want','hc','goal','train','lvl',...FOOD,'sum']);
O=S('new setup at 18 after a reset at 17',{age:{age:'18'}},{up:true},['age','want','hc','goal','rate','train','lvl','days','min','place','pain',...FOOD]);T('… everything on',F.result(O,{up:true}),{limits:false,plan:'beginner',targets:true,gaps:[]});
/* 4. missing answers = no calories, and the summary names them */
const base={...all};for(const [k,v,g] of[['sex','','sex'],['height','','height'],['weight','','weight'],['act',0,'move'],['height','90','height'],['weight','7','weight']]){const r=F.result({...base,[k]:v},{});T('without '+k+' '+v,[r.targets,r.gaps,r.plan],[false,[g],'beginner'])}
T('movement skipped: no sport question',F.next('move',{...base,act:0,skip:['move']},{}),'diet');T('questions outside the path return to the summary',[F.next('name',base,{}),F.back('bfast',base,{})],['sum','sum']);T('opened from the summary: back to it',[F.next('height',base,{one:true}),F.back('height',base,{one:true})],['sum','sum']);T('continue at the place it was left',[F.at('meals',base,{}),F.at('days',{...F.draft(base)},{}),F.at('x',base,{})],['meals','hc','sum']);
T('"I don\'t know" goes on',F.next('weight',{...base,weight:'',skip:['weight']},{}),'move');T('… without it: stays',F.next('weight',{...base,weight:''},{}),'weight');
T('health and age cannot be skipped this way',[F.ok('hc',{skip:['hc']}),F.ok('age',{skip:['age']})],[false,false]);T('comma and dot',[F.num('60,5'),F.num(' 60.5 '),Number.isNaN(F.num(''))],[60.5,60.5,true]);
/* 5. Edit goals: opens on the summary, one question at a time, asks only what a change made necessary */
const E={edit:true,hc:true},P={...base,...{h0:'',h1:'',h2:'',h3:''}};T('edit: nothing open',F.open(P,E),'sum');T('edit: change one, back to the summary',F.next('meals',{...P,meals:5},E),'sum');T('edit: Back = summary',F.back('meals',P,E),'sum');T('edit: Back on the summary = leave',F.back('sum',P,E),null);T('edit: no age question',F.path(P,E).includes('age'),false);
T('edit: cardio added',F.next('train',{...P,train:['gym','cardio']},E),'cardio');T('edit: now experienced',F.next('lvl',{...P,lvl:'exp',prog:''},E),'prog');T('edit: food → all',F.next('want',{...P,want:'all',train:[],lvl:''},E),'train');
const V94=(q,x)=>F.fromProfile({sex:'m',age:30,height:180,weight:80,act:1.465,goals:['lose'],train:['gym'],cardio:[],diet:['all'],meals:4,...q},{program:'ul',...x});
for(const [q,x] of[[{},{}],[{lvl:'new',bg:{days:3,min:30,eq:'gym'}},{program:'beginner'}],[{train:['none']},{program:'none'}],[{goals:['lose','gain','fit']},{}],[{goals:[]},{}],[{train:['gym','cardio'],cardio:['Running'],lvl:'exp'},{}]]){const O=V94(q,x);T('v94 profile: one answer changed = straight back to the summary '+JSON.stringify(q),F.next('meals',{...O,meals:5},{edit:true}),'sum');T('… and its goals stay',F.goals(O,q.goals||['lose']),q.goals||['lose'])}
{const O=V94({lvl:'new'},{program:'beginner'});T('no health result on this phone, days changed: questions first',F.next('days',{...O,bgd:4},{edit:true}),'hc');T('waiting for a doctor: not asked again',F.next('days',{...O,bgd:4},{edit:true,hc:'wait'}),'sum');T('… no plan',F.result(O,{hc:'wait'}).plan,'');T('… the doctor said yes',F.result({...O,hok:'y'},{hc:'wait'}).plan,'beginner')}
T('18 after 17: values filled in without asking are asked now',(O=>[O.want,O.goal,O.sex,O.act,O.height])(V94({goals:['keep'],age:18},{program:'custom',up:true})),['','','',0,180]);
T('17, no training: nothing open in Edit',F.open(V94({age:17,train:['none']},{program:'none'}),{edit:true}),'sum');
/* 6. goals: one, never lose and gain; what was not touched stays */
for(const [g,v] of[['lose',.2],['lose',.55],['build',.15],['build',.4],['lose','']])T('speed out of the limits '+g+v,F.ok('rate',{goal:g,rate:v},{}),false);
for(const [o,w] of[[{goal:'lose',rate:.25},['lose_s']],[{goal:'lose',rate:.4},['lose_s']],[{goal:'lose',rate:.5},['lose']],[{goal:'build',rate:.2},['gain_s']],[{goal:'build',rate:.35},['gain']],[{goal:'keep'},['keep']]])T('goal '+JSON.stringify(o),F.goals({...o,gt:1},[]),w);
T('extras stay',F.goals({goal:'keep',gt:1},['lose','gain','fit','strong']),['keep','fit','strong']);T('not touched',F.goals({goal:'old'},['lose','gain','fit']),['lose','gain','fit']);
for(const g of['lose','lose_s','keep','gain_s','gain'])T('from '+g+' and back',F.goals({...F.fromGoals([g,'fit']),gt:1},[g,'fit']),[g,'fit']);T('two goals or toned = old',[F.fromGoals(['lose','gain']).goal,F.fromGoals(['tone']).goal],['old','old']);
T('intent of older profiles',[F.wantOf({train:['gym']}),F.wantOf({train:['none']}),F.wantOf({train:['none'],want:'train'}),F.wantOf({train:['cardio'],want:'log'})],['all','food','log','log']);
/* 7. draft */
const D=F.draft({...all,pain:['knee'],skip:['pain','sex'],hok:'y',hno:1});T('no health answers in the draft',Object.keys(D).filter(k=>/^h[0-3]$|^hok$|^hre$|^hno$|^pain/.test(k)),[]);T('… not even that pain was skipped',D.skip,['sex']);T('… the rest is there',[D.want,D.height,D.bgd],['all','165,5',3]);T('… continues at the health questions',F.open(D,{}),'hc');T('under 16: no draft',F.draft({age:'15',name:'x'}),null);
const old=F.fromDraft({step:4,O:{age:'30',sex:'m',height:'180',weight:'80',act:1.465,goals:['lose'],train:['gym'],cardio:[],prog:'ul',lvl:'new',pain:['knee'],diet:['all']}});T('draft of v94: typed answers stay, preselected do not',[old.height,old.goal,old.rate,old.want,old.sex,old.act,old.prog,old.pain],['180','lose',.5,'all',null,null,null,null].map(v=>v===null?undefined:v));T('… goes on at the first open question',F.open(old,{}),'hc');T('draft of v94, first step: nothing guessed',F.fromDraft({step:1,O:{age:'',sex:'m',goals:[],train:[]}}),{});
T('new draft read back',F.fromDraft({v:2,O:D}),D);
/* 8. every combination ends, with no repeats, and Back leads to the start */
let combos=0;for(const want of['all','train','food','log'])for(const goal of['lose','build','keep'])for(const train of[['gym'],['cardio'],['gym','cardio']])for(const lvl of['new','back','exp'])for(const bgd of[2,3,4])for(const hc of[NO,{hno:1},{...NO,h0:'y'}])for(const x of[{},{held:true},{up:true},{up:true,own:true},{hc:true},{hc:'wait'}])for(const age of['17','18','60']){combos++;
  const {seen,O}=walk({want:{want},goal:{goal,gt:1},train:{train},lvl:{lvl},days:{bgd},hc,age:{age}},x,x.held?{age}:{});if(seen.includes('STOP')||new Set(seen).size!==seen.length)T('ends: '+JSON.stringify([want,goal,train,lvl,bgd,hc,x,age]),seen,'an end');
  const P=F.path(O,x),r=F.result(O,x);if(P[P.length-1]!=='sum')T('summary last',P);if(P.some(id=>id!=='sum'&&!F.ok(id,O,x)))T('nothing open',P);
  if(age==='17'&&(r.plan||r.targets||!r.limits))T('17 makes nothing',r);if((hc.hno||hc.h0==='y')&&r.plan==='beginner'&&!x.hc)T('no plan without the health check',r);let b='sum',k=0;while((b=F.back(b,O,x))&&k<40)k++;if(k!==P.length-1)T('Back to the start',k,P.length-1)}
const len=(o,x={})=>walk(o,x).seen.length;console.log('questions before the summary: all+new+gym',len({}),'· all, trains already',len({lvl:{lvl:'exp'}}),'· training only',len({want:{want:'train'}}),'· food only',len({want:{want:'food'}}),'· log only',len({want:{want:'log'}}),'· 16–17',len({age:{age:'17'}}));
console.log(`${combos} combinations, ${n} checks, ${bad} wrong`);process.exit(bad?1:0);
