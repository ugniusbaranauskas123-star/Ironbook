/* The questions of the first setup and of "Edit goals": which ones, in which order, what is still missing.
   Only rules, no screen and no storage, so tools/flow_test.js can walk every branch. Age limits come from planner.js.
   O = the answers, x = what is known besides them:
   {edit: opened from Me, held: age already typed at sign-up, hc: health check on this phone, true = may train, 'wait' = a yes that still needs a doctor, up: was under 18 here and is 18+ now, own: has workout days already, con: has already allowed body and health data, one: one question opened from the summary of the first setup} */
window.IB_FLOW=(()=>{
const ageState=window.IB_PLAN.ageState,num=v=>{const s=String(v==null?'':v).trim().replace(',','.');return s===''?NaN:+s},within=(v,a,b)=>{const n=num(v);return n>=a&&n<=b};
/* never written to the phone while the setup is unfinished */
const HEALTH=/^h[0-3]$|^hok$|^hre$|^hno$|^pain$/;
const LIM={lose:[.25,.5],build:[.2,.35]},SIZE={height:[100,250],weight:[20,500]},LOSE=['lose','lose_s'],GAIN=['gain','gain_s'],WG=[...LOSE,'tone','keep',...GAIN];
/* % of body weight a week, in steps of 0.05 */
const rateOk=(g,v)=>!!LIM[g]&&within(v,...LIM[g]);
/* one sport: times a week, active minutes, how hard, already doing it or not */
const spOk=x=>within(x.n,1,14)&&within(x.min,5,300)&&+x.i>0&&x.on!=null;
const has=(O,k,v)=>(O[k]||[]).includes(v),skipped=(O,id)=>has(O,'skip',id);
const eats=O=>O.want==='all'||O.want==='food',plans=O=>O.want==='all'||O.want==='train';
/* health check: yes = answered and may train, no = refused or waiting for a doctor, '' = not answered */
/* con: body and health data may be used only after a yes. After a no the health questions, pain, sex, height and weight are not asked; everything else is */
const denied=(O,x)=>!x.con&&O.con==='n';
const hcState=(O,x)=>{if(O.hno||denied(O,x))return 'no';const L=[0,1,2,3].map(i=>O['h'+i]);if(x.hc&&!O.hre&&!x.up&&!L.some(Boolean))return x.hc==='wait'&&O.hok!=='y'?'no':'yes';if(!L.every(v=>v==='y'||v==='n'))return '';return L.includes('y')&&O.hok!=='y'?'no':'yes'};
/* questions that can be passed without an answer: nothing unsafe comes out of it, only less is made */
const MAY=new Set(['pain','sex','height','weight','move','sport','avoid','focus','cardio']);
/* a change of these can make a new training plan, so the health questions may be needed */
const PLAN=new Set(['want','train','cardio','lvl','hc','days','min','place','focus','con']);
const DONE={
 con:(O,x)=>!!x.con||O.con==='y'||O.con==='n',
 age:O=>['teen','ok'].includes(ageState(O.age)),
 want:O=>['all','train','food','log'].includes(O.want),
 goal:O=>['lose','build','keep','old'].includes(O.goal),
 rate:O=>!LIM[O.goal]||rateOk(O.goal,O.rate),
 train:O=>(O.train||[]).length>0,
 lvl:O=>['new','back','exp'].includes(O.lvl),
 cardio:O=>(O.cardio||[]).length>0,
 hc:(O,x)=>O.hno===1||[0,1,2,3].every(i=>O['h'+i]==='y'||O['h'+i]==='n')||!!x.hc&&!O.hre&&!x.up,
 days:O=>within(O.bgd,2,4),min:O=>['30','45'].includes(String(O.bgm)),place:O=>['gym','db','home'].includes(O.bge),
 focus:O=>['str','car'].includes(O.focus),prog:O=>!!O.prog,pain:O=>O.painOk===1||(O.pain||[]).length>0,
 sex:O=>O.sex==='m'||O.sex==='f',height:O=>within(O.height,...SIZE.height),weight:O=>within(O.weight,...SIZE.weight),
 move:O=>+O.act>0,sport:O=>O.nosp==='y'||(O.sport||[]).length>0&&O.sport.every(spOk),
 diet:O=>(O.diet||[]).length>0,meals:O=>within(O.meals,1,6),avoid:O=>(O.avoid||[]).length>0,sum:()=>true};
/* the screens of this branch, in order. It ends early while the answer that decides the rest is missing */
function path(O,x){x=x||{};const P=[],a=ageState(O.age);if(!x.edit&&!x.held)P.push('age');if(a!=='teen'&&a!=='ok')return P.length?P:['age'];
  if(a==='teen'){P.push('train');if(has(O,'train','cardio'))P.push('cardio');return P.concat('sum')}
  P.push('want');if(!DONE.want(O))return P;
  const gym=has(O,'train','gym'),car=has(O,'train','cardio'),no=denied(O,x);
  /* the permission comes just before the first question it is about; true = not answered yet. Edit goals: only when the health questions have to be answered now */
  const con=()=>{if(!x.con&&!P.includes('con')&&(!x.edit||x.up||O.con||!DONE.hc(O,x)))P.push('con');return P.includes('con')&&!DONE.con(O,x)};
  if(O.want==='log'){P.push('train');if(car)P.push('cardio');return P.concat('sum')}
  /* 18 after having been under 18 here: nothing is made before the health questions */
  if(x.up){if(con())return P;if(!no)P.push('hc');if(hcState(O,x)!=='yes'){if(!no&&!DONE.hc(O,x))return P;if(plans(O)){P.push('train');if(car)P.push('cardio')}return P.concat('sum')}}
  if(eats(O)){P.push('goal');if(O.goal==='lose'||O.goal==='build')P.push('rate')}
  if(plans(O)){P.push('train');if(!DONE.train(O))return P;if(car)P.push('cardio');P.push('lvl');if(!DONE.lvl(O))return P;
    if(!(x.up&&x.own)){
      if(O.lvl==='exp'){if(gym)P.push('prog')}
      else{if(con())return P;const pl=()=>{P.push('days','min');if(gym)P.push('place');if(gym&&car&&+O.bgd===4&&O.goal!=='build')P.push('focus')};if(no)pl();else{if(!x.up&&!(x.hc===true&&!O.hre&&![0,1,2,3].some(i=>O['h'+i])))P.push('hc');if(hcState(O,x)==='yes'){pl();if(gym)P.push('pain')}else if(!DONE.hc(O,x))return P}}}}
  if(eats(O)){if(!x.edit&&con())return P;if(!no||x.edit)P.push('sex','height','weight');P.push('move');if(!skipped(O,'move')||DONE.move(O))P.push('sport');P.push('diet','meals','avoid')}
  return P.concat('sum')}
/* questions outside the path (name, breakfast ...) are only opened from the summary and never needed */
const ok=(id,O,x)=>!DONE[id]||DONE[id](O,x||{})||MAY.has(id)&&skipped(O,id);
/* a height or weight that was typed but cannot be right: it is never passed as "I don't know" and never saved */
const bad=(id,O)=>!!SIZE[id]&&String(O[id]==null?'':O[id]).trim()!==''&&!DONE[id](O);
/* the first question of the branch without an answer; "sum" when nothing is left */
const open=(O,x)=>path(O,x).find(id=>!ok(id,O,x))||'sum';
/* after a question: the next one. In edit mode only what the change made necessary, then back to the summary. Not answered = the same question */
function next(id,O,x){x=x||{};if(!ok(id,O,x)||bad(id,O))return id;const P=path(O,x),i=P.indexOf(id);if(!x.edit&&!x.one&&i>=0)return P[i+1]||open(O,x);const o=open(O,x);return (o==='hc'||o==='con')&&!x.up&&!PLAN.has(id)?'sum':o}
function back(id,O,x){x=x||{};const P=path(O,x),i=P.indexOf(id);if(id==='sum'&&x.edit)return null;if(id!=='sum'&&(x.edit||x.one||i<0))return 'sum';return i>0?P[i-1]:null}
/* THE ONLY SOURCE of "which question is this and of how many" (number, line, texts). The summary is not a question.
   i = its number, always known. n = how many there are, 0 while an answer that is still open can change that: this question's own answer counts as open.
   max = the longest way from here, only for the length of the line, so the line never goes back.
   ASK = the answers that open or close other questions. Skipping "move" is not one: it takes one question away at that moment */
const ASK={age:[{age:17},{age:30}],want:['all','train','food','log'].map(want=>({want})),goal:['lose','build','keep'].map(goal=>({goal})),train:[['gym'],['cardio'],['gym','cardio']].map(train=>({train})),
  lvl:[{lvl:'new'},{lvl:'exp'}],hc:[{h0:'n',h1:'n',h2:'n',h3:'n',hno:0},{h0:'',h1:'',h2:'',h3:'',hno:1}],days:[{bgd:3},{bgd:4}],con:[{con:'y'},{con:'n'}]};
/* past = already behind the person. A health check that waits for a doctor can still be answered until then */
function span(O,x,now,past){const wait=x.hc==='wait'&&!past.includes('hc')&&!O.hno&&O.hok!=='y'&&![0,1,2,3].some(i=>O['h'+i]),P=path(O,x),q=P.find(k=>ASK[k]&&(k===now||!DONE[k](O,x)||k==='hc'&&wait));if(!q)return [P.length-1,P.length-1];
  const R=ASK[q].map(a=>span({...O,...a},x,q===now?'':now,past));return [Math.min(...R.map(r=>r[0])),Math.max(...R.map(r=>r[1]))]}
function place(id,O,x){x=x||{};if(x.edit||x.one)return {i:0,n:0,max:0};const P=path(O,x),i=P.indexOf(id),[a,b]=span(O,x,id,P.slice(0,Math.max(0,i)));return {i:id==='sum'?0:i+1,n:a===b?b:0,max:b}}
/* what is missing for calories and protein (same rule as targets() in planner.js) */
const gaps=O=>[ageState(O.age)==='ok'?'':'age',DONE.sex(O)?'':'sex',DONE.height(O)?'':'height',DONE.weight(O)?'':'weight',+O.act>0?'':'move'].filter(Boolean);
/* what is made at the end */
function result(O,x){x=x||{};const adult=ageState(O.age)==='ok',h=hcState(O,x),free=adult&&(!x.up||O.want!=='log'&&h==='yes'),p=free&&plans(O)&&!(x.up&&x.own);
  return {limits:!free,plan:!p||!(O.train||[]).some(t=>t==='gym'||t==='cardio')?'':O.lvl==='exp'?(has(O,'train','gym')?'program':''):h==='yes'?'beginner':'',targets:free&&eats(O)&&!denied(O,x)&&!gaps(O).length,gaps:free&&eats(O)&&!denied(O,x)?gaps(O):[],...(denied(O,x)?{no:true}:{})}}
/* one main goal -> the keys the generator and older versions know. Goals of earlier versions that were not touched stay exactly the same */
function goals(O,old){old=old||[];if(!O.gt||O.goal==='old')return old.slice();const k=O.goal==='lose'?(+O.rate>=.5?'lose':'lose_s'):O.goal==='build'?(+O.rate>=.3?'gain':'gain_s'):'keep';
  return [k].concat(old.filter(g=>!WG.includes(g)))}
function fromGoals(G,rate){const w=(G||[]).filter(g=>WG.includes(g));if(w.length!==1||w[0]==='tone')return {goal:w.length?'old':''};const g=w[0];
  const go=LOSE.includes(g)?'lose':GAIN.includes(g)?'build':'keep';return go==='keep'?{goal:go}:{goal:go,rate:rateOk(go,rate)?+rate:{lose:.5,lose_s:.4,gain_s:.2,gain:.35}[g]}}
const wantOf=p=>{const t=(p.train||[]).some(x=>x==='gym'||x==='cardio');return p.want==='log'?'log':p.want==='train'?(t?'train':'log'):t?'all':'food'};
/* Edit goals: the saved answers. What was never asked counts as passed, so a small change does not start the whole setup again */
function fromProfile(p,x){x=x||{};const b=p.bg||{},nb=p.lvl==='new'||x.program==='beginner',O=Object.assign({want:wantOf(p),train:(p.train||[]).filter(t=>t!=='none'),cardio:(p.cardio||[]).slice(),age:p.age,sex:p.sex||'',height:p.height||'',weight:p.weight||'',act:p.act||0,
    lvl:p.lvl==='new'?(p.back?'back':'new'):p.lvl||(x.program==='beginner'?'new':'exp'),prog:x.program&&x.program!=='beginner'?x.program:'',bgd:+b.days||(nb?3:''),bgm:String(b.min||(nb?30:'')),bge:b.eq||(nb?'gym':''),
    diet:(p.diet||['all']).slice(),meals:+p.meals||4,avoid:(p.avoid||[]).slice(),bfast:(p.bfast||[]).slice(),fav:(p.fav||[]).slice(),powder:p.powder||'',pain:(x.pain||[]).slice(),skip:[]},fromGoals(p.goals,p.rate));
  if(window.IB_PLAN.amOn(p)){O.sport=(p.sport||[]).map(q=>({...q,n:String(q.n),min:String(q.min)}));O.nosp=O.sport.length?'':'y'}else{O.sport=[];O.nosp=''}
  if(!O.goal)O.goal='old';/* under 18 these were filled in without asking */if(x.up){O.want=O.goal=O.sex='';if(p.am!==2)O.act=0}if((p.goals||[]).includes('strong'))O.focus='str';if((p.train||[]).includes('none')&&(O.want==='log'||ageState(p.age)!=='ok'))O.train=['none'];for(const id of MAY)if(!DONE[id](O,x)&&!(x.up&&['sex','height','weight','move','sport'].includes(id)))O.skip.push(id);return O}
/* an unfinished setup: health answers stay out, and nothing at all is kept for someone under 16 */
const draft=O=>ageState(O.age)==='low'?null:Object.fromEntries(Object.entries(O).filter(([k])=>!HEALTH.test(k)&&k!=='painOk').map(([k,v])=>[k,k==='skip'?v.filter(i=>i!=='pain'):v]));
/* where an unfinished setup goes on: the place it was left, but never past a question without an answer */
function at(id,O,x){const P=path(O,x),o=open(O,x),i=P.indexOf(id),j=P.indexOf(o);return i>=0&&i<=j?id:o}
/* a draft of v94 and earlier (steps 0-5). Preselected answers of the old screens (Male, activity, program) are not answers */
function fromDraft(d){if(!d||!d.O)return {};if(d.v===2)return draft(d.O)||{};const o=d.O,s=+d.step||0,R={};if(ageState(o.age)==='low')return R;
  for(const k of ['name','age','height','weight'])if(String(o[k]==null?'':o[k]).trim())R[k]=o[k];
  if(s>=3&&(o.goals||[]).length){const g=fromGoals(o.goals);if(g.goal&&g.goal!=='old')Object.assign(R,g,{gt:1})}
  if(s>=3&&o.nosp!==undefined&&window.IB_PLAN.MOVE.includes(+o.act)){R.act=+o.act;R.nosp=o.nosp;R.sport=(o.sport||[]).map(q=>({...q}))}
  if(s>=4){if((o.train||[]).length){R.train=o.train.filter(t=>t!=='none');if(R.train.length)R.want='all';else{R.want='food';delete R.train}}if((o.cardio||[]).length)R.cardio=o.cardio.slice();if(o.lvl==='new'||o.lvl==='exp')R.lvl=o.lvl}
  if(s>=5)for(const k of ['diet','avoid','bfast','fav'])if((o[k]||[]).length)R[k]=o[k].slice();
  return R}
return {path,ok,bad,SIZE,open,next,back,place,gaps,result,goals,fromGoals,wantOf,draft,fromDraft,fromProfile,hcState,num,LIM,MAY,at,plans,eats}})();
