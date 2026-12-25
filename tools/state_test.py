"""Is it synced? One answer (syState), the same in Me, above the menu, in the sheet and in the note about backups, and never "Synced" while the server lacks something.
Real page, real supabase.js, made-up server of workout_test.py.   Usage: python3 tools/state_test.py [folder of v101, to see the old contradiction]"""
import sys,os,json,re
here=os.path.dirname(os.path.abspath(__file__));old=sys.argv[1] if len(sys.argv)>1 else None
w=open(here+'/workout_test.py').read();sys.argv=[here+'/workout_test.py',old or '-'];w=w[:w.index('srv=[]\ntry:')];__file__=here+'/workout_test.py'
exec(compile(w,__file__,'exec'));HOOK0=HOOK;HOOK=HOOK.replace('uiBusy,','uiBusy,syState,syLine,netSheet,')
NOTE={'ok':'Your data syncs with your account','off':'Everything you do is saved on this phone','in':'Your sign-in has ended','bad':'not saved on this phone'};NOTE.update(retry=NOTE['off'],send=NOTE['ok'],conf=NOTE['ok'],ask=NOTE['ok'])
SEE="const t=q=>{const e=document.querySelector(q);return e&&!e.hidden&&e.getClientRects().length?e.innerText.trim():''};return {k:d.syState(),me:t('#syncm'),note:t('#bkn'),line:t('#netb'),btn:t('#syin'),icon:!!document.querySelector('#syncm svg'),all:document.querySelector('#app').innerText,t:S._t}"
def me(p):p.js("A.mclose();d.go('more')");p.p.wait_for_selector('#bkn',timeout=4000);p.p.wait_for_timeout(150)
def see(p,name,k,u=UA_):
  """the state k, and everything that must be true whatever the state is"""
  x=p.js(SEE);T(f'{name}: {k}',x['k']==k,x);T(name+': the note about backups agrees',NOTE[k] in x['note'],x['note'])
  if x['line']:T(name+': the menu says the same as Me',x['line']==x['me'],(x['line'],x['me']))
  srv_=ROWS[u]['data'].get('sy')==x['t'];T(name+': Synced only when the server has it','Synced' not in x['me'] or srv_ and x['k']=='ok' and x['icon'],(x['me'],srv_))
  T(name+': no two statements',not('Synced' in x['all'] and ('phone only' in x['all'] or 'Offline' in x['all'] or 'Not synced' in x['all'])) and '✓' not in x['me'],x['all'][:400]);T(name+': sign-in button only when needed',bool(x['btn'])==(k=='in'),x['btn']);return x
def till(p,k,ms=9000):
  try:p.p.wait_for_function("k=>__d.syState()===k",arg=k,timeout=ms)
  except Exception:pass
  p.p.wait_for_timeout(60)
CH="S.weights.push({date:'2026-12-%02d',kg:81});d.save()"
OFF="(()=>{Object.defineProperty(navigator,'onLine',{configurable:true,get:()=>localStorage.getItem('t.off')!=='1'})})()"
def off(p,v):p.ph['down']=v;p.p.evaluate("v=>{localStorage.setItem('t.off',v?'1':'0');dispatchEvent(new Event(v?'offline':'online'))}",v)
srv=[]
try:
 with sync_playwright() as pw:
  b=pw.chromium.launch(args=['--ignore-certificate-errors','--proxy-server=direct://','--host-resolver-rules=MAP *.supabase.co 127.0.0.1:9']);sn=serve(copyapp(root,'st'));url=f'http://127.0.0.1:{sn.server_port}/index.html'
  def start():
    alone();row(UA_);row(UB,'b');p=Phone(b,url,UA_,data(UA_));p.c.add_init_script(OFF);p.p.evaluate(OFF);p.synced();me(p);return p
  if old:
    HK=HOOK;HOOK=HOOK0;so=serve(copyapp(old,'so'));HOOK=HK;alone();row(UA_);p=Phone(b,f'http://127.0.0.1:{so.server_port}/index.html',UA_,data(UA_));p.synced();p.js("d.go('more')");p.p.wait_for_timeout(1500);x=p.p.inner_text('#app');T('version before: both sentences at once','Synced ✓' in x and 'on this phone only' in x)
  p=start();x=see(p,'synced','ok');T('… with the time',re.fullmatch(r'Synced · \d\d:\d\d',x['me']),x['me'])
  p.js(CH%2);x=p.js(SEE);T('a change: Saving at once, not Synced',x['k']=='send' and x['me']=='Saving…',x);see(p,'just changed','send');till(p,'ok');x=see(p,'sent by itself, Me not redrawn','ok');T('… the time of the server answer',x['me']=='Synced · '+p.js("const t=new Date(JSON.parse(localStorage.getItem('ironbook.sync.'+a)).ok);return String(t.getHours()).padStart(2,'0')+':'+String(t.getMinutes()).padStart(2,'0')",UA_),x['me'])
  # the server does not answer
  p.ph['down']=True;p.js(CH%3);till(p,'retry');x=see(p,'server silent, unsent','retry');T('… says not synced','Not synced' in x['me'],x);p.p.click('#netb');p.p.wait_for_timeout(500);t=p.p.inner_text('#modal');T('… the sheet too','Not synced' in t and 'Last synced' in t and 'Synced ' not in t.replace('Last synced',''),t)
  p.ph['down']=False;p.p.click('#modal [data-a=netgo]');till(p,'ok');p.p.wait_for_timeout(400);see(p,'tried again','ok')
  p.ph['down']=True;p.js("d.sync()");till(p,'retry');x=see(p,'server silent, nothing to send','retry');T('… only when it was synced',x['me'].startswith('Last synced:'),x);p.ph['down']=False;p.synced()
  # no connection, reopened without one
  me(p);off(p,True);p.p.wait_for_timeout(80);x=see(p,'offline','off');T('… when it was synced',x['me'].startswith('Offline · synced'),x);p.js(CH%4);x=see(p,'offline, changed','off');p.p.click('#netb');p.p.wait_for_timeout(500);t=p.p.inner_text('#modal');T('… the sheet','Offline' in t and 'when the connection is back' in t,t)
  p.reload();me(p);see(p,'reopened offline','off');T('… the change is there',p.js("return S.weights.length")==4);off(p,False);till(p,'ok');see(p,'online again','ok');T('… the server has it',len(ROWS[UA_]['data']['weights'])==4)
  # reopened: nothing is claimed before the server answers
  hold=[];p.c.route('**/rest/v1/profiles**',lambda r:hold.append(r));p.reload();me(p);x=see(p,'reopened, no answer yet','ask');T('… only the last time',x['me'].startswith('Last synced:'),x);p.c.unroute('**/rest/v1/profiles**');[r.abort() for r in hold];till(p,'ok',12000);p.synced();me(p);see(p,'answered','ok')
  # reading works, writing fails
  fail=lambda r:r.fulfill(status=500,headers={'access-control-allow-origin':'*','content-type':'application/json'},body='{"message":"no"}') if r.request.method=='PATCH' else r.fallback()
  p.c.route('**/rest/v1/profiles**',fail);p.js(CH%5);till(p,'retry');x=see(p,'write refused','retry');T('… not called offline','Offline' not in x['all']+x['line'],x);p.c.unroute('**/rest/v1/profiles**',fail);p.synced();me(p);see(p,'write works again','ok')
  # the phone cannot save
  p.js("const o=Storage.prototype.setItem;window.__o=o;Storage.prototype.setItem=function(k,v){if(k==='ironbook.v2')throw new Error('full');return o.call(this,k,v)}");p.js(CH%6);p.p.wait_for_timeout(100);x=p.js(SEE);T('phone full: Me says so',x['k']=='bad' and 'not saved on this phone' in x['me'] and 'Synced' not in x['me']+x['line'],x);T('… the note too',NOTE['bad'] in x['note'],x['note']);p.js("Storage.prototype.setItem=window.__o;A.saveagain()");p.synced();me(p);see(p,'saved again','ok')
  # something to choose
  p.js("S.conf=[{id:'1',k:'profile:goals',v:['gain_s']},{id:'2',k:'profile:goal',v:.05},{id:'3',k:'profile:goals',v:['lose_s','lose']}];d.save()");p.synced();me(p);see(p,'changed in two places','conf');p.p.click('#netb');p.p.wait_for_timeout(500);t=p.p.inner_text('#modal');T('… goals by their names','Stay the same weight' in t and 'Other version: Build muscle' in t and t.count('Lose fat')==1 and '0.05' not in t and 'gain_s' not in t,t);p.js("S.conf=[];d.save()");p.synced()
  # the sign-in has ended
  me(p);p.p.evaluate("k=>localStorage.removeItem(k)",'sb-'+SB+'-auth-token');p.js("return d.sync()");till(p,'in');see(p,'sign-in ended','in');p.js(CH%7);see(p,'… and changed','in');p.p.click('#syin');p.p.wait_for_timeout(500);T('… the button opens the sign-in',p.p.is_visible('#modal #ae'),p.p.inner_text('#modal'))
  T('no errors',not p.errs,p.errs)
  # two accounts on one phone: the unsent changes of one are not the state of the other
  p=start();off(p,True);p.js(CH%8);p.p.evaluate("()=>{__d.leaveNow()}");p.p.wait_for_timeout(400);T('signed out: nothing is claimed','Synced' not in p.p.inner_text('body'))
  p.p.evaluate("([k,v])=>{localStorage.setItem('t.off','0');localStorage.setItem(k,v)}",['sb-'+SB+'-auth-token',json.dumps(session(UB))]);p.ph['down']=False;p.reload();p.synced();me(p);x=see(p,'another account','ok',UB);T('… its own data',p.js("return S.cloud")==UB and p.js("return S.weights.length")==1);T('… the first one was not sent under it',len(ROWS[UB]['data']['weights'])==1 and len(ROWS[UA_]['data']['weights'])==1)
  p.js("d.leaveNow()");p.p.wait_for_timeout(500);p.p.evaluate("([k,v])=>localStorage.setItem(k,v)",['sb-'+SB+'-auth-token',json.dumps(session(UA_))]);p.reload();p.synced();me(p);see(p,'the first one again','ok');T('… its change is sent now',len(ROWS[UA_]['data']['weights'])==2,len(ROWS[UA_]['data']['weights']));T('two accounts: no errors',not p.errs,p.errs)
  alone();b.close()
finally:pass
print(f'{ok} ok, {bad} failed');sys.exit(bad>0)
