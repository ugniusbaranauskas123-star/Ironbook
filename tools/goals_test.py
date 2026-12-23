"""Edit goals and generated meal plans (v90): never rebuilt or dropped silently, Undo and "Bring back" are exact, own and edited plans untouched.
Usage: python3 tools/goals_test.py [folder of the version before]   (with it: one phone still has that version)
Uses the made-up server and the phones of workout_test.py."""
import sys,os
HERE=os.path.dirname(os.path.abspath(__file__));OLD=sys.argv[1] if len(sys.argv)>1 else None;sys.argv=[sys.argv[0],OLD or '']
__file__=HERE+'/workout_test.py';exec(open(__file__).read().split('\nsrv=[]')[0])
HOOK="window.__d={food,get S(){return S},get ALL(){return ALL},get W(){return W},A,C,render,go,today,save,genPlan,mpWhy:x=>mpWhy(x),calcTargets,progTemplates,sync,leaveNow,uiBusy,setLang,textScale,hSet,uid,synced:()=>USER&&!unsynced(USER.id)};\n"
sys.path.insert(0,HERE);from answers import ANS,FULL
# seeded plans: two generated ones, an edited one, an own one
SEED="""S.targets=d.calcTargets(S.profile);const P=[d.genPlan('train',4,['all']),d.genPlan('rest',4,['all']),d.genPlan('rest',4,['all'])];P.forEach((x,i)=>x.id='p'+i);P[0].name='My heavy day';P[2].edited=true;P[2].name='Edited';
 S.plans=[P[0],P[2],P[1],{id:'own',name:'Own',type:'train',meals:[{name:'Lunch',items:[{food:'banana',g:120}]}]}];S.templates.push({id:'x1',name:'C',rot:true,ex:[]},{id:'x2',name:'D',rot:true,ex:[]});S.targets=d.calcTargets(S.profile);d.save();d.render()"""
PL="return JSON.stringify(S.plans)"
def goals(p,ch,close=None,pg='pgkeep'):# the real way: Edit goals, the answers, the last button
  p.js("A.mclose();A.editgoals()");p.p.wait_for_timeout(60);p.js(ANS+"ANS(d,a)",ch);p.p.wait_for_timeout(60);p.txt=p.p.inner_text('#wgo');p.p.click('#wgo')
  p.p.wait_for_function("()=>!document.querySelector('#app>.wz')");p.toast=p.p.evaluate("()=>[...document.querySelectorAll('.toast')].map(x=>x.innerText).join()");p.p.wait_for_timeout(1100)
  p.asked=bool(p.p.query_selector('#modal:not([hidden]) [data-a='+pg+']'))# since v89 the workout days are asked about first
  if p.asked:p.p.click('[data-a='+pg+']');p.p.wait_for_timeout(1100)
  return title(p)
def title(p):return p.p.evaluate("()=>{const m=document.querySelector('#modal');return m.hidden||m.classList.contains('bye')?'':document.querySelector('#mtitle').textContent}")
MT='Your meal plans would change';BT='Your plan would change'
def tap(p,a):p.p.click(f'[data-a={a}]');p.p.wait_for_timeout(250)
def diet(p):p.js("A.mclose();d.go('diet','plans')");p.p.wait_for_timeout(500);return p.p.inner_text('#app')
def ph(b,u,**k):
  p=fresh(b,u,**k);p.js(SEED);return p
try:
 with sync_playwright() as pw:
  b=pw.chromium.launch(args=['--ignore-certificate-errors','--proxy-server=direct://','--host-resolver-rules=MAP *.supabase.co 127.0.0.1:9']);sn=serve(copyapp(root,'new'));new=f'http://127.0.0.1:{sn.server_port}/index.html'
  # ---- keep
  p=ph(b,new);k=p.js(PL);T('a fresh generated plan fits',p.js("return S.plans.filter(x=>x.auto&&!x.edited).every(x=>!d.mpWhy(x).length)"),p.js("return S.plans.map(x=>x.auto&&d.mpWhy(x))"))
  x=goals(p,{});T('nothing changed: no sheet',x=='' and p.js(PL)==k);T('true texts',p.txt=='Save' and 'Saved' in p.toast,(p.txt,p.toast));T('nothing changed: nothing remembered',p.js("return !S.profile.mp&&!S.planBak"))
  t0=p.js("return S.targets.rest.kcal");x=goals(p,{'goals':['lose']});T('lose: asks',x==MT,x);T('targets are new',p.js("return S.targets.rest.kcal")<t0);T('before the answer: plans the same',p.js(PL)==k)
  m=p.p.inner_text('#modal');T('the sheet: both generated plans, not the others',all(z in m for z in('My heavy day','Rest day plan','Your targets changed','Calories','Protein','New meals','→')) and 'Edited' not in m and 'Own' not in m,m)
  tap(p,'mpkeep');T('keep: plans identical',p.js(PL)==k);T('keep: no copy kept',p.js("return !S.planBak"));x=diet(p);T('keep: a calm note on both',x.count('Made for your earlier goals')==2,x);T('keep: no way back offered','Bring back' not in x)
  x=goals(p,{});T('same goals again: does not ask',x=='' and p.js(PL)==k,x);p.reload();x=goals(p,{'fav':['rice']});T('after restart, goals the same: does not ask',x=='' and p.js(PL)==k,x)
  x=goals(p,{'goals':['gain']});T('other goals: asks',x==MT,x);p.js("A.mclose()");p.p.wait_for_timeout(900);T('closed without an answer: nothing changed, no second sheet',p.js(PL)==k and title(p)=='');T('… the note is there',diet(p).count('Made for your earlier goals')==2)
  tap(p,'mpsee');T('See new plans opens the same sheet',title(p)==MT);tap(p,'mpkeep');x=goals(p,{'goals':['keep']});T('back to the old goals: plans fit, no note',x=='' and p.js(PL)==k and 'earlier goals' not in diet(p));T('no errors',not p.errs,p.errs)
  # ---- use, Undo, bring back
  p=ph(b,new);k=p.js(PL);goals(p,{'goals':['lose'],'meals':5,'avoid':['poultry']});m=p.p.inner_text('#modal');T('meals per day shown',('4 → 5' in m),m);all0=p.js("return JSON.stringify([S.plans,S.planBak,S.profile.mp])");tap(p,'mpuse')
  T('use: said so with Undo',p.p.evaluate("()=>/Meal plans updated.*Undo/s.test(document.querySelector('.toast').innerText)"))
  T('use: same places, ids and names, others untouched',p.js("const o=JSON.parse(a);return S.plans.length===4&&S.plans.every((x,i)=>x.id===o[i].id&&x.name===o[i].name&&x.type===o[i].type)&&[1,3].every(i=>JSON.stringify(S.plans[i])===JSON.stringify(o[i]))",k));T('use: new ones fit',p.js("return [0,2].every(i=>S.plans[i].meals.length===5&&!d.mpWhy(S.plans[i]).length)"),p.js("return S.plans.map(x=>x.auto&&d.mpWhy(x))"))
  tap(p,'undo');T('Undo: exactly as before',p.js("return JSON.stringify([S.plans,S.planBak,S.profile.mp])")==all0);goals(p,{});T('after Undo it may ask again',title(p)==MT);tap(p,'mpuse');n=p.js(PL);T('used again',n!=k)
  T('use: same goals do not ask',goals(p,{})=='' and p.js(PL)==n);p.synced();p.reload();x=diet(p);T('after restart: way back is there','Bring back earlier plans' in x and 'earlier goals' not in x,x);tap(p,'mpback');T('bring back: exactly the old ones',p.js(PL)==k);x=p.p.inner_text('#app');T('bring back: offered once, note instead','Bring back earlier' not in x and x.count('Made for your earlier goals')==2)
  tap(p,'undo');T('bring back undone',p.js(PL)==n and p.js("return S.planBak.length===2"));tap(p,'mpback');T('after bringing back the same goals do not ask',goals(p,{})=='' and p.js(PL)==k)
  # only one set is kept, until new ones are generated; edits of a new plan are kept beside the old one
  goals(p,{'goals':['gain']});tap(p,'mpuse');n1=p.js(PL);goals(p,{'goals':['lose']});tap(p,'mpuse');T('one set at most',p.js("return S.planBak.length===2&&JSON.stringify(S.planBak.map(x=>x.p))===JSON.stringify([0,2].map(i=>JSON.parse(a)[i]))",n1))
  p.js("d.go('diet','plans');A.openplan({v:'p0'});A.addmeal({i:0})");e=p.js("return JSON.stringify(S.plans[0])");p.js("S.plans.splice(2,1);d.save();A.mpback()");T('bring back beside an edited one, deleted one returns, no double ids',p.js("const L=S.plans.map(x=>x.id);return S.plans.some(x=>JSON.stringify(x)===a)&&L.length===5&&new Set(L).size===5&&L.includes('p1')",e),p.js("return S.plans.map(x=>[x.id,x.name])"))
  p=ph(b,new);goals(p,{'goals':['lose']});tap(p,'mpuse');p.js("d.go('diet','plans');A.gen()");T('new ones generated: the old set goes',p.js("return !S.planBak"));tap(p,'undo');T('… Undo brings it back too',p.js("return S.planBak.length===2"))
  p=ph(b,new);goals(p,{'goals':['lose']});tap(p,'mpuse');p.js("S.plans.forEach(x=>{x.edited=true});d.save();d.go('diet','plans');A.gen()");T('generated beside edited ones only: Undo is there',p.p.query_selector('.toast [data-a=undo], [data-a=undo]') is not None);tap(p,'undo');T('… and brings the old set back',p.js("return S.planBak.length===2"))
  # ---- diet, foods, training off
  p=ph(b,new);k=p.js(PL);x=goals(p,{'diet':['vgn']});m=p.p.inner_text('#modal');T('vegan: asks and says why',x==MT and 'Everything → Vegan' in m and "You don't eat:" in m,m);tap(p,'mpkeep');p.js("d.go('diet','plans');const i=S.plans.findIndex(x=>x.id==='p1');A.regen({i})");T('New mix on a kept plan follows the new diet',p.js("const x=S.plans.find(x=>x.id==='p1');return x.auto.diet.join()==='vgn'&&!d.mpWhy(x).includes('no')&&!d.mpWhy(x).includes('diet')"));T('… and only that one changed',p.js("return JSON.stringify(S.plans[0])===JSON.stringify(JSON.parse(a)[0])",k))
  p=ph(b,new);k=p.js(PL);x=goals(p,{'train':['none'],'cardio':[]});m=p.p.inner_text('#modal');T('training off: asks, plan still there',x==MT and "Not needed: you don't train now" in m and p.js(PL)==k,m);tap(p,'mpkeep');T('training off, keep: identical',p.js(PL)==k);T('… same goals do not ask',goals(p,{})=='' and p.js(PL)==k);p.js("d.go('diet','plans');A.mpsee()");p.p.wait_for_timeout(300);tap(p,'mpuse');T('training off, use: only the generated training plan goes',p.js("return S.plans.map(x=>x.id).join()")=='p2,p1,own',p.js("return S.plans.map(x=>x.id)"));p.reload();diet(p);tap(p,'mpback');T('… and comes back exactly',p.js(PL)==k)
  p=ph(b,new);p.js("S.plans=[S.plans[0]];S.plans[0].name='Training day plan';d.save()");goals(p,{'train':['none'],'cardio':[]});m=p.p.inner_text('#modal');T('only a training plan: becomes a plan for every day','Training day → Every day' in m,m);tap(p,'mpuse');T('… same id',p.js("return S.plans.length===1&&S.plans[0].id==='p0'&&S.plans[0].type==='rest'&&S.plans[0].name==='Daily plan'"))
  # ---- nothing can be built any more (v92): the plans stay, one message, the note stays
  p=ph(b,new);k=p.js(PL);p.js("S.profile.dislike=FOODS.map(f=>f[0]);d.save()");x=goals(p,{'goals':['lose']});T('no dish left: no sheet, plans stay',x=='' and p.js(PL)==k,x);T('no dish left: says it','No meals fit what you eat' in p.toast,p.toast)
  x=diet(p);T('no dish left: the note stays','Made for your earlier goals' in x,x[:600]);p.js("A.mpsee()");p.p.wait_for_timeout(300);T('no dish left: See says it again, plans stay',title(p)=='' and p.js(PL)==k and 'earlier goals' in p.p.inner_text('#app'));p.js("d.genPlan('rest',4,['all']);A.gen()");T('no dish left: Generate changes nothing',p.js(PL)==k and not p.errs,p.errs)
  # ---- "Never suggest this" rebuilds only the tapped meal and generated plans
  p=ph(b,new);k=p.js('''const f=S.plans[0].meals[1].items[0].food;S.plans.forEach(x=>{if(!x.auto||x.edited)x.meals[0].items.push({food:f,g:77})});d.save();return [JSON.stringify(S.plans),JSON.stringify(S.plans.filter(x=>!x.auto||x.edited)),f]''')
  p.js("const f=a[2],n=d.food(f).name;A.dislikefood({v:n,i:0,j:1})",k);p.p.wait_for_timeout(200);T('never suggest: own and edited plans stay exactly',p.js("return JSON.stringify(S.plans.filter(x=>!x.auto||x.edited))")==k[1]);T('never suggest: gone from the generated ones',p.js("return !S.plans.some(x=>x.auto&&!x.edited&&x.meals.some(m=>m.items.some(y=>y.food===a)))",k[2]) and p.js("return S.profile.dislike.length")==1)
  tap(p,'undo');T('never suggest: Undo brings everything back',p.js(PL)==k[0] and not p.js("return (S.profile.dislike||[]).length") and not p.errs,p.errs)
  # ---- together with the question about the workout days (v89)
  p=ph(b,new);k=p.js(PL);x=goals(p,{'train':['none'],'cardio':[]});T('days and plans: asked one after the other',p.asked and x==MT,(p.asked,x));T('days and plans: nothing changed yet',p.js(PL)==k and p.js("return S.templates.length")>0)
  p=ph(b,new);k=p.js(PL);x=goals(p,{'prog':'fb','goals':['gain']},pg='pguse');T('new program used: meal plans are still only asked about',p.asked and p.js(PL)==k and x==MT and p.js("return S.program")=='fb',(p.asked,x));T('no errors together',not p.errs,p.errs)
  # ---- together with the beginner plan
  for how in('bgkeep','bgnew','outside'):
    p=ph(b,new);p.js("d.hSet({hc:{v:1,d:d.today(),yes:false,ok:false}})");goals(p,{'lvl':'new','bgd':'3'},pg='pguse');p.js("A.mclose()");p.p.wait_for_timeout(700);T('(beginner set up)',p.js("return S.program==='beginner'"));k=p.js(PL)
    x=goals(p,{'bgd':'2','bgm':'45','goals':['lose']});T(how+': the beginner plan first',x==BT,x)
    if how=='outside':p.p.mouse.click(195,8);p.p.wait_for_timeout(200)
    else:tap(p,how)
    p.p.wait_for_timeout(900);T(how+': then the meal plans',title(p)==MT,title(p));T(how+': one sheet, plans the same so far',p.js(PL)==k and p.p.locator('#modal .sheet').count()==1)
    if how=='bgnew':
      T('Undo of the first one is still reachable',p.p.evaluate("()=>{const r=document.querySelector('.toast button').getBoundingClientRect(),e=document.elementFromPoint(r.x+r.width/2,r.y+r.height/2);return e.dataset.a==='undo'}"));p.p.screenshot(path='/tmp/v90_two.png')
    tap(p,'mpuse');T(how+': used',p.js(PL)!=k);p.p.wait_for_timeout(700);T(how+': no third sheet',title(p)=='');T(how+': no errors',not p.errs,p.errs)
  # ---- offline, then another phone; two accounts
  p=ph(b,new);k=p.js(PL);p.synced();p.ph['down']=True;goals(p,{'goals':['lose']});T('offline: asks',title(p)==MT);tap(p,'mpuse');n=p.js(PL);p.reload();T('offline: kept after restart',p.js(PL)==n and p.js("return S.planBak.length===2"));p.ph['down']=False;T('offline: reaches the server',p.synced() and ROWS[UA_]['data']['planBak'][0]['p']['id']=='p0')
  B=Phone(b,new,UA_);B.synced();same=lambda x,y:x.js("return JSON.stringify(S.plans.map(x=>[x.id,x.meals.map(m=>m.items.map(i=>[i.food,i.g]))]).sort())")==y.js("return JSON.stringify(S.plans.map(x=>[x.id,x.meals.map(m=>m.items.map(i=>[i.food,i.g]))]).sort())")
  T('phone B: same plans',same(p,B));diet(B);tap(B,'mpback');B.synced();p.synced();T('brought back on B: on both the old ones',same(p,B) and p.js("return S.plans.find(x=>x.id==='p0').meals.length===a.meals.length&&!(S.planBak||[]).length&&!(S.conf||[]).length",json.loads(k)[0]),p.js("return [S.planBak,S.conf]"))
  goals(p,{'goals':['gain']});tap(p,'mpkeep');p.synced();B.synced();T('kept on A: B does not ask either',goals(B,{})=='')
  # both answer without a connection
  goals(p,{'goals':['lose']});p.js("A.mclose()");p.p.wait_for_timeout(300);p.synced();B.synced();p.ph['down']=B.ph['down']=True
  for z in(p,B):diet(z);tap(z,'mpsee')
  tap(p,'mpuse');tap(B,'mpkeep');p.ph['down']=B.ph['down']=False;p.synced();B.synced();p.synced();T('used on A, kept on B: joined, nothing to choose',same(p,B) and not p.ids()['conf'] and not B.ids()['conf'] and p.js("return S.plans.length===4&&S.planBak.length===2"),(p.ids(),B.ids()))
  k=p.js("return JSON.stringify(S.plans)");B.js("const x=S.plans.find(x=>x.id==='p0');A.addmeal({i:S.plans.indexOf(x)})");goals(p,{'goals':['gain']});B.synced();p.js("document.querySelector('#modal').hidden=true");p.synced();p.js("document.querySelector('#modal').hidden=false");tap(p,'mpuse');T('edited on B while the sheet was open on A: left alone',p.js("const x=S.plans.find(x=>x.id==='p0');return x.edited===true&&x.meals.length===JSON.parse(a).find(x=>x.id==='p0').meals.length+1",k),p.js("return S.plans.map(x=>[x.id,x.edited,x.meals.length])"));T('two phones: no errors',not p.errs+B.errs,p.errs+B.errs)
  if OLD:
    so=serve(copyapp(OLD,'old'));p=ph(b,new);goals(p,{'goals':['lose']});tap(p,'mpuse');p.synced();B=Phone(b,f'http://127.0.0.1:{so.server_port}/index.html',UA_);B.synced();B.js("S.weights.push({date:'2026-12-02',kg:79});d.save()");B.synced();p.synced();T('phone with the version before: the copies survive it',p.js("return S.planBak.length===2&&S.weights.length===2&&S.plans.length===4") and same(p,B))
  # under 18 and first setup: nothing asked
  p=ph(b,new);k=p.js(PL);p.js("S.profile.age=17;d.save();A.editgoals()");p.p.click('#wgo');p.p.wait_for_timeout(900);T('17: plans the same, nothing asked',p.js(PL)==k and title(p)=='' and 'earlier goals' not in diet(p))
finally:pass
print(f'passed {ok}, failed {bad}');os.system('rm -rf /tmp/wktest_%d*'%os.getpid());sys.exit(bad>0)
