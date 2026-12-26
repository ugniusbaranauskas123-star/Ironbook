"""Does every screen fit? Opens all screens, tabs and the common sheets with full data at 320/360/390/430 px and 100/130 % text
and reports by itself: the page scrolls sideways, text cut or outside its box, texts or buttons on top of each other, tap areas
under 44x44, fields with letters under 16 px, controls, rings and sheets whose name for the screen reader is missing, English or only a sign,
a choice shown only by colour, letters used as icons ("✓"), controls under the menu/timer/message, a field or the main
button hidden by the keyboard. "zz" = a pseudo language: every text 40 % longer, through the app's own trText.
Usage: python3 tools/screens_test.py                       (en lt de ar zz at 4 widths, hu el fa th at 2; about 7 minutes)
       python3 tools/screens_test.py lt --only=diet         (some languages, scenes whose name contains "diet")
       python3 tools/screens_test.py --all                  (30 languages + zz, long)
       python3 tools/screens_test.py --fast                 (no browser: number of texts, {0} marks, texts left in English)
Options: --widths=320,390  --scales=1,1.3  --shots=<folder> (a picture of every scene at the first width and last size)
Exit code 1 when something is found. Fonts of the phone differ a little from the ones of this computer.
Needs: pip install playwright && python3 -m playwright install chromium"""
import sys,os,re,json,glob,shutil,threading,http.server,functools,time,collections
root=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
arg=[a for a in sys.argv[1:] if not a.startswith('--')];opt=dict((a[2:].split('=',1)+['1'])[:2] for a in sys.argv[1:] if a.startswith('--'))
dec=json.JSONDecoder()
def first(f):t=open(f,encoding='utf-8').read();return dec.raw_decode(t[t.index('=[')+1:])[0]
FILES={os.path.basename(f)[:-3]:f for f in sorted(glob.glob(root+'/lang/*.js')) if not f.endswith(('master.js','rev.js'))}
def fast():
  """what can be seen without a browser"""
  M=first(root+'/lang/master.js');bad=0;marks=lambda s:sorted(re.findall(r'\{\w+\}',s))
  if len(FILES)!=29:bad+=1;print('FAIL languages beside English:',len(FILES))
  # an English sentence (4+ words, or 3+ with small words) that a language still shows as it is
  src=open(root+'/index.html',encoding='utf-8').read();a=src.index('const EXLIB={');ex={x or y for x,y in re.findall(r"'([^']+)'|\"([^\"]+)\"",src[a:src.index('};',a)])}# names of exercises may stay English
  ex|={'PHUL — Power Hypertrophy Upper Lower','Push/Pull/Legs (PPL)'};fo=open(root+'/foods.js',encoding='utf-8').read()# food names too (Filipino uses them)
  sent=lambda s:s not in ex and s not in fo and len(re.findall(r'[A-Za-z]{2,}',s))>=4 and not re.search(r'https?:|@',s)
  for l,f in FILES.items():
    L=first(f);b=[]
    if len(L)!=len(M):b.append(f'{len(L)} texts, English has {len(M)}')
    b+=[f'other marks: {m!r} -> {x!r}' for m,x in zip(M,L) if marks(m)!=marks(x)]+[f'empty: {m!r}' for m,x in zip(M,L) if not str(x).strip()]+[f'left in English: {m!r}' for m,x in zip(M,L) if m==x and sent(m)]
    for x in b:print('FAIL',l,x)
    bad+=len(b)
  print(f'texts: {len(M)} x {len(FILES)+1} languages, {bad} problems');return bad
if 'fast' in opt:sys.exit(fast()>0)
from playwright.sync_api import sync_playwright
LANGS=arg or (['en',*FILES,'zz'] if 'all' in opt else ['en','lt','de','hu','el','ar','fa','th','zz'])
WID=[int(x) for x in opt.get('widths','320,360,390,430').split(',')];SCL=[float(x) for x in opt.get('scales','1,1.3').split(',')];ONLY=opt.get('only','');SHOTS=opt.get('shots')
HT={320:568,360:640,375:667,390:844,430:932}
MARK="document.addEventListener('click',e=>{if(e.target.id==='modal')"
HOOK="""window.__d={cops:x=>{COP={k0:x};const e=n=>({name:n,sets:4,reps:'8-10'});const D={w1:{id:'w1',client:'k0',kind:'workout',data:{n:1,name:S.templates[0].name,ex:S.templates[0].ex}},m2:{id:'m2',client:'k0',kind:'meal',data:{n:4,name:'Meal plan',type:'rest',meals:S.plans[1].meals,foods:[]}}};if(x==='all'){COP={k0:['w1','w2','m1'].map((id,i)=>({id,coach_id:'u1',client_id:'k0',kind:id[0]==='w'?'workout':'meal',data:id[0]==='w'?{n:i+1,name:S.templates[i].name,ex:S.templates[i].ex}:{n:3,name:S.plans[0].name,type:'train',meals:S.plans[0].meals,foods:[]},off:false,updated_at:'2026-12-26T10:00:00+00:00'}))};CL[0].data.profile['co:w2']='2027';coPut(D)}else coPut({})},cocut:()=>{CW=null;ED=null},cotag:on=>{for(const L of [S.templates,S.plans])if(on)L[0].co={c:'c9',n:1,h:'',d:'2026-12-26'};else delete L[0].co},trText,get S(){return S},get ALL(){return ALL},get W(){return W},get PH(){return PH},A,V,render,go,wInit,today,save,setLang,textScale,genPlan,calcTargets,progTemplates,lazyAll,calSheet,stepSheet,cardioModal,exPicker,foodPicker,ownSheet,edNew,edOpen,startTimer,toast,openModal,hSet,gateFit,fmFit,fitNav,clFit,
 sheetFit:k=>typeof sheetFit==='function'&&sheetFit(k),gate:m=>{sb=__sb;USER=null;gateMode=m;gateMail='vardenis.pavardenis@example.com';$('#app').innerHTML='';delete document.documentElement.dataset.scr;$('#nav').hidden=true;gateDraw();netDraw()},
 user:(role,x)=>{sb=__sb;USER={id:'u1',email:'vardenis.pavardenis@example.com'};ME={role,coach_code:'IRON-AB12C',coach_id:role==='client'?'c9':null,...x};myCoach='Aleksandra Konstantinopolska';ME_READY=true;S.cloud='u1';SY.u1={ok:Date.now(),t:S._t};syFirst=false;S.photoConsent=true;CLERR=false;coachSel=null},
 clients:L=>{CL=L;L.forEach(c=>coachPH[c.id]=PHX())},photos:()=>{PH=PHX()},net:m=>{Object.defineProperty(navigator,'onLine',{configurable:true,get:()=>m!=='off'});NOCON=m==='off'||m==='retry';NOTOK=m==='in';netDraw()},conf:()=>{const w=S.weights[0],k=today();S.conf=[{id:'1',k:'weights:'+w.date,v:{...w,kg:99}},{id:'2',k:'profile:age',v:40},{id:'3',k:'log:'+k,v:S.log[k],both:1}]},netSheet,
 legal:openLegal,plain:()=>{tOff();fmOn=false;fmRender();document.querySelectorAll('.toast').forEach(t=>t.remove());undoFn=null;const m=$('#modal');clearTimeout(modT);m.hidden=true;m.classList.remove('bye','prep');W.O=null;W.edit=false;NOCON=NOTOK=false;delete navigator.onLine;coachSel=null;CW=null;ED=null;MPP=null;S.active=null;S.open=[];S.conf=[];$('#scr').scrollTop=0;fmHist=[];fmAt=null},mc:()=>{const m=$('#modal');m.classList.remove('prep')}};
const PHX=()=>[0,8,40,75].map((n,i)=>({path:'u1/'+i+'.jpg',url:'https://photo.invalid/'+i+'.jpg',date:ds(new Date(Date.now()-n*864e5))}));
const __sb=new Proxy(function(){},{get:(t,k)=>k==='then'?undefined:k===Symbol.toPrimitive?()=>'':__never,apply:()=>__sb}),__never=new Proxy(function(){},{get:(t,k)=>k==='then'?()=>{}:__never,apply:()=>__never});
"""
# full data: a long name, large numbers, a history, plans, photos
DATA="""()=>{const d=__d,S=d.S,p=S.profile;let k=7;Math.random=()=>(k=(k*16807)%2147483647)/2147483647;const D=n=>{const x=new Date();x.setHours(12);x.setDate(x.getDate()-n);return x.getFullYear()+'-'+String(x.getMonth()+1).padStart(2,'0')+'-'+String(x.getDate()).padStart(2,'0')};
 Object.assign(p,{sex:'m',age:30,height:198,weight:128.5,act:1.725,goals:['gain','strong'],goal:.1,train:['gym','cardio'],cardio:['Running','Cycling','Swimming'],diet:['hp','lf'],meals:6,lvl:'exp',like:['Chicken breast'],dislike:['Cottage cheese'],fav:[],avoid:[],stepGoal:12000,days:5});
 S.name='Aleksandras Konstantinas';S.onb=true;S.program='ul';S.pname='';S.templates=d.progTemplates('ul');S.templates.forEach((t,i)=>t.id='t'+i);S.templates[0].ex[1].ss=true;
 S.weights=Array.from({length:40},(_,i)=>({date:D(i*2),kg:+(128.5-i*.3).toFixed(1)}));S.targets=d.calcTargets(p);S.plans=[d.genPlan('train',6,['all']),d.genPlan('rest',6,['all'])];S.plans.forEach((x,i)=>x.id='p'+i);
 S.log={};for(let i=0;i<20;i++)S.log[D(i)]={type:i%2?'rest':'train',items:S.plans[i%2].meals.flatMap(m=>m.items.slice(0,3).map(x=>({meal:m.name,food:x.food,g:Math.round(x.g)})))};S.steps={[D(0)]:12450,[D(1)]:9800};
 S.custom=[{id:'cf1',name:'Homemade wholegrain protein pancakes with blueberries',k:245,p:22.5,c:28.4,f:7.6,cat:'Other'}];
 S.sessions=Array.from({length:24},(_,i)=>({id:'s'+i,date:D(1+i*2),name:S.templates[i%S.templates.length].name,tpl:'t'+i%S.templates.length,rest:120,notes:i?'':'Good day',ex:S.templates[i%S.templates.length].ex.map((e,q)=>({name:e.name,target:e.sets+' x '+e.reps,ss:e.ss,sets:[0,1,2,3].map(z=>({w:String(182.5-i*2.5),r:'12',done:true}))}))}));
 S.sessions.unshift({id:'c1',date:D(1),name:'Running',cardio:true,ex:[{name:'Running',unit:'min',sets:[{w:'',r:'45',done:true}]}]});S.active=null;S.open=[];d.hSet({hc:{v:1,d:D(3),yes:false,ok:false}});d.save();d.user('client');d.photos();
 window.__big=JSON.parse(JSON.stringify(S));d.go('today')}"""
CL_="""()=>{const d=__d;d.user('coach',{coach_id:null});const L=[['Aleksandras Konstantinas Žemaitaitis-Petrauskas',0],['Ona',1],['محمد عبد الرحمن',2]].map(([name,i])=>{const x=JSON.parse(JSON.stringify(__big));x.name=name;return {id:'k'+i,name,email:'aleksandras.konstantinas.zemaitaitis@example-long-domain.com',updated_at:new Date().toISOString(),data:x}});d.clients(L);d.go('coach')}"""
# every question of the setup (flow.js), one screen each; e = opened from Edit goals
WZQ=['hi','low','age','want','goal','rate','train','cardio','lvl','con','hc','days','min','place','focus','prog','pain','dis','sex','height','weight','move','sport','diet','meals','avoid','bfast','powder','fav','name','sum']
WZO="{con:'y',name:'Aleksandras',age:'30',want:'all',goal:'lose',rate:.45,gt:1,train:['gym','cardio'],cardio:['Running'],lvl:'new',h0:'y',h1:'n',h2:'n',h3:'n',hok:'y',bgd:4,bgm:'45',bge:'home',focus:'str',prog:'ul',pain:['k','b'],dis:['sq'],sex:'m',height:'198',weight:'128.5',act:1.38,nosp:'',sport:[{k:'strength',n:'4',min:'45',i:2,on:false},{k:'run',n:'2',min:'30',i:1,on:true}],meals:6,avoid:['fish'],bfast:[],powder:'no',fav:[]}"
def wz(st,more='{}',edit=False):return "()=>{const d=__d;d.S.onb=true;d.wInit(%s);Object.assign(d.W.O,%s,%s);d.S.onb=%s;d.W.step='%s';d.render()}"%('true' if edit else '','{}' if edit else WZO,more,'true' if edit else 'false',st)
START="const d=__d;d.go('train','workout');d.A.start({v:'t0'});"
# name, what to do, kind: s = screen (drawn again at every width), m = sheet, g = guide, x = other
SC=[('gate up',"()=>__d.gate('up')",'x'),('gate in',"()=>__d.gate('in')",'x'),('gate in error',"()=>{__d.gate('in');document.querySelector('#ggo').click()}",'x'),('gate forgot',"()=>__d.gate('fp')",'x'),('gate sent',"()=>__d.gate('fs')",'x'),('gate confirm',"()=>__d.gate('cf')",'x'),('gate language',"()=>{__d.gate('in');__d.A.langm()}",'x'),
 ('data',DATA,'-')]+[('setup '+q,wz(q),'s') for q in WZQ]+[('setup rate build',wz('rate',"{goal:'build',rate:.2}"),'s'),('setup train log',wz('train',"{want:'log'}"),'s'),('setup train 17',wz('train',"{age:'17'}"),'s'),('setup sum missing',wz('sum',"{want:'food',sex:'',weight:'',skip:['sex','weight']}"),'s'),('setup sum no plan',wz('sum',"{hok:''}"),'s'),('setup sum refused',wz('sum',"{con:'n',sex:'',height:'',weight:'',h0:'',h1:'',h2:'',h3:'',hok:'',pain:[]}"),'s'),('setup con error',"()=>{("+wz('con',"{con:''}")+")();document.querySelector('#wgo').click()}",'x'),('setup sum 17',wz('sum',"{age:'17'}"),'s'),('setup height error',"()=>{("+wz('height',"{height:''}")+")();document.querySelector('#wgo').click()}",'x'),('setup sum low weight',wz('sum',"{goal:'lose',rate:.5,height:'170',weight:'50'}"),'s'),('edit goals low weight',wz('sum',"{goal:'lose',rate:.5,height:'170',weight:'50'}",True),'s'),('edit goals',wz('sum','{}',True),'s'),
 ('no target: missing',"()=>{const d=__d,p=d.S.profile;d.W.O=null;d.W.edit=false;d.S.onb=true;window.__k=[p.height,p.want,d.S.targets];p.height=null;d.S.targets={train:{kcal:0,p:0,c:0,f:0},rest:{kcal:0,p:0,c:0,f:0}};d.go('diet','plans')}",'s'),('no target: can calculate',"()=>{__d.S.profile.height=198;__d.go('diet','plans')}",'s'),('no target: only training',"()=>{__d.S.profile.want='train';__d.go('diet','plans')}",'s'),('no target: Me',"()=>__d.go('more')",'s'),
 ('later question',"()=>{const d=__d,p=d.S.profile;[p.height,p.want,d.S.targets]=__k;p.ageAt='2020-01-01';d.go('today')}",'s'),('later question gone',"()=>{__d.S.profile.ageAt=null;__d.go('today')}",'-'),
 ('today',"()=>{__d.S.onb=true;__d.go('today')}",'s'),('today no log',"()=>{const S=__d.S;window.__l=S.log[__d.today()];S.log[__d.today()]={items:[]};__d.go('today')}",'s'),('today earlier',"()=>{const S=__d.S;S.log[__d.today()]=__l;__d.go('today');__d.A.daygo({v:'-1'})}",'s'),
 ('today rhythm paused',"()=>{const d=__d,S=d.S;d.A.daytoday();S.profile['rhp:t']={a:d.today(),b:'',at:'1'};d.go('today')}",'s'),('sheet rhythm paused',"()=>{const d=__d,S=d.S;S.profile['rhn:2026-01-05']={n:3,t:1,at:'1'};S.profile['rhp:t']={a:d.today(),b:'',at:'1'};S.profile['rhp:u']={a:'2026-11-02',b:'2026-11-12',at:'1'};d.go('today');d.A.rhy()}",'m'),('sheet rhythm',"()=>{const d=__d,S=d.S;delete S.profile['rhp:t'];delete S.profile['rhp:u'];delete S.profile['rhn:2026-01-05'];d.go('today');d.A.rhy()}",'m'),
 ('sheet day type',"()=>{const d=__d,S=d.S,t=d.today();d.A.daytoday();window.__dt=S.log[t];S.log[t]={items:[]};d.go('today');d.A.dtask({d:t})}",'m'),('today rest day',"()=>{const d=__d;d.A.daytoday();d.S.log[d.today()]={type:'rest',tb:1,items:[]};d.go('today')}",'s'),('today rest day back',"()=>{if(window.__dt)__d.S.log[__d.today()]=__dt}",'-'),
 ('today unfinished',"()=>{const d=__d;d.A.daytoday();"+START.replace('const d=__d;','')+"d.S.active.ex[0].sets[0].done=true;d.S.active.ex[0].sets[0].r='8';d.A.fmexit();d.go('today')}",'s'),('today offline',"()=>{__d.go('today');__d.net('off')}",'s'),
 ('sheet eat now',"()=>{const d=__d;d.net('');d.A.daytoday();window.__en=d.S.log[d.today()];d.S.log[d.today()]={type:'train',items:__en.items.slice(0,4)};d.go('today');d.A.eatnow()}",'m'),('sheet eat now full',"()=>{const d=__d;d.S.log[d.today()]={type:'train',items:[]};d.S.targets.train.kcal=60;d.A.eatnow()}",'m'),('eat now back',"()=>{const d=__d;if(!window.__en)return;d.S.log[d.today()]=__en;d.S.targets.train.kcal=d.S.targets.rest.kcal;d.A.mclose()}",'-'),('sheet calendar',"()=>__d.calSheet()",'m'),('diet tomorrow',"()=>{__d.go('diet','log');__d.A.daygo({v:'1'})}",'s'),('sheet steps',"()=>{__d.A.daytoday();__d.stepSheet()}",'m'),('sheet cardio',"()=>__d.cardioModal(__d.today())",'m'),('sheet plan for today',"()=>__d.A.pickplan({v:'train',m:'useplan'})",'m'),('sheet add food',"()=>{__d.A.addfood({});__d.A.mpick({v:'banana'});__d.lazyAll()}",'m'),
 ('sheet sync',"()=>{__d.conf();__d.net('off');__d.netSheet()}",'m'),('today no answer',"()=>{__d.go('today');__d.net('retry')}",'s'),('me not synced',"()=>{__d.net('retry');__d.go('more')}",'s'),('me offline',"()=>{__d.net('off');__d.go('more')}",'s'),('me sign in',"()=>{__d.net('in');__d.go('more')}",'s'),('me synced',"()=>{__d.net('');__d.user('client');__d.go('more')}",'s'),('sheet language',"()=>{__d.A.langm()}",'m'),('sheet terms',"()=>__d.legal('terms')",'m'),('sheet privacy',"()=>__d.legal('privacy')",'m'),
 ('diet plans',"()=>__d.go('diet','plans')",'s'),('diet plan open',"()=>{__d.go('diet','plans');__d.A.openplan({v:'p0'})}",'s'),('diet preferences',"()=>{__d.go('diet','plans');const b=document.querySelector('[data-v=gpref]');b&&b.click()}",'x'),('diet log',"()=>__d.go('diet','log')",'s'),('diet cards',"()=>{const d=__d;d.go('diet','log');d.A.useplan({v:'p0'});d.go('diet','log')}",'s'),('diet foods',"()=>{__d.go('diet','foods');__d.lazyAll()}",'x'),
 ('sheet shopping',"()=>{const d=__d;d.go('diet','plans');d.A.shop();document.querySelectorAll('[data-a=shoptick]').forEach((b,i)=>{if(i<3)d.A.shoptick({v:b.dataset.v})});const k=Object.keys(d.S.shop).filter(k=>k!=='@');d.S.shop[k[1]].g=5}",'m'),('sheet shopping none',"()=>{const d=__d;window.__pl=[d.S.plans,d.S.eat];d.S.plans=[];d.S.eat={};d.A.shop()}",'m'),('shopping back',"()=>{if(!window.__pl)return;[__d.S.plans,__d.S.eat]=__pl;__d.A.mclose()}",'-'),('sheet food choice',"()=>__d.A.foodpref({i:0,j:0,k:0})",'m'),
 ('train workout',"()=>__d.go('train','workout')",'s'),('train history',"()=>{__d.go('train','history');__d.A.hist({v:'s0'})}",'s'),('train progress',"()=>__d.go('train','progress')",'s'),('train program',"()=>__d.go('train','program')",'s'),('train programs',"()=>{__d.go('train','program');document.querySelector('[data-v=pgl]').click()}",'x'),
 ('sheet beginner',"()=>{__d.go('train','program');__d.A.bgopen()}",'m'),('sheet change program',"()=>{__d.go('train','program');__d.A.setprog({v:'ppl'},document.createElement('button'))}",'m'),('sheet own plan',"()=>__d.ownSheet()",'m'),('sheet workout editor',"()=>__d.edOpen('t0')",'m'),('sheet new workout',"()=>__d.edNew()",'m'),('sheet exercises',"()=>{__d.exPicker(()=>{});__d.A.mxpick({v:'Plank'});__d.A.mxpick({v:'Barbell row'});__d.lazyAll()}",'m'),
 ('train list',"()=>{"+START+"d.A.fmexit()}",'s'),('train list timer',"()=>{"+START+"d.A.fmexit();d.startTimer(150);d.A.thide()}",'s'),('rest timer',"()=>{"+START+"d.A.fmexit();d.startTimer(150)}",'x'),
 ('guide superset',"()=>{"+START+"}",'g'),('guide one exercise',"()=>{const d=__d;d.go('train','workout');d.A.start({v:'t1'})}",'g'),('guide rest',"()=>{const d=__d;d.go('train','workout');d.A.start({v:'t1'});d.A.fmdone()}",'g'),('guide sets',"()=>{const d=__d;d.go('train','workout');d.A.start({v:'t1'});d.A.fmsets({v:'0-0'})}",'m'),
 ('sheet gym mode',"()=>{"+START+"d.A.fmexit();d.A.gym()}",'m'),('sheet warm-up',"()=>{"+START+"d.A.fmexit();const e=d.S.active.ex[0];e.name='Back squat';e.sets.forEach(x=>x.w='182.5');d.A.wu({i:0},{id:'wku0'})}",'m'),('sheet warm-up closest',"()=>{"+START+"d.A.fmexit();const e=d.S.active.ex[0];e.name='Trap bar deadlift';e.sets.forEach(x=>x.w='201');d.A.wu({i:0},{id:'wku0'})}",'m'),('sheet bar and plates',"()=>{"+START+"d.A.fmexit();d.A.gearopen()}",'m'),('sheet equipment busy',"()=>{"+START+"d.A.fmexit();d.A.busy({i:0})}",'m'),('guide substitute',"()=>{const d=__d;d.go('train','workout');d.A.start({v:'t1'});const n=d.S.active.ex[0].name;d.S.active.ex[0].name='Back squat';d.A.busyuse({i:0,v:'Heel-elevated goblet squat'})}",'g'),('guide record',"()=>{"+START+"const c=d.S.active.ex;c.slice(0,2).forEach(e=>e.sets.forEach(x=>x.w='200'));d.A.fmexit();d.A.fmopen();d.A.fmdone()}",'g'),('train list record',"()=>{"+START+"d.A.fmexit();d.A.tskip();const e=d.S.active.ex[0];e.sets.forEach((x,j)=>{x.w=String(185+j*2.5);x.r='12'});d.A.setdone({i:0,j:0});d.A.setdone({i:0,j:1});d.A.tskip()}",'s'),('train progress beginner',"()=>{const d=__d;d.S.program='beginner';d.go('train','progress')}",'s'),('train program after',"()=>{const d=__d;d.S.program='ul';d.go('train','program')}",'s'),('sheet finish',"()=>{"+START+"d.S.active.ex[0].sets[0].done=true;d.S.active.ex[0].sets[0].r='8';d.A.fmexit();d.A.dayfin({})}",'m'),('guide pain',"()=>{const d=__d;d.S.program='beg';d.go('train','workout');d.A.start({v:'t1'});d.A.fmpain()}",'m'),
 ('body',"()=>{__d.S.program='ul';__d.go('body')}",'s'),('sheet photo',"()=>__d.A.phview({i:0,o:'1'})",'m'),
 ('me',"()=>{__d.go('more');__d.lazyAll()}",'s'),('sheet activity',"()=>__d.A.actpick()",'m'),('sheet reset',"()=>{const b=document.createElement('button');b.dataset.a='reset';b.textContent=__d.trText('Reset this profile');__d.A.reset({},b)}",'m'),('sheet delete account',"()=>{const b=document.createElement('button');b.dataset.a='delacct';b.textContent=__d.trText('Delete account');__d.A.delacct({},b)}",'m'),('sheet coach sees',"()=>__d.A.coachsees()",'m'),('sheet coach join',"()=>{__d.user('client',{coach_id:null});__d.go('more');__d.lazyAll();document.querySelector('#cc').value='IRON-AB12C';__d.A.joincoach()}",'m'),('sheet help',"()=>{__d.user('client');__d.A.help();document.querySelectorAll('.hlp details').forEach(x=>x.open=true)}",'m'),('sheet report',"()=>__d.A.report()",'m'),('sheet consent',"()=>__d.A.hcin()",'m'),('sheet consent out',"()=>__d.A.hcout()",'m'),('sheet consent delete',"()=>__d.A.hcask()",'m'),('no target: no consent',"()=>{const d=__d;d.S.profile.hcon={v:1,at:'2026-12-01T10:00:00Z',on:false};window.__t=d.S.targets;d.S.targets={train:{kcal:0,p:0,c:0,f:0},rest:{kcal:0,p:0,c:0,f:0}};d.go('diet','plans')}",'s'),('me consent',"()=>{const d=__d;if(window.__t)d.S.targets=__t;d.S.profile.hcon={v:1,at:'2026-12-01T10:00:00Z',on:true};d.go('more');d.lazyAll()}",'s'),
 ('sheet restore',"()=>{__d.go('more');__d.lazyAll();let t=document.querySelector('#imp');const p=JSON.parse(JSON.stringify(__d.S));t.value=JSON.stringify({cur:'a',p:{a:p},acc:{id:'u1',email:'a@b.lt',at:'2026-12-01'}});__d.A.import()}",'m'),
 ('sheet restore',"()=>{__d.go('more');__d.lazyAll();let t=document.querySelector('#imp');const p=JSON.parse(JSON.stringify(__d.S));t.value=JSON.stringify({cur:'a',p:{a:p},acc:{id:'u1',email:'a@b.lt',at:'2026-12-01'}});__d.A.import()}",'m'),
 ('today over',"()=>{const d=__d,S=d.S,t=d.today();d.A.daytoday();window.__k2=JSON.stringify(S);S.log[t].items=S.log[t].items.filter(x=>!x.pl).map(x=>({...x,g:Math.round(x.g*2.5)}));d.go('today')}",'s'),('diet log over',"()=>__d.go('diet','log')",'s'),
 ('today empty',"()=>{Object.assign(__d.S,{log:{},eat:{},steps:{},weights:[],sessions:[]});__d.go('today')}",'s'),('diet log empty',"()=>{Object.assign(__d.S,{eat:{},plans:[]});__d.go('diet','log')}",'s'),('body empty',"()=>__d.go('body')",'s'),('train progress empty',"()=>__d.go('train','progress')",'s'),
 ('today empty 17',"()=>{const p=__d.S.profile;p.age=17;p.u18=1;__d.go('today')}",'s'),('today no target',"()=>{const S=__d.S,z={kcal:0,p:0,c:0,f:0};S.profile.age=30;S.profile.u18=0;S.targets={train:z,rest:z};__d.go('today')}",'s'),('data back',"()=>{if(window.__k2)Object.assign(__d.S,JSON.parse(__k2));__d.go('today')}",'-'),
 ('today 17',"()=>{const S=__d.S;S.profile.age=17;S.profile.u18=1;__d.go('today')}",'s'),('diet 17',"()=>__d.go('diet','plans')",'s'),('me 17',"()=>{__d.go('more');__d.lazyAll()}",'s'),
 ('coach list',"()=>{const S=__d.S;S.profile.age=30;S.profile.u18=0;("+CL_+")();__d.lazyAll()}",'s'),('coach client',"()=>{("+CL_+")();__d.A.csel({v:'k0'});__d.lazyAll()}",'s'),('coach client empty',"()=>{const b=__big;window.__big={...b,log:{},eat:{},steps:{},weights:[],sessions:[],plans:[]};("+CL_+")();window.__big=b;__d.A.csel({v:'k0'})}",'s'),('coach list empty',"()=>{__d.A.csel({v:''})}",'s'),('coach plan',"()=>{("+CL_+")();__d.A.csel({v:'k0'});document.querySelectorAll('.cl details').forEach(x=>x.open=true)}",'x'),('coach plans',"()=>{("+CL_+")();__d.cops('all');__d.A.csel({v:'k0'});__d.lazyAll();}",'s'),('coach plans none',"()=>{("+CL_+")();__d.cops([]);__d.A.csel({v:'k0'});__d.lazyAll();}",'s'),('coach plans error',"()=>{("+CL_+")();__d.cops(null);__d.A.csel({v:'k0'});__d.lazyAll();}",'s'),('coach plans off',"()=>{("+CL_+")();__d.cops('off');__d.A.csel({v:'k0'});__d.lazyAll();}",'s'),('sheet coach add',"()=>{("+CL_+")();__d.cops('all');__d.A.csel({v:'k0'});__d.lazyAll();__d.A.coadd()}",'m'),('sheet coach workout',"()=>{("+CL_+")();__d.cops('all');__d.A.csel({v:'k0'});__d.lazyAll();__d.A.coed({v:'w1'})}",'m'),('sheet coach meals',"()=>{("+CL_+")();__d.cops('all');__d.A.csel({v:'k0'});__d.lazyAll();__d.A.coed({v:'m2'})}",'m'),('coach plans back',"()=>{__d.cocut();__d.A.mclose();__d.cops(undefined)}",'-'),('train from coach',"()=>{__d.user('client');__d.cotag(1);__d.go('train','workout')}",'s'),('train program from coach',"()=>__d.go('train','program')",'s'),('diet from coach',"()=>__d.go('diet','plans')",'s'),('from coach back',"()=>{__d.cotag(0);__d.user('coach',{coach_id:null})}",'-'),('me coach',"()=>{__d.go('more');__d.lazyAll()}",'s'),
 ('timer over the sync line off',"()=>{const d=__d;d.user('client');"+START.replace('const d=__d;','')+"d.A.fmexit();d.startTimer(150);d.A.thide();d.net('off');d.toast('Weights set to 102.5 kg',()=>{})}",'x'),
 ('timer over the sync line retry',"()=>{const d=__d;d.user('client');"+START.replace('const d=__d;','')+"d.A.fmexit();d.startTimer(150);d.A.thide();d.net('retry');d.toast('Weights set to 102.5 kg',()=>{})}",'x'),
 ('timer over the sync line in',"()=>{const d=__d;d.user('client');"+START.replace('const d=__d;','')+"d.A.fmexit();d.startTimer(150);d.A.thide();d.net('in');d.toast('Weights set to 102.5 kg',()=>{})}",'x'),
 ('message',"()=>{const d=__d;d.user('client');"+START.replace('const d=__d;','')+"d.A.fmexit();d.startTimer(150);d.A.thide();d.toast('Weights set to 102.5 kg',()=>{})}",'x'),
]
# ---------- what is wrong on the screen now ----------
AUDIT=r"""([kind,scale])=>{const R=[],W=innerWidth,H=innerHeight,add=(k,e,t)=>R.push([k,sig(e),t||'']),q=(s,r=document)=>[...r.querySelectorAll(s)];
 const sig=e=>{if(!e)return '';const n=x=>x.tagName.toLowerCase()+(x.id?'#'+x.id:'')+[...x.classList].filter(c=>!/^(en|new|on|up|in|go|rv|lit|down|show)$/.test(c)).slice(0,3).map(c=>'.'+c).join('')+(x.dataset.a?`[${x.dataset.a}]`:'');const p=e.parentElement;return (p&&p.id!=='app'?n(p)+'>':'')+n(e)};
 const vis=e=>{if(!e.getClientRects().length)return false;for(let x=e;x&&x!==document.body;x=x.parentElement){const c=getComputedStyle(x);if(c.visibility==='hidden'||+c.opacity<.02||x.hidden||x.getAttribute('aria-hidden')==='true'&&x.classList.contains('sk'))return false}return true};
 const modal=q('#modal:not([hidden])')[0],rt=q('#rt:not([hidden])')[0],fm=q('#fm:not([hidden])')[0],top=modal||rt||fm||document.querySelector('#app'),scr=document.querySelector('#scr');
 const clip=(e,r)=>{let l=Math.max(0,r.left),t=Math.max(0,r.top),R=Math.min(W,r.right),b=Math.min(H,r.bottom);for(let x=e.parentElement;x&&x!==document.body;x=x.parentElement){const c=getComputedStyle(x);if(c.overflowX==='visible'&&c.overflowY==='visible')continue;const q=x.getBoundingClientRect();l=Math.max(l,q.left);t=Math.max(t,q.top);R=Math.min(R,q.right);b=Math.min(b,q.bottom)}return {left:l,top:t,right:R,bottom:b,width:R-l,height:b-t}},pin=e=>e.closest('.top,nav,.sbar,#btt,.wzd,.wzt');
 const box=e=>e.getBoundingClientRect(),clipped=(e,x,ax)=>getComputedStyle(x)[ax==='x'?'overflowX':'overflowY'];
 // 1. sideways
 if(document.documentElement.scrollWidth>W+1)add('sideways',document.documentElement,document.documentElement.scrollWidth-W+' px');
 if(top.id==='app'&&scr.scrollWidth>scr.clientWidth+1){const b=q('*',top).filter(e=>vis(e)&&(box(e).right>W+1||box(e).left<-1)&&!q('.chips,.phg').some(c=>c.contains(e))).pop();add('sideways',b||scr,scr.scrollWidth-scr.clientWidth+' px')}
 for(const e of q('*',top)){const c=getComputedStyle(e);if(c.overflowY==='auto'&&c.overflowX==='auto'&&e.scrollWidth>e.clientWidth+1&&!e.matches('.chips')&&vis(e))add('sideways',e,'inner '+(e.scrollWidth-e.clientWidth)+' px')}
 // 2. text cut or outside its box; 3. texts on each other
 const T=[],tw=document.createTreeWalker(top,4);let n;while(n=tw.nextNode()){const t=n.nodeValue.trim(),p=n.parentElement;if(!t||p.closest('script,style,svg,option,select')||!vis(p))continue;const r=document.createRange();r.selectNodeContents(n);const L=[...r.getClientRects()].filter(x=>x.width>1&&x.height>1);if(!L.length)continue;
  if(p.closest('.toast'))continue;
  let hid=false;const cs=getComputedStyle(p),sr=p.closest('[style*="clip"],.cl table.stk thead');if(sr)continue;
  for(const x of L){const g=x.height*.22,y0=x.top+g,y1=x.bottom-g;
   if((x.right>W+1||x.left<-1)&&!p.closest('.chips')){add('text outside the screen',p,t.slice(0,40));hid=true}
   for(let e=p;e&&e!==document.body&&!hid;e=e.parentElement){const c=getComputedStyle(e),b=box(e);if(c.display==='inline')continue;const ox=c.overflowX,oy=c.overflowY,scx=ox==='auto'||ox==='scroll',scy=oy==='auto'||oy==='scroll';
     const bx=x.left<b.left-1.5||x.right>b.right+1.5,by=y0<b.top-1||y1>b.bottom+1;
     if((ox==='hidden'||ox==='clip')&&bx&&!scx){add('text cut',p,t.slice(0,40));hid=true}else if((oy==='hidden'||oy==='clip')&&by){add('text cut',p,t.slice(0,40));hid=true}
     else if(e.matches('button,.card,.tag,.stat,.chk,.gw,.toast,label.phup')&&(bx||by)&&!scx&&!scy){add('text outside its box',p,t.slice(0,40)+' <- '+sig(e));hid=true}
     if(scx||scy)break}}
  if(cs.textOverflow==='ellipsis'&&p.scrollWidth>p.clientWidth+1)add('text cut',p,'ellipsis '+t.slice(0,40));
  if(cs.webkitLineClamp!=='none'&&p.scrollHeight>p.clientHeight+2)add('text cut',p,'lines '+t.slice(0,40));
  if(!hid&&T.length<1500)for(const x of L){const v=clip(p,{left:x.left+1,top:x.top+x.height*.24,right:x.right-1,bottom:x.bottom-x.height*.24});if(v.width>0&&v.height>0)T.push([v.left,v.top,v.right,v.bottom,p,t])}}
 T.sort((a,b)=>a[1]-b[1]);for(let i=0;i<T.length;i++)for(let j=i+1;j<T.length&&T[j][1]<T[i][3];j++){const a=T[i],b=T[j];if(a[4]===b[4]||!pin(a[4])!==!pin(b[4]))continue;if(Math.min(a[2],b[2])-Math.max(a[0],b[0])>1.5&&Math.min(a[3],b[3])-Math.max(a[1],b[1])>1.5)add('texts on each other',a[4],a[5].slice(0,25)+' / '+b[5].slice(0,25)+' '+sig(b[4]))}
 for(const g of q('.gring',top)){if(!vis(g))continue;const b=box(g),R0=b.width/2-4,cx=b.left+b.width/2,cy=b.top+b.height/2;if(Math.abs(b.width-b.height)>1)add('ring is not round',g,Math.round(b.width)+'x'+Math.round(b.height));const w=document.createTreeWalker(g,4);let n;while(n=w.nextNode()){if(!n.nodeValue.trim())continue;const r=document.createRange();r.selectNodeContents(n);for(const x of r.getClientRects()){const h=x.height*.22;for(const X of[x.left,x.right])for(const Y of[x.top+h,x.bottom-h])if(Math.hypot(X-cx,Y-cy)>R0){add('text outside the ring',n.parentElement,n.nodeValue.trim().slice(0,40));break}}}}
 for(const e of q('svg text',top)){if(!vis(e))continue;const b=box(e),c=e.closest('.card,.sheet');if(b.left<-1||b.right>W+1||c&&(b.left<box(c).left-1||b.right>box(c).right+1))add('chart text outside',e,e.textContent)}
 // values, placeholders and choices that do not fit their field
 const cv=(AUDITC.c=AUDITC.c||document.createElement('canvas').getContext('2d'));
 const F=q('input,select,textarea',top).filter(e=>vis(e)&&!/file|checkbox|radio|hidden/.test(e.type));
 for(const e of F){const c=getComputedStyle(e);if(e.tagName==='TEXTAREA'){if(!e.value&&e.scrollHeight>e.clientHeight+1)add('placeholder cut',e,e.placeholder.slice(0,40));continue}if(e.type==='date')continue;const ph=e.tagName!=='SELECT'&&!e.value,t=e.tagName==='SELECT'?(e.selectedOptions[0]||{}).text||'':e.value||e.placeholder||'',f=ph?getComputedStyle(e,'::placeholder'):c;cv.font=`${f.fontWeight} ${f.fontSize} ${f.fontFamily}`;const w=cv.measureText(t).width,r=e.clientWidth-parseFloat(c.paddingLeft)-parseFloat(c.paddingRight)-(e.tagName==='SELECT'?16:0);if(w>r+1.5&&!(ph&&document.documentElement.lang==='zz')/* 40 % longer hints: the field has a name */&&!/^(pn|pname)$/.test(e.dataset.c||'')/* names people type: any length, whole in the heading */)add(ph?'placeholder cut':e.tagName==='SELECT'?'choice cut':'value cut',e,`${t.slice(0,40)} ${Math.round(w)}>${Math.round(r)}`)}
 // 4. tap areas (::before and ::after may make them larger)
 const B=q('button,a[href],summary,label.phup,input,select,textarea,[role=button]',top).filter(e=>vis(e)&&!e.disabled&&e.type!=='file');
 const outer=e=>{const g=e.closest('.gw,label.f,.fld,label');return e.matches('input,select')&&g?[box(e),box(g)]:[box(e)]};
 for(const e of B){let w=0,h=0;for(const r of outer(e)){w=Math.max(w,r.width);h=Math.max(h,r.height)}const Z=['::before','::after'].map(z=>getComputedStyle(e,z)),g=k=>Math.max(...Z.map(a=>a.content!=='none'&&a.position==='absolute'&&parseFloat(a[k])<0?-parseFloat(a[k]):0));w+=g('left')+g('right');h+=g('top')+g('bottom');if(w<43.5||h<43.5){if(e.closest('.cal')&&W<=320&&h>=43.5)continue;add('tap area',e,`${Math.round(w)}x${Math.round(h)} ${(e.textContent||e.getAttribute('aria-label')||'').trim().slice(0,20)}`)}}
 // buttons on each other
 const X=B.filter(e=>!e.matches('input,select,textarea')).map(e=>[e,clip(e,box(e))]).filter(x=>x[1].width>0&&x[1].height>0);for(let i=0;i<X.length;i++)for(let j=i+1;j<X.length;j++){const [a,p]=X[i],[b,s]=X[j];if(a.contains(b)||b.contains(a)||!pin(a)!==!pin(b)||a.closest('.hero')/* the pencil stands in the free corner on purpose */)continue;if(Math.min(p.right,s.right)-Math.max(p.left,s.left)>1.5&&Math.min(p.bottom,s.bottom)-Math.max(p.top,s.top)>1.5)add('buttons on each other',a,sig(b))}
 // 5. fields: size of the letters, name
 for(const e of q('input,select,textarea',top)){if(!vis(e)||/file|hidden/.test(e.type))continue;const c=getComputedStyle(e);if(!/checkbox|radio/.test(e.type)&&parseFloat(c.fontSize)<15.99)add('field letters',e,c.fontSize);const nm=(e.getAttribute('aria-label')||'').trim()||(e.getAttribute('aria-labelledby')||'').split(/\s+/).map(i=>(document.getElementById(i)||{}).textContent||'').join('').trim()||[...(e.labels||[])].map(l=>l.textContent).join('').trim();if(!nm)add('field without a name',e,e.placeholder||'');if(e.type==='number')add('type=number',e)}
 for(const e of B)if(e.matches('button,a,summary')&&!(e.textContent.trim()||e.getAttribute('aria-label')||e.title))add('button without a name',e);
 // 6. what floats at the bottom must not hide a control for good; every control of a sheet can be reached
 const fl=q('nav:not([hidden]),#timer:not([hidden]),#netb:not([hidden]),.toast').filter(e=>vis(e)&&!e.matches('.toast:not(.bt)'));
 if(top.id==='app'){if(document.querySelector('.toast.h')&&document.querySelector('#fm').hidden){document.querySelector('#fm').classList.remove('in');dispatchEvent(new Event('resize'))}/* a message is measured where it really stands */const s0=scr.scrollTop;scr.scrollTo({top:1e6,behavior:'instant'});const y=Math.min(H,...fl.map(e=>box(e).top));const last=B.map(e=>[e,box(e).bottom]).sort((a,b)=>b[1]-a[1])[0];if(last&&last[1]>y+1)add('hidden at the bottom',last[0],Math.round(last[1]-y)+' px under '+fl.map(sig).join(' '));
  const lt=T.length&&q('p,button,span,b',top).filter(vis).map(e=>[e,box(e).bottom]).sort((a,b)=>b[1]-a[1])[0];if(lt&&lt[1]>y+1&&!(last&&last[1]>y+1))add('hidden at the bottom',lt[0],Math.round(lt[1]-y)+' px');scr.scrollTo({top:s0,behavior:'instant'})}
 for(let i=0;i<fl.length;i++)for(let j=i+1;j<fl.length;j++){const a=box(fl[i]),b=box(fl[j]);if(fl[i].contains(fl[j])||fl[j].contains(fl[i]))continue;if(top.id!=='app')continue;if(Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top)>1)add('float on float',fl[i],sig(fl[j]))}
 for(const f of fl)for(const e of q('button,span,b,em',f)){if(!vis(e)||top.id!=='app')continue;if(e.scrollWidth>e.clientWidth+1&&getComputedStyle(e).display!=='inline')add('text cut',e,e.textContent.trim().slice(0,30));const r=box(e);if(r.left<-1||r.right>W+1)add('text outside the screen',e,e.textContent.trim().slice(0,30));{const a=getComputedStyle(e,"::before");if(a.content!=="none"&&parseFloat(a.top)<0)r.height-=parseFloat(a.top)}if(e.matches('button')&&(r.width<43.5||r.height<43.5))add('tap area',e,`${Math.round(r.width)}x${Math.round(r.height)} ${e.textContent.trim().slice(0,20)}`)}
 const nb=q('nav:not([hidden]) button[data-a=tab]:not([hidden])');if(nb.length&&top.id==='app'){for(const e of nb){const r=document.createRange();r.selectNodeContents(e);const x=r.getBoundingClientRect(),b=box(e);if(x.left<b.left-1||x.right>b.right+1)add('menu label cut',e,e.textContent.trim())}const f=parseFloat(getComputedStyle(nb[0]).fontSize);if(f<9)add('menu label small',nb[0],f+' px')}
 if(top.id!=='app'){for(const e of B){const r=box(e);let s=e.parentElement,sc=null;while(s&&s!==top.parentElement){const c=getComputedStyle(s);if(/auto|scroll/.test(c.overflowY)&&s.scrollHeight>s.clientHeight+1){sc=s;break}s=s.parentElement}if(!sc&&(r.bottom>H+1||r.top<-1))add('cannot be reached',e,`${Math.round(r.top)}..${Math.round(r.bottom)} of ${H}`);if(sc&&sc.clientHeight<60)add('cannot be reached',e,'scroll place '+sc.clientHeight+' px high')}
  const sh=top.querySelector('.sheet');if(sh&&(box(sh).top<-1||box(sh).bottom>H+1))add('cannot be reached',sh,Math.round(box(sh).top)+'..'+Math.round(box(sh).bottom))}
 return R}"""
# keyboard: every field (not more than 8) gets the cursor, the lower part of the screen is covered
KEYS=r"""async([K,full])=>{const R=[],q=(s,r=document)=>[...r.querySelectorAll(s)],vis=e=>e.getClientRects().length>0,fr=()=>new Promise(r=>requestAnimationFrame(()=>r()));const modal=q('#modal:not([hidden])')[0],fm=q('#fm:not([hidden])')[0],gate=document.querySelector('#app>.gate,#app>.wz'),top=modal||fm||document.querySelector('#app');
 if(q('#rt:not([hidden])').length)return R;const F=q('input:not([type=date]):not([type=checkbox]):not([type=file]),textarea',top).filter(vis);const L=F.length>8?F.filter((_,i)=>i%Math.ceil(F.length/8)===0):F,Y=innerHeight-K;
 for(const e of L){e.focus({preventScroll:true});await fr();if(modal)__d.sheetFit(K);else if(fm)__d.fmFit(K);else if(gate)__d.gateFit(K);
  if(!modal&&!fm&&!gate){/* what the phone does by itself: brings the field into the free part */const s=document.querySelector('#scr');s.scrollBy({top:e.getBoundingClientRect().bottom-Y+20,behavior:'instant'});/* at the very end of the page the phone moves the whole picture */if(e.getBoundingClientRect().bottom>Y)continue}
  await fr();if(!e.isConnected||!vis(e))continue;const r=e.getBoundingClientRect(),nm=(e.id||e.dataset.c||e.dataset.ed||e.className)+' '+Math.round(r.top)+'..'+Math.round(r.bottom)+' of '+Y;if(r.bottom>Y+1||r.top<-1)R.push(['keyboard over the field',nm,'']);else{const h=document.elementFromPoint(Math.min(innerWidth-2,Math.max(1,r.left+r.width/2)),r.top+r.height/2);if(h&&!h.closest('.toast')/* a message goes away by itself */&&h!==e&&!e.contains(h)&&!h.contains(e)&&!e.closest('.gw,.fld,label')?.contains(h))R.push(['something over the field',nm,h.tagName+'#'+h.id+'.'+h.className])}
  const main=modal?q('button.pri',modal).filter(vis).pop():gate&&gate.matches('.gate')?q('#ggo').filter(vis)[0]:fm?q('.fmgo',fm).filter(vis)[0]:null;if(main){let s=main.parentElement,sc=false;while(s&&s!==document.body){if(/auto|scroll/.test(getComputedStyle(s).overflowY)&&s.scrollHeight>s.clientHeight+1)sc=true;s=s.parentElement}const b=main.getBoundingClientRect();if(b.bottom>Y+1&&!sc)R.push(['keyboard over the main button',main.dataset.a||main.id,Math.round(b.bottom)+' of '+Y])}
  e.blur()}
 if(modal)__d.sheetFit(null);else if(fm)__d.fmFit(0);else if(gate)__d.gateFit(null);return R}"""
# what a screen reader gets: names as the browser itself calculates them (CDP), and states that are only shown by colour
SAY={'button','textbox','searchbox','combobox','listbox','slider','spinbutton','switch','checkbox','radio','tab','link','dialog','alertdialog','progressbar','meter','menuitem','DisclosureTriangle','image','img','grid','tablist','radiogroup'}
def names(cdp,lang,en):
  """controls, rings and sheets without a name, with a name that is only a sign, or with an English one"""
  R=[]
  for n in cdp.send('Accessibility.getFullAXTree')['nodes']:
    role=n.get('role',{}).get('value','')
    if n.get('ignored') or role not in SAY:continue
    nm=str(n.get('name',{}).get('value','')).replace('\u2066','').replace('\u2069','').strip();k=None
    if not nm:k='no name for the screen reader'
    elif not re.search(r'\w',nm):k='name is only a sign'
    elif nm in en:k='name left in English'
    elif re.search('[✓✕✖‹›←→↑↓▲▼⚡]',nm):k='sign inside a name'
    if k:
      try:o=cdp.send('DOM.resolveNode',{'backendNodeId':n['backendDOMNodeId']})['object']['objectId'];e=cdp.send('Runtime.callFunctionOn',{'objectId':o,'returnByValue':True,'functionDeclaration':"function(){const e=this,p=e.parentElement,n=x=>x.tagName.toLowerCase()+(x.id?'#'+x.id:'')+[...x.classList].slice(0,2).map(c=>'.'+c).join('')+(x.dataset&&x.dataset.a?`[${x.dataset.a}]`:'');return (p?n(p)+'>':'')+n(e)}"})['result'].get('value','?')
      except Exception:e='?'
      R.append([k,role+' '+e,nm[:60]])
  return R
STATES=r"""()=>{const R=[],q=s=>[...document.querySelectorAll(s)],vis=e=>e.getClientRects().length>0&&!e.closest('[aria-hidden=true]'),sig=e=>{const n=x=>x.tagName.toLowerCase()+(x.id?'#'+x.id:'')+[...x.classList].slice(0,3).map(c=>'.'+c).join('')+(x.dataset.a?`[${x.dataset.a}]`:'');return (e.parentElement?n(e.parentElement)+'>':'')+n(e)};
 for(const e of q('button.on:not([data-a=xrm]),button.bon'))if(vis(e)&&!['pressed','selected','checked','current','expanded'].some(a=>e.hasAttribute('aria-'+a)))R.push(['chosen only by colour',sig(e),e.textContent.trim().slice(0,30)]);
 const w=document.createTreeWalker(document.body,4);let n;while(n=w.nextNode()){const p=n.parentElement;if(/[✓✔✕✖‹›▲▼▾▸⚡]|^\s*[×←→↑↓]\s*$/.test(n.nodeValue)&&vis(p)&&!p.closest('script,style,textarea'))R.push(['letter used as an icon',sig(p),n.nodeValue.trim().slice(0,30)])}
 for(const e of q('body *'))if(vis(e))for(const z of ['::before','::after']){const c=getComputedStyle(e,z).content;if(/[✓✕×‹›▾▸⚡]/.test(c))R.push(['letter used as an icon',sig(e)+z,c])}
 const m=q('#modal:not([hidden]),#rt:not([hidden]),#fm:not([hidden])').pop();if(m){const d=m.closest('[role=dialog]')||m.querySelector('[role=dialog]');if(!d)R.push(['sheet is not a dialog',sig(m),''])}
 return R}"""
PSEUDO="""()=>{const long=s=>s.split(/(\\{\\w+\\})/).map((p,i)=>i%2?p:p.replace(/[A-Za-z]+/g,w=>{let n=Math.max(w.length>2?1:0,Math.round(w.length*.4)),o='';for(const c of w){o+=c;if(n>0&&/[aeiouy]/i.test(c)){o+=c.toLowerCase();n--}}while(n-->0)o+='n';return o})).join('');window.I18N=window.I18N||{};I18N.zz=I18N_EN.map(long)}"""
def main():
  t0=time.time();d='/tmp/screens_'+str(os.getpid());shutil.copytree(root,d,ignore=shutil.ignore_patterns('.git'));t=open(d+'/index.html').read();assert t.count(MARK)==1;open(d+'/index.html','w').write(t.replace(MARK,HOOK+MARK))
  class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
  s=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=d));threading.Thread(target=s.serve_forever,daemon=True).start();url=f'http://127.0.0.1:{s.server_port}/index.html'
  F=collections.OrderedDict();seen=0;fails=0
  def note(l,name,w,sc,L):
    for k,e,t in L:x=F.setdefault((k,e),{'n':0,'ex':t,'sc':collections.OrderedDict(),'la':set(),'w':set()});x['n']+=1;x['sc'].setdefault(name,0);x['la'].add(l);x['w'].add(f'{w}/{int(sc*100)}')
  if SHOTS:os.makedirs(SHOTS,exist_ok=True)
  try:
    with sync_playwright() as pw:
      b=pw.chromium.launch()
      for l in LANGS:
        en=set()
        c=b.new_context(viewport={'width':390,'height':844},service_workers='block',reduced_motion='reduce',device_scale_factor=1);g=c.new_page();g.errs=[];g.on('pageerror',lambda e:g.errs.append(str(e)));g.set_default_timeout(8000)
        for r in('**/supabase.js*','**/fonts.g*/**','**/openfoodfacts.org/**','**/photo.invalid/**'):g.route(r,lambda r:r.abort())
        g.goto(url);g.wait_for_function('window.__d');g.evaluate("()=>{window.AUDITC={}}")
        if l=='zz':g.evaluate(PSEUDO)
        if l!='en':g.evaluate("l=>new Promise(r=>__d.setLang(l,r))",l)
        cdp=c.new_cdp_session(g)
        if l not in('en','zz'):en=set(g.evaluate("()=>{const T=new Set(I18N_EN.map(t=>__d.trText(t)));return I18N_EN.filter(t=>/[a-z]{3}/i.test(t)&&!T.has(t))}"))
        for name,js,kind in SC:
          if kind!='-' and ONLY and ONLY not in name:continue
          try:
            if kind!='-' and not name.startswith('gate'):g.evaluate("()=>__d.plain()")
            g.set_viewport_size({'width':WID[0],'height':HT.get(WID[0],844)});g.evaluate("s=>__d.textScale(s)",SCL[0]);g.evaluate(js)
          except Exception as e:fails+=1;print('SCENE FAILED',l,name,str(e)[:200]);continue
          if kind=='-':continue
          g.wait_for_timeout(120 if kind!='m' else 200)
          for sc in SCL:
            g.evaluate("s=>{__d.textScale(s);__d.fitNav()}",sc)
            for w in WID if arg or 'all' in opt or 'widths' in opt or l not in('hu','el','fa','th') else (320,390):# the short run: these only at two widths
              g.set_viewport_size({'width':w,'height':HT.get(w,844)})
              try:
                g.evaluate("async r=>{__d.mc();if(r)__d.render();__d.lazyAll();const f=()=>new Promise(r=>requestAnimationFrame(r));await f();await f()}",kind=='s');note(l,name,w,sc,g.evaluate(AUDIT,[kind,sc]));seen+=1
                if sc==SCL[-1] and w==(WID if arg or 'all' in opt or 'widths' in opt or l not in('hu','el','fa','th') else (320,390))[-1]:note(l,name,w,sc,g.evaluate(STATES)+names(cdp,l,en))
                if (w,sc) in((WID[0],SCL[-1]),(WID[-1],SCL[0])):note(l,name,w,sc,[(a,x.split(' ')[0] or '?',x+' '+y) for a,x,y in g.evaluate(KEYS,[260 if w<360 else 336,0])])
                if SHOTS and w==WID[0] and sc==SCL[-1]:g.screenshot(path=f"{SHOTS}/{l}_{name.replace(' ','_')}.png")
              except Exception as e:fails+=1;print('AUDIT FAILED',l,name,w,sc,str(e)[:300])
        if g.errs:fails+=1;print('PAGE ERRORS',l,list(dict.fromkeys(g.errs))[:5])
        c.close();print(f'{l}: {seen} views, {time.time()-t0:.0f} s',flush=True)
  finally:s.shutdown();shutil.rmtree(d,ignore_errors=True)
  for (k,e),x in sorted(F.items(),key=lambda z:(z[0][0],-z[1]['n'])):print(f"{k} | {e} | {x['n']}x | {', '.join(list(x['sc'])[:4])} | {' '.join(sorted(x['la']))} | {' '.join(sorted(x['w']))} | {x['ex']}")
  f=fast();print(f'views {seen}, kinds of problems {len(F)}, scenes that did not open {fails}, texts {f}, {time.time()-t0:.0f} s');return bool(F or fails or f)
if __name__=='__main__':sys.exit(main())
