"""Finished, reopened and unfinished workouts: nothing disappears, nothing is there twice.
Runs the real page and the real supabase.js against a small server made up here (no real account, no real network).
Usage: python3 tools/workout_test.py <folder with v86: git archive origin/backup-v86>
Needs: pip install playwright && python3 -m playwright install chromium, openssl"""
import sys,os,re,json,shutil,subprocess,time,threading,http.server,functools,ssl,base64,copy,datetime,urllib.parse as U
from playwright.sync_api import sync_playwright
root=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));old=sys.argv[1]
HOOK="window.__d={get S(){return S},edOpen,edClose,hSet,get ALL(){return ALL},A,render,go,today,save,progTemplates,lastInfo,lastSets,newSession,wkDay,wkPark,sync,restoreText:t=>restore(t),myAll,leaveNow,uiBusy,setLang,textScale,get NOCON(){return NOCON},synced:()=>USER&&!unsynced(USER.id)};\n"
MARK="document.addEventListener('click',e=>{if(e.target.id==='modal'"
def copyapp(src,name,ver=None):
  d='/tmp/wktest_'+str(os.getpid())+name;shutil.rmtree(d,ignore_errors=True);shutil.copytree(src,d,ignore=shutil.ignore_patterns('.git'));os.system('chmod -R u+w '+d)
  t=open(d+'/index.html').read();assert t.count(MARK)==1;t=t.replace(MARK,HOOK+MARK)
  if ver:t=re.sub(r'Ironbook v\d+',f'Ironbook v{ver}',t);t=re.sub(r'\?v=\d+',f'?v={ver}',t);s=open(d+'/sw.js').read();open(d+'/sw.js','w').write(re.sub(r"V='\d+'",f"V='{ver}'",s))
  open(d+'/index.html','w').write(t);return d
class H(http.server.SimpleHTTPRequestHandler):
  def log_message(s,*a):pass
class Srv(http.server.ThreadingHTTPServer):
  def handle_error(s,*a):pass
def serve(d,tls=False,port=0):
  s=Srv(('127.0.0.1',port),functools.partial(H,directory=d))
  if tls:
    os.makedirs('/tmp/wkcert',exist_ok=True)
    if not os.path.exists('/tmp/wkcert/c.pem'):subprocess.run('openssl req -x509 -newkey rsa:2048 -nodes -keyout /tmp/wkcert/k.pem -out /tmp/wkcert/c.pem -days 30 -subj /CN=localhost',shell=True,capture_output=True)
    c=ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER);c.load_cert_chain('/tmp/wkcert/c.pem','/tmp/wkcert/k.pem');s.socket=c.wrap_socket(s.socket,server_side=True)
  threading.Thread(target=s.serve_forever,daemon=True).start();return s
ok=bad=0
def T(name,x,info=''):
  global ok,bad
  if x:ok+=1
  else:bad+=1;print('FAIL',name,str(info)[:500])
# ---------- the made-up server ----------
SB='fssdhinrdbdwuhlrpnmw';ROWS={};LOSE=[0];SENT=[]
b64=lambda o:base64.urlsafe_b64encode(json.dumps(o).encode()).decode().rstrip('=')
def session(u):
  e=int(time.time())+400*86400;return {'access_token':'.'.join([b64({'alg':'HS256','typ':'JWT'}),b64({'sub':u,'exp':e,'aud':'authenticated','email':u[-1]+'@t.lt'}),'sig']),'token_type':'bearer','expires_in':400*86400,'expires_at':e,'refresh_token':'r'+u,'user':{'id':u,'email':u[-1]+'@t.lt','aud':'authenticated','app_metadata':{},'user_metadata':{},'created_at':'2026-01-01T00:00:00Z'}}
def shuffle(v):# the real server gives object keys back in another order
  return {k:shuffle(v[k]) for k in sorted(v,key=lambda k:(len(k),k))} if isinstance(v,dict) else [shuffle(x) for x in v] if isinstance(v,list) else v
N=[0]
def api(ph):
  CO={'access-control-allow-origin':'*','access-control-allow-headers':'*','access-control-allow-methods':'*','access-control-expose-headers':'*'}
  def f(r):
    q=r.request;u=U.urlparse(q.url);Q=U.parse_qs(u.query)
    if ph['down']:return r.abort()
    if q.method=='OPTIONS':return r.fulfill(status=204,headers=CO)
    J=lambda o,s=200:r.fulfill(status=s,headers={**CO,'content-type':'application/json'},body=json.dumps(o))
    if '/rest/v1/profiles' in u.path:
      tok=q.headers.get('authorization','').split('.');me=json.loads(base64.urlsafe_b64decode(tok[1]+'=='))['sub'] if len(tok)>1 else None
      if q.method=='GET':return J([copy.deepcopy(ROWS[me])] if me in ROWS and Q.get('id')==['eq.'+me] else [])
      if q.method=='PATCH':
        want=Q.get('updated_at',[''])[0];row=ROWS.get(me)
        if not row or Q.get('id')!=['eq.'+me] or want!=('is.null' if row['updated_at'] is None else 'eq.'+row['updated_at']):return J([])
        b=json.loads(q.post_data);N[0]+=1;SENT.append((me,b['data']));row['data']=shuffle(b['data']);row['name']=b['name'];row['updated_at']=(datetime.datetime(2026,12,22,12)+datetime.timedelta(seconds=N[0])).strftime('%Y-%m-%dT%H:%M:%S.%f')+'+00:00'
        if LOSE[0]:LOSE[0]-=1;return r.abort()
        return J([{'updated_at':row['updated_at']}])
    if '/auth/v1/logout' in u.path:return r.fulfill(status=204,headers=CO)
    if '/auth/v1/' in u.path:return J({})
    if '/storage/' in u.path:return J([])
    return J(None)
  return f
INIT="""(()=>{const D=Date;let s=0;try{s=+localStorage.getItem('t.shift')||0}catch(e){}window.__shift=s;class X extends D{constructor(...a){a.length?super(...a):super(D.now()+window.__shift)}static now(){return D.now()+window.__shift}}window.Date=X;
 if(!localStorage.getItem('t.seed')){localStorage.setItem('t.seed','1');const q=%s;for(const k in q)localStorage.setItem(k,q[k])}})()"""
class Phone:
  def __init__(s,b,url,user=None,data=None,sw=False,w=390,h=844,extra=None):
    s.ph={'down':False};seed={'ironbook.remember':'1',**(extra or {})}
    if user:seed['sb-'+SB+'-auth-token']=json.dumps(session(user))
    if data:seed['ironbook.v2']=json.dumps(data)
    s.c=b.new_context(viewport={'width':w,'height':h},service_workers='allow' if sw else 'block',ignore_https_errors=True,timezone_id='Europe/Vilnius');s.c.add_init_script(INIT%json.dumps(seed));s.c.route(f'**/{SB}.supabase.co/**',api(s.ph))
    for r in('**/fonts.g*/**','**/openfoodfacts.org/**'):s.c.route(r,lambda r:r.abort())
    s.p=s.c.new_page();s.errs=[];ALIVE.append(s);s.p.on('pageerror',lambda e:s.errs.append(str(e)));s.url=url;s.p.goto(url);s.ready()
  def ready(s):s.p.wait_for_function("window.__d&&document.querySelector('#app .hm:not(.sk)')",timeout=15000);s.p.wait_for_timeout(150)
  def js(s,x,*a):return s.p.evaluate("(a)=>{const d=__d,S=d.S,A=d.A;"+x+"}",*(a or [None]))
  def reload(s):s.p.reload();s.ready()
  def day(s,n,hour=None):# n days later
    s.p.evaluate("([n,h])=>{let x=window.__shift+n*864e5;if(h!=null){const t=new Date();t.setTime(t.getTime()+n*864e5);const w=new Date(t);w.setHours(h[0],h[1],0,0);x+=w-t}window.__shift=x;localStorage.setItem('t.shift',x)}",[n,hour])
  def synced(s):
    s.js("A.mclose();if(document.activeElement)document.activeElement.blur();document.querySelectorAll('.toast').forEach(t=>t.remove())")
    for i in range(60):
      s.p.evaluate("()=>{document.querySelectorAll('.toast').forEach(t=>t.remove());return __d.sync()}");s.p.wait_for_timeout(60)
      if s.p.evaluate("()=>__d.synced()"):return True
    return False
  def ids(s):return s.js("return {ses:S.sessions.map(x=>x.id),open:(S.open||[]).map(x=>x.id),act:S.active&&S.active.id,conf:(S.conf||[]).length}")
  def hist(s):
    s.js("A.mclose();d.go('train','history')");s.p.wait_for_timeout(120);return s.p.evaluate("()=>[...document.querySelectorAll('.hrow')].map(r=>r.innerText.replace(/\\s+/g,' '))")
  def opened(s,i):# the exercises of one workout in the history
    s.js("if(!document.querySelector('.hx[data-key=\"h-'+a+'\"]'))A.hist({v:a})",i);s.p.wait_for_timeout(60);return s.p.inner_text('.hx')
def data(u,k='a'):return {'cur':'k'+k,'p':{'k'+k:{'v':3,'name':k,'onb':True,'cloud':u,'program':'ul','pname':'','profile':{'sex':'m','age':30,'height':180,'weight':80,'act':1.465,'goal':0,'goals':['keep'],'train':['gym'],'cardio':[],'diet':['all'],'fav':[],'meals':4,'stepGoal':8000,'lvl':'exp','hcon':{'v':1,'at':'2026-12-01T10:00:00.000Z','on':True}},'steps':{},'targets':{'train':{'kcal':2700,'p':156,'c':330,'f':62},'rest':{'kcal':2400,'p':156,'c':255,'f':62}},
 'templates':[{'id':'ta'+k,'name':'Upper A','rot':True,'ex':[{'name':n,'sets':3,'reps':'8-10'} for n in('Bench press','Barbell row','Lat pulldown')]},{'id':'tb'+k,'name':'Lower A','rot':True,'ex':[{'name':'Back squat','sets':3,'reps':'6-8'}]}],'sessions':[],'active':None,'open':[],'weights':[{'date':'2026-12-01','kg':80}],'custom':[],'plans':[],'log':{},'_t':1}}}
ALIVE=[]
def alone():# phones of the test before must not write to the server any more
  while ALIVE:ALIVE.pop().c.close()
def row(u,k='a',d=None):x=d or data(u,k)['p']['k'+k];ROWS[u]={'id':u,'name':k,'email':k+'@t.lt','role':'client','coach_id':None,'coach_code':None,'updated_at':'2026-12-01T10:00:00.000000+00:00','data':{**copy.deepcopy(x),'sy':1}}
UA_,UB='00000000-0000-4000-8000-00000000000a','00000000-0000-4000-8000-00000000000b'
DO="A.mclose();A.start({v:S.templates[0].id});S.active.ex.forEach((e,i)=>e.sets.forEach(x=>{x.w=String(60+i*10);x.r='8';x.done=true}));const id=S.active.id;A.fmexit();A.finish();return id"
FULL=['Bench press 60×8 · 60×8 · 60×8','Barbell row 70×8 · 70×8 · 70×8','Lat pulldown 80×8 · 80×8 · 80×8']
has=lambda t,L=FULL:all(x in re.sub(r'\s+',' ',t) for x in L)
NEXT="S.active=null;const s=d.newSession(S.templates[0]);return s.ex.map(e=>e.sets[0].w)"
fresh=lambda b,u,**k:(alone(),row(UA_),Phone(b,u,UA_,data(UA_),**k))[2]
def once(p,i):x=p.ids();return x['ses'].count(i)+x['open'].count(i)+(x['act']==i)
srv=[]
try:
 with sync_playwright() as pw:
  b=pw.chromium.launch(args=['--ignore-certificate-errors','--proxy-server=direct://','--host-resolver-rules=MAP *.supabase.co 127.0.0.1:9']);sn=serve(copyapp(root,'new'));so=serve(copyapp(old,'old'));new=f'http://127.0.0.1:{sn.server_port}/index.html';oldu=f'http://127.0.0.1:{so.server_port}/index.html'
  # ---- the reported case: finish, Undo, next day. The version before loses it from the history (the test sees the bug)
  p=fresh(b,oldu);i=p.js(DO);p.js("A.reopen({v:a})",i);p.day(1);p.reload();T('version before: gone from the history',p.hist()==[] and p.ids()['open']==[i],p.ids())
  for how in('undo','continue','restart','offline','open overnight'):
    p=fresh(b,new);i=p.js(DO);T(how+': finished',has(p.opened(i) if p.hist() else ''))
    if how=='undo':p.p.evaluate("()=>__d.A.undo?__d.A.undo():0") if False else p.js("A.reopen({v:a})",i)
    else:p.js("A.reopen({v:a})",i)
    x=p.ids();T(how+': open again, once',x['act']==i and once(p,i)==1,x);T(how+': visible as Unfinished meanwhile','Unfinished' in ' '.join(p.hist()))
    if how=='restart':p.reload();T('restart the same day: still open',p.ids()['act']==i)
    if how=='offline':p.ph['down']=True
    T(how+': synced first',how=='offline' or p.synced());p.day(1)
    if how=='open overnight':p.js("A.tab({v:'today'})")
    else:p.reload()
    x=p.ids();T(how+': next day back in the history by itself',x['ses']==[i] and not x['open'] and not x['act'],x);h=p.hist();T(how+': shown once, not as Unfinished',len(h)==1 and 'Unfinished' not in h[0],h);T(how+': exercises and weights',has(p.opened(i)),p.opened(i))
    T(how+': date kept',p.js("return S.sessions[0].date<d.today()"));T(how+': no leftovers in the record',p.js("return !('fin' in S.sessions[0])&&!('orig' in S.sessions[0])&&!('t0' in S.sessions[0])"));T(how+': Upper A gets the weights',p.js(NEXT)==['60','70','80'])
    if how=='offline':p.ph['down']=False
    T(how+': reaches the server',p.synced() and [z['id'] for z in ROWS[UA_]['data']['sessions']]==[i]);p.reload();T(how+': stays after another start',p.ids()['ses']==[i]);T(how+': no errors',not p.errs,p.errs)
  # ---- midnight: still open at 03:59 when started in the evening, back after 4
  p=fresh(b,new);p.day(0,[23,0]);i=p.js(DO);p.js("A.reopen({v:a})",i);p.day(1,[3,30]);p.js("A.tab({v:'today'})");T('03:30: not taken away',p.ids()['act']==i,p.ids());p.day(0,[4,5]);p.js("A.tab({v:'today'})");T('04:05: back in the history',p.ids()['ses']==[i])
  # ---- changed after reopening
  p=fresh(b,new);i=p.js(DO);p.js("A.reopen({v:a});S.active.ex[0].sets[0].w='65';S.active.ex.push({name:'Dips',unit:'kg',target:'',sets:[{w:'10',r:'9',done:true}]});S.active.notes='ok';d.save()",i);p.day(1);p.reload();p.hist();T('changes made after reopening are kept',has(p.opened(i),['65×8 · 60×8 · 60×8','Dips 10×9','ok']),p.opened(i))
  p=fresh(b,new);i=p.js(DO);p.js("A.reopen({v:a});S.active.ex.splice(1,1);S.active.ex[0].sets.pop();d.save()",i);p.day(1);p.reload();p.hist();x=p.opened(i);T('what the person removed stays removed',has(x,['Bench press 60×8 · 60×8 ','Lat pulldown 80×8']) and 'Barbell row' not in x,x)
  # "I did every set", then Undo: the open copy has unticked sets, the finished one has all
  p=fresh(b,new);i=p.js("A.start({v:S.templates[0].id});S.active.ex[0].sets[0].w='60';S.active.ex[0].sets[0].r='8';S.active.ex[0].sets[0].done=true;S.active.ex.forEach((e,i)=>e.sets.forEach(x=>{if(!x.w)x.w=String(60+i*10)}));const id=S.active.id;A.dayfinall();return id");f=p.js("return JSON.stringify(S.sessions[0].ex)");p.js("A.reopen({v:a})",i);T('"every set" undone: sets open again',p.js("return S.active.ex[1].sets.every(x=>!x.done)"));p.js("S.active.notes='n';S.active.ex[0].sets[1].w='61';d.save()");p.day(1);p.reload();p.hist();x=p.opened(i);T('"every set" undone: finished sets are not lost',p.js("return JSON.stringify(S.sessions[0].ex.map(e=>e.sets.map(x=>[x.w,x.r])))")==json.dumps([[[z['w'],z['r']] for z in e['sets']] for e in json.loads(f)],separators=(',',':')),(x,f))
  SETS="return S.sessions[0].ex.map(e=>e.name+' '+e.sets.map(x=>x.w+'x'+x.r).join(' '))";CLN="return !/\"(fk|fin|dw|dr)\"/.test(JSON.stringify(S.sessions))"
  p=fresh(b,new);i=p.js(DO.replace("x.done=true}))","x.done=true}));S.active.ex[0].sets[2].r='7'"));p.js("A.reopen({v:a});const x=S.active.ex[0].sets[2];x.dw=x.w;x.dr=x.r;x.r='';x.done=false;d.save()",i);p.synced();p.day(1);p.reload();T('Back in the guide without Done: the set keeps its finished numbers',p.js(SETS)[0]=='Bench press 60x8 60x8 60x7' and p.js(CLN),p.js(SETS))
  EVERY="A.start({v:S.templates[0].id});S.active.ex.forEach((e,i)=>e.sets.forEach(x=>{x.w=String(60+i*10);if(i===1){x.r='8';x.done=true}}));const id=S.active.id;A.fmexit();A.dayfinall();return id"
  for what,js,L0 in(('a set added',"S.active.ex[0].sets.push({w:'60',r:'',done:false})",3),('a draft typed',"S.active.ex[0].sets[1].dw='62.5'",3),('a set removed',"S.active.ex[0].sets.splice(1,1)",2)):
    p=fresh(b,new);i=p.js(EVERY);p.js("A.reopen({v:a});"+js+";d.save()",i);p.day(1);p.reload();x=p.js("return S.sessions[0].ex.map(e=>e.sets.length)");T('"every set", Undo, '+what,x==[L0,3,3] and p.js(CLN),p.js(SETS))
  p=fresh(b,new);i=p.js("S.templates[0].ex=[{name:'Bench press',sets:3,reps:'8-10'},{name:'Barbell row',sets:3,reps:'8-10'},{name:'Bench press',sets:3,reps:'8-10'}];A.start({v:S.templates[0].id});S.active.ex.forEach((e,i)=>e.sets.forEach(x=>{x.w=String(50+i);if(i){x.r='8';x.done=true}}));const id=S.active.id;A.fmexit();A.finish();return id");p.js("A.reopen({v:a});S.active.ex[1].sets[0].r='9';d.save()",i);p.day(1);p.reload();T('the same exercise twice: not doubled',p.js(SETS)==['Barbell row 51x9 51x8 51x8','Bench press 52x8 52x8 52x8'],p.js(SETS))
  p=fresh(b,new);p.js("A.start({v:S.templates[0].id});S.active.ex[0].sets[0].w='60';S.active.ex[0].sets[0].r='8';S.active.ex[0].sets[0].done=true;A.fmexit();d.save()");i=p.ids()['act'];p.day(1);p.reload();p.js("A.dayfin({v:a})",i);p.p.wait_for_timeout(300);p.js("A.dayfinall();A.reopen({v:a});A.tab({v:'today'});A.tab({v:'train'})",i);x=p.ids();T("yesterday's, every set, Undo: stays open today",not x['ses'] and once(p,i)==1 and 'Unfinished' in ' '.join(p.hist()),x);p.day(1);p.reload();T('… and the day after it is in the history',p.ids()['ses']==[i],p.ids())
  p=fresh(b,new);i=p.js(DO);p.js("A.reopen({v:a});S.active.ex[1].ss=true;S.active.ex[1].sets[1].r='';S.active.ex[1].sets[1].done=false;d.save()",i);p.synced();p.day(1);p.reload();T('superset made after reopening: all sets there',[len(z.split())for z in p.js(SETS)]==[5,5,5] and p.js("return S.sessions[0].ex[1].ss===true"),p.js(SETS))
  # next week starts with the exercises added last week, with their weights; the workout day itself is not changed
  NM="return S.active.ex.map(e=>e.name+' '+e.sets.length+'x'+e.sets.map(x=>x.w).join('/')+(e.ss?' ss':''))"
  for how in('id','name','parked'):
    p=fresh(b,new);tp=p.js("return JSON.stringify(S.templates)");base=p.js("A.start({v:S.templates[0].id});const n=S.active.ex.map(e=>e.name);A.fmexit();return n")
    i=p.js("const e=[['Cable fly',3,'15'],['Dips',2,'20']].map(([n,c,w])=>({name:n,unit:'kg',target:'',sets:Array.from({length:c},()=>({w,r:'10',done:true}))}));e[1].sets.push({w:'',r:'',done:false});S.active.ex.forEach(x=>x.sets.forEach(y=>{y.w='60';y.r='8';y.done=true}));S.active.ex.splice(1,0,e[0]);S.active.ex.push(e[1],{name:'Never done',unit:'kg',target:'',sets:[{w:'',r:'',done:false}]});d.save();const id=S.active.id;if(a!=='parked')A.dayfinsome();return id",how)
    if how=='name':p.js("S.templates[0].id='new-id';d.save()");tp=p.js("return JSON.stringify(S.templates)")
    p.day(7);p.reload();p.js("A.start({v:S.templates[0].id})");x=p.js(NM);nm=[y.split(' ')[0] for y in x]
    T('next week: last week\'s exercises are there ('+how+')',x[1]=='Cable fly 3x15/15/15' and x[-1]=='Dips 2x20/20' and len(x)==len(base)+2,x);T('… the workout day is not changed ('+how+')',p.js("return JSON.stringify(S.templates)")==tp)
    p.js("A.fmexit();S.active.ex.forEach(x=>x.sets.forEach(y=>{y.w=y.w||'60';y.r='8';y.done=true}));S.active.ex.splice(1,1);d.save();A.finish()");p.day(14);p.reload();p.js("A.start({v:S.templates[0].id})");x=p.js(NM);T('… removed during a workout = not back the week after ('+how+')',not any('Cable fly' in y for y in x) and any('Dips' in y for y in x),x)
  # an empty workout day: everything comes from last week, also into a workout that is already open and empty
  p=fresh(b,new);p.js(DO);k=p.js("return S.sessions[0].ex.map(e=>e.name)");p.js("S.templates[0].ex=[];d.save()");p.day(7);p.reload();p.js("A.start({v:S.templates[0].id})");T('empty day: started with last week\'s exercises',p.js("return S.active.ex.map(e=>e.name)")==k,p.js(NM))
  p=fresh(b,new);p.js(DO);p.js("S.templates[0].ex=[];d.save()");p.day(7);p.reload();p.js("A.start({v:S.templates[0].id});A.fmexit();S.active.ex=[];delete S.active.lx;d.save()");i=p.js("return S.active.id");p.reload();x=p.js("return S.active&&[S.active.id,S.active.ex.map(e=>e.name)]");T('already open and empty: filled after the update',x==[i,k],x)
  p.js("S.active.ex=[];d.save()");p.reload();T('… only once',p.js("return S.active.ex.length")==0)
  # another program with a day of the same name: nothing from the old one
  p=fresh(b,new);p.js(DO);p.js("S.templates=[{id:'zz',name:S.templates[0].name,rot:1,ex:[{name:'Leg press',sets:3,reps:'10'},{name:'Leg curl',sets:3,reps:'10'}]}];d.save()");p.day(7);p.reload();p.js("A.start({v:'zz'})");x=p.js(NM);T('another program: old exercises stay away',len(x)==2 and x[0].startswith('Leg press'),x)
  # taken out on purpose = stays out (review of v101): the editor, a swap in the plan, a new beginner plan because of pain; workouts with b and older ones without it
  for ob in(False,True):
    nb="S.sessions.forEach(s=>delete s.b);" if ob else ''
    p=fresh(b,new);p.js(DO);k=p.js("return S.templates[0].ex.map(e=>e.name)");p.js(nb+"d.save();");p.js("d.edOpen(S.templates[0].id);A.eddel({j:'0'});d.edClose()");p.day(7);p.reload();p.js("A.start({v:S.templates[0].id})");x=p.js("return S.active.ex.map(e=>e.name)");T('deleted from the day: does not come back'+(' (old record)' if ob else ''),x==k[1:],x)
    p=fresh(b,new);p.js(DO);p.js(nb+"S.program='beginner';S.templates[0].ex[0].name='Glute bridge';d.save()");p.day(7);p.reload();p.js("A.start({v:S.templates[0].id})");x=p.js("return S.active.ex.map(e=>e.name)");T('beginner plan changed: the old exercise stays away'+(' (old record)' if ob else ''),x==['Glute bridge']+k[1:],x)
  p=fresh(b,new);p.js("A.start({v:S.templates[0].id});const E=(n,ss)=>({name:n,unit:'kg',target:'',ss,sets:[{w:'20',r:'10',done:true}]});S.active.ex.forEach(x=>x.sets.forEach(y=>{y.w='60';y.r='8';y.done=true}));S.active.ex.push(E('Cable fly'),E('Dips',true),E('Cable fly'));A.fmexit();A.finish()");p.day(7);p.reload();p.js("A.start({v:S.templates[0].id})");x=p.js(NM)[-3:];T('added pair stays a pair, the same exercise twice stays twice',x==['Cable fly 1x20','Dips 1x20 ss','Cable fly 1x20'],x)
  p=fresh(b,new);p.js("A.start({v:S.templates[0].id});S.active.ex.push({name:'Goblet squat',unit:'kg',target:'',sets:[{w:'20',r:'10',done:true}]});S.active.ex[0].sets.forEach(y=>{y.w='60';y.r='8';y.done=true});A.fmexit();A.dayfinsome()");p.day(7);p.reload();p.js("d.hSet({pain:['k']});A.start({v:S.templates[0].id})");x=p.js("return S.active.ex.map(e=>e.name)");T('an added exercise that loads a painful place stays away','Goblet squat' not in x,x)
  T('… no errors',not p.errs if hasattr(p,'errs') else True)
  # what the person wrote stays letter for letter in every language: notes, the backup shown in a field, the exercise choice
  for l in('ar','fa','lt'):
    p=fresh(b,new);p.js(DO);p.p.evaluate("l=>new Promise(r=>__d.setLang(l,r))",l);x=p.js('''A.start({v:S.templates[0].id});const o=[];for(const w of ['8-10 reps','Deadlift']){S.active.notes=w;d.save();d.go('train','workout');d.render();d.render();const T=[...document.querySelectorAll('textarea')].filter(e=>e.dataset.c==='snotes'||/8-10|Deadlift|\u2066/.test(e.value));o.push(T.length,T.every(e=>e.value===w))}
      const j=JSON.stringify({d:'2026-12-23',r:'8-10'}),e=document.createElement('div');e.innerHTML='<textarea></textarea>';e.firstChild.textContent=j;document.querySelector('#app').appendChild(e);return new Promise(r=>setTimeout(()=>r([o,e.firstChild.value===j]),80))''')
    T('own words are not translated or marked: '+l,x[0][0]>0 and x[0][1] and x[0][2]>0 and x[0][3] and x[1],x)
    x=p.js("d.go('train','progress');const s=document.querySelector('[data-c=progex]');return s?[...s.options].map(o=>o.value):null");T('exercise choice keeps its name: '+l,x is not None and all(ord(c)<0x250 for v in x for c in v) and 'Mirties trauka' not in x,x)
  p=fresh(b,new);i=p.js("A.start({v:S.templates[0].id});const e=S.active.ex[0];e.sets.forEach(x=>{x.w='60';x.off=true});e.sets.push({w:'60',r:'',done:false},{w:'60',r:'',done:false});S.active.ex[1].sets[0].r='8';S.active.ex[1].sets[0].done=true;const id=S.active.id;A.fmexit();A.dayfinall();return id");n0=p.js("return S.sessions[0].ex[0].sets.length");p.js("A.reopen({v:a});S.active.notes='x';S.active.ex[1].sets[0].r='9';d.save()",i);p.day(1);p.reload();T('an exercise stopped for pain, sets added: finished ones stay',p.js("return S.sessions[0].ex[0].name==='Bench press'&&S.sessions[0].ex[0].sets.length")==n0,(n0,p.js(SETS)))
  p=fresh(b,new);i=p.js("A.start({v:S.templates[0].id});const e=S.active.ex[0];[['60','8',false],['62','8',true],['64','6',true]].forEach(([w,r,q],j)=>Object.assign(e.sets[j],{w,r,done:q}));S.active.ex[1].sets.forEach(x=>{x.w='70';x.r='8';x.done=true});d.save();const id=S.active.id;A.fmexit();A.dayfinsome();return id");p.js("A.reopen({v:a});const x=S.active.ex[0].sets[1];x.dw=x.w;x.dr=x.r;x.r='';x.done=false;d.save()",i);p.day(1);p.reload();x=p.js(SETS)[0];T('only ticked ones saved, Undo, Back: every set keeps its own numbers','62x8' in x and x.count('64x6')==1,x)
  p=fresh(b,new);i=p.js("A.start({v:S.templates[0].id});const e=S.active.ex[0];[['60','8',false],['65','8',false],['62','8',true],['64','6',true]].forEach(([w,r,q],j)=>{e.sets[j]=Object.assign(e.sets[j]||{},{w,r,done:q});if(w==='65')e.sets[j].ty='60'});S.active.ex[1].sets.forEach(x=>{x.w='70';x.r='8';x.done=true});d.save();const id=S.active.id;A.fmexit();A.dayfinsome();return id");p.js("A.reopen({v:a});const x=S.active.ex[0].sets.find(y=>y.w==='62');x.dw=x.w;x.dr=x.r;x.r='';x.done=false;d.save()",i);p.day(1);p.reload();x=p.js(SETS)[0];T('ticked ones and a typed weight, Undo, Back: every set keeps its own numbers','62x8' in x and x.count('64x6')==1,x)
  p=fresh(b,new);i=p.js(DO);p.js("S.sessions[0].fin='junk';d.save();A.reopen({v:a})",i);T('leftover from an old phone does not pile up',p.js("return !JSON.parse(S.active.fin).s.fin"))
  # another workout started the same day; discard
  p=fresh(b,new);p.js("A.start({v:S.templates[1].id});S.active.ex[0].sets[0].r='5';S.active.ex[0].sets[0].done=true;d.save()");o=p.ids()['act'];p.day(1);p.reload();i=p.js(DO);p.js("A.reopen({v:a})",i);p.js("A.dayresume({v:a})",o);x=p.ids();T('an older one continued: the reopened one is in the history',x['ses']==[i] and x['act']==o,x);p.js("d.S.active=null;A.reopen({v:a})",i);T('… and can be continued again',p.js("return S.active.id===a&&S.active.ex.length===3",i))
  p=fresh(b,new);i=p.js(DO);p.js("A.reopen({v:a});A.discard({},null)",i);x=p.ids();T('discard after reopening: goes back as it was',x['ses']==[i] and not x['act'],x)
  p=fresh(b,new);i=p.js(DO);p.js("A.reopen({v:a});A.finish();A.reopen({v:a});A.finish()",i);T('finished again twice: one record',p.ids()['ses']==[i] and not p.ids()['open'])
  p=fresh(b,new);p.js("A.start({v:S.templates[0].id});S.active.ex[0].sets[0].r='8';S.active.ex[0].sets[0].done=true;d.save()");x=p.ids()['act'];p.day(1);p.reload();y=p.ids();T('never finished: stays unfinished on its own day (v73 rule)',y['open']==[x] and not y['ses'],y)
  # ---- already hidden workouts from the version before: real upgrade of the same data
  srv2=serve(copyapp(old,'up'),True);port=srv2.server_port;U_=f'https://localhost:{port}/index.html';alone();row(UA_);p=Phone(b,U_,UA_,data(UA_),sw=True);p.p.evaluate("()=>navigator.serviceWorker.ready");p.p.wait_for_timeout(1500)
  a1=p.js(DO);p.js("S.sessions[0].date='2026-12-10';d.save()");i=p.js(DO);p.js("A.reopen({v:a});const k=S.active.ex[2];k.sets.forEach(x=>{x.r='';x.done=false});d.save()",i);p.day(1);p.reload();T('upgrade: hidden before',p.ids()['open']==[i] and len(p.hist())==1);p.synced();was=p.js("return JSON.stringify([S.sessions,S.open,S.templates,S.weights,S.log,S.plans,S.profile,S.targets])")
  srv2.shutdown();srv2.server_close();srv2=serve(copyapp(root,'up2',87),True,port);p.p.goto(U_)
  for _ in range(40):
    p.p.wait_for_timeout(500)
    try:
      if 'Ironbook v87' in p.p.evaluate("()=>document.documentElement.innerHTML"):break
    except Exception:pass
  p.ready();T('upgrade: the new version took over',p.p.evaluate("()=>/lang\\/master.js\\?v=87/.test(document.documentElement.innerHTML)"));T('upgrade: records exactly the same',p.js("return JSON.stringify([S.sessions,S.open,S.templates,S.weights,S.log,S.plans,S.profile,S.targets])")==was)
  h=p.hist();T('upgrade: the hidden one is in the history, marked',len(h)==2 and 'Unfinished' in h[0] and 'Unfinished' not in h[1],h);x=p.opened(i);T('upgrade: its exercises and weights',has(x,['Bench press 60×8','Barbell row 70×8','Lat pulldown 80 kg']),x);T('upgrade: looking changes nothing',p.js("return JSON.stringify([S.sessions,S.open,S.templates,S.weights,S.log,S.plans,S.profile,S.targets])")==was)
  srv2.shutdown();srv2.server_close();p.ph['down']=True;p.c.set_offline(True);p.reload();T('upgrade: opens without internet, all there',len(p.hist())==2);p.js("A.hist({v:a})",i)
  p.p.wait_for_timeout(100);p.js("A.dayfin({v:a})",i);p.p.wait_for_timeout(300);p.p.click('#modal [data-a=dayfinsome]');p.p.wait_for_timeout(300);x=p.ids();T('hidden one finished from the history offline: own date, once',sorted(x['ses'])==sorted([a1,i]) and not x['open'] and p.js("return S.sessions.find(s=>s.id===a).date<d.today()",i),x);T('upgrade: no errors',not p.errs,p.errs)
  # ---- weights for Upper A
  p=fresh(b,new);i=p.js("A.start({v:S.templates[0].id});S.active.ex.forEach((e,i)=>e.sets.forEach((x,j)=>{x.w=String(60+i*10);if(i<2&&j<2){x.r='8';x.done=true}}));d.save();return S.active.id");p.day(3);p.reload();T('unfinished: ticked sets give the weights, others do not',p.js(NEXT)==['60','70',''],p.js(NEXT));T('… last time with its date',p.js("return d.lastInfo('Bench press').e.sets.length")==2)
  p.js("A.mclose();A.start({v:S.templates[0].id})");p.p.wait_for_timeout(300);p.js("A.fmexit()");p.p.wait_for_timeout(200);T('Upper A shows last time','60×8 · 60×8' in p.p.inner_text('#app'))
  p=fresh(b,new);i=p.js("A.start({v:S.templates[0].id});S.active.ex.forEach((e,i)=>e.sets.forEach(x=>{x.w=String(60+i*10);x.r='';x.done=true}));const id=S.active.id;A.finish();return id");p.hist();x=p.opened(i);T('no reps: the weight is shown',has(x,['Bench press 60 kg · 60 kg · 60 kg']),x);T('no reps: next time the weight is there',p.js(NEXT)==['60','70','80']);p.js("A.start({v:S.templates[0].id})");p.p.wait_for_timeout(200);T('no reps: the guide works',p.p.input_value('#fmw0')=='60' and p.p.input_value('#fmr0')=='10',p.p.input_value('#fmr0'));p.js("A.fmexit()");p.p.wait_for_timeout(100);T('no reps: no errors',not p.errs,p.errs)
  p=fresh(b,new);x=p.js("A.cdsave;S.sessions.push({id:'c1',date:d.today(),name:'Running',cardio:true,ex:[{name:'Running',unit:'min',sets:[{w:'',r:'30',done:true}]}]});d.save();d.go('today');return document.querySelector('#app').innerText");T('cardio as before','30' in x and '30 kg' not in x)
  # ---- old and new give the same for ordinary records (signs that were letters before v102 are drawn now)
  sg=lambda x:[q.strip() for q in re.sub(r'Gym mode\n+The screen [^\n]*(\n|$)','',x)# the button of v111
    .replace(' ›','').split('\n') if q.strip() not in('×','✓','−','') and not re.match(r'(Warm-up|Each side|Empty bar|Bar and plates|Closest|Equipment busy|Personal record)',q.strip())] if isinstance(x,str) else x# also without the lines of v113, v117 and v118
  # v118: somebody new sees the heaviest set in Progress, not a 1RM: only the exercises are compared
  sg0=sg;sg=lambda x:sg0(x.split(' kg\nbest est.')[0].split(' kg\nheaviest set')[0].rsplit('\n',1)[0] if isinstance(x,str) and 'heaviest set' in x else x)
  R=[]
  for u in(oldu,new):
    p=fresh(b,u);p.js("let n=0;const D=k=>{const x=new Date();x.setDate(x.getDate()-k);return x.toISOString().slice(0,10)};S.sessions=[14,10,7,3].map((k,q)=>({id:'s'+k,date:D(k),name:'Upper A',tpl:'taa',rest:120,notes:q?'':'note',ex:S.templates[0].ex.map((e,i)=>({name:e.name,unit:'kg',target:'3 × 8-10',sets:[1,2,3].map(j=>({w:String(50+q*5+i),r:String(8+(q+j)%3),done:true}))}))}));d.save()")
    o=[p.hist(),p.opened('s3'),p.js(NEXT)];p.js("A.start({v:S.templates[0].id});A.fmexit()");p.p.wait_for_timeout(200);o+=[p.p.inner_text('#app'),p.js("S.active=null;d.go('train','progress');return document.querySelector('#app').innerText")];R.append(o)
  for n,(x,y) in enumerate(zip(*R)):T(f'ordinary workouts look as before #{n}',sg(x)==sg(y),(x,y))
  # ---- two phones
  def two(ua=new,ub=new):
    alone();row(UA_);A=Phone(b,ua,UA_,data(UA_));A.synced();B=Phone(b,ub,UA_);B.synced();return A,B
  A,B=two();i=A.js(DO);A.synced();B.synced();T('two phones: finished on A, in B once',B.ids()['ses']==[i] and once(B,i)==1);A.js("A.reopen({v:a})",i);A.synced();B.synced();T('reopened on A: B has it open, once',once(B,i)==1 and B.ids()['conf']==0,B.ids())
  A.day(1);B.day(1);A.reload();B.ph['down']=True;B.reload();T('next day both put it back on their own',A.ids()['ses']==[i] and B.ids()['ses']==[i],(A.ids(),B.ids()));B.ph['down']=False;A.synced();B.synced();A.synced();x,y=A.ids(),B.ids();T('joined: one record, no question',x==y and x['ses']==[i] and not x['open'] and not x['conf'],(x,y));T('joined: weights there',has((B.hist(),B.opened(i))[1]))
  A,B=two();i=A.js(DO);A.synced();B.synced();B.ph['down']=True;B.js("A.reopen({v:a});S.active.ex[0].sets[0].w='66';d.save()",i);A.js("S.sessions[0].notes='from A';d.save()");A.synced();B.day(1);A.day(1);B.reload();B.ph['down']=False;B.synced();A.synced();B.synced();x,y=A.ids(),B.ids();T('changed on both: one record on both, the other version kept to choose',x['ses']==[i]==y['ses'] and once(A,i)==1 and y['conf']==1,(x,y))
  A,B=two();i=A.js(DO);A.synced();B.synced();A.js("A.reopen({v:a})",i);LOSE[0]=1;A.p.evaluate("()=>{document.querySelectorAll('.toast').forEach(t=>t.remove());return __d.sync()}");A.day(1);A.reload();A.synced();B.day(1);B.synced();B.js("A.tab({v:'today'})");B.synced();A.synced();T('answer lost on the way: still one record',A.ids()['ses']==[i]==B.ids()['ses'] and A.ids()['conf']==0,(A.ids(),B.ids()))
  A,B=two();i=A.js(DO);A.synced();B.synced();j=B.js(DO.replace('templates[0]','templates[1]'));A.js("A.reopen({v:a})",i);A.synced();B.synced();A.synced();T('A reopens while B finishes another: both there',once(A,i)==1 and once(A,j)==1 and once(B,i)==1,(A.ids(),B.ids()));A.day(1);B.day(1);A.reload();A.synced();B.reload();B.synced();A.synced();T('… next day both finished',sorted(A.ids()['ses'])==sorted([i,j])==sorted(B.ids()['ses']) and not A.ids()['open'],(A.ids(),B.ids()))
  # both phones have a late clock (moved back, or a third phone was ahead): each change must keep its own number, nothing is lost
  for r in range(3):
    A,B=two()
    A.js("S.profile.notes0=1;S._t=Date.now()+864e5;d.save()");A.synced();B.synced();B.synced()
    for q in(A,B):q.ph['down']=True
    A.js("S.weights.push({date:'2026-12-01',kg:71});d.save()");B.js("S.weights.push({date:'2026-12-02',kg:72});d.save()")
    for q in(A,B):q.ph['down']=False
    LOSE[0]=0;A.synced();B.synced();A.synced();B.synced();w=[q.js("return S.weights.map(x=>x.kg).filter(k=>k===71||k===72).sort()") for q in(A,B)];T('late clocks: both changes stay on both phones',w==[[71,72],[71,72]],w)
  T('two phones never take the same number',len({A.p.evaluate("()=>{__d.save();return __d.S._t}"),B.p.evaluate("()=>{__d.S._t="+str(10**13)+";__d.save();return __d.S._t}")})==2)
  # one phone still has the version before
  A,B=two(new,oldu);i=A.js(DO);A.synced();B.synced();A.js("A.reopen({v:a})",i);A.synced();B.synced();B.day(1);B.reload();B.synced();T('old phone puts it aside',B.ids()['open']==[i],B.ids());A.day(1);A.synced();A.js("A.tab({v:'today'})");A.synced();B.synced();x,y=A.ids(),B.ids();T('… the new phone brings it back, once on both',x['ses']==[i]==y['ses'] and not x['open'] and not y['open'],(x,y));T('… complete',has((B.hist(),B.opened(i))[1]))
  A,B=two(oldu,new);i=A.js(DO);A.js("A.reopen({v:a})",i);A.day(1);A.reload();A.synced();B.day(1);B.synced();h=B.hist();T('hidden by the old phone: visible on the new one',len(h)==1 and 'Unfinished' in h[0],h);T('… and unchanged',B.ids()['open']==[i] and has(B.opened(i)))
  # ---- two accounts on one phone
  alone();row(UA_);row(UB,'b');p=Phone(b,new,UA_,data(UA_));i=p.js(DO);p.js("A.reopen({v:a})",i);p.synced();SENT.clear()
  p.js("d.leaveNow('local')");p.p.wait_for_timeout(500);s=json.dumps(session(UB));p.p.evaluate("s=>{localStorage.setItem('sb-fssdhinrdbdwuhlrpnmw-auth-token',s);localStorage.setItem('ironbook.remember','1')}",s);p.day(1);p.p.reload();p.ready();p.synced();x=p.ids();T('B sees nothing of A',not x['ses'] and not x['open'] and not x['act'] and p.hist()==[],x);T('B gets no weights of A',p.js(NEXT)==['','','']);j=p.js(DO);p.js("A.reopen({v:a})",j);p.day(1);p.reload();p.synced();T('B: own workout comes back to B',p.ids()['ses']==[j]);T('nothing of A was sent to B',all(i not in json.dumps(d) for u,d in SENT if u==UB) and all(j not in json.dumps(d) for u,d in SENT if u==UA_))
  p.js("d.leaveNow('local')");p.p.wait_for_timeout(500);p.p.evaluate("s=>localStorage.setItem('sb-fssdhinrdbdwuhlrpnmw-auth-token',s)",json.dumps(session(UA_)));p.p.reload();p.ready();p.synced();x=p.ids();T('A signs in again: its workout is back in the history, once',x['ses']==[i] and not x['open'] and not x['act'],x);T('A: complete',has((p.hist(),p.opened(i))[1]));T('accounts: no errors',not p.errs,p.errs)
  # A signs out without a connection the same evening: kept hidden, comes back
  alone();row(UA_);p=Phone(b,new,UA_,data(UA_));p.synced();p.ph['down']=True;i=p.js(DO);p.js("A.reopen({v:a});d.leaveNow('local')",i);p.p.wait_for_timeout(400);p.ph['down']=False;p.p.evaluate("s=>localStorage.setItem('sb-fssdhinrdbdwuhlrpnmw-auth-token',s)",json.dumps(session(UA_)));p.day(1);p.p.reload();p.ready();p.synced();T('signed out offline with a reopened workout: nothing lost',p.ids()['ses']==[i],p.ids())
  # ---- a backup made meanwhile
  p=fresh(b,new);i=p.js(DO);p.js("A.reopen({v:a})",i);bk=p.p.evaluate("()=>JSON.stringify(__d.myAll())");p.day(1);p.reload();p.p.evaluate("t=>__d.restoreText(t)",bk);p.p.wait_for_timeout(200);p.p.click('[data-a=bkok]');p.p.wait_for_timeout(300);p.js("A.tab({v:'today'})");T('backup with a reopened workout: once in the history',p.ids()['ses']==[i] and once(p,i)==1,p.ids())
finally:pass
print(f'passed {ok}, failed {bad}');os.system('rm -rf /tmp/wktest_%d* /tmp/agetest_%d*'%(os.getpid(),os.getpid()));sys.exit(bad>0)
