"""The under-18 mark (u18) between phones: it reaches the server, an older version cannot lose it, and phones do not send it back and forth.
Two or three phones with the made-up server of workout_test.py (no real account, no real network).
Usage: python3 tools/age_sync_test.py <folder of the version before>"""
import sys,os,re,json
from playwright.sync_api import sync_playwright
here=os.path.dirname(os.path.abspath(__file__));old=sys.argv[1]
# the harness = everything in workout_test.py before its own tests
src=open(here+'/workout_test.py').read();i=src.index('srv=[]\ntry:');exec(compile(src[:i],here+'/workout_test.py','exec'))
AGE="S.profile.age=a;d.save()"
GEN="const p=S.profile;return [p.age,!!p.u18,IB_PLAN.genOk(p),IB_PLAN.targets(p)===null]"
OFF=lambda p,a:p.js(GEN)==[a,True,False,True]
srvp=lambda:ROWS[UA_]['data']['profile']
def quiet(name,*P):# once everything is joined, more syncing sends nothing
  for _ in range(2):
    for p in P:p.synced()
  n=len(SENT)
  for _ in range(4):
    for p in P:T(name+': synced',p.synced())
  T(name+': nothing is sent any more',len(SENT)==n,len(SENT)-n)
def start(ua,ub):
  alone();row(UA_);A=Phone(b,ua,UA_,data(UA_));A.synced();B=Phone(b,ub,UA_);B.synced();return A,B
def end(name,*P):
  T(name+': no errors',not any(p.errs for p in P),[p.errs for p in P]);T(name+': no question about it',all(not p.js("return (S.conf||[]).some(c=>c.k==='profile:u18')") for p in P))
  T(name+': history and plans data stay',all(p.js("return S.templates.length===2&&S.weights.length===1&&S.targets.rest.kcal===2400") for p in P))
with sync_playwright() as pw:
  b=pw.chromium.launch(args=['--ignore-certificate-errors','--proxy-server=direct://','--host-resolver-rules=MAP *.supabase.co 127.0.0.1:9']);sn=serve(copyapp(root,'new'));so=serve(copyapp(old,'old'));N_=f'http://127.0.0.1:{sn.server_port}/index.html';O_=f'http://127.0.0.1:{so.server_port}/index.html'
  # new and new: 17 on one, 30 on the other
  A,B=start(N_,N_);quiet('new/new before',A,B);A.js(AGE,17);A.synced();T('new/new: the mark is on the server',srvp()['age']==17 and srvp().get('u18')==1,srvp());B.synced();T('new/new: off on B at once',OFF(B,17),B.js(GEN));B.js(AGE,30);B.synced();A.synced();T('new/new: 30 on B does not switch on',OFF(A,30) and OFF(B,30),(A.js(GEN),B.js(GEN)));quiet('new/new',A,B);end('new/new',A,B)
  # the way to 18: confirmed on B, on everywhere, and stays on
  B.js("S.profile.u18=0;d.save()");B.synced();A.synced();T('confirmed on B: on for A too',A.js(GEN)==[30,False,True,False] and B.js(GEN)==[30,False,True,False],(A.js(GEN),B.js(GEN)));quiet('confirmed',A,B)
  # 17 typed on the old phone (the reported case)
  A,B=start(N_,O_);B.js(AGE,17);B.synced();T('old writes 17: no mark yet',srvp()['age']==17 and not srvp().get('u18'));A.synced();T('17 on old: A is off',OFF(A,17));T('17 on old: A sends the mark',srvp().get('u18')==1,srvp());B.synced();B.js(AGE,30);B.synced();A.synced();T('then 30 on old: A stays off',OFF(A,30),A.js(GEN));quiet('17 on old',A,B)
  C=Phone(b,N_,UA_);C.synced();T('third phone, signed in later: off',OFF(C,30),C.js(GEN));quiet('three phones',A,B,C);end('17 on old',A,B,C)
  # the old one writes 30 before it has seen the mark of A
  A,B=start(N_,O_);B.js(AGE,17);B.synced();A.synced();B.js(AGE,30);B.synced();A.synced();T('30 on old before it saw the mark: A stays off',OFF(A,30) and srvp().get('u18')==1,(A.js(GEN),srvp()));quiet('30 before',A,B);end('30 before',A,B)
  # 17 on the new one, 30 on the old one
  A,B=start(N_,O_);A.js(AGE,17);A.synced();B.synced();B.js(AGE,30);B.synced();A.synced();T('17 on new, 30 on old: A stays off',OFF(A,30),A.js(GEN));quiet('17 on new',A,B);end('17 on new',A,B)
  # an older version loses the mark altogether (reset or a backup there)
  B.js("delete S.profile.u18;d.save()");B.synced();T('lost on the server',not srvp().get('u18'));A.synced();T('lost by the old one: A puts it back',OFF(A,30) and srvp().get('u18')==1,srvp());quiet('lost',A,B)
  # a phone that signs in while the server still has 17 without the mark
  alone();row(UA_);O=Phone(b,O_,UA_,data(UA_));O.synced();O.js(AGE,17);O.synced();C=Phone(b,N_,UA_);C.synced();T('first sign-in at 17: off, and the mark is sent',OFF(C,17) and srvp().get('u18')==1,srvp());O.synced();O.js(AGE,30);O.synced();C.synced();T('… then 30 on old: stays off',OFF(C,30));quiet('first sign-in',O,C);end('first sign-in',O,C)
  # B offline: the old phone goes 17, A sees it, then 30; B comes back only then
  alone();row(UA_);A=Phone(b,N_,UA_,data(UA_));A.synced();B=Phone(b,N_,UA_);B.synced();O=Phone(b,O_,UA_);O.synced();B.ph['down']=True;O.js(AGE,17);O.synced();A.synced();O.synced();O.js(AGE,30);O.synced();T('B offline: does not know yet',B.js(GEN)==[30,False,True,False]);B.js("S.log[d.today()]={items:[{meal:'Lunch',food:'banana',g:120}]};d.save()");B.ph['down']=False;B.synced();T('B back online: off',OFF(B,30),B.js(GEN));A.synced();T('B offline: its food is there',A.js("return S.log[d.today()].items.length")==1);quiet('B offline',A,B,O);end('B offline',A,B,O)
  # 17 typed offline on B, meanwhile other changes on A
  A,B=start(N_,N_);B.ph['down']=True;B.js(AGE,17);T('17 offline: off at once',OFF(B,17));A.js("S.profile.meals=5;d.save()");A.synced();B.ph['down']=False;B.synced();A.synced();T('17 offline: reaches A',OFF(A,17) and A.js("return S.profile.meals")==5,A.js(GEN));quiet('17 offline',A,B);end('17 offline',A,B)
  # the update itself: a phone that already had 17 under the old version sends the mark at the first start
  alone();d17=data(UA_);d17['p']['ka']['profile']['age']=17;row(UA_,d=copy.deepcopy(d17['p']['ka']));O=Phone(b,O_,UA_,d17);O.synced();keep={k:v for k,v in O.p.evaluate("()=>({...localStorage})").items() if not k.startswith('t.')};T('before the update: no mark',not srvp().get('u18'));O.c.close();ALIVE.remove(O)
  A=Phone(b,N_,UA_,extra=keep);A.synced();T('update at 17: the mark is sent without any change',OFF(A,17) and srvp().get('u18')==1,srvp());n=len(SENT);A.reload();A.synced();A.reload();A.synced();T('update at 17: sent once',len(SENT)==n,len(SENT)-n)
  # an answer lost on the way
  A,B=start(N_,O_);B.js(AGE,17);B.synced();LOSE[0]=1;A.synced();A.synced();T('answer lost: off, mark on the server',OFF(A,17) and srvp().get('u18')==1);quiet('answer lost',A,B)
print(f'passed {ok}, failed {bad}');os.system('rm -rf /tmp/wktest_%d*'%os.getpid());sys.exit(bad>0)
