"""Warm-up and plates on screen and in the data (v113): the line in the list and the guide, the sheet, the person's own bars and plates, two phones, an older version, backup, reset, under 18.
Real page, made-up server of workout_test.py.   Usage: python3 tools/plates_ui_test.py [folder for pictures]"""
import sys,os,json
here=os.path.dirname(os.path.abspath(__file__));shots=sys.argv[1] if len(sys.argv)>1 else None
w=open(here+'/workout_test.py').read();sys.argv=[here+'/workout_test.py','-'];w=w[:w.index('srv=[]\ntry:')];__file__=here+'/workout_test.py'
exec(compile(w,__file__,'exec'));HOOK=HOOK.replace('uiBusy,','uiBusy,progress,vol,')
try:
 with sync_playwright() as pw:
  b=pw.chromium.launch(args=['--ignore-certificate-errors','--proxy-server=direct://','--host-resolver-rules=MAP *.supabase.co 127.0.0.1:9']);sn=serve(copyapp(root,'pl'));url=f'http://127.0.0.1:{sn.server_port}/index.html'
  def old(d,n=6):# six earlier workouts: not a beginner any more
    p=d['p']['ka'];p['sessions']=[{'id':f's{i}','date':f'2026-12-{10+i:02}','name':'Upper A','tpl':'taa','rest':120,'notes':'','ex':[{'name':'Bench press','unit':'kg','target':'3 × 8-10','sets':[{'w':'100','r':'8','done':True}]*3},{'name':'Lat pulldown','unit':'kg','target':'3 × 8-10','sets':[{'w':'60','r':'8','done':True}]}]} for i in range(n)];return d
  def start(d=None,n=6,**k):alone();d=d or old(data(UA_),n);row(UA_,d=d['p']['ka']);return Phone(b,url,UA_,d,**k)
  tx=lambda p,q:re.sub(r'\s+',' ',p.p.inner_text(q)).strip();pic=lambda p,n:shots and (os.makedirs(shots,exist_ok=True),p.p.screenshot(path=f'{shots}/{n}.png'))
  def go(p):p.js("d.go('train','workout');A.start({v:'taa'})");p.p.wait_for_timeout(400)
  p=start();go(p);t=tx(p,'#fmwu0');T('guide: steps and plates',t=='Warm-up 20 × 10 · 50 × 5 · 70 × 3 · 85 × 2 Each side 2 × 20',t);pic(p,'guide');a0=p.js("return JSON.stringify(S.active)")
  p.p.click('#fmwu0');p.p.wait_for_timeout(500);t=tx(p,'#modal');T('sheet: total weight explained, steps, working weight','the bar and the plates together' in t and '50 kg × 5' in t and 'Working weight' in t and 'do not count' in t,t);T('sheet: a drawing for every step',p.p.locator('.lbar').count()==5);pic(p,'sheet');T('nothing is stored by looking',p.js("return JSON.stringify(S.active)")==a0 and p.js("return S.profile.gear")is None)
  # typing changes the line at once
  p.p.click('#modal .keep');p.p.wait_for_timeout(400);p.p.fill('#fmw0','101');T('typed: the closest is said','Closest: 100 kg' in tx(p,'#fmwu0'),tx(p,'#fmwu0'));p.p.click('#fmwu0');p.p.wait_for_timeout(500);t=tx(p,'#modal');T('… why, in the sheet','101 kg cannot be put together' in t and '100 kg' in t,t);p.p.click('[data-a=wuuse]');p.p.wait_for_timeout(500);T('… used with one tap',p.p.input_value('#fmw0')=='100' and p.js("return S.active.ex[0].sets.every(x=>x.w=='100')"))
  # done: the warm-up goes, the plates stay
  p.p.fill('#fmr0','8');p.p.click('#fm [data-a=fmdone]');p.p.wait_for_timeout(700);t=tx(p,'#fmwu0');T('first set done: only the plates','Warm-up' not in t and 'Each side 2 × 20' in t,t)
  p.js("A.fmexit()");p.p.wait_for_timeout(300);T('list: the same',tx(p,'#wku0')==t,tx(p,'#wku0'));T('list: a machine has steps, no plates',tx(p,'#wku2')=='Warm-up 30 × 8 · 45 × 4',tx(p,'#wku2'));T('list: a row without a weight offers the bar',tx(p,'#wku1')=='Bar and plates',tx(p,'#wku1'));p.p.fill('[data-c=setw][data-i="1"][data-j="0"]','60');T('list: typing changes the line',tx(p,'#wku1').startswith('Warm-up 20 × 10'),tx(p,'#wku1'));pic(p,'list')
  # own gear
  p.p.click('#wku0');p.p.wait_for_timeout(500);p.p.click('[data-a=gearopen]');p.p.wait_for_timeout(500);pic(p,'gear');p.p.click('[data-a=gearb][data-k=s][data-v="15"]')
  for i in range(4):p.p.click('[data-a=gearp][data-k="20"][data-v="-1"]')
  T('no more than none',p.p.inner_text('#gp20')=='0');p.p.click('[data-a=gearp][data-k="20"][data-v="-1"]');T('… stays 0',p.p.inner_text('#gp20')=='0');p.p.click('.gears [data-a=geardone]');p.p.wait_for_timeout(500);t=tx(p,'#modal');T('own bar and plates are used','15' in t and 'Each side: 25 + 15 + 2.5' in t,t)
  p.p.click('[data-a=gearopen]');p.p.wait_for_timeout(500);p.p.fill('[data-gbar=s]','17,5');p.p.locator('[data-gbar=s]').blur();T('own number, with a comma',p.js("return S.profile.gear.bars.s")==17.5);p.p.fill('[data-gbar=s]','900');p.p.locator('[data-gbar=s]').blur();p.p.wait_for_timeout(100);T('impossible number: not taken, said',p.js("return S.profile.gear.bars.s")==17.5 and p.p.input_value('[data-gbar=s]')=='17.5' and 'from 1 to 60' in p.p.inner_text('.toast'));p.js("A.mclose()")
  # never counted
  p.js("S.active.ex.forEach(e=>e.sets.forEach(x=>{x.w=x.w||'50';x.r='8';x.done=true}));A.finish()");p.p.wait_for_timeout(200);q=p.js("return S.sessions[S.sessions.length-1]");T('finished: only the real sets',sum(len(e['sets']) for e in q['ex'])==9 and not any(k in json.dumps(q) for k in('warm','gear','side')),q)
  T('synced',p.synced() and ROWS[UA_]['data']['profile']['gear']['bars']['s']==17.5);g=p.js("return S.profile.gear");p.reload();T('kept after a restart',p.js("return S.profile.gear")==g);T('no errors',not p.errs,p.errs)
  # two phones offline: the newest answer, no question
  d=json.loads(p.p.evaluate("()=>localStorage.getItem('ironbook.v2')"));base=json.loads(json.dumps(ROWS));alone();ROWS.update(base);A1=Phone(b,url,UA_,d);A1.synced();B1=Phone(b,url,UA_,d);B1.synced();A1.ph['down']=B1.ph['down']=True
  for q,v in((A1,12),(B1,18)):q.js("d.go('train','workout');A.gearopen()");q.p.wait_for_timeout(400);q.p.fill('[data-gbar=s]',str(v));q.p.locator('[data-gbar=s]').blur();q.p.wait_for_timeout(30);q.js("A.mclose()")
  B1.ph['down']=A1.ph['down']=False;B1.synced();A1.synced();B1.synced();T('two phones: the newest bar on both, nothing to choose',A1.js("return S.profile.gear.bars.s")==18==B1.js("return S.profile.gear.bars.s") and not A1.ids()['conf'] and not B1.ids()['conf'],(A1.js("return S.profile.gear.bars.s"),A1.ids()))
  # a backup without gear, a reset
  bk=json.loads(A1.p.evaluate("()=>JSON.stringify(__d.myAll())"));T('backup holds it','gear' in json.dumps(bk));[x['profile'].pop('gear') for x in bk['p'].values()];A1.p.evaluate("t=>__d.restoreText(t)",json.dumps(bk));A1.p.wait_for_timeout(400);A1.js("A.bkok()");A1.p.wait_for_timeout(200);T('an older backup: the usual ones, no error',A1.js("return S.profile.gear")is None and not A1.errs,A1.errs)
  # strange data
  d=old(data(UA_));d['p']['ka']['profile']['gear']={'bars':'x','pl':[1]};p=start(d);go(p);T('damaged gear: the usual ones','Each side 2 × 20' in tx(p,'#fmwu0') and not p.errs,p.errs)
  # beginners, body weight, cardio, an earlier day
  p=start(n=1);go(p);t=tx(p,'#fmwu0');T('beginner: two steps',t.count('·')==1 and '85' not in t,t)
  p=start();p.js("S.templates.push({id:'tz',name:'Other',rot:true,ex:[{name:'Pull-up',sets:3,reps:'8'},{name:'Running',sets:1,reps:'20'},{name:'Smith machine squat',sets:2,reps:'8'}]});A.start({v:'tz'});S.active.ex[0].sets.forEach(x=>x.w='20');S.active.ex[2].sets.forEach(x=>x.w='60');A.fmexit()");p.p.wait_for_timeout(300);T('body weight and cardio: nothing',not p.p.is_visible('#wku0') and p.p.locator('#wku1').count()==0);T('Smith machine: steps without plates',tx(p,'#wku2')=='Warm-up 30 × 8 · 45 × 4',tx(p,'#wku2'))
  p=start();p.js("A.start({v:'taa',d:'2026-12-20'})");p.p.wait_for_timeout(300);T('an earlier day: no warm-up',p.p.locator('.wup').count()==0)
  # superset, small phone, keyboard
  d=old(data(UA_));d['p']['ka']['templates'][0]['ex'][1]['ss']=True;p=start(d,w=320,h=568);go(p);T('superset: a line for each',p.p.locator('#fm .wup').count()==2);pic(p,'superset320');p.p.evaluate("()=>document.querySelector('#fm').classList.add('kb')");T('keyboard open: the line gives way',not p.p.is_visible('#fmwu0'))
  p=start(d);p.js("d.setLang('ar')");p.p.wait_for_timeout(500);p.js("d.setLang('ar')");go(p);p.p.wait_for_timeout(500);p.p.click('#fmwu0');p.p.wait_for_timeout(500);pic(p,'ar');T('no errors at the end',not p.errs,p.errs);b.close()
finally:pass
print(f'passed {ok}, failed {bad}');sys.exit(bool(bad))
