"""Allergies in the plan generator (allergens.js, planner.js option o.allergies). Runs the real page without a server.
Usage: python3 tools/allergen_test.py [folder of the version before]   (with it: without allergies the generator gives exactly the same)
Needs: pip install playwright && python3 -m playwright install chromium"""
import sys,os,json,shutil,subprocess,time,socket
from playwright.sync_api import sync_playwright
root=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));old=sys.argv[1] if len(sys.argv)>1 else None
def serve(d):
  s=socket.socket();s.bind(('127.0.0.1',0));port=s.getsockname()[1];s.close()
  p=subprocess.Popen([sys.executable,'-m','http.server',str(port),'--bind','127.0.0.1','-d',d],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(.8);return p,f'http://127.0.0.1:{port}/index.html'
ok=bad=0
def T(name,x,info=''):
  global ok,bad
  if x: ok+=1
  else: bad+=1;print('FAIL',name,str(info)[:400])
def page(b,url):
  c=b.new_context(service_workers='block');g=c.new_page();g.set_default_timeout(600000);g.errs=[];g.on('pageerror',lambda e:g.errs.append(str(e)))
  for r in('**/supabase.js*','**/fonts.g*/**','**/openfoodfacts.org/**'):g.route(r,lambda r:r.abort())
  g.goto(url);g.wait_for_function('window.IB_PLAN&&window.FOODS');return g
C='gluten crust egg fish peanut soy milk nuts celery mustard sesame sulph lupin mollusc'.split()
D=['all','veg','vgn','pes','gf','df','lc'];SW=['Breakfast','Lunch','Snack','Pre-workout','Post-workout','Evening snack','Dinner']
# written by hand on purpose, not read from allergens.js
FACTS={'gluten':['Oats','Oat milk','Rye bread','Couscous, dry','Pasta, dry','Tortilla wrap','Granola','Buckwheat, dry'],'milk':['Milk 1.5%','Skyr','Greek yogurt 0%','Kefir 2.5%','Cottage cheese','Quark (curd cheese) 0.5%','Feta','Parmesan','Butter','Sour cream 20%','Whey protein','Whey isolate','Casein protein','Protein pudding','Chocolate milk, low-fat'],
 'egg':['Eggs, whole','Egg whites','Light mayonnaise','Egg noodles, dry'],'fish':['Salmon, raw','Salmon, smoked','Cod, raw','Tuna, canned in water'],'crust':['Shrimp, raw'],'mollusc':['Squid, raw','Mussels, raw'],'peanut':['Peanut butter','Peanuts','Mixed nuts'],
 'soy':['Tofu, firm','Tempeh','Edamame','Soy milk, unsweetened','Soy sauce','Whey protein','Vegan protein powder'],'nuts':['Almonds','Walnuts','Cashews','Almond butter','Mixed nuts','Granola','Muesli'],'celery':['Celery','Turkey ham, deli','Tomato pasta sauce'],'mustard':['Mustard','Light mayonnaise','Turkey ham, deli'],
 'sesame':['Hummus','Tahini','Sesame seeds'],'sulph':['Dried apricots','Red wine','Shrimp, raw'],'lupin':['Whole wheat bread','Vegan protein powder']}
RUN="""([L,ds,ms,tries,sw])=>{const P=IB_PLAN,BAD=new Set(FOODS.map(f=>f[0]).filter(n=>{const x=FOOD_ALG[n];return L.length&&(!x||x.u||L.some(a=>x.h.includes(a)||x.m.includes(a)))})),R={gen:0,swap:0,made:0,swapped:0,nul:0,leak:[],err:[],odd:[],nulls:[],far:0};
 for(const d of ds){for(const n of ms)for(const tt of ['rest','gym','cardio']){const p={age:30,sex:n%2?'f':'m',weight:n%2?62:84,height:n%2?168:182,goals:[['keep','lose','gain'][n%3]],diet:[d],train:tt==='rest'?[]:[tt]},t=P.targets(p),t0=tt==='rest'?t.rest:t.train,
   o=()=>({age:30,meals:n,diet:[d],lc:d==='lc',train:tt!=='rest',ttype:tt==='cardio'?'cardio':'gym',mode:['keep','cut','bulk'][n%3],weight:p.weight,tries,allergies:L.slice(),fav:['shake','nuts','dairy','fish'],like:['Peanut butter','Skyr','Oats','Shrimp, raw','Whey protein']});
   R.gen++;try{const g=P.generate(t0,o());if(!g){R.nul++;if(P.why!=='food')R.odd.push([d,n,'why',P.why]);R.nulls.push(d)}else{R.made++;if(P.why)R.odd.push([d,n,'why',P.why]);if(L.length&&g.meals.length!==n)R.odd.push([d,n,'meals',g.meals.length]);if(Math.abs(g.totals.kcal/t0.kcal-1)>.15)R.far++;g.meals.forEach(m=>m.items.forEach(x=>{if(BAD.has(x.name))R.leak.push([d,x.name])}))}}catch(e){R.err.push([d,n,e.message])}}
  for(const nm of sw)for(const tt of ['gym','cardio']){R.swap++;try{const s=P.swapMeal({kcal:500,p:35,c:50,f:15},nm,{age:30,diet:[d],mode:'keep',ttype:tt,weight:75,dayKcal:2200,allergies:L.slice(),like:['Skyr','Oats']},[]);if(!s){if(P.why!=='food')R.odd.push([d,nm,'why',P.why])}else{R.swapped++;if(!s.length)R.odd.push([d,nm,'empty']);s.forEach(x=>{if(BAD.has(x.name))R.leak.push([d,x.name])})}}catch(e){R.err.push([d,nm,e.message])}}}
 R.nulls=[...new Set(R.nulls)];return R}"""
SAME="""(ds)=>{let k=7;const r0=Math.random;Math.random=()=>(k=(k*16807)%2147483647)/2147483647;const P=IB_PLAN,out=[];
 for(const d of ds)for(const n of [1,2,3,4,5,6])for(const tr of [0,1]){const o=()=>({age:30,meals:n,diet:d.slice(),lc:d.includes('lc'),train:!!tr,ttype:n%2?'gym':'cardio',mode:['keep','cut','bulk'][n%3],weight:78,fav:n%2?['shake']:[],avoid:n===4?['fish']:[],tries:6});
  out.push(P.generate({kcal:2300,p:150,c:240,f:75},o()));for(const m of ['Breakfast','Lunch','Snack','Pre-workout','Post-workout','Evening snack'])out.push(P.swapMeal({kcal:500,p:35,c:50,f:15},m,o(),['Oats']))}
 Math.random=r0;return JSON.stringify(out)}"""
tot={'gen':0,'swap':0,'made':0,'nul':0,'far':0};empty=[]
def check(name,r):
  for k in tot:tot[k]+=r[k]
  if r['nulls']:empty.append(name+': '+','.join(r['nulls']))
  T(name+': no blocked food',not r['leak'],r['leak'][:5]);T(name+': no crash',not r['err'],r['err'][:3]);T(name+': whole day or null with a reason',not r['odd'],r['odd'][:4])
with sync_playwright() as pw:
  P=[];p,u=serve(root);P.append(p)
  try:
    b=pw.chromium.launch();g=page(b,u)
    x=g.evaluate("()=>({miss:FOODS.map(f=>f[0]).filter(n=>!FOOD_ALG[n]),extra:Object.keys(FOOD_ALG).filter(n=>!FOODS.some(f=>f[0]===n)),codes:ALG_CODES,odd:Object.entries(FOOD_ALG).filter(([n,x])=>[...x.h,...x.m].some(a=>!ALG_CODES.includes(a))||x.m.some(a=>x.h.includes(a))).map(e=>e[0])})")
    T('every food has a row',not x['miss'],x['miss']);T('no row without a food',not x['extra'],x['extra']);T('14 codes',x['codes']==C);T('only known codes',not x['odd'],x['odd'])
    for a in C:
      for f in FACTS[a]:T(f'{a}: {f}',g.evaluate("([a,f])=>IB_PLAN.algBlocked(f,[a])&&!IB_PLAN.algBlocked(f,[])",[a,f]))
    T('unknown recipe is blocked for any allergy',g.evaluate("(C)=>C.every(a=>['Tomato pasta sauce','Protein bar','Lasagna'].every(f=>IB_PLAN.algBlocked(f,[a])))",C))
    T('food without a row is blocked',g.evaluate("()=>IB_PLAN.algBlocked('My own food',['fish'])"))
    T('gluten-free diet has no oat milk',g.evaluate("()=>!IB_PLAN.okFood('Oat milk',IB_PLAN.blocked(['gf']))&&IB_PLAN.okFood('Oat milk',IB_PLAN.blocked(['vgn']))"))
    T('eggs are not eggplant',g.evaluate("()=>{const t=IB_PLAN.AVOID.eggs.test;return !t('Eggplant')&&['Eggs, whole','Egg whites','Egg yolk','Egg noodles, dry','Omelette, plain'].every(n=>t(n))}"))
    for a in C:check(a,g.evaluate(RUN,[[a],D,[3,4,5,6],12,SW]))
    for i in range(14):
      for j in range(i+1,14):check(C[i]+'+'+C[j],g.evaluate(RUN,[[C[i],C[j]],['all','vgn','lc'],[3+(i+j)%4],4,['Breakfast','Lunch','Post-workout']]))
    check('all 14',g.evaluate(RUN,[C,D,[3,4,5,6],4,SW]))
    N="(L)=>{const o={age:30,meals:4,diet:['all'],allergies:L};return [IB_PLAN.generate({kcal:2200,p:140,c:220,f:70},o),IB_PLAN.why,IB_PLAN.swapMeal({kcal:500,p:30,c:50,f:15},'Lunch',o,[]),IB_PLAN.why]}"
    T('unknown code: nothing is made',g.evaluate(N,['shellfish'])==[None,'food',None,'food'])
    T('list not loaded: nothing is made',g.evaluate("()=>{const x=window.FOOD_ALG;window.FOOD_ALG=undefined;const r=("+N+")(['fish']);window.FOOD_ALG=x;return r}")==[None,'food',None,'food'])
    T('age rule first',g.evaluate("()=>[IB_PLAN.generate({kcal:2200,p:140,c:220,f:70},{age:17,allergies:['fish']}),IB_PLAN.why]")==[None,'age'])
    T('everything disliked: null, no crash',g.evaluate("()=>{const o={age:30,meals:4,diet:['all'],dislike:FOODS.map(f=>f[0])};return [IB_PLAN.generate({kcal:2200,p:140,c:220,f:70},o),IB_PLAN.why,IB_PLAN.swapMeal({kcal:500,p:30,c:50,f:15},'Lunch',o,[]),IB_PLAN.why]}")==[None,'food',None,'food'])
    t=open(root+'/index.html').read();s=open(root+'/sw.js').read()
    T('loaded before the planner',0<t.find('src="allergens.js?v=')<t.find('src="planner.js?v='));T('works offline',"'./allergens.js'" in s);T('not connected to a profile','allergies' not in t)
    if old:
      q,v=serve(old);P.append(q);h=page(b,v)
      for ds in (['all'],['veg'],['vgn'],['pes'],['gf'],['df'],['lc'],['halal'],['veg','lc'],['pes','df'],['vgn','gf'],['df','gf']):
        a=g.evaluate(SAME,[ds]);z=h.evaluate(SAME,[ds]);
        if 'gf' in ds and len(ds)>1:T('no oat milk: '+'+'.join(ds),'"Oat milk"' not in a and h.evaluate("()=>IB_PLAN.okFood('Oat milk',IB_PLAN.blocked(['gf']))"))
        else:T('without allergies the same: '+'+'.join(ds),a==z)
    T('no page errors',not g.errs,g.errs);b.close()
  finally:
    for p in P:p.kill()
print(f"generate {tot['gen']} (made {tot['made']}, nothing possible {tot['nul']}, calories more than 15 % off {tot['far']}), swapMeal {tot['swap']}");print('nothing possible for:','; '.join(empty) or '-')
print(f'{ok} ok, {bad} failed');sys.exit(1 if bad else 0)
