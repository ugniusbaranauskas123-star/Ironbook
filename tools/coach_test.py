"""Plans a coach sends to a client: made, sent, received, changed, taken back; own plans never touched.
Runs the real page against a made-up server (the helpers of workout_test.py). The rules of the real table: docs/supabase-coach-plans.sql.
Usage: python3 tools/coach_test.py [folder for pictures]"""
import sys,os
here=os.path.dirname(os.path.abspath(__file__));shots=sys.argv[1] if len(sys.argv)>1 else '';sys.argv=[here+'/workout_test.py','-']
src=open(here+'/workout_test.py').read();exec(compile(src[:src.index('\nsrv=[]\ntry:')].replace("os.path.abspath(__file__)","'"+here+"/x'"),'helpers','exec'))
HOOK=HOOK.replace('window.__d={','window.__d={get CL(){return CL},get COP(){return COP},coPull,coList:()=>coList(coCl()),coDr,nextTpl,planFor,setMe,V,get sel(){return coachSel},pull:()=>{coAt=0;return coPull()},macros,food,')
C,K='00000000-0000-4000-8000-00000000000c','00000000-0000-4000-8000-00000000000a';PL={};mode={'v':'ok'};old_api=api
def api(ph):
  base=old_api(ph);CO={'access-control-allow-origin':'*','access-control-allow-headers':'*','access-control-allow-methods':'*'}
  def f(r):
    q=r.request;u=U.urlparse(q.url);Q=U.parse_qs(u.query)
    if ph['down'] or q.method=='OPTIONS':return base(r)
    J=lambda o,s=200:r.fulfill(status=s,headers={**CO,'content-type':'application/json'},body=json.dumps(o))
    tok=q.headers.get('authorization','').split('.');me=json.loads(base64.urlsafe_b64decode(tok[1]+'=='))['sub'] if len(tok)>1 else None
    if '/rpc/my_coach' in u.path:return J('Coach')
    if '/rpc/leave_coach' in u.path:ROWS[me]['coach_id']=None;return J(None)
    if '/rest/v1/profiles' in u.path and q.method=='GET' and 'coach_id' in Q:return J([copy.deepcopy(x) for x in ROWS.values() if x['coach_id']==me])
    if '/rest/v1/coach_plans' in u.path:
      if mode['v']=='none':return J({'code':'PGRST205','message':'Could not find the table'},404)
      if q.method=='GET':
        L=[x for x in PL.values() if x['coach_id']==me or x['client_id']==me and ROWS[me]['coach_id']==x['coach_id']]
        for k in('client_id','coach_id'):
          if k in Q:L=[x for x in L if 'eq.'+x[k]==Q[k][0]]
        return J(shuffle(L))
      b=json.loads(q.post_data);b=b[0] if isinstance(b,list) else b
      if b['coach_id']!=me or ROWS[b['client_id']]['coach_id']!=me:return J({'code':'42501','message':'new row violates row-level security policy'},403)
      N[0]+=1;PL[b['id']]={**b,'updated_at':(datetime.datetime(2026,12,26,12)+datetime.timedelta(seconds=N[0])).strftime('%Y-%m-%dT%H:%M:%S.%f')+'+00:00'};return J([PL[b['id']]],201)
    return base(r)
  return f
def setup(age=30):
  alone();ROWS.clear();PL.clear();mode['v']='ok';row(C,'c');row(K,'k');ROWS[C].update(role='coach',coach_code='IRON-X');ROWS[K].update(coach_id=C)
  dk=data(K,'k');dk['p']['kk']['profile']['age']=age;dk['p']['kk']['plans']=[{'id':'own','name':'Mine','type':'train','meals':[{'name':'Lunch','items':[{'food':'rice','g':100}]}]}];ROWS[K]['data']={**copy.deepcopy(dk['p']['kk']),'sy':1}
  dc=data(C,'c');dc['p']['kc']['custom']=[{'id':'uown1','name':'Coach bar <b>','kcal':400,'p':30,'c':40,'f':12}];dc['p']['kc']['plans']=[{'id':'cp','name':'Bulk day','type':'train','auto':{'meals':4,'diet':['all']},'meals':[{'name':'Lunch','items':[{'food':'uown1','g':50}]}]}];ROWS[C]['data']={**copy.deepcopy(dc['p']['kc']),'sy':1};return dc,dk
def coach(b,url,dc,**k):
  p=Phone(b,url,C,dc,**k);p.synced();p.js("d.go('coach')");p.p.wait_for_selector('.ccard:not([disabled])');p.p.click('.ccard');p.p.wait_for_function("()=>Array.isArray(__d.COP['"+K+"'])||__d.COP['"+K+"']==='off'");p.p.wait_for_timeout(250);return p
def pic(p,n):
  if shots:os.makedirs(shots,exist_ok=True);p.p.wait_for_timeout(600);p.p.screenshot(path=f'{shots}/{n}.png')
def click(p,s):p.p.locator(s).first.click();p.p.wait_for_timeout(420)
def sent(p):
  for i in range(80):
    if not p.js("return Object.keys(d.coDr()).length") :return True
    p.p.wait_for_timeout(50)
def pull(p):p.synced();p.p.evaluate("()=>__d.pull()");p.p.wait_for_timeout(120)
nm="return S.templates.map(t=>t.name)";st="return d.coList().map(x=>[x.data.name,x.st])"
try:
 with sync_playwright() as pw:
  b=pw.chromium.launch(args=['--ignore-certificate-errors','--proxy-server=direct://','--host-resolver-rules=MAP *.supabase.co 127.0.0.1:9']);sn=serve(copyapp(root,'new'));url=f'http://127.0.0.1:{sn.server_port}/index.html'
  dc,dk=setup();p=coach(b,url,dc);pic(p,'1-empty');before=p.js("return JSON.stringify([S.templates,S.plans])")
  # a new workout day, by hand
  click(p,'[data-a=coadd]');pic(p,'2-add');click(p,'[data-a=conew][data-k=workout]');click(p,'[data-a=edadd]');click(p,'[data-a=mxpick][data-v="Bench press"]');click(p,'[data-a=mxpick][data-v="Dips"]') if p.p.locator('[data-a=mxpick][data-v="Dips"]').count() else p.js("A.mxpick({v:'Dips'})");click(p,'[data-a=xadd]');p.p.fill('[data-ed=name]','Push');p.p.fill('[data-ed=reps][data-j="1"]','6-8');pic(p,'3-workout');click(p,'.pfoot [data-a=mclose]')
  T('draft, not sent by itself',p.js(st)==[['Push','Not sent yet']] and not PL,p.js(st))
  # a new meal plan, by hand
  click(p,'[data-a=coadd]');click(p,'[data-a=conew][data-k=meal]');click(p,'[data-a=cmfood][data-j="1"]');p.js("A.mpick({v:'banana'});A.mpick({v:'uown1'})");click(p,'[data-a=mok]');p.p.fill('[data-cm=name]','Cut day');p.p.fill('[data-cm=g][data-k="0"]','200');pic(p,'4-meal');click(p,'.pfoot [data-a=mclose]');pic(p,'5-drafts')
  T('meal draft',p.js(st)==[['Push','Not sent yet'],['Cut day','Not sent yet']],p.js(st));p.reload();p.js("d.go('coach')");p.p.wait_for_selector('.ccard:not([disabled])');p.p.click('.ccard');p.p.wait_for_timeout(900);T('drafts survive a restart',len(p.js(st))==2,p.js(st))
  T("the coach's own plans stay as they were",p.js("return JSON.stringify([S.templates,S.plans])")==before)
  # nothing without the button; offline says so and keeps the drafts
  p.ph['down']=True;click(p,'[data-a=cosend]');p.p.wait_for_timeout(400);T('offline: drafts stay',len(p.js("return Object.keys(d.coDr())"))==2 and p.p.locator('.toast').count()==1);p.ph['down']=False
  click(p,'[data-a=cosend]');T('sent',bool(sent(p)) and len(PL)==2 and [x[1] for x in p.js(st)]==['Sent, not received yet']*2,p.js(st));pic(p,'6-sent')
  # the client
  k=Phone(b,url,K,dk);pull(k);T('client: day came, own stay',k.js(nm)==['Upper A','Lower A','Push'],k.js(nm));T('client: plan came, own stays',k.js("return S.plans.map(x=>x.name)")==['Cut day','Mine']);T('client: own food of the coach',k.js("return S.custom.map(f=>f.name)")==['Coach bar <b>'] and round(k.js("return d.macros(S.plans[0].meals[1].items).kcal"))>500,k.js("return S.custom"))
  T('no markup from outside',k.p.evaluate("()=>!document.querySelector('.fnm b')"));T("the coach's day is next",k.js("return d.nextTpl().name")=='Push');T("the coach's plan is used",k.js("return d.planFor('train').name")=='Cut day')
  k.js("d.go('train','program')");pic(k,'7-client-train');k.js("d.go('train','workout')");pic(k,'8-client-start');k.js("d.go('diet','plans')");pic(k,'9-client-diet');T('label',k.p.locator('.cot').count()==1)
  T('synced',k.synced() and any(t['name']=='Push' for t in ROWS[K]['data']['templates']));p.js("A.cref()");p.p.wait_for_timeout(900);T('coach sees Received',[x[1] for x in p.js(st)]==['Received']*2,p.js(st));pic(p,'10-received')
  # opened without a change: no draft; a change: again a draft, then replaced at the client
  click(p,'[data-a=coed]');click(p,'.pfoot [data-a=mclose]');T('opened only: no draft',p.js("return Object.keys(d.coDr()).length")==0)
  click(p,'[data-a=coed]');p.p.fill('[data-ed=sets][data-j="0"]','5');click(p,'.pfoot [data-a=mclose]');T('changed',p.js(st)[0][1]=='Changes not sent');click(p,'[data-a=cosend]');sent(p);pull(k)
  T('client: replaced, not doubled',k.js(nm)==['Upper A','Lower A','Push'] and k.js("return +S.templates[2].ex[0].sets")==5,k.js(nm))
  # the client trains with it, changes it; a newer version keeps the changed one as an own copy
  k.js("A.start({v:d.nextTpl().id});S.active.ex.forEach(e=>e.sets.forEach(x=>{x.w='50';x.r='8';x.done=true}));A.fmexit();A.finish()");k.js("S.templates[2].ex.pop();d.save()");click(p,'[data-a=coed]');p.p.fill('[data-ed=sets][data-j="0"]','4');click(p,'.pfoot [data-a=mclose]');click(p,'[data-a=cosend]');sent(p);pull(k)
  T('changed by the client: kept as a copy',k.js(nm)==['Upper A','Lower A','Push','Push (copy)'] and k.js("return S.templates.map(t=>t.ex.length)")[2:]==[2,1],k.js(nm));T('history stays',k.js("return S.sessions.length")==1)
  # another program replaces only the own days
  k.js("A.setprog({v:'ppl'},document.createElement('button'))");k.p.wait_for_timeout(300);k.js("A.pguse()");T("another program: the coach's day stays",'Push' in k.js(nm) and 'Upper A' not in k.js(nm) and k.js("return S.templates.filter(t=>t.co).length")==1,k.js(nm))
  # deleted by the client: does not come back by itself
  k.js("A.mclose();S.plans=S.plans.filter(x=>x.name!=='Cut day');d.save()");pull(k);T('deleted by the client stays deleted',k.js("return S.plans.map(x=>x.name)")==['Mine'])
  # taken back and Undo
  p.js("document.querySelectorAll('.toast').forEach(t=>t.remove())");click(p,'[data-a=codel]');p.p.wait_for_timeout(300);pull(k);T('taken back',k.js("return S.templates.filter(t=>t.co).length")==0 and len(p.js(st))==1,(k.js(nm),p.js(st)));click(p,'.toast button');p.p.wait_for_timeout(300);pull(k);T('Undo: back at the client',k.js("return S.templates.filter(t=>t.co).length")==1 and len(p.js(st))==2)
  # leaving the coach: plans stay, without the label; the coach cannot send any more
  n=len(k.js(nm));ROWS[K]['coach_id']=None;k.reload();pull(k);T('after leaving: own now',len(k.js(nm))==n and k.js("d.go('train','program');return document.querySelectorAll('.cot').length")==0,k.js(nm))
  click(p,'[data-a=coed]');p.p.fill('[data-ed=sets][data-j="0"]','3');click(p,'.pfoot [data-a=mclose]');click(p,'[data-a=cosend]');p.p.wait_for_timeout(400);T('after leaving: refused, draft stays','no longer connected' in p.p.inner_text('.toast') and len(p.js("return Object.keys(d.coDr())"))==1)
  T('no errors',not p.errs+k.errs,p.errs+k.errs)
  # from own plans, all days at once, two phones of the client, 16-17 years old
  dc,dk=setup(17);p=coach(b,url,dc);click(p,'[data-a=coadd]');click(p,'[data-a=coall]');T('all days',[x[0] for x in p.js(st)]==['Upper A','Lower A'],p.js(st));click(p,'[data-a=coadd]');click(p,'[data-a=copick][data-k=meal]');click(p,'.pfoot [data-a=mclose]');click(p,'[data-a=cosend]');sent(p);T('three sent',len(PL)==3 and 'auto' not in json.dumps(list(PL.values())))
  k=Phone(b,url,K,dk);k2=Phone(b,url,K,copy.deepcopy(dk));k.ph['down']=k2.ph['down']=False;pull(k);pull(k2);k.synced();k2.synced();k.synced();a,c=[json.dumps(x.js("const o=L=>L.slice().sort((a,b)=>a.id<b.id?-1:1);return [o(S.templates),o(S.plans),S.conf||[]]"),sort_keys=True) for x in(k,k2)];T('two phones: the same, nothing to choose',a==c and json.loads(a)[2]==[] and len(json.loads(a)[0])==4,[(x["id"],y["id"]) for q in(0,1) for x,y in zip(json.loads(a)[q],json.loads(c)[q])]+[json.loads(a)[2],json.loads(c)[2]])
  T('17: days and meals, no target',k.js("return d.planFor('train').name")=='Bulk day' and k.js("d.go('diet','plans');return !document.querySelector('[data-a=gen]')"));T('order of the days',k.js("return d.nextTpl().name")=='Upper A' and k.js("return !!d.nextTpl().co"));pic(k,'11-client-17')
  # the table is not there yet
  dc,dk=setup();mode['v']='none';p=coach(b,url,dc);T('table missing: said plainly','not switched on' in p.p.inner_text('#cpl'));k=Phone(b,url,K,dk);pull(k);T('table missing: the client notices nothing',k.synced() and not k.errs and k.js(nm)==['Upper A','Lower A'])
  # bad data from the server does nothing
  mode['v']='ok';now='2027-01-01T00:00:00+00:00'
  for i,d in enumerate([None,{},{'ex':'x'},{'ex':[{'sets':9}]},{'meals':[{'items':[{'food':'"><img>','g':5}]}]},{'name':'ok','ex':[{'name':'A','sets':'999','reps':None}]}]):i=str(i);PL[i]={'id':'bad'+i,'coach_id':C,'client_id':K,'kind':'meal' if d and 'meals' in d else 'workout','data':d,'off':False,'updated_at':now}
  pull(k);T('bad rows are left out',k.js("return S.templates.slice(2).map(t=>[t.name,t.ex[0].sets])")==[['ok',20]] and k.js("return S.plans.length")==1 and not k.errs,(k.js(nm),k.errs))
  T('no errors 2',not p.errs,p.errs);b.close()
finally:pass
print(ok,'ok',bad,'bad');sys.exit(bad>0)
