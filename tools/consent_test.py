"""Consent for body and health data (p.hcon): asked once, nothing new is saved without it, withdrawing keeps or deletes, other phones follow. Also the help pages.
Usage: python3 tools/consent_test.py <folder of the version before (v101)>   (made-up server and photo store: account_test.py, workout_test.py)"""
import sys,os
HERE=os.path.dirname(os.path.abspath(__file__));APP0=os.path.dirname(HERE);OLD0=os.path.abspath(sys.argv[1]);f=os.path.join(HERE,'account_test.py');sys.argv=[f,APP0];os.environ['WORKOUT_TEST']=os.path.join(HERE,'workout_test.py')
exec(compile(open(f).read().split('with sync_playwright() as pw:\n  BR=b=')[0],f,'exec'),globals())
import html as HT
def base(u=UA_,**p):# somebody from before this version: no answer yet
  x=data(u);k=x['p']['ka'];k['profile'].pop('hcon',None);k['profile'].update({'am':2,'act':1.38,'sport':[],'bf':18},**p);k['log']={'2026-12-02':{'type':'rest','items':[{'meal':'Lunch','food':'banana','g':120}]}};return x
def put(u,x):ROWS[u]={'id':u,'name':'a','email':u[-1]+'@t.lt','role':'client','coach_id':None,'coach_code':None,'updated_at':'2026-12-01T10:00:00.000000+00:00','data':{**copy.deepcopy(x['p']['ka']),'sy':1}}
def one(url,x,F=None):p=Phone(BR,url,UA_,copy.deepcopy(x));store(p,F if F is not None else {});return p
def go(url,F=None,**p):alone();GONE.clear();CALLS.clear();STORE.clear();x=base(**p);put(UA_,x);return one(url,x,F)
sheet=lambda p,ms=5000:waitfor(p,"()=>!document.querySelector('#modal').hidden&&!document.querySelector('#modal').matches('.prep,.bye')&&document.querySelector('[data-a=hcyes]')",ms)
closed=lambda p:waitfor(p,"()=>document.querySelector('#modal').hidden",3000)
tap=lambda p,a:(p.p.wait_for_timeout(120),p.p.click(f'#modal [data-a={a}]'),p.p.wait_for_timeout(300))
def yes(p):p.p.check('#hcok');tap(p,'hcyes');closed(p)
hc=lambda p:p.js("return S.profile.hcon||null");sv=lambda:ROWS[UA_]['data']
body=lambda p:p.js("return [S.weights.map(w=>w.kg),S.profile.weight,S.profile.height,S.profile.sex,S.profile.bf,S.targets.rest.kcal]")
rest_=lambda p:json.dumps(json.loads(p.js("return JSON.stringify([S.sessions,S.templates,S.log,S.plans,S.profile.age,S.profile.goals])")),sort_keys=True)
def weigh(p,kg):p.js("A.mclose();d.go('body')");p.p.wait_for_selector('#wk');p.p.wait_for_timeout(700);p.p.fill('#wk',str(kg));p.p.click('[data-a=addw]')
def quiet(p):return p.synced()
with sync_playwright() as pw:
  BR=pw.chromium.launch(args=['--proxy-server=direct://','--host-resolver-rules=MAP *.supabase.co 127.0.0.1:9']);s1=serve(copyapp(APP0));new=f'http://127.0.0.1:{s1.server_port}/index.html';s2=serve(copyapp(OLD0));oldu=f'http://127.0.0.1:{s2.server_port}/index.html'
  # ---- asked once
  p=go(new);T('asked after opening',sheet(p));T('the box is not ticked',not p.p.is_checked('#hcok'));x=modal(p);T('says what, what for and how to withdraw',all(w in x for w in('Weight, height, sex','photos','health questions','calorie targets','change your mind')),x)
  tap(p,'hcyes');T('Allow without the tick: nothing saved, says so',hc(p) is None and p.p.is_visible('#hcoke'));b0=body(p);r0=rest_(p);yes(p);T('allowed: saved with a date',hc(p)['on'] is True and hc(p)['v']==1 and hc(p)['at'][:2]=='20',hc(p));T('… on the server',quiet(p) and sv()['profile']['hcon']['on'] is True);T('… nothing else changed',body(p)==b0 and rest_(p)==r0,(body(p),b0))
  p.reload();T('not asked again',not sheet(p,3500));weigh(p,81.5);T('with consent a weigh-in is saved at once',p.js("return S.weights.some(w=>w.kg===81.5)") and p.p.is_hidden('#modal'));T('no errors',not p.errs,p.errs)
  # ---- not now
  p=go(new);sheet(p);b0=body(p);r0=rest_(p);tap(p,'hcno');closed(p);T('Not now: saved as no',hc(p)['on'] is False and quiet(p) and sv()['profile']['hcon']['on'] is False);T('Not now: nothing deleted or hidden',body(p)==b0 and rest_(p)==r0);p.reload();T('Not now: not asked at the next start',not sheet(p,3500))
  i=p.js(DO);T('Not now: workouts work',i in p.ids()['ses']);weigh(p,82);T('Not now: a weigh-in asks again',sheet(p));tap(p,'hcno');closed(p);T('… no: not saved',body(p)[0]==b0[0],body(p));weigh(p,82);sheet(p);yes(p);T('… yes: saved, once',body(p)[0].count(82)==1 and hc(p)['on'] is True,body(p))
  # ---- closed without an answer
  p=go(new);sheet(p);p.js("A.mclose()");closed(p);T('closed: no decision',hc(p) is None);p.reload();T('closed: not asked at the next start',not sheet(p,3500));p.js("d.go('today')");p.p.wait_for_timeout(700)
  p.p.fill('#qw','79.5');p.p.click('[data-a=qw]');T('Today: weight asks',sheet(p));T('… not saved before the answer',79.5 not in body(p)[0]);yes(p);T('… saved after it',79.5 in body(p)[0])
  # ---- every other place, without consent
  p=go(new);sheet(p);tap(p,'hcno');closed(p);p.js("d.go('more')");p.p.wait_for_timeout(1200);p.p.evaluate("()=>meFill(1)") if False else None
  for k,v in(('height','191'),('weight','90.5'),('bf','22')):
    q=f'#app input[data-k={k}]';p.p.wait_for_selector(q);p.p.click(q);p.p.wait_for_timeout(100);p.p.fill(q,v);T(f'Me, {k}: not saved while typing',str(p.js("return S.profile[a]",k))!=v);p.p.evaluate("()=>document.activeElement.blur()");T(f'Me, {k}: asks',sheet(p));tap(p,'hcno');closed(p);T(f'Me, {k}: no = the earlier value',p.p.input_value(q)==str(p.js("return S.profile[a]",k)) and p.p.input_value(q)!=v)
  p.p.select_option('#app select[data-k=sex]','f');T('Me, sex: asks',sheet(p));tap(p,'hcno');closed(p);T('Me, sex: no = as it was',p.js("return S.profile.sex")=='m')
  k0=p.js("return S.targets.rest.kcal");p.js("A.calc()");T('recalculating asks',sheet(p));tap(p,'hcno');closed(p);T('… no: the saved target stays',p.js("return S.targets.rest.kcal")==k0);p.js("A.phconsent()");T('turning photos on asks',sheet(p));tap(p,'hcno');closed(p);T('… no: photos stay off',not p.js("return S.photoConsent"))
  p.js("S.photoConsent='2026-12-01';d.save();d.go('body')");p.p.wait_for_selector('#phf',state='attached');p.p.set_input_files('#phf',{'name':'a.jpg','mimeType':'image/jpeg','buffer':b'x'});T('a new photo asks',sheet(p));tap(p,'hcno');closed(p);T('… no: nothing sent',not any(c.startswith('POST object/progress') for c in CALLS),CALLS[-3:]);T('places: no errors',not p.errs,p.errs)
  p=go(new,age=17,u18=1);T('17 years: asked too',sheet(p));yes(p);weigh(p,70);T('17 years: weigh-in saved, no target',70 in body(p)[0] and p.js("return d.dayTarget(d.today()).kcal")==0)
  # ---- two phones
  p=go(new);q=one(new,base());sheet(p);yes(p);quiet(p);q.js("A.mclose()");closed(q);quiet(q);T('allowed on A: B knows, and does not ask',hc(q) and hc(q)['on'] is True);q.reload();T('… nor at the next start',not sheet(q,3500))
  q.ph['down']=True;q.js("A.hcstop()");q.p.wait_for_timeout(1100);p.js("A.hcstop()");p.p.wait_for_timeout(50);p.js("A.hcin()");sheet(p);yes(p);quiet(p);q.ph['down']=False;quiet(q);quiet(p);T('different answers on two phones: the newest counts on both, no question',hc(p)['on'] is True and hc(q)==hc(p) and q.ids()['conf']==0,(hc(p),hc(q),q.ids()))
  # ---- withdraw and keep
  b0=body(p);r0=rest_(p);p.js("d.go('more')");p.p.wait_for_timeout(1500);p.p.click('#app [data-a=hcout]');p.p.wait_for_timeout(500);x=modal(p);T('withdraw: says what stops and gives two ways','Only stop adding' in x and 'Stop and delete' in x and 'Workouts and food still work' in x,x);tap(p,'hcstop');closed(p);quiet(p);quiet(q);T('stop adding: nothing deleted, on both',body(p)==b0==body(q) and rest_(p)==r0 and hc(q)['on'] is False,(body(p),body(q),b0));p.js("d.go('today')");weigh(q,99);T('… B asks before a weigh-in now',sheet(q));tap(q,'hcno')
  # ---- withdraw and delete, B offline with a new weigh-in
  p=go(new);STORE[UA_]=photos(3);STORE[UB]=photos(1);q=one(new,base())
  for z in(p,q):sheet(z)
  yes(p);quiet(p);q.js("A.mclose()");quiet(q);i=p.js(DO);quiet(p);quiet(q);p.js("d.hSet({hc:{v:1,yes:false},pain:['k']});S.photoConsent='2026-12-01';d.save()");q.js("d.hSet({hc:{v:1,yes:false},pain:['b']})");quiet(p);quiet(q);q.ph['down']=True;weigh(q,77.7);T('B offline has a new weigh-in',77.7 in body(q)[0]);r0=rest_(p)
  p.js("A.hcout()");p.p.wait_for_timeout(500);tap(p,'hcask');p.p.wait_for_timeout(300);x=modal(p);T('delete: the exact list first, nothing deleted yet',all(w in x for w in('All weigh-ins','Weight, height, sex and body fat','targets calculated','All progress photos','health questions','other phones',"can't be undone")) and body(p)[0]==[80] and len(STORE[UA_])==6,x);p.p.click('[data-a=hcdel]');closed(p);p.p.wait_for_timeout(300)
  gone=[[],None,None,None,None,0];T('deleted on A',body(p)==gone and hc(p)['on'] is False and not p.js("return S.photoConsent") and not p.js("const h=d.hGet();return h.hc||h.pain"),(body(p),p.js("return d.hGet()")));T('photos deleted, another account untouched',STORE[UA_]==[] and STORE[UB]==photos(1));T('workouts, food, days and plans untouched',rest_(p)==r0);quiet(p);T('deleted on the server',not sv()['weights'] and all(sv()['profile'].get(k) is None for k in('weight','height','sex','bf')) and sv()['targets']['rest']['kcal']==0 and [z['id'] for z in sv()['sessions']]==[i],sv()['profile'])
  q.ph['down']=False;quiet(q);quiet(p);T('B follows, with its own weigh-in and health answers',body(q)==gone==body(p) and not q.js("const h=d.hGet();return h.hc||h.pain") and q.ids()['conf']==0,(body(q),q.ids()));T('… workouts and food stay on B',rest_(q)==r0);T('… and the server',not sv()['weights'])
  p.js("d.go('more')");p.p.wait_for_timeout(1300);T('afterwards Me opens',p.p.is_visible('#app [data-a=hcin]'))
  for t in('today','diet','body','train'):p.js("d.go(a)",t);p.p.wait_for_timeout(300)
  weigh(p,83);sheet(p);yes(p);quiet(p);quiet(q);quiet(p);T('allowed again: new weigh-ins stay on both',body(p)[0]==[83]==body(q)[0],(body(p),body(q)));T('withdraw: no errors',not p.errs+q.errs,p.errs+q.errs)
  p=go(new);sheet(p);yes(p);p.js("S.profile.tgh=1;d.save();d.go('today');A.hcask()");p.p.wait_for_timeout(500);p.p.click('[data-a=hcdel]');closed(p);T('targets typed by hand stay',body(p)[5]==2400 and body(p)[0]==[],body(p))
  for F,n,w in(({'refuse':photos(1)},'refused photo','did not delete all photos'),({'cut':'remove'},'connection lost','Check your connection')):
    p=go(new,F);STORE[UA_]=photos(3 if n[0]=='r' else 150);sheet(p);yes(p);quiet(p);b0=body(p);CALLS.clear();p.js("A.hcask()");p.p.wait_for_timeout(500);p.p.click('[data-a=hcdel]');waitfor(p,"()=>document.querySelector('#hcer')");e=p.p.inner_text('#hcer');T(n+': nothing else changed, says so',body(p)==b0 and hc(p)['on'] is True and w in e,(body(p),e));F.clear();p.ph['down']=False;p.p.wait_for_timeout(300);p.p.click('[data-a=hcdel]');closed(p);p.p.wait_for_timeout(300);T(n+': second try',body(p)[0]==[] and STORE[UA_]==[],(body(p),STORE[UA_]))
  # ---- the other phone has the version before
  p=go(new);q=one(oldu,base());sheet(p);yes(p);quiet(p);quiet(q);q.js("S.weights.push({date:'2026-12-05',kg:79});d.save()");quiet(q);T('version before keeps the decision',sv()['profile'].get('hcon',{}).get('on') is True and hc(q)['on'] is True,sv()['profile'].get('hcon'));quiet(p);T('… its weigh-in arrives',79 in body(p)[0]);p.js("A.hcask()");p.p.wait_for_timeout(500);p.p.click('[data-a=hcdel]');closed(p);quiet(p);quiet(q);T('… the deletion reaches it',body(q)[0]==[] and body(q)[1] is None,body(q));q.js("S.weights.push({date:'2026-12-06',kg:78});d.save()");quiet(q);quiet(p);quiet(p);T('… what is entered there later is not deleted again',body(p)[0]==[78]==body(q)[0],(body(p),body(q)))
  s2.app0=s2.app;p=go(oldu);quiet(p);b0=body(p);r0=rest_(p);s2.app=s1.app;p.reload();T('update from the version before: asked, data the same',sheet(p) and body(p)==b0 and rest_(p)==r0);s2.app=s2.app0
  # ---- reset and backup
  p=go(new);sheet(p);yes(p);bk=p.p.evaluate("()=>JSON.stringify(__d.myAll())");p.js("A.hcstop()");p.p.evaluate("t=>__d.restoreText(t)",bk);p.p.wait_for_timeout(400);p.p.click('[data-a=bkok]');T('a backup with body data after "no": asks',sheet(p));tap(p,'hcno');closed(p);T('… no: nothing restored',hc(p)['on'] is False);p.p.evaluate("t=>__d.restoreText(t)",bk);p.p.wait_for_timeout(400);p.p.click('[data-a=bkok]');sheet(p);yes(p);p.p.wait_for_timeout(300);T('… yes: restored, the answer stays the new one',body(p)[0]==[80] and hc(p)['on'] is True,(body(p),hc(p)))
  x=[k for _,d in SENT for k in keys(d) if k in('hc','pain')];T('health answers in no sent data',len(SENT)>10 and not x,(len(SENT),x))
  # ---- help: the same words in the app and in help.html, also without a connection
  t=s1.app['/help.html'].decode();src=s1.app['/index.html'].decode();a=src.index('const HELP=[');Q=re.findall(r"\['((?:[^'\\]|\\.)*)','((?:[^'\\]|\\.)*)'\]",src[a:src.index('];',a)]);H_=[(HT.unescape(x),HT.unescape(y)) for x,y in re.findall(r'<summary>(.*?)</summary><p>(.*?)</p>',t)];T('help.html has the same questions as the app',len(Q)==12 and Q==H_,(len(Q),len(H_)))
  T('help.html is kept for opening offline',"'./help.html'" in s1.app['/sw.js'].decode());L=[u for f in('help','privacy','terms') for u in re.findall(r'(?:href|src)="([^"#]+)"',s1.app[f'/{f}.html'].decode())];T('links of the public pages lead somewhere',all(u=='./' or u.startswith('mailto:') or '/'+u in s1.app for u in L),L);T('public pages contact nobody else',not any(re.search(r'https?://',s1.app[f'/{f}.html'].decode()) for f in('help','privacy','terms')))
  c=BR.new_context(viewport={'width':320,'height':568});g=c.new_page();E=[];g.on('pageerror',lambda e:E.append(str(e)));g.goto(new.replace('index.html','help.html'));g.click('summary');h=U.unquote(g.get_attribute('#m','href'));T('help.html: opens, the email has the details shown',not E and g.inner_text('#i') in h and 'Browser:' in h and h.startswith('mailto:ironbooklt@gmail.com') and g.evaluate("()=>document.documentElement.scrollWidth")<=320,(E,h));c.close()
  p=go(new);sheet(p);p.js("A.mclose()");closed(p);p.js("A.report()");p.p.wait_for_timeout(400);h=U.unquote(p.p.get_attribute('#modal a.abt','href'));x=p.p.inner_text('#modal .repi');T('report: all that is added is shown, no email or name',x in h and re.search(r'Ironbook v\d+',x) and 'Language: en' in x and 'Screen: 390×844' in x and '@t.lt' not in h and UA_ not in h,h);T('help: no errors',not p.errs,p.errs)
  alone()
print(f'passed {ok}, failed {bad}');sys.exit(bad>0)
