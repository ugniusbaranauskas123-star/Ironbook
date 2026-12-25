/* Ironbook: weekly rhythm. Calculation only, no screens and no storage; the same file runs in the browser and in node (tools/rhythm_test.js).
   A week is Monday to Sunday, written as the date of its Monday. Everything comes from the days that have a finished workout, so an edited or deleted workout recalculates it.
   Stored in S.profile, one key for each thing, so two phones join them one by one:
     'rhn:<monday>' = {n, t, at}  training days a week from that week on; t:1 = chosen by the person, without t = taken from the plan
     'rhp:<id>'     = {a, b, at, x}  a pause from day a to day b (b '' = until it is ended); x:1 = removed. The reason is never asked or stored */
(function(){const W=typeof window!=='undefined'?window:globalThis;
const ms=d=>Date.parse(d+'T12:00:00Z'),add=(d,k)=>new Date(ms(d)+k*864e5).toISOString().slice(0,10),day=d=>/^\d{4}-\d\d-\d\d$/.test(d||'')&&!isNaN(ms(d));
const monday=d=>add(d,-((new Date(ms(d)).getUTCDay()+6)%7)),num=v=>Math.max(1,Math.min(7,Math.round(+v)||3));
const numbers=p=>Object.keys(p||{}).filter(k=>k.startsWith('rhn:')&&p[k]&&+p[k].n>0&&day(k.slice(4))).sort().map(k=>({w:k.slice(4),n:num(p[k].n),t:p[k].t===1}));
const pauses=p=>Object.keys(p||{}).filter(k=>k.startsWith('rhp:')&&p[k]&&!p[k].x&&day(p[k].a)).map(k=>({id:k.slice(4),a:p[k].a,b:day(p[k].b)&&p[k].b>=p[k].a?p[k].b:''})).sort((x,y)=>x.a<y.a?-1:x.a>y.a?1:x.id<y.id?-1:1);
/* the number of one week; plan = what the person's plan says now: it counts for the running week as long as nobody chose a number */
function numOf(N,w,now,plan){if(w>=now){const l=N.filter(x=>x.w<=w).pop();return l&&l.t?l.n:num(plan)}const l=N.filter(x=>x.w<=w).pop()||N[0];return l?l.n:num(plan)}
/* o = {today, days: dates with a finished workout, plan, profile}.
   list, newest last: {w, done, n, s}: now · ok reached · first (the week of the first workout) · kept one quieter week, the count stays · quiet · pause.
   weeks = reached weeks in a row. The running week is only added when it is reached, it never takes anything away */
function calc(o){const T=o.today,now=monday(T),N=numbers(o.profile),P=pauses(o.profile),D=[...new Set((o.days||[]).filter(d=>day(d)&&d<=T))].sort(),C={};D.forEach(d=>{const w=monday(d);C[w]=(C[w]||0)+1});
  const list=[];let weeks=0,weak=0;const w0=D.length?monday(D[0]):now;
  for(let w=w0;w<=now;w=add(w,7)){const e=add(w,6),done=C[w]||0,n=numOf(N,w,now,o.plan);let s;
    if(done>=n){weeks++;weak=0;s=w===now?'now':'ok'}else if(w===now)s='now';
    else if(P.some(p=>p.a<=e&&(!p.b||p.b>=w))){weak=0;s='pause'}
    else if(w===w0)s='first';
    else if(++weak===1&&weeks)s='kept';else{weeks=0;s='quiet'}
    list.push({w,e,done,n,s})}
  const c=list[list.length-1],pv=list[list.length-2],pp=list[list.length-3];
  return {weeks,list,done:c.done,n:c.n,typed:!!(N.filter(x=>x.w<=now).pop()||{}).t,paused:P.some(p=>p.a<=T&&(!p.b||p.b>=T)),pauses:P,kept:!!pv&&pv.s==='kept',
    /* it ended last week, and the person already had the rhythm then: somebody who sees it for the first time is told nothing about it */
    ended:!!pv&&pv.s==='quiet'&&!!pp&&pp.s==='kept'&&N.some(x=>x.w<=pv.w)}}
/* what to write when the number changes: earlier weeks keep theirs. Returns the keys to put into the profile */
function put(o,item){const now=monday(o.today),N=numbers(o.profile),out={},D=(o.days||[]).filter(day).sort(),w0=D.length?monday(D[0]):now;
  if(w0<now&&!N.some(x=>x.w<now))out['rhn:'+w0]={n:numOf(N,w0,now,o.plan)};out['rhn:'+now]=item;return out}
/* after a finished workout: remember the number of the plan for this week, so another plan later does not change it */
function note(o){const now=monday(o.today),N=numbers(o.profile),l=N[N.length-1],n=num(o.plan);if(l&&(l.t||l.n===n))return {};return {['rhn:'+now]:Object.assign({},(o.profile||{})['rhn:'+now],{n})}}
W.RHYTHM={calc,put,note,monday,add,num,day};if(typeof module!=='undefined')module.exports=W.RHYTHM})();
