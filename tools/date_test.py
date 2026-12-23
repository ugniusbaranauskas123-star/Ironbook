"""The open day of Today and the food log: one day for both, days ahead only for planning, "I ate this", the calendar.
Runs the real page and the real supabase.js against the made-up server of workout_test.py (no real account, no real network).
Usage: python3 tools/date_test.py <folder of the version before (v94)>
Needs: pip install playwright && python3 -m playwright install chromium, openssl"""
import sys,os
here=os.path.dirname(os.path.abspath(__file__));src=open(here+'/workout_test.py').read();src=src[:src.index('\nsrv=[]\ntry:')]
X="day,dayTarget,onTarget,measureTDEE,clientSummary,coachDetail,withS,newDay,wkStart,shiftD,eaten,planned,dSay,get tab(){return tab},get RET(){return RET},"
assert src.count('window.__d={get S')==1;exec(compile(src.replace('window.__d={get S','window.__d={'+X+'get S'),'workout_test','exec'))
OLDHOOK=HOOK.replace(X,'')
def at(p,iso,reload=True):# the phone's clock
  p.p.evaluate("s=>{const r=Date.now()-window.__shift;window.__shift=new Date(s).getTime()-r;localStorage.setItem('t.shift',window.__shift)}",iso)
  if reload:p.reload()
W=lambda p,ms=350:p.p.wait_for_timeout(ms)
day=lambda p:p.js("return d.day()")
HEAD="()=>{const e=document.querySelector('#app>:not(.sk) .dayn .dnb');return e?[e.querySelector('b').textContent,e.querySelector('.dnd').textContent]:null}"
head=lambda p:p.p.evaluate(HEAD)
tap=lambda p,s:(p.p.click('#app>:not(.sk) '+s),W(p))
def tab(p,v,k=None):
  p.p.evaluate("()=>document.querySelectorAll('.toast').forEach(t=>t.remove())");p.p.click(f'nav [data-v={v}]');W(p,250)
  if k:p.p.click(f'.seg [data-k={v}][data-v={k}]');W(p,250)
LOG="return (S.log[a]||{items:[]}).items.map(x=>[x.food,x.g,x.pl||0])"
def add(p,g,food='banana'):# through the real form
  tap(p,'[data-a=addfood]');W(p,500);p.p.fill('#mq',food);W(p,120);p.p.click('#mloc [data-a=mpick]');W(p,100);p.p.click('.tg');W(p,120);p.p.fill('.tg',str(g))
save=lambda p:(p.p.click('#mokb'),W(p,400))
AE="()=>{const e=document.activeElement;return e.dataset.v||e.dataset.a||e.tagName}"
def lang(p,l):p.p.evaluate("l=>new Promise(r=>__d.setLang(l,r))",l);W(p,250)
def main(b,new,oldu):
  p=fresh(b,new);at(p,'2026-12-31T12:00');J=p.js
  # ---- names, borders of the year and the month, limits
  T('starts at today',day(p)=='2026-12-31' and head(p)==['Today','Thursday, December 31, 2026'],head(p))
  for n,want,h in((1,'2027-01-01','Tomorrow'),(1,'2027-01-02','Saturday')):tap(p,'[data-a=daygo][data-v="1"]');T('forward to '+want,day(p)==want and head(p)[0]==h and '2027' in head(p)[1],head(p))
  T('"Back to today" on another day',p.p.locator('[data-a=daytoday]').count()==1);tap(p,'[data-a=daytoday]');T('… goes back and disappears',day(p)=='2026-12-31' and p.p.locator('[data-a=daytoday]').count()==0)
  tap(p,'[data-a=daygo][data-v="-1"]');T('yesterday',head(p)==['Yesterday','Wednesday, December 30, 2026'],head(p))
  for d,k,want in(('2028-03-01',-1,'2028-02-29'),('2027-02-28',1,'2027-03-01'),('2027-01-01',-1,'2026-12-31'),('2027-03-28',1,'2027-03-29'),('2027-03-28',-1,'2027-03-27'),('2026-10-25',1,'2026-10-26'),('2026-10-25',-1,'2026-10-24')):T(f'{d} {k:+d}',J("return d.shiftD(a[0],a[1])",[d,k])==want)
  # ---- one day for both screens
  p.p.click('nav [data-v=today]');tap(p,'[data-a=daygo][data-v="-1"]');tab(p,'diet','log');T('Diet shows the day of Today',day(p)=='2026-12-29' and head(p)[0]=='Tuesday',head(p));T('no native date field on Diet',p.p.locator('#app input[type=date]').count()==0)
  tap(p,'[data-a=daygo][data-v="1"]');tab(p,'train');tab(p,'today');T('the day survives other tabs',day(p)=='2026-12-30' and head(p)[0]=='Yesterday',head(p));p.reload();T('a new start: today',day(p)=='2026-12-31')
  for t in('today','diet'):T(t+': same component',(tab(p,t,'log' if t=='diet' else None),p.p.evaluate("()=>[...document.querySelectorAll('.dayn button')].filter(x=>x.dataset.a!='calsheet').every(x=>x.offsetWidth>=44&&x.offsetHeight>=44)&&document.querySelectorAll('.dayn').length===1"))[1])
  # ---- a day ahead: only looking and planning
  tab(p,'today');tap(p,'[data-a=daygo][data-v="1"]');a=p.p.evaluate("()=>[...document.querySelectorAll('#app [data-a]')].map(x=>x.dataset.a)")
  T('a day ahead offers no workout, steps, cardio, weight',not set(a)&{'start','dayresume','dayfin','stepsheet','cardio','qw','ateit'} and 'addfood' in a,a)
  J("A.start({v:S.templates[0].id,d:'2027-01-01'})");T('a workout started from there belongs to the real day',J("return S.active.date")=='2026-12-31');J("S.active=null;A.fmexit();A.mclose();d.save()");tab(p,'today')
  J("A.stepsheet({d:'2027-01-01'})");W(p,650);p.p.fill('#qs','5000');p.p.click('#modal [data-a=qs]');W(p,100);T('steps ahead refused',J("return !S.steps['2027-01-01']&&!document.querySelector('#modal').hidden"));J("A.mclose()")
  J("A.cardio({d:'2027-01-01',v:'Running'})");W(p,600);p.p.fill('#cdm','30');p.p.click('[data-a=cdsave]');W(p,100);T('cardio ahead refused',J("return S.sessions.length===0"));J("A.mclose()")
  tab(p,'body');p.p.evaluate("()=>{document.querySelector('#wk').value='70';document.querySelector('#wd').value='2027-01-05'}");J("A.addw()");T('weight ahead refused',J("return S.weights.every(w=>w.date<=d.today())"))
  # ---- planning: food on a day ahead is planned, on today eaten
  tab(p,'today');T('still tomorrow',day(p)=='2027-01-01',day(p));add(p,100);T('the form says for which day',p.p.inner_text('#mday')=='Planned · Friday, January 1, 2027',p.p.inner_text('#mday'));save(p);L=J(LOG,'2027-01-01');T('added ahead = planned',[x[1:] for x in L]==[[100,1]],L);f=L[0][0]
  tab(p,'diet','log');T('the food log ahead: Planned, no "I ate this"','Planned' in p.p.inner_text('#app') and p.p.locator('[data-a=ateit]').count()==0 and p.p.locator('[data-a=mvfood]').count()==1)
  J("A.ateit({d:'2027-01-01',i:0})");T('"I ate this" ahead refused',J(LOG,'2027-01-01')[0][2]==1)
  tap(p,'[data-a=daytoday]');add(p,150);save(p);T('added today = eaten',[x[1:] for x in J(LOG,'2026-12-31')]==[[150,0]]);T('… to 30 December too',(tap(p,'[data-a=daygo][data-v="-1"]'),add(p,120),save(p),[x[1:] for x in J(LOG,'2026-12-30')]==[[120,0]])[3])
  # the whole plan on a day ahead: beside what is there, with Undo
  J("S.plans=[{id:'p1',name:'P',type:'rest',meals:[{name:'Lunch',items:[{food:a,g:200},{food:a,g:50}]}]}];d.save()",f);tap(p,'[data-a=daytoday]');tap(p,'[data-a=daygo][data-v="1"]');tap(p,'[data-a=pickplan]');W(p,600);T('plan ahead, food already planned: asks first',J("return !S.eat||!Object.values(S.eat).some(r=>r.d==='2027-01-01')") and p.p.locator('#modal [data-a=lygo]').count()==1 and p.p.locator('#modal [data-a=lyeat]').count()==0);p.p.click('#modal [data-a=lygo]');W(p);T('plan ahead: planned meals beside it, nothing replaced',[x[1:] for x in J(LOG,'2027-01-01')]==[[100,1]] and J("return Object.values(S.eat).filter(r=>r.d==='2027-01-01'&&!r.del).flatMap(r=>r.f.map(f=>f[2])).join()")=='200,50',J("return S.eat"));p.p.click('.toast [data-a=undo]');W(p);T('… Undo',[x[1:] for x in J(LOG,'2027-01-01')]==[[100,1]] and J("return !Object.values(S.eat).some(r=>r.d==='2027-01-01'&&!r.del)"))
  tap(p,'[data-a=dellog]');W(p);T('planned item deleted',J(LOG,'2027-01-01')==[]);p.p.click('.toast [data-a=undo]');W(p);T('… Undo',len(J(LOG,'2027-01-01'))==1)
  tap(p,'[data-a=mvfood]');W(p,600);p.p.click('#calbox [data-v="2027-01-04"]');W(p);T('planned item moved',J(LOG,'2027-01-01')==[] and [x[1:] for x in J(LOG,'2027-01-04')]==[[100,1]] and day(p)=='2027-01-01',(J(LOG,'2027-01-04'),day(p)));p.p.click('.toast [data-a=undo]');W(p);T('… Undo',len(J(LOG,'2027-01-01'))==1 and J(LOG,'2027-01-04')==[])
  J("S.log['2027-01-03']={type:null,items:[{food:a,g:80,meal:'Lunch'}]};d.save()",f);T('food an older version saved ahead: not counted, and it can be moved',J("return d.eaten('2027-01-03').length===0&&d.planned('2027-01-03').length===1"));J("delete S.log['2027-01-03'];d.save()")
  # ---- planned is never counted
  SUM="const T=d.today();return [d.measureTDEE(),d.onTarget(T),d.onTarget(d.shiftD(T,-1)),d.clientSummary({data:S}).tot,(()=>{const e=document.createElement('div');e.innerHTML=d.coachDetail({id:'c',data:S,name:'c'});return e.querySelector('table').textContent})()]"
  J("const T=d.today();for(let i=1;i<=20;i++){S.log[d.shiftD(T,-i)]={type:null,items:[{food:a,g:2400,meal:'Lunch'}]}}S.weights=[0,5,10,15,20].map(i=>({date:d.shiftD(T,-i),kg:80}));d.save()",f);was=J(SUM);T('… there is something to count',was[0].get('ok') or was[0].get('logged')==20,was[0])
  J("const T=d.today();for(let i=0;i<=20;i++)S.log[d.shiftD(T,-i)].items.push({food:a,g:999,meal:'Dinner',pl:1});for(let i=1;i<9;i++)S.log[d.shiftD(T,i)]={type:null,items:[{food:a,g:2600,meal:'Lunch',pl:1},{food:a,g:2600,meal:'Lunch'}]};d.save()",f);now=J(SUM);T('maintenance, calendar, coach: the same with planned food',now==was,(was,now))
  T('coach: only planned = nothing logged',J("const k=d.today(),o=S.log[k];S.log[k]={type:null,items:[{food:a,g:100,meal:'Lunch',pl:1}]};const r=d.clientSummary({data:S}).tot;S.log[k]=o;return r",f) is None)
  tab(p,'today');tap(p,'[data-a=daytoday]');x=p.p.inner_text('#app');T('Today: planned beside eaten, ring counts eaten','Planned' in x and f'Eaten {J("return Math.round(d.clientSummary({data:S}).tot.kcal)")} kcal' in x,x[:400])
  tap(p,'[data-a=daygo][data-v="1"]');T('no rings on a day ahead',p.p.locator('.rings [data-ring]').count()==0)
  p.js("A.calsheet()");W(p,600);T('calendar: no green line ahead',p.p.locator('#calbox .fut i.n').count()==0);J("A.mclose()");W(p,250)
  # ---- midnight
  p=fresh(b,new);J=p.js;at(p,'2026-12-31T23:58');
  J("S.log['2027-01-01']={type:null,items:[{food:'x',g:100,meal:'Lunch',pl:1}]};S.custom=[{id:'x',name:'Banana test',kcal:100,p:1,c:20,f:1}];d.save();d.render()");tab(p,'diet','log');add(p,70,'Banana test')
  at(p,'2027-01-01T00:02',False);J("d.newDay()");T('a form open at midnight: nothing moves under it','December 31, 2026' in p.p.inner_text('#mday') and p.p.locator('.tg').count()==1);save(p);T('… and it saves to its own day',[x[1:] for x in J(LOG,'2026-12-31')]==[[70,0]] and len(J(LOG,'2027-01-01'))==1,(J(LOG,'2026-12-31'),J(LOG,'2027-01-01')))
  J("d.newDay()");W(p);T('then "today" follows',day(p)=='2027-01-01' and head(p)==['Today','Friday, January 1, 2027'],head(p));T('planned stays planned when the day comes',J(LOG,'2027-01-01')[0][2]==1 and J("return d.eaten('2027-01-01').length")==0)
  tap(p,'[data-a=ateit]');T('"I ate this"',J(LOG,'2027-01-01')==[['x',100,0]] and J("return d.eaten('2027-01-01').length")==1);J("A.ateit({d:'2027-01-01',i:0})");T('… a second tap does nothing',len(J(LOG,'2027-01-01'))==1);p.p.click('.toast [data-a=undo]');W(p);T('… Undo: planned again',J(LOG,'2027-01-01')==[['x',100,1]])
  tap(p,'[data-a=daygo][data-v="-1"]');at(p,'2027-01-02T00:01',False);J("d.newDay()");W(p);T('an earlier day stays over midnight',day(p)=='2026-12-31' and head(p)[0]=='Thursday',head(p))
  tap(p,'[data-a=daytoday]');tap(p,'[data-a=daygo][data-v="1"]');at(p,'2027-01-03T00:01',False);J("d.newDay()");W(p);T('the planned day became today',day(p)=='2027-01-03' and head(p)[0]=='Today');at(p,'2027-01-04T00:01',False);J("d.newDay()");W(p);T('… and follows from then on',day(p)=='2027-01-04')
  tab(p,'today');at(p,'2027-01-04T23:59',False);J("A.stepsheet({d:d.day()})");W(p,650);at(p,'2027-01-05T00:01',False);p.p.fill('#qs','7000');p.p.click('#modal [data-a=qs]');W(p);T('steps opened before midnight: their own day',J("return [S.steps['2027-01-04'],S.steps['2027-01-05']||0]")==[7000,0])
  J("d.newDay()");W(p);p.p.fill('#qw','81');at(p,'2027-01-06T00:01',False);J("d.newDay()");p.p.click('[data-a=qw]');W(p);T('weight typed before midnight: its own day',J("return S.weights.some(w=>w.date==='2027-01-05'&&w.kg===81)&&!S.weights.some(w=>w.date==='2027-01-06')"))
  T('no errors',not p.errs,p.errs)
  # "Use today" on a meal plan is always the real today, whichever day is open
  for v,nm in(('-1','yesterday'),('1','tomorrow')):
    p=fresh(b,new);J=p.js;at(p,'2026-12-23T12:00');J("const y={id:'y1',food:'oats',g:77,meal:'Lunch'};S.log={'2026-12-22':{items:[y]}};S.plans=[{id:'p1',name:'P',type:'rest',meals:[{name:'Lunch',items:[{food:'oats',g:200}]}]}];d.save();A.daygo({v:a})",v);W(p);J("d.go('diet','plans')");W(p);J("A.useplan({v:'p1'})");W(p)
    T('Use today with '+nm+' open: only today changes',J("return JSON.stringify([S.log['2026-12-22'].items.map(x=>x.g),((S.log['2026-12-23']||{}).items||[]).map(x=>[x.g,!!x.pl]),((S.log['2026-12-24']||{}).items||[]).length])")=='[[77],[],0]' and J("return JSON.stringify(Object.values(S.eat).filter(r=>!r.del).map(r=>[r.d,r.f[0][2]]))")=='[["2026-12-23",200]]',J("return S.eat"))
  # days when the clock changes: the arrows and the coach's week have every day once
  for iso in('2027-03-29T00:30','2026-10-26T00:30'):
    p=fresh(b,new);at(p,iso);t=p.js("const e=document.createElement('div');e.innerHTML=d.coachDetail({id:'c',data:{...S,log:{...S.log,[d.today()]:{items:[{meal:'Lunch',food:'banana',g:100}]}}},name:'c'});return [...e.querySelectorAll('tbody tr')].map(r=>r.cells[0].textContent)");T('clock change '+iso[:10]+': 7 different days',len(set(t))==7,t)
    s=[];[(tap(p,'[data-a=daygo][data-v="-1"]'),s.append(day(p))) for _ in range(3)];T('… arrows',s==[str(datetime.date.fromisoformat(iso[:10])-datetime.timedelta(days=i)) for i in(1,2,3)],s)
  # fast taps
  p=fresh(b,new);at(p,'2026-12-23T12:00');p.p.evaluate("()=>{for(let i=0;i<5;i++)document.querySelector('.dayn [data-v=\"-1\"]').click()}");W(p,500);T('five fast taps = five days',day(p)=='2026-12-18' and head(p)[0]=='Friday',head(p))
  # ---- calendar: keyboard, focus, names
  p=fresh(b,new);J=p.js;at(p,'2026-12-23T12:00');K=p.p.keyboard;p.p.focus('.dnb');K.press('Enter');W(p,650);T('opens on the open day, focus there',p.p.evaluate(AE)=='2026-12-23')
  T('today = ring and aria-current, selected = filled',p.p.evaluate("()=>{const t=document.querySelector('#calbox .td');return t.classList.contains('sel')&&t.getAttribute('aria-current')==='date'&&t.parentElement.getAttribute('aria-selected')==='true'&&document.querySelectorAll('#calbox .sel').length===1}"))
  T('a day has its full name',p.p.get_attribute('#calbox .td','aria-label').startswith('Today, Wednesday, December 23, 2026'),p.p.get_attribute('#calbox .td','aria-label'))
  T('three lines and the legend',p.p.locator('#calbox .td .ln i').count()==3 and p.p.locator('.legend span').count()==3);T('month arrows 44x44, day = the whole column',p.p.evaluate("()=>[...document.querySelectorAll('.calh button')].every(x=>x.offsetWidth>=44&&x.offsetHeight>=44)&&[...document.querySelectorAll('#calbox [data-a=calday]')].every(x=>x.offsetWidth===x.parentElement.offsetWidth&&x.offsetHeight>=44)&&Math.abs(document.querySelector('.cw').clientWidth-7*document.querySelector('#calbox [data-a=calday]').offsetWidth)<8"))
  for k,want in(('ArrowRight','2026-12-24'),('ArrowLeft','2026-12-23'),('ArrowDown','2026-12-30'),('ArrowDown','2027-01-06'),('ArrowUp','2026-12-30'),('PageDown','2027-01-30'),('PageDown','2027-02-28'),('PageUp','2027-01-28')):K.press(k);T(f'{k} -> {want}',p.p.evaluate(AE)==want,p.p.evaluate(AE))
  ws=J("return d.wkStart()");K.press('Home');x=p.p.evaluate(AE);K.press('End');y=p.p.evaluate(AE);wd=lambda s:(datetime.date.fromisoformat(s).weekday()+1)%7;T('Home / End = the week',wd(x)==ws and wd(y)==(ws+6)%7 and x<='2027-01-28'<=y,(x,y,ws))
  seen=set()
  for i in range(8):K.press('Tab');seen.add(p.p.evaluate("()=>!!document.activeElement.closest('#modal')"))
  T('Tab stays in the sheet',seen=={True});K.press('Shift+Tab');T('… also backwards',p.p.evaluate("()=>!!document.activeElement.closest('#modal')"));T('one stop for all days',p.p.locator('#calbox [data-a=calday][tabindex="0"]').count()==1)
  K.press('Escape');W(p,250);T('Esc closes, focus is back, the day is the same',p.p.locator('#modal').is_hidden() and p.p.evaluate(AE)=='calsheet' and day(p)=='2026-12-23',p.p.evaluate(AE))
  K.press('Enter');W(p,650);K.press('ArrowRight');K.press('ArrowRight');K.press('Enter');W(p,500);T('Enter opens the day, focus on the header',day(p)=='2026-12-25' and p.p.evaluate(AE)=='calsheet',(day(p),p.p.evaluate(AE)));T('the new day is announced',p.p.inner_text('#live')=='Friday, December 25, 2026' and p.p.get_attribute('#live','aria-live')=='polite',p.p.inner_text('#live'))
  p.p.focus('.dayn [data-v="1"]');K.press('Enter');W(p,400);K.press('Enter');W(p,400);T('the arrow keeps the focus',day(p)=='2026-12-27' and p.p.evaluate(AE)=='1');T('arrows say their date','December 28, 2026' in p.p.get_attribute('.dayn [data-v="1"]','aria-label') and 'December 26, 2026' in p.p.get_attribute('.dayn [data-v="-1"]','aria-label'))
  p.p.click('.dnb');W(p,600);p.p.click('.calh [data-v="1"]');W(p,100);T('month arrow: name, announced',p.p.inner_text('#calt')=='January 2027'==p.p.inner_text('#live'),p.p.inner_text('#calt'));J("A.mclose()")
  # first day of the week; no weekInfo = Monday
  for l,want in(('lt',1),('ar',6),('en',0),('de',1)):lang(p,l);T('week starts '+l,J("return d.wkStart()")==want,J("return d.wkStart()"))
  T('no weekInfo: Monday',J("const I=Intl.Locale.prototype,o=I.getWeekInfo,q=Object.getOwnPropertyDescriptor(I,'weekInfo');delete I.getWeekInfo;delete I.weekInfo;const r=d.wkStart();if(o)I.getWeekInfo=o;if(q)Object.defineProperty(I,'weekInfo',q);return r")==1)
  # ---- right to left
  for l in('ar','fa'):
    lang(p,l);tab(p,'today');tap(p,'[data-a=daytoday]') if p.p.locator('[data-a=daytoday]').count() else 0;r=p.p.evaluate("()=>{const q=s=>document.querySelector('.dayn '+s);return [q('[data-v=\"-1\"]').getBoundingClientRect().left>q('[data-v=\"1\"]').getBoundingClientRect().left,getComputedStyle(q('[data-v=\"1\"] .ico')).transform]}");T(l+': arrows mirrored',r[0] and r[1].startswith('matrix(-1'),r)
    T(l+': Latin digits, Gregorian year','2026' in head(p)[1],head(p));p.p.focus('.dnb');K.press('Enter');W(p,650);K.press('ArrowLeft');T(l+': left arrow = the next day',p.p.evaluate(AE)=='2026-12-24',p.p.evaluate(AE));K.press('Escape');W(p,250)
  T('calendar: no errors',not p.errs,p.errs)
  # ---- the smallest phone with the largest text
  alone();row(UA_);p=Phone(b,new,UA_,data(UA_),w=320,h=568);at(p,'2026-12-23T12:00');p.js("S.custom=[{id:'x',name:'Banana test',kcal:100,p:1,c:20,f:1}];S.log[d.shiftD(d.today(),1)]={type:null,items:[{food:'x',g:100,meal:'Breakfast',pl:1}]};S.log[d.today()]={type:null,items:[{food:'x',g:100,meal:'Breakfast',pl:1},{food:'x',g:200,meal:'Breakfast'}]};d.save()")
  CUT="()=>[...document.querySelectorAll('#app>:not(.sk) *,#modal:not([hidden]) *')].filter(e=>{if(!e.getClientRects().length||e.closest('.srx,.arc,.rr,svg,nav'))return false;const r=e.getBoundingClientRect();return r.right>innerWidth+1||r.left<-1||(e.children.length===0&&e.textContent.trim()&&e.scrollWidth>e.clientWidth+1&&getComputedStyle(e).display!=='inline')}).map(e=>e.tagName+'.'+e.className+' '+e.textContent.slice(0,30))"
  for l in('en','lt','de','hu','ru','el','ar'):
    lang(p,l);p.p.evaluate("()=>__d.textScale(1.3)");p.js("d.render()");W(p,150)
    for t in('today','diet'):
      tab(p,t,'log' if t=='diet' else None)
      for v in(0,1):
        if v:tap(p,'[data-a=daygo][data-v="1"]')
        c=p.p.evaluate(CUT);T(f'320 px, 130 %, {l}, {t}, +{v}: nothing cut',not c,c)
      tap(p,'[data-a=daytoday]')
    p.p.click('.dnb');W(p,600);c=p.p.evaluate(CUT);T(f'320 px, 130 %, {l}: calendar',not c,c);p.js("A.mclose()");W(p,250)
  # ---- two phones
  def two(ua,ub):
    alone();row(UA_);A=Phone(b,ua,UA_,data(UA_));at(A,'2026-12-23T12:00');A.js("S.custom=[{id:'x',name:'Banana test',kcal:100,p:1,c:20,f:1}];S.log['2026-12-24']={type:null,items:[{food:'x',g:100,meal:'Lunch',pl:1},{food:'x',g:200,meal:'Dinner',pl:1}]};S.log['2026-12-23']={type:null,items:[{food:'x',g:50,meal:'Lunch',pl:1}]};d.save()");A.synced();B=Phone(b,ub,UA_);at(B,'2026-12-23T12:00');B.synced();return A,B
  srt=lambda p,k:sorted(p.js(LOG,k))
  A,B=two(new,oldu);T('v94 phone: planned items arrive whole',srt(B,'2026-12-24')==[['x',100,1],['x',200,1]],srt(B,'2026-12-24'))
  B.js("S.log['2026-12-24'].items[0].g=120;S.log['2026-12-24'].items.push({food:'x',g:10,meal:'Snack'});d.save()");T('v94 phone changes the day and syncs',B.synced());B.reload();A.synced();T('… nothing lost, planned is still planned',srt(A,'2026-12-24')==[['x',10,0],['x',120,1],['x',200,1]] and srt(A,'2026-12-23')==[['x',50,1]],srt(A,'2026-12-24'));T('… no question',A.ids()['conf']==0==B.ids()['conf'])
  A.ph['down']=True;A.js("A.ateit({d:'2026-12-23',i:0})");B.js("S.log['2026-12-23'].items.push({food:'x',g:33,meal:'Lunch'});d.save()");B.synced();A.ph['down']=False;A.synced();B.synced();T('eaten on the new, added on the old: both',srt(A,'2026-12-23')==[['x',33,0],['x',50,0]]==srt(B,'2026-12-23'),(srt(A,'2026-12-23'),srt(B,'2026-12-23')))
  A,B=two(new,new);A.ph['down']=B.ph['down']=True;A.js("A.ateit({d:'2026-12-23',i:0})");B.js("A.ateit({d:'2026-12-23',i:0});S.log['2026-12-23'].items.push({food:'x',g:33,meal:'Lunch'});d.save()");A.ph['down']=B.ph['down']=False;A.synced();B.synced();A.synced();T('"I ate this" on two phones without a connection: once',srt(A,'2026-12-23')==[['x',33,0],['x',50,0]]==srt(B,'2026-12-23') and A.ids()['conf']==0,(srt(A,'2026-12-23'),srt(B,'2026-12-23'),A.ids()))
  bk=A.p.evaluate("()=>JSON.stringify(__d.myAll())");A.js("S.log={};d.save()");A.p.evaluate("t=>__d.restoreText(t)",bk);W(A,600);A.p.click('[data-a=bkok]');W(A);T('a backup brings planned items back',srt(A,'2026-12-24')==[['x',100,1],['x',200,1]])
  # two accounts: the open day does not stay for the next person
  A.js("A.tab({v:'today'});A.daygo({v:'-1'})");W(A);A.js("d.leaveNow('local')");W(A,500);row(UB,'b');A.p.evaluate("s=>{localStorage.setItem('sb-fssdhinrdbdwuhlrpnmw-auth-token',s);localStorage.setItem('ironbook.remember','1')}",json.dumps(session(UB)));T('signing out resets the open day',day(A)=='2026-12-23');A.reload();T('another account: no food of the first',A.js("return Object.keys(S.log).length")==0);T('two phones: no errors',not A.errs and not B.errs,(A.errs,B.errs))
try:
  import subprocess as sp
  d=copyapp(root,'new')
  if 'Tomorrow' not in open(d+'/lang/master.js').read() and os.path.exists('/home/claude/strings/A.json'):sp.run([sys.executable,'/home/claude/strings/add.py',d,'/home/claude/strings/A.json'],check=True,capture_output=True)
  N0=HOOK;HOOK=OLDHOOK;o=copyapp(old,'old');HOOK=N0
  with sync_playwright() as pw:
    b=pw.chromium.launch(args=['--ignore-certificate-errors','--proxy-server=direct://','--host-resolver-rules=MAP *.supabase.co 127.0.0.1:9']);sn=serve(d);so=serve(o);main(b,f'http://127.0.0.1:{sn.server_port}/index.html',f'http://127.0.0.1:{so.server_port}/index.html');alone();b.close()
finally:os.system('rm -rf /tmp/wktest_%d*'%os.getpid())
print(f'passed {ok}, failed {bad}');sys.exit(bad>0)
