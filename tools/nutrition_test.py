"""Calories and macros (v91): one formula, the same every day, steps add nothing. Runs the real page without a server.
Usage: python3 tools/nutrition_test.py [folder of the version before]   (with it: data saved by that version stays as it was)
Needs: pip install playwright && python3 -m playwright install chromium"""
import sys,os,re,json,math,shutil,subprocess,time,socket
from playwright.sync_api import sync_playwright
root=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));old=sys.argv[1] if len(sys.argv)>1 else None
sys.path.insert(0,root+'/tools');from answers import ANS,FULL
HOOK="window.__d={get S(){return S},get ALL(){return ALL},set ALL(v){ALL=v;S=ALL.p[ALL.cur]},get W(){return W},A,C,V,render,go,today,save,setLang,trText,genPlan,calcTargets,dayTarget,progTemplates,wInit,textScale,withS,clientSummary,coachDetail,macros};\n"
MARK="document.addEventListener('click',e=>{if(e.target.id==='modal')"
def serve(src,name):
  d='/tmp/nuttest_'+str(os.getpid())+name;shutil.rmtree(d,ignore_errors=True);shutil.copytree(src,d,ignore=shutil.ignore_patterns('.git'));os.system('chmod -R u+w '+d)
  t=open(d+'/index.html').read();assert t.count(MARK)==1;h=HOOK if name=='new' else "window.__d={get S(){return S},get ALL(){return ALL},A,go,today,save,genPlan,calcTargets,progTemplates};\n"
  open(d+'/index.html','w').write(t.replace(MARK,h+MARK))
  s=socket.socket();s.bind(('127.0.0.1',0));port=s.getsockname()[1];s.close()
  p=subprocess.Popen([sys.executable,'-m','http.server',str(port),'--bind','127.0.0.1','-d',d],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(.8);return p,f'http://127.0.0.1:{port}/index.html'
ok=bad=0
def T(name,x,info=''):
  global ok,bad
  if x: ok+=1
  else: bad+=1;print('FAIL',name,str(info)[:400])
def page(b,url,w=390,h=844):
  c=b.new_context(viewport={'width':w,'height':h},service_workers='block');g=c.new_page();g.errs=[];g.on('pageerror',lambda e:g.errs.append(str(e)))
  for r in('**/supabase.js*','**/fonts.g*/**','**/openfoodfacts.org/**'):g.route(r,lambda r:r.abort())
  g.goto(url);g.wait_for_function('window.__d');g.wait_for_timeout(150);return g
# ---- the rules once more, written on their own from the owner's decisions (not from planner.js)
def bmr(p):
  if p.get('bf'):return 370+21.6*p['weight']*(1-p['bf']/100)
  return 10*p['weight']+6.25*p['height']-5*p['age']+(5 if p['sex']=='m' else -161)
def floor(p):return math.ceil(max(1500 if p['sex']=='m' else 1200,math.floor(bmr(p)+.5))/10)*10
def calc(p):
  w,h=p['weight'],p['height'];keep=p.get('tdee') or bmr(p)*p['act'];per={'lose':-.005*w*1100,'lose_s':-.004*w*1100,'tone':-min(200,.05*keep),'keep':0,'gain_s':min(200,max(100,2*w)),'gain':min(450,max(200,3.75*w))}
  g=[per[x] for x in p['goals'] if x in per];d=max(sum(g)/len(g) if g else 0,-.25*keep);k=math.floor((keep+d)/10+.5)*10;k=max(floor(p),k+(10 if k<keep-5.5*w else 0)) # rounding never makes it faster than 0.5 % a week
  r=1.8 if d>=0 else 2.2 if 'lose' in p['goals'] else 2.0
  if 'vgn' in p['diet']:r=min(2.4,r*1.1)
  P=min(p['pk'],2.4)*w if p.get('pk') else min(r*w,h) if w/(h/100)**2>27 else r*w
  least=max(.2*k,4.5*w);tr=p['train'];carb=0 if 'none' in tr else (5 if tr==['cardio'] else 4 if 'cardio' in tr else 3)*w
  if 'lc' in p['diet']:F=max(least,.8*k-P*4)
  else:
    F=max(least,min(.35*k,max(.25*k,5.4*w)))
    if (k-P*4-F)/4<carb:F=least
  P=min(P,(k-F)/4) # only a high typed number can need this
  return {'kcal':k,'p':P,'f':F/9,'c':max(0,(k-P*4-F)/4)}
def P(sex,age,height,weight,act,goals,train,diet=('all',),**x):return dict(sex=sex,age=age,height=height,weight=weight,act=act,goals=goals.split(),train=train.split(),diet=list(diet),**x)
CASES=[P('m',30,180,80,1.465,'keep','gym'),P('m',30,180,80,1.465,'keep','none'),P('m',30,180,80,1.465,'keep','cardio'),P('m',30,180,80,1.465,'keep','gym cardio'),
 P('m',25,182,70,1.55,'gain','gym'),P('m',25,182,70,1.55,'gain_s','gym'),P('m',40,178,86,1.375,'lose','gym'),P('m',40,178,84,1.375,'lose_s','gym'),P('m',40,178,82,1.375,'tone','gym'),
 P('f',28,165,60,1.375,'keep','gym'),P('f',28,165,60,1.2,'lose','none'),P('f',28,165,62,1.55,'lose_s','cardio'),P('f',45,160,66,1.375,'tone','gym'),P('f',22,170,55,1.725,'gain','gym cardio'),
 P('m',30,180,130,1.375,'lose','gym'),P('f',50,158,105,1.2,'lose','none'),P('m',35,175,95,1.465,'keep','none'),P('m',30,180,75,1.465,'keep','gym',('vgn',)),P('f',30,165,60,1.465,'lose','gym',('vgn',)),
 P('m',30,180,80,1.465,'lose_s','cardio',('vgn',)),P('m',30,180,85,1.465,'lose','gym',('lc',)),P('m',33,184,88,1.465,'lose','gym',bf=18),P('f',33,168,64,1.465,'keep','gym',bf=27),P('m',30,180,80,1.465,'keep','gym',pk=1.5),
 P('m',30,180,80,1.465,'keep','gym',pk=3),P('m',30,180,80,1.465,'lose','gym',tdee=2300),P('f',95,150,42,1.2,'lose','none'),P('m',18,190,72,1.9,'gain strong','gym cardio'),P('f',100,150,150,1.2,'lose','none',pk=2.4),P('m',60,170,72,1.2,'lose gain','gym'),
 P('m',30,180,80,1.465,'keep','gym',extra=600),P('f',70,155,58,1.2,'health','none',('vgn','gf'))]
USER_="""q=>{const d=__d,S=d.S,p=S.profile;let k=7;Math.random=()=>(k=(k*16807)%2147483647)/2147483647;Object.assign(p,{sex:'m',age:30,height:182,weight:84,act:1.2,goals:['lose'],goal:-.15,train:['gym'],cardio:[],diet:['all'],meals:4,lvl:'exp',amNo:2,hcon:{v:1,at:'2026-12-01T10:00:00.000Z',on:true}},q||{});
 S.name='T';S.onb=true;S.program='ul';S.templates=d.progTemplates('ul');S.templates.forEach((t,i)=>t.id='t'+i);S.weights=[{date:d.today(),kg:p.weight}];S.targets=d.calcTargets(p);S.plans=[d.genPlan('train',4,['all']),d.genPlan('rest',4,['all'])];S.plans.forEach((x,i)=>x.id='p'+i);
 S.log={};S.sessions=[];d.save();d.go('today')}"""
OLDT={'train':{'kcal':2310,'p':185,'c':268,'f':55},'rest':{'kcal':2060,'p':180,'c':206,'f':57}}
nc=lambda s:re.sub(r'(?<=\d),(?=\d{3}(?!\d))','',s)# "2,310" -> "2310"
txt=lambda g:nc(g.evaluate("()=>document.querySelector('#app').innerText"))
def tab(g,a,b=None):
  g.evaluate("([a,b])=>__d.go(a,b||undefined)",[a,b]);g.wait_for_timeout(80)
  if a=='more':g.wait_for_function("()=>document.querySelector('#app>.pf:not(.sk)')&&!document.querySelector('#app [data-me]')");g.wait_for_timeout(120)
def type_(g,sel,v):g.click(sel);g.fill(sel,'');g.type(sel,v)
def leave(g):g.evaluate("()=>document.activeElement.blur()");g.wait_for_timeout(60)
srv=[]
try:
 with sync_playwright() as pw:
  b=pw.chromium.launch();s,url=serve(root,'new');srv.append(s);g=page(b,url)
  # 1. the table
  for i,p in enumerate(CASES):
    n='case %d %s'%(i+1,json.dumps(p));t=g.evaluate("p=>IB_PLAN.targets(p)",p);w=calc(p);r=t['rest'];e=r['p']*4+r['c']*4+r['f']*9
    T(n+' numbers',r['kcal']==w['kcal'] and all(abs(r[k]-w[k])<=(2.2 if k=='c' else .51) for k in 'pfc'),(r,w))
    T(n+' training = rest',t['train']==r and t['train'] is not None);T(n+' floor, no minus',r['kcal']>=max(floor(p),1200 if p['sex']=='f' else 1500) and min(r['p'],r['c'],r['f'])>=0,r);T(n+' adds up',abs(e-r['kcal'])<=6,(e,r))
    if os.environ.get('SHOW'):print(json.dumps(p),r)
  T('floor is the same in the field',all(g.evaluate("p=>IB_PLAN.kcalFloor(p)",p)==floor(p) for p in CASES))
  # not enough room: carbs give way first, fat keeps its minimum, nothing is negative
  r=g.evaluate("p=>IB_PLAN.targets(p).rest",P('f',100,150,150,1.2,'lose','none',pk=2.4));T('no room: carbs first',r['c']<=1 and r['f']>=74 and r['p']*4+r['f']*9<=r['kcal']+6,r)
  mn=g.evaluate("""()=>{let bad=[],n=0;for(const sex of ['m','f'])for(const age of [18,40,70,100])for(const height of [140,165,200])for(const weight of [35,60,90,140,250])for(const act of [1.2,1.9])for(const goals of [['lose'],['tone'],['gain']])for(const train of [['none'],['gym'],['cardio']])for(const diet of [['all'],['vgn'],['lc'],['vgn','lc']])for(const x of [{},{pk:2.4},{bf:55},{tdee:900}]){const p=Object.assign({sex,age,height,weight,act,goals,train,diet},x),t=IB_PLAN.targets(p),r=t.rest;n++;if(!(r.kcal>=IB_PLAN.kcalFloor(p)&&r.p>0&&r.c>=0&&r.f>0&&r.p<=2.4*weight+1&&Math.abs(r.p*4+r.c*4+r.f*9-r.kcal)<=6&&JSON.stringify(t.train)===JSON.stringify(r)))bad.push([p,r])}return [n,bad.length,bad[0]]}""")
  T('%d odd people: never negative, never under the floor, adds up'%mn[0],mn[1]==0,mn)
  # 2. steps never change anything, tracking stays
  g.evaluate(USER_,None);k=[]
  for st in(0,20000):
    g.evaluate("n=>{const d=__d;d.S.log={};d.S.steps={[d.today()]:n};d.save()}",st);tab(g,'today');x=txt(g);g.evaluate("()=>{const d=__d;d.S.log={};d.S.eat={};d.A.useplan({v:d.S.plans[0].id});MEALS.many(d.S,MEALS.list(d.S,d.today()).map(m=>m.id),{today:d.today()})}")
    k.append([g.evaluate("()=>JSON.stringify([__d.dayTarget(__d.today()),__d.S.log[__d.today()].items.map(x=>x.g)])"),re.search(r'Target.*|Daily targets\s+.*',x).group(0)]);T(f'steps {st}: nothing about calories from steps','from steps' not in x and 'extra' not in x.lower(),x);T(f'steps {st}: shown','Steps today' in x and (st==0 or '20000' in x),x)
  T('0 and 20,000 steps: same target, same grams',k[0]==k[1],k);T('grams as in the plan',g.evaluate("()=>JSON.stringify(__d.S.log[__d.today()].items.map(x=>x.g))===JSON.stringify(__d.S.plans[0].meals.flatMap(m=>m.items).map(x=>x.g))"))
  tab(g,'more');x=txt(g);T('Me: no extra calories field',g.query_selector('[data-k=extra]') is None and 'Extra kcal' not in x);T('Me: step goal stays',g.query_selector('[data-k=stepGoal]') is not None)
  g.evaluate("()=>{const d=__d;d.wInit(true);d.W.step='move';d.render()}");x=txt(g);T('setup: no step or training calories','extra calories' not in x and 'Counts as about' not in x and 'Daily activity' in x,x);g.evaluate("()=>{const d=__d;d.W.O=null;d.W.edit=false;d.render()}")
  # 3. one number a day; both keys stay
  tab(g,'diet','plans');x=txt(g);T('Diet: one target, no second kcal',len(re.findall(r'\d+ \+ \d+ kcal',x))==0 and re.search(r'Target \d+ kcal',x) and 'New calculation' not in x,x)
  tab(g,'more');T('Me: one set of fields',len(g.query_selector_all('[data-c=tg]'))==4)
  # 4. typed targets
  lo=g.evaluate("()=>IB_PLAN.kcalFloor(__d.S.profile)");was=g.evaluate("()=>__d.S.targets.rest.kcal");i='#app [data-c=tg][data-k=kcal]';S=lambda:g.evaluate("()=>[__d.S.targets.train.kcal,__d.S.targets.rest.kcal]")
  type_(g,i,'900');T('typing under the floor: not saved, no message',S()==[was,was] and g.inner_text('#tgn')=='',S());leave(g);T('left: the lowest is taken and explained',S()==[lo,lo] and g.input_value(i)==str(lo) and 'lowest target' in g.inner_text('#tgn') and f'{lo:,}' in g.inner_text('#tgn'),(S(),g.inner_text('#tgn')))
  type_(g,i,'2500');T('typing a good number is saved at once',S()==[2500,2500],S());leave(g);T('and the message goes away',g.inner_text('#tgn')=='')
  g.click(i);g.fill(i,'');leave(g);T('emptied: the earlier number comes back',S()==[2500,2500] and g.input_value(i)=='2500',S())
  type_(g,'#app [data-c=tg][data-k=p]','160');leave(g);T('protein by hand, both days',g.evaluate("()=>[__d.S.targets.train.p,__d.S.targets.rest.p]")==[160,160])
  tab(g,'diet','plans');T('by hand: Diet stays quiet','New calculation' not in txt(g));tab(g,'more');T('by hand: Me offers the calculation','New calculation available' in txt(g))
  g.evaluate("()=>{const d=__d;d.S.targets.rest.kcal=d.S.targets.train.kcal=1000;d.save();d.go('today')}");tab(g,'more');g.click(i);g.fill(i,'');leave(g);T('an old number under the floor stays until it is changed',S()==[1000,1000],S())
  type_(g,'#app [data-k=pk]','3');leave(g);T('typed g/kg stays, the limit is explained',g.evaluate("()=>__d.S.profile.pk")==3 and '2.4' in g.inner_text('#pkn'));type_(g,'#app [data-k=pk]','2');leave(g);T('2 g/kg needs no note',g.inner_text('#pkn')=='')
  T('no errors',not g.errs,g.errs)
  # 5. people from before: nothing changes by itself
  g=page(b,url);g.evaluate(USER_,{'extra':300});g.evaluate("t=>{const d=__d;d.S.targets=t;d.S.steps={[d.today()]:20000};d.save()}",OLDT);SN="()=>JSON.stringify([__d.S.targets,__d.S.profile,__d.S.plans,__d.S.log,__d.S.steps])";a=g.evaluate(SN)
  g.reload();g.wait_for_function('window.__d')
  for z in(('today',),('diet','plans'),('diet','log'),('body',),('more',)):tab(g,*z)
  T('old targets, extra, plans and steps untouched after every screen',g.evaluate(SN)==a);T('today shows the saved ones',g.evaluate("()=>[2310,2060].includes(__d.dayTarget(__d.today()).kcal)"))
  T('Me: old different days both visible',len(g.query_selector_all('[data-c=tg]'))==8);n=g.evaluate("()=>__d.calcTargets(__d.S.profile)");T('extra is not used',n==g.evaluate("()=>__d.calcTargets(Object.assign({},__d.S.profile,{extra:null}))"))
  tab(g,'diet','plans');x=txt(g);T('Diet: calm note','New calculation available' in x and '2310 / 2060 kcal' in x and f"{n['rest']['kcal']} kcal" in x,x);T('Diet: only one blue button',len(g.query_selector_all('#app .pri'))==1)
  g.click('[data-key=tnew] [data-a=calc]');g.wait_for_timeout(150);T('recalculated, both days equal',g.evaluate("()=>__d.S.targets")==n and n['train']==n['rest']);T('the note is gone','New calculation' not in txt(g))
  T('only the targets changed',json.loads(g.evaluate(SN))[1:]==json.loads(a)[1:]);g.evaluate("()=>{__d.S.log={x:1};__d.S.log={}}");g.click('.toast [data-a=undo]');g.wait_for_timeout(150);T('Undo brings the old ones back',g.evaluate(SN)==a)
  g.evaluate("()=>__d.A.tdeeon({v:'2400'})");T('real maintenance is used',g.evaluate("()=>__d.S.profile.tdee===2400&&__d.S.targets.rest.kcal<2400"));g.click('.toast [data-a=undo]');g.wait_for_timeout(100);T('real maintenance: Undo',json.loads(g.evaluate(SN))[0]==OLDT and not g.evaluate("()=>__d.S.profile.tdee"))
  g.evaluate("()=>{const d=__d;d.S.targets=d.calcTargets(d.S.profile);d.S.profile.weight+=1;d.save();d.go('diet','plans')}");T('one kilo more: no note yet','New calculation' not in txt(g));g.evaluate("()=>{__d.S.profile.weight+=5;__d.render()}");T('six kilos more: note','New calculation' in txt(g))
  # typed and old targets are never replaced on the way (Diet choices, Edit goals)
  E="c=>{"+ANS+"const d=__d;d.A.editgoals();ANS(d,c);d.A.onbsave()}"
  for nm,ty in(('typed',1),('old',0)):
    g=page(b,url);g.evaluate(USER_,{});g.evaluate("([t,h])=>{const d=__d;d.S.targets=t;if(h)d.S.profile.tgh=1;d.save();d.go('diet','plans')}",[OLDT,ty]);TG="()=>__d.S.targets"
    g.evaluate("()=>{__d.A.gdiet({v:'lc'});__d.A.gdiet({v:'lc'});__d.A.gdiet({v:'vgn'})}");T(nm+' targets: diet choices leave them',g.evaluate(TG)==OLDT)
    g.evaluate("()=>{__d.A.gdiet({v:'all'})}");g.evaluate(E,{'fav':[]});g.wait_for_timeout(700);T(nm+' targets: Edit goals with only foods changed leaves them',g.evaluate(TG)==OLDT,g.evaluate(TG));g.evaluate("()=>__d.A.mclose&&__d.A.mclose()");g.wait_for_timeout(300)
    g.evaluate("()=>{const d=__d;d.S.profile.goals=['keep'];d.save()}");g.evaluate(E,{'goals':['gain']});g.wait_for_timeout(700);n=g.evaluate("()=>__d.calcTargets(__d.S.profile)");T(nm+' targets: another goal '+('keeps them and offers the new ones' if ty else 'recalculates'),g.evaluate(TG)==(OLDT if ty else n))
    if ty:g.evaluate("()=>__d.A.mclose&&__d.A.mclose()");g.wait_for_timeout(300);tab(g,'diet','plans');T('typed targets: the note is there','New calculation available' in txt(g),txt(g)[:400]);g.evaluate(E,{'goals':['lose']});g.wait_for_timeout(700);T('typed targets: a second change of goals keeps them too',g.evaluate(TG)==OLDT,g.evaluate(TG))
    T(nm+' targets: no errors',not g.errs,g.errs)
  # coach
  x=g.evaluate("t=>{const d=__d,c=JSON.parse(JSON.stringify(d.S));const a=d.coachDetail({id:'c',email:'x',data:c});c.targets=t;return [a,d.coachDetail({id:'c',email:'x',data:c}),d.clientSummary({data:c}).tg.kcal]}",OLDT);x[:2]=map(nc,x[:2]);T('coach: one line when equal','Targets: training' not in x[0] and re.search(r'Target \d+ kcal',x[0]));T('coach: both while they differ','training 2310 kcal' in x[1] and 'rest 2060 kcal' in x[1]);T('coach: no step calories',x[2] in(2310,2060),x[2])
  T('no errors 2',not g.errs,g.errs)
  # 6. data written by the version before
  if old:
    s,u0=serve(old,'old');srv.append(s);o=page(b,u0);o.evaluate(USER_,{'extra':300});o.evaluate("()=>{const d=__d;d.S.steps={[d.today()]:20000};d.A.useplan({v:'p0'});d.save()}");L=o.evaluate("()=>JSON.stringify(localStorage)");K="()=>JSON.stringify([__d.S.targets,__d.S.profile,__d.S.plans,__d.S.log,__d.S.steps,__d.S.templates])";a=o.evaluate(K)
    g=page(b,url);g.evaluate("t=>{localStorage.clear();for(const [k,v] of Object.entries(JSON.parse(t)))localStorage.setItem(k,v)}",L);g.reload();g.wait_for_function('window.__d')
    for z in(('today',),('diet','plans'),('diet','log'),('more',)):tab(g,*z)
    T('update: everything saved before stays',json.loads(g.evaluate(K))==json.loads(a),(json.loads(a)[0],json.loads(g.evaluate(K))[0]));T('update: offers the calculation','New calculation available' in txt(g),txt(g)[-1500:]);T('update: no errors',not g.errs,g.errs)
  b.close()
finally:
  for s in srv:s.kill()
print('ok',ok,'bad',bad);sys.exit(bad>0)
