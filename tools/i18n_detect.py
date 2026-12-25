# usage: detect.py lang [lang...]  -> prints untranslated strings per language
import shutil,os,subprocess,time,sys,json
from playwright.sync_api import sync_playwright
import os
src=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT=os.environ.get('I18N_PORT','8780');OUT=os.environ.get('I18N_OUT','/tmp/ironbook_i18n_seen.json');tc='/tmp/i18c'+PORT;shutil.rmtree(tc,ignore_errors=True);shutil.copytree(src,tc,ignore=shutil.ignore_patterns('.git'))
s=open(tc+'/index.html').read()
s=s.replace("let undoFn=null;function toast(t,undo){","let undoFn=null;function toast(t,undo){(window.__toasts=window.__toasts||[]).push(t);")
i=s.index("document.addEventListener('click',e=>{if(e.target.id==='modal')")
s=s[:i]+"window.__d={gm:m=>{gateMode=m;gateMail='a@b.lt'},get S(){return S},get W(){return W},A,V,render,go,wInit,today,uid,save,setLang,get TR(){return TR},trText,edNew,edOpen,ownSheet,exPicker,foodPicker,calSheet,stepSheet,cardioModal,fmOpen,startTimer,lazyAll,net:m=>{window.__nv=window.__nv||new Proxy(function(){},{get:(t,k)=>k==='then'?()=>{}:window.__nv,apply:()=>window.__nv});sb=m?window.__nv:null;USER=m?{id:'x',email:'a@b.lt'}:null;S.cloud=m?'x':undefined;ME_READY=true;SY.x={ok:Date.now(),t:m==='send'?0:S._t};syFirst=m==='ask';Object.defineProperty(navigator,'onLine',{configurable:true,get:()=>m!=='off'});NOCON=m==='off'||m==='retry';NOTOK=m==='in';const w=S.weights[0],k=today();S.log[k]=S.log[k]||{items:[]};S.conf=m==='conf'?[{id:'1',k:'weights:'+w.date,v:{...w,kg:99}},{id:'2',k:'profile:age',v:40},{id:'3',k:'log:'+k,v:S.log[k],both:1},{id:'4',k:'steps:'+k,v:5}]:[];netDraw();if(m)netSheet();else closeModal()},whole:()=>{$('#app').innerHTML=noteScreen('Could not load your data','Check your connection and try again. Nothing was deleted.','<button data-a=loadagain>Try again</button>')},dead:()=>deadScreen()};\n"+s[i:]
open(tc+'/index.html','w').write(s)
srv=subprocess.Popen(['python3','-m','http.server',PORT,'-d',tc],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
COLLECT="""()=>{const out=new Set();const vis=e=>{if(!e)return false;const r=e.getClientRects();return r.length>0};
 const w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);let n;while(n=w.nextNode()){const p=n.parentElement;if(!p||p.closest('[data-noi18n],script,style,[hidden]'))continue;const t=n.nodeValue.trim();if(t&&/[A-Za-z]{2}/.test(t))out.add(t)}
 document.querySelectorAll('[placeholder],[aria-label],[title]').forEach(e=>{if(e.closest('[data-noi18n],[hidden]'))return;['placeholder','aria-label','title'].forEach(a=>{const v=e.getAttribute(a);if(v&&/[A-Za-z]{2}/.test(v))out.add(v)})});
 document.querySelectorAll('option').forEach(o=>{if(!o.closest('[data-noi18n]')&&/[A-Za-z]{2}/.test(o.textContent))out.add(o.textContent.trim())});return [...out]}"""
def run(lang,pg):
  seen={}
  def grab(tag):
    pg.evaluate("()=>window.__d&&__d.lazyAll&&__d.lazyAll()")
    for t in pg.evaluate(COLLECT): seen.setdefault(t,tag)
  pg.goto(f'http://localhost:{PORT}/index.html');pg.wait_for_timeout(600)
  pg.evaluate(f"()=>new Promise(r=>__d.setLang('{lang}',r))");pg.wait_for_timeout(600)
  grab('welcome')
  OA="{con:'y',name:'U',age:22,want:'all',goal:'build',rate:.35,gt:1,train:['gym','cardio'],cardio:['Running'],lvl:'exp',prog:'ul',h0:'y',h1:'n',h2:'n',h3:'n',bgd:4,bgm:'45',bge:'home',focus:'str',pain:['k'],dis:['sq'],sex:'m',height:182,weight:80,act:1.38,sport:[{k:'strength',n:3,min:60,i:2,on:true},{k:'run',n:2,min:30,i:1,on:false},{k:'swim',n:1,min:30,i:3,on:true}],meals:4,avoid:['fish'],bfast:[],powder:'no',fav:[]}"
  for st in 'low age want goal rate train cardio lvl con hc days min place focus prog pain dis sex height weight move sport diet meals avoid bfast powder fav name sum'.split():
    for n,more in enumerate({'rate':["{}","{goal:'lose',rate:.3}"],'train':["{}","{want:'log'}","{age:17}"],'sum':["{}","{want:'food',sex:'',height:'',weight:'',act:'',skip:['sex','height','weight','move']}","{lvl:'back',hok:'',goal:'keep',rate:''}","{lvl:'new',hok:'y',goal:'lose',rate:.5}","{want:'train',lvl:'new',h0:'',hno:1}","{want:'log'}","{age:17}","{con:'n',lvl:'new'}"]}.get(st,["{}"])):
      pg.evaluate(f"()=>{{const d=__d;d.S.onb=false;d.wInit();Object.assign(d.W.O,{OA},{more});d.W.step='{st}';d.render()}}");pg.wait_for_timeout(120);grab(f'onb {st} {n}')
  for st,q in (('age',"{age:''}"),('want',"{want:''}"),('height',"{height:'40'}"),('weight',"{weight:'2'}"),('hc',"{h1:''}"),('con',"{con:''}")):
    pg.evaluate(f"()=>{{const d=__d;d.wInit();Object.assign(d.W.O,{OA},{q});d.W.step='{st}';d.render();document.querySelector('#wgo').click()}}");pg.wait_for_timeout(80);grab('error '+st)
  pg.evaluate(f"()=>{{const d=__d;d.wInit();Object.assign(d.W.O,{OA});d.A.onbdone()}}");pg.wait_for_timeout(1900)
  # no target, later questions, Edit goals
  Z="S.targets={train:{kcal:0,p:0,c:0,f:0},rest:{kcal:0,p:0,c:0,f:0}}"
  for js,n in (("p.height=null;"+Z+";d.go('diet','plans')",'no target missing'),("p.height=182;d.go('diet','plans')",'no target calc'),("p.want='train';d.go('diet','plans')",'no target train'),("d.go('more')",'no target Me'),("p.want='all';S.targets=t;p.ageAt='2020-01-01';d.go('today')",'later age'),("p.ageAt=d.today();S.sessions=[{id:'z',date:d.today(),name:'x',ex:[]}];d.go('today')",'later pain'),("S.sessions=[1,2,3].map(i=>({id:'z'+i,date:d.today(),name:'x',ex:[]}));p.later={pain:{d:'2026-01-01',a:'done'}};d.go('today')",'later days'),("p.setAt='2026-01-01';p.later={pain:{d:'2026-01-01',a:'done'},len:{d:'2026-01-01',a:'done'}};d.go('today')",'later hard'),("p.later.hard={d:'2026-01-01',a:'no'};d.go('today')",'later sport'),("S.sessions=[];p.setAt=null;p.later=null;d.A.editgoals()",'edit goals'),("d.W.O=null;d.W.edit=false;d.go('today')",'back')):
    pg.evaluate("()=>{const d=__d,S=d.S,p=S.profile,t=window.__t||(window.__t=S.targets);"+js+"}");pg.wait_for_timeout(900 if n.endswith('Me') else 150);grab(n)
  pg.evaluate("()=>{const d=__d;d.go('today');d.A.start({v:d.S.templates[0].id});d.A.fmexit();d.go('today')}");pg.wait_for_timeout(200);grab('today-active')
  pg.evaluate("()=>{const d=__d;d.S.active=null;d.save()}")
  pg.evaluate("()=>{const d=__d,S=d.S;for(let i=14;i>=1;i--){const x=new Date();x.setDate(x.getDate()-i);S.weights.push({date:x.toISOString().slice(0,10),kg:80+i/10})}d.save();d.go('today')}");pg.wait_for_timeout(300);grab('today')
  steps=[("()=>__d.go('diet','plans')",'plans-empty'),("()=>__d.A.gen()",'plans-built'),("()=>{__d.go('today')}",'today-again'),("()=>{const S=__d.S,t=__d.today();window.__dl=S.log[t];S.log[t]={items:[]};__d.go('today');__d.A.dtask({d:t})}",'day-type'),("()=>{__d.A.mclose();__d.S.log[__d.today()]={type:'rest',tb:1,items:[]};__d.go('today')}",'rest-day'),("()=>{const S=__d.S,t=__d.today();if(window.__dl)S.log[t]=window.__dl;else delete S.log[t];__d.go('today')}",'today-back'),("()=>__d.calSheet()",'calendar'),("()=>{__d.A.mclose&&__d.A.mclose();__d.A.calday({v:__d.today()})}",'daymodal'),("()=>{__d.A.mclose();__d.A.daytoday();__d.A.daygo({v:'-1'})}",'past-day'),("()=>__d.stepSheet()",'past-steps'),("()=>{__d.A.mclose();__d.A.daytoday()}",'day-back'),("()=>__d.stepSheet()",'steps'),("()=>__d.cardioModal(__d.today())",'cardio'),
   ("()=>{__d.A.addfood({})}",'addfood'),("()=>{__d.A.mpick({v:'banana'})}",'addfood-tray'),("()=>{__d.A.pickplan({v:'train',m:'useplan'})}",'pickplan'),
   ("()=>{const d=__d;d.A.mclose&&d.A.mclose();d.S.log[d.today()]={items:[]};d.A.useplan({v:d.S.plans[0].id});d.go('today')}",'today-logged'),("()=>{__d.A.cdsave&&(document.body.insertAdjacentHTML('beforeend','<input id=cdm value=30>'),__d.A.cdsave({d:__d.today()}))}",'cardio-saved'),
   ("()=>__d.go('train','workout')",'train'),("()=>__d.ownSheet()",'own-plan'),("()=>{__d.A.mclose();__d.edNew()}",'new-workout'),("()=>{__d.A.mclose();const t=__d.S.templates[0];t.ex[1].ss=true;t.ex[3].ss=true;__d.edOpen(t.id)}",'editor'),("()=>{__d.A.edswap({j:1})}",'replace-ex'),("()=>{__d.A.mclose();__d.A.mclose();__d.go('train','history')}",'history'),("()=>__d.go('train','progress')",'progress'),("()=>__d.go('train','program')",'program'),
   ("()=>{__d.go('train','workout');__d.A.start({v:__d.S.templates[0].id})}",'focus'),("()=>{__d.A.fmsets({v:'0-0'})}",'focus-sets'),("()=>{const b=document.querySelector('.fmpr .fmdel');b&&b.click()}",'focus-set-removed'),("()=>{__d.A.undo();__d.A.mclose()}",'focus-undo'),("()=>{__d.A.fmdone()}",'focus-rest'),("()=>{__d.S.active.ex.length&&__d.A.fmskip()}",'focus-skip'),("()=>{__d.A.fmexit()}",'workout-list'),("()=>{__d.exPicker(()=>{})}",'expicker'),("()=>{__d.A.mxpick({v:'Plank'})}",'expicker-tray'),
   ("()=>{__d.A.mclose();__d.A.tstart()}",'timer'),("()=>{__d.A.thide()}",'timer-bar'),("()=>{__d.A.tskip();__d.S.active.ex.forEach(e=>e.sets.forEach(x=>{x.w=x.w||'40';x.r=x.r||'8'}));__d.A.finish()}",'finished'),("()=>__d.go('train','history')",'history2'),("()=>__d.go('train','progress')",'progress2'),("()=>{const S=__d.S,s=JSON.parse(JSON.stringify(S.sessions[0]));s.id='unf';s.date='2026-01-05';s.ex[0].sets[0].r='';S.open=[s];__d.go('train','history');__d.A.hist({v:'unf'})}",'history-unfinished'),("()=>__d.A.calday({v:'2026-01-05'})",'day-unfinished'),("()=>{__d.S.open=[];__d.A.daytoday()}",'day-back2'),
   ("()=>__d.go('diet','plans')",'diet-plans'),("()=>{const b=document.querySelector('[data-a=openplan]');b&&b.click()}",'plan-open'),("()=>{const b=document.querySelector('[data-a=shop]');b&&b.click()}",'shop'),("()=>{__d.A.mclose();const b=document.querySelector('[data-a=foodpref]');b&&b.click()}",'foodpref'),
   ("()=>{__d.A.mclose();__d.go('diet','log')}",'diet-log'),("()=>__d.go('diet','foods')",'diet-foods'),("()=>__d.go('body')",'body'),("()=>__d.A.actpick()",'act-sheet'),("()=>__d.A.aqnext()",'act-missing'),("()=>__d.A.amstart({k:'run'})",'act-compare'),("()=>{const d=__d;d.A.closem();window.__p=JSON.stringify(d.S.profile);d.S.profile.am=null;d.go('diet','plans')}",'act-card'),("()=>{const d=__d;d.S.profile=JSON.parse(window.__p);d.go('body')}",'act-closed'),("()=>{window.__w=__d.S.weights;__d.S.weights=[];__d.go('body');__d.A.addw()}",'body-empty'),("()=>{__d.S.weights=window.__w;__d.go('body')}",'body2'),("()=>__d.go('more')",'me'),("()=>{const b=document.createElement('button');b.dataset.a='reset';b.textContent=__d.trText('Reset this profile');__d.A.reset({},b)}",'reset'),("()=>{__d.net('off');__d.A.mclose();let t=document.querySelector('#imp');if(!t){t=document.createElement('textarea');t.id='imp';t.hidden=true;document.body.append(t)}const p=JSON.parse(JSON.stringify(__d.S));p.cloud='x';t.value=JSON.stringify({cur:'a',p:{a:p}});__d.A.import()}",'restore-own'),("()=>{__d.net('off');__d.A.mclose();let t=document.querySelector('#imp');if(!t){t=document.createElement('textarea');t.id='imp';t.hidden=true;document.body.append(t)}const p=JSON.parse(JSON.stringify(__d.S));p.cloud='x';t.value=JSON.stringify({cur:'a',p:{a:p},acc:{id:'x',email:'a@b.lt',at:'2026-12-01'}});__d.A.import()}",'restore-own-dated'),("()=>{__d.net('off');__d.A.mclose();let t=document.querySelector('#imp');if(!t){t=document.createElement('textarea');t.id='imp';t.hidden=true;document.body.append(t)}const p=JSON.parse(JSON.stringify(__d.S));p.cloud='y';p.name='Ona';t.value=JSON.stringify({cur:'a',p:{a:p}});__d.A.import()}",'restore-other'),("()=>{__d.net('off');__d.A.mclose();let t=document.querySelector('#imp');if(!t){t=document.createElement('textarea');t.id='imp';t.hidden=true;document.body.append(t)}const p=JSON.parse(JSON.stringify(__d.S));delete p.cloud;t.value=JSON.stringify({cur:'a',p:{a:p}});__d.A.import()}",'restore-unknown'),("()=>{__d.A.mclose();__d.net('');__d.go('more')}",'me-again'),("()=>{__d.A.editgoals()}",'editgoals'),
   ("()=>{const d=__d;d.W.O=null;d.W.edit=false;d.S.profile.age=17;d.save();d.go('today')}",'u18-today'),("()=>__d.go('diet','plans')",'u18-plans'),("()=>__d.go('diet','log')",'u18-log'),("()=>__d.go('train','program')",'u18-program'),("()=>__d.go('more')",'u18-me'),("()=>__d.A.editgoals()",'u18-edit'),("()=>{__d.A.mclose();__d.W.O=null;__d.W.edit=false;__d.A.bgopen()}",'u18-beginner'),
   ("()=>{const d=__d;d.A.mclose();d.S.profile.age=15;d.go('more')}",'age-low'),("()=>{const d=__d;d.S.profile.age=null;d.go('train','program')}",'age-none'),("()=>{const d=__d;d.S.profile.age=18;d.go('more')}",'age-18'),("()=>{const d=__d;d.wInit(true);d.W.step='sum';d.render()}",'age-18-confirm'),("()=>{const d=__d;d.W.O=null;d.W.edit=false;d.S.profile.u18=0;d.S.profile.age=22;d.save();d.go('today')}",'age-back')]
  for js,tag in steps:
    try: pg.evaluate(js);pg.wait_for_timeout(250);pg.evaluate("document.querySelectorAll('[hidden]').forEach(e=>{if(e.id&&['gpref','bld','wdx','pgl'].includes(e.id))e.hidden=false})");grab(tag)
    except Exception as e: print('step fail',tag,str(e)[:120],file=sys.stderr)
  for m in ('off','retry','in','conf','ask','send'):
    try: pg.evaluate("m=>__d.net(m)",m);pg.wait_for_timeout(250);grab('net-'+m)
    except Exception as e: print('step fail net',m,str(e)[:200],file=sys.stderr)
  for m in ('off','retry','in','conf','ask','send','ok'):# the account and the backup card in Me
    pg.evaluate("m=>{__d.net(m);__d.A.mclose();__d.go('more')}",m);pg.wait_for_timeout(900);grab('me-'+m)
  pg.evaluate("()=>{__d.net('');__d.whole()}");pg.wait_for_timeout(100);grab('no-data');pg.evaluate("()=>__d.dead()");pg.wait_for_timeout(100);grab('damaged')
  for x in ('No connection. Try again when you are online.','Signed out. Changes that are not synced yet stay hidden on this phone until you sign in again.'):
    pg.evaluate("t=>{document.getElementById('app').innerHTML='<p>'+t+'</p>'}",x);pg.wait_for_timeout(60);grab('message')
  try:
    for m in ('fp','fs','cf','up','in'):
      pg.evaluate("m=>{__d.gm(m);document.getElementById('app').innerHTML=__d.V.gate();const g=document.getElementById('goff');if(g)g.hidden=false}",m);pg.wait_for_timeout(60);grab('gate-'+m)
    pg.evaluate("()=>document.querySelector('.eye').click()");grab('gate-eye')
  except Exception as e: print('gate fail',e,file=sys.stderr)
  for t in pg.evaluate("window.__toasts||[]"): seen.setdefault('TOAST:'+t,'toast')
  return seen
res={}
try:
 with sync_playwright() as p:
  b=p.chromium.launch()
  for lang in sys.argv[1:]:
    ctx=b.new_context(viewport={'width':390,'height':844});pg=ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.route('**/supabase.js*',lambda r:r.abort());pg.route('**/fonts.googleapis.com/**',lambda r:r.abort());pg.route('**/openfoodfacts.org/**',lambda r:r.abort())
    res[lang]={'seen':run(lang,pg),'errs':errs};ctx.close()
finally: srv.kill()
json.dump(res,open(OUT,'w'),ensure_ascii=False,indent=0)
