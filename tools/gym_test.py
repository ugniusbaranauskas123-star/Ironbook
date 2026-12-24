"""Rest timer by its end time, and gym mode (v111): leaving the app and coming back, restart, screen on, sound, what is said when the phone does not allow it.
Real page, made-up server of workout_test.py, made-up screen lock and sound (the phone is not here).   Usage: python3 tools/gym_test.py [folder for pictures]"""
import sys,os,json
here=os.path.dirname(os.path.abspath(__file__));shots=sys.argv[1] if len(sys.argv)>1 else None
w=open(here+'/workout_test.py').read();sys.argv=[here+'/workout_test.py','-'];w=w[:w.index('srv=[]\ntry:')];__file__=here+'/workout_test.py'
exec(compile(w,__file__,'exec'));HOOK=HOOK.replace('uiBusy,','uiBusy,startTimer,get tEnd(){return tEnd},get tDone(){return tDone},get tTot(){return tTot},get tab(){return tab},get sub(){return sub},wakeSync,')
MOCK="""(()=>{const g=k=>localStorage.getItem('t.'+k);window.__w={on:0,ask:0,osc:0,ctx:0,vib:0,perm:0,L:[]};
 const mk=()=>{const F=[];return {released:false,addEventListener:(e,f)=>F.push(f),release(){if(!this.released){this.released=true;__w.on--;F.forEach(f=>f())}return Promise.resolve()}}};
 Object.defineProperty(navigator,'wakeLock',{configurable:true,get:()=>g('wake')==='none'?undefined:{request:async()=>{__w.ask++;if(document.hidden||g('wake')==='no')throw new DOMException('no','NotAllowedError');const l=mk();__w.on++;__w.L.push(l);return l}}});
 const P={setValueAtTime(){},linearRampToValueAtTime(){},exponentialRampToValueAtTime(){}};
 window.AudioContext=window.webkitAudioContext=class{constructor(){__w.ctx++;this.state='suspended';this.currentTime=0}resume(){this.state='running';return Promise.resolve()}close(){this.state='closed';return Promise.resolve()}createOscillator(){const c=this;return {frequency:{},connect:x=>x,start(){if(c.state==='running')__w.osc++},stop(){}}}createGain(){return {gain:P,connect:x=>x}}};
 navigator.vibrate=x=>{__w.vib+=Array.isArray(x)?1:0;return true};if(window.Notification)Notification.requestPermission=()=>{__w.perm++;return Promise.resolve('denied')};
 let hid=false;Object.defineProperty(document,'hidden',{configurable:true,get:()=>hid});Object.defineProperty(document,'visibilityState',{configurable:true,get:()=>hid?'hidden':'visible'});
 window.__away=()=>{hid=true;__w.L.forEach(l=>l.release());document.dispatchEvent(new Event('visibilitychange'))};window.__back=()=>{hid=false;document.dispatchEvent(new Event('visibilitychange'))}})()"""
srv=[]
try:
 with sync_playwright() as pw:
  b=pw.chromium.launch(args=['--ignore-certificate-errors','--proxy-server=direct://','--host-resolver-rules=MAP *.supabase.co 127.0.0.1:9']);sn=serve(copyapp(root,'gy'));url=f'http://127.0.0.1:{sn.server_port}/index.html'
  def start(wake='ok',extra=None,**k):
    alone();row(UA_);d=data(UA_);p=Phone.__new__(Phone);nc=b.new_context
    def ctx(**q):c=nc(**q);c.add_init_script(MOCK);return c
    class B:new_context=staticmethod(ctx)
    p.__init__(B,url,UA_,d,extra={'t.wake':wake,**(extra or {})},**k);return p
  def go(p):p.js("d.go('train','workout')");p.p.wait_for_timeout(250);p.p.click('.hero [data-a=start]');p.p.wait_for_timeout(350);return p.js("return S.active.id")
  J=lambda p,x:p.p.evaluate(x)
  sec=lambda p,q:(lambda t:int(t.split(':')[0])*60+int(t.split(':')[1]) if ':' in t else t)(p.p.inner_text(q).strip())
  bar=lambda p,q:J(p,"q=>{const r=document.querySelector(q).getBoundingClientRect(),o=document.querySelector(q).parentElement.getBoundingClientRect();return r.width/o.width}") if False else p.p.evaluate("q=>{const e=document.querySelector(q),r=e.getBoundingClientRect(),o=e.parentElement.getBoundingClientRect();return r.width/o.width}",q)
  away=lambda p,s:(J(p,"__away()"),p.p.evaluate("s=>{__shift+=s*1000;localStorage.setItem('t.shift',__shift)}",s),J(p,"__back()"),p.p.wait_for_timeout(160))
  near=lambda a,b,e=2:isinstance(a,(int,float)) and abs(a-b)<=e
  pic=lambda p,n:shots and (os.makedirs(shots,exist_ok=True),p.p.screenshot(path=f'{shots}/{n}.png'))
  # ---- the guide: rest, away, back
  p=start();T('no workout: the screen may turn off',J(p,"__w.on")==0 and J(p,"__w.ask")==0);i=go(p)
  if J(p,"document.querySelector('#fm').hidden"):p.p.click('[data-a=fmopen]');p.p.wait_for_timeout(300)
  T('workout started: the screen stays on',J(p,"__w.on")==1 and J(p,"!!document.querySelector('#fm .gymi.on')"));pic(p,'guide')
  p.p.click('#fm [data-a=fmdone]') if J(p,"!!document.querySelector('#fmr0').value") else (p.p.fill('#fmr0','8'),p.p.click('#fm [data-a=fmdone]'));p.p.wait_for_timeout(600)
  T('rest runs',near(sec(p,'#fmrtn'),120),p.p.inner_text('#fmrtn'));e0=p.js("return d.tEnd")
  for s,left in((50,70),(30,40)):
    away(p,s);T(f'away {s} s: the time that is really left',near(sec(p,'#fmrtn'),left,3),p.p.inner_text('#fmrtn'));T('… the line too',abs(bar(p,'#fmrt .rbar i')-left/120)<.05,bar(p,'#fmrt .rbar i'));T('… same end, same workout, guide open',p.js("return d.tEnd")==e0 and p.ids()['act']==i and not J(p,"document.querySelector('#fm').hidden"))
    T('… the screen stays on again',J(p,"__w.on")==1)
  away(p,200);T('away until after the end: it says so','Rest is over' in p.p.inner_text('#fmrt'),p.p.inner_text('#fmrt'));n=J(p,"__w.osc");p.p.wait_for_timeout(4200);T('… and keeps saying it','Rest is over' in p.p.inner_text('#fmrt'));T('… no late sound',J(p,"__w.osc")==n==0,(n,));p.p.click('#fmrb [data-a=tskip]')
  # ---- ends in front of the person, and while nobody looks
  p.p.evaluate("()=>{__d.startTimer(1)}");p.p.wait_for_timeout(1300);T('end of the rest: sound and vibration once',J(p,"__w.osc")==3 and J(p,"__w.vib")==1,J(p,"JSON.stringify(__w)"));p.p.wait_for_timeout(3700);T('… then the timer goes away by itself',p.js("return d.tEnd")==0)
  c=J(p,"__w.ctx");J(p,"__away()");p.p.evaluate("()=>{__d.startTimer(1)}");p.p.wait_for_timeout(5200);J(p,"__back()");p.p.wait_for_timeout(200);T('ended while the app was in the background: it is said on return',p.js("return d.tDone") and 'Rest is over' in p.p.inner_text('#fmrt'));T('… no sound from the background',J(p,"__w.osc")==3)
  p.p.click('#fmrb [data-a=tskip]');T('after coming back a tap prepares a new sound',J(p,"__w.ctx")==c+1);p.p.evaluate("()=>{__d.startTimer(1)}");p.p.wait_for_timeout(1300);T('… and it plays',J(p,"__w.osc")==6);p.p.wait_for_timeout(3600)
  # ---- restart
  p.p.evaluate("()=>{__d.startTimer(120)}");p.p.evaluate("()=>{__shift+=45000;localStorage.setItem('t.shift',__shift)}");p.reload();p.p.wait_for_timeout(500);T('restart in the guide: same workout and time',p.ids()['act']==i and near(sec(p,'#fmrtn'),75,4) and abs(bar(p,'#fmrt .rbar i')-75/120)<.06,p.p.inner_text('#fmrtn'));T('… the screen stays on without a tap',J(p,"__w.on")==1)
  p.p.click('#fm [data-a=fmexit]');p.p.wait_for_timeout(300);p.reload();p.p.wait_for_timeout(500);T('restart in the list: the workout again, not another screen',p.js("return d.tab+'|'+d.sub.train")=='train|workout' and p.ids()['act']==i);T('… with the timer',near(sec(p,'#timer b'),71,8) and p.p.is_visible('#timer'),p.p.inner_text('#timer'));pic(p,'list')
  p.p.click('#timer [data-a=t30]');a=sec(p,'#timer b');p.reload();p.p.wait_for_timeout(400);T('+30 s stays after a restart',near(sec(p,'#timer b'),a,4));p.js("d.go('diet')");p.reload();p.p.wait_for_timeout(400);T('restart on another screen: not moved to the workout',p.js("return d.tab")!='train');T('… the timer is there',p.p.is_visible('#timer'))
  # ---- switched off
  p.js("d.go('train','workout')");p.p.wait_for_timeout(300);p.p.click('.gymb');p.p.wait_for_timeout(500);pic(p,'sheet');t=p.p.inner_text('#modal');T('the sheet: three things, the reason why there is no notification','Keep the screen on' in t and 'vibration' in t and 'it needs a server' in t,t);T('nobody asks for a permission',J(p,"__w.perm")==0)
  p.p.click('[data-gym=awake]');p.p.wait_for_timeout(120);T('off: the screen may turn off at once',J(p,"__w.on")==0 and 'as usual' in p.p.inner_text('#gymawake'),p.p.inner_text('#gymawake'));p.p.click('#modal .keep');p.p.wait_for_timeout(400);k=J(p,"__w.ask");p.p.click('[data-a=fmopen]');p.p.wait_for_timeout(300);away(p,5);T('off stays off',J(p,"__w.on")==0 and J(p,"__w.ask")==k and not J(p,"!!document.querySelector('.gymi.on')"));p.reload();p.p.wait_for_timeout(400);p.p.click('#fm .gymg');p.p.wait_for_timeout(500);T('… after a restart too',J(p,"__w.on")==0 and not p.p.is_checked('[data-gym=awake]'))
  p.p.click('[data-gym=sound]');p.p.click('#modal .keep');p.p.wait_for_timeout(400);v=J(p,"[__w.osc,__w.vib]+''");p.p.evaluate("()=>{__d.startTimer(1)}");p.p.wait_for_timeout(1400);T('sound off: silent',J(p,"[__w.osc,__w.vib]+''")==v);p.p.wait_for_timeout(3500)
  p.p.click('#fm .gymg');p.p.wait_for_timeout(500);p.p.click('[data-gym=awake]');p.p.wait_for_timeout(120);T('on again: the screen stays on',J(p,"__w.on")==1 and 'stays on' in p.p.inner_text('#gymawake'));p.p.click('[data-gym=sound]');T('sound on: it is played once to hear it',J(p,"__w.osc")>=3);p.p.click('#modal .keep');p.p.wait_for_timeout(400)
  p.synced();T('choices stay on this phone',not any('ironbook.gym' in json.dumps(x[1]) or 'awake' in json.dumps(x[1]) for x in SENT))
  # ---- the end of the workout
  p.js("A.fmexit();A.finish()");J(p,"document.body.click()");p.p.wait_for_timeout(100);T('finished: the screen may turn off',J(p,"__w.on")==0,J(p,"__w.on"));T('no errors',not p.errs,p.errs)
  p=start();go(p);p.js("A.fmexit()");p.p.wait_for_timeout(300);p.p.evaluate("()=>{document.querySelector('[data-a=discard]').click()}");p.p.wait_for_timeout(150);T('discarded: the screen may turn off',J(p,"__w.on")==0 and p.ids()['act'] is None)
  p=start();go(p);p.p.evaluate("()=>{__shift+=6.1*36e5;__d.wakeSync()}");p.p.wait_for_timeout(100);T('forgotten for 6 hours: the screen may turn off',J(p,"__w.on")==0)
  p=start();p.js("A.start({v:S.templates[0].id,d:'2026-12-10'})");J(p,"document.body.click()");p.p.wait_for_timeout(200);T('a workout of an earlier day: no gym mode',p.js("return S.active&&S.active.date")=='2026-12-10' and J(p,"__w.on")==0 and not J(p,"!!document.querySelector('.gymb,.gymg')"))
  # ---- not allowed, not possible
  for m,tx in(('no','Low Power Mode'),('none','iOS 18.4')):
    p=start(m);go(p);p.js("A.fmexit();A.gym()");p.p.wait_for_timeout(500);T(m+': it says why',tx in p.p.inner_text('#gymawake') and J(p,"__w.on")==0,p.p.inner_text('#gymawake'));T(m+': no errors',not p.errs,p.errs)
    if m=='no':J(p,"localStorage.setItem('t.wake','ok')");p.p.click('#modal .keep');p.p.wait_for_timeout(150);T('allowed later: the next tap turns it on',J(p,"__w.on")==1)
  # ---- a rest that was started in the version before (no "tr")
  p=start();i=go(p);p.js("A.fmexit();d.startTimer(120)");p.p.wait_for_timeout(100);p.c.add_init_script("if(!sessionStorage.x){sessionStorage.x=1;const w=JSON.parse(localStorage['ironbook.workout']);delete w.tr;localStorage['ironbook.workout']=JSON.stringify(w)}");p.reload();p.p.wait_for_timeout(300);T('kept by the version before: workout and timer are there',p.ids()['act']==i and near(sec(p,'#timer b'),118,6))
  # ---- signed out by the rule? never during a workout
  p=start();i=go(p);J(p,"localStorage.setItem('ironbook.remember','0')");away(p,900);T('15 minutes away without "Remember me": still signed in, same workout',p.ids()['act']==i and J(p,"__w.on")==1);T('no errors at the end',not p.errs,p.errs);b.close()
finally:pass
print(f'passed {ok}, failed {bad}');sys.exit(bool(bad))
