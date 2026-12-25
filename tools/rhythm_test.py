"""Weekly rhythm (v116) on the real page: card, sheet, number, pause, undo, deleting a workout, midnight, two phones (one still v112), offline, restart, backup, reset, 16-17 years, coach.
Real supabase.js, made-up server of workout_test.py.   Usage: python3 tools/rhythm_test.py <folder of v112> [folder for pictures]"""
import sys,os,json,datetime
here=os.path.dirname(os.path.abspath(__file__));old=sys.argv[1];shots=sys.argv[2] if len(sys.argv)>2 else None
w=open(here+'/workout_test.py').read();sys.argv=[here+'/workout_test.py',old];w=w[:w.index('srv=[]\ntry:')];__file__=here+'/workout_test.py'
exec(compile(w,__file__,'exec'))
NEW=HOOK.replace('uiBusy,','uiBusy,dayShow,get R(){return RHYTHM.calc(rhyO())},');OLD=HOOK
iso=lambda n:(datetime.date.today()-datetime.timedelta(days=n)).isoformat();wd=datetime.date.today().weekday()
def ses(*W):# W = workouts of each week, the last one is this week (only days up to today)
  L=[]
  for i,k in enumerate(reversed(W)):
    for j in range(k):L.append({'id':f's{i}_{j}','date':iso(wd+7*i-j),'name':'Upper A','tpl':'taa','rest':120,'notes':'','ex':[{'name':'Bench press','target':'3 × 8-10','sets':[{'w':'60','r':'8','done':True}]}]})
  return sorted(L,key=lambda s:s['date'])
srv=[]
with sync_playwright() as pw:
  b=pw.chromium.launch(args=['--ignore-certificate-errors','--proxy-server=direct://','--host-resolver-rules=MAP *.supabase.co 127.0.0.1:9'])
  HOOK=NEW;s=serve(copyapp(root,'ry'));HOOK=OLD;so=serve(copyapp(old,'ro'));url=f'http://127.0.0.1:{s.server_port}/index.html';ourl=f'http://127.0.0.1:{so.server_port}/index.html'
  def mk(S,**prof):
    d=data(UA_);k=d['p']['ka'];k['sessions']=S;k['profile'].update(prof);k['log']={x['date']:{'type':'train','items':[]} for x in S};return d
  def start(S,u=url,keep=False,**prof):
    d=mk(S,**prof)
    if not keep:alone();row(UA_,d=d['p']['ka'])
    p=Phone(b,u,UA_,d);p.synced();p.js("d.go('today')");p.p.wait_for_timeout(150);return p
  R=lambda p:p.js("const r=d.R;return {w:r.weeks,d:r.done,n:r.n,p:r.paused,s:r.list.map(x=>x.s).join(' ')}")
  card=lambda p:re.sub(r'\s+',' ',p.p.inner_text('.rhb'));sheet=lambda p:re.sub(r'\s+',' ',p.p.inner_text('#modal'));wt=lambda p,ms=450:p.p.wait_for_timeout(ms)
  def pic(p,n):
    if shots:os.makedirs(shots,exist_ok=True);p.p.screenshot(path=f'{shots}/{n}.png')
  K="return Object.keys(S.profile).filter(k=>/^rh/.test(k)&&S.profile[k])"
  p=start([]);T('new person: no harsh word',card(p)=='Weekly rhythm This week: 0 of 2',card(p));T('… nothing is written just by looking',p.js(K)==[])
  # the plan's number: rotating workout days = 2 here
  p=start(ses(2,2,2,1,0));T('one quieter week: kept',R(p)['w']==3,R(p));T('card','Weeks in a row: 3' in card(p),card(p));p.p.click('.rhb');wt(p);t=sheet(p);T('sheet: kindly','Last week was quieter. Your rhythm is kept.' in t and 'Quieter week, rhythm kept' in t,t);pic(p,'sheet_en');T('no blame, no red',not re.search(r'lost|broken|missed|failed|streak',t,re.I))
  p=start(ses(2,2,1,1,0));T('two quieter weeks, seen for the first time: no word about an end',R(p)['w']==0 and 'row' not in card(p),card(p));p.p.click('.rhb');wt(p);T('… also in the sheet','Reach this week’s number and a rhythm starts.' in sheet(p) and 'last two weeks' not in sheet(p),sheet(p))
  # number
  p=start(ses(2,2,2,0));p.p.click('.rhb');wt(p);p.p.click('[data-a=rhnum][data-v="5"]');wt(p);r=R(p);T('5 from this week, earlier weeks keep 2',r['n']==5 and r['w']==3,r);T('… offered: back to the plan','Use the number from my plan: 2' in sheet(p));p.p.click('.toast button');wt(p);T('undo: 2 again, nothing left behind',R(p)['n']==2 and p.js(K)==[],p.js(K));p.p.click('[data-a=rhnum][data-v="4"]');wt(p);p.p.click('[data-a=rhauto]');wt(p);T('back to the plan',R(p)['n']==2 and R(p)['w']==3)
  p.reload();T('after a restart the same',R(p)['n']==2 and R(p)['w']==3)
  # pause
  p=start(ses(2,2,0,0,0));p.p.click('.rhb');wt(p);p.p.fill('#rha',iso(wd+10));p.p.fill('#rhz',iso(wd+20));p.p.click('[data-a=rhpadd]');wt(p,100);T('last day before the first: said, nothing saved','not before it' in p.p.inner_text('#rhe') and p.js(K)==[])
  p.p.fill('#rha',iso(wd+14));p.p.fill('#rhz','');p.p.click('[data-a=rhpadd]');wt(p);r=R(p);T('pause from two weeks ago: the rhythm is back',r['w']==2 and r['p'],r);T('the card says it','Paused. Your rhythm is kept.' in card(p));T('no reason is asked or stored',p.js("return Object.entries(S.profile).filter(([k])=>k.startsWith('rhp:')).map(([k,v])=>Object.keys(v).sort().join())")==['a,at,b'])
  p.p.click('[data-a=rhpend]');wt(p);T('ended',not R(p)['p'] and R(p)['w']==2,R(p));p.p.click('.rhl [data-a=rhprm]');wt(p);T('removed',R(p)['w']==0);p.p.click('.toast button');wt(p);T('… undo',R(p)['w']==2);T('no errors',not p.errs,p.errs)
  # finishing, deleting, another plan
  p=start(ses(2,2,0));p.js(DO+"");n=R(p);T('finished today: counted',n['d']==1,n);T('… the plan’s number is remembered',len(p.js(K))==1);p.js("A.start({v:S.templates[1].id});S.active.ex.forEach(e=>e.sets.forEach(x=>{x.r='8';x.done=true}));A.fmexit();A.finish()");T('second workout of the day: still one day',R(p)['d']==1)
  w0=R(p)['w'];p.js("S.sessions=S.sessions.filter(x=>x.id!=='s1_0');d.save();d.go('today')");T('a deleted workout is recalculated',R(p)['w']<w0 and 'kept' in R(p)['s'],R(p))
  p=start(ses(2,2,2,0));p.js(DO);p.js("S.templates.push({id:'x1',name:'C',rot:true,ex:[]},{id:'x2',name:'D',rot:true,ex:[]});d.save();d.go('today')");T('a bigger plan: only from this week',R(p)['n']==4 and R(p)['w']==3,R(p))
  # cardio, no training, under 18, other days
  c=[{'id':f'c{i}','date':iso(wd+7-i),'name':'Running','cardio':True,'ex':[{'name':'Running','unit':'min','sets':[{'w':'','r':'30','done':True}]}]} for i in(0,2)]
  p=start(c,train=['gym','cardio'],cardio=['Running']);T('cardio counts for who does cardio',R(p)['w']==1,R(p));p=start(c);T('… not for who only does the gym',R(p)['w']==0)
  p=start(c,train=['cardio'],cardio=['Running'],am=2,act=1.38,sport=[{'k':'running','n':4,'min':30,'i':2,'on':True}]);T('without the gym: planned sessions of the sport',R(p)['n']==4,R(p))
  p=start([],train=[]);T('no training: no card',p.p.query_selector('.rhb') is None);p=start(ses(2,2,0),age=16,u18=1);T('16 years: own log, so the card is there','Weeks in a row: 2' in card(p));p.js("d.dayShow('"+iso(1)+"')");wt(p,300);T('another day: no card',p.p.query_selector('.rhb') is None)
  # midnight
  p=start([]);p.day(0,(23,50));p.js("A.start({v:S.templates[0].id})");p.day(0,(23,59));d0=p.js("return S.active.date");p.day(1,(0,30));p.js("S.active.ex.forEach(e=>e.sets.forEach(x=>{x.r='8';x.done=true}));A.fmexit();A.finish()");T('over midnight: the day it was started',p.js("return S.sessions.map(s=>s.date)")==[d0]);T('… one day',p.js("return d.R.list.reduce((a,x)=>a+x.done,0)")==1)
  # two phones, both offline
  p=start(ses(2,2,0));q=start(ses(2,2,0),keep=True);p.synced();q.synced();p.ph['down']=q.ph['down']=True
  p.js("A.rhy()");wt(p);p.p.click('[data-a=rhnum][data-v="5"]');wt(p,100);q.js("A.rhy()");wt(q);q.p.click('[data-a=rhnum][data-v="3"]');wt(q,100);q.p.click('[data-a=rhpadd]');wt(q,200);p.p.click('[data-a=rhpadd]');wt(p,200)
  p.ph['down']=q.ph['down']=False;p.synced();q.synced();p.synced();a,z=R(p),R(q);T('two phones offline: the same afterwards, the later number',a==z and a['n']==3 and a['p'],(a,z));T('… both pauses are there, no question',p.js("return Object.keys(S.profile).filter(k=>k.startsWith('rhp:')).length")==2 and p.ids()['conf']==q.ids()['conf']==0)
  # one phone still has v112
  p=start(ses(2,2,0));o=start(ses(2,2,0),ourl,keep=True);p.js("A.rhy()");wt(p);p.p.click('[data-a=rhnum][data-v="4"]');wt(p,100);p.p.click('[data-a=rhpadd]');wt(p,100);p.js("A.mclose()");p.synced();o.synced();o.js("S.profile.age=31;S.weights.push({date:d.today(),kg:79});d.save()");o.synced();p.synced();T('a phone with v112 in between: number and pause stay',R(p)['n']==4 and R(p)['p'] and p.js("return S.profile.age")==31,R(p));T('… no errors there',not o.errs,o.errs)
  # backup, reset, coach
  bk=p.js("return JSON.stringify(d.myAll())");p.js("A.rhy()");wt(p);p.p.click('[data-a=rhnum][data-v="6"]');wt(p);p.js("A.mclose();d.restoreText(a)",bk);wt(p);p.js("A.bkok()");wt(p);T('backup brings its number back',R(p)['n']==4,R(p));p.synced()
  p.js("const x=document.createElement('button');x.dataset.a='reset';x.textContent='x';A.reset(x.dataset,x)");wt(p);p.js("A.hardok()");wt(p);T('reset: the rhythm is gone too',p.js(K)==[]);T('… on the server too',p.synced() and not any(k.startswith('rh') and v for k,v in ROWS[UA_]['data']['profile'].items()),ROWS[UA_]['data']['profile'])
  # the coach's screen
  p=start(ses(2,2,2,0));ro=json.loads(p.js("return JSON.stringify(S)"));T('nothing about the rhythm in what a coach is shown','rhythm' not in re.search(r'function coachDetail.*?\n}',open(root+'/index.html').read()+'\n}',re.S)[0].lower())
  T('no errors at the end',not p.errs and not q.errs,p.errs+q.errs)
  p=start(ses(2,2,2,0));p.js("d.setLang('ar')") ;wt(p,900);pic(p,'today_ar');p.js("A.rhy()");wt(p);pic(p,'sheet_ar');p.js("A.mclose();d.setLang('lt')");wt(p,900);pic(p,'today_lt');p.js("A.rhy()");wt(p);pic(p,'sheet_lt');p.p.evaluate("()=>document.querySelector('.rhs').parentElement.scrollTo(0,9999)");wt(p,150);pic(p,'sheet_lt2');b.close()
print(f'passed {ok}, failed {bad}');sys.exit(bool(bad))
