"""Personal records (v118): said right when the set is done, always worked out from the workouts, safe for beginners. The rule is written a second time here (REF): change both.
Real page, made-up server of workout_test.py.   Usage: python3 tools/record_test.py [folder for pictures]"""
import sys,os,json,random
here=os.path.dirname(os.path.abspath(__file__));shots=sys.argv[1] if len(sys.argv)>1 else None
w=open(here+'/workout_test.py').read();sys.argv=[here+'/workout_test.py','-'];w=w[:w.index('srv=[]\ntry:')];__file__=here+'/workout_test.py'
exec(compile(w,__file__,'exec'));HOOK=HOOK.replace('uiBusy,','uiBusy,prSets,')
def E_(n,L,t='3 × 8-10',**k):return {'name':n,'unit':'kg','target':t,'sets':[{'w':str(a),'r':str(c),'done':True} for a,c in L],**k}
def SES(i,ex,**k):return {'id':f's{i}','date':f'2026-12-{1+i:02}','name':'Upper A','tpl':'taa','rest':120,'notes':'','ex':ex,**k}
def REF(before,sets,lo,beg):# before: list of (w,r) of earlier workouts; sets of this one
  out=[];B=list(before)
  for w,r in sets:
    top=max(x for x,_ in B) if B else None;k=''
    if B and before and r>=(5 if beg else 1):
      m=max([q for x,q in B if x>=w] or [0])
      if w>top:k='w' if r>=max(lo,5 if beg else 1) and (w<=top*1.5 if top else w<=60) else ''
      elif any(x==w for x,_ in B) and m<r<=m*2+5:k='r'
    out.append(k);B.append((w,r))
  return out
try:
 with sync_playwright() as pw:
  b=pw.chromium.launch(args=['--ignore-certificate-errors','--proxy-server=direct://','--host-resolver-rules=MAP *.supabase.co 127.0.0.1:9']);sn=serve(copyapp(root,'rc'));url=f'http://127.0.0.1:{sn.server_port}/index.html'
  def mk(ses,tpl=None,**pr):d=data(UA_);p=d['p']['ka'];p['sessions']=ses;p['profile'].update(pr);p['templates'][0]['ex']=[{'name':n,'sets':3,'reps':'8-10'} for n in(tpl or ['Bench press','Barbell row','Lat pulldown'])];return d
  hist=lambda n=6:[SES(i,[E_('Bench press',[(100,8),(100,8),(95,10)]),E_('Barbell row',[(80,8)]*3),E_('Lat pulldown',[(60,8)]*3)]) for i in range(n)]
  def start(d,**k):alone();row(UA_,d=d['p']['ka']);return Phone(b,url,UA_,d,**k)
  tx=lambda p,q:re.sub(r'\s+',' ',p.p.inner_text(q)).strip();pic=lambda p,n:shots and (os.makedirs(shots,exist_ok=True),p.p.screenshot(path=f'{shots}/{n}.png'))
  go=lambda p:(p.js("d.go('train','workout');A.start({v:'taa'})"),p.p.wait_for_timeout(350))
  def one(p,w=None,r=None):
    if w is not None:p.p.fill('#fmw0',str(w))
    if r is not None:p.p.fill('#fmr0',str(r))
    p.p.evaluate("()=>document.querySelectorAll('.toast').forEach(t=>t.remove())");p.p.click('#fm [data-a=fmdone]');p.p.wait_for_timeout(80);t=p.p.locator('.toast.pr');s=t.first.inner_text().strip() if t.count() else '';p.p.wait_for_timeout(500);p.js("A.tskip()");return s
  # ---- guide
  p=start(mk(hist()));go(p);s=one(p,100,8);T('the same as before: nothing',s=='',s);s=one(p,102.5,8);T('heavier: said at once','Personal record: Bench press · 102.5 kg × 8' in s,s);T('… a cup beside the set',p.p.locator('#fm .prc').count()==1);p.p.click('[data-a=fmback]');p.p.wait_for_timeout(300);T('taken back: the marker is gone',p.p.locator('#fm .prc').count()==0 and p.js("return d.prSets(S.active).size")==0);s=one(p);T('the same set again: not said twice',s=='' and p.js("return d.prSets(S.active).size")==1,s)
  s=one(p,100,9);T('more reps with the same weight',' 100 kg × 9' in s,s);p.reload();p.p.wait_for_timeout(300);T('restart: no message again, the marker stays',p.p.locator('.toast.pr').count()==0 and p.js("return d.prSets(S.active).size")==2);p.js("A.fmexit()");p.p.wait_for_timeout(300);T('list: which sets','Personal record · 102.5 kg × 8, 100 kg × 9' in tx(p,'#app'),tx(p,'#app')[:600]);p.p.evaluate("()=>document.querySelector('.prl').scrollIntoView({block:'center'})");pic(p,'list')
  p.p.click('[data-a=setdone][data-i="0"][data-j="1"]');p.p.wait_for_timeout(100);T('list: unticked, gone','102.5 kg × 8' not in tx(p,'#app'));p.p.fill('[data-c=setw][data-i="0"][data-j="1"]','105');p.p.evaluate("()=>document.activeElement.blur()");p.p.click('[data-a=setdone][data-i="0"][data-j="1"]');p.p.wait_for_timeout(100);t=p.p.locator('.toast.pr');T('list: ticked, said',t.count()==1 and '105 kg × 8' in t.inner_text(),t.count() and t.inner_text())
  p.js("A.finish()");p.p.wait_for_timeout(200);i=p.js("return S.sessions[S.sessions.length-1].id");T('nothing stored','"pr"' not in json.dumps(p.js("return S.sessions")) and 'ecord' not in json.dumps(p.js("return S")));o=lambda:(p.hist(),p.opened(i))[1]
  T('history: the marker','Personal record · 105 kg × 8, 100 kg × 9' in re.sub(r'\s+',' ',o()),o());pic(p,'history');p.js("S.sessions[S.sessions.length-1].ex[0].sets[1].w='90';d.save();d.render()");T('corrected: only what is left','105' not in p.p.inner_text('.prl') and '100 kg × 9' in p.p.inner_text('.prl'));p.js("S.sessions.unshift({id:'z',date:'2026-11-01',name:'x',ex:[{name:'Bench press',unit:'kg',target:'',sets:[{w:'120',r:'12',done:true}]}]});d.save();d.render()");T('an older, better workout added: no record any more',p.p.locator('.hx .prl').count()==0);p.js("S.sessions=S.sessions.filter(x=>x.id!=='z');d.save();d.render()");T('… deleted: it is one again',p.p.locator('.hx .prl').count()==1);T('no errors',not p.errs,p.errs)
  # ---- first time, slips, special exercises
  p=start(mk(hist()))
  chk=lambda ex,past,sets,**k:p.js("const [n,P,L,t,o]=a;S.sessions=P.map((q,i)=>({id:'q'+i,date:'2026-11-'+String(10+i),name:'x',ex:[{name:n,unit:o.unit||'kg',target:t,sets:q.map(([w,r])=>({w:w===0?'':String(w),r:String(r),done:true}))}]})).concat(S.sessions.filter(s=>s.id[0]==='s').map(s=>({...s,ex:[]})));S.active={id:'act',t0:Date.now(),date:d.today(),name:'x',ex:[{name:n,unit:o.unit||'kg',target:t,...(o.sub?{sub:o.sub}:{}),sets:L.map(([w,r,no])=>({w:w===0?'':String(w),r:String(r),done:!no}))}]};if(o.beg)S.program='beginner';else S.program='ul';const M=d.prSets(S.active);return S.active.ex[0].sets.map(x=>M.get(x)||'')",[ex,past,sets,k.pop('t','3 × 8-10'),k])
  T('first workout with an exercise: only the base',chk('Leg press',[],[(200,10),(220,10)])==['',''])
  T('body weight: more repetitions',chk('Pull-up',[[(0,8)]],[(0,8),(0,9)])==['','r']);T('added weight on body weight',chk('Pull-up',[[(0,8)]],[(5,8)])==['w']);T('assisted, seconds, cardio: never',chk('Assisted pull-up',[[(20,8)]],[(30,12)])==[''] and chk('Plank',[[(0,30)]],[(0,40)])==[''] and chk('Running',[[(5,30)]],[(8,40)],unit='min')==[''])
  T('a slip of the finger (1000 kg): nothing',chk('Bench press',[[(100,8)]],[(1000,8)])==['']);T('80 reps instead of 8: nothing',chk('Bench press',[[(100,8)]],[(100,80)])==['']);T('heavier but far under the goal: nothing',chk('Bench press',[[(100,8)]],[(120,2)])==['']);T('goal 3-5: three heavier reps count',chk('Bench press',[[(100,8)]],[(120,3)],t='4 × 3-5')==['w']);T('not ticked: nothing',chk('Bench press',[[(100,8)]],[(105,8,1)])==['']);T('lighter with more reps than a heavier set: only then',chk('Bench press',[[(100,8),(90,8)]],[(90,8),(90,9)])==['','r'])
  T('beginner: one heavy rep is never praised',chk('Bench press',[[(40,8)]],[(50,1),(50,4),(45,8)],t='3 × 1',beg=1)==['','',''] and chk('Bench press',[[(40,8)]],[(45,5)],t='3 × 5',beg=1)==['w']);T('a substitute has its own records',chk('Machine chest press',[[(50,8)]],[(55,8)],sub='Bench press')==['w'])
  random.seed(5);bad0=0
  for q in range(300):
    past=[[(random.choice([0,20,40,42.5,45,60]),random.randint(1,14)) for _ in range(random.randint(1,3))] for _ in range(random.randint(0,3))];sets=[(random.choice([0,20,40,42.5,45,47.5,60,65,100]),random.randint(1,30)) for _ in range(random.randint(1,4))];lo,beg=random.choice([3,8]),random.choice([0,1]);x=chk('Bench press',past,sets,t=f'3 × {lo}-{lo+2}',beg=beg);y=REF([z for s in past for z in s],sets,lo,beg)
    if x!=y:bad0+=1;print(past,sets,lo,beg,x,y)
  T('300 random histories as in the second calculation',bad0==0,bad0)
  # ---- beginners
  h=hist();d=mk(h);d['p']['ka']['program']='beginner';p=start(d);p.js("d.go('train','progress')");p.p.wait_for_timeout(700);t=tx(p,'#app');T('beginner, progress: no 1RM','1RM' not in t and 'max' not in t and 'heaviest set' in t and 'The heaviest set of each workout' in t,t);T('… the heaviest set and its best reps','80 kg' in t or '100 kg' in t,t);pic(p,'progress');p=start(mk(hist()));p.js("d.go('train','progress')");p.p.wait_for_timeout(500);T('everybody else: as before','est. 1RM' in tx(p,'#app'))
  # ---- two workouts on a day, an open one over midnight, superset
  h=hist(5);h+=[SES(9,[E_('Bench press',[(105,8)])]),{**SES(9,[E_('Bench press',[(105,8)])]),'id':'s9b'}];p=start(mk(h));T('two on one day: only the first is the record',p.js("return [S.sessions[5],S.sessions[6]].map(s=>d.prSets(s).size)")==[1,0]);p.js("d.go('train','workout');S.templates[0].ex[1].ss=true;A.start({v:'taa'})");p.p.wait_for_timeout(300);p.p.fill('#fmw0','110');p.p.fill('#fmw1','85');p.p.fill('#fmr0','8');p.p.fill('#fmr1','8');p.p.click('#fm [data-a=fmdone]');p.p.wait_for_timeout(100);t=p.p.locator('.toast');T('superset: one message for both',t.count()==1 and '110 kg × 8' in t.inner_text() and '85 kg × 8' in t.inner_text(),t.inner_text());p.p.wait_for_timeout(300);pic(p,'superset');p.p.wait_for_timeout(400);p.day(1);p.reload();T('unfinished yesterday counts as the past',p.js("return (S.open||[]).length")==1 and p.js("A.start({v:'taa'});A.fmexit();S.active.ex[0].sets.forEach(x=>{x.w='110';x.r='8';x.done=true});return d.prSets(S.active).size")==0)
  # editing an old workout: no message; an older day filled in later is compared with what was before it
  p.js("A.discard({},null);A.histedit({v:'s4'})");p.p.wait_for_timeout(300);T('an old workout in the editor: no marker while it is open',p.p.locator('.prl').count()==0);T('no errors at the end',not p.errs,p.errs)
  p=start(mk(hist()),w=320,h=568);p.js("d.setLang('ar')");p.p.wait_for_timeout(600);go(p);p.p.fill('#fmw0','105');p.p.click('#fm [data-a=fmdone]');p.p.wait_for_timeout(300);pic(p,'ar');T('no errors, Arabic',not p.errs,p.errs);b.close()
finally:pass
print(f'passed {ok}, failed {bad}');sys.exit(bool(bad))
