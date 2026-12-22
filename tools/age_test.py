"""The age rule (accounts from 16, everything generated from 18). Runs the real page without a server.
Usage: python3 tools/age_test.py [folder of the version before]   (with it: people of 18+ see and get exactly the same)
Needs: pip install playwright && python3 -m playwright install chromium"""
import sys,os,re,json,shutil,subprocess,time,socket
from playwright.sync_api import sync_playwright
root=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));old=sys.argv[1] if len(sys.argv)>1 else None
HOOK="window.__d={get S(){return S},get ALL(){return ALL},get W(){return W},A,C,V,render,go,today,save,setLang,trText,genPlan,calcTargets,dayTarget,progTemplates,bgMake,BG,get BG0(){return BG},wInit,textScale,hGet,hSet,keepOf,withS,clientSummary,restore,uid};\n"
MARK="document.addEventListener('click',e=>{if(e.target.id==='modal')"
def serve(src,name):
  d='/tmp/agetest_'+str(os.getpid())+name;shutil.rmtree(d,ignore_errors=True);shutil.copytree(src,d,ignore=shutil.ignore_patterns('.git'));os.system('chmod -R u+w '+d)
  t=open(d+'/index.html').read();assert t.count(MARK)==1;open(d+'/index.html','w').write(t.replace(MARK,HOOK+MARK))
  s=socket.socket();s.bind(('127.0.0.1',0));port=s.getsockname()[1];s.close()
  p=subprocess.Popen([sys.executable,'-m','http.server',str(port),'--bind','127.0.0.1','-d',d],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(.8);return p,f'http://127.0.0.1:{port}/index.html'
ok=bad=0
def T(name,x,info=''):
  global ok,bad
  if x: ok+=1
  else: bad+=1;print('FAIL',name,str(info)[:300])
def page(b,url,w=390,h=844):
  c=b.new_context(viewport={'width':w,'height':h},service_workers='block');g=c.new_page();g.errs=[];g.on('pageerror',lambda e:g.errs.append(str(e)))
  for r in('**/supabase.js*','**/fonts.g*/**','**/openfoodfacts.org/**'):g.route(r,lambda r:r.abort())
  g.goto(url);g.wait_for_function('window.__d');g.wait_for_timeout(150);return g
def setup(g,age,h='180',w='75'):
  g.evaluate("()=>{const d=__d;d.S.onb=false;d.wInit();d.W.step=1;d.render()}");g.wait_for_timeout(80)
  for i,v in(('o_age',age),('o_h',h),('o_w',w)):g.fill('#'+i,v)
  g.click('#wgo');g.wait_for_timeout(260);return g.evaluate("()=>({st:__d.W.step,err:document.querySelector('#werr:not([hidden]) span')?.textContent||''})")
ADULT="""()=>{const d=__d,S=d.S,p=S.profile;let k=7;Math.random=()=>(k=(k*16807)%2147483647)/2147483647;Object.assign(p,{sex:'m',age:30,height:182,weight:84,act:1.55,goals:['lose'],goal:-.15,train:['gym','cardio'],cardio:['Running'],diet:['all'],meals:4,lvl:'exp'});
 S.name='T';S.onb=true;S.program='ul';S.templates=d.progTemplates('ul');S.templates.forEach((t,i)=>t.id='t'+i);S.weights=[{date:d.today(),kg:84}];S.targets=d.calcTargets(p);S.plans=[d.genPlan('train',4,['all']),d.genPlan('rest',4,['all'])];S.plans.forEach((x,i)=>x.id='p'+i);
 S.log={[d.today()]:{items:[{meal:'Lunch',food:S.plans[0].meals[1].items[0].food,g:200}]}};S.sessions=[{id:'s1',date:d.today(),name:'Upper A',tpl:'t0',rest:90,notes:'',ex:[{name:'Bench press',target:'',sets:[{w:'60',r:'8',done:true}]}]}];d.save();d.go('today')}"""
KEEP="()=>{const S=__d.S;return JSON.stringify([S.plans,S.templates,S.log,S.sessions,S.weights,S.targets,S.program])}"
TRY="""()=>{const d=__d,A=d.A,S=d.S,b=document.createElement('button');const e=[];
 for(const [n,f] of [['gen',()=>A.gen()],['regen',()=>A.regen({i:0})],['swapmeal',()=>A.swapmeal({i:0,j:0})],['calc',()=>A.calc()],['tdeeon',()=>A.tdeeon({v:'2600'})],['tdeeoff',()=>A.tdeeoff()],['setprog',()=>A.setprog({v:'ppl'},b)],['bgopen',()=>A.bgopen()],['bggen',()=>A.bggen()],['bguse',()=>A.bguse()],['bgnew',()=>A.bgnew()],['tg',()=>d.C.tg({t:'rest',k:'kcal'},'1500')]])try{f()}catch(x){e.push(n+': '+x.message)}
 A.mclose();return e}"""
SEE="()=>[...document.querySelectorAll('[data-a]')].map(x=>x.dataset.a)"
def gated(g,name):
  T(name+': rule',g.evaluate("()=>!IB_PLAN.genOk(__d.S.profile)"))
  T(name+': planner',g.evaluate("()=>{const p=__d.S.profile,T={kcal:2400,p:150,c:280,f:70},o={age:p.age,u18:p.u18,meals:4,diet:['all']};return IB_PLAN.targets(p)===null&&IB_PLAN.generate(T,o)===null&&IB_PLAN.swapMeal(T,'Lunch',o,[])===null&&__d.genPlan('rest',4)===null&&__d.bgMake(__d.BG).length===0}"))
  T(name+': no target',g.evaluate("()=>__d.dayTarget(__d.today()).kcal===0"))
  k=g.evaluate(KEEP);e=g.evaluate(TRY);T(name+': actions do not fail',not e,e);T(name+': actions change nothing',g.evaluate(KEEP)==k)
  for tab,sub in(('today',''),('diet','plans'),('diet','log'),('train','program'),('train','workout'),('body',''),('more','')):
    g.evaluate("([a,b])=>__d.go(a,b||undefined)",[tab,sub]);g.wait_for_timeout(700 if tab=='more' else 60);a=g.evaluate(SEE)
    T(f'{name}: {tab} {sub} offers nothing generated',not set(a)&{'gen','regen','swapmeal','calc','tdeeon','tdeeoff','setprog','bgopen','toplans','gtype'},a)
    x=g.inner_text('#app');T(f'{name}: {tab} {sub} shows no target',not re.search(r'You can still eat|Under by|Over by|Target \d|of \d+ kcal|/ \d+ ?g|\d / \d+|Daily targets|Fat loss is set',x),x)
    T(f'{name}: {tab} {sub} manual way',{'today':'addfood','diet plans':'addplan','diet log':'addfood','train program':'ownplan','train workout':'ownplan','body':'addw','more':'reset'}[(tab+' '+sub).strip()] in a)
def setage(g,v):
  g.evaluate("()=>__d.go('more')");g.wait_for_timeout(900);i='#app input[data-k=age]';g.click(i);g.fill(i,'');g.type(i,v);g.evaluate("()=>document.activeElement.blur()");g.wait_for_timeout(200)
srv=[]
try:
 with sync_playwright() as pw:
  b=pw.chromium.launch();s,url=serve(root,'new');srv.append(s)
  g=page(b,url)
  want={'':'none','0':'none','-5':'none','300':'none','101':'none','abc':'none',' ':'none','1':'low','15':'low','15.9':'low','16':'teen','17':'teen','17.9':'teen','18':'ok','100':'ok'}
  for v,r in want.items():T(f'ageState {v!r}',g.evaluate("v=>IB_PLAN.ageState(v)",v)==r)
  for v in(None,0,15,16,17,300):T(f'planner {v}',g.evaluate("v=>IB_PLAN.targets({age:v,weight:70,height:175})===null",v))
  T('planner without an age',g.evaluate("()=>IB_PLAN.targets({weight:70})===null&&IB_PLAN.generate({kcal:2000,p:100,c:250,f:60},{meals:4,diet:['all']})===null"))
  for v in(18,30,100):T(f'planner {v}',g.evaluate("v=>IB_PLAN.targets({age:v,weight:70,height:175,goals:['keep']}).rest.kcal>1000",v))
  # first setup
  for v,e in(('','Fill in age'),('0','Enter your age'),('300','Enter your age'),('15','16 and older')):r=setup(g,v);T(f'setup {v!r} stays',r['st']==1 and e in r['err'],r)
  for v in('16','17'):
    g=page(b,url);r=setup(g,v);T(f'setup {v} goes on',r=={'st':4,'err':''},r);x=g.inner_text('#app');T(f'setup {v} explains','you keep your own log' in x and '2/2' in x and 'start at 18' in x,x)
    a=g.evaluate("()=>[...document.querySelectorAll('[data-a=wtog],[data-a=wpick]')].map(x=>x.dataset.k)");T(f'setup {v} asks only what they train',set(a)=={'train'},a)
    g.click('[data-v=gym][data-k=train]');g.wait_for_timeout(100);g.click('#wgo');g.wait_for_timeout(400)
    T(f'setup {v} done',g.evaluate("()=>{const S=__d.S;return S.onb&&S.profile.u18===1&&!S.templates.length&&!S.plans.length&&S.targets.rest.kcal===0&&S.profile.goals.join()==='keep'}"));gated(g,'new '+v);T(f'{v} no errors',not g.errs,g.errs)
    # by hand: a workout day, a meal plan, food, weight
    g.evaluate("()=>{const d=__d;d.go('diet','plans');d.A.addplan();d.S.plans[0].meals[0].items.push({food:'banana',g:120});d.save();d.render()}");T(f'{v} own meal plan',g.evaluate("()=>__d.S.plans.length===1&&!!document.querySelector('.meal')"))
    g.evaluate("()=>{const d=__d;d.A.mclose();d.A.useplan({v:d.S.plans[0].id});d.go('today')}");T(f'{v} log from own plan',g.evaluate("()=>__d.S.log[__d.today()].items.length===1"));T(f'{v} own numbers stay as typed',g.evaluate("()=>__d.S.log[__d.today()].items[0].g===120"))
  g=page(b,url);r=setup(g,'18');T('setup 18 as before',r=={'st':2,'err':''},r)
  # an old draft of someone under 18, left at the last step
  g.evaluate("()=>{const d=__d;d.S.onb=false;d.wInit();Object.assign(d.W.O,{age:'17',height:'170',weight:'60',train:['gym'],goals:['lose']});d.W.step=5;localStorage.setItem('ironbook.setup',JSON.stringify({['p:'+d.ALL.cur]:{step:5,O:d.W.O}}))}");g.reload();g.wait_for_function('window.__d');T('old draft 17 → training step',g.evaluate("()=>{__d.wInit();return __d.W.step}")==4)
  # an adult lowers the age in Me, offline
  g=page(b,url);g.evaluate(ADULT);k=g.evaluate(KEEP);T('adult can generate',g.evaluate("()=>IB_PLAN.genOk(__d.S.profile)"));g.evaluate("()=>__d.go('more')");g.wait_for_timeout(900);g.context.set_offline(True)
  i='#app input[data-k=age]';g.click(i);g.fill(i,'');g.type(i,'1');T('half-typed age does not count',g.evaluate("()=>__d.S.profile.age")==30);g.type(i,'7');T('17 while typing does not count yet',g.evaluate("()=>__d.S.profile.age")==30);g.evaluate("()=>document.activeElement.blur()");g.wait_for_timeout(150)
  T('lowered offline: at once',g.evaluate("()=>__d.S.profile.age===17&&__d.S.profile.u18===1&&!IB_PLAN.genOk(__d.S.profile)"));T('says so','Plans and targets are off' in g.inner_text('body'));gated(g,'lowered');T('lowered: plans, targets data and history stay',g.evaluate(KEEP)==k)
  g.evaluate("()=>{const d=__d;d.go('diet','plans');d.A.openplan({v:'p0'})}");x=g.inner_text('#app');T('lowered: the old plan opens and can be edited',g.locator('.meal').count()>=4 and g.locator('[data-a=additem]').count()>=4)
  g.context.set_offline(False);g.reload();g.wait_for_function('window.__d');g.wait_for_timeout(1700);gated(g,'after restart');T('after restart: data stays',g.evaluate(KEEP)==k)
  T('edit of training changes no plan',g.evaluate("()=>{__d.A.editgoals();return __d.W.step}")==4);g.click('#wgo');g.wait_for_timeout(400);T('… plans the same',g.evaluate(KEEP)==k)
  T('backup of an adult does not switch plans on',g.evaluate("()=>{const d=__d,o=JSON.parse(JSON.stringify(d.S));o.profile.age=30;o.profile.u18=0;const q=d.keepOf(d.S,o);return !IB_PLAN.genOk(q.profile)}"))
  # wrong numbers in Me
  for v in('0','300'):
    g2=page(b,url);g2.evaluate(ADULT);k2=g2.evaluate(KEEP);setage(g2,v);T(f'Me {v}: not taken',g2.evaluate("()=>__d.S.profile.age===30&&!__d.S.profile.u18"));T(f'Me {v}: says why','from 16 to 100' in g2.inner_text('#agen'));T(f'Me {v}: nothing changed',g2.evaluate(KEEP)==k2)
  g2=page(b,url);g2.evaluate(ADULT);setage(g2,'15');T('Me 15: limits',g2.evaluate("()=>!IB_PLAN.genOk(__d.S.profile)"));T('Me 15: says why','16 and older' in g2.inner_text('#agen'));gated(g2,'15')
  g2=page(b,url);g2.evaluate(ADULT);g2.evaluate("()=>{__d.S.profile.age=null;__d.save()}");gated(g2,'empty age')
  # 17 → 18
  for y in('n','y'):
    g3=page(b,url);g3.evaluate(ADULT);setage(g3,'17');k=g3.evaluate(KEEP);setage(g3,'18');T('18: still off',g3.evaluate("()=>!IB_PLAN.genOk(__d.S.profile)"));gated(g3,'18 before the check')
    g3.evaluate("()=>__d.A.editgoals()");g3.wait_for_timeout(100);T('18: starts with activity',g3.evaluate("()=>__d.W.step")==2,g3.evaluate("()=>[__d.S.profile,__d.W.step,__d.W.edit]"));g3.evaluate("()=>{__d.W.step=4;__d.render()}");g3.click('#wgo');g3.wait_for_timeout(100);T('18: health questions first','Answer the health' in g3.inner_text('#werr'))
    g3.evaluate("()=>{__d.A.onbsave()}");T('18: cannot be skipped',g3.evaluate("()=>!__d.S.onb||!!__d.S.profile.u18"))
    for q in range(4):g3.click(f'[data-k=h{q}][data-v={y if q==0 else "n"}]');g3.wait_for_timeout(40)
    if y=='y':
      g3.click('#wgo');g3.wait_for_timeout(100);T('18 with a yes: doctor first','doctor' in g3.inner_text('#werr') and g3.evaluate("()=>__d.W.step")==4);g3.click('[data-k=hok]');g3.wait_for_timeout(60)
    g3.click('#wgo');g3.wait_for_timeout(300);T('18: last step asks to confirm','Turn on plans and targets' in g3.inner_text('#wgo'));g3.click('#wgo');g3.wait_for_timeout(450)
    a,c=json.loads(k),json.loads(g3.evaluate(KEEP));T('18: on after the confirmation',g3.evaluate("()=>IB_PLAN.genOk(__d.S.profile)"));T('18: log, workouts, days and plans untouched',a[:5]==c[:5] and a[6]==c[6]);T('18: targets made',c[5]['rest']['kcal']>1200)
    T('18: health answers not in the synced data',g3.evaluate("()=>__d.S.profile.hc===undefined&&!!__d.hGet().hc"));T('18: no errors',not g3.errs,g3.errs)
  # what a coach sees of a client of 17
  T('coach: no targets for 17',g3.evaluate("()=>{const d=__d,c=JSON.parse(JSON.stringify(d.S));c.profile.age=17;return d.clientSummary({data:c}).tg===null}"))
  # 18+ exactly as before
  if old:
    s,u0=serve(old,'old');srv.append(s);R=[]
    for u in(u0,url):
      g=page(b,u);g.evaluate("()=>{const f=Date.now;}");g.evaluate(ADULT);o=[g.evaluate(KEEP)]
      for tab,sub in(('today',''),('diet','plans'),('diet','log'),('diet','foods'),('train','program'),('train','workout'),('body',''),('more','')):
        g.evaluate("([a,b])=>__d.go(a,b||undefined)",[tab,sub]);g.wait_for_timeout(1000 if tab=='more' else 80);o.append(g.inner_text('#app'))
      for js in("__d.A.calc()","__d.A.gen()","__d.A.swapmeal({i:0,j:1})","__d.A.regen({i:0})","__d.A.tdeeon({v:'2600'})","(__d.A.editgoals(),__d.W.O.goals=['gain'],__d.A.onbsave())","(__d.A.editgoals(),Object.assign(__d.W.O,{lvl:'new',h0:'n',h1:'n',h2:'n',h3:'n'}),__d.A.onbsave())"):
        g.evaluate("()=>{let k=11;Math.random=()=>(k=(k*16807)%2147483647)/2147483647;"+js+"}");o.append(re.sub(r'"id":"[^"]*"','',g.evaluate(KEEP)))
      o.append(g.evaluate("()=>{const o=[];for(const sex of ['m','f'])for(const age of [18,25,40,70,100])for(const goals of [['lose'],['tone'],['keep'],['gain']])for(const train of [['none'],['gym'],['cardio'],['gym','cardio']])o.push(IB_PLAN.targets({sex,age,goals,train,height:175,weight:72,act:1.465,diet:['all']}));return JSON.stringify(o)}"));R.append(o)
    for n,(x,y) in enumerate(zip(*R)):T(f'18+ same as before #{n}',x==y or n==len(R[0]) ,[z for z in zip(x.split('\n'),y.split('\n')) if z[0]!=z[1]][:2])
finally:[x.kill() for x in srv]
print(f'passed {ok}, failed {bad}');os.system('rm -rf /tmp/wktest_%d* /tmp/agetest_%d*'%(os.getpid(),os.getpid()));sys.exit(bad>0)
