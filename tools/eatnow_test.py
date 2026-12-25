"""What to eat now? (v114): the sheet on Today and in the food log, one tap, Undo, planned meals once, two phones, midnight, who does not see it.
Real page, made-up server of workout_test.py. The choosing itself: node tools/eatnow_check.js.   Usage: python3 tools/eatnow_test.py [folder for pictures]"""
import sys,os,json
here=os.path.dirname(os.path.abspath(__file__));shots=sys.argv[1] if len(sys.argv)>1 else None
w=open(here+'/workout_test.py').read();sys.argv=[here+'/workout_test.py','-'];w=w[:w.index('srv=[]\ntry:')];__file__=here+'/workout_test.py'
exec(compile(w,__file__,'exec'));HOOK=HOOK.replace('uiBusy,','uiBusy,MEALS,eaten,planned,macros,cards,dayTarget,get EN(){return EN},')
srv=[];W=lambda p,ms=450:p.p.wait_for_timeout(ms)
def shot(p,n):
  if shots:os.makedirs(shots,exist_ok=True);p.p.screenshot(path=f'{shots}/{n}.png')
PLAN="[{id:'pr',name:'P',type:'rest',meals:[['Breakfast',[['oats',80],['milk-1-5-',250],['banana',120]]],['Lunch',[['chicken-breast-raw',180],['white-rice-dry',90],['broccoli',200]]],['Dinner',[['salmon-raw',150],['potatoes-raw',350],['green-beans',200]]]].map(([name,L])=>({name,items:L.map(([food,g])=>({food,g}))}))}]"
SET="const F=n=>window.FOODS.map(f=>f[0]).find(x=>x===n);S.targets={train:{kcal:2600,p:150,c:300,f:75},rest:{kcal:2600,p:150,c:300,f:75}};"
with sync_playwright() as pw:
  b=pw.chromium.launch(args=['--ignore-certificate-errors','--proxy-server=direct://','--host-resolver-rules=MAP *.supabase.co 127.0.0.1:9']);s=serve(copyapp(root,'en'));url=f'http://127.0.0.1:{s.server_port}/index.html'
  def start(pre='',u=UA_,keep=False,hour=[18,0]):
    if not keep:alone();row(UA_)
    p=Phone(b,url,u,data(u));p.day(0,hour);p.js(SET+pre+";d.save();d.go('today')");p.synced();p.js("d.go('today')");W(p,600);return p
  mod=lambda p:p.p.inner_text('#modal');k=lambda p:p.js("return d.macros(d.eaten(d.today())).kcal");n=lambda p:p.js("return ((S.log[d.today()]||{}).items||[]).length")
  opt=lambda p:p.js("return d.EN.r.L.map(c=>({src:c.src,k:c.kcal,p:c.p,name:c.name,n:c.items.map(x=>x.name),key:c.key}))")
  # ---- no plan, nothing eaten
  p=start();T('Today: the button',p.p.is_visible('[data-a=eatnow]'));before=p.js("return JSON.stringify(S)");p.p.click('[data-a=eatnow]');W(p,700);shot(p,'simple');t=mod(p);o=opt(p);T('three options, what is left',len(o)==3 and '2,600 kcal' in t and '150 g protein' in t,(o,t[:300]));T('sizes of one meal',all(300<x['k']<1200 for x in o),o);T('dinner in the evening',all(x['name']=='Dinner' for x in o),o);T('looking writes nothing',p.js("return JSON.stringify(S)")==before)
  T('one blue button in the sheet',p.p.evaluate("()=>document.querySelectorAll('#modal .pri').length")==1);T('each says foods with grams, kcal and protein',p.p.evaluate("()=>[...document.querySelectorAll('#modal .enc')].every(e=>/\\d g/.test(e.innerText)&&/kcal/.test(e.innerText)&&/g protein/.test(e.innerText))"))
  a=[x['key'] for x in o];p.p.click('[data-a=enmore]');W(p,300);o=opt(p);T('Other options: three new ones',len(o)==3 and not set(a)&{x['key'] for x in o},(a,o))
  p.p.click('[data-a=enadd][data-i="1"]');W(p,600);T('one tap: added, the sheet is closed',n(p)==len(o[1]['n']) and abs(k(p)-o[1]['k'])<2 and p.p.is_hidden('#modal'),(k(p),o[1]));T('… every entry has its own key',p.js("const L=S.log[d.today()].items;return L.every(x=>x.x&&x.o===x.g&&!x.pl)&&new Set(L.map(x=>x.x)).size===L.length"));p.p.click('.toast [data-a=undo]');W(p,400);T('Undo',n(p)==0)
  p.js("d.go('diet','log')");W(p,600);T('food log: the button',p.p.is_visible('[data-a=eatnow]'));p.js("A.daygo({v:'1'})");W(p);T('tomorrow: no button',not p.p.is_visible('[data-a=eatnow]'));p.js("A.daytoday();A.daygo({v:'-1'})");W(p);T('yesterday: no button',not p.p.is_visible('[data-a=eatnow]'));p.js("A.daytoday()")
  # ---- a plan: the planned meal is one option, marked once
  p=start("S.plans="+PLAN);T('the ids of the test plan exist',p.js("return S.plans[0].meals.every(m=>m.items.every(x=>window.FOODS.length&&d.macros([{food:x.food,g:100}]).kcal>0))"));p.js("const C=d.cards(d.today());d.MEALS.eat(S,C[0].id,{today:d.today()});d.MEALS.eat(S,C[1].id,{today:d.today()});d.save();d.go('today')");W(p);k0=k(p);p.p.click('[data-a=eatnow]');W(p,700);shot(p,'plan');o=opt(p);t=mod(p);T('the planned dinner is offered',[x['src'] for x in o].count('plan')==1 and 'Planned for today' in t,o);T('what is planned still fits, said once',t.count('What is planned still fits: Dinner')==1,t)
  T('new ones fit beside the plan',all(x['src']=='plan' or x['k']<=2600-k0-p.js("return d.cards(d.today()).find(m=>m.name==='Dinner').left.kcal")+16 for x in o),o)
  i=[x['src'] for x in o].index('plan');p.p.click(f'[data-a=enadd][data-i="{i}"]');W(p,600);T('planned: eaten through the meal, once',p.js("return d.cards(d.today()).find(m=>m.name==='Dinner').status")=='eaten' and abs(k(p)-k0-o[i]['k'])<2 and n(p)==9,(k(p),k0,o[i]));p.p.click('.toast [data-a=undo]');W(p);T('… Undo: planned again',p.js("return d.cards(d.today()).find(m=>m.name==='Dinner').status")=='planned' and abs(k(p)-k0)<1)
  # two phones mark the same dinner: one dinner
  # ---- the plan fills the day: instead of the next meal
  p=start("S.plans="+PLAN+";S.targets.rest.kcal=S.targets.train.kcal=2020;S.targets.rest.p=S.targets.train.p=110");p.js("const C=d.cards(d.today());d.MEALS.eat(S,C[0].id,{today:d.today()});d.MEALS.eat(S,C[1].id,{today:d.today()});d.save();d.go('today')");W(p);r=p.js("const t=d.cards(d.today()).reduce((a,m)=>a+m.left.kcal,0);S.targets.rest.kcal=S.targets.train.kcal=Math.round(d.macros(d.eaten(d.today())).kcal+t+20);d.save();d.go('today');return t");W(p);p.p.click('[data-a=eatnow]');W(p,700);shot(p,'instead');o=opt(p);t=mod(p);T('no room: new ones instead of the dinner',len(o)==3 and 'Instead of: Dinner' in t and 'still fits' not in t,t[:600]);i=[x['src']!='plan' for x in o].index(True);p.p.click(f'[data-a=enadd][data-i="{i}"]');W(p,600)
  T('… the dinner is skipped, not counted twice',p.js("return d.cards(d.today()).find(m=>m.name==='Dinner').status")=='skipped' and k(p)<=p.js("return S.targets.rest.kcal")*1.05,(k(p)));p.p.click('.toast [data-a=undo]');W(p);T('… Undo: the dinner is back',p.js("return d.cards(d.today()).find(m=>m.name==='Dinner').status")=='planned')
  # single planned food
  p=start("S.log[d.today()]={type:'rest',items:[{food:'skyr',g:300,meal:'Snack',pl:1,x:'fq1',o:300},{food:'banana',g:120,meal:'Snack',pl:1,x:'fq2',o:120}]}");p.p.click('[data-a=eatnow]');W(p,700);o=opt(p);T('single planned food is one option',[x['src'] for x in o].count('plan')==1,o);i=[x['src'] for x in o].index('plan');p.p.click(f'[data-a=enadd][data-i="{i}"]');W(p,600);T('… becomes eaten, the same entries',p.js("return S.log[d.today()].items.map(x=>x.x+(x.pl||'')).join()")=='fq1,fq2',p.js("return S.log[d.today()].items"))
  # ---- foods the person has, what they do not eat
  p=start("S.log['2026-12-23']={type:'rest',items:[['eggs-whole',150],['rye-bread',80],['tomato',100],['skyr',200],['banana',100]].map(([food,g],i)=>({food,g,meal:'Breakfast',x:'fz'+i,o:g}))}",hour=[8,0]);p.p.click('[data-a=eatnow]');W(p,700);o=opt(p);T('breakfast from what was eaten lately',any(x['src']=='have' for x in o) and all(x['name']=='Breakfast' for x in o),o)
  for pr,ban in(("S.profile.diet=['vgn']",'chicken|beef|egg|skyr|milk 1|salmon|yogurt|cottage|quark|whey|tuna'),("S.profile.avoid=['eggs','milk','fish']",'egg|milk 1|salmon|cod|tuna'),("S.profile.dislike=['Oats','Banana','Skyr']",'oats|banana|skyr')):
    p.js("A.mclose();"+pr+";d.save()");W(p,300);L=[]
    for q in range(5):p.js("q=>0;A.eatnow()" if False else "A.eatnow()" if q==0 else "A.enmore()");W(p,350);L+=[y for x in opt(p) for y in x['n']]
    T('never offered: '+pr,not __import__('re').search(ban,' '.join(L).lower()),L);T('… still three',len(opt(p))==3,opt(p))
  # ---- nearly full, over, no dish
  for g,tx in((2540,'Your day is nearly full.'),(3000,'Your target for today is reached.')):
    p=start("S.custom=[{id:'cx',name:'Test',kcal:100,p:5,c:10,f:3}];S.log[d.today()]={type:'rest',items:[{food:'cx',g:%d,meal:'Lunch',x:'fa',o:%d}]}"%(g,g));p.p.click('[data-a=eatnow]');W(p,700);t=mod(p);T(tx,tx in t and not p.p.query_selector('[data-a=enadd]'),t);shot(p,'full' if g<2600 else 'over')
  p=start("S.profile.dislike=window.FOODS.map(f=>f[0])");p.p.click('[data-a=eatnow]');W(p,700);T('nothing left to eat: says why','Nothing fits what you eat.' in mod(p) and p.p.is_visible('#modal [data-a=addfood]'),mod(p))
  # ---- who does not see it
  p=start();p.js("S.profile.age=17;d.save();d.go('today')");W(p);T('under 18: no button',not p.p.is_visible('[data-a=eatnow]'));p.js("S.profile.age=30;S.profile.u18=0;S.targets={train:{kcal:0,p:0,c:0,f:0},rest:{kcal:0,p:0,c:0,f:0}};d.save();d.go('today')");W(p);T('without a target: no button',not p.p.is_visible('[data-a=eatnow]'))
  # ---- midnight while the sheet is open
  p=start(hour=[23,58]);p.p.click('[data-a=eatnow]');W(p,700);d0=p.js("return d.today()");p.day(0,[23,59]);p.p.evaluate("()=>{__shift+=12e4;localStorage.setItem('t.shift',__shift)}");p.p.click('[data-a=enadd][data-i="0"]');W(p,500);T('after midnight nothing is saved to yesterday, the sheet is for the new day',p.js("return ((S.log[a]||{}).items||[]).length",d0)==0 and p.js("return d.EN.d===d.today()"))
  # ---- two phones offline add different things, both stay; the same planned dinner is one
  p=start("S.plans="+PLAN);q=Phone(b,url,UA_,data(UA_));q.day(0,[18,0]);q.synced();p.synced();q.synced();L=[]
  for x in(p,q):x.ph['down']=True;x.js("d.go('today')");W(x);x.js("A.eatnow()");W(x,700);o=opt(x);i=[z['src'] for z in o].index('plan');x.p.click(f'[data-a=enadd][data-i="{i}"]');W(x,500);x.js("A.eatnow()");W(x,700);i=[z['src']!='plan' for z in opt(x)].index(True);L.append(opt(x)[i]);x.p.click(f'[data-a=enadd][data-i="{i}"]');W(x,500)
  for x in(p,q):x.ph['down']=False;x.synced()
  p.synced();q.synced();T('two phones: the same',p.js("return JSON.stringify(S.log[d.today()].items.map(x=>x.x).sort())")==q.js("return JSON.stringify(S.log[d.today()].items.map(x=>x.x).sort())"));c=p.js("return d.cards(d.today()).filter(m=>m.status==='eaten').map(m=>m.name)");T('… the same planned meal counts once',len(set(c))==len(c) and p.js("const L=S.log[d.today()].items.filter(x=>/~/.test(x.x)).map(x=>x.food);return new Set(L).size===L.length"),c);T('… both new ones are there',n(p)==len(L[0]['n'])+len(L[1]['n'])+3*len(c),(n(p),L,c));T('no errors',not p.errs+q.errs,p.errs+q.errs);b.close()
print(f'{ok} ok, {bad} failed');sys.exit(bad>0)
