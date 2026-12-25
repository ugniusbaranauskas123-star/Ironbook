"""Typed weights when a workout is finished, last weights behind a workout without weights, and another program over own workout days.
Runs the real page against the made-up server and phones of workout_test.py (no real account, no real network).
Usage: python3 tools/finish_test.py <folder of the version before>"""
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'workout_test.py')).read().split('srv=[]\ntry:')[0])
HOOK=HOOK.replace('window.__d={','window.__d={get W(){return W},tOff:()=>tOff(),')
import sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from answers import ANS,FULL
CLEAN="return !/\"(ty|fk|fin|dw|dr|dq)\"/.test(JSON.stringify(S.sessions))"
START="A.start({v:S.templates[0].id});A.fmexit();"
# last time: bench 60, row 70, pulldown 80
def seeded(b,u,**k):
  p=fresh(b,u,**k);p.js(DO);p.js("S.sessions[0].date='2026-12-10';S.last=null;d.save()");return p
def typ(p,i,j,v,c='setw'):
  q=f'[data-c={c}][data-i="{i}"][data-j="{j}"]';p.p.click(q);p.p.wait_for_timeout(90);p.p.keyboard.press('Control+a')
  if v=='':p.p.keyboard.press('Backspace')
  else:p.p.keyboard.type(v)
  p.p.evaluate("()=>document.activeElement.blur()")
def tick(p,i,j):# the rest timer would cover the fields: S.active.rest stays, the timer is put away
  p.p.click(f'[data-a=setdone][data-i="{i}"][data-j="{j}"]');p.p.evaluate("()=>__d.tOff()");p.p.wait_for_timeout(300)
srv=[]
try:
 with sync_playwright() as pw:
  b=pw.chromium.launch(args=['--ignore-certificate-errors','--proxy-server=direct://','--host-resolver-rules=MAP *.supabase.co 127.0.0.1:9']);sn=serve(copyapp(root,'new'));so=serve(copyapp(old,'old'));new=f'http://127.0.0.1:{sn.server_port}/index.html';oldu=f'http://127.0.0.1:{so.server_port}/index.html'
  LAST="return S.sessions[S.sessions.length-1].ex.map(e=>e.name+': '+e.sets.map(x=>x.w+'x'+x.r+(x.done?'+':'')).join(' '))"
  def mix(p,off=False):# one set ticked, one weight typed, the rest untouched; row: only a weight typed; pulldown untouched
    p.js(START);p.p.wait_for_timeout(500);tick(p,0,0);typ(p,0,1,'62.5');typ(p,1,2,'72.5');return p.js("return S.active.id")
  # ---- 1 the bug in the version before, then the new one
  p=seeded(b,oldu);mix(p);p.js("A.finish()");T('version before: typed weights are gone',p.js(LAST)==['Bench press: 60x10+'],p.js(LAST))
  WANT=['Bench press: 60x10+ 62.5x','Barbell row: 72.5x']
  for how in('plain','restart','offline'):
    p=seeded(b,new)
    if how=='offline':p.synced();p.ph['down']=True
    i=mix(p)
    if how!='plain':p.reload();T(how+': typed weights still there before the finish',p.js("return [S.active.ex[0].sets[1].w,S.active.ex[1].sets[2].w]")==['62.5','72.5']);p.js("d.go('train','workout')")
    p.js("A.finish()");T(how+': typed kept, untouched not',p.js(LAST)==WANT,p.js(LAST));T(how+': no leftovers',p.js(CLEAN))
    if how=='offline':p.reload();T('offline: there after another start',p.js(LAST)==WANT);p.ph['down']=False
    T(how+': on the server',p.synced() and [len(e['sets']) for e in ROWS[UA_]['data']['sessions'][-1]['ex']]==[2,1]);h=p.hist();x=p.opened(i)
    T(how+': one set, volume of the done one',re.search(r'1 sets · 600 kg',h[0]) is not None,h);T(how+': shown as weights',has(x,['60×10 · 62.5 kg','Barbell row 72.5 kg']) and 'Lat pulldown' not in x,x);T(how+': no errors',not p.errs,p.errs)
  T('next time: the typed weights are offered',p.js(NEXT)==['60','72.5','80'] and p.js("return d.newSession(S.templates[0]).ex[0].sets.map(x=>x.w)")==['60','62.5','62.5'],p.js(NEXT))
  T('not in the progress',p.js("d.go('train','progress');return [...document.querySelectorAll('#app select option')].map(o=>o.textContent)")==['Barbell row','Bench press','Lat pulldown'] and p.js("return [...document.querySelectorAll('.stat')].find(x=>x.innerText.includes('heaviest set')).innerText").startswith('70'))
  # typing and taking it back is not typing; the same number typed again is
  p=seeded(b,new);p.js(START);p.p.wait_for_timeout(500);tick(p,2,0);typ(p,0,0,'');typ(p,1,0,'70');p.p.click('[data-c=setw][data-i="0"][data-j="1"]');p.p.keyboard.press('End');p.p.keyboard.press('Backspace');p.p.keyboard.press('Backspace');p.p.evaluate("()=>document.activeElement.blur()");p.js("A.finish()");T('emptied = untouched, typed again = typed',p.js(LAST)==['Barbell row: 70x','Lat pulldown: 80x10+'],p.js(LAST))
  p=seeded(b,new);p.js(START);p.p.wait_for_timeout(500);typ(p,0,0,'65');p.js("A.finish()");x=p.ids();T('only weights, nothing ticked: the workout stays open, nothing lost',x['act'] and len(x['ses'])==1 and p.js("return S.active.ex[0].sets[0].w")=='65',x)
  p=seeded(b,new);p.js(START);p.p.wait_for_timeout(500);tick(p,0,0);p.js("A.usew({i:1,v:'75'});A.finish()");T('"Use N kg" counts as chosen',p.js(LAST)==['Bench press: 60x10+','Barbell row: 75x 75x 75x'],p.js(LAST))
  p=seeded(b,new);p.js(START);p.p.wait_for_timeout(500);tick(p,0,0);typ(p,0,1,'9','setr');p.js("S.active.ex[1].sets.forEach(x=>{x.off=true;x.ty='';x.w='71'});S.active.ex.push({name:'Running',unit:'min',target:'',sets:[{w:'5',ty:'',r:'',done:false}]});d.save();A.finish()");T('reps count as before; stopped for pain and cardio level do not stay',p.js(LAST)==['Bench press: 60x10+ 60x9'],p.js(LAST))
  # guide
  p=seeded(b,new);p.js("A.start({v:S.templates[0].id})");p.p.wait_for_timeout(700);p.p.click('[data-a=fmdone]');p.p.wait_for_timeout(500);p.p.fill('#fmw0','66');p.reload();p.js("A.fmexit();A.finish()");T('guide: a typed weight without Done, also after a restart',p.js(LAST)==['Bench press: 60x8+ 66x'],p.js(LAST));T('guide: clean',p.js(CLEAN))
  p=seeded(b,new);p.js("A.start({v:S.templates[0].id})");p.p.wait_for_timeout(700);p.p.click('[data-a=fmdone]');p.p.wait_for_timeout(500);p.p.click('[data-a=fmstep][data-k=w0][data-v="2.5"]');p.p.click('[data-a=fmskip]');p.p.wait_for_timeout(200);p.p.fill('#fmr0','7');p.js("A.fmexit();A.finish()");T('guide: + button, and reps typed without Done keep the weight, not as done',p.js(LAST)==['Bench press: 60x8+ 62.5x 60x'],p.js(LAST))
  p=seeded(b,new);p.js("A.start({v:S.templates[0].id})");p.p.wait_for_timeout(700);p.p.click('[data-a=fmdone]');p.p.wait_for_timeout(500);p.p.click('[data-a=fmdone]');p.p.wait_for_timeout(500);p.p.click('[data-a=fmback]');p.p.wait_for_timeout(200);p.js("A.fmexit();A.finish()");T('guide: Back over a done set keeps its weight',p.js(LAST)==['Bench press: 60x8+ 60x'],p.js(LAST))
  # finish sheet
  def sheet(p,k):p.js("A.dayfin({v:S.active.id})");p.p.wait_for_timeout(400);p.p.click(f'#modal [data-a={k}]');p.p.wait_for_timeout(250)
  p=seeded(b,new);i=mix(p);typ(p,2,0,'9','setr');sheet(p,'dayfinsome');T('"only the ticked": typed weights stay as weights',p.js(LAST)==WANT,p.js(LAST));p.js("A.reopen({v:a})",i);T('… Undo gives everything back',p.js("return [S.active.ex.length,S.active.ex[0].sets.length,S.active.ex[2].sets[0].r]")==[3,3,'9'])
  p=seeded(b,new);i=mix(p);sheet(p,'dayfinall');T('"every set": all done with the typed weights',p.js("const s=S.sessions[1];return s.ex.map(e=>e.sets.length+''+e.sets.every(x=>x.done&&x.r))")==['3true']*3 and p.js("return S.sessions[1].ex[1].sets[2].w")=='72.5',p.js(LAST))
  # ---- repeated finish / Undo / edit; the next day; without the copy of the phone
  p=seeded(b,new);i=mix(p);p.js("A.finish()")
  for k in range(3):p.js("A.reopen({v:a});A.finish()",i)
  T('finish and Undo three times: the same once',p.js(LAST)==WANT and once(p,i)==1,p.js(LAST))
  for k in range(2):p.js("S.last=null;d.save();A.reopen({v:a})",i);T(f'opened without the copy {k}: weights not ticked',p.js("return S.active.ex.map(e=>e.sets.filter(x=>x.done).length)")==[1,0,0],p.js("return S.active.ex"));p.js("A.finish()")
  T('… finished again: the same',p.js(LAST)==WANT,p.js(LAST))
  for cp in(1,0):
    p=seeded(b,new);i=mix(p);p.js("A.finish()");rec=p.js("return JSON.stringify(S.sessions[1])");p.js(("" if cp else "S.last=null;")+"A.reopen({v:a})",i);p.day(1);p.reload();T(f'Undo, next day, untouched: exactly the record (copy {cp})',p.js("return JSON.stringify(S.sessions.find(s=>s.id===a))",i)==rec,(p.js(LAST),rec))
    p.day(-1);p.js("A.reopen({v:a});S.active.notes='n';d.save();d.go('train','workout')",i);p.p.wait_for_timeout(300);typ(p,1,2 if cp else 0,'74');p.day(1);p.reload();x=p.js(LAST);T(f'Undo, weight typed again, next day (copy {cp})','Barbell row: 74x' in ' '.join(x) and x[0]==WANT[0] and once(p,i)==1 and p.js(CLEAN),x)
  p=seeded(b,new);i=mix(p);p.js("A.finish()");rec=p.js("return JSON.stringify(S.sessions[1])");p.js("A.histedit({v:a})",i);T('edit: the weight is not ticked',p.js("return S.active.ex[1].sets[0].done")==False);p.js("A.finish()");T('edit and save: the same',p.js("return JSON.stringify(S.sessions.find(s=>s.id===a))",i)==rec,p.js(LAST))
  p.js("A.histedit({v:a});d.wkPark()",i);T('edit, then put aside: the same',p.js("return JSON.stringify(S.sessions.find(s=>s.id===a))",i)==rec);p.js("A.histedit({v:a});S.active.ex[0].sets.splice(0,1);d.save();d.wkPark()",i);T('edit: no done set left: goes back as it was',p.js("return JSON.stringify(S.sessions.find(s=>s.id===a))",i)==rec)
  p.js("A.histedit({v:a});A.discard({},null)",i);T('edit, discard: the same',p.js("return JSON.stringify(S.sessions.find(s=>s.id===a))",i)==rec)
  T('workout days turn as before',p.js("d.go('train','workout');return document.querySelector('.hero b').textContent")=='Lower A')
  # ---- two phones; one with the version before
  for ua,ub in((new,new),(new,oldu)):
    alone();row(UA_);P=Phone(b,ua,UA_,data(UA_));P.synced();Q=Phone(b,ub,UA_);Q.synced();P.js(DO);i=mix(P);P.js("A.finish()");P.synced();Q.synced();n='old' if ub==oldu else 'new'
    T(f'other phone ({n}): the same record',Q.js(LAST)==WANT and has((Q.hist(),Q.opened(i))[1],['62.5 kg','72.5 kg']),Q.js(LAST))
    P.js("A.reopen({v:a})",i);P.synced();Q.synced();P.day(1);Q.day(1);P.reload();P.synced();Q.reload();Q.synced();P.synced();T(f'other phone ({n}): Undo, next day: once, complete',P.js(LAST)==WANT==Q.js(LAST) and once(P,i)==1==once(Q,i) and P.ids()['conf']==0,(P.ids(),Q.ids(),P.js(LAST)));T(f'other phone ({n}): no errors',not P.errs+Q.errs,P.errs+Q.errs)
  # ---- 3 a later workout without weights
  LATE="""const D=k=>{const x=new Date(d.today()+'T12:00');x.setDate(x.getDate()-k);return x.toISOString().slice(0,10)};const N=['Bench press','Push-ups','Running'];S.templates[0].ex=N.map(n=>({name:n,sets:2,reps:n==='Running'?'20':'8-10'}));
   S.sessions=[[9,'60','','5'],[5,'','',''],[2,'','','']].map(([k,...w])=>({id:'s'+k,date:D(k),name:'Upper A',tpl:S.templates[0].id,rest:120,notes:'',ex:N.map((n,i)=>({name:n,unit:i===2?'min':'kg',target:'',sets:[1,2].map(j=>({w:w[i],r:String(k+j),done:true}))}))}));d.save();"""
  p=fresh(b,oldu);p.js(LATE);T('version before: the older weight is hidden',p.js(NEXT)==['','',''],p.js(NEXT))
  p=fresh(b,new);p.js(LATE);rec=p.js("return JSON.stringify(S.sessions)");T('older weight found, bodyweight and cardio empty',p.js(NEXT)==['60','',''],p.js(NEXT))
  p.js("A.start({v:S.templates[0].id})");p.p.wait_for_timeout(700);x=re.sub(r'\s+',' ',p.p.inner_text('#fm'));T('guide: last time honest, older weight beside, no "go up"',p.p.input_value('#fmw0')=='60' and p.p.input_value('#fmr0')=='3' and re.search(r'Last time: 3 · 4 .*Last weight · .*: 60×10 · 60×11',x) and 'go up' not in x,x)
  p.js("A.fmexit()");p.p.wait_for_timeout(300);x=re.sub(r'\s+',' ',p.p.inner_text('#app'));T('list: the same, only for the exercise that had a weight',re.search(r'Last time · [^:]*: 3 · 4 Last weight · [^:]*: 60×10 · 60×11',x) and x.count('Last weight')==1 and 'go up' not in x,x);T('looking changes nothing',p.js("return JSON.stringify(S.sessions)")==rec)
  p.js("A.discard({},null);S.program='beginner';d.save();A.start({v:S.templates[0].id})");p.p.wait_for_timeout(500);T('beginner plan: older weight, no advice from it',p.p.input_value('#fmw0')=='60' and not p.errs,p.errs)
  p.js("A.fmexit();S.active=null;S.sessions.forEach(s=>{const x=new Date(s.date+'T12:00');x.setDate(x.getDate()-20);s.date=x.toISOString().slice(0,10)});d.save();A.start({v:S.templates[0].id})");p.p.wait_for_timeout(500);T('beginner plan after a break: the older weight 10 % lighter',p.p.input_value('#fmw0')=='55' and '22 days since' in p.p.inner_text('#fm'),(p.p.input_value('#fmw0'),p.p.inner_text('#fm')))
  p=fresh(b,new);p.js(LATE+"S.sessions[2].ex[0].sets[0].w='0';d.save()");T('0 kg typed = no weight from now on',p.js(NEXT)[0]=='0')
  p=fresh(b,new);p.js(LATE+"S.sessions[2].ex[0].sets=[{w:'',r:'8',done:true},{w:'10',r:'6',done:true}];d.save()");T('some sets with a weight: each set as it was',p.js("return d.newSession(S.templates[0]).ex[0].sets.map(x=>x.w)")==['','10'])
  # ---- 2 another program over own days
  OWN="S.templates[0].ex.push({name:'Dips',sets:2,reps:'9'});S.templates.push({id:'own1',name:'My arms',rot:true,ex:[{name:'Hammer curl',sets:3,reps:'12'}]});d.save();"
  TP="return JSON.stringify([S.templates,S.program,S.pname])"
  def goals(p,do):# through Edit goals as a person would, last step
    p.js("A.editgoals();if(!window.IB_FLOW){const W=d.W;W.step=4;"+do+"d.render();return}"+ANS+"const W={O:{}};"+do+"ANS(d,W.O)");p.p.wait_for_timeout(150);p.js("A.onbsave()");p.p.wait_for_timeout(1100)
  sh=lambda p:p.js("return document.querySelector('#modal').hidden?'':document.querySelector('#modal').innerText")
  NW="W.O.lvl='new';for(const i of [0,1,2,3])W.O['h'+i]='n';"
  p=fresh(b,oldu);p.js(OWN);HOLD=p.js(TP)
  goals(p,"W.O.prog='ppl';");T('version before: own days replaced without a question',p.js(TP)!=HOLD and not sh(p))
  for what,do,prog in(('split',"W.O.prog='ppl';",'ppl'),('new to training',NW,'beginner'),('no gym',"W.O.train=['none'];",'none')):
    p=fresh(b,new);p.js(OWN);was=p.js(TP);goals(p,do+"W.O.goals=['lose'];W.O.meals=3;");x=sh(p);T(what+': asks, days untouched',p.js(TP)==was and 'What goes away' in x and 'My arms' in x and 'Upper A' in x and x.count('Made or changed by you')>=2,x)
    T(what+': other goals saved',p.js("return [S.profile.goals[0],S.profile.meals]")==['lose',3]);p.p.click('[data-a=pgkeep]');p.p.wait_for_timeout(250);T(what+': keep',p.js(TP)==was and not sh(p));p.reload();T(what+': keep, after a restart',p.js(TP)==was)
    goals(p,"W.O.meals=5;");T(what+': the next change of goals does not ask again',not sh(p) and p.js(TP)==was and p.js("return S.profile.meals")==5,sh(p))
    p=fresh(b,new);p.js(OWN);was=p.js(TP);tg=p.js("return JSON.stringify(S.targets)");goals(p,do);p.p.click('[data-a=mclose]');p.p.wait_for_timeout(250);T(what+': closed without an answer: days stay',p.js(TP)==was)
    p=fresh(b,new);p.js(OWN);was=p.js(TP);goals(p,do);t1=p.js("return JSON.stringify(S.targets)");p.p.click('[data-a=pguse]');p.p.wait_for_timeout(300);T(what+': use',p.js("return S.program")==prog and 'My arms' not in p.js(TP) and (prog=='none')==(p.js("return S.templates.length")==0),p.js(TP));p.p.click('.toast [data-a=undo]');p.p.wait_for_timeout(200);T(what+': Undo gives the days back',p.js(TP)==was and p.js("return JSON.stringify(S.targets)")==t1);T(what+': no errors',not p.errs,p.errs)
  p=fresh(b,new);p.js(OWN);was=p.js(TP);goals(p,"W.O.prog='custom';");T('custom: asks','My arms' in sh(p) and p.js(TP)==was);p.p.click('[data-a=pguse]');p.p.wait_for_timeout(500);T('custom: the editor opens',p.js("return S.program")=='custom' and 'New workout' in sh(p));p.js("A.mclose()");T('custom: left empty: the days are back',p.js(TP)==was,p.js(TP))
  p=fresh(b,new);p.js(OWN);was=p.js(TP);goals(p,"W.O.goals=['lose'];");T('only a goal changed: no question',not sh(p) and p.js(TP)==was)
  p=fresh(b,new);p.js(OWN+"S.program='beginner';S.profile.lvl='exp';d.save()");was=p.js(TP);goals(p,"W.O.meals=3;");T('beginner days kept earlier, only meals changed: no question',not sh(p) and p.js(TP)==was,sh(p));goals(p,"W.O.prog='ul';");T('… Upper/Lower chosen: asks','What goes away' in sh(p) and p.js(TP)==was)
  p=fresh(b,new);p.js("S.templates=[];d.save()");goals(p,"W.O.prog='ppl';");T('no days yet: nothing to ask',not sh(p) and p.js("return S.program")=='ppl' and p.js("return S.templates.length")>0)
  p=fresh(b,new);p.js("S.onb=false;S.name='x';d.render()");p.p.wait_for_timeout(200);p.js(ANS+"ANS(d,"+FULL+");ANS(d,{prog:'ppl'});A.onbsave()");p.p.wait_for_timeout(1100);T('first setup: never a question',not sh(p) and p.js("return S.program+S.onb")=='ppltrue',(sh(p),p.js("return S.program")))
  p=fresh(b,new);p.js(OWN);was=p.js(TP);p.js("d.go('train','program');A.setprog({v:'ppl'},null)");p.p.wait_for_timeout(400);x=sh(p);T('Train, Change program: asks with the list','My arms' in x and p.js(TP)==was,x);p.p.click('[data-a=pguse]');p.p.wait_for_timeout(300);T('… use',p.js("return S.program")=='ppl');p.p.click('.toast [data-a=undo]');p.p.wait_for_timeout(200);T('… Undo',p.js(TP)==was)
  # offline and the other phone
  alone();row(UA_);P=Phone(b,new,UA_,data(UA_));P.js(OWN);P.synced();Q=Phone(b,new,UA_);Q.synced();P.ph['down']=True;goals(P,"W.O.prog='ppl';");P.p.click('[data-a=pguse]');P.p.wait_for_timeout(300);P.reload();P.ph['down']=False;P.synced();Q.synced();T('changed offline: the other phone gets the same days',P.js("return JSON.stringify(S.templates.map(t=>t.name).sort())")==Q.js("return JSON.stringify(S.templates.map(t=>t.name).sort())") and Q.js("return S.program")=='ppl')
  # ---- upgrade: old records are not touched, and an open workout goes on
  ALLD="return JSON.stringify([S.sessions,S.open,S.active,S.templates,S.weights,S.log,S.plans,S.profile,S.targets,S.program])"
  s2=serve(copyapp(old,'up'),True);port=s2.server_port;U_=f'https://localhost:{port}/index.html';alone();row(UA_);p=Phone(b,U_,UA_,data(UA_),sw=True);p.p.evaluate("()=>navigator.serviceWorker.ready");p.p.wait_for_timeout(1500);p.js(LATE);p.js(START+"S.active.ex[0].sets[0].w='61';S.active.ex[0].sets[0].r='8';S.active.ex[0].sets[0].done=true;d.save()");p.synced();was=p.js(ALLD)
  s2.shutdown();s2.server_close();s2=serve(copyapp(root,'up2',99),True,port);p.p.goto(U_)
  for _ in range(40):
    p.p.wait_for_timeout(500)
    try:
      if 'Ironbook v99' in p.p.evaluate("()=>document.documentElement.innerHTML"):break
    except Exception:pass
  p.ready();T('upgrade: took over',p.p.evaluate("()=>/lang\\/master.js\\?v=99/.test(document.documentElement.innerHTML)"));T('upgrade: everything exactly the same',p.js(ALLD)==was);p.hist();T('upgrade: looking changes nothing',p.js(ALLD)==was);old3=p.js("return JSON.stringify(S.sessions)")
  p.js("d.go('train','workout')");p.p.wait_for_timeout(300);typ(p,0,1,'63');p.js("A.finish()");T('upgrade: the open workout is finished with the typed weight',p.js(LAST)==['Bench press: 61x8+ 63x'],p.js(LAST));T('upgrade: old records the same after it',p.js("return JSON.stringify(S.sessions.slice(0,3))")==old3);T('upgrade: no errors',not p.errs,p.errs);s2.shutdown();s2.server_close()
finally:pass
print(f'passed {ok}, failed {bad}');os.system('rm -rf /tmp/wktest_%d*'%os.getpid());sys.exit(bad>0)
