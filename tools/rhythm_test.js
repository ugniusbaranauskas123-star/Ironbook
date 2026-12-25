// Weekly rhythm: the calculation (rhythm.js) and how two phones join it (sync.js). node tools/rhythm_test.js   (run again with TZ=Pacific/Kiritimati, TZ=America/Los_Angeles: the same)
global.window=undefined;const R=require('../rhythm.js');let ok=0,bad=0;const T=(n,v,i)=>{v?ok++:(bad++,console.log('FAIL',n,i===undefined?'':JSON.stringify(i)))};
const c=(today,days,plan,profile)=>R.calc({today,days,plan,profile:profile||{}}),S=r=>r.list.map(x=>x.s).join(' ');
// days: k workouts in the week of a Monday
const wk=(m,k)=>Array.from({length:k},(_,i)=>R.add(m,i));const run=(m0,...K)=>K.flatMap((k,i)=>wk(R.add(m0,7*i),k)),M='2026-10-05',day=(i,d=0)=>R.add(M,7*i+d);
for(const [d,m] of [['2026-12-28','2026-12-28'],['2027-01-03','2026-12-28'],['2027-01-04','2027-01-04'],['2026-03-29','2026-03-23'],['2024-02-29','2024-02-26'],['2026-10-25','2026-10-19']])T('monday of '+d,R.monday(d)===m,R.monday(d));
let r=c('2026-12-25',[],3);T('nothing yet',r.weeks===0&&r.done===0&&r.n===3&&S(r)==='now'&&!r.ended&&!r.kept,r);
r=c(day(3,2),run(M,3,3,3,1),3);T('running week takes nothing away',r.weeks===3&&S(r)==='ok ok ok now'&&r.done===1,r);
r=c(day(3,2),run(M,3,3,3,3),3);T('running week counts when reached',r.weeks===4,r);
r=c(day(3),run(M,3,1,3),3);T('one quieter week: kept, not added',r.weeks===2&&S(r)==='ok kept ok now',S(r));
r=c(day(4),run(M,3,1,0,3),3);T('two in a row end it, then it starts again',r.weeks===1&&S(r)==='ok kept quiet ok now',S(r));
r=c(day(5),run(M,3,1,3,1,3),3);T('quieter, reached, quieter, reached',r.weeks===3&&S(r)==='ok kept ok kept ok now',S(r));
r=c(day(2),run(M,3,1),3);T('last week quieter',r.kept&&r.weeks===1&&!r.ended);
r=c(day(3),run(M,3,1,0),3);T('ended, first time seen: nothing is said',r.weeks===0&&!r.ended,r);
r=c(day(3),run(M,3,1,0),3,{['rhn:'+M]:{n:3}});T('ended, already had the rhythm: said',r.ended&&r.weeks===0,r);
r=c(day(4),run(M,3,1,0,0),3,{['rhn:'+M]:{n:3}});T('… only once',!r.ended);
r=c(day(2),[day(0,5),...run(day(1),3)],3);T('first week begun on a Saturday is no quieter week',r.weeks===1&&S(r)==='first ok now',S(r));
r=c(day(3),[day(0,5)],3);T('first week, then nothing: never kept without a count',r.weeks===0&&S(r)==='first quiet quiet now'&&!r.kept,S(r));
r=c(day(1),[day(0),day(0),day(0,1)],3);T('two workouts on one day = one day',r.list[0].done===2);
r=c(day(1),[day(0),day(0,1),day(0,6)],3);T('Sunday belongs to the week, Monday does not',r.list[0].done===3&&r.done===0&&r.weeks===1);
r=c(day(1),run(M,3).concat(day(2)),3);T('a day ahead does not count',r.weeks===1&&r.list.length===2);
r=c(day(1),['x',null,...run(M,3)],3);T('broken dates are ignored',r.weeks===1);
// year change and week 53 (2026 has 53 weeks)
r=c('2027-01-13',run('2026-12-14',3,3,3,3),3);T('year change, week 53: one week, no gap',r.weeks===4&&S(r)==='ok ok ok ok now'&&r.list[2].w==='2026-12-28'&&r.list[2].e==='2027-01-03',r.list);
r=c('2027-01-06',['2026-12-14','2026-12-15','2026-12-22','2026-12-23','2026-12-30','2027-01-02'],2);T('one week over two years',r.weeks===3,r);
r=c('2021-01-12',run('2020-12-21',2,2,2),2);T('2020: week 53 too',r.weeks===3&&r.list.length===4);
// summer time: every week is found, none twice
r=c('2026-11-02',run('2026-10-12',3,3,3),3);T('end of summer time',r.weeks===3&&r.list.length===4);r=c('2026-04-06',run('2026-03-16',3,3,3),3);T('start of summer time',r.weeks===3&&r.list.length===4);
// pauses
const P=(a,b,x)=>({'rhp:1':{a,b:b||'',at:'1',...(x?{x:1}:{})}});
r=c(day(4),run(M,3,0,0,3),3,P(day(1),day(2,6)));T('pause: the count stays',r.weeks===2&&S(r)==='ok pause pause ok now',S(r));
r=c(day(4),run(M,3,0,0,3),3,P(day(1,6),day(2)));T('pause of two days touches both weeks',r.weeks===2&&S(r)==='ok pause pause ok now',S(r));
r=c(day(4),run(M,3,0,0,3),3,P(day(1),day(1,6)));T('pause until Sunday: next week is a normal one',S(r)==='ok pause kept ok now'&&r.weeks===2,S(r));
r=c(day(2),run(M,3,3),3,P(day(1)));T('a reached week counts also with a pause',r.weeks===2&&r.paused);
r=c(day(5),run(M,3,1,0,1,3),3,P(day(2),day(2,3)));T('quieter weeks around a pause are not in a row',r.weeks===2&&S(r)==='ok kept pause kept ok now',S(r));
r=c(day(9),run(M,3),3,P(day(1)));T('open pause: weeks later still there',r.weeks===1&&r.paused&&!r.ended);
r=c(day(4),run(M,3),3,P(day(1),'',1));T('removed pause does not count',r.weeks===0&&!r.paused);
r=c(day(1),run(M,3),3,P(day(2)));T('pause ahead: not paused yet',!r.paused&&r.weeks===1);
r=c(day(1),run(M,3),3,P(day(1),day(0)));T('end before the start = open',r.pauses[0].b==='');
r=c(day(1,3),run(M,3),3,P(day(1),day(1,3)));T('last day of the pause is still paused',r.paused);r=c(day(1,4),run(M,3),3,P(day(1),day(1,3)));T('the day after is not',!r.paused);
r=c(day(3),run(M,3,0),3,{...P(day(1),day(1,2)),'rhp:2':{a:day(1,4),b:day(2,1)}});T('two pauses',S(r)==='ok pause pause now');
// numbers
const O=(today,days,plan,profile)=>({today,days,plan,profile});let p={},o=O(day(2,1),run(M,3,3),3,p);Object.assign(p,R.put(o,{n:5,t:1,at:'2'}));r=c(o.today,o.days,3,p);
T('a higher number: earlier weeks keep theirs',r.weeks===2&&r.n===5&&r.typed&&p['rhn:'+M].n===3,[r,p]);Object.assign(p,R.put(o,{n:4,t:1,at:'3'}));r=c(o.today,o.days,3,p);T('changed again the same week',r.n===4&&r.weeks===2&&Object.keys(p).length===2,p);
r=c(day(3),o.days.concat(wk(day(2),4)),2,p);T('chosen number stays when the plan changes',r.n===4&&r.list[2].n===4&&r.weeks===3,r);
Object.assign(p,R.put(O(day(3),o.days,2,p),{n:2,at:'4'}));r=c(day(3),o.days.concat(wk(day(2),4)),2,p);T('back to the plan',r.n===2&&!r.typed&&r.list[2].n===4,r);
r=c(day(4),[],6,p);T('… and it follows the plan',r.n===6);
p={};Object.assign(p,R.note(O(day(0),[day(0)],3,p)));T('note: the first workout remembers the plan',p['rhn:'+M].n===3);T('note: nothing new',!Object.keys(R.note(O(day(1),[],3,p))).length);
Object.assign(p,R.note(O(day(2),[],5,p)));r=c(day(3),run(M,3,3,5),5,p);T('another plan later: earlier weeks keep their number',r.weeks===3&&r.list.map(x=>x.n).join()==='3,3,5,5',r.list);
T('note: a chosen number is left alone',!Object.keys(R.note(O(day(2),[],5,{['rhn:'+M]:{n:4,t:1,at:'1'}}))).length);
r=c(day(2),run(M,3,3),99);T('at most 7',r.n===7);r=c(day(2),run(M,3,3),0);T('no plan = 3',r.n===3);r=c(day(1),wk(M,7),7);T('seven of seven',r.weeks===1);
r=c('2026-12-25',run('2016-01-04',...Array(572).fill(3)),3);T('ten years',r.weeks===572&&r.list.length===573,[r.weeks,r.list.length]);
// always between 0 and the number of weeks; deleting a workout never makes it longer; one more pause never makes it shorter
let x=11;const rnd=k=>(x=(x*16807)%2147483647)%k;for(let i=0;i<3000;i++){const n=2+rnd(12),D=run(M,...Array.from({length:n},()=>rnd(6))),t=day(n,rnd(7)),q=1+rnd(5),a=c(t,D,q),D2=D.filter((_,j)=>j!==rnd(D.length||1)),keep=D[0],z=c(t,[keep,...D2].filter(Boolean),q),s=rnd(n),y=c(t,D,q,P(day(s),day(s,rnd(20))));if(!(a.weeks>=0&&a.weeks<=a.list.length&&z.weeks<=a.weeks&&y.weeks>=a.weeks)){T('random '+i,false,[a.weeks,z.weeks,y.weeks]);break}}T('3000 random histories',true);
// ---------- two phones ----------
global.window={};require('../sync.js');const X=window.SYNC,cp=v=>JSON.parse(JSON.stringify(v)),S0={onb:true,profile:{age:25,'rhn:2026-10-05':{n:3}},sessions:[],templates:[],plans:[],custom:[],open:[],weights:[],log:{},steps:{},targets:{},conf:[],_t:1},B=X.base(S0);
const J=(f,g,b=B)=>{const L=cp(S0),Q=cp(S0);f(L.profile);g(Q.profile);const m=X.merge(L,Q,b),w=X.merge(Q,L,b);T('… the same on both phones, no question',X.hash(m.S.profile)===X.hash(w.S.profile)&&!m.conf&&!w.conf,[m.S.profile,w.S.profile,m.S.conf]);return m.S.profile};
r=J(q=>q['rhp:a']={a:'2026-12-01',b:'',at:'1'},q=>q['rhp:b']={a:'2026-12-03',b:'2026-12-04',at:'1'});T('two pauses made offline: both',r['rhp:a']&&r['rhp:b']);
r=J(q=>q['rhn:2026-12-21']={n:5,t:1,at:'2'},q=>q['rhn:2026-12-21']={n:4,t:1,at:'3'});T('same week, two numbers: the later',r['rhn:2026-12-21'].n===4);
r=J(q=>q['rhn:2026-12-21']={n:5,t:1,at:'2'},q=>q['rhn:2026-12-21']={n:4});T('chosen beats taken from the plan',r['rhn:2026-12-21'].n===5);
S0.profile['rhp:a']={a:'2026-12-01',b:'',at:'1'};const B2=X.base(S0);r=J(q=>q['rhp:a']={a:'2026-12-01',b:'2026-12-05',at:'2'},q=>q['rhp:a']={a:'2026-12-01',b:'',at:'3',x:1},B2);T('ended here, removed there later: removed',r['rhp:a'].x===1);
r=J(q=>q['rhp:a']={a:'2026-12-01',b:'2026-12-05',at:'2'},q=>q.age=26,B2);T('one side only',r['rhp:a'].b==='2026-12-05'&&r.age===26);
r=J(q=>q['rhp:a']={a:'2026-12-01',b:'2026-12-05',at:'2'},q=>q['rhp:a']={a:'2026-12-01',b:'2026-12-06',at:'3'},null);T('never joined before: the later',r['rhp:a'].b==='2026-12-06');
console.log(`passed ${ok}, failed ${bad}`);process.exit(bad?1:0);
