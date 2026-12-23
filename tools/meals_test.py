"""Number of meals, vegan dishes, "no dish is left". Runs the real page without a server; the numbers come from tools/meals_check.js (node).
Usage: python3 tools/meals_test.py [folder of the version before] [folder for screenshots]
Needs: node, pip install playwright && python3 -m playwright install chromium"""
import sys,os,re,json,shutil,subprocess,time,socket
from playwright.sync_api import sync_playwright
root=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));old=sys.argv[1] if len(sys.argv)>1 else None;shots=sys.argv[2] if len(sys.argv)>2 else None
HOOK="window.__d={get S(){return S},get W(){return W},A,V,render,go,today,save,setLang,genPlan,wInit,textScale,uid,macros,food};\n"
MARK="document.addEventListener('click',e=>{if(e.target.id==='modal')"
ok=bad=0
def T(name,x,info=''):
  global ok,bad
  if x: ok+=1
  else: bad+=1;print('FAIL',name,str(info)[:300])
# numbers
r=subprocess.run(['node',root+'/tools/meals_check.js']+([old] if old else []),env=dict(os.environ,JSON='1'),capture_output=True,text=True);assert r.returncode==0,r.stderr[-800:]
R=json.loads(r.stdout)
if old:T('not vegan: same plans as before',R['same']>0 and not R['diff'],R['diff'][:5]);print('same plans:',R['same'])
T('nothing left / age / random dislikes',not R['errs'],R['errs'])
for c in R['cases']:
  n=f"vegan powder={c['powder']} {c['w']} kg {c['goal']} {c['meals']} meals train={c['train']}"
  T(n+': only allowed foods',not c['bad'] and not c['once'],c);T(n+': kcal',95<=c['k']<=105,c)
  edge=c['powder']=='no' and c['w']==100 and c['goal']=='lose' # 240 g without powder: not every plan gets to 95 %, the card says how much it reaches
  T(n+': protein',c['p']>=93 if edge else c['p']>=95 and c['hit']>=90,c)
def serve(src):
  d='/tmp/mealtest_'+str(os.getpid());shutil.rmtree(d,ignore_errors=True);shutil.copytree(src,d,ignore=shutil.ignore_patterns('.git'));os.system('chmod -R u+w '+d)
  t=open(d+'/index.html').read();assert t.count(MARK)==1;open(d+'/index.html','w').write(t.replace(MARK,HOOK+MARK))
  s=socket.socket();s.bind(('127.0.0.1',0));port=s.getsockname()[1];s.close()
  return subprocess.Popen([sys.executable,'-m','http.server',str(port),'--bind','127.0.0.1','-d',d],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL),f'http://127.0.0.1:{port}/index.html',d
def page(b,url,w=390,h=844):
  c=b.new_context(viewport={'width':w,'height':h},service_workers='block');g=c.new_page();g.errs=[];g.on('pageerror',lambda e:g.errs.append(str(e)))
  for r in('**/supabase.js*','**/fonts.g*/**','**/openfoodfacts.org/**'):g.route(r,lambda r:r.abort())
  g.goto(url);g.wait_for_function('window.__d');g.wait_for_timeout(150);return g
SEED="""()=>{const d=__d,S=d.S,p=S.profile;Object.assign(p,{sex:'m',age:30,height:182,weight:80,act:1.55,goals:['keep'],goal:0,train:['gym'],diet:['vgn'],meals:4,lvl:'exp',powder:'no'});S.name='T';S.onb=true;S.weights=[{date:d.today(),kg:80}];
 S.targets={train:{kcal:2700,p:158,c:340,f:75},rest:{kcal:2500,p:158,c:300,f:70}};S.plans=[d.genPlan('train',4,['vgn']),d.genPlan('rest',4,['vgn'])];d.save();d.go('diet','plans')}"""
PL="()=>JSON.stringify(__d.S.plans)"
TOAST="()=>[...document.querySelectorAll('.toast')].map(x=>x.innerText).join('|')"
OVER="()=>document.documentElement.scrollWidth>innerWidth||[...document.querySelectorAll('.mnum button,.mnum+.note,.opn .note')].some(x=>x.scrollWidth>x.clientWidth+1||x.getBoundingClientRect().right>innerWidth+1||x.getBoundingClientRect().left<-1)"
def openpref(g):g.evaluate("()=>{const x=document.getElementById('gpref');if(x&&x.hidden)document.querySelector('[data-v=gpref]').click()}");g.wait_for_timeout(80)
MSG='No meals fit what you eat'
p,url,d=serve(root)
try:
 time.sleep(.8)
 with sync_playwright() as pw:
  b=pw.chromium.launch();g=page(b,url)
  # setup
  g.evaluate("()=>{const d=__d;d.S.onb=false;d.wInit();Object.assign(d.W.O,{act:1.38,nosp:'y',age:'30',height:'180',weight:'80',goals:['keep'],train:['none']});d.W.step=5;d.render()}");g.wait_for_timeout(500)
  A="()=>[...document.querySelectorAll('.mrec button')].map(x=>[x.textContent,x.getAttribute('aria-checked'),x.classList.contains('on'),x.classList.contains('rc')])"
  a=g.evaluate(A);T('setup: 1–6, 4 is chosen',[x[0] for x in a]==list('123456') and [x[0] for x in a if x[2]]==['4']==[x[0] for x in a if x[1]=='true'],a);T('setup: 4 and 5 are marked',[x[0] for x in a if x[3]]==['4','5'],a)
  T('setup: said in words',g.evaluate("()=>document.getElementById(document.querySelector('.mrec').getAttribute('aria-describedby')).textContent").startswith('4–5 meals a day'));T('setup: group has a name',g.get_by_role('radiogroup',name='Meals per day').count()==1)
  for v in '126':g.click(f'[data-a=wmeals][data-v="{v}"]');a=g.evaluate(A);T(f'setup: {v} can be chosen',g.evaluate("()=>__d.W.O.meals")==int(v) and [x[0] for x in a if x[1]=='true']==[v]==[x[0] for x in a if x[2]],a)
  # Diet screen
  g=page(b,url);g.evaluate(SEED);g.wait_for_timeout(500);k=g.evaluate(PL);openpref(g);T('diet: 4 and 5 are marked',[x[0] for x in g.evaluate(A) if x[3]]==['4','5'])
  g.click('[data-a=gmeals][data-v="6"]');g.wait_for_timeout(80);T('diet: 6 can be chosen, plans stay',g.evaluate("()=>__d.S.profile.meals")==6 and g.evaluate(PL)==k)
  g.evaluate("()=>{__d.S.profile.meals=2;__d.save();__d.render()}");T('an existing choice stays',[x[0] for x in g.evaluate(A) if x[1]=='true']==['2'] and g.evaluate("()=>__d.genPlan('rest').meals.length")==2)
  g.evaluate("()=>{delete __d.S.profile.meals;__d.render()}");T('no choice yet: 4',[x[0] for x in g.evaluate(A) if x[1]=='true']==['4'] and g.evaluate("()=>__d.genPlan('rest').meals.length")==4)
  # nothing left
  g=page(b,url);g.evaluate(SEED);g.evaluate("()=>{const S=__d.S;S.profile.dislike=FOODS.map(f=>f[0]);__d.save();__d.A.openplan({v:S.plans[0].id})}");k=g.evaluate(PL)
  for n,f in(('gen',"()=>__d.A.gen()"),('new mix',"()=>__d.A.regen({i:0})"),('swap',"()=>__d.A.swapmeal({i:0,j:1})")):
    g.evaluate("()=>document.querySelectorAll('.toast').forEach(x=>x.remove())");g.evaluate(f);t=g.evaluate(TOAST);T(n+': one clear message',t.count(MSG)==1 and '|' not in t,t);T(n+': nothing changes',g.evaluate(PL)==k)
  T('reason is food',g.evaluate("()=>IB_PLAN.why")=='food')
  g.evaluate("()=>{const d=__d;d.A.dislikefood({v:d.food(d.S.plans[0].meals[0].items[0].food).name})}");T('never suggest: says it, plan stays',MSG in g.evaluate(TOAST) and g.evaluate(PL)==k,g.evaluate(TOAST))
  g.evaluate("()=>{__d.A.editgoals();__d.W.step=5;__d.render();__d.A.onbsave()}");g.wait_for_timeout(300);T('edit goals: old plans stay',g.evaluate(PL)==k,g.evaluate(TOAST));T('edit goals: says it',MSG in g.evaluate(TOAST),g.evaluate(TOAST))
  g.evaluate("()=>{const S=__d.S;S.profile.u18=1;__d.A.gen()}");g.evaluate("()=>IB_PLAN.generate({kcal:2000,p:100,c:200,f:60},{age:17,meals:4})");T('reason is age',g.evaluate("()=>IB_PLAN.why")=='age')
  T('no errors',not g.errs,g.errs)
  # the sentence about protein
  g=page(b,url);g.evaluate(SEED);NOTE="()=>[...document.querySelectorAll('.opn .note')].map(x=>x.textContent).join('|')"
  g.evaluate("()=>{const d=__d;d.S.targets.train.p=320;d.A.openplan({v:d.S.plans[0].id})}");t=g.evaluate(NOTE);pr=round(g.evaluate("()=>__d.macros(__d.S.plans[0].meals.flatMap(m=>m.items)).p"));T('short of protein: one sentence with the real number',f'about {pr} g of protein. Your target is 320 g' in t,(t,pr))
  g.evaluate("()=>{const d=__d;d.S.targets.train.p=d.macros(d.S.plans[0].meals.flatMap(m=>m.items)).p;d.render()}");T('target reached: no sentence',g.evaluate(NOTE)=='')
  g.evaluate("()=>{const d=__d;d.S.targets.train.p=320;d.S.plans[0].auto.diet=['all'];d.render()}");T('not vegan: no sentence',g.evaluate(NOTE)=='')
  g.evaluate("()=>{const d=__d;d.S.plans[0].auto.diet=['vgn'];d.A.swapmeal({i:0,j:0})}");T('swap works for vegans','Meal swapped' in g.evaluate(TOAST),g.evaluate(TOAST))
  k=g.evaluate(PL);g.evaluate("()=>__d.A.regen({i:0})");T('new mix changes the plan',g.evaluate(PL)!=k);g.evaluate("()=>document.querySelector('.toast button').click()");T('Undo brings it back',g.evaluate(PL)==k)
  T('no errors 2',not g.errs,g.errs)
  # layout
  for w,h in((320,568),(375,667),(430,932)):
   for s in(1,1.3):
    for l in(('en','de','hu','ru','lt','el','ar')):
     g=page(b,url,w,h);g.evaluate(SEED);g.evaluate("l=>__d.setLang(l)",l);g.wait_for_timeout(250);g.evaluate("s=>{__d.textScale(s);__d.S.targets.train.p=320;__d.A.openplan({v:__d.S.plans[0].id})}",s);openpref(g);g.wait_for_timeout(250);n=f'{w} {s} {l}'
     T(n+': diet fits',not g.evaluate(OVER))
     def shot(q,f):
       if shots and (w,s) in((320,1.3),(375,1)) and l in('en','lt','de','ar'):g.locator(q).first.scroll_into_view_if_needed();g.wait_for_timeout(350);g.screenshot(path=f'{shots}/{f}_{w}_{int(s*100)}_{l}.png')
     shot('.mrec','diet');shot('.opn .note','protein')
     g.evaluate("()=>{const d=__d;d.S.onb=false;d.wInit();Object.assign(d.W.O,{act:1.38,nosp:'y',age:'30',height:'180',weight:'80'});d.W.step=5;d.render()}");g.wait_for_timeout(150);T(n+': setup fits',not g.evaluate(OVER));shot('.mrec','setup');T(n+': no errors',not g.errs,g.errs);g.context.close()
  b.close()
finally:p.terminate();shutil.rmtree(d,ignore_errors=True)
print(ok,'ok,',bad,'failed');sys.exit(bad>0)
