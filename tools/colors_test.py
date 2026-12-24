"""Colours and empty states (v102). Opens the main screens filled, empty, over the target and under 18, and checks the computed styles:
macros / calorie ring / over / steps / record have their colour, always with a name; no empty rings or "0 / 157 g"; text has at least 4.5:1
on its real background; no colour of the old look is left; at most three vivid colours on one screen (counted in screenshots, blue family = one).
Usage: python3 tools/colors_test.py [--shots=<folder>] [--lang=lt] [--w=390] [--scale=1]
Needs: pip install playwright pillow && python3 -m playwright install chromium"""
import sys,os,re,io,shutil,subprocess,time,socket,colorsys,collections
from playwright.sync_api import sync_playwright
from PIL import Image
root=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));opt=dict((a[2:].split('=',1)+['1'])[:2] for a in sys.argv[1:] if a.startswith('--'))
SH=opt.get('shots');LG=opt.get('lang','en');W=int(opt.get('w',390));H={320:568,375:667,390:844}.get(W,844);SC=float(opt.get('scale',1));PRE=opt.get('prefix','')
if SH:os.makedirs(SH,exist_ok=True)
HOOK="""window.__d={get S(){return S},A,V,render,go,today,save,setLang,textScale,genPlan,calcTargets,progTemplates,wInit,hSet,uid,get W(){return W},startTimer,calSheet,stepSheet,foodPicker,
 gate:m=>{sb=__sb;USER=null;gateMode=m;$('#app').innerHTML='';delete document.documentElement.dataset.scr;$('#nav').hidden=true;gateDraw()},
 user:r=>{sb=__sb;USER={id:'u1',email:'a@example.com'};ME={role:r,coach_code:'IRON-AB12C',coach_id:null};ME_READY=true;S.cloud='u1';SY.u1={ok:Date.now()};CLERR=false;coachSel=null;PH=[]},clients:L=>{CL=L;L.forEach(c=>coachPH[c.id]=[])},
 plain:()=>{VD=null;tOff();fmOn=false;fmRender();const m=$('#modal');clearTimeout(modT);m.hidden=true;m.classList.remove('bye','prep');W.O=null;W.edit=false;S.active=null;S.open=[];coachSel=null;document.querySelectorAll('.toast').forEach(t=>t.remove());$('#scr').scrollTop=0}};
const __sb=new Proxy(function(){},{get:(t,k)=>k==='then'?undefined:k===Symbol.toPrimitive?()=>'':__nv,apply:()=>__sb}),__nv=new Proxy(function(){},{get:(t,k)=>k==='then'?()=>{}:__nv,apply:()=>__nv});
"""
MARK="document.addEventListener('click',e=>{if(e.target.id==='modal')"
def serve():
  d='/tmp/colors_'+str(os.getpid());shutil.rmtree(d,ignore_errors=True);shutil.copytree(root,d,ignore=shutil.ignore_patterns('.git'))
  t=open(d+'/index.html').read();assert t.count(MARK)==1;open(d+'/index.html','w').write(t.replace(MARK,HOOK+MARK))
  s=socket.socket();s.bind(('127.0.0.1',0));port=s.getsockname()[1];s.close()
  p=subprocess.Popen([sys.executable,'-m','http.server',str(port),'--bind','127.0.0.1','-d',d],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(.8);return p,f'http://127.0.0.1:{port}/',d
ok=bad=0
def T(name,x,info=''):
  global ok,bad
  if x: ok+=1
  else: bad+=1;print('FAIL',name,str(info)[:400])
# a person with plans, 20 days of food, workouts, weigh-ins; m = how much of the target was eaten today
DATA="""()=>{const d=__d,S=d.S,p=S.profile;let k=7;Math.random=()=>(k=(k*16807)%2147483647)/2147483647;const D=n=>{const x=new Date();x.setHours(12);x.setDate(x.getDate()-n);return x.getFullYear()+'-'+String(x.getMonth()+1).padStart(2,'0')+'-'+String(x.getDate()).padStart(2,'0')};window.D=D;
 Object.assign(p,{sex:'m',age:30,height:182,weight:84,act:1.55,goals:['lose'],goal:-.15,train:['gym'],cardio:[],diet:['all'],meals:4,lvl:'exp',stepGoal:8000,want:'all'});delete p.u18;
 S.name='T';S.onb=true;S.program='ul';S.templates=d.progTemplates('ul');S.templates.forEach((t,i)=>t.id='t'+i);S.weights=Array.from({length:20},(_,i)=>({date:D(i*2),kg:+(84+i*.2+(i%3)*.15).toFixed(1)}));S.targets=d.calcTargets(p);
 S.plans=[d.genPlan('train',4,['all']),d.genPlan('rest',4,['all'])];S.plans.forEach((x,i)=>x.id='p'+i);window.eat=(n,m)=>{S.log[D(n)]={type:'rest',tb:1,items:S.plans[1].meals.flatMap(q=>q.items.map(x=>({meal:q.name,food:x.food,g:Math.round(x.g*m)})))}};
 S.log={};for(let i=1;i<20;i++)eat(i,i%4?1:1.3);eat(0,.62);S.steps={[D(0)]:6240};S.eat={};
 S.sessions=Array.from({length:12},(_,i)=>({id:'s'+i,date:D(1+i*2),name:S.templates[i%4].name,tpl:'t'+i%4,rest:120,notes:'',ex:S.templates[i%4].ex.map(e=>({name:e.name,target:'',sets:[0,1,2].map(()=>({w:String(80-i*2.5),r:'8',done:true}))}))}));S.active=null;S.open=[];
 d.hSet({hc:{v:1,d:D(3),yes:false,ok:false}});d.save();window.__full=JSON.stringify(S)}"""
# a new person: profile and targets, nothing written down yet
EMPTY="Object.assign(S,{log:{},eat:{},steps:{},weights:[],sessions:[]});"
CL="()=>{const d=__d;d.user('coach');const F=JSON.parse(__full),E={...JSON.parse(__full),log:{},steps:{},weights:[],sessions:[],plans:[],eat:{}};d.clients([{id:'a',name:'Ona',email:'ona@example.com',updated_at:new Date().toISOString(),data:F},{id:'b',name:'Jonas',email:'jonas@example.com',updated_at:null,data:E}]);d.go('coach')}"
LOWY="S.profile.age=17;S.profile.u18=1;"
# name, before, what to open, [empty|full|over|u18]
SCN=[('today','','d.go("today")','full'),('today over','eat(0,1.25);','d.go("today")','over'),('today empty',EMPTY,'d.go("today")','empty'),('today empty log','S.log[D(0)]={type:"rest",tb:1,items:[]};S.plans=[];','d.go("today")','empty'),
 ('today no target',EMPTY+'S.targets={train:{kcal:0,p:0,c:0,f:0},rest:{kcal:0,p:0,c:0,f:0}};S.plans=[];','d.go("today")','none'),('today 17',LOWY,'d.go("today")','u18'),('today 17 empty',EMPTY+'S.plans=[];'+LOWY,'d.go("today")','u18'),('today earlier empty','S.log={};','d.go("today");d.A.daygo({v:"-1"})','empty'),('today tomorrow','S.plans=[];','d.go("today");d.A.daygo({v:"1"})','empty'),
 ('log','','d.go("diet","log")','full'),('log over','eat(0,1.25);','d.go("diet","log")','over'),('log empty',EMPTY+'S.plans=[];','d.go("diet","log")','empty'),('log meals',EMPTY,'d.go("diet","log")','empty'),('log 17 empty',EMPTY+'S.plans=[];'+LOWY,'d.go("diet","log")','u18'),
 ('plans','','d.go("diet","plans")',''),('plan open','','d.go("diet","plans");d.A.openplan({v:"p1"})','full'),('plans empty','S.plans=[];','d.go("diet","plans")',''),('foods','','d.go("diet","foods")',''),('train','','d.go("train","workout")',''),('train history','','d.go("train","history")',''),('train progress','','d.go("train","progress")','pr'),('train progress empty',EMPTY,'d.go("train","progress")',''),
 ('train program','','d.go("train","program")',''),('train list','','d.go("train","workout");d.A.start({v:"t0"});d.S.active.ex[0].sets[0].done=true;d.A.fmexit()',''),('guide','','d.go("train","workout");d.A.start({v:"t0"})',''),('body','','d.go("body")',''),('body empty',EMPTY,'d.go("body")',''),('me','','d.user("client");d.go("more")',''),('me 17',LOWY,'d.go("more")','u18'),
 ('coach','','('+CL+')()',''),('coach client','','('+CL+')();d.A.csel({v:"a"})',''),('coach client empty','','('+CL+')();d.A.csel({v:"b"})',''),('calendar','','d.go("today");d.calSheet()',''),('steps sheet','','d.go("today");d.stepSheet()',''),('food sheet','','d.go("diet","log");d.A.addfood({})',''),
 ('setup','S.onb=false;','d.wInit();d.W.step="age";d.render()',''),('setup goal','S.onb=false;','d.wInit();Object.assign(d.W.O,{age:"30",want:"all"});d.W.step="goal";d.render()',''),('sign-in','','d.gate("in")',''),('sign-up','','d.gate("up")',''),('sign-in error','','d.gate("in");document.querySelector("#ggo").click()','')]
OLD='#2563eb #08090d #12141b #1c1f29 #272b38 #cbdaff #ff7b7f #09090b #141417 #1c1c21 #202026 #3dd6f5 #b49cff #7ea4ff #141415 #19191b #0d0e16 #161724 #22c3ee #a78bfa #5ccdf5 #7aa2ff #b79cff #f26b1d #ff8a47 #e5484d #16a34a #a3a3a3 #6b6b70 #2a2c45'.split()
AUD=r"""old=>{const R={con:[],old:[],n:0},cv=document.createElement('canvas').getContext('2d',{willReadFrequently:true}),mem={},rgb=s=>{if(!s||s==='none')return [0,0,0,0];if(mem[s])return mem[s];cv.clearRect(0,0,1,1);cv.fillStyle='#000';cv.fillStyle=s;cv.fillRect(0,0,1,1);const m=s.match(/^rgba?\(([\d.]+), ([\d.]+), ([\d.]+)(?:, ([\d.]+))?\)$/);if(m)return mem[s]=[+m[1],+m[2],+m[3],m[4]===undefined?1:+m[4]];const d=cv.getImageData(0,0,1,1).data;return mem[s]=[d[0],d[1],d[2],d[3]/255]},
 mix=(a,b)=>[0,1,2].map(i=>a[i]*a[3]+b[i]*(1-a[3])).concat(1),lum=c=>{const f=x=>(x/=255)<=.03928?x/12.92:((x+.055)/1.055)**2.4;return .2126*f(c[0])+.7152*f(c[1])+.0722*f(c[2])},cr=(a,b)=>{const x=lum(a),y=lum(b);return (Math.max(x,y)+.05)/(Math.min(x,y)+.05)},
 M=document.querySelector('#modal:not([hidden])'),F=document.querySelector('#fm:not([hidden])'),top=M||F||document.body,vis=e=>{if(!e.getClientRects().length)return false;for(let x=e;x&&x!==document.body;x=x.parentElement){const c=getComputedStyle(x);if(c.visibility==='hidden'||+c.opacity<.02)return false}return true},
 bg=e=>{const L=[];for(let x=e;x;x=x.parentElement){const c=getComputedStyle(x);if(c.backgroundImage!=='none'&&!/svg/.test(c.backgroundImage))return null;const b=rgb(c.backgroundColor);if(x.matches('.cal button')){L.push(rgb(getComputedStyle(x,'::before').backgroundColor))}if(x.classList.contains('on')&&x.closest('.seg')&&x.querySelector('.th')){L.push(rgb(getComputedStyle(x.querySelector('.th')).backgroundColor))}if(b[3])L.push(b);if(b[3]===1)break}let r=[10,11,16,1];while(L.length)r=mix(L.pop(),r);return r},
 test=(e,col,t)=>{const c=getComputedStyle(e);const b=bg(e);if(!b)return;let o=1;for(let x=e;x&&x!==document.body;x=x.parentElement){if(x.disabled)return;o*=+getComputedStyle(x).opacity}const f=rgb(col);R.n++;const k=cr(mix([f[0],f[1],f[2],f[3]*o],b),b);if(k<4.495)R.con.push([Math.round(k*100)/100,t.slice(0,30),e.tagName+'.'+e.className,col,b.map(Math.round).join()])};
 const w=document.createTreeWalker(top,4);let n;while(n=w.nextNode()){const p=n.parentElement,t=n.nodeValue.trim();if(!t||p.closest('script,style,option,title,.srx,.oauth')||!vis(p))continue;test(p,p.closest('svg')?getComputedStyle(p).fill:getComputedStyle(p).color,t)}
 for(const e of top.querySelectorAll('input,textarea,select'))if(vis(e)&&!/checkbox|file|range/.test(e.type)){if(e.value)test(e,getComputedStyle(e).color,e.value);else if(e.placeholder)test(e,getComputedStyle(e,'::placeholder').color,e.placeholder)}
 const O=new Set(old),hex=c=>'#'+c.slice(0,3).map(x=>Math.round(x).toString(16).padStart(2,'0')).join('');
 for(const e of document.body.querySelectorAll('*')){if(e.closest('script,style,.oauth,noscript'))continue;for(const z of [null,'::before','::after']){const c=getComputedStyle(e,z);if(z&&c.content==='none')continue;for(const k of ['color','backgroundColor','borderTopColor','borderBottomColor','borderLeftColor','fill','stroke']){const v=c[k];if(!v||!/^(rgb|color)/.test(v))continue;const r=rgb(v);if(r[3]&&O.has(hex(r)))R.old.push(hex(r)+' '+k+' '+e.tagName+'.'+(e.className.baseVal??e.className))}for(const m of c.boxShadow.match(/rgba?\([^)]*\)/g)||[]){if(O.has(hex(rgb(m))))R.old.push(hex(rgb(m))+' shadow '+e.className)}}}
 R.old=[...new Set(R.old)];const q=(s,k,z)=>[...new Set([...document.querySelectorAll('#app '+s)].map(e=>hex(rgb(getComputedStyle(e,z)[k]))))];
 R.ring=Object.fromEntries([...document.querySelectorAll('#app [data-ring]')].map(e=>[e.dataset.ring,hex(rgb(getComputedStyle(e.querySelector('.dot')).backgroundColor))]));R.bar=Object.fromEntries([...document.querySelectorAll('#app [data-bar]')].map(e=>[e.dataset.bar.split('-').pop(),hex(rgb(getComputedStyle(e).backgroundColor))]));
 R.md={p:q('.mac .p,#app .mleg .p','backgroundColor','::before'),c:q('.mac .c','backgroundColor','::before'),f:q('.mac .fa','backgroundColor','::before')};R.mbar=[...document.querySelectorAll('#app .mbar')].slice(0,3).map(e=>[...e.children].map(x=>hex(rgb(getComputedStyle(x).backgroundColor))).join());
 R.noname=[...document.querySelectorAll('.md')].filter(e=>!(e.parentElement.textContent||'').trim()).length+[...document.querySelectorAll('.mac .p,.mac .c,.mac .fa')].filter(e=>!/[^\d\s.,g]/.test(e.getAttribute('aria-label')||'')).length;
 const S=document.querySelector('#app .steprow');R.step=S&&{c:hex(rgb(getComputedStyle(S.querySelector('.ico')).color)),t:S.innerText.replace(/\s+/g,' ')};const C=document.querySelector('.cup');R.cup=C&&hex(rgb(getComputedStyle(C).color));const L=document.querySelector('#rleft');R.left=L&&{c:hex(rgb(getComputedStyle(L).color)),n:+L.dataset.to};R.txt=document.querySelector('#app').innerText.replace(/\s+/g,' ');
 R.pri=[...document.querySelectorAll('#app .pri')].filter(vis).length;R.goal=!!document.querySelector('.tg0');R.over=(document.querySelector('.ovt')||{}).innerText;R.w=document.querySelector('#scr').scrollWidth-innerWidth;return R}"""
PAL={'blue':222,'cyan':189,'violet':248,'amber':43,'teal':173,'green':151,'red':358}
def vivid(png):
  """share of the screen (in %) for each vivid colour: a saturated pixel belongs to the nearest colour of the palette"""
  im=Image.open(io.BytesIO(png)).convert('RGB');n=im.width*im.height;C=collections.Counter()
  for k,c in im.getcolors(n):
    r,g,b=c
    if max(c)<100 or max(c)-min(c)<70:continue
    h=colorsys.rgb_to_hsv(r/255,g/255,b/255)[0]*360;C[min(PAL,key=lambda p:min(abs(h-PAL[p]),360-abs(h-PAL[p])))]+=k
  return {k:round(v*100/n,3) for k,v in C.most_common() if v*100/n>=.004}
M={'p':'#4d82ff','c':'#35c4dc','f':'#9b8cff'};AM='#f5c451'
srv,url,tmp=serve();n=0
try:
  with sync_playwright() as pw:
    b=pw.chromium.launch();c=b.new_context(viewport={'width':W,'height':H},service_workers='block',device_scale_factor=2 if SH else 1);g=c.new_page();errs=[];g.on('pageerror',lambda e:errs.append(str(e)))
    for r in('**/supabase.js*','**/fonts.g*/**','**/openfoodfacts.org/**'):g.route(r,lambda r:r.abort())
    g.goto(url+'index.html');g.wait_for_function('window.__d');T('first colour of the page',g.evaluate("()=>[document.querySelector('meta[name=theme-color]').content,getComputedStyle(document.body).backgroundColor].join()")=='#0a0b10,rgb(10, 11, 16)')
    if LG!='en':g.evaluate("async l=>{await __d.setLang(l)}",LG)
    if SC!=1:g.evaluate("s=>__d.textScale(s)",SC)
    g.evaluate(DATA);g.add_style_tag(content='.toast{display:none!important}')
    only=opt.get('only')
    for name,pre,go,kind in SCN:
      if only and only not in name:continue
      g.evaluate("([p,s])=>{const d=__d;d.plain();const F=JSON.parse(__full);for(const k in d.S)delete d.S[k];Object.assign(d.S,F);(new Function('S','d',p))(d.S,d);(new Function('d','S',s))(d,d.S)}",[pre,go]);g.wait_for_timeout(1500 if name.startswith('me') else 950)
      png=g.screenshot(path=f"{SH}/{PRE}{name.replace(' ','_')}.png" if SH else None);R=g.evaluate(AUD,OLD);n+=R['n']
      T(name+': contrast',not R['con'],R['con'][:6]);T(name+': no old colours',not R['old'],R['old'][:6]);T(name+': no sideways',R['w']<=0,R['w'])
      if LG=='en' and SC==1 and W==390:
        v=vivid(png);main=[k for k,x in v.items() if x>=.1];print(f'{name:22}',v)
        T(name+': at most 3 vivid colours',len(main)<=3,v)
        # further down: the counted colours of every screenful
        for y in range(1,5):
          if g.evaluate("([y,h])=>{const s=document.querySelector('#scr');if(document.querySelector('#modal:not([hidden]),#fm:not([hidden])')||s.scrollTop+s.clientHeight>=s.scrollHeight-4)return true;s.scrollTo({top:y*h,behavior:'instant'});return false}",[y,H-240]):break
          g.wait_for_timeout(420);v=vivid(g.screenshot(path=f"{SH}/{PRE}{name.replace(' ','_')}_{y}.png" if SH else None));main=[k for k,x in v.items() if x>=.1];T(f'{name}, scrolled {y}: at most 3 vivid colours',len(main)<=3,v)
          if 'teal' in v:T(f'{name}, scrolled {y}: steps are one small mark',v['teal']<.1,v)
        g.evaluate("()=>document.querySelector('#scr').scrollTo({top:0,behavior:'instant'})")
      for k in 'pcf':
        for x in R['md'][k]:T(f'{name}: mark {k}',x==M[k],x)
        if k in R['ring'] and kind!='over':T(f'{name}: ring {k}',R['ring'][k]==M[k],R['ring'])
        if k in R['bar'] and kind!='over':T(f'{name}: bar {k}',R['bar'][k] in (M[k],AM),R['bar'])
      for x in R['mbar']:T(name+': meal bar',x==','.join(M.values()),x)
      T(name+': every colour has a name',R['noname']==0);T(name+': no "0 / n"',not re.search(r'(?<![\d.,])0 ?/ ?\d',R['txt']),R['txt']);T(name+': blue buttons',R['pri']<=(2 if kind in('empty','none') or name.endswith('empty') else 1) or name.startswith(('setup','sign')),R['pri'])
      if name=='today':T('ring blue',R['ring'].get('k')=='#2b66f0',R['ring']);T('steps teal',R['step']['c']=='#2dd4bf' and '6,240' in R['step']['t'] or LG!='en',R['step'])
      if name=='log':T('calorie bar',R['bar'].get('k')=='#2b66f0',R['bar'])
      if name=='today over':T('over: ring amber',R['ring']['k']==AM and R['left']['c']==AM and R['left']['n']>0,[R['ring'],R['left']]);T('over: says it','Over by' in R['txt'] or LG!='en')
      if name=='log over':T('over: bar amber',R['bar']['k']==AM,R['bar']);T('over: how much',bool(R['over'] and re.search(r'\d+ \S+',R['over'])),R['over'])
      if kind=='empty':T(name+': target instead of rings',R['goal'] and not R['ring'] and not R['bar'],[R['goal'],R['ring'],R['bar']])
      if kind=='none':T(name+': offers a target',"No calorie target yet" in R['txt'] or 'calculate your target' in R['txt'] or LG!='en',R['txt']);T(name+': no zeros',not R['ring'] and not re.search(r'(?<![\d.,])0 (g|kcal)',R['txt']))
      if kind=='u18':T(name+': no target',not R['goal'] and not R['ring'] and not R['bar'] and not re.search(r'Target|Daily targets|Goal: |Over by',R['txt']),R['txt'])
      if kind=='u18' and 'empty' in name:T(name+': no zeros',not re.search(r'(?<![\d.,])0 (g|kcal)',R['txt']),R['txt'])
      if name in('today empty',):T(name+': steps teal, no zero',R['step']['c']=='#2dd4bf' and not re.search(r'(^| )0( |$)',R['step']['t']),R['step'])
      if kind=='pr':T('record gold',R['cup']=='#ffc94d',R['cup'])
    # the first food brings the rings, turning from 0; without it the target is back
    if not only:
      g.evaluate("()=>{const d=__d;d.plain();const F=JSON.parse(__full);Object.assign(d.S,F,{plans:[],eat:{}});d.user('client');d.S.log[D(0)]={type:'rest',tb:1,items:[]};d.go('today')}");g.wait_for_timeout(900)
      x=g.evaluate("()=>{const d=__d;d.S.log[D(0)].items.push({meal:'Lunch',food:JSON.parse(__full).log[D(0)].items[0].food,g:300});d.save();d.render();return [!!document.querySelector('.tg0'),document.querySelectorAll('#app [data-ring]').length,document.getAnimations().filter(a=>a.effect.target.closest('[data-ring]')).length]}");T('first food: rings turn in',x[0] is False and x[1]==4 and x[2]>0,x)
      x=g.evaluate("()=>{const d=__d;d.S.log[D(0)].items=[];d.save();d.render();return [!!document.querySelector('.tg0'),document.querySelectorAll('#app [data-ring]').length]}");T('last food removed: target again',x==[True,0],x)
      for f in('privacy.html','terms.html'):
        g.goto(url+f);T(f+': background',g.evaluate("()=>getComputedStyle(document.body).backgroundColor+getComputedStyle(document.documentElement).backgroundColor")=='rgb(10, 11, 16)'*2);R=g.evaluate("()=>[...document.querySelectorAll('body,p,a,h1')].map(e=>getComputedStyle(e).color)");T(f+': text',set(R)<={'rgb(238, 240, 246)','rgb(154, 161, 181)','rgb(138, 176, 255)'},set(R))
      T('manifest','"#0a0b10"' in open(root+'/manifest.json').read() and '#09090b' not in open(root+'/manifest.json').read())
    T('no page errors',not errs,errs[:3]);b.close()
finally:srv.kill();shutil.rmtree(tmp,ignore_errors=True)
print(f'{ok} passed, {bad} failed, {n} texts measured');sys.exit(bad>0)
