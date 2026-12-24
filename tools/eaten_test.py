"""Planned and eaten meals on Diet and Today: cards, "I ate this", part, change, skip, several, the training-day question, two phones, coach, backup.
Runs the real page and the real supabase.js against the made-up server of workout_test.py (no real account, no real network).
Usage: python3 tools/eaten_test.py <folder of the version before (v95)> [folder for screenshots]
Needs: pip install playwright && python3 -m playwright install chromium, openssl"""
import sys,os
here=os.path.dirname(os.path.abspath(__file__));src=open(here+'/workout_test.py').read();src=src[:src.index('\nsrv=[]\ntry:')]
X="MEALS,SYNC,day,eaten,planned,planSum,macros,cards,clientSummary,coachDetail,withS,measureTDEE,onTarget,shiftD,snap,get tab(){return tab},"
assert src.count('window.__d={get S')==1;exec(compile(src.replace('window.__d={get S','window.__d={'+X+'get S'),'workout_test','exec'))
SHOT=sys.argv[2] if len(sys.argv)>2 else None;STR='/home/claude/strings/D.json'
PL="S.custom=[['x1','Oats test',400],['x2','Rice test',100],['x3','Fish test',200],['x4','Nuts test',600]].map(([id,name,kcal])=>({id,name,kcal,p:10,c:10,f:2}));S.plans=[{id:'pr',name:'Rest day plan',type:'rest',meals:[{name:'Breakfast',items:[{food:'x1',g:100}]},{name:'Lunch',items:[{food:'x2',g:200},{food:'x3',g:100}]},{name:'Snack',items:[{food:'x4',g:20}]},{name:'Dinner',items:[{food:'x3',g:200}]}]},{id:'pt',name:'Training day plan',type:'train',meals:[{name:'Breakfast',items:[{food:'x1',g:80}]},{name:'Pre-workout',items:[{food:'x2',g:300}]},{name:'Dinner',items:[{food:'x3',g:250}]}]}];d.save();d.render();"
def at(p,iso,reload=True):# the phone's clock
  p.p.evaluate("s=>{const r=Date.now()-window.__shift;window.__shift=new Date(s).getTime()-r;localStorage.setItem('t.shift',window.__shift)}",iso)
  if reload:p.reload()
W=lambda p,ms=350:p.p.wait_for_timeout(ms)
LOG="return ((S.log[a||d.today()]||{}).items||[]).map(x=>[x.food,x.g,x.pl||0])"
log=lambda p,k=None:sorted(p.js(LOG,k))
kc=lambda p:p.js("return Math.round(d.macros(d.eaten(d.today())).kcal)")
st=lambda p:{m['name']:m['status'] for m in p.js("return d.cards(d.day()).map(m=>({name:m.name,status:m.status}))")}
idof=lambda p,n:p.js("return d.cards(d.day()).find(m=>m.name===a).id",n)
def food(p,n=None):p.js("d.go('diet','log')");W(p,300)
B=lambda a,n:f'#app>:not(.sk) [data-key="meal-{n}"] [data-a={a}]'
tap=lambda p,a,n:(p.p.click(B(a,n)),W(p,250))
def undo(p):p.p.click('.toast [data-a=undo]');W(p,250)
def sheet(p,a):p.p.click(f'#modal [data-a={a}]');W(p,350)
say=lambda p:p.p.evaluate("()=>[...document.querySelectorAll('.toast')].map(t=>t.innerText).join('|')")
PRI="()=>[...document.querySelectorAll('#app>:not(.sk) .pri')].filter(x=>x.offsetWidth).map(x=>x.dataset.a)"
def lang(p,l):p.p.evaluate("l=>new Promise(r=>__d.setLang(l,r))",l);W(p,200)
CUT="()=>[...document.querySelectorAll('#app>:not(.sk) *,#modal:not([hidden]) *')].filter(e=>{if(!e.getClientRects().length||e.closest('.srx,.arc,.rr,svg,nav'))return false;const r=e.getBoundingClientRect();return r.right>innerWidth+1||r.left<-1||(e.children.length===0&&e.textContent.trim()&&e.scrollWidth>e.clientWidth+1&&getComputedStyle(e).display!=='inline')}).map(e=>e.tagName+'.'+e.className+' '+e.textContent.slice(0,40))"
SMALL="()=>[...document.querySelectorAll('.mc button,.tbar button,.mln,#modal:not([hidden]) .msh button,#modal:not([hidden]) .mft button')].filter(e=>e.offsetWidth&&(e.offsetWidth<44||e.offsetHeight<44)).map(e=>e.dataset.a+' '+e.offsetWidth+'x'+e.offsetHeight)"
def start(b,u,**k):p=fresh(b,u,**k);at(p,'2026-12-23T12:00');p.js(PL);food(p);return p
def main(b,new,oldu):
  p=start(b,new);J=p.js;P=p.p
  # ---- the day opens with the rest-day meals, nothing is eaten
  T('today has the meals of the plan',st(p)=={'Breakfast':'planned','Lunch':'planned','Snack':'planned','Dinner':'planned'},st(p));T('… not counted',log(p)==[] and kc(p)==0);t=P.inner_text('#app');T('… status in words, still planned, together','Planned' in t and 'Still planned' in t and '1,320 kcal' in t and 'Eaten + planned' not in t and P.locator('.gring').count()==1 and 'Goal' in P.inner_text('.gring'),t[:600])
  T('nothing eaten: "Add food" is blue, "I ate this" is there and calm',P.evaluate(PRI)==['addfood'] and P.locator(B('mate','Breakfast')).count()==1 and P.locator(B('mate','Breakfast')+'.pri').count()==0,P.evaluate(PRI));T('touch targets',not P.evaluate(SMALL),P.evaluate(SMALL))
  P.evaluate("s=>{const e=document.querySelector(s);e.click();e.click()}",B('mate','Breakfast'));W(p,300);T('double tap = once',log(p)==[['x1',100,0]] and kc(p)==400,log(p));T('… message with Undo','Added to Breakfast' in say(p) and P.locator('.toast [data-a=undo]').count()==1,say(p));T('the next meal is blue',P.locator(B('mate','Lunch')+'.pri').count()==1 and len(P.evaluate(PRI))==1)
  J("A.mate({v:a})",idof(p,'Breakfast'));W(p,100);T('again: "Already marked"','Already marked' in say(p) and len(log(p))==1,say(p));p.reload();food(p);T('after a restart',log(p)==[['x1',100,0]] and st(p)['Breakfast']=='eaten')
  tap(p,'mundo','Breakfast');T('taken back on the card',log(p)==[] and st(p)['Breakfast']=='planned');undo(p);T('… and Undo of that',log(p)==[['x1',100,0]] and st(p)['Breakfast']=='eaten')
  tap(p,'mmore','Breakfast');T('once more = a second portion',log(p)==[['x1',100,0]]*2);undo(p);T('… Undo',log(p)==[['x1',100,0]])
  # ---- part and the rest
  tap(p,'mpart','Lunch');W(p,400);T('part: half is filled in',P.evaluate("()=>[...document.querySelectorAll('.ptg')].map(x=>x.value)")==['100','50'] and '200 kcal' in P.inner_text('#ptk'),P.inner_text('#ptk'));T('sheet: targets',not P.evaluate(SMALL),P.evaluate(SMALL));P.click('.mq [data-v="0.75"]');T('three quarters',P.evaluate("()=>[...document.querySelectorAll('.ptg')].map(x=>x.value)")==['150','75'])
  P.click('.ptg[data-i="0"]');W(p,120);P.keyboard.type('50');P.click('.ptg[data-i="1"]');W(p,120);P.keyboard.type('0');T('typed grams','50 kcal' in P.inner_text('#ptk') and P.evaluate("()=>[...document.querySelectorAll('.mq button')].every(x=>x.getAttribute('aria-pressed')==='false')"),P.inner_text('#ptk'));sheet(p,'ptok')
  T('partly eaten',st(p)['Lunch']=='partly' and ['x2',50,0] in log(p),(st(p),log(p)));t=P.inner_text('[data-key="meal-Lunch"]');T('… the rest is still planned','Partly eaten' in t and 'Left to eat' in t and '350 kcal' in t and '150 g' in t,t)
  tap(p,'mate','Lunch');T('part + rest = the meal',st(p)['Lunch']=='eaten' and kc(p)==800,(kc(p),log(p)))
  # a corrected entry
  J("const i=S.log[d.today()].items.findIndex(x=>x.food==='x3');const e=document.querySelector(`[data-c=lg][data-i=\"${i}\"]`);e.value='130';e.dispatchEvent(new Event('change',{bubbles:true}))");W(p,100);tap(p,'mundo','Lunch');T('taken back after a correction: the corrected food stays',log(p)==[['x1',100,0],['x3',130,0]] and 'stays in the log' in say(p),(log(p),say(p)));tap(p,'mate','Lunch');T('… and is not added twice',log(p)==[['x1',100,0],['x2',200,0],['x3',130,0]],log(p))
  # skip, change
  tap(p,'mskip','Snack');t=P.inner_text('[data-key="meal-Snack"]');T('skipped, in words, not planned','Skipped' in t and J("return Math.round(d.planSum(d.today()).kcal)")==400,t);undo(p);T('… Undo',st(p)['Snack']=='planned')
  tap(p,'mchg','Snack');W(p,400);P.click('.chg');W(p,120);P.keyboard.type('30');P.click('#modal [data-a=chadd]');W(p,300);P.fill('#mq','Rice test');W(p,150);P.click('#mloc [data-a=mpick]');W(p,100);P.click('#mokb');W(p,300);T('change: a food added from the picker, back in the sheet',P.locator('.chg').count()==2,P.inner_text('#modal'));sheet(p,'chok');T('… only this day',J("return JSON.stringify([d.cards(d.today()).find(m=>m.name==='Snack').foods.map(f=>f.food+f.g),S.plans[0].meals[2].items])")=='[["x430","x2200"],[{"food":"x4","g":20}]]' or 'x430' in J("return d.cards(d.today()).find(m=>m.name==='Snack').foods.map(f=>f.food+f.g).join()"));undo(p);T('… Undo',J("return d.cards(d.today()).find(m=>m.name==='Snack').foods.map(f=>f.g).join()")=='20')
  tap(p,'mchg','Snack');W(p,300);P.click('#modal [data-a=chadd]');W(p,300);J("A.mclose()");W(p,300);T('closing the food list goes back to the change',P.locator('.chg').count()==1);J("A.mclose()");W(p,250)
  # several / whole day
  P.click('[data-a=mchoose]');W(p,600);T('choose several: nothing ticked, no button',P.locator('.mck[aria-checked=true]').count()==0 and P.is_disabled('#selb') and P.locator('.mck').count()==3);P.click('[data-a=selall]');T('whole day: only what was not eaten, count and kcal',P.inner_text('#selk')=='2 meals · 520 kcal',P.inner_text('#selk'));P.click('[data-a=seltap] >> nth=0');T('one can be unticked',P.inner_text('#selk')=='1 meals · 400 kcal',P.inner_text('#selk'));P.click('[data-a=selall]');n=len(log(p));sheet(p,'selok');T('… added',len(log(p))==n+2 and set(st(p).values())=={'eaten'},st(p));undo(p);T('… Undo takes back exactly these',len(log(p))==n and st(p)['Dinner']=='planned')
  T('no errors',not p.errs,p.errs)
  # ---- Today
  J("S.active=null;d.go('today')");W(p,400);t=P.inner_text('#app');T('Today: eaten and planned apart','Planned' in t and 'I ate this' in t and P.locator('.mln').count()==1);k=kc(p);P.click('.mln');W(p,300);T('… "I ate this" there',kc(p)==k+120,kc(p))
  # ---- a day ahead
  J("A.daygo({v:'1'})");W(p);food(p);T('a day ahead: empty until filled in',st(p)=={} and P.locator('[data-a=mate]').count()==0);P.click('[data-a=pickplan][data-v=rest]');W(p);T('… planned cards',len(st(p))==4 and P.locator('[data-a=mate],[data-a=mpart],[data-a=mchoose]').count()==0 and P.locator('[data-a=mskip]').count()==4 and log(p,'2026-12-24')==[],st(p));J("A.mate({v:a})",idof(p,'Lunch'));W(p,100);T('… eating ahead refused',log(p,'2026-12-24')==[] and 'not come yet' in say(p),say(p));P.click('[data-a=pickplan][data-v=train]');W(p,600);t=P.inner_text('#modal');T('another plan: the list first','Pre-workout' in t and 'Lunch' in t and J("return d.cards(d.day()).some(m=>m.name==='Lunch')"),t);sheet(p,'lydo');T('… then the change',list(st(p))==['Breakfast','Pre-workout','Dinner'],st(p));undo(p);T('… Undo',list(st(p))==['Breakfast','Lunch','Snack','Dinner'],st(p))
  at(p,'2026-12-24T00:05');food(p);T('the day has come: still planned, can be eaten',len(st(p))==4 and P.locator(B('mate','Breakfast')).count()==1 and log(p)==[])
  # ---- the training-day question
  p=start(b,new);J=p.js;P=p.p;T('asked on a day with a workout in the program',P.locator('.tbar').count()==1);tap(p,'mate','Breakfast');P.click('.tbar [data-a=tbyes]');W(p);T('Yes: only what was not eaten changes',st(p)=={'Breakfast':'eaten','Pre-workout':'planned','Dinner':'planned'} and log(p)==[['x1',100,0]] and P.locator('.tbar').count()==0 and J("return S.log[d.today()].type")=='train',st(p));undo(p);T('… Undo, asked again',len(st(p))==4 and P.locator('.tbar').count()==1 and log(p)==[['x1',100,0]]);P.click('.tbar [data-a=tbno]');W(p);T('Rest day: nothing changes',len(st(p))==4 and P.locator('.tbar').count()==0);p.reload();J("A.start({v:S.templates[0].id});S.active.ex[0].sets[0].r='8';S.active.ex[0].sets[0].done=true;A.fmexit();A.finish()");W(p);food(p);T('… not asked again, also after a workout',P.locator('.tbar').count()==0 and len(st(p))==4)
  P.click('[data-a=dtype][data-v=train]');W(p,600);T('changing the type of day asks about the meals',not P.is_hidden('#modal') and 'Pre-workout' in P.inner_text('#modal') and len(st(p))==4);J("A.mclose()");W(p,250);T('… "Keep as it is"',len(st(p))==4)
  # ---- clear, delete one, old undo
  P.click('[data-a=clearday]');W(p);T('day cleared',st(p)=={} and log(p)==[]);undo(p);T('… Undo',log(p)==[['x1',100,0]] and st(p)['Breakfast']=='eaten' and len(st(p))==4,(log(p),st(p)));P.click(B('dellog','Breakfast'));W(p,500);T('entry removed: the meal is planned again',log(p)==[] and st(p)['Breakfast']=='planned');undo(p);T('… Undo',log(p)==[['x1',100,0]] and st(p)['Breakfast']=='eaten')
  J("S.plans[0].meals[0].items[0].g=999;d.save()");T('editing the plan does not change the day',J("return d.cards(d.today())[0].foods[0].g")==100);J("S.custom=S.custom.filter(f=>f.id!=='x4');S.log[d.today()].items.push({food:'gone',g:50,meal:'Lunch'});d.save();d.render()");T('deleted food: an error, not 0 kcal','no longer exists' in P.inner_text('[data-key="meal-Lunch"]'));T('no errors',not p.errs,p.errs)
  # ---- loose planned food of v95
  p=start(b,new);J=p.js;P=p.p;J("S.eat={};S.log={[d.today()]:{type:null,items:[{food:'x1',g:100,meal:'Breakfast',pl:1},{food:'x2',g:200,meal:'Lunch',pl:1}]}};d.save();d.render()");T('food planned one by one: no cards on top',st(p)=={});P.click('[data-a=pickplan][data-v=rest]');W(p,600);t=P.inner_text('#modal');T('the plan on such a day: a question','already has planned food' in t,t);sheet(p,'lyeat');T('… marked, not doubled',log(p)==[['x1',100,0],['x2',200,0]] and st(p)=={});undo(p);T('… Undo',log(p)==[['x1',100,1],['x2',200,1]])
  # ---- under 18
  p=start(b,new);J=p.js;P=p.p;J("S.profile.age=17;S.profile.u18=1;d.save();d.render()");W(p,150);t=P.inner_text('#app');T('under 18: cards and "I ate this", no target, no sum','I ate this' in t and 'Still planned' in t and 'Eaten + planned' not in t and ' of 2' not in t,t[:500]);tap(p,'mate','Breakfast');T('… counts',kc(p)==400);J("d.go('today')");W(p);t=P.inner_text('#app');T('… Today without a target','Target' not in t and 'You can still eat' not in t,t[:400])
  # ---- old numbers: the same sums as v95 reads
  T('old readers count the same',J("return d.eaten(d.today()).reduce((a,x)=>a+S.custom.find(f=>f.id===x.food).kcal*x.g/100,0)")==kc(p))
  # ---- coach
  p=start(b,new);J=p.js;tap(p,'mate','Breakfast');c=J("const c={id:'c',name:'C',data:JSON.parse(JSON.stringify(S))},s=d.clientSummary(c),e=document.createElement('div');e.innerHTML=d.coachDetail(c);return {tot:s.tot.kcal,pl:s.pl,row:e.querySelector('tbody tr').textContent,txt:e.textContent,b:e.querySelectorAll('[data-a=mate],[data-a=mpart],[data-a=lydo]').length}");T('coach: eaten and planned apart, no marking',c['tot']==400 and c['pl']==920 and '400' in c['row'] and '1320' not in c['row'] and 'Still planned' in c['txt'] and c['b']==0,c)
  before=J("const T=d.today();return JSON.stringify([d.measureTDEE(),d.onTarget(T)])");J("for(let i=1;i<9;i++)d.MEALS.lay(S,d.shiftD(d.today(),-i),S.plans[0],{food:id=>S.custom.find(f=>f.id===id),today:d.today()})");T('planned meals never reach maintenance or the calendar',J("const T=d.today();return JSON.stringify([d.measureTDEE(),d.onTarget(T)])")==before)
  # ---- two phones
  def two(ua,ub,seed=PL):
    alone();row(UA_);A=Phone(b,ua,UA_,data(UA_));at(A,'2026-12-23T12:00');A.js(seed);A.synced();C=Phone(b,ub,UA_);at(C,'2026-12-23T12:00');C.synced();return A,C
  def off(*q):
    for x in q:x.ph['down']=True
  def on(*q):
    for x in q:x.ph['down']=False
    for x in(*q,*q):x.synced()
  same=lambda A,C:A.js("return d.SYNC.canon(d.SYNC.base(S))")==C.js("return d.SYNC.canon(d.SYNC.base(S))")
  A,C=two(new,new);food(A);food(C);off(A,C);tap(A,'mate','Breakfast');tap(C,'mate','Breakfast');on(A,C);T('the same meal on two phones: once',log(A)==[['x1',100,0]]==log(C) and same(A,C) and A.ids()['conf']==0,(log(A),log(C)))
  off(A,C)
  for q in(A,C):q.js("A.mpart({v:a})",idof(q,'Lunch'));W(q,400);sheet(q,'ptok')
  on(A,C);food(A);t=A.p.inner_text('[data-key="meal-Lunch"]');T('half on each: a question, counted once',kc(A)==600 and 'Two phones' in t and 'I ate both' in t and same(A,C),(kc(A),t));T('… other meals can be marked meanwhile',A.p.locator(B('mate','Snack')+'.pri').count()==1);A.p.click('[data-a=msolve][data-i=both]');W(A);on(A,C);T('… "I ate both"',kc(A)==800==kc(C) and st(C)['Lunch']=='eaten' and 'Two phones' not in A.p.inner_text('#app'),(kc(A),kc(C)))
  A,C=two(new,new);food(A);A.js("A.mpart({v:a})",idof(A,'Lunch'));W(A,400);sheet(A,'ptok');A.synced();C.synced();off(A,C);A.js("A.mate({v:a})",idof(A,'Lunch'));C.js("A.mate({v:a})",idof(C,'Lunch'));on(A,C);T('both ate the rest offline: never twice',kc(A)==400==kc(C) and same(A,C),(kc(A),kc(C)));food(C);C.p.click('[data-a=msolve][data-i="0"]');W(C);on(C,A);T('… answered',kc(A)==400 and A.js("return d.cards(d.today()).every(m=>!m.conflict)"))
  # a lost answer
  LOSE[0]=1;A.js("A.mate({v:a})",idof(A,'Snack'));C.js("S.steps['2026-12-23']=77;d.save()");A.synced();C.synced();A.synced();T('lost answer: once',log(A).count(['x4',20,0])==1 and same(A,C),log(A))
  # review (a): food eaten and the same food planned, both phones mark, one adds more; (b) both move the same item; (c) manual food and a lost answer
  LO="S.custom=[{id:'x1',name:'Oats test',kcal:400,p:1,c:1,f:1},{id:'x2',name:'Rice test',kcal:100,p:1,c:1,f:1}];S.log={'2026-12-23':{type:null,items:[{food:'x1',g:100,meal:'Lunch'},{food:'x1',g:100,meal:'Lunch',pl:1}]},'2026-12-24':{type:null,items:[{food:'x2',g:50,meal:'Lunch',pl:1}]}};d.save();"
  A,C=two(new,new,LO);off(A,C);A.js("A.ateit({d:'2026-12-23',i:1})");C.js("A.ateit({d:'2026-12-23',i:1});S.log['2026-12-23'].items.push({food:'x2',g:10,meal:'Snack',x:'fz',o:10});d.save()");on(A,C);T('(a) eaten + the same planned, marked on both: two, not three',log(A)==[['x1',100,0],['x1',100,0],['x2',10,0]]==log(C),log(A))
  off(A,C)
  for q in(A,C):q.js("A.mvfood({d:'2026-12-24',i:0})");W(q,600);q.p.click('#calbox [data-v="2026-12-26"]');W(q)
  C.js("S.log['2026-12-26'].items.push({food:'x1',g:5,meal:'Snack',x:'fy',o:5});d.save()");on(A,C);T('(b) moved to the same day on both: once',log(A,'2026-12-26').count(['x2',50,1])==1 and log(A,'2026-12-24')==[] and same(A,C),log(A,'2026-12-26'))
  off(A,C);A.js("A.mvfood({d:'2026-12-26',i:S.log['2026-12-26'].items.findIndex(x=>x.food==='x2')})");W(A,600);A.p.click('#calbox [data-v="2026-12-28"]');W(A);C.js("A.mvfood({d:'2026-12-26',i:S.log['2026-12-26'].items.findIndex(x=>x.food==='x2')})");W(C,600);C.p.click('#calbox [data-v="2026-12-29"]');W(C);on(A,C);T('… to different days: once',sum(log(A,k).count(['x2',50,1]) for k in('2026-12-28','2026-12-29'))==1 and same(A,C))
  LOSE[0]=1;A.js("A.addfood({d:'2026-12-23'})");W(A,500);A.p.fill('#mq','Rice test');W(A,120);A.p.click('#mloc [data-a=mpick]');W(A,100);A.p.fill('.tg','33');A.p.click('#mokb');W(A,300);A.p.evaluate("()=>{document.querySelectorAll('.toast').forEach(t=>t.remove());return __d.sync()}");W(A,300);C.js("S.log['2026-12-23'].items.push({food:'x1',g:7,meal:'Snack',x:'fq',o:7});d.save()");C.synced();A.synced();C.synced();T('(c) manual food and a lost answer: once',log(A).count(['x2',33,0])==1 and LOSE[0]==0 and same(A,C),(log(A),LOSE))
  # ---- a phone that is still on v95, and the update from it
  A,C=two(new,oldu);food(A);tap(A,'mate','Breakfast');A.synced();C.synced();T('v95 phone counts the same',log(C)==[['x1',100,0]]);C.js("S.log[d.today()].items.push({food:'x2',g:40,meal:'Lunch'});S.log[d.today()].items[0].g=90;d.save()");C.synced();A.synced();T('… and changes it without losing the meals',log(A)==[['x1',90,0],['x2',40,0]] and st(A)['Breakfast']=='eaten' and st(A)['Lunch']=='planned' and len(st(A))==4,(log(A),st(A)))
  old_=C.p.evaluate("()=>JSON.stringify(__d.ALL)");alone()
  row(UA_);o=Phone(b,oldu,UA_,data(UA_));at(o,'2026-12-23T12:00');o.js(PL+"S.log={'2026-12-20':{type:'rest',items:[{food:'x1',g:100,meal:'Breakfast'}]},'2026-12-23':{type:null,items:[{food:'x2',g:70,meal:'Lunch'},{food:'x3',g:80,meal:'Dinner',pl:1}]}};d.save()");o.synced();dat=json.loads(o.p.evaluate("()=>JSON.stringify(__d.ALL)"));alone()
  p=Phone(b,new,UA_,dat);at(p,'2026-12-23T12:00');food(p);T('update from v95: old entries and planned items as they were',log(p)==[['x2',70,0],['x3',80,1]] and log(p,'2026-12-20')==[['x1',100,0]] and st(p)=={} and not p.js("return S.log['2026-12-23'].items.some(x=>x.x)"),log(p))
  # ---- backup
  A,C=two(new,new);food(A);tap(A,'mate','Breakfast');bk=A.p.evaluate("()=>JSON.stringify(__d.myAll())");tap(A,'mundo','Breakfast');tap(A,'mate','Lunch');A.synced();C.synced();A.p.evaluate("t=>__d.restoreText(t)",bk);W(A,600);A.p.click('[data-a=bkok]');W(A);T('old backup does not bring back what was taken back',log(A)==[] and st(A)['Breakfast']=='planned',(log(A),st(A)));undo(A);T('… Undo of the backup',kc(A)==400 and st(A)['Lunch']=='eaten',log(A));A.synced();C.synced();T('… the same on the other phone',log(A)==log(C) and same(A,C))
  # another account sees nothing of it
  A.js("d.leaveNow('local')");W(A,500);row(UB,'b');A.p.evaluate("s=>{localStorage.setItem('sb-fssdhinrdbdwuhlrpnmw-auth-token',s);localStorage.setItem('ironbook.remember','1')}",json.dumps(session(UB)));A.reload();T('another account: no meals of the first',A.js("return Object.keys(S.eat||{}).length+Object.keys(S.log).length")==0);T('two phones: no errors',not A.errs and not C.errs,(A.errs,C.errs))
  # ---- layout
  for w,h,s in((320,568,1.3),(320,568,1),(390,844,1),(390,844,1.3)):
    p=start(b,new,w=w,h=h);J=p.js;P=p.p;tap(p,'mate','Breakfast');J("A.mpart({v:a})",idof(p,'Lunch'));W(p,400);sheet(p,'ptok');Lid,Sid=idof(p,'Lunch'),idof(p,'Snack')
    J("const r=S.eat[a];r.alt=[{s:[{q:'0.0',a:[200,0],by:'zz',at:1}]}];d.save()",Lid)
    for l in(('en','lt','de','hu','ru','el','ar') if w==320 and s==1.3 else('lt','de','ar')):
      lang(p,l);P.evaluate("s=>__d.textScale(s)",s);tag=f'{w} px, {int(s*100)} %, {l}'
      def look(n,full=False):
        W(p,350);c=P.evaluate(CUT);T(f'{tag}, {n}: nothing cut',not c,c);z=P.evaluate(SMALL);T(f'{tag}, {n}: 44 px',not z,z)
        if SHOT and l in('lt','de','ar'):
          if full:P.evaluate("()=>{document.documentElement.style.height='auto'}");P.screenshot(path=f'{SHOT}/{w}_{int(s*100)}_{l}_{n}.png')
          else:P.screenshot(path=f'{SHOT}/{w}_{int(s*100)}_{l}_{n}.png')
      J("d.go('today')");look('today');P.evaluate("()=>document.querySelector('.meals').scrollIntoView()");look('today2');food(p);look('log')
      P.evaluate("()=>document.querySelector('[data-key=meal-Breakfast]').scrollIntoView()");look('cards');P.evaluate("()=>document.querySelector('[data-key=meal-Snack]').scrollIntoView()");look('cards2')
      for a,n in(('mpart','part'),('mchg','change')):J("A[a[0]]({v:a[1]})",[a,Sid]);W(p,300);look(n);J("A.mclose()");W(p,220)
      J("A.mchoose({d:d.today()});A.selall()");W(p,300);look('several');J("A.mclose()");W(p,220);J("A.useplan({v:'pt'})");W(p,300);look('plan');J("A.mclose()");W(p,220)
    T(f'{w} px {s}: no errors',not p.errs,p.errs)
def late(b,new):
  # two equal planned items without a key (from v95): moving both keeps both, on the same day and on different days
  for to in(('2026-12-27','2026-12-27'),('2026-12-27','2026-12-28')):
    q=fresh(b,new);at(q,'2026-12-23T12:00');q.js("S.custom=[{id:'x1',name:'Oats test',kcal:400,p:1,c:1,f:1}];S.log={'2026-12-24':{type:null,items:[1,2].map(()=>({food:'x1',g:100,meal:'Snack',pl:1}))}};d.save()")
    for x in to:q.js("A.mvfood({d:'2026-12-24',i:0})");W(q,600);q.p.click(f'#calbox [data-v="{x}"]');W(q)
    n=q.js("d.MEALS.fix(S,Date.now());return Object.values(S.log).reduce((a,x)=>a+x.items.length,0)");T('two equal planned items moved: both stay '+to[1],n==2,q.js("return S.log"))
  # a fast double tap at the same place on Today marks one meal only
  q=fresh(b,new);at(q,'2026-12-23T12:00');n=q.js('''S.custom=[{id:'x1',name:'Oats test',kcal:400,p:1,c:1,f:1}];S.log={};S.plans=[{id:'pp',name:'P',type:'rest',meals:['Breakfast','Lunch','Dinner'].map(n=>({name:n,items:[{food:'x1',g:100}]}))}];d.save();A.useplan({v:'pp'});d.go('today');return 1''');W(q,900)
  B0=q.p.locator('[data-a=mate]').first;B0.scroll_into_view_if_needed();W(q,200);x=B0.bounding_box();q.p.mouse.dblclick(x['x']+x['width']/2,x['y']+x['height']/2);W(q,600)
  n=q.js("return Object.values(S.log).reduce((a,x)=>a+x.items.filter(y=>!y.pl).length,0)");T('real double tap on Today: one meal',n==1,q.js("return S.log"))

try:
  d=copyapp(root,'new')
  if 'Partly eaten' not in open(d+'/lang/master.js').read() and os.path.exists(STR):subprocess.run([sys.executable,'/home/claude/strings/add.py',d,STR],check=True,capture_output=True)
  N0=HOOK;HOOK=HOOK.replace(X,'');o=copyapp(old,'old');HOOK=N0
  with sync_playwright() as pw:
    b=pw.chromium.launch(args=['--ignore-certificate-errors','--proxy-server=direct://','--host-resolver-rules=MAP *.supabase.co 127.0.0.1:9']);sn=serve(d);so=serve(o);main(b,f'http://127.0.0.1:{sn.server_port}/index.html',f'http://127.0.0.1:{so.server_port}/index.html');alone();late(b,f'http://127.0.0.1:{sn.server_port}/index.html');alone();b.close()
finally:os.system('rm -rf /tmp/wktest_%d*'%os.getpid())
print(f'passed {ok}, failed {bad}');sys.exit(bad>0)
