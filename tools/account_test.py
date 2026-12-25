"""Sign-in rule, reset and backups, and (--age) the age limits between two phones. The app is served from memory: nothing is written to disk.
Usage: python3 account_test.py <app folder> [--only=delete] [--age <version before folder>]   (workout_test.py beside it, or its path in WORKOUT_TEST)"""
import sys,os
ARG=sys.argv[1:];APP=os.path.abspath(ARG[0]);AGE=os.path.abspath(ARG[ARG.index('--age')+1]) if '--age' in ARG else None
WT=os.environ.get('WORKOUT_TEST') or os.path.join(os.path.dirname(os.path.abspath(globals().get('__file__','x'))),'workout_test.py')
sys.argv=[WT,APP];__file__=WT;exec(compile(open(WT).read().split('srv=[]\ntry:')[0],WT,'exec'),globals())
sys.path.insert(0,os.path.dirname(WT));from answers import ANS,FULL
# only names every version has, so the version before works too
HOOK="window.__d={get S(){return S},get ALL(){return ALL},get W(){return W},get USER(){return USER},A,render,go,today,save,newSession,sync,restoreText:t=>restore(t),myAll,leaveNow,hGet,hSet,bgAllowed,genPlan,dayTarget,synced:()=>USER&&!unsynced(USER.id)};\n"
def copyapp(src):# an app folder as {path: bytes}
  M={}
  for d,_,L in os.walk(src):
    if '.git' in d.split(os.sep):continue
    for f in L:M['/'+os.path.relpath(os.path.join(d,f),src).replace(os.sep,'/')]=open(os.path.join(d,f),'rb').read()
  t=M['/index.html'].decode();assert t.count(MARK)==1;M['/index.html']=t.replace(MARK,HOOK+MARK).encode();return M
def serve(M):# s.app can be replaced by another version on the same address
  class R(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
    def do_GET(s):
      p=U.urlparse(s.path).path;b=s.server.app.get('/index.html' if p=='/' else p);s.send_response(200 if b is not None else 404);s.send_header('Content-Type',s.guess_type(p));s.send_header('Cache-Control','no-store');s.send_header('Content-Length',str(len(b or b'')));s.end_headers();s.wfile.write(b or b'')
  s=Srv(('127.0.0.1',0),R);s.app=M;threading.Thread(target=s.serve_forever,daemon=True).start();return s
AK='sb-'+SB+'-auth-token'
def waitfor(p,x,ms=6000):
  try:p.p.wait_for_function(x,timeout=ms);return True
  except Exception:return False
isin=lambda p:p.p.evaluate("()=>!!__d.USER&&!document.querySelector('.gate')")
out=lambda p:waitfor(p,"()=>window.__d&&!__d.USER&&document.querySelector('#app>.gate:not(.sk)')")
notok=lambda p:p.p.evaluate("k=>!localStorage.getItem(k)&&!sessionStorage.getItem(k)",AK)
saved=lambda p:p.p.evaluate("()=>localStorage.getItem('ironbook.v2')")
def loaded(p):p.p.wait_for_function("()=>window.__d");p.p.wait_for_timeout(700)
def away(p,m):# m minutes in the background
  p.p.evaluate("()=>{Object.defineProperty(document,'hidden',{configurable:true,get:()=>true});document.dispatchEvent(new Event('visibilitychange'))}");p.p.wait_for_timeout(50);p.day(m/1440)
  p.p.evaluate("()=>{Object.defineProperty(document,'hidden',{configurable:true,get:()=>false});document.dispatchEvent(new Event('visibilitychange'))}");p.p.wait_for_timeout(250)
def later(p,m):# leaves the page, comes back m minutes later
  p.p.goto(p.url.replace('index.html','manifest.json'));p.p.evaluate("m=>localStorage.setItem('t.shift',(+localStorage.getItem('t.shift')||0)+m*6e4)",m);p.p.goto(p.url);loaded(p)
def closeopen(p,m=0):# the app is closed: this tab's storage is gone
  p.p.close();p.p=p.c.new_page();p.p.on('pageerror',lambda e:p.errs.append(str(e)));later(p,m)
def norem(b,u):# signed in without "Remember me", at noon
  alone();row(UA_);p=Phone(b,u,UA_,data(UA_));p.synced();p.day(0,[12,0]);p.p.evaluate("k=>{localStorage.setItem('ironbook.remember','0');sessionStorage.setItem(k,localStorage.getItem(k));localStorage.removeItem(k);localStorage.removeItem('ironbook.lastSeen')}",AK);p.reload();return p
START="A.start({v:S.templates[0].id});S.active.ex[0].sets[0].w='60';S.active.ex[0].sets[0].r='8';S.active.ex[0].sets[0].done=true;d.save();A.fmexit();return S.active.id"
def core(p):return json.dumps(json.loads(p.js("return JSON.stringify([S.sessions,S.templates,S.weights,S.log,S.plans,S.program])")),sort_keys=True)
def two(a,b_):
  alone();row(UA_);p=Phone(BR,a,UA_,data(UA_));p.synced();q=Phone(BR,b_,UA_);q.synced();return p,q
def signin(p,u):p.p.evaluate("([k,s])=>{localStorage.setItem(k,s);localStorage.setItem('ironbook.remember','1')}",[AK,json.dumps(session(u))]);p.p.reload();loaded(p)
def modal(p):p.p.wait_for_timeout(250);return p.p.evaluate("()=>document.querySelector('#modal').hidden?'':document.querySelector('#modal').innerText")
def reset(p):p.js("A.mclose();d.go('more')");p.p.wait_for_selector('[data-a=reset]',timeout=8000);p.p.wait_for_timeout(900);p.p.click('[data-a=reset]');p.p.wait_for_timeout(500);p.p.click('#modal .kill');p.p.wait_for_timeout(300)
def keys(v):
  if isinstance(v,dict):
    for k,x in v.items():yield k;yield from keys(x)
  elif isinstance(v,list):
    for x in v:yield from keys(x)
# ---------- deleting the account: a made-up photo store beside the made-up server
STORE={};GONE=set();CALLS=[];CO={'access-control-allow-origin':'*','access-control-allow-headers':'*','access-control-allow-methods':'*'}
def store(p,F):# F: what goes wrong. list=n: the first n lists fail; remove=n: the n-th removal fails; refuse={names}: not removed, no error; cut='remove'|'rpc'|'after': the connection is lost there; rpc=True: the server says no
  def f(r):
    q=r.request;u=U.urlparse(q.url).path;J=lambda o,s=200:r.fulfill(status=s,headers={**CO,'content-type':'application/json'},body=json.dumps(o))
    if q.method=='OPTIONS':return r.fulfill(status=204,headers=CO)
    if p.ph['down']:return r.abort()
    me=json.loads(base64.urlsafe_b64decode(q.headers['authorization'].split('.')[1]+'=='))['sub'];CALLS.append(q.method+' '+u.split('/v1/')[1])
    if u.endswith('/auth/v1/user'):return J({'code':'user_not_found','message':'User from sub claim in JWT does not exist'},403) if me in GONE else J(session(me)['user'])
    if 'rpc/delete_my_account' in u:
      if F.get('rpc'):return J({'message':'internal','code':'XX000'},500)
      if F.get('cut')=='rpc':p.ph['down']=True;return r.abort()
      ROWS.pop(me,None);GONE.add(me)
      if F.get('cut')=='after':F.pop('cut');return r.abort()
      return J(None)
    b=json.loads(q.post_data or '{}');L=STORE.setdefault(me,[])
    if '/object/list/' in u:
      if F.get('hold') is not None and len(F['hold'])<1:F['hold'].append(lambda:J([{'name':n,'id':n} for n in L] if b['prefix']==me else []));return
      if F.get('list'):F['list']-=1;return J({'statusCode':'500','error':'x','message':'broken'},500)
      return J([{'name':n,'id':n} for n in L[b.get('offset') or 0:][:min(1000,b['limit'])]] if b['prefix']==me else [])
    if q.method=='DELETE':
      if 'remove' in F:
        F['remove']-=1
        if F['remove']==0:return J({'statusCode':'500','error':'x','message':'broken'},500)
      if F.get('cut')=='remove' and sum(c.startswith('DELETE') for c in CALLS)==2:p.ph['down']=True;return r.abort()
      N={n[len(me)+1:] for n in b['prefixes'] if n.startswith(me+'/')}-set(F.get('refuse',()));STORE[me]=[n for n in L if n not in N];return J([{'name':me+'/'+n} for n in L if n in N])
    return J([])
  for x in('**/storage/v1/**','**/auth/v1/user','**/rpc/delete_my_account'):p.c.route(x,f)
def photos(n):return [f'2026-01-01_{i:05}.jpg' for i in range(n)]+[f'.t_2026-01-01_{i:05}.jpg' for i in range(n)]
def delgo(p,again=False):
  if not again:p.js("A.delacct({})");p.p.wait_for_selector('#modal:not([hidden]):not(.prep) [data-a=delgo]')
  p.p.wait_for_timeout(500);p.p.click('[data-a=delgo]');p.p.wait_for_function("()=>!__d.USER||document.querySelector('#dele')",timeout=60000);p.p.wait_for_timeout(200);e=p.p.query_selector('#dele');return e.inner_text() if e else ''
def deletion(b,new):
  def start(n,F):
    alone();GONE.clear();CALLS.clear();STORE.clear();STORE[UA_]=photos(n);STORE[UB]=photos(2);row(UA_);row(UB,'b');p=Phone(b,new,UA_,data(UA_));p.F=F;store(p,F);p.synced();p.js("d.hSet({pain:['k']})");return p
  def gone(p,t):
    T(t+': account and photos gone on the server',UA_ in GONE and not STORE[UA_] and UA_ not in ROWS,(len(STORE[UA_]),GONE));T(t+': nothing left on the phone, sign-in screen',out(p) and notok(p) and UA_ not in p.p.evaluate("()=>JSON.stringify(localStorage)"),p.p.evaluate("()=>Object.keys(localStorage)"))
    T(t+': the other account untouched',STORE[UB]==photos(2) and UB in ROWS and UB not in GONE);T(t+': no errors',not p.errs,p.errs)
  def kept(p,t,e,*w):
    T(t+': the account is still there',UA_ in ROWS and UA_ not in GONE and isin(p) and UA_ in saved(p));T(t+': says why and what to do',all(x in e for x in w),e)
  for n in(0,3,2300):
    p=start(n,{});e=delgo(p);T(f'{n} photos: no message about an error',not e,e);gone(p,f'{n} photos');i=[k for k,c in enumerate(CALLS) if 'delete_my_account' in c];T(f'{n} photos: the account last, once, after an empty list',len(i)==1 and i[0]==len(CALLS)-1 and 'list' in CALLS[i[0]-1],CALLS[-3:])
  p=start(3,{});p.js("A.delacct({})");p.p.wait_for_timeout(600);x=modal(p);T('the sheet: what goes, what stays, cannot be undone',all(w in x for w in('What will be deleted','All progress photos','What stays','Backup files','coach','other phones',"can't be undone")),x);p.js("A.mclose()");p.p.wait_for_timeout(300);T('Cancel: nothing happened',not CALLS or not any('DELETE' in c or 'delete_my' in c for c in CALLS))
  p=start(3,{'list':1});e=delgo(p);kept(p,'list fails',e,'did not delete all photos');T('list fails: photos untouched',STORE[UA_]==photos(3));T('… second try',not delgo(p,True));gone(p,'… second try')
  p=start(300,{'remove':2});e=delgo(p);kept(p,'second portion fails',e,'did not delete all photos','Try again');T('… the first 100 photos are gone (and later their small copies), the rest is there',len([x for x in STORE[UA_] if x[0]!='.'])==200 and len(STORE[UA_]) in(400,500),len(STORE[UA_]));T('… second try',not delgo(p,True));gone(p,'… second try')
  one=photos(3)[4];p=start(3,{'refuse':[one]});e=delgo(p);kept(p,'refused without an error',e,'did not delete all photos');T('… only the refused one is left',STORE[UA_]==[one],STORE[UA_]);p.F['refuse']=[];T('… second try',not delgo(p,True));gone(p,'… second try')
  p=start(300,{'cut':'remove'});e=delgo(p);kept(p,'connection lost between portions',e,'Check your connection');p.F.pop('cut');p.ph['down']=False;T('… second try',not delgo(p,True));gone(p,'… second try')
  p=start(3,{'cut':'rpc'});e=delgo(p);kept(p,'connection lost before the account',e,'photos are deleted','Check your connection');T('… photos are gone',not STORE[UA_]);p.F.pop('cut');p.ph['down']=False;p.reload();T('… second try after another start',not delgo(p));gone(p,'… second try')
  p=start(3,{'cut':'after'});e=delgo(p);T('answer lost after deleting: the app finds out by itself',not e,e);gone(p,'answer lost')
  p=start(3,{'rpc':True});e=delgo(p);kept(p,'the server refuses the account',e,'account is still here')
  p=start(3,{});p.ph['down']=True;p.c.set_offline(True);e=delgo(p);kept(p,'offline',e,'Check your connection');p.c.set_offline(False);p.ph['down']=False
  # the account is changed while photos are being deleted (review v106): never the other account
  p=start(3,{'hold':[]});p.js("A.delacct({})");p.p.wait_for_selector('#modal:not([hidden]):not(.prep) [data-a=delgo]');p.p.wait_for_timeout(500);p.p.click('[data-a=delgo]')
  for _ in range(40):
    p.p.wait_for_timeout(50)
    if p.F['hold']:break
  p.js("d.leaveNow('local')");p.p.wait_for_timeout(300);T('signing out waits while deleting',isin(p) and UA_ in saved(p))
  p.p.evaluate("s=>{for(const st of [localStorage,sessionStorage])if(st.getItem('"+AK+"'))st.setItem('"+AK+"',s)}",json.dumps(session(UB)));p.F['hold'][0]();p.p.wait_for_timeout(1500)
  T('another sign-in meanwhile: neither account is deleted',not GONE and UA_ in ROWS and UB in ROWS and not any('delete_my_account' in c for c in CALLS),CALLS[-4:]);T('… photos of both are there',STORE[UB]==photos(2) and STORE[UA_]==photos(3),STORE)
  # one photo: "deleted" only when it is really gone
  ph=photos(1)[0]
  for F,w in(({},'Photo deleted'),({'refuse':[ph]},'Could not delete'),({'remove':1},'Could not delete')):
    p=start(1,F);p.js("const b=document.createElement('button');b.dataset.a='phdel';b.dataset.v=a;b.textContent='x';A.phdel({v:a},b)",UA_+'/'+ph);p.p.wait_for_timeout(600);p.p.click('[data-a=hardok]');x=waitfor(p,f"()=>[...document.querySelectorAll('.toast')].some(t=>t.innerText.includes('{w}'))");T(f'one photo {F}: {w}',x and (ph in STORE[UA_])==bool(F),STORE[UA_])
with sync_playwright() as pw:
  BR=b=pw.chromium.launch(args=['--proxy-server=direct://','--host-resolver-rules=MAP *.supabase.co 127.0.0.1:9']);s1=serve(copyapp(APP));new=f'http://127.0.0.1:{s1.server_port}/index.html'
  deletion(b,new)
  if '--only=delete' in ARG:alone();print(f'passed {ok}, failed {bad}');sys.exit(bad>0)
  # ---------- 1. sign-in rule
  p=norem(b,new);k=saved(p);T('no tick: in after a reload of the same tab',isin(p));away(p,1.5);T('no tick: 1.5 min away stays in',isin(p));away(p,2.5);T('no tick: 2.5 min away signs out',out(p) and notok(p));T('… data stays on the phone',json.loads(saved(p))['p']['ka']['cloud']==UA_ and json.loads(saved(p))['p']['ka']['templates']==json.loads(k)['p']['ka']['templates']);signin(p,UA_);T('… and is there after signing in',isin(p) and p.js("return S.templates.length")==2);T('sign-in rule: no errors',not p.errs,p.errs)
  p=norem(b,new);closeopen(p);T('no tick: closing signs out',out(p) and notok(p))
  p=norem(b,new);later(p,1);T('no tick: 1 min on another page stays in',isin(p));later(p,5);T('no tick: 5 min on another page signs out',out(p) and notok(p))
  p=norem(b,new);p.p.evaluate("k=>{localStorage.setItem('ironbook.remember','1');localStorage.setItem(k,sessionStorage.getItem(k));sessionStorage.removeItem(k)}",AK);p.reload();away(p,600);T('tick: 10 h away stays in',isin(p));closeopen(p,3000);T('tick: closed for 2 days stays in',isin(p))
  p=norem(b,new);i=p.js(START)
  for m in(3,200):away(p,m);T(f'workout: {m} min away stays in',isin(p) and p.ids()['act']==i)
  closeopen(p,30);T('workout: closing the app stays in',isin(p) and p.ids()['act']==i);p.js("A.finish()");away(p,3);T('workout finished: 3 min away signs out',out(p) and notok(p));T('… the workout is kept',i in saved(p))
  p=norem(b,new);i=p.js(START);p.js("A.finish()");closeopen(p);T('workout finished: closing signs out',out(p))
  p=norem(b,new);i=p.js(START);away(p,366);T('workout for 6.1 h: signs out',out(p) and notok(p));T('… the workout is kept',i in saved(p))
  p=norem(b,new);i=p.js(START);closeopen(p,366);T('workout, closed for 6.1 h: signs out',out(p));T('… the workout is kept',i in saved(p))
  # by hand, without a connection
  alone();row(UA_);p=Phone(b,new,UA_,data(UA_));p.synced();p.ph['down']=True;p.c.set_offline(True);i=p.js(DO);p.js("A.signout()");T('signed out by hand offline: at once',out(p) and notok(p));T('… unsynced workout kept hidden',i in saved(p) and 'Upper A' not in p.p.inner_text('#app'));p.c.set_offline(False);p.ph['down']=False;p.p.evaluate("()=>dispatchEvent(new Event('online'))");p.p.wait_for_timeout(1500);T('… internet back: still out',out(p) and notok(p));p.p.reload();loaded(p);T('… another start: still out',out(p) and notok(p));signin(p,UA_);p.synced();T('… same account again: the workout is there and synced',p.ids()['ses']==[i] and [z['id'] for z in ROWS[UA_]['data']['sessions']]==[i],p.ids())
  # an answer for the old sign-in comes after signing out
  p=fresh(b,new);held=[];p.c.route('**/auth/v1/token**',lambda r:held.append(r) if r.request.method=='POST' else r.fallback());p.synced();p.p.evaluate("k=>{const s=JSON.parse(localStorage.getItem(k));s.expires_at=Math.floor(Date.now()/1000)+20;localStorage.setItem(k,JSON.stringify(s))}",AK);p.p.reload();loaded(p)
  for _ in range(20):
    if held:break
    p.p.wait_for_timeout(200)
  T('late answer: a renewal was on its way',bool(held) and isin(p));p.js("A.signout()");out(p)
  for r in held:r.fulfill(status=200,headers={'access-control-allow-origin':'*','content-type':'application/json'},body=json.dumps(session(UA_)))
  p.p.wait_for_timeout(800);T('late answer: the old sign-in does not come back',out(p) and notok(p));p.p.reload();loaded(p);T('late answer: nor after another start',out(p) and notok(p))
  # ---------- 2. backups and reset
  A,B=two(new,new);i=A.js(DO);A.synced();B.synced();bk=A.p.evaluate("()=>JSON.stringify(__d.myAll())");j=A.js(DO);A.synced();B.synced();T('backup: both phones have two workouts',sorted(B.ids()['ses'])==sorted([i,j]));A.p.evaluate("t=>__d.restoreText(t)",bk);x=modal(A);T('own backup: sheet with now and in the backup',re.search(r'Now\s+In the backup',x) and re.search(r'Training\s+2\s+1\b',x) and 'your account' in x,x);T('own backup: the first line warns',x.split('\n')[1:2]==['This overwrites everything you have now, on all your devices.'] or x.index('This overwrites')<x.index('In the backup'),x);T('own backup: nothing replaced before the button',len(A.ids()['ses'])==2);A.p.click('[data-a=bkok]');A.p.wait_for_timeout(300);T('own backup: replaced',A.ids()['ses']==[i] and A.js("return S.cloud")==UA_);T('own backup: on the server',A.synced() and [z['id'] for z in ROWS[UA_]['data']['sessions']]==[i]);B.synced();x=B.ids();T('own backup: other phone the same',x['ses']==[i] and not x['conf'],x)
  for _ in range(2):A.p.evaluate("t=>__d.restoreText(t)",bk);A.p.wait_for_timeout(300);A.p.click('[data-a=bkok]');A.p.wait_for_timeout(200)
  A.synced();B.synced();A.synced();x,y=A.ids(),B.ids();T('restored three times: no duplicates',x==y and x['ses']==[i] and A.js("return S.templates.length===2&&S.weights.length===1"),(x,y))
  k=core(A);o=json.loads(bk);q=copy.deepcopy(o);q['p']['ka']['cloud']=UB;q['acc']={'id':UB,'email':'b@t.lt','at':'2026-12-20'};A.p.evaluate("t=>__d.restoreText(t)",json.dumps(q));x=modal(A);T('backup of another account: refused, says whose','another account' in x and 'b@t.lt' in x and not A.p.query_selector('#modal [data-a=bkok]'),x);A.js("A.mclose()")
  q=copy.deepcopy(o);q.pop('acc');q['p']['ka'].pop('cloud');A.p.evaluate("t=>__d.restoreText(t)",json.dumps(q));x=modal(A);T('unknown backup: refused, says why','does not say which account' in x and not A.p.query_selector('#modal [data-a=bkok]'),x);A.js("A.mclose()")
  q=copy.deepcopy(o);q['p']['ka']['sessions']='x'
  for n,t in(('text','abc'),('empty',''),('{}','{}'),('cut in half',bk[:len(bk)//2]),('a list','[]'),('workouts are not a list',json.dumps(q))):
    A.p.evaluate("()=>document.querySelectorAll('.toast').forEach(t=>t.remove())");A.p.evaluate("t=>__d.restoreText(t)",t);A.p.wait_for_timeout(120);T(f'damaged backup ({n}): refused, says so','Ironbook backup' in A.p.evaluate("()=>[...document.querySelectorAll('.toast')].map(x=>x.innerText).join()") and not A.p.query_selector('#modal:not([hidden]) [data-a=bkok]'))
  T('refused backups changed nothing',core(A)==k and A.synced() and [z['id'] for z in ROWS[UA_]['data']['sessions']]==[i]);T('backups: no errors',not A.errs+B.errs,A.errs+B.errs)
  for off in(False,True):
    n='reset offline' if off else 'reset online';A,B=two(new,new);i=A.js(DO);A.synced();B.synced();B.ph['down']=True;j=B.js(DO)
    if off:A.ph['down']=True
    reset(A);x=A.ids();T(n+': empty, still the same account',not x['ses'] and A.js("return S.cloud===a&&!!S.rst&&!S.templates.some(t=>t.id==='taa')",UA_),x)
    if off:
      T(n+': the server does not know yet',len(ROWS[UA_]['data']['sessions'])==1);A.p.reload();loaded(A);T(n+': still empty after another start',not A.ids()['ses'] and isin(A));A.ph['down']=False
    T(n+': emptied on the server',A.synced() and not ROWS[UA_]['data']['sessions'],ROWS[UA_]['data']['sessions']);B.ph['down']=False;T(n+': other phone joins',B.synced());x=B.ids();T(n+': old gone there, its own new one stays',x['ses']==[j],x);A.synced();T(n+': the same on both',A.ids()['ses']==[j]==[z['id'] for z in ROWS[UA_]['data']['sessions']],A.ids());T(n+': no errors',not A.errs+B.errs,A.errs+B.errs)
  # ---------- 3. age between two phones
  if AGE:
    OLD=copyapp(AGE);s2=serve(OLD);oldu=f'http://127.0.0.1:{s2.server_port}/index.html'
    gen=lambda p:p.js("return IB_PLAN.genOk(S.profile)");lim=lambda p:p.js("return !IB_PLAN.genOk(S.profile)&&d.genPlan('rest',4,['all'])===null&&d.dayTarget(d.today()).kcal===0&&!d.bgAllowed(S.profile)")
    prof=lambda p:p.js("return {age:S.profile.age,u18:S.profile.u18}");srvp=lambda:{k:ROWS[UA_]['data']['profile'].get(k) for k in('age','u18')}
    def setage(p,v):
      p.js("A.mclose();d.go('more')");p.p.wait_for_timeout(1000);q='#app input[data-k=age]';p.p.click(q);p.p.fill(q,'');p.p.type(q,str(v));p.p.evaluate("()=>document.activeElement.blur()");p.p.wait_for_timeout(200)
    def adult(p):p.js("S.plans=[d.genPlan('train',4,['all']),d.genPlan('rest',4,['all'])];d.save()");p.js(DO);p.synced()
    SENT.clear()
    A,B=two(new,new);adult(A);B.synced();k=core(B);T('30: both may generate',gen(A) and gen(B));setage(A,17);T('17 on A: limits at once',lim(A),prof(A));T('17 on A: B not yet',gen(B));A.synced();B.synced();T('17 on A: B has the limits after syncing',lim(B),prof(B));T('17: plans, days and history unchanged on both',core(B)==k==core(A),(core(B)==k,core(A)==k));T('17: no question on B',B.ids()['conf']==0)
    A,B=two(new,new);adult(A);B.synced();B.ph['down']=True;setage(A,17);A.synced();B.js("S.weights.push({date:d.today(),kg:79});d.save()");j=B.js(DO);T('B offline: still allowed',gen(B));B.ph['down']=False;B.synced();A.synced();T('B back online: limits, its own entries stay',lim(B) and j in B.ids()['ses'] and j in A.ids()['ses'] and A.js("return S.weights.some(w=>w.kg===79)"),(prof(B),B.ids()));T('… limits stay on A',lim(A))
    A,B=two(new,new);adult(A);B.synced();B.ph['down']=True;setage(A,17);A.synced();setage(B,31);B.ph['down']=False;B.synced();A.synced();B.synced();T('B offline writes 31 meanwhile: both stay limited',lim(A) and lim(B),(prof(A),prof(B)))
    A,B=two(new,new);adult(A);B.synced();B.ph['down']=True;setage(B,17);A.ph['down']=True;setage(A,16);A.ph['down']=B.ph['down']=False;A.synced();B.synced();A.synced();B.synced();T('16 on A, 17 on B: limits and the same age',lim(A) and lim(B) and prof(A)==prof(B),(prof(A),prof(B)))
    # one phone has the version before
    A,B=two(new,oldu);adult(A);B.synced();setage(A,17);A.synced();B.synced();B.js("S.weights.push({date:d.today(),kg:78});d.save()");B.js(DO);B.synced();T('version before: u18 is kept on the server',srvp()=={'age':17,'u18':1},srvp());A.synced();T('… and on A',lim(A),prof(A));setage(B,30);B.synced();A.synced();T('version before writes 30: A stays limited until the health questions',prof(A)=={'age':30,'u18':1} and lim(A),prof(A));T('… on the server too',srvp()['u18']==1,srvp())
    A,B=two(new,oldu);adult(A);B.synced();setage(B,17);B.synced();A.synced();T('version before writes 17: A gets the limits',lim(A),prof(A));x=[prof(A),A.js("return 'profile:u18' in JSON.parse(localStorage.getItem('ironbook.sync.'+a)).b",UA_),srvp()];setage(B,30);B.synced();A.synced();T('… then 30: A stays limited',lim(A),{'before (A, u18 in the base of A, server)':x,'after':prof(A)});C2=Phone(b,new,UA_);C2.synced();T('… a third new phone signing in now is limited',lim(C2),(prof(C2),srvp()))
    # 17 -> 18
    A,B=two(new,new);adult(A);B.synced();setage(A,17);A.synced();B.synced();k=core(B);setage(A,18);A.synced();B.synced();T('18 without the check: both still limited',not gen(A) and not gen(B),(prof(A),prof(B)));A.js("A.editgoals()");A.p.wait_for_timeout(150);A.js(ANS+"ANS(d,"+FULL+",'hc')");A.p.wait_for_timeout(200)
    for q in range(4):A.p.click(f'[data-k=h{q}][data-v=n]');A.p.wait_for_timeout(60)
    A.js("d.W.step='sum';d.render()");A.p.wait_for_timeout(100);A.p.click('#wgo');A.p.wait_for_timeout(700);T('18 with the check on A: allowed',gen(A),prof(A));A.synced();B.synced();T('… B allowed after syncing, targets there',gen(B) and B.js("return d.dayTarget(d.today()).kcal")>1200,prof(B));T('… own days, history and food unchanged on B',json.loads(core(B))[:4]==json.loads(k)[:4]);T('… health result only on A',A.js("return !!d.hGet().hc") and not B.js("return !!d.hGet().hc"));T('… so B asks the health questions before a beginner program',not B.js("return d.bgAllowed(S.profile)"))
    # health never leaves the phone
    A.js("d.hSet({hc:{v:1,d:d.today(),yes:true,ok:false},pain:['knee']});S.profile.hc={v:1,yes:true};S.profile.pain=['back'];d.save()");A.synced();A.ph['down']=True;A.js("S.weights.push({date:'2026-12-02',kg:77});S.profile.pain=['back'];d.save()");A.ph['down']=False;A.js("A.signout()");A.p.wait_for_timeout(600)
    x=[k for _,d in SENT for k in keys(d) if k in('hc','pain') or re.fullmatch(r'h[0-3]|hok|hre',k)];T('health and pain in no sent data',len(SENT)>20 and not x,(len(SENT),x));T('… nor on the server',not {'hc','pain'}&set(ROWS[UA_]['data']['profile']));T('health: the sign-out push is included',any(w['kg']==77 for w in ROWS[UA_]['data']['weights']))
    # upgrade on the same address
    for a,want in((30,True),(18,True),(17,False),(16,False),(None,False),(0,False),(300,False)):
      s2.app=OLD;p=fresh(b,oldu);adult(p);p.js("S.profile.age=a;d.save()",a);p.synced();k=core(p);t=p.js("return JSON.stringify(S.targets)");s2.app=s1.app;p.reload();T(f'upgrade, age {a}: '+('allowed' if want else 'limited'),gen(p)==want,prof(p));T(f'upgrade, age {a}: records and targets exactly the same',core(p)==k and p.js("return JSON.stringify(S.targets)")==t);p.synced();T(f'upgrade, age {a}: the same after syncing',core(p)==k and not p.ids()['conf'] and not p.errs,(p.ids(),p.errs))
  alone()
print(f'passed {ok}, failed {bad}');sys.exit(bad>0)
