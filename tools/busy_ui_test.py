"""Equipment busy (v117): a substitute for today only. Nothing in the plan, the order of days, "next time" and the advice changes; done sets stay with the original; superset, Undo, restart, midnight, finish / undo / reopen, sync, pain, dislikes.
Real page, made-up server of workout_test.py.   Usage: python3 tools/busy_ui_test.py [folder for pictures]"""
import sys,os,json
here=os.path.dirname(os.path.abspath(__file__));shots=sys.argv[1] if len(sys.argv)>1 else None
w=open(here+'/workout_test.py').read();sys.argv=[here+'/workout_test.py','-'];w=w[:w.index('srv=[]\ntry:')];__file__=here+'/workout_test.py'
exec(compile(w,__file__,'exec'));HOOK=HOOK.replace('uiBusy,','uiBusy,progress,nextTpl,')
SES=lambda i,name,ex:{'id':f's{i}','date':f'2026-12-{10+i:02}','name':name,'tpl':'taa','rest':120,'notes':'','b':['bench press','barbell row','lat pulldown'],'ex':ex}
E_=lambda n,w,r='10',k=3:{'name':n,'unit':'kg','target':'3 × 8-10','sets':[{'w':w,'r':r,'done':True} for _ in range(k)]}
try:
 with sync_playwright() as pw:
  b=pw.chromium.launch(args=['--ignore-certificate-errors','--proxy-server=direct://','--host-resolver-rules=MAP *.supabase.co 127.0.0.1:9']);sn=serve(copyapp(root,'bz'));url=f'http://127.0.0.1:{sn.server_port}/index.html'
  def old(ss=False):
    d=data(UA_);p=d['p']['ka'];p['sessions']=[SES(i,'Upper A',[E_('Bench press','100'),E_('Barbell row','80'),E_('Lat pulldown','60')]) for i in range(5)]
    if ss:p['templates'][0]['ex'][1]['ss']=True
    return d
  def start(d=None,**k):alone();d=d or old();row(UA_,d=d['p']['ka']);return Phone(b,url,UA_,d,**k)
  tx=lambda p,q:re.sub(r'\s+',' ',p.p.inner_text(q)).strip();pic=lambda p,n:shots and (os.makedirs(shots,exist_ok=True),p.p.screenshot(path=f'{shots}/{n}.png'))
  go=lambda p:(p.js("d.go('train','workout');A.start({v:'taa'})"),p.p.wait_for_timeout(350));L=lambda p:p.js("return S.active.ex.map(e=>[e.name,e.sub||'',e.sets.filter(x=>x.done).length,e.sets.filter(x=>!x.done&&!x.off).length,e.ss?1:0])")
  def one(p):p.p.click('#fm [data-a=fmdone]');p.p.wait_for_timeout(520);p.js("A.tskip()")
  def sw(p,n,i=0):p.p.click(f'#fm [data-a=busy][data-i="{i}"]');p.p.wait_for_timeout(450);p.p.click(f'[data-a=busyuse][data-v="{n}"]');p.p.wait_for_timeout(450)
  p=start();T0=p.js("return JSON.stringify([S.templates,S.program])");NX=p.js("return d.nextTpl().id");go(p);P0=p.js("return JSON.stringify(d.progress(S.active.ex[0],d.lastInfo('Bench press')))");pic(p,'guide')
  p.p.click('#fm [data-a=busy]');p.p.wait_for_timeout(450);t=tx(p,'#modal');T('sheet: same movement, other things, the plan stays','Dumbbell bench press' in t and 'Machine chest press' in t and 'Your plan stays' in t and 'Barbell row' not in t,t);pic(p,'sheet');p.js("A.mclose()");p.p.wait_for_timeout(300)
  # nothing done yet
  sw(p,'Machine chest press');T('swapped: three sets, the original remembered',L(p)[0]==['Machine chest press','Bench press',0,3,0],L(p));T('… no weight of the other machine',p.p.input_value('#fmw0') in('','0'),p.p.input_value('#fmw0'));T('… it says instead of what','Today instead of: Bench press' in tx(p,'#fmcur'),tx(p,'#fmcur'));pic(p,'swapped')
  p.p.click('.toast button');p.p.wait_for_timeout(200);T('Undo: the original with its weight',L(p)[0]==['Bench press','',0,3,0] and p.p.input_value('#fmw0')!='' ,L(p))
  # one set done first
  one(p);sw(p,'Machine chest press');T('a done set stays with the original',L(p)[:2]==[['Bench press','',1,0,0],['Machine chest press','Bench press',0,2,0]],L(p));T('guide goes on at set 2 of 3','Set 2 of 3' in tx(p,'#fmcur') and 'Machine chest press' in tx(p,'#fmcur'),tx(p,'#fmcur'))
  p.p.click('[data-a=fmback]');p.p.wait_for_timeout(300);T('Back opens the done set of the original','Bench press' in tx(p,'#fmcur') and L(p)[0][2]==0,(tx(p,'#fmcur'),L(p)));one(p)
  p.p.fill('#fmw0','50');p.p.fill('#fmr0','10');one(p);p.reload();p.p.wait_for_timeout(300);T('restart: the same place',L(p)[1]==['Machine chest press','Bench press',1,1,0] and 'Set 3 of 3' in tx(p,'#fmcur'),(L(p),tx(p,'#fmcur')));T('list: places without a set are not shown',(p.js("A.fmexit()"),p.p.wait_for_timeout(300),p.p.locator('.srow[data-key^="s-1-"]').count())[2]==2);pic(p,'list')
  T('list: it says instead of what, no advice','Today instead of: Bench press' in p.p.inner_text('#app') and 'First time' in p.p.inner_text('#app'))
  p.synced();T('synced as it is',ROWS[UA_]['data']['active']['ex'][1]['sub']=='Bench press');p.js("S.active.ex.forEach(e=>e.sets.forEach(x=>{if(!x.off&&!x.done){x.w=x.w||'50';x.r='10';x.done=true}}));A.finish()");p.p.wait_for_timeout(200)
  q=p.js("return S.sessions[S.sessions.length-1].ex.map(e=>[e.name,e.sub||'',e.sets.length])");T('finished: both, only done sets',q[:2]==[['Bench press','',1],['Machine chest press','Bench press',2]],q);T('nothing left of the empty places','"off"' not in json.dumps(p.js("return S.sessions")))
  T('plan and program unchanged',p.js("return JSON.stringify([S.templates,S.program])")==T0);T('the order of days as after any workout',p.js("return d.nextTpl().id")==NX=='tba')
  T('last time of the substitute alone: none',p.js("return d.lastInfo('Machine chest press')||null") is None)
  # next time
  p.day(3);p.js("A.start({v:'taa'})");p.p.wait_for_timeout(300);T('next time: the original, once, no substitute',[x[0] for x in L(p)]==['Bench press','Barbell row','Lat pulldown'],L(p));sw(p,'Machine chest press');T('substitute again: its own last weight',p.p.input_value('#fmw0')=='50',p.p.input_value('#fmw0'));T('… last time is shown','50×10' in tx(p,'#fmcur'),tx(p,'#fmcur'));p.js("A.fmexit();A.discard({},null)")
  # a whole exercise with the substitute: advice for the original as if it was not trained
  p=start();go(p);sw(p,'Dumbbell bench press');p.js("S.active.ex.forEach(e=>e.sets.forEach(x=>{x.w='200';x.r='10';x.done=true}));A.fmexit();A.finish()");p.day(3);p.js("A.start({v:'taa'})");T('advice of the original unchanged',p.js("return JSON.stringify(d.progress(S.active.ex[0],d.lastInfo('Bench press')))")==P0 and L(p)[0][0]=='Bench press' and len(L(p))==3,(P0,L(p)));p.js("A.fmexit();A.discard({},null)")
  # finish, Undo, reopen without the copy
  p=start();go(p);one(p);sw(p,'Machine chest press');p.p.fill('#fmw0','50');one(p);b0=L(p);p.js("A.fmexit();A.finish()");i=p.js("return S.sessions[S.sessions.length-1].id");p.js("A.reopen({v:a})",i);T('finish + Undo: as before',L(p)==b0,(b0,L(p)));p.js("A.fmexit();A.finish();S.last=null;A.reopen({v:a})",i);T('reopened without the copy: the original does not start again',[x for x in L(p) if x[0]=='Bench press']==[['Bench press','',1,0,0]] and [x[:3] for x in L(p) if x[1]]==[['Machine chest press','Bench press',1]],L(p))
  # untouched after reopening, a new day: back in the history as it was finished
  h=p.js("return JSON.stringify(JSON.parse(S.active.fin).s.ex)");p.day(1);p.reload();T('put away the next day: the finished record',p.js("return JSON.stringify(S.sessions.find(x=>x.id===a).ex)",i)==h,(h,p.js("return JSON.stringify(S.sessions.find(x=>x.id===a))",i)))
  # left unfinished over midnight
  p=start();go(p);one(p);sw(p,'Machine chest press');b0=L(p);i=p.ids()['act'];p.day(1);p.reload();T('unfinished over midnight: kept with the substitute',p.ids()['open']==[i] and p.js("return S.open[0].ex[1].sub")=='Bench press');T('… today starts with the plan',[x[0] for x in (p.js("d.go('train','workout');A.start({v:'taa'})"),L(p))[1]]==['Bench press','Barbell row','Lat pulldown'],L(p))
  # superset
  p=start(old(1),w=320,h=568);go(p);one(p);pic(p,'superset');sw(p,'Machine chest press',0);pic(p,'superset2');T('superset: linked, in step',L(p)==[['Bench press','',1,0,0],['Machine chest press','Bench press',0,2,0],['Barbell row','',1,2,1],['Lat pulldown','',0,3,0]],L(p));T('… round 2 of 3 with both','Round 2 of 3' in tx(p,'#fmcur') and 'Machine chest press' in tx(p,'#fmcur') and 'Barbell row' in tx(p,'#fmcur'),tx(p,'#fmcur'))
  p.js("S.active.ex.forEach(e=>e.sets.forEach(x=>{if(!x.off){x.w=x.w||'40';x.r='10';x.done=true}}));A.fmexit();A.finish()");p.day(3);p.js("A.start({v:'taa'})");T('superset next time: the plan',L(p)==[['Bench press','',0,3,0],['Barbell row','',0,3,1],['Lat pulldown','',0,3,0]],L(p))
  # the second one of a superset, an exercise that is not in the plan
  p=start(old(1));go(p);one(p);sw(p,'Seated cable row',1);T('second of a superset: the link stays',[x[0:2]+x[4:] for x in L(p)]==[['Barbell row','',0],['Bench press','',0],['Seated cable row','Barbell row',1],['Lat pulldown','',0]],L(p));p.p.click('.toast button');p.p.wait_for_timeout(200);T('… Undo',L(p)[:2]==[['Bench press','',1,2,0],['Barbell row','',1,2,1]],L(p))
  d=old();d['p']['ka']['sessions'][-1]['ex'].append(E_('Leg press','120'));p=start(d);go(p);p.js("A.fmexit();A.busyuse({i:3,v:'Hack squat'});S.active.ex.forEach(e=>e.sets.forEach(x=>{x.w='40';x.r='10';x.done=true}));A.finish()");p.day(3);p.js("A.start({v:'taa'})");T('an exercise added last time comes back itself',L(p)[-1][0]=='Leg press' and len(L(p))==4,L(p))
  # pain, dislikes, place, twice
  p=start();p.js("d.hSet({pain:['s']});A.start({v:'taa'});A.fmexit();A.busy({i:0})");p.p.wait_for_timeout(400);T('painful shoulder: no press is offered, it says what to do','come back' in tx(p,'#modal') and p.p.locator('[data-a=busyuse]').count()==0,tx(p,'#modal'));p.js("A.mclose();d.hSet({pain:[]});S.profile.bg={eq:'home'};A.busy({i:0})");p.p.wait_for_timeout(400);T('at home: only the body',p.js("return [...document.querySelectorAll('[data-a=busyuse]')].every(x=>/push-up/i.test(x.dataset.v))"));p.js("A.mclose();S.profile.bg={eq:'gym'};A.busyuse({i:0,v:'Machine chest press'});A.busy({i:0})");p.p.wait_for_timeout(400);T('a substitute can go back to the original',p.p.locator('[data-a=busyuse]').first.get_attribute('data-v')=='Bench press');p.p.locator('[data-a=busyuse]').first.click();p.p.wait_for_timeout(300);T('… and is the original again',L(p)[0][:2]==['Bench press',''],L(p));T('a double tap does nothing',(p.js("A.busyuse({i:0,v:'Bench press'})"),L(p)[0][:2])[1]==['Bench press',''])
  # two phones
  p.synced();d=json.loads(p.p.evaluate("()=>localStorage.getItem('ironbook.v2')"));Q=Phone(b,url,UA_,d);Q.synced();p.synced();p.js("A.busyuse({i:0,v:'Machine chest press'})");p.synced();Q.synced();T('the other phone gets it',Q.js("return S.active&&S.active.ex[0].sub")=='Bench press',(ROWS[UA_]['data']['active']['ex'][0]['name'],L(Q),L(p),p.js('return d.synced()')));T('no question about it',not Q.ids()['conf'] and not p.ids()['conf']);T('no errors',not p.errs and not Q.errs,p.errs+Q.errs)
  p=start(w=320,h=568);p.js("d.setLang('ar')");p.p.wait_for_timeout(600);go(p);sw(p,'Machine chest press');pic(p,'ar');T('an earlier day: no button',(p.js("A.fmexit();A.discard({},null);A.start({v:'taa',d:'2026-12-08'})"),p.p.wait_for_timeout(300),p.p.locator('[data-a=busy]').count())[2]==0);T('no errors at the end',not p.errs,p.errs);b.close()
finally:pass
print(f'passed {ok}, failed {bad}');sys.exit(bool(bad))
