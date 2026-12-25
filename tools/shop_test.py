"""Shopping list (v115): the coming days, sections, bought, a changed meal, a new week, two phones offline, a v112 phone, backup, reset, under 18.
Real page, real supabase.js, made-up server of workout_test.py.   Usage: python3 tools/shop_test.py <folder of v112> [folder for pictures]"""
import sys,os,json
here=os.path.dirname(os.path.abspath(__file__));v112=sys.argv[1];shots=sys.argv[2] if len(sys.argv)>2 else None
w=open(here+'/workout_test.py').read();sys.argv=[here+'/workout_test.py','-'];w=w[:w.index('srv=[]\ntry:')];__file__=here+'/workout_test.py'
exec(compile(w,__file__,'exec'));HOOK0=HOOK;HOOK=HOOK.replace('uiBusy,','uiBusy,MEALS,SYNC,cards,shopNeed,shopNow,shopText,shopAmt,sectOf,food,DB,trWeek,')
srv=[];W=lambda p,ms=350:p.p.wait_for_timeout(ms)
def shot(p,n):
  if shots:os.makedirs(shots,exist_ok=True);p.p.screenshot(path=f'{shots}/{n}.png')
R_=[['Breakfast',[['oats',100],['milk-1-5-',200],['banana',100]]],['Lunch',[['chicken-breast-raw',200],['white-rice-dry',100],['tomato',150]]],['Dinner',[['salmon-raw',150],['potatoes-raw',300],['eggs-whole',60]]]]
T_=[['Breakfast',[['oats',120]]],['Lunch',[['chicken-breast-raw',300],['pasta-dry',100]]]]
P=lambda i,ty,L:{'id':i,'name':i,'type':ty,'meals':[{'name':n,'items':[{'food':f,'g':g} for f,g in I]} for n,I in L]}
def dat(u=UA_,plans=(('pr','rest',R_),),**prof):d=data(u);k=d['cur'];d['p'][k]['plans']=[P(*x) for x in plans];d['p'][k]['profile'].update(prof);return d
G=lambda p:{x['id']:x for x in p.js("return d.shopNeed().rows.map(x=>({id:x.id,need:Math.round(x.need),g:Math.round(x.g),on:x.on,had:x.had}))")}
def op(p):p.js("A.mclose()");W(p,220);p.js("A.shop()");W(p,650)
tap=lambda p,i:(p.p.click(f'[data-a=shoptick][data-v="{i}"]'),W(p,120))
mod=lambda p:p.p.inner_text('#modal')
with sync_playwright() as pw:
  b=pw.chromium.launch(args=['--ignore-certificate-errors','--proxy-server=direct://','--host-resolver-rules=MAP *.supabase.co 127.0.0.1:9']);s=serve(copyapp(root,'sp'));N0=HOOK;HOOK=HOOK0;so=serve(copyapp(v112,'spo'));HOOK=N0;url=f'http://127.0.0.1:{s.server_port}/index.html';uo=f'http://127.0.0.1:{so.server_port}/index.html'
  def put(d,u=UA_):ROWS[u]['data']={**json.loads(json.dumps(d['p'][d['cur']])),'sy':1}
  def start(d=None,**k):alone();row(UA_);d=d or dat();put(d);p=Phone(b,url,UA_,d,**k);p.synced();return p
  # ---- one plan, a week
  p=start();p.js("d.go('diet','plans')");W(p);T('Diet: the button',p.p.is_visible('#app [data-a=shop]'));k=p.js("return JSON.stringify(S)");p.p.click('#app [data-a=shop]');W(p,650);shot(p,'list');g=G(p);T('seven days of the plan',g['oats']['g']==700 and g['chicken-breast-raw']['g']==1400 and len(g)==9,g);T('looking stores nothing',p.js("return JSON.stringify(S)")==k)
  t=mod(p);T('eggs in pieces, never too few','≈ 9 eggs' in t,t);T('kilograms and grams','1.4 kg' in t and '700 g' in t,t);o=[t.index(x) for x in('Fruit & vegetables','Meat','Fish','Eggs & dairy','Grains & pasta')];T('sections in the order of a shop',o==sorted(o),o);T('left to buy','Left to buy: 9' in t);T('one plan: no question about training days','Training days' not in t)
  T('every food of the app has a section, nothing in Other',p.js("return d.DB.filter(f=>d.sectOf(f)==='Other').map(f=>f.name)")==[]);T('amounts are never too small',p.js("return d.DB.length&&[1,4.9,99,101,949,951,1400,1401].every(g=>{const t=d.shopAmt({name:'x'},g),n=parseFloat(t.replace(',',''));return (t.includes('kg')?n*1000:n)>=g})"))
  tap(p,'oats');g=G(p);t=mod(p);T('bought: ticked, count, at the end of its section',g['oats']['on'] and 'Left to buy: 8' in t and p.p.evaluate("()=>{const L=[...document.querySelectorAll('[data-v=oats]')][0].parentElement.children;return L[L.length-1].dataset.v==='oats'&&L[L.length-1].getAttribute('aria-checked')==='true'}"));T('the focus stays on the row',p.p.evaluate("()=>document.activeElement.dataset.v")=='oats');tap(p,'oats');T('tick taken off',not G(p)['oats']['on'] and p.js("return S.shop.oats.g")==0);tap(p,'oats');tap(p,'chicken-breast-raw');shot(p,'ticked')
  T('copy: only what is missing','Oats' not in p.js("return d.shopText()") and 'Salmon' in p.js("return d.shopText()"))
  # ---- a changed meal
  p.js("S.plans[0].meals[0].items[0].g=150;S.eat={};d.save()");op(p);g=G(p);t=mod(p);T('more needed: open again, only what is missing',not g['oats']['on'] and g['oats']['g']==350 and 'Bought: 700 g. This is still missing.' in t,(g['oats'],t));shot(p,'more');tap(p,'oats');T('… bought too',G(p)['oats']['on'] and p.js("return S.shop.oats.g")==1050);p.js("S.plans[0].meals[0].items[0].g=50;S.eat={};d.save()");T('less needed: stays bought',G(p)['oats']['on']);p.js("S.plans[0].meals[0].items.shift();S.eat={};d.save()");T('food gone: not on the list','oats' not in G(p));p.js("S.plans[0].meals[0].items.unshift({food:'oats',g:150});d.save()");T('… back: still bought',G(p)['oats']['on'])
  p.js("S.plans[0].meals[1].items[0].g=205;d.save()");T('a few grams more do not open it again',G(p)['chicken-breast-raw']['on'])
  p.js("S.plans[0].meals[1].items[0].g=200;d.save();A.mclose();d.go('today')");W(p);c=G(p);p.js("const m=d.cards(d.today()).find(m=>m.name==='Lunch');d.MEALS.eat(S,m.id,{today:d.today()});d.save()");e=G(p);T('eaten: bought food stays bought, the rest needs one day less',e['chicken-breast-raw']['on'] and e['chicken-breast-raw']['need']==1200 and e['white-rice-dry']['g']==600,(e['chicken-breast-raw'],e['white-rice-dry']))
  p.js("const m=d.cards(d.today()).find(m=>m.name==='Dinner');d.MEALS.skip(S,m.id);d.save()");T('skipped meal is not bought for',G(p)['salmon-raw']['g']==900,G(p)['salmon-raw'])
  p.js("const m=d.cards(d.today()).find(m=>m.name==='Lunch');d.MEALS.undo(S,m.id);d.save()");T('marking undone: nothing opens again',G(p)['chicken-breast-raw']['on'])
  # ---- days, the week goes on, a new week starts clean
  op(p);p.p.click('[data-a=shopdays][data-v="3"]');W(p,300);T('three days',G(p)['potatoes-raw']['g']==600 and p.js("return S.shop['@'].days")==3,G(p)['potatoes-raw']);p.p.click('[data-a=shopdays][data-v="7"]');W(p,300);tap(p,'potatoes-raw');T('bought for the days that are left',p.js("return S.shop['potatoes-raw'].g")==1800)
  p.js("A.mclose()");p.day(3);p.reload();g=G(p);T('three days later: the same list, fewer days',p.js("return d.shopNow().from")!=p.js("return d.today()") and g['tomato']['g']==600 and g['potatoes-raw']['on'],g);p.day(4);p.reload();g=G(p);T('a week after the first tick: clean',not any(x['on'] for x in g.values()) and g['tomato']['g']==1050 and p.js("return Object.keys(S.shop).length")>=3,g);op(p);tap(p,'tomato');T('… the new week counts its own ticks',[k for k,x in G(p).items() if x['on']]==['tomato'])
  p.p.click('[data-a=shopclear]');W(p,300);T('Clear marks',not any(x['on'] for x in G(p).values()));p.p.click('.toast [data-a=undo]');W(p,300);T('… Undo',G(p)['tomato']['on']);T('no errors',not p.errs,p.errs)
  # ---- training and rest days
  p=start(dat(plans=(('pr','rest',R_),('pt','train',T_))));op(p);n=p.js("return d.trWeek()");g=G(p);t=mod(p);T('training days of the program',n==2 and 'Training days' in t and '2 of 7 days' in t,(n,t[:300]));T('… both plans are mixed',g['oats']['g']==5*100+2*120 and g['pasta-dry']['g']==200,g);p.p.click('[data-a=shoptr][data-v="1"]');W(p,250);g=G(p);T('one more training day',g['pasta-dry']['g']==300 and g['oats']['g']==4*100+3*120 and p.js("return S.shop['@'].tr[7]")==3,g);shot(p,'days')
  for _ in range(3):p.p.click('[data-a=shoptr][data-v="1"]');W(p,120)
  T('at most the days that are open (today is laid out as a rest day)',G(p)['pasta-dry']['g']==600 and '6 of 7 days' in mod(p) and p.p.is_disabled('[data-a=shoptr][data-v="1"]'));p.js("S.eat={};S.log[d.today()]={type:'train',items:[]};d.save()");T('a day that was chosen counts as chosen',G(p)['pasta-dry']['g']==600 and p.js('return d.shopNeed().lo')==1,G(p)['pasta-dry'])
  # ---- no plan, under 18
  p=start(dat(plans=()));p.js("A.shop()");W(p,650);t=mod(p);T('no plan: says what to do','No meal plans yet' in t and p.p.is_visible('[data-a=shopplan]'),t);p.p.click('[data-a=shopplan]');W(p,600);T('… goes there',p.p.is_hidden('#modal') and 'Build a meal plan' in p.p.inner_text('#app'))
  p=start(dat(age=17));p.js("d.go('diet','plans')");W(p);p.p.click('#app [data-a=shop]');W(p,650);T('under 18: the own plan has a list, without targets',len(G(p))==9 and 'kcal' not in mod(p))
  # ---- two phones offline
  p=start();q=Phone(b,url,UA_,dat());q.synced();p.synced();q.synced()
  for x,L in((p,['oats','tomato']),(q,['banana','salmon-raw'])):x.ph['down']=True;op(x);[tap(x,i) for i in L];x.js("A.mclose()")
  for x in(p,q,p,q):x.ph['down']=False;x.synced()
  a,c=G(p),G(q);T('different foods ticked offline: all stay on both',a==c and sorted(k for k,x in a.items() if x['on'])==['banana','oats','salmon-raw','tomato'],(a,c));T('… no question',p.ids()['conf']==0 and q.ids()['conf']==0)
  p.ph['down']=q.ph['down']=True;op(p);tap(p,'oats');p.js("A.mclose()");op(q);tap(q,'milk-1-5-');q.js("A.mclose()");
  for x in(q,p,q,p):x.ph['down']=False;x.synced()
  a,c=G(p),G(q);T('one takes a tick off, the other adds one',a==c and not a['oats']['on'] and a['milk-1-5-']['on'],(a['oats'],c['oats']));p.ph['down']=q.ph['down']=True;op(q);tap(q,'oats');q.js("A.mclose()");W(q,50);op(p);p.p.click('[data-a=shopclear]');W(p,200);p.js("A.mclose()")
  for x in(p,q,p,q):x.ph['down']=False;x.synced()
  T('cleared on one phone: clean on both',G(p)==G(q) and not any(x['on'] for x in G(p).values()));T('no questions, no errors',p.ids()['conf']==0 and q.ids()['conf']==0 and not p.errs+q.errs,p.errs+q.errs)
  # ---- a phone that still has v112
  p=start();v=Phone(b,uo,UA_,dat());v.synced();op(p);tap(p,'oats');p.js("A.mclose()");p.synced();v.js("S.weights.push({date:'2026-12-20',kg:79});d.save()");v.synced();p.synced();T('v112 keeps the ticks',G(p)['oats']['on'] and v.js("return !!(S.shop&&S.shop.oats)") and p.js("return S.weights.some(w=>w.kg===79)"))
  v.ph['down']=p.ph['down']=True;v.js("S.weights.push({date:'2026-12-21',kg:78});d.save()");op(p);tap(p,'tomato');p.js("A.mclose()");
  for x in(v,p,v,p):x.ph['down']=False;x.synced()
  T('… both offline: ticks and weight stay, no question on either',G(p)['tomato']['on'] and G(p)['oats']['on'] and p.js("return S.weights.some(w=>w.kg===78)") and p.ids()['conf']==0 and v.ids()['conf']==0,(p.ids(),v.ids()))
  k=v.js("return JSON.stringify(d.ALL)");alone();x=json.loads(k);p=Phone(b,url,UA_,x);p.synced();T('the update from v112: ticks still there',G(p)['oats']['on'] and p.ids()['conf']==0)
  # ---- backup, reset
  p=start();q=Phone(b,url,UA_,dat());q.synced();op(p);tap(p,'oats');p.js("A.mclose()");bk=p.js("return JSON.stringify(d.myAll())");op(p);tap(p,'oats');tap(p,'tomato');p.js("A.mclose()");p.synced();q.synced();p.js("d.restoreText(a)",bk);W(p,600);p.p.click('[data-a=bkok]');W(p,500);T('backup: its ticks',[k for k,x in G(p).items() if x['on']]==['oats']);p.p.click('.toast [data-a=undo]');W(p,400);T('… Undo: the ticks from before',[k for k,x in G(p).items() if x['on']]==['tomato']);p.synced();q.synced();T('… the same on the other phone',[k for k,x in G(q).items() if x['on']]==['tomato'],G(q))
  p.js("d.restoreText(a)",bk);W(p,600);p.p.click('[data-a=bkok]');W(p,500);p.synced();q.synced();p.synced();T('restored on both phones',[[k for k,y in G(x).items() if y['on']] for x in(p,q)]==[['oats'],['oats']])
  p.js("A.reset({},Object.assign(document.createElement('button'),{textContent:'Reset',dataset:{a:'reset'}}))" if False else "const b=document.createElement('button');b.dataset.a='reset';b.textContent='Reset';A.reset({},b)");W(p,600);p.p.click('[data-a=hardok]');W(p,600);p.p.evaluate("()=>__d.sync()");W(p,900);r=ROWS[UA_]['data'];T('reset: the ticks are gone, also on the server',not (r.get('shop') or {}),r.get('shop'));q.p.evaluate("()=>__d.sync()");W(q,900);T('… and on the other phone',q.js("return Object.keys(S.shop||{}).length")==0,q.js("return S.shop"));T('no errors at the end',not p.errs+q.errs,p.errs+q.errs)
  # ---- offline
  p=start();p.ph['down']=True;op(p);tap(p,'oats');p.js("A.mclose()");p.reload();T('without a connection, after a restart',G(p)['oats']['on']);b.close()
print(f'{ok} ok, {bad} failed');sys.exit(bad>0)
