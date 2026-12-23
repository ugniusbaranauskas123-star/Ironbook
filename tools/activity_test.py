"""Daily movement and usual sport (p.am 2): the numbers, older profiles unchanged, the offer with Undo, two phones, the setup and the layout.
Usage: python3 tools/activity_test.py <folder of the version before (v94)> [folder for pictures]
Uses the made-up server of workout_test.py (no real account, no real network)."""
import sys,os,re,json
from playwright.sync_api import sync_playwright
here=os.path.dirname(os.path.abspath(__file__));old=sys.argv[1];pics=sys.argv[2] if len(sys.argv)>2 else None
# the harness = everything in workout_test.py before its own tests
src=open(here+'/workout_test.py').read();i=src.index('srv=[]\ntry:');src=src[:i];assert src.count('window.__d={')==1
src=src.replace('window.__d={','window.__d={get W(){return W},V,wInit,calcTargets,measureTDEE,trText,wDraft,')
exec(compile(src,here+'/workout_test.py','exec'))
sys.path.insert(0,here);from answers import ANS,FULL
P=lambda **k:dict(dict(sex='m',age=31,height=184,weight=80,act=1.25,am=2,sport=[],goals=['keep'],train=['gym'],cardio=[],diet=['all']),**k)
S_=lambda k,n,m,i,on=True:dict(k=k,n=n,min=m,i=i,on=on)
META="p=>{const t=IB_PLAN.targets(p);return t&&[t.meta.bmr,t.meta.formula,t.meta.tdee,t.rest.kcal,JSON.stringify(t.train)===JSON.stringify(t.rest)]}"
TG="return S.targets";PR="const p=S.profile;return [p.act,p.am||0,p.amNo||0,p.sport||null]"
CARD="return !!document.querySelector('[data-key=amnew]')";TN="return !!document.querySelector('[data-key=tnew]')"
OVER="""()=>{const o=[],s=document.querySelector('#modal:not([hidden]) .sheet')||document.querySelector('#scr');if(document.documentElement.scrollWidth>innerWidth+1)o.push('page wide');
 for(const e of s.querySelectorAll('*')){if(!e.getClientRects().length||e.closest('svg'))continue;const r=e.getBoundingClientRect();if(r.left<-1||r.right>innerWidth+1)o.push('out '+(e.className||e.tagName));
  if(e.matches('button,label,b,p,h1,h2,h3,small,.note')&&getComputedStyle(e).display!=='inline'&&e.scrollWidth>e.clientWidth+1)o.push('cut '+e.textContent.slice(0,30));
  if(e.matches('.pick button,.seg button,.wzc input,.prb button,.actb,.card .wide')&&r.height<43.5)o.push('small '+Math.round(r.height)+' '+e.textContent.slice(0,20))}return [...new Set(o)].slice(0,8)}"""
def tab(p,*a):p.js("d.go(a[0],a[1]||undefined)",list(a));p.p.wait_for_timeout(1300 if a[0]=='more' else 200)
def tap(p,a,k=None,v=None,box='#modal'):
  p.p.click(f'{box} [data-a={a}]'+(f'[data-k="{k}"]' if k else '')+(f'[data-v="{v}"]' if v else ''));p.p.wait_for_timeout(60)
def answer(p,act,sport,box='#modal'):
  tap(p,'aqact',None,act,box)
  if box=='#app':p.p.wait_for_function("()=>__d.W.step==='sport'");p.p.wait_for_timeout(250)# one question per screen: it goes on by itself
  if not sport:tap(p,'aqsp',None,'none',box)
  for s in sport:
    if not p.p.query_selector(f"{box} [data-a=aqsp][data-v={s['k']}].on"):tap(p,'aqsp',None,s['k'],box)
    for q in('n','min'):f=f"{box} #aq_{q}_{s['k']}";p.p.click(f);p.p.wait_for_timeout(110);p.p.fill(f,'');p.p.type(f,str(s[q]))
    tap(p,'aqi',s['k'],s['i'],box);tap(p,'aqon',s['k'],'y' if s['on'] else 'n',box)
def undo(p):p.p.click('.toast [data-a=undo]');p.p.wait_for_timeout(200)
def shot(p,n):
  if pics:os.makedirs(pics,exist_ok=True);p.p.screenshot(path=f'{pics}/{n}.png')
def user(p,**k):# a person from before with saved targets
  p.js("Object.assign(S.profile,a);S.targets=d.calcTargets(S.profile);d.save();d.go('today')",k);p.p.wait_for_timeout(100)
def quiet(name,*F):
  for _ in range(3):
    for p in F:p.synced()
  k=len(SENT)
  for _ in range(3):
    for p in F:p.synced()
  T(name+': nothing is sent any more',len(SENT)==k,len(SENT)-k);T(name+': no question',all(not p.js("return (S.conf||[]).length") for p in F),[p.js("return S.conf") for p in F])
def start(ua,ub):alone();row(UA_);A=Phone(b,ua,UA_,data(UA_));A.synced();B=Phone(b,ub,UA_);B.synced();return A,B
with sync_playwright() as pw:
  b=pw.chromium.launch(args=['--ignore-certificate-errors','--proxy-server=direct://','--host-resolver-rules=MAP *.supabase.co 127.0.0.1:9']);sn=serve(copyapp(root,'new'));so=serve(copyapp(old,'old'));N_=f'http://127.0.0.1:{sn.server_port}/index.html';O_=f'http://127.0.0.1:{so.server_port}/index.html'
  # 1. the numbers
  A,B=start(N_,O_);M=lambda p:A.p.evaluate(META,p);f1500=dict(sex='f',age=19,height=184,weight=60.6)
  for nm,p,w in(('1800, strength 4x60',P(sport=[S_('strength',4,60,2)]),[1800,2410,2410,2410]),('1500, 1.52, no sport',P(act=1.52,**f1500),[1500,2280,2280,2280]),('1800, running 5x45',P(sport=[S_('run',5,45,2)]),[1800,2614,2614,2610]),('1900, 1.65',P(weight=90,act=1.65),[1900,3135,3135,3140]),('measured 2600',P(tdee=2600,sport=[S_('run',5,45,2)]),[1800,2614,2600,2600])):
    r=M(p);T(nm,r[:4]==w and r[4],(r,w))
  NET={'strength':(2.5,3.5,4.5),'walk':(2,3,4),'run':(6.5,8.5,10),'bike':(3.5,5.5,7.5),'swim':(4.5,6.5,8.5),'other':(3,5,7)}
  for k,v in NET.items():
    for j in(1,2,3):r=M(P(sport=[S_(k,3,50,j)]))[1];w=2250+v[j-1]*80*3*50/60/7;T(f'{k} {j}',abs(r-w)<=.51,(r,w))
  r=M(P(sport=[S_('strength',3,60,2),S_('run',2,30,1),S_('swim',1,40,3)]))[1];w=2250+80/7*(3.5*3+6.5+8.5*2/3);T('several sports are summed',abs(r-w)<=.51,(r,w))
  T('only planned = not counted',M(P(sport=[S_('run',5,45,2,False)]))[1]==2250);T('planned beside a real one',M(P(sport=[S_('run',5,45,2,False),S_('strength',4,60,2)]))[1]==2410)
  for x in(None,'x',{},[None],[{'k':'zzz','n':3,'min':60,'i':2,'on':True}],[{'k':'run','n':'x','min':60,'i':2,'on':True}],[{'k':'run','n':3,'min':60,'i':9,'on':True}]):T(f'broken sport {x} adds nothing',M(P(sport=x))[1]==2250)
  T('17 and u18: no numbers',M(P(age=17)) is None and M(P(u18=1)) is None)
  # logging, steps and the place change nothing
  user(A,**P(sport=[S_('run',5,45,2)]));t0=A.js(TG);c0=A.js("return JSON.stringify(IB_PLAN.targets(S.profile).meta)")
  A.js("S.sessions.push({id:'r1',date:d.today(),name:'Running',tpl:null,rest:0,notes:'',cardio:true,ex:[{name:'Running',unit:'min',target:'',sets:[{w:'',r:'45',done:true}]}]});S.steps[d.today()]=15000;S.profile.cardio=['Running'];S.profile.bg={days:3,min:30,eq:'home'};d.save();d.render()")
  T('a logged run, 15,000 steps, another place: the same',A.js(TG)==t0 and A.js("return JSON.stringify(IB_PLAN.targets(S.profile).meta)")==c0 and A.js("return d.calcTargets(S.profile)")==t0 and M(P(sport=[S_('run',5,45,2)]))[1]==2614)
  # 2. older profiles: identical to the version before
  ALLP="""()=>{const o=[];for(const sex of ['m','f'])for(const age of [18,33,64])for(const height of [155,184])for(const weight of [48,80,131])for(const act of [1.2,1.375,1.465,1.55,1.725,1.9])for(const goals of [a,['gain','strong']])for(const train of [['none'],['gym'],['gym','cardio']])for(const x of [{},{tdee:2400},{bf:20,pk:2},{amNo:2,sport:[{k:'run',n:5,min:45,i:2,on:true}]}]){const t=IB_PLAN.targets(Object.assign({sex,age,height,weight,act,goals,train,diet:['all']},x));o.push(JSON.stringify(t))}return o}"""
  ALLP=ALLP.replace('()=>{','a=>{',1);x=A.p.evaluate(ALLP,['lose_s']);y=B.p.evaluate(ALLP,['lose_s']);T(f'{len(x)} profiles without am: the same as in the version before',x==y and len(x)>3000,[z for z in zip(x,y) if z[0]!=z[1]][:1]);print(len(x),'older profiles compared')
  J=lambda q:[json.loads(z) for z in q];x=J(A.p.evaluate(ALLP,['lose']));y=J(B.p.evaluate(ALLP,['lose']));T('losing fat: never fewer calories than in the version before, the rest the same',all(m['rest']['kcal']>=o['rest']['kcal'] and (m['meta']['delta']>=o['meta']['delta']) for m,o in zip(x,y)) and any(m!=o for m,o in zip(x,y)))
  T('no activity level: no target',A.p.evaluate("()=>IB_PLAN.targets({sex:'m',age:30,height:180,weight:80,act:null,goals:['keep'],train:['gym'],diet:['all']})") is None)
  T('am 2 with an old level (chosen on an older phone): the old rule',M(P(act=1.55,sport=[S_('run',5,45,2)]))[1]==2790)
  # 3. the offer on one phone
  alone();row(UA_);A=Phone(b,N_,UA_,data(UA_));A.synced();user(A,sex='m',age=31,height=184,weight=80,act=1.55,goals=['keep']);t0=A.js(TG);p0=A.js(PR)
  for z in(('today',),('diet','plans'),('more',)):tab(A,*z)
  T('opening screens changes nothing',A.js(TG)==t0 and A.js(PR)==p0);T('Me: the card, only one',A.js(CARD) and not A.js(TN));tab(A,'diet','plans');T('Diet: the card, only one',A.js(CARD) and not A.js(TN));shot(A,'card')
  tap(A,'actpick',box='#app');A.p.wait_for_timeout(500);T('sheet: nothing chosen, no sport question yet',A.js("return document.querySelectorAll('#modal .on').length===0&&!document.querySelector('#modal [data-a=aqsp]')"));x=A.p.inner_text('#aqb');T('first question: no gym or running words',not re.search(r'gym|run|cycl|swim',x,re.I),x);T('four levels',A.js("return document.querySelectorAll('#modal [data-a=aqact]').length")==4);shot(A,'q1')
  tap(A,'aqnext');T('not answered: says so','Answer every question first' in A.p.inner_text('#aqerr'));tap(A,'aqact',None,1.25);T('the error goes away',not A.p.is_visible('#aqerr'));T('focus stays on the answer',A.js("return document.activeElement.dataset.v")=='1.25');shot(A,'q2')
  tap(A,'aqsp',None,'run');f='#modal #aq_n_run';A.p.click(f);A.p.wait_for_timeout(110);A.p.type(f,'5');f='#modal #aq_min_run';A.p.click(f);A.p.wait_for_timeout(110);A.p.type(f,'500');tap(A,'aqi','run',2);tap(A,'aqon','run','y');T('typed numbers survive the taps',A.p.input_value('#modal #aq_n_run')=='5' and A.p.input_value(f)=='500');tap(A,'aqnext');T('500 minutes: says what is allowed','5–300 minutes' in A.p.inner_text('#aqerr') and A.js("return document.activeElement.id")=='aq_min_run')
  A.p.fill(f,'');A.p.type(f,'45');T('a rough number while answering','2,600 kcal' in A.p.inner_text('#aqsum'),A.p.inner_text('#aqsum'));A.p.wait_for_timeout(200);shot(A,'q3');tap(A,'aqnext');x=A.p.inner_text('#mbody').replace(',','');T('old and new target',f"{t0['rest']['kcal']} kcal" in x and '≈ 2610 kcal' in x and '2–3 weeks' in x,x);T('nothing saved yet',A.js(TG)==t0 and A.js(PR)==p0);A.p.wait_for_timeout(200);shot(A,'compare')
  tap(A,'aqback');A.p.wait_for_timeout(100);T('back: the answers are there',A.p.input_value('#modal #aq_min_run')=='45');tap(A,'aqnext');tap(A,'amuse');A.p.wait_for_timeout(300);T('used',A.js(PR)==[1.25,2,0,[S_('run',5,45,2)]] and A.js("return S.targets.rest.kcal")==2610,A.js(PR));T('no card any more',not A.js(CARD) and not A.js(TN))
  undo(A);T('Undo: everything as before',A.js(TG)==t0 and A.js(PR)==p0,A.js(PR));T('… the card is back',A.js(CARD))
  tap(A,'amkeep',box='#app');A.p.wait_for_timeout(200);T('Keep mine: same targets, no card',A.js(TG)==t0 and A.js(PR)==[1.55,0,2,None] and not A.js(CARD));A.reload();tab(A,'diet','plans');T('not asked again after a restart',not A.js(CARD));tab(A,'more');T('not in Me either',not A.js(CARD));T('… but the questions stay in Me',A.p.query_selector('#app [data-a=actpick]') is not None)
  # planned sport and "I have started"
  tap(A,'actpick',box='#app');A.p.wait_for_timeout(500);answer(A,1.38,[S_('strength',3,60,2),S_('run',2,40,1,False)]);T('planned: says it is not counted','Not counted until' in A.p.inner_text('#aqb'));tap(A,'aqnext');tap(A,'amuse');A.p.wait_for_timeout(1000);k=A.js("return S.targets.rest.kcal");w=round((1800*1.38+80*3.5*3/7)/10)*10;T('planned sport not in the target',k==w,(k,w))
  x=A.p.inner_text('#app');T('Me names the answers','Sitting and walking' in x and '3 × 60 min' in x and 'Running · I have started' in x and 'Sport, average per day' in x,x);tap(A,'amstart','run',box='#app');A.p.wait_for_timeout(500);T('started: asks first',A.js("return S.targets.rest.kcal")==k and 'Use the new target' in A.p.inner_text('#mbody'));tap(A,'amuse');A.p.wait_for_timeout(300);w=round((1800*1.38+80/7*(3.5*3+6.5*2*40/60))/10)*10;T('started: counted',A.js("return S.targets.rest.kcal")==w and A.js("return S.profile.sport[1].on"),A.js(TG));undo(A);T('started: Undo',A.js("return S.targets.rest.kcal")==k and A.js("return S.profile.sport[1].on")==False)
  tap(A,'actpick',box='#app');A.p.wait_for_timeout(500);tap(A,'closem') if A.p.query_selector('#modal [data-a=closem]') else A.js('A.closem()');A.p.wait_for_timeout(300);T('closed: the focus is back on the button',A.js("return document.activeElement.dataset.a")=='actpick')
  # targets typed by hand and measured maintenance
  for nm,q in(('typed',{'tgh':1}),('typed, asked before',{'tgh':2}),('measured',{'tdee':2600})):
    A.js("Object.assign(S.profile,{act:1.55,am:null,amNo:null,sport:null,tgh:null,tdee:null},a);S.targets={train:{kcal:2222,p:150,c:250,f:70},rest:{kcal:2222,p:150,c:250,f:70}};d.save()",q);tab(A,'more');T(nm+': no card',not A.js(CARD));tap(A,'actpick',box='#app');A.p.wait_for_timeout(500);answer(A,1.65,[S_('swim',3,60,3)]);tap(A,'aqnext');T(nm+': says the targets stay','stay as they are' in A.p.inner_text('#mbody'));tap(A,'amuse');A.p.wait_for_timeout(300);T(nm+': targets untouched, answers saved',A.js("return S.targets.rest.kcal")==2222 and A.js(PR)[:2]==[1.65,2]);T(nm+': the mark stays',A.js("return [S.profile.tgh||0,S.profile.tdee||0]")==[q.get('tgh',0),q.get('tdee',0)])
  T('measured 2600 stays 2600',A.js("return IB_PLAN.targets(S.profile).meta.tdee")==2600)
  # Edit goals: an older profile changes only in the sheet
  A.js("Object.assign(S.profile,{act:1.55,am:null,amNo:null,sport:null,tgh:null,tdee:null});S.targets=d.calcTargets(S.profile);d.save();A.editgoals()");A.p.wait_for_timeout(200);t0=A.js(TG);T('Edit goals: the line opens the offer, no old question',A.p.query_selector('#app .wz [data-a=actpick]') is not None and A.p.query_selector('#app [data-v=sport]') is None);A.js("d.W.O.meals=5;A.onbsave()");A.p.wait_for_timeout(600);A.js("A.mclose()");A.p.wait_for_timeout(300);T('Edit goals: old level and targets stay',A.js(PR)==[1.55,0,0,None] and A.js(TG)==t0,A.js(PR))
  A.js("A.closem();A.editgoals()");A.p.wait_for_timeout(200);tap(A,'actpick',box='#app');A.p.wait_for_timeout(500);answer(A,1.25,[S_('strength',4,60,2)]);tap(A,'aqnext');tap(A,'amuse');A.p.wait_for_timeout(300);T('from Edit goals: used, the step shows it',A.js("return S.targets.rest.kcal")==2410 and 'Mostly sitting' in A.p.inner_text('#app') and A.p.query_selector('#app [data-a=wropen][data-v=sport]') is not None,A.p.inner_text('#app'));A.p.wait_for_timeout(200)
  tap(A,'wropen',None,'move','#app');A.p.wait_for_timeout(300);tap(A,'aqact',None,1.38,'#app');A.p.wait_for_timeout(700);T('Edit goals: back on the summary',A.js("return d.W.step")=='sum');A.js("A.onbsave()");A.p.wait_for_timeout(300);T('Edit goals: new answers are saved',A.js(PR)[:2]==[1.38,2] and A.js("return S.targets.rest.kcal")==round((1800*1.38+160)/10)*10,A.js(PR));T('one phone: no errors',not A.errs,A.errs)
  # 17
  A.js("Object.assign(S.profile,{act:1.55,am:null,amNo:null,sport:null,age:17});d.save()")
  for z in(('today',),('diet','plans'),('more',)):tab(A,*z);T(f'17: {z[0]} shows nothing about it',not A.js(CARD) and A.p.query_selector('#app [data-a=actpick]') is None and 'Daily movement' not in A.p.inner_text('#app'))
  A.js("A.actpick();A.amkeep();A.amstart({k:'run'});A.amuse()");T('17: the actions do nothing',A.js("return document.querySelector('#modal').hidden") and A.js(PR)==[1.55,0,0,None])
  # 4. two phones: the decision travels
  A,B=start(N_,N_);user(A,height=184,age=31,act=1.55);A.synced();B.synced();tab(A,'diet','plans');tab(B,'diet','plans');T('two: both offer',A.js(CARD) and B.js(CARD));tap(A,'actpick',box='#app');A.p.wait_for_timeout(500);answer(A,1.25,[S_('run',5,45,2)]);tap(A,'aqnext');tap(A,'amuse');A.synced();B.synced();tab(B,'diet','plans');T('two: B has the answers and the targets, no card',B.js(PR)==A.js(PR) and B.js(TG)==A.js(TG) and not B.js(CARD) and not B.js(TN),B.js(PR));quiet('two, used',A,B)
  A,B=start(N_,N_);user(A,height=184,age=31,act=1.55);A.synced();B.synced();t0=A.js(TG);tab(A,'diet','plans');tap(A,'amkeep',box='#app');A.synced();B.synced();B.reload();B.synced();tab(B,'diet','plans');T('two: Keep mine travels',not B.js(CARD) and B.js(PR)==[1.55,0,2,None] and B.js(TG)==t0);quiet('two, kept',A,B)
  # one phone of the version before
  A,B=start(N_,O_);user(A,height=184,age=31,act=1.55);A.synced();B.synced();tab(A,'diet','plans');tap(A,'actpick',box='#app');A.p.wait_for_timeout(500);answer(A,1.25,[S_('run',5,45,2)]);tap(A,'aqnext');tap(A,'amuse');A.synced();B.synced();t1=A.js(TG);pr=A.js(PR)
  for z in(('today',),('diet','plans'),('more',)):tab(B,*z)
  B.reload();B.synced();T('version before: the saved targets are not rewritten there',B.js(TG)==t1 and t1['rest']['kcal']==2610,B.js(TG));B.js("S.weights.push({date:'2026-12-20',kg:80});d.save();A.editgoals();d.W.step=5;d.render();A.onbsave()");B.p.wait_for_timeout(300);B.synced();A.synced();T('… also after its Edit goals, and the answers are not lost',A.js(TG)==t1 and A.js(PR)==pr and B.js(TG)==t1,(A.js(PR),A.js(TG)));tab(A,'diet','plans');T('… no card on the new phone',not A.js(CARD) and not A.js(TN));quiet('version before',A,B)
  B.js("A.actset({v:'1.725'})");B.synced();A.synced();tab(A,'diet','plans');T('an old level chosen there: the old rule and the card again, targets stay',A.js(CARD) and A.js(TG)==t1 and A.js("return IB_PLAN.targets(S.profile).meta.formula")==3105,A.js(PR));T('phones: no errors',not A.errs and not B.errs,(A.errs,B.errs))
  # 5. the first setup
  alone();p=Phone(b,N_,UA_) if 0 else None
  A=Phone(b,N_,UA_,data(UA_));SET="S.onb=false;d.wInit();ANS(d,"+FULL+");ANS(d,{age:'31',height:'184',want:'food',act:'',nosp:''},'move')";SET=ANS+SET
  A.js(SET);A.p.wait_for_timeout(400);T('setup: nothing chosen',A.js("return document.querySelectorAll('#app .pick .on').length")==0);A.p.click('#wgo');T('setup: asks for the answer','Answer every question first' in A.p.inner_text('#werr') and A.js("return d.W.step")=='move');answer(A,1.25,[S_('strength',4,60,2)],'#app');T('setup: a rough number','2,400 kcal' in A.p.inner_text('#aqsum') and '2–3 weeks' in A.p.inner_text('#aqsum'),A.p.inner_text('#aqsum'))
  O=A.js("return Object.values(JSON.parse(localStorage.getItem('ironbook.setup')))[0]");T('setup: the draft has the answers',O['O']['act']==1.25 and O['O']['sport'][0]['min']=='60',O);A.p.click('#wgo');A.p.wait_for_timeout(400);T('setup: goes on',A.js("return d.W.step")=='diet');A.js("d.W.step='sum';d.render();A.onbsave()");A.p.wait_for_timeout(300);T('setup: saved with the new model',A.js(PR)==[1.25,2,0,[S_('strength',4,60,2)]] and A.js("return S.targets.rest.kcal")==2410,A.js(PR));tab(A,'diet','plans');T('setup: no card after it',not A.js(CARD))
  A.js("S.onb=false;d.wInit();d.W.O.age='31';const k=Object.keys(JSON.parse(localStorage.getItem('ironbook.setup')||'{}'))[0]||S.cloud;localStorage.setItem('ironbook.setup',JSON.stringify({[k]:{step:4,O:{name:'',sex:'m',age:'31',height:'184',weight:'80',act:1.465,goals:['keep'],train:['none'],cardio:[],diet:['all']}}}));d.W.O=null;d.wInit()");T('a draft of the version before goes back to the question',A.js("return d.W.step+d.W.O.act")=='sex' and A.js("return d.W.O.height")=='184',A.js("return [d.W.step,d.W.O]"))
  T('setup: no errors',not A.errs,A.errs)
  # 6. layout
  FULL=[S_('strength',4,60,2),S_('walk',3,45,1),S_('run',2,30,3,False),S_('swim',1,40,2)]
  A.js("Object.assign(S.profile,a);S.targets=d.calcTargets(S.profile);S.onb=true;d.W.O=null;d.W.edit=false;d.save()",P(act=1.55,am=None,sport=None))
  has='kasdienis' in open(root+'/lang/lt.js').read().lower() and 'Mostly sitting' in open(root+'/lang/master.js').read()
  for w,h in((320,568),(375,667),(430,932)):
    A.p.set_viewport_size({'width':w,'height':h})
    for sc in(1,1.3):
      for l in(('en','de','hu','ru','lt','el','ar') if has else ('en',)):
        A.p.evaluate("([l,s])=>new Promise(r=>__d.setLang(l,()=>{__d.textScale(s);r()}))",[l,sc]);nm=f'{w} {sc} {l}'
        A.js("S.onb=false;d.wInit();Object.assign(d.W.O,{age:'31',height:'184',weight:'80',act:1.52,sport:a});d.W.step='sport';d.render()",FULL);A.p.wait_for_timeout(120);x=A.p.evaluate(OVER);T(nm+' setup',not x,x)
        if w==320 and l in('en','ar','de'):
          for k in range(4):A.js("document.querySelector('#scr').scrollTo({top:a,behavior:'instant'})",k*470);A.p.wait_for_timeout(350 if not k else 60);shot(A,f'setup-{l}-{sc}-{k}')
        A.js("d.W.O=null;S.onb=true;Object.assign(S.profile,{act:1.55,am:null,sport:null});d.go('diet','plans')");A.p.wait_for_timeout(120);x=A.p.evaluate(OVER.replace("document.querySelector('#scr');","document.querySelector('[data-key=amnew]');"));T(nm+' card',not x,x)
        if w==320 and sc==1.3:A.p.wait_for_timeout(400);shot(A,f'card-{l}')
        A.js("A.actpick()");A.p.wait_for_timeout(560);answer(A,1.52,FULL[:2]);T(nm+' sheet: text beside the circle',A.js("return [...document.querySelectorAll('#aqb .pick button')].every(b=>parseFloat(getComputedStyle(b).paddingInlineEnd)>=44)"));x=A.p.evaluate(OVER);T(nm+' sheet',not x,x)
        if w==320 and sc==1.3 and l in('ar','de','lt'):shot(A,f'sheet-{l}')
        tap(A,'aqnext');x=A.p.evaluate(OVER);T(nm+' compare',not x,x)
        if w==320 and sc==1.3:shot(A,f'compare-{l}')
        A.js("A.closem();Object.assign(S.profile,{act:1.52,am:2,sport:a});d.go('more')",FULL);A.p.wait_for_timeout(1100);x=A.p.evaluate(OVER);T(nm+' Me',not x,x)
        if w==320 and l in('en','ar','de'):A.js("document.querySelector('.actb').scrollIntoView({block:'center',behavior:'instant'})");A.p.wait_for_timeout(200);shot(A,f'me-{l}-{sc}')
  T('layout: no errors',not A.errs,A.errs)
print(f'passed {ok}, failed {bad}');os.system('rm -rf /tmp/wktest_%d*'%os.getpid());sys.exit(bad>0)
