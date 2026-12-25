"""The age rule (accounts from 16, everything generated from 18). Runs the real page without a server.
Usage: python3 tools/age_test.py [folder of the version before]   (with it: people of 18+ see and get exactly the same)
Needs: pip install playwright && python3 -m playwright install chromium"""
import sys,os,re,json,shutil,subprocess,time,socket
from playwright.sync_api import sync_playwright
root=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));old=sys.argv[1] if len(sys.argv)>1 else None
sys.path.insert(0,root+'/tools');from answers import ANS,FULL
HOOK="window.__d={get S(){return S},get ALL(){return ALL},get W(){return W},A,C,V,render,go,today,save,setLang,trText,genPlan,calcTargets,dayTarget,progTemplates,bgMake,BG,get BG0(){return BG},wInit,textScale,hGet,hSet,keepOf,withS,clientSummary,restore,uid};\n"
REP=int(os.environ.get('AGE_REPEAT','5')) # how many times the way from 17 to 18 is walked
# a made-up sign-in service: remembers what was asked, makes no account
FAKE="""window.supabase={createClient:()=>{let cb;window.__calls=[];const c=(n,r)=>x=>{__calls.push([n,x]);return Promise.resolve(r?r(x):{data:{},error:null})};
 const u=e=>({id:'u-'+e,email:e});const inn=e=>setTimeout(()=>{window.__ses={user:u(e),access_token:'x'};cb('SIGNED_IN',__ses)},0);window.__in=inn;
 return {auth:{onAuthStateChange(f){cb=f;setTimeout(()=>f('INITIAL_SESSION',null),0)},getSession:async()=>({data:{session:window.__ses||null}}),signUp:c('signUp',x=>{if(window.__now)inn(x.email);return {data:{session:window.__now?{}:null},error:null}}),signInWithPassword:c('signIn',x=>{inn(x.email);return {data:{},error:null}}),signInWithOAuth:c('oauth'),admin:{signOut:async()=>({})}},
  rpc:async()=>({data:null}),from:()=>{const q={select:()=>q,eq:()=>q,is:()=>q,update:()=>q,order:()=>q,maybeSingle:async()=>({data:{id:__ses.user.id,name:'',email:__ses.user.email,role:'client',updated_at:null,data:window.__row||null},error:null}),then:(a,b)=>Promise.resolve({data:[{updated_at:'2026-12-22T10:00:00Z'}],error:null}).then(a,b)};return q}}}}"""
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
def gate(b,url,w=390,h=844,scale=None,lang=None,known=False):
  c=b.new_context(viewport={'width':w,'height':h},service_workers='block');g=c.new_page();g.errs=[];g.on('pageerror',lambda e:g.errs.append(str(e)))
  g.route('**/supabase.js*',lambda r:r.fulfill(body=FAKE,content_type='text/javascript'));g.route('**/fonts.g*/**',lambda r:r.abort())
  if known:g.add_init_script("localStorage.setItem('ironbook.known','1')")
  g.goto(url);g.wait_for_function('window.__d');g.wait_for_selector('#app>.gate:not(.sk)');g.wait_for_timeout(600)
  if lang:g.evaluate("async l=>{await __d.setLang(l)}",lang);g.wait_for_timeout(400)
  if scale:g.evaluate("s=>__d.textScale(s)",scale);g.wait_for_timeout(100)
  return g
HELD="()=>localStorage.getItem('ironbook.signupage')"
def setup(g,age):
  g.evaluate("()=>{const d=__d;d.S.onb=false;d.wInit();d.W.step='age';d.render()}");g.wait_for_timeout(80);g.fill('#o_age',age)
  g.click('#wgo');g.wait_for_timeout(330);return g.evaluate("()=>({st:__d.W.step,err:document.querySelector('#werr:not([hidden]) span')?.textContent||''})")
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
    x=g.inner_text('#app');T(f'{name}: {tab} {sub} shows no target',not re.search(r'You can still eat|Under by|Over by|Target \d|of \d+ kcal|/ \d+ ?g|\d / \d+|Daily targets|Fat loss is set',x) and not g.query_selector('#app .tg0,#app .gring'),x)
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
  for v in(None,0,15,16,17,300):T(f'planner {v}',g.evaluate("v=>IB_PLAN.targets({age:v,sex:'m',act:1.38,weight:70,height:175})===null",v))
  T('planner without an age',g.evaluate("()=>IB_PLAN.targets({weight:70})===null&&IB_PLAN.generate({kcal:2000,p:100,c:250,f:60},{meals:4,diet:['all']})===null"))
  for v in(18,30,100):T(f'planner {v}',g.evaluate("v=>IB_PLAN.targets({age:v,sex:'m',act:1.38,weight:70,height:175,goals:['keep']}).rest.kcal>1000",v))
  # first setup
  for v,e in(('','Enter your age'),('0','Enter your age'),('300','Enter your age')):r=setup(g,v);T(f'setup {v!r} stays',r['st']=='age' and e in r['err'],r)
  r=setup(g,'15');T('setup 15: stopped, nothing saved',r['st']=='low' and '16 and older' in g.inner_text('#app') and g.evaluate("()=>__d.S.profile.age") is None,r)
  for v in('16','17'):
    g=page(b,url);r=setup(g,v);T(f'setup {v} goes on',r=={'st':'train','err':''},r);x=g.inner_text('#app');T(f'setup {v} explains','you keep your own log' in x and 'Question 2' in x and '2/3' not in x and 'start at 18' in x,x)
    a=g.evaluate("()=>[...document.querySelectorAll('[data-a=wtog],[data-a=wpick]')].map(x=>x.dataset.k)");T(f'setup {v} asks only what they train',set(a)=={'train'},a)
    g.click('[data-v=gym][data-k=train]');g.wait_for_timeout(100);g.click('#wgo');g.wait_for_timeout(330);g.click('#wgo');g.wait_for_timeout(500)
    T(f'setup {v} done',g.evaluate("()=>{const S=__d.S;return S.onb&&S.profile.u18===1&&!S.templates.length&&!S.plans.length&&S.targets.rest.kcal===0&&S.profile.goals.join()==='keep'}"));gated(g,'new '+v);T(f'{v} no errors',not g.errs,g.errs)
    # by hand: a workout day, a meal plan, food, weight
    g.evaluate("()=>{const d=__d;d.go('diet','plans');d.A.addplan();d.S.plans[0].meals[0].items.push({food:'banana',g:120});d.save();d.render()}");T(f'{v} own meal plan',g.evaluate("()=>__d.S.plans.length===1&&!!document.querySelector('.meal')"))
    g.evaluate("()=>{const d=__d;d.A.mclose();d.A.useplan({v:d.S.plans[0].id});MEALS.many(d.S,MEALS.list(d.S,d.today()).map(m=>m.id),{today:d.today()});d.save();d.go('today')}");T(f'{v} log from own plan',g.evaluate("()=>__d.S.log[__d.today()].items.length===1"));T(f'{v} own numbers stay as typed',g.evaluate("()=>__d.S.log[__d.today()].items[0].g===120"))
  g=page(b,url);r=setup(g,'18');T('setup 18 goes on',r=={'st':'want','err':''},r)
  # sign-up asks the age before an account exists
  E="()=>{const e=document.querySelector('#gagee');return e.hidden?'':e.textContent}";CALLS="()=>__calls.filter(x=>/signUp|oauth/.test(x[0])).length"
  g=gate(b,url);T('sign-up: age has its name above it, first in the form',g.evaluate("()=>{const i=document.querySelector('#gage'),l=document.querySelector('label[for=gage]'),o=document.querySelector('.oauth');return i.inputMode==='numeric'&&i.type==='text'&&l.textContent==='Age'&&l.getBoundingClientRect().bottom<=i.getBoundingClientRect().top&&i.getBoundingClientRect().bottom<o.getBoundingClientRect().top}"))
  g.fill('#ge','new@t.lt');g.fill('#gp','secret12')
  for v,e in(('','from 16 to 100'),('0','from 16 to 100'),('300','from 16 to 100'),('15','16 and older'),('1','16 and older')):
    for how in('[data-v=google]','[data-v=apple]','#ggo'):
      g.fill('#gage',v);g.click('.gate '+how);g.wait_for_timeout(60);T(f'sign-up {v!r} {how}: nothing starts',g.evaluate(CALLS)==0 and e in g.evaluate(E) and g.evaluate(HELD) is None,(g.evaluate(E),g.evaluate("()=>__calls")))
  T('sign-up: the message goes when typing',(g.type('#gage','7'),g.evaluate(E)=='')[1])
  g.fill('#gage','17');g.click('.gate .gsw[data-a=gmode]');g.wait_for_timeout(600);T('sign-in: no age field, words of sign-in',not g.is_visible('#gage') and 'Welcome back' in g.inner_text('#app'))
  g.click('.gate .gsw[data-a=gmode]');g.wait_for_timeout(600);T('back to sign-up: the typed age stays',g.is_visible('#gage') and g.input_value('#gage')=='17' and g.input_value('#ge')=='new@t.lt')
  g.evaluate("async()=>{await __d.setLang('lt')}");g.wait_for_timeout(300);T('another language: the typed age stays',g.input_value('#gage')=='17' and g.inner_text('label[for=gage]')=='Amžius',g.inner_text('label[for=gage]'));g.evaluate("async()=>{await __d.setLang('en')}");g.wait_for_timeout(300)
  g.click('#ggo');g.wait_for_timeout(700);T('sign-up 17: account asked for, age waits on the phone only',g.evaluate(CALLS)==1 and json.loads(g.evaluate(HELD))=={'a':17,'e':'new@t.lt'} and '17' not in json.dumps(g.evaluate("()=>__calls")).replace(url,''),g.evaluate("()=>__calls"));T('sign-up: check your email','Check your email' in g.inner_text('#app'))
  g.click('.gate [data-a=gto]');g.wait_for_timeout(600);g.fill('#ge','new@t.lt');g.fill('#gp','secret12');g.click('#ggo');g.wait_for_selector('.wz:not(.sk)');g.click('#wgo');g.wait_for_timeout(400);T('confirmed later: the setup has the age and does not ask again',g.evaluate("()=>__d.W.O.age+__d.W.step")=='17train');T('… and it waits nowhere else',g.evaluate(HELD) is None);T('sign-up: no errors',not g.errs,g.errs)
  for v in('google','apple'):
    g=gate(b,url);g.fill('#gage','16');g.click(f'.gate [data-v={v}]');g.wait_for_timeout(60);T(f'{v} with 16 starts',g.evaluate("()=>__calls.map(x=>x[0]+x[1].provider)")==['oauth'+v]);g.reload();g.wait_for_function('window.__d');g.wait_for_timeout(300);g.evaluate("()=>__in('g@t.lt')");g.wait_for_selector('.wz:not(.sk)');g.click('#wgo');g.wait_for_timeout(400);T(f'{v}: back with an account, the setup has the age',str(g.evaluate("()=>__d.W.O.age"))=='16' and g.evaluate(HELD) is None)
  g=gate(b,url);g.evaluate("()=>{window.__now=1}");g.fill('#gage','30');g.fill('#ge','a@t.lt');g.fill('#gp','secret12');g.click('#ggo');g.wait_for_selector('.wz:not(.sk)');g.click('#wgo');g.wait_for_timeout(400);T('account at once: age filled in',str(g.evaluate("()=>__d.W.O.age"))=='30')
  g=gate(b,url);g.evaluate("()=>localStorage.setItem('ironbook.signupage',JSON.stringify({a:17,e:'one@t.lt'}))");g.evaluate("()=>__in('two@t.lt')");g.wait_for_selector('.wz:not(.sk)');g.click('#wgo');g.wait_for_timeout(400);T('the age of another e-mail is not used',g.input_value('#o_age')=='' and g.evaluate(HELD) is None)
  g=gate(b,url);g.evaluate("()=>{localStorage.setItem('ironbook.signupage',JSON.stringify({a:17,e:''}));window.__row={v:3,name:'x',onb:true,profile:{age:30,weight:70,height:170},sessions:[],templates:[],plans:[],weights:[],log:{},custom:[],targets:{train:{},rest:{}},_t:5}}");g.evaluate("()=>__in('old@t.lt')");g.wait_for_function("()=>__d.S.name==='x'");g.wait_for_timeout(200);T('an existing account keeps its own age',g.evaluate("()=>__d.S.profile.age===30&&!__d.S.profile.u18") and g.evaluate(HELD) is None)
  # in sign-in mode nobody knows the age yet: Google opens, the setup stops under 16
  g=gate(b,url,known=True);T('sign-in: no age field',not g.is_visible('#gage'));g.click('.gate [data-v=google]');g.wait_for_timeout(60);T('sign-in: Google opens without an age',g.evaluate(CALLS)==1);g.evaluate("()=>__in('kid@t.lt')");g.wait_for_selector('.wz:not(.sk)');g.click('#wgo');g.wait_for_timeout(400)
  g.fill('#o_age','15')
  g.click('#wgo');g.wait_for_timeout(300);T('… the setup stops at 15','16 and older' in g.inner_text('#app') and not g.evaluate("()=>__d.S.onb"))
  # layout: small phones, larger text, long languages, keyboard
  for w,h in((320,568),(375,667),(430,932)):
    for sc in(1,1.3):
      for l in('en','de','hu','ru','lt','el','ar'):
        g=gate(b,url,w,h,sc,l);g.click('#ggo');g.wait_for_timeout(80);x=g.evaluate("""()=>{const s=document.querySelector('#scr'),o=[];if(s.scrollWidth>s.clientWidth+1)o.push('wide');for(const e of document.querySelectorAll('.gate *')){if(!e.getClientRects().length)continue;const r=e.getBoundingClientRect();if(r.left<-1||r.right>innerWidth+1)o.push(e.className||e.tagName);if(e.matches('label,button,p,h1')&&e.scrollWidth>e.clientWidth+1&&getComputedStyle(e).display!=='inline')o.push('cut '+e.textContent.slice(0,20))}return o}""")
        T(f'layout {w} {sc} {l}',not x,x);T(f'layout {w} {sc} {l}: end can be reached',g.evaluate("()=>{const s=document.querySelector('#scr');s.scrollTo({top:1e5,behavior:'instant'});const r=document.querySelector('.glaw').getBoundingClientRect();return r.bottom<=innerHeight+1}"))
        if l=='de':
          for k in(260,330):
            for i in('gage','ge','gp'):
              g.focus('#'+i);g.evaluate("k=>gateFit(k)",k);g.wait_for_timeout(60);x=g.evaluate("i=>{const r=document.querySelector('#'+i).getBoundingClientRect(),s=document.querySelector('#scr').getBoundingClientRect(),b=document.querySelector('#ggo').getBoundingClientRect();return [r.top,r.bottom,s.top,s.bottom,b.top,b.bottom,document.querySelector('.gate').className]}",i)
              T(f'keyboard {w}x{h} {sc} {k} {i}: the field is free',x[0]>=x[2]-1 and x[1]<=x[3]+1 and (x[1]<=x[4]+1 or x[0]>=x[5]-1),x)
        g.context.close()
  # an old draft of someone under 18, left at the last step
  g=page(b,url);g.evaluate("()=>{const d=__d;d.S.onb=false;d.W.O=null;localStorage.setItem('ironbook.setup',JSON.stringify({['p:'+d.ALL.cur]:{step:5,O:{name:'',sex:'m',age:'17',height:'170',weight:'60',act:1.38,nosp:'y',sport:[],train:['gym'],cardio:[],goals:['lose'],prog:'ul',diet:['all']}}}))}");g.reload();g.wait_for_function('window.__d');T('old draft 17: goes on with what is open',g.evaluate("()=>{__d.wInit();return __d.W.step+__d.W.O.age}") in('train17','sum17'),g.evaluate("()=>__d.W"))
  # an adult lowers the age in Me, offline
  g=page(b,url);g.evaluate(ADULT);k=g.evaluate(KEEP);T('adult can generate',g.evaluate("()=>IB_PLAN.genOk(__d.S.profile)"));g.evaluate("()=>__d.go('more')");g.wait_for_timeout(900);g.context.set_offline(True)
  i='#app input[data-k=age]';g.click(i);g.wait_for_timeout(120);g.fill(i,'');g.wait_for_timeout(120);g.type(i,'1');g.wait_for_timeout(120);T('half-typed age does not count',g.evaluate("()=>__d.S.profile.age")==30);g.type(i,'7');T('17 while typing does not count yet',g.evaluate("()=>__d.S.profile.age")==30);g.evaluate("()=>document.activeElement.blur()");g.wait_for_timeout(150)
  T('lowered offline: at once',g.evaluate("()=>__d.S.profile.age===17&&__d.S.profile.u18===1&&!IB_PLAN.genOk(__d.S.profile)"));T('says so','Plans and targets are off' in g.inner_text('body'));gated(g,'lowered');T('lowered: plans, targets data and history stay',g.evaluate(KEEP)==k)
  g.evaluate("()=>{const d=__d;d.go('diet','plans');d.A.openplan({v:'p0'})}");x=g.inner_text('#app');T('lowered: the old plan opens and can be edited',g.locator('.meal').count()>=4 and g.locator('[data-a=additem]').count()>=4)
  g.context.set_offline(False);g.reload();g.wait_for_function('window.__d');g.wait_for_timeout(1700);gated(g,'after restart');T('after restart: data stays',g.evaluate(KEEP)==k)
  T('edit of training changes no plan',g.evaluate("()=>{__d.A.editgoals();return __d.W.step}")=='sum');g.click('#wgo');g.wait_for_timeout(400);T('… plans the same',g.evaluate(KEEP)==k)
  T('backup of an adult does not switch plans on',g.evaluate("()=>{const d=__d,o=JSON.parse(JSON.stringify(d.S));o.profile.age=30;o.profile.u18=0;const q=d.keepOf(d.S,o);return !IB_PLAN.genOk(q.profile)}"))
  gu=page(b,url);gu.evaluate(ADULT);ku=gu.evaluate(KEEP);setage(gu,'17');T('17 by mistake: off, with Undo',gu.evaluate("()=>!IB_PLAN.genOk(__d.S.profile)") and gu.locator('.toast button').count()==1);gu.click('.toast button');gu.wait_for_timeout(200);T('… Undo: age, plans and targets as before',gu.evaluate("()=>__d.S.profile.age===30&&IB_PLAN.genOk(__d.S.profile)") and gu.evaluate(KEEP)==ku);gu.reload();gu.wait_for_function('window.__d');T('… also after a restart',gu.evaluate("()=>IB_PLAN.genOk(__d.S.profile)"))
  # wrong numbers in Me
  for v in('0','300'):
    g2=page(b,url);g2.evaluate(ADULT);k2=g2.evaluate(KEEP);setage(g2,v);T(f'Me {v}: not taken',g2.evaluate("()=>__d.S.profile.age===30&&!__d.S.profile.u18"));T(f'Me {v}: says why','from 16 to 100' in g2.inner_text('#agen'));T(f'Me {v}: nothing changed',g2.evaluate(KEEP)==k2)
  g2=page(b,url);g2.evaluate(ADULT);setage(g2,'15');T('Me 15: limits',g2.evaluate("()=>!IB_PLAN.genOk(__d.S.profile)"));T('Me 15: says why','16 and older' in g2.inner_text('#agen'));gated(g2,'15')
  g2=page(b,url);g2.evaluate(ADULT);g2.evaluate("()=>{__d.S.profile.age=null;__d.save()}");gated(g2,'empty age')
  # 17 → 18
  for y in('n','y')*REP:
    g3=page(b,url);g3.evaluate(ADULT);g3.evaluate("()=>__d.hSet({hc:{v:1,d:'2025-01-02',yes:true,ok:false}})"); # an old "yes" without a doctor
    setage(g3,'17');k=g3.evaluate(KEEP);setage(g3,'18');T('18: still off',g3.evaluate("()=>!IB_PLAN.genOk(__d.S.profile)"));gated(g3,'18 before the check')
    g3.evaluate("()=>__d.A.editgoals()");g3.wait_for_timeout(100);T('18: starts with what the person wants',g3.evaluate("()=>__d.W.step")=='want',g3.evaluate("()=>[__d.S.profile,__d.W.step,__d.W.edit]"));g3.evaluate("()=>{"+ANS+"ANS(__d,"+FULL+",'hc')}");g3.click('#wgo');g3.wait_for_timeout(100);T('18: health questions first','Answer the health' in g3.inner_text('#werr'))
    g3.evaluate("()=>{__d.A.onbsave()}");T('18: cannot be skipped',g3.evaluate("()=>!__d.S.onb||!!__d.S.profile.u18"))
    for q in range(4):g3.click(f'[data-k=h{q}][data-v={y if q==0 else "n"}]');g3.wait_for_timeout(40)
    if y=='y':
      g3.evaluate("()=>{__d.W.step='sum';__d.render()}");T('18 with a yes: nothing is turned on yet','Plans and targets are off' in g3.inner_text('#app') and 'Turn on' not in g3.inner_text('#wgo'));g3.evaluate("()=>{__d.W.step='hc';__d.render()}");g3.click('[data-k=hok]');g3.wait_for_timeout(60)
    g3.evaluate("()=>{__d.W.step='sum';__d.render()}");g3.wait_for_timeout(100);T('18: last step asks to confirm','Turn on plans and targets' in g3.inner_text('#wgo'));g3.click('#wgo');g3.wait_for_timeout(450)
    a,c=json.loads(k),json.loads(g3.evaluate(KEEP));T('18: on after the confirmation',g3.evaluate("()=>IB_PLAN.genOk(__d.S.profile)"));T('18: log, workouts, days and plans untouched',a[:5]==c[:5] and a[6]==c[6]);T('18: targets made',c[5]['rest']['kcal']>1200)
    T('18: the new answers replace the old check',g3.evaluate("()=>{const h=__d.hGet().hc;return [h.d===__d.today(),h.yes,h.ok]}")==[True,y=='y',y=='y'],g3.evaluate("()=>__d.hGet().hc"))
    T('18: health answers not in the synced data',g3.evaluate("()=>__d.S.profile.hc===undefined&&!!__d.hGet().hc"));T('18: no errors',not g3.errs,g3.errs)
  # a reset does not switch the limits off: the new setup at 18 asks the health questions too
  g4=page(b,url);g4.evaluate(ADULT);setage(g4,'17');g4.evaluate("()=>{const d=__d;const n=d.uid;d.A.reset({},null)}");g4.wait_for_timeout(200)
  if g4.locator('.kill').count():g4.click('.kill');g4.wait_for_timeout(300)
  T('reset at 17: the setup starts',not g4.evaluate("()=>__d.S.onb") and g4.evaluate("()=>__d.S.profile.u18")==1,g4.evaluate("()=>[__d.S.onb,__d.S.profile.u18]"));r=setup(g4,'18');T('reset at 17, then 18: goes on',r['st']=='want',r)
  g4.evaluate("()=>{"+ANS+"ANS(__d,"+FULL+");ANS(__d,{age:'18'},'hc')}");g4.click('#wgo');g4.wait_for_timeout(100);T('… health questions first','Answer the health' in g4.inner_text('#werr'));g4.evaluate("()=>__d.A.onbsave()");T('… cannot be skipped',g4.evaluate("()=>!__d.S.onb&&!!__d.S.profile.u18"))
  for q in range(4):g4.click(f'[data-k=h{q}][data-v=n]');g4.wait_for_timeout(40)
  g4.evaluate("()=>{__d.W.step='sum';__d.render()}");g4.click('#wgo');g4.wait_for_timeout(700);T('… on after the answers',g4.evaluate("()=>__d.S.onb&&IB_PLAN.genOk(__d.S.profile)&&__d.hGet().hc.yes===false"),g4.errs)
  # what a coach sees of a client of 17
  T('coach: no targets for 17',g3.evaluate("()=>{const d=__d,c=JSON.parse(JSON.stringify(d.S));c.profile.age=17;return d.clientSummary({data:c}).tg===null}"))
  # 18+ exactly as before
  if old:
    s,u0=serve(old,'old');srv.append(s);R=[]
    for u in(u0,url):
      g=page(b,u);g.evaluate(ADULT.replace("goals:['lose']","goals:['lose_s']"));# 'lose' itself is slower now, see activity_test
      g.evaluate("()=>{__d.S.profile.amNo=2;__d.S.profile.hcon={v:1,at:'2026-12-01T10:00:00.000Z',on:true};__d.save()}");o=[g.evaluate(KEEP)]
      for tab,sub in(('today',''),('diet','plans'),('diet','log'),('diet','foods'),('train','program'),('train','workout'),('body',''),('more','')):
        g.evaluate("([a,b])=>__d.go(a,b||undefined)",[tab,sub]);g.wait_for_timeout(1000 if tab=='more' else 80);g.evaluate("()=>document.querySelectorAll('[data-mk=hcon],[data-mk=help]').forEach(x=>x.remove())");o.append(g.inner_text('#app').replace('Activity outside gym','Daily activity').replace('Used for\nTraining and food\n','').replace('0.25–0.5%','0.4–0.75%'))
      for js in("__d.A.calc()","__d.A.gen()","__d.A.swapmeal({i:0,j:1})","__d.A.regen({i:0})","__d.A.tdeeon({v:'2600'})","(__d.A.editgoals(),Object.assign(__d.W.O,window.IB_FLOW?{goal:'build',rate:.35}:{goals:['gain']}),__d.A.onbsave(),__d.A.mpuse&&__d.A.mpuse())","(__d.A.editgoals(),Object.assign(__d.W.O,{lvl:'new',h0:'n',h1:'n',h2:'n',h3:'n',bgd:'3',bgm:'30',bge:'gym'}),__d.A.onbsave())"):
        g.evaluate("()=>{let k=11;Math.random=()=>(k=(k*16807)%2147483647)/2147483647;"+js+"}");k=KEEP
        if "lvl:'new'" in js:# since v89 another program asks first; after "yes" the days and targets are the same (the meal plans are made with other random numbers)
          g.wait_for_timeout(700);g.evaluate("()=>{const b=document.querySelector('#modal:not([hidden]) [data-a=pguse]');b&&b.click()}");k=KEEP.replace('S.plans,','')
        o.append(re.sub(r'"id":"[^"]*"','',g.evaluate(k)))
      o.append(g.evaluate("()=>{const o=[];for(const sex of ['m','f'])for(const age of [18,25,40,70,100])for(const goals of [['tone'],['keep'],['gain']])/* 'lose' is slower since v99, see activity_test */for(const train of [['none'],['gym'],['cardio'],['gym','cardio']])o.push(IB_PLAN.targets({sex,age,goals,train,height:175,weight:72,act:1.465,diet:['all']}));return JSON.stringify(o)}"));R.append(o)
    # since v105 numbers have a thousands separator and the signs ✓ × › are drawn, not written
    nm=lambda s:[q for q in (z.strip() for z in re.sub(r'(?<=\d),(?=\d{3}(?!\d))','',re.sub(r'[✓×‹›]|\.0(?= g/kg)','',s)).split('\n')) if q]
    # v102: no steps and no weigh-ins of the week before are not shown as 0 and — any more
    nv=lambda s:[q for q in nm(s) if not re.fullmatch(r'Ironbook v\d+|Restoring a backup overwrites your current data on all your devices\.',q)]# the note of v112
    v102=lambda s:re.sub(r'\n+—\s*vs the week before','',re.sub(r'(Steps(?: today)?)(\s+Goal: [\d,]+)?(\s+[\d,]+)?\s+(Edit|Add)\b',r'\1',s))
    for n,(x,y) in enumerate([[v102(z) for z in q] for q in zip(*R)]):T(f'18+ same as before #{n}',nv(x)==nv(y),(set(nv(x))^set(nv(y))))
finally:[x.kill() for x in srv]
print(f'passed {ok}, failed {bad}');os.system('rm -rf /tmp/wktest_%d* /tmp/agetest_%d*'%(os.getpid(),os.getpid()));sys.exit(bad>0)
