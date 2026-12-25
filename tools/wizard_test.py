"""The first setup and "Edit goals", one question per screen (rules: flow.js, all combinations: node tools/flow_test.js). Real page, made-up server.
Usage: python3 tools/wizard_test.py <folder of the version before (v97)> [folder for pictures]
PART=walk,count,edit,phones,layout runs only some parts."""
import sys,os,re,json
here=os.path.dirname(os.path.abspath(__file__));old=OLDV=sys.argv[1];pics=sys.argv[2] if len(sys.argv)>2 else None;PART=os.environ.get('PART','walk count edit phones layout')
src=open(here+'/age_test.py').read();sys.argv=[sys.argv[0]];exec(compile(src[:src.index('srv=[]\ntry:')],here+'/age_test.py','exec'));old=OLDV
FAKE=FAKE.replace("rpc:async()=>({data:null})","rpc:n=>{(window.__rpc=window.__rpc||[]).push(n);const r=Promise.resolve({data:null});r.setHeader=()=>r;return r},storage:{from:()=>({list:async()=>({data:[],error:null}),remove:async()=>({})})}");assert '__rpc' in FAKE
HOOK0=HOOK;HOOK=HOOK.replace('uid};','uid,laterQ,tgOn,measureTDEE,wantFood,outNow,coachDetail:c=>coachDetail(c)};')
_gate=gate
def gate(b,*a,**k):# nothing may reach the real server
  n=b.new_context
  def ctx(**q):c=n(**q);c.route('**/*.supabase.co/**',lambda r:r.fulfill(status=200,body='{}'));return c
  b.new_context=ctx
  try:return _gate(b,*a,**k)
  finally:b.new_context=n
W="()=>__d.W.step";S_="()=>JSON.parse(JSON.stringify(__d.S))";NO={'h0':'n','h1':'n','h2':'n','h3':'n'}
BASE={'con':'y','age':'30','want':'all','goal':'lose','rate':None,'train':['gym'],'cardio':['Running'],'lvl':'new','hc':NO,'days':None,'min':'30','place':'gym','focus':'str','prog':'ul','pain':[],'sex':'f','height':'165','weight':'60,5','move':'1.38','sport':'none','diet':None,'meals':'5','avoid':['fish']}
def act(g,k,v):
  """one answer; a single choice goes on by itself, everything else with the blue button"""
  if k=='con' and v=='y':g.check('#hcok')
  if v=='SKIP':g.click('[data-a=wskip]');return
  if k in('want','goal','lvl','min','place','focus','prog','sex','powder'):g.click(f'#app [data-a=wpick][data-v="{v}"]');return
  if k=='move':g.click(f'#app [data-a=aqact][data-v="{v}"]');return
  if k in('age','height','weight','name'):i={'age':'#o_age','height':'#o_h','weight':'#o_w','name':'#o_name'}[k];g.click(i);g.wait_for_timeout(110);g.fill(i,'');g.type(i,v)
  elif k in('train','cardio','pain','avoid','diet','bfast','fav','dis'):[g.click(f'#app [data-a=wtog][data-v="{x}"]') for x in v or [] if not g.query_selector(f'#app [data-a=wtog][data-v="{x}"].on')]
  elif k=='hc':[(g.click(f'#app [data-k={q}][data-v="{x}"]' if q!='hok' else '#app [data-k=hok]'),g.wait_for_timeout(30)) for q,x in v.items()]
  elif k=='meals':g.click(f'#app [data-a=wmeals][data-v="{v}"]')
  elif k=='sport' and v:
    if not g.query_selector(f'#app [data-a=aqsp][data-v="{v}"].on'):g.click(f'#app [data-a=aqsp][data-v="{v}"]')
  elif k in('rate','days') and v:[g.click(f'#app [data-a=wstep][data-v="{x}"]') for x in v]
  g.wait_for_timeout(20);g.click('#wgo')
def stepto(g,k):
  try:g.wait_for_function("k=>__d.W.step!==k",arg=k,timeout=1500)
  except Exception:return False
  g.wait_for_timeout(30);return True
def walk(g,over={},until='sum'):
  a={**BASE,**over};seen=[]
  if g.evaluate(W)=='hi':g.click('#wgo');stepto(g,'hi')
  for _ in range(30):
    k=g.evaluate(W)
    if k in(until,'low'):return seen
    seen.append(k);act(g,k,a[k])
    if not stepto(g,k):seen.append('STOP');return seen
  return seen
def other(g,mail):# the sign-in screen, then another person
  g.wait_for_selector('#app>.gate');g.wait_for_timeout(500);g.click('.gate [data-v=google]');g.wait_for_timeout(100);g.evaluate("m=>__in(m)",mail);g.wait_for_timeout(300)
def new(b,url,w=390,h=844):g=page(b,url,w,h);g.evaluate("()=>{const d=__d;d.S.onb=false;d.W.O=null;d.render()}");g.wait_for_timeout(100);return g
CON=lambda L:(lambda i:L if i is None else L[:i]+['con']+L[i:])(next((i for i,q in enumerate(L) if q in('hc','sex')),None))# the permission stands before the first question about the body or health
def fin(g):g.click('#wgo');g.wait_for_function("()=>__d.S.onb&&!__d.W.O",timeout=3000);g.wait_for_timeout(500);return g.evaluate(S_)
FOOD=['sex','height','weight','move','sport','diet','meals','avoid'];txt=lambda g:g.inner_text('#app');off=lambda s:s['targets']['rest']['kcal']==0
def person(g,**k):g.evaluate(ADULT);g.evaluate("a=>{const d=__d,S=d.S;Object.assign(S.profile,a);S.targets=d.calcTargets(S.profile);S.profile.stepGoal=8000;S.profile.hcon={v:1,at:'2026-12-01T10:00:00.000Z',on:true};d.hSet({hc:{v:1,d:'2026-12-01',yes:false,ok:false}});d.save();d.go('today')}",k);g.wait_for_timeout(60)
ALLJ="()=>JSON.stringify([__d.ALL,localStorage.getItem('ironbook.health'),localStorage.getItem('ironbook.v2')])"
srv=[]
try:
 with sync_playwright() as pw:
  b=pw.chromium.launch();s,url=serve(root,'new');srv.append(s)
  if 'walk' in PART:
    # 1. every branch to the end
    g=new(b,url);T('first screen: no number that could be wrong',not re.search(r'\d+ (short )?question',txt(g)) and 'One short question at a time' in txt(g),txt(g));p=walk(g);T('all, beginner',p==CON(['age','want','goal','rate','train','lvl','hc','days','min','place','pain']+FOOD),p)
    x=txt(g);t=g.evaluate("()=>[...document.querySelectorAll('.wzk')].map(x=>x.innerText).join()");s=fin(g);q=s['profile'];T('… the summary shows the target, rounded',f"{round(s['targets']['rest']['kcal']/50)*50:,}" in t,(t,s['targets']));T('… saved',[q[k] for k in('sex','age','height','weight','act','am','want','rate','goals','lvl','meals','avoid','sport')]==['f',30,165,60.5,1.38,2,'all',.5,['lose'],'new',5,['fish'],[]],q);T('… beginner plan',s['program']=='beginner' and len(s['templates'])==3,s['program']);T('… first weight and the dates',s['weights'][0]['kg']==60.5 and q['ageAt']==q['setAt']==s['weights'][0]['date'],q);T('… no health answers in the data',not re.search(r'"(hc|pain|h0|hok)"',json.dumps(s)) and g.evaluate("()=>__d.hGet().hc.yes")==False);T('… draft gone',g.evaluate("()=>localStorage.getItem('ironbook.setup')") is None);T('… no errors',not g.errs,g.errs)
    d=s['targets']['rest']['kcal'];tdee=g.evaluate("()=>IB_PLAN.upkeep(__d.S.profile)");T('losing at most 0.5 % a week',tdee-d<=60.5*5.5+.01,(tdee,d))
    g=new(b,url);p=walk(g,{'want':'train','train':['gym','cardio'],'days':[1],'lvl':'back'});T('only training, long break, 4 days with cardio',p==CON(['age','want','train','cardio','lvl','hc','days','min','place','focus','pain']),p);s=fin(g);T('… plan of 4 days, strength first, no target',len(s['templates'])==4 and s['profile']['goals']==['keep','strong'] and off(s) and s['profile']['back']==1 and s['profile']['lvl']=='new',(s['profile'],len(s['templates'])))
    T('… nothing is guessed',[s['profile'][k] for k in('sex','height','weight','act')]==[None]*4 and s['weights']==[],s['profile'])
    for a in(('today',),('diet','plans'),('diet','log'),('more',),('body',)):g.evaluate("a=>__d.go(a[0],a[1])",list(a));g.wait_for_timeout(1200 if a[0]=='more' else 80);T(f'… {a}: no target',not re.search(r'You can still eat|of \d+ kcal|Target \d|null|NaN|undefined',txt(g)),txt(g))
    g.evaluate("()=>__d.go('diet','plans')");T('… Diet says why','You chose to use the app without it' in txt(g),txt(g));T('… no errors',not g.errs,g.errs)
    g=new(b,url);p=walk(g,{'want':'food','goal':'build','rate':[1],'sport':'none'});T('only food',p==CON(['age','want','goal','rate']+FOOD),p);s=fin(g);T('… target, no program',not off(s) and s['program']=='none' and s['profile']['train']==['none'] and s['templates']==[] and s['profile']['rate']==.25 and s['profile']['goals']==['gain_s'],(s['program'],s['profile']))
    g=new(b,url);p=walk(g,{'want':'food','goal':'keep'});T('stay the same: no speed','rate' not in p,p)
    g=new(b,url);p=walk(g,{'want':'log'});T('only a log',p==CON(['age','want','train']),p);s=fin(g);T('… nothing is made',off(s) and s['templates']==[] and s['plans']==[] and s['program']=='custom',(s['targets'],s['program']))
    g=new(b,url);p=walk(g,{'lvl':'exp'});T('trains already',p==CON(['age','want','goal','rate','train','lvl','prog']+FOOD),p);s=fin(g);T('… the split',s['program']=='ul' and len(s['templates'])==4)
    g=new(b,url);p=walk(g,{'hc':'SKIP'});T('health check refused: no plan questions',p==CON(['age','want','goal','rate','train','lvl','hc']+FOOD),p);T('… says so','No training plan yet' in txt(g),txt(g));s=fin(g);T('… no generated plan, but a target',s['templates']==[] and s['program']=='custom' and not off(s) and not g.evaluate("()=>!!__d.hGet().hc"),(s['program'],s['targets']))
    g=new(b,url);walk(g,{'hc':{**NO,'h1':'y'}});s=fin(g);T('a yes without a doctor: no plan',s['templates']==[] and g.evaluate("()=>__d.hGet().hc.yes&&!__d.hGet().hc.ok"),s['program'])
    g=new(b,url);walk(g,{'hc':{**NO,'h1':'y','hok':'y'}});s=fin(g);T('a yes and the doctor agrees: plan',s['program']=='beginner' and len(s['templates'])==3)
    # 2. missing answers
    for k,w,name in(('sex','SKIP','Sex'),('height','SKIP','Height'),('weight','SKIP','Weight'),('move','SKIP','Daily movement')):
      g=new(b,url);p=walk(g,{'want':'food',k:w});x=txt(g);T(f'without {k}: the summary names it','No calorie target yet' in x and 'Missing: '+name in x and 'kcal\n' not in x,x);s=fin(g);T(f'without {k}: no target, only the log',off(s) and g.evaluate("()=>__d.calcTargets(__d.S.profile)") is None and g.evaluate("()=>__d.dayTarget(__d.today()).kcal")==0,s['targets'])
      g.evaluate("()=>__d.go('diet','plans')");T(f'without {k}: Diet names it','Missing: '+name in txt(g) and 'health questions' not in txt(g) and not g.query_selector('[data-a=gen]'),txt(g));g.evaluate("()=>{__d.A.gen();__d.A.calc();__d.go('more')}");g.wait_for_timeout(1200);T(f'without {k}: nothing made, no odd words',off(g.evaluate(S_)) and not re.search(r'null|NaN|undefined',txt(g)) and not g.errs,(g.errs,txt(g)[-900:]))
      if k=='weight':
        g.evaluate("()=>__d.go('today')");g.click('#qw');g.wait_for_timeout(110);g.type('#qw','62');g.click('[data-a=qw]');g.wait_for_timeout(200);T('weighed later: nothing by itself',off(g.evaluate(S_)));g.evaluate("()=>__d.go('diet','plans')");T('… an offer','We can calculate your target now' in txt(g),txt(g));g.click('#app [data-a=calc]');g.wait_for_timeout(200);T('… calculated by a tap',not off(g.evaluate(S_)));g.click('.toast [data-a=undo]');g.wait_for_timeout(200);T('… Undo',off(g.evaluate(S_)))
      if k=='sex':
        g.evaluate("()=>__d.A.editgoals()");g.wait_for_timeout(100);g.click('[data-a=wropen][data-v=sex]');stepto(g,'sum');g.wait_for_timeout(250);act(g,'sex','m');stepto(g,'sex');g.click('#wgo');g.wait_for_timeout(600);T('sex added in Edit goals: target',not off(g.evaluate(S_)) and g.evaluate("()=>__d.S.profile.sex")=='m',g.evaluate(S_)['targets'])
    # 3. age
    for v in('','0','300'):g=new(b,url);p=walk(g,{'age':v});T(f'age {v!r} stops',p==CON(['age','STOP']) and 'from 16 to 100' in g.inner_text('#werr'),p)
    g=new(b,url);k=g.evaluate("()=>JSON.stringify(__d.ALL)");p=walk(g,{'age':'15'});T('15: its own screen',g.evaluate(W)=='low' and '16 and older' in txt(g),txt(g));T('15: nothing saved',g.evaluate("()=>JSON.stringify(__d.ALL)")==k and g.evaluate("()=>localStorage.getItem('ironbook.setup')") is None);T('15: no account, nothing to delete',not g.query_selector('[data-a=delacct]'));g.click('#wgo');stepto(g,'low');T('15: age can be corrected',g.evaluate(W)=='age');act(g,'age','17');stepto(g,'age');T('… and it goes on',g.evaluate(W)=='train')
    for v in('16','17'):g=new(b,url);p=walk(g,{'age':v,'train':['gym','cardio']});T(f'{v}: only what they log',p==CON(['age','train','cardio']),p);s=fin(g);T(f'{v}: nothing generated',off(s) and s['templates']==[] and s['profile']['u18']==1 and s['profile']['sex'] is None and s['profile']['height'] is None,s['profile']);gated(g,v);T(f'{v}: no errors',not g.errs,g.errs)
    # 4. Google / Apple in sign-in mode: under 16
    g=gate(b,url,known=True);g.evaluate("()=>__in('kid@t.lt')");g.wait_for_selector('.wz:not(.sk)');walk(g,{'age':'15'});T('account under 16: blocked, two ways on',g.evaluate(W)=='low' and g.is_visible('[data-a=delacct]') and 'Correct my age' in g.inner_text('#wgo'));T('… nothing deleted by itself',not g.evaluate("()=>(window.__rpc||[]).includes('delete_my_account')"));T('… nothing kept',g.evaluate("()=>localStorage.getItem('ironbook.setup')") is None and g.evaluate("()=>__d.S.profile.age") is None)
    g.click('[data-a=delacct]');g.wait_for_timeout(500);T('… asks once',g.is_visible('#modal .kill') and not g.evaluate("()=>(window.__rpc||[]).includes('delete_my_account')"));g.click('#modal .kill');g.wait_for_timeout(700);T('… deleted by the tap, signed out',g.evaluate("()=>window.__rpc.includes('delete_my_account')") and g.query_selector('#app>.gate') is not None,g.evaluate("()=>window.__rpc"))
    g=gate(b,url);g.evaluate("()=>localStorage.setItem('ironbook.signupage',JSON.stringify({a:30,e:''}))");g.evaluate("()=>__in('a@t.lt')");g.wait_for_selector('.wz:not(.sk)');g.click('#wgo');stepto(g,'hi');T('age from sign-up is not asked again',g.evaluate(W)=='want' and g.evaluate("()=>__d.W.O.age")==30,g.evaluate(W));T('… and Back leads to the start',(g.click('[data-a=wback]'),stepto(g,'want'),g.evaluate(W))[2]=='hi')
    # 5. draft: a reload in the middle, Back, another account, no connection
    g.click('#wgo');stepto(g,'hi');walk(g,{},'min');g.evaluate("()=>{__d.W.O.pain=['k'];dispatchEvent(new Event('pagehide'))}");D=g.evaluate("()=>localStorage.getItem('ironbook.setup')");T('draft: no health answers',not re.search(r'"(h[0-3]|hok|hre|hno|pain)"',D) and '"train":["gym"]' in D,D)
    ses=g.evaluate("()=>JSON.stringify(__ses)");g.add_init_script("window.__ses="+ses);g.reload();g.wait_for_function('window.__d');g.evaluate("()=>__in('a@t.lt')");g.wait_for_selector('.wz:not(.sk)');g.wait_for_timeout(300)
    T('reload: goes on at the health questions',g.evaluate(W)=='hc' and g.evaluate("()=>[__d.W.O.age,__d.W.O.want,__d.W.O.goal,__d.W.O.train.join()].join()")=='30,all,lose,gym',(g.evaluate(W),g.evaluate("()=>__d.W.O")))
    g.evaluate("()=>__d.outNow('local')");other(g,'b@t.lt');g.wait_for_selector('.wz:not(.sk)');g.wait_for_timeout(600);T('another account does not get the draft',g.evaluate("()=>__d.W.step+'|'+__d.W.O.want")=='hi|',g.evaluate("()=>__d.W"));g.evaluate("()=>__d.outNow('local')");other(g,'a@t.lt');g.wait_for_selector('.wz:not(.sk)');g.wait_for_timeout(300);T('… the first one goes on where it was',g.evaluate("()=>__d.W.step+'|'+__d.W.O.want")=='hc|all',g.evaluate("()=>__d.W"))
    g=new(b,url);p=walk(g,{},'height');B=[]
    while g.evaluate(W)!='hi':k=g.evaluate(W);B.append(k);g.click('[data-a=wback]');stepto(g,k)
    T('Back through every question',B==['height']+p[::-1],B);T('… the answers are still there',g.evaluate("()=>[__d.W.O.goal,__d.W.O.lvl,__d.W.O.sex].join()")=='lose,new,f');g.context.set_offline(True);p=walk(g);s=fin(g);T('without a connection to the end',s['onb'] and s['program']=='beginner' and not off(s))
    # 6. summary: one line opened, a changed branch asks the rest
    g=new(b,url);walk(g,{'want':'food'});g.click('[data-a=wropen][data-v=meals]');stepto(g,'sum');act(g,'meals','3');stepto(g,'meals');T('summary: one answer changed',g.evaluate(W)=='sum' and g.evaluate("()=>__d.W.O.meals")==3);g.click('[data-a=wropen][data-v=name]');stepto(g,'sum');act(g,'name','Ona');stepto(g,'name');T('summary: name',g.evaluate(W)=='sum' and 'Ona' in txt(g));g.click('[data-a=wropen][data-v=want]');stepto(g,'sum');act(g,'want','all');stepto(g,'want');p=walk(g);T('summary: food → all asks only what is new',p==['train','lvl','hc','days','min','place','pain'],p);s=fin(g);T('… saved',s['name']=='Ona' and s['program']=='beginner' and s['profile']['meals']==3)
    # low weight for the height and "lose": a warning, never a block
    def low(h,w,goal='lose'):
      g=new(b,url);walk(g,{'want':'food','goal':goal,'height':h,'weight':w});return g
    g=low('170','50');T('BMI 17.3 and lose: a short warning',g.locator('#wlow').count()==1 and g.is_enabled('#wgo'));s=fin(g);T('… it can be finished, the goal stays',s['onb'] and s['profile']['goals'][0] in('lose','lose1','cut') or 'lose' in s['profile']['goals'],s['profile']['goals']);T('… and there is a target',s['targets']['rest']['kcal']>0);T('… the time of the choice is kept',bool(s['profile'].get('goalAt')))
    for h,w,goal,want in [('170','53.5','lose',0),('170','53.4','lose',1),('170','50','keep',0),('170','50','build',0)]:
      g=low(h,w,goal);T(f'warning {h} cm {w} kg {goal}: {want}',g.locator('#wlow').count()==want)
    g=low('170','50');T('without the permission: no warning',g.evaluate("()=>{__d.W.O.con='n';__d.render();return !document.querySelector('#wlow')}"));T('allowed again: warning',g.evaluate("()=>{__d.W.O.con='y';__d.render();return !!document.querySelector('#wlow')}"))
    g=new(b,url);walk(g,{'want':'log'});T('only a log: no time of a goal','goalAt' not in fin(g)['profile'])
    # 7. scale: + − , drag, field, comma
    g=new(b,url);walk(g,{'want':'food'},'rate');R="()=>[__d.W.O.rate,document.querySelector('#wro').textContent,document.querySelector('[data-wr]').value]";T('speed: starts at 0.5 %',g.evaluate(R)[0]==.5);[g.click('[data-a=wstep][data-v="-1"]') for _ in range(9)];T('speed: not under 0.25',g.evaluate(R)==[.25,'0.25 % of body weight a week','0.25'],g.evaluate(R));[g.click('[data-a=wstep][data-v="1"]') for _ in range(9)];T('speed: not over 0.5',g.evaluate(R)[0]==.5);g.focus('[data-wr]');g.keyboard.press('ArrowLeft');T('speed: keyboard',g.evaluate(R)[0]==.45,g.evaluate(R))
    walk(g,{'rate':None},'height');T('height: nothing chosen yet',g.evaluate("()=>document.querySelector('[data-wr]').classList.contains('un')&&document.querySelector('#o_h').value===''"));g.click('#wgo');g.wait_for_timeout(60);T('height: empty is not taken','100 to 250' in g.inner_text('#werr'));act(g,'height','40');g.wait_for_timeout(60);T('height 40 is not taken',g.evaluate(W)=='height');bx=g.locator('[data-wr]').bounding_box();g.mouse.click(bx['x']+bx['width']*.6,bx['y']+bx['height']/2);T('height: the scale fills the field',170<float(g.input_value('#o_h'))<190,g.input_value('#o_h'));T('scale: no errors',not g.errs,g.errs)
  if 'count' in PART:
    # the number above the question, on the real screens: 1, 2, 3 … with no jump, the total only when it is true, also on the way back and after a reload
    WN="()=>[(document.querySelector('.wzn')||{}).textContent||'',+(((document.querySelector('.wzs i')||{style:{}}).style.transform||'').match(/[\\d.]+/)||[0])[0]]"
    def num(g):t,f=g.evaluate(WN);m=re.fullmatch(r'Question (\d+) · (?:\d+)%|(\d+)/(\d+)',t);return (int(m[1] or m[2]),int(m[3] or 0),f,int(re.search(r'(\d+)%|$',t)[1] or 0)) if m else (0,0,f,0)
    def count(g,over):
      a={**BASE,**over};L=[]
      if g.evaluate(W)=='hi':g.click('#wgo');stepto(g,'hi')
      for _ in range(30):
        k=g.evaluate(W)
        if k=='sum':return L
        L.append(num(g));act(g,k,a[k])
        if not stepto(g,k):return L+['STOP']
    for nm,ov in{'all, beginner':{},'all, trains already':{'lvl':'exp'},'the longest':{'train':['gym','cardio'],'days':[1]},'training':{'want':'train'},'food':{'want':'food'},'log':{'want':'log','train':['gym','cardio']},'17':{'age':'17','train':['gym','cardio']},'health check refused':{'hc':'SKIP'},'permission refused':{'con':'SKIP'},'keeping weight':{'goal':'keep'}}.items():
      g=new(b,url);L=count(g,ov);q=len(L);T(f'number, {nm}: 1 to {q}','STOP' not in L and [x[0] for x in L]==list(range(1,q+1)),L);T(f'… the total is only shown when true ({q})',{x[1] for x in L}<={0,q} and L[-1][1]==q,L);T('… a percent like the line while the total is open',all(x[1] or abs(x[3]-x[2]*100)<1.01 for x in L),L);T('… the line never goes back',all(x[2]<=y[2]+1e-9 for x,y in zip(L,L[1:])),L);T('… none on the summary',num(g)[0]==0 and num(g)[2]==0,num(g))
      if nm=='all, trains already':# back to the experience, another answer: 6, 7, 8
        g.click('[data-a=wback]');stepto(g,'sum');B=[]
        while g.evaluate(W)!='lvl':B.append(num(g)[:2]);k=g.evaluate(W);g.click('[data-a=wback]');stepto(g,k)
        T('Back: 16 … 7 of 16, the permission itself without a total',B==[(i,0 if i==8 else 16) for i in range(16,6,-1)],B);x=[num(g)[:2]];act(g,'lvl','new');stepto(g,'lvl');x.append(num(g)[:2]);act(g,'con','y');stepto(g,'con');x.append(num(g)[:2]);act(g,'hc',NO);stepto(g,'hc');x.append(num(g)[:2]);T('… now a beginner: 6, 7, 8, 9 of 20',x==[(6,0),(7,0),(8,0),(9,20)],x)
      if nm=='food':
        g.click('[data-a=wropen][data-v=height]');stepto(g,'sum');T('opened from the summary: no number',num(g)[0]==0,num(g))
      T('… no errors',not g.errs,g.errs);g.context.close()
    g=new(b,url);walk(g,until='min');x=num(g);g.reload();g.wait_for_function('window.__d');g.wait_for_timeout(300);T('reload: the number belongs to the question that is open',num(g)[0]==8 and g.evaluate(W)=='hc' and x[0]==10,(x,num(g),g.evaluate(W)))
    # height and weight: the field, the scale and what is saved are always the same number
    ST="k=>{const f=document.querySelector({height:'#o_h',weight:'#o_w'}[k]),r=document.querySelector('[data-wr]'),o=r.classList.contains('un');return [f.value,o?'':String(+r.value),String(__d.W.O[k]).replace(',','.'),r.getAttribute('aria-valuetext')]}"
    def at(k,v=''):g.evaluate("([k,v])=>{const d=__d;d.S.onb=false;d.W.edit=false;d.wInit();Object.assign(d.W.O,{con:'y',age:'30',want:'food',goal:'keep',sex:'m',height:'180'});d.W.O[k]=v;d.W.step=k;d.render()}",[k,v]);g.wait_for_timeout(40)
    def ty(k,v):f={'height':'#o_h','weight':'#o_w'}[k];g.click(f);g.wait_for_timeout(110);g.fill(f,'');g.type(f,v) if v else None
    def same(name,k,v,shown=None):x=g.evaluate(ST,k);T(f'{name}: field, scale and answer = {v or "nothing"}',x[0].replace(',','.')==v and x[1]==v and x[2]==v and (x[3]=='—')==(v==''),x)
    g=new(b,url);PM=lambda s:g.click(f'.wzg [data-v="{s}"]')
    for k,mid,L in(('height','170',[('165,5','165.5','166','165'),('225','225','226','225'),('100','100','101','100'),('250','250','250','249')]),('weight','70',[('78,3','78.3','78.5','78'),('200','200','200.5','200'),('28.4','28.4','28.5','28'),('500','500','500','499.5'),('60.5','60.5','61','60.5')])):
      at(k);same(k+' untouched',k,'');g.click('#wgo');g.wait_for_timeout(250);T(k+' untouched: not an answer',g.evaluate(W)==k)
      PM(1);same(k+': first tap on +',k,mid)
      for a,v,up,dn in L:ty(k,a);same(f'{k} typed {a}',k,v);PM(1);same(f'{k} {a} and +',k,up);PM(-1);same(f'{k} {a}, + and −',k,dn)
      ty(k,'90' if k=='weight' else '190');ty(k,'');same(k+' emptied again',k,'')
      ty(k,'5');x=g.evaluate(ST,k);T(k+' 5: not shown as an answer on the scale',x[1]=='' and x[3]=='—',x)
      at(k);x=g.locator('[data-wr]').bounding_box();g.mouse.click(x['x']+x['width']/2,x['y']+x['height']/2);g.wait_for_timeout(40);z=g.evaluate(ST,k);T(k+': a tap on the scale is an answer',z[0]==z[1]==z[2]!='',z);g.mouse.click(x['x']+x['width']*.8,x['y']+x['height']/2);z=g.evaluate(ST,k);T(k+': moved',z[0]==z[1]==z[2] and float(z[0])>float(mid),z);g.focus('[data-wr]');g.keyboard.press('ArrowRight');z2=g.evaluate(ST,k);T(k+': arrow key',z2[0]==z2[1]==z2[2] and 0<float(z2[0])-float(z[0])<=1,(z,z2))
      ty(k,L[0][0]);g.click('#wgo');stepto(g,k);g.click('[data-a=wback]');g.wait_for_timeout(300);same(k+' after Back',k,L[0][1]);g.reload();g.wait_for_function('window.__d');g.wait_for_timeout(300);T(k+' after a reload: here',g.evaluate(W)==k,g.evaluate(W));same(k+' after a reload',k,L[0][1])
      ty(k,L[1][0]);g.reload();g.wait_for_function('window.__d');g.wait_for_timeout(300);same(k+' outside the scale after a reload',k,L[1][1])
      # "I don't know", then something impossible: it is not passed and never saved
      at(k);g.click('[data-a=wskip]');stepto(g,k);g.click('[data-a=wback]');g.wait_for_timeout(300);same(k+' skipped, Back',k,'');ty(k,'5');g.click('#wgo');g.wait_for_timeout(300);T(k+' skipped, then 5: says what is wrong',g.evaluate(W)==k and g.is_visible('#werr'),g.evaluate(W))
      T(k+' 5: never saved',g.evaluate("k=>{const d=__d;d.W.O.act=1.38;d.W.O.nosp='y';d.A.onbsave();return d.S.profile[k]||null}",k) is None,g.evaluate("k=>__d.S.profile[k]",k))
    # Edit goals with a missing weight
    g=page(b,url);person(g);g.evaluate("()=>{const p=__d.S.profile;p.weight=null;__d.save();__d.A.editgoals()}");g.wait_for_timeout(150);g.click('[data-a=wropen][data-v=weight]');stepto(g,'sum');same('Edit goals',"weight",'');ty('weight','78,3');same('Edit goals typed','weight','78.3');g.click('#wgo');stepto(g,'weight');g.click('#wgo');g.wait_for_timeout(700);T('Edit goals: saved as shown',g.evaluate("()=>__d.S.profile.weight")==78.3,g.evaluate("()=>__d.S.profile.weight"));T('scales: no errors',not g.errs,g.errs)
    # one name for a goal: Edit goals, Me, the coach
    for q,nm in((['gain_s'],'Build muscle'),(['gain'],'Build muscle'),(['lose_s'],'Lose fat'),(['lose'],'Lose fat'),(['keep'],'Stay the same weight'),(['gain','gain_s','fit'],'Build muscle')):
      g=page(b,url);person(g,goals=q);g.evaluate("()=>__d.go('more')");g.wait_for_timeout(1200);m=g.inner_text('.gls');c=g.evaluate("()=>{const d=__d;const e=document.createElement('div');e.innerHTML=d.coachDetail({id:'z',name:'x',email:'x',data:JSON.parse(JSON.stringify(d.S))});return e.textContent}");g.evaluate("()=>__d.A.editgoals()");g.wait_for_timeout(150);e=g.inner_text('[data-v=goal]')
      T(f'{q}: {nm} in Me, for the coach and in Edit goals',m.count(nm)==1 and c.count(nm)==1 and e.count(nm)==1 and 'little' not in m+c+e,(m,e,c[:300]));T(f'{q}: what is saved stays',g.evaluate("()=>__d.S.profile.goals")==q);g.context.close()
  if 'edit' in PART:
    # 8. an older profile: same numbers, Edit goals opened and closed = not one byte different
    HK,HOOK=HOOK,HOOK0;s2,u2=serve(old,'old');HOOK=HK;srv.append(s2)
    CASES={'lose':dict(goals=['lose']),'little':dict(goals=['lose_s']),'two goals':dict(goals=['lose','gain','fit']),'toned':dict(goals=['tone','health']),'gain':dict(goals=['gain','strong']),'food':dict(goals=['keep'],train=['none'],cardio=[]),'model 2':dict(goals=['keep'],act=1.52,am=2,sport=[dict(k='run',n=3,min=40,i=2,on=True),dict(k='swim',n=1,min=30,i=1,on=False)]),'measured':dict(goals=['lose_s'],tdee=2700),'vegan':dict(goals=['gain_s'],diet=['vgn'])}
    TA="()=>({t:__d.calcTargets(__d.S.profile),d:__d.dayTarget(__d.today()),s:__d.S.targets})"
    for n,c in CASES.items():
      o=page(b,u2);person(o,**c);g=page(b,url);person(g,**c);g.evaluate("t=>{__d.S.targets=t;__d.save()}",o.evaluate("()=>__d.S.targets"));A,B=o.evaluate(TA),g.evaluate(TA)
      T(f'{n}: shown target is the old one',A['d']==B['d'],(A['d'],B['d']));T(f"{n}: calculation {'only slower' if 'lose' in c['goals'] else 'the same'}",(A['t']!=B['t'] and B['t']['rest']['kcal']>=A['t']['rest']['kcal']) if 'lose' in c['goals'] else A['t']==B['t'],(A['t'],B['t']))
      g.evaluate("()=>{__d.S.program=__d.S.profile.train.includes('gym')?'ul':'none';__d.save()}");k=g.evaluate(ALLJ);g.evaluate("()=>__d.A.editgoals()");g.wait_for_timeout(150);T(f'{n}: opens on the summary',g.evaluate(W)=='sum' and 'Goals, training & food' in txt(g),txt(g));x=txt(g)
      rows=g.evaluate("()=>[...document.querySelectorAll('[data-a=wropen]')].map(x=>x.dataset.v)")
      for r in rows:g.click(f'[data-a=wropen][data-v={r}]');stepto(g,'sum');g.click('[data-a=wback]');stepto(g,r)
      T(f'{n}: looked at {len(rows)} questions, changed nothing',g.evaluate("()=>__d.S.onb&&__d.W.step")=='sum' and txt(g)==x,txt(g));g.click('#wgo');g.wait_for_timeout(700);T(f'{n}: saved without a change = the same bytes',g.evaluate(ALLJ)==k);g.evaluate("()=>__d.A.editgoals()");g.wait_for_timeout(100);g.click('[data-a=wback]');g.wait_for_timeout(300);T(f'{n}: cancelled = the same bytes',g.evaluate(ALLJ)==k and not g.errs,g.errs)
      # one answer: only this one is written
      p0=g.evaluate("()=>__d.S.profile");g.evaluate("()=>__d.A.editgoals()");g.wait_for_timeout(100);g.click('[data-a=wropen][data-v=meals]');stepto(g,'sum');act(g,'meals','6');stepto(g,'meals');T(f'{n}: straight back to the summary',g.evaluate(W)=='sum',g.evaluate(W));g.click('#wgo');g.wait_for_timeout(700);p1=g.evaluate("()=>__d.S.profile");df=sorted(q for q in set(p0)|set(p1) if p0.get(q)!=p1.get(q));T(f'{n}: only the meals changed',[q for q in df if q!='mp']==['meals'] and g.evaluate("()=>__d.S.targets")==json.loads(k and json.dumps(A['s'])),df);o.context.close();g.context.close()
    # own or beginner days with "I already train": another answer is saved without asking for a program (review v99)
    for pr in('beginner','none'):
      g=page(b,url);person(g);g.evaluate("pr=>{const d=__d;d.S.profile.lvl='exp';d.S.profile.train=['gym'];d.S.program=pr;d.S.templates=[{id:'o1',name:'Mine',ex:[{name:'Bench press',sets:3,reps:'8-10'}]}];d.save();d.A.editgoals()}",pr);g.wait_for_timeout(150);k=g.evaluate("()=>JSON.stringify([__d.S.templates,__d.S.program])")
      g.click('[data-a=wropen][data-v=meals]');stepto(g,'sum');act(g,'meals','6');stepto(g,'meals');g.click('#wgo');g.wait_for_timeout(800);T('exp + '+pr+': meals changed and saved, days stay, nothing asked',g.evaluate("()=>[__d.S.profile.meals,!!__d.W.O]")==[6,False] and g.evaluate("()=>JSON.stringify([__d.S.templates,__d.S.program])")==k and not g.query_selector('#modal:not([hidden]) [data-a=pguse]'),g.evaluate("()=>[__d.S.profile.meals,__d.W.step]"))
    # painful areas never leave the phone, not even inside the plan's key; an old key is cleaned without a new question
    g=page(b,url);person(g);x=g.evaluate('''()=>{const d=__d;d.S.profile.bgKey='[["gym"],["Running"],3,30,"gym"][["knee"],["Plank"]]';d.save();const a=d.S.profile.bgKey;d.S.profile.bgKey='[["gym"],[],3,30,"gym"][["knee"],[]]';d.save();const c=d.S.profile.bgKey;d.save();return [a,c,d.S.profile.bgKey]}''');T('old plan key: painful areas removed',x==['[["gym"],["Running"],3,30,"gym"]{"d":["Plank"]}','[["gym"],[],3,30,"gym"]','[["gym"],[],3,30,"gym"]'],x)
    # an impossible age corrected in Edit goals is kept
    g=page(b,url);person(g);g.evaluate("()=>{const d=__d;d.S.profile.age=15;d.save();d.A.editgoals()}");g.wait_for_timeout(200)
    if g.evaluate(W)=='sum':g.click('#wgo');g.wait_for_timeout(400)
    if g.evaluate(W)=='age':act(g,'age','17');g.wait_for_timeout(500)
    if g.evaluate("()=>!!__d.W.O"):g.click('#wgo');g.wait_for_timeout(500)
    T('15 corrected to 17 in Edit goals',g.evaluate("()=>[+__d.S.profile.age,!!__d.S.profile.u18,!!__d.W.O]")==[17,True,False],g.evaluate("()=>[__d.S.profile.age,__d.S.profile.u18,__d.W.step]"))
    g=page(b,url);person(g,goals=['lose','gain'],tgh=1);t0=g.evaluate("()=>__d.S.targets");g.evaluate("()=>__d.A.editgoals()");g.wait_for_timeout(100);g.click('[data-a=wropen][data-v=goal]');stepto(g,'sum');T('two old goals are shown','stay until you pick' in txt(g));act(g,'goal','build');stepto(g,'goal');T('… a new goal asks the speed',g.evaluate(W)=='rate');g.click('#wgo');stepto(g,'rate');g.click('#wgo');g.wait_for_timeout(700);T('… one goal now, typed targets stay',g.evaluate("()=>__d.S.profile.goals")==['gain_s'] and g.evaluate("()=>__d.S.profile.tgh")==2 and g.evaluate("()=>__d.S.targets")==t0,g.evaluate("()=>__d.S.profile"))
    g=page(b,url);person(g,goals=['lose']);t0=g.evaluate("()=>__d.S.targets");g.evaluate("()=>__d.A.editgoals()");g.wait_for_timeout(100);g.click('[data-a=wropen][data-v=want]');stepto(g,'sum');act(g,'want','train');stepto(g,'want');g.click('#wgo');g.wait_for_timeout(700);T('only training: the target is hidden, not deleted',g.evaluate("()=>__d.dayTarget(__d.today()).kcal")==0 and g.evaluate("()=>__d.S.targets")==t0 and g.evaluate("()=>__d.S.templates.length")==4)
    g.evaluate("()=>__d.A.editgoals()");g.wait_for_timeout(100);g.click('[data-a=wropen][data-v=want]');stepto(g,'sum');act(g,'want','all');stepto(g,'want');g.click('#wgo');g.wait_for_timeout(700);T('… and comes back',g.evaluate("()=>__d.dayTarget(__d.today())")['kcal']==t0['rest']['kcal'])
    # age down and up again
    g=page(b,url);person(g);k=g.evaluate(KEEP);setage(g,'17');T('17: off at once, history stays',g.evaluate("()=>!__d.tgOn(__d.S.profile)") and g.evaluate(KEEP)==k and g.evaluate("()=>!!__d.S.profile.ageAt"));setage(g,'18');g.evaluate("()=>__d.A.editgoals()");g.wait_for_timeout(100);p=walk(g,{'goal':'keep','lvl':'exp'});T('18: wants, health and what was never really answered',p[:2]==['want','hc'] and 'con' not in p and 'sex' in p and 'move' in p and 'height' not in p,p);T('18: the button says it','Turn on plans and targets' in g.inner_text('#wgo'));g.click('#wgo');g.wait_for_timeout(600);T('18: on, own days stay',g.evaluate("()=>IB_PLAN.genOk(__d.S.profile)") and json.loads(g.evaluate(KEEP))[1]==json.loads(k)[1])
    g=page(b,url);person(g);setage(g,'17');setage(g,'18');g.evaluate("()=>__d.A.editgoals()");g.wait_for_timeout(100);p=walk(g,{'hc':'SKIP'});T('18, health check refused: limits stay','stay' in txt(g) and p[-1]!='avoid',p);g.click('#wgo');g.wait_for_timeout(600);T('… and u18 too',g.evaluate("()=>!IB_PLAN.genOk(__d.S.profile)"));T('no errors',not g.errs,g.errs)
    # 9. later questions
    g=new(b,url);walk(g);fin(g);LQ="()=>{const q=__d.laterQ();return q&&q[0]}";DONE="n=>{const d=__d,S=d.S;for(let i=0;i<n;i++)S.sessions.push({id:'w'+S.sessions.length,date:d.today(),name:'x',tpl:null,ex:[{name:'Plank',sets:[{w:'',r:'30',done:true}]}]});d.save();d.go('today')}"
    T('later: nothing at first',g.evaluate(LQ) is None);g.evaluate(DONE,1);T('later: after 1 workout',g.evaluate(LQ)=='pain' and g.locator('.lat').count()==1);g.evaluate("()=>{__d.S.active={id:'a',date:__d.today(),ex:[]}}");T('later: never during a workout',g.evaluate(LQ) is None);g.evaluate("()=>{__d.S.active=null;__d.render()}")
    g.click('.lat [data-v=pain]');g.wait_for_timeout(200);T('later: opens the question',g.evaluate(W)=='pain');g.click('[data-a=wtog][data-v=k]');g.click('#wgo');stepto(g,'pain');g.click('#wgo');g.wait_for_timeout(900);T('later: the change is shown first',g.is_visible('#modal') and 'Your plan would change' in g.inner_text('#modal'),g.inner_text('#modal'));T('later: what hurts is not in the data','"k"' not in json.dumps(g.evaluate("()=>[__d.S.profile.later,__d.S.profile.pain||0]")) and g.evaluate("()=>__d.hGet().pain")==['k']);g.evaluate("()=>__d.A.bgkeep()");g.wait_for_timeout(300)
    g.evaluate(DONE,2);T('later: one a day',g.evaluate(LQ) is None);BK="n=>{const p=__d.S.profile,f=x=>{const t=new Date(x+'T12:00');t.setDate(t.getDate()-n);return t.toISOString().slice(0,10)};p.setAt=f(p.setAt);p.ageAt=f(p.ageAt);for(const k in p.later||{})p.later[k].d=f(p.later[k].d);__d.save();__d.go('today')}"
    g.evaluate(BK,1);T('later: after 3 workouts',g.evaluate(LQ)=='len');g.click('.lat [data-v=skip]');g.wait_for_timeout(80);g.evaluate(BK,7);T('later: after 7 days',g.evaluate(LQ)=='hard');g.click('.lat [data-v=no]');g.evaluate(BK,7);T('later: skipped comes back after 14 days',g.evaluate(LQ)=='len');g.click('.lat [data-a=latok][data-v=ok]');g.evaluate(BK,30);T('later: nothing left',g.evaluate(LQ) is None,g.evaluate("()=>__d.S.profile.later"));g.evaluate(BK,365);T('later: the age after a year',g.evaluate(LQ)=='age');g.click('.lat [data-a=latok][data-v=ok]');T('… answered',g.evaluate(LQ) is None and g.evaluate("()=>__d.S.profile.ageAt===__d.today()"));T('later: no errors',not g.errs,g.errs)
    g=page(b,url);person(g);g.evaluate(DONE,5);T('later: people from before are not asked',g.evaluate(LQ) is None,g.evaluate(LQ))
    g=page(b,url);person(g);setage(g,'17');g.evaluate("()=>{__d.S.profile.ageAt='2026-01-02';__d.save();__d.go('today')}");T('later: 17 for half a year: age again',g.evaluate(LQ)=='age');g.evaluate("()=>{__d.S.profile.ageAt=null;__d.S.profile.later=null;__d.go('today')}");T('later: age without a date: asked',g.evaluate(LQ)=='age')
  if 'layout' in PART:
    OVER="""()=>{const o=[],s=document.querySelector('#scr');if(s.scrollWidth>s.clientWidth+1)o.push('wide');for(const e of document.querySelectorAll('#app *')){if(!e.getClientRects().length||e.closest('svg'))continue;const r=e.getBoundingClientRect(),c=getComputedStyle(e);if(r.left<-1||r.right>innerWidth+1)o.push('out '+(e.className||e.tagName));if(c.display!=='inline'&&e.matches('button,label,p,h1,h2,h3,b,span,output')&&!e.matches('.mnum button')/* its tap area is larger on purpose */&&e.scrollWidth>e.clientWidth+1)o.push('cut '+e.textContent.slice(0,24));const lb=e.matches('input[type=checkbox]')&&e.closest('label'),q=lb?lb.getBoundingClientRect():r;/* a tick box is tapped by its whole label */if(e.matches('button,input')&&(q.height<43.5||q.width<43.5))o.push('small '+Math.round(r.width)+'x'+Math.round(r.height)+' '+(e.dataset.a||e.id))}return [...new Set(o)].slice(0,6)}"""
    SCR=['hi','low','age','want','goal','rate','train','cardio','lvl','con','hc','days','min','place','focus','prog','pain','sex','height','weight','move','sport','diet','meals','avoid','bfast','powder','fav','dis','name','sum']
    O="{con:'y',age:'30',want:'all',goal:'lose',rate:.45,gt:1,train:['gym','cardio'],cardio:['Running'],lvl:'new',h0:'y',h1:'n',h2:'n',h3:'n',hok:'y',bgd:4,bge:'home',focus:'str',prog:'ul',sex:'f',height:'165',weight:'60.5',act:1.38,sport:[{k:'strength',n:'4',min:'45',i:2,on:false}],pain:['k','b'],dis:['sq'],name:'Aleksandra'}"
    for w,h in((320,568),(375,667),(430,932)):
      for sc in(1,1.3):
        for l in('lt','de','ar'):
          g=page(b,url,w,h);g.evaluate("async l=>{await __d.setLang(l)}",l);g.wait_for_timeout(250);g.evaluate("s=>{__d.textScale(s);__d.S.onb=false}",sc);tr=g.evaluate("()=>__d.trText('How fast?')!=='How fast?'")
          for st in SCR:
            g.evaluate("s=>{const d=__d;d.wInit();Object.assign(d.W.O,"+O+");d.W.step=s;d.render()}",st);g.wait_for_timeout(25);x=g.evaluate(OVER);T(f'layout {l} {w} {sc} {st}',not x,x)
            if pics and w in(320,375) and(l!='de' or w==320):os.makedirs(pics,exist_ok=True);g.wait_for_timeout(330);g.screenshot(path=f'{pics}/{l}_{w}_{int(sc*100)}_{st}.png')
          g.evaluate("()=>{const d=__d;d.W.O=null;d.S.onb=true}");person(g,ageAt='2020-01-01');g.evaluate("()=>__d.go('today')");g.wait_for_timeout(60);x=g.evaluate("()=>{const c=document.querySelector('.lat');return !c?['no card']:[...c.querySelectorAll('*')].filter(e=>e.scrollWidth>e.clientWidth+1&&getComputedStyle(e).display!=='inline'||e.matches('button')&&e.getBoundingClientRect().height<43.5).map(e=>e.textContent)}");T(f'layout {l} {w} {sc} later',not x,x);T(f'layout {l} {w} {sc}: no errors',not g.errs,g.errs);g.context.close()
    if not tr:print('note: the texts are not in lang/, so the layouts were checked in English')
  b.close()
  if 'phones' in PART:
    # 10. two phones, one with the version before
    N={'__name__':'x','__file__':here+'/workout_test.py'};w=open(here+'/workout_test.py').read();sys.argv=['x',old];w=w[:w.index('srv=[]\ntry:')];exec(compile(w,here+'/workout_test.py','exec'),N);print('two phones …')
    b=pw.chromium.launch(args=['--proxy-server=direct://','--host-resolver-rules=MAP *.supabase.co 127.0.0.1:9']);Ph,data,UA=N['Phone'],N['data'],N['UA_'];sn=N['serve'](N['copyapp'](root,'wn'));so=N['serve'](N['copyapp'](old,'wo'));N['alone']();N['row'](UA);nu,ou=[f'http://127.0.0.1:{z.server_port}/index.html' for z in(sn,so)]
    PR="return JSON.parse(JSON.stringify(S.profile))"
    A,B=Ph(b,nu,UA,data(UA)),Ph(b,nu,UA,data(UA));A.synced();B.synced();A.synced()
    A.js("Object.assign(S.profile,{want:'train',rate:.3,later:{pain:{d:'2026-12-20',a:'done'}},setAt:'2026-12-10',ageAt:'2026-12-10'});d.save()");B.js("Object.assign(S.profile,{later:{len:{d:'2026-12-21',a:'no'},pain:{d:'2026-12-19',a:'skip'}},setAt:'2026-12-12',ageAt:'2026-12-12'});d.save()")
    for _ in range(3):A.synced();B.synced()
    p,q=A.js(PR),B.js(PR);T('two phones: the same',p==q,(p,q));T('… later answers joined, the newer one counts',p['later']=={'pain':{'d':'2026-12-20','a':'done'},'len':{'d':'2026-12-21','a':'no'}},p['later']);T('… dates: first setup, last age',p['setAt']=='2026-12-10' and p['ageAt']=='2026-12-12',p);T('… nothing to choose',A.ids()['conf']==0 and B.ids()['conf']==0)
    k=len(N['SENT']);[(A.synced(),B.synced()) for _ in range(3)];T('… and it is quiet',len(N['SENT'])==k)
    # both phones offline choose another goal: the newer choice, whole, also when the older phone joins last
    G="return [S.profile.goals,S.profile.rate,S.targets.train.kcal,S.targets.rest.kcal]"
    for last in(0,1):
      for q in(A,B):q.ph['down']=True
      A.js("Object.assign(S.profile,{goals:['lose'],rate:.25,goalAt:'2026-12-2"+str(3+last*2)+"T10:00:00.000Z'});S.targets={train:{kcal:2100,p:1,c:1,f:1},rest:{kcal:2000,p:1,c:1,f:1}};d.save()");B.js("Object.assign(S.profile,{goals:['keep'],rate:null,goalAt:'2026-12-2"+str(4+last*2)+"T10:00:00.000Z'});S.targets={train:{kcal:2400,p:2,c:2,f:2},rest:{kcal:2300,p:2,c:2,f:2}};d.save()")
      for q in((A,B) if last else (B,A)):q.ph['down']=False;q.synced()
      for _ in range(3):A.synced();B.synced()
      x,y=A.js(G),B.js(G);T('two goals offline, '+('newer' if last else 'older')+' phone joins last: the newer goal on both, no question',x==y==[['keep'],None,2400,2300] and A.ids()['conf']==0==B.ids()['conf'],(x,y,A.ids()['conf']))
    A.js("Object.assign(S.profile,{rate:.3,goalAt:'2026-12-27T10:00:00.000Z'});d.save()")
    for _ in range(3):A.synced();B.synced()
    C=Ph(b,ou,UA,data(UA))
    for _ in range(3):C.synced();A.synced()
    C.js("S.weights.push({date:'2026-12-02',kg:81});d.save()")
    for _ in range(3):C.synced();A.synced()
    p=A.js(PR);T('an older phone keeps the new answers',p['want']=='train' and p['rate']==.3 and p['later']['len']['a']=='no' and p['setAt']=='2026-12-10',p);T('phones: no errors',not A.errs+B.errs+C.errs,A.errs+B.errs+C.errs);b.close()
finally:
 for s in srv:s.kill()
print(f'{ok} ok, {bad} failed');sys.exit(bad>0)
